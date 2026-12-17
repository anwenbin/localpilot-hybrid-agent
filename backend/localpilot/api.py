import logging
import os
from collections import deque
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

import httpx
import psutil
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .advisor import Pricing, estimate, metered
from .policy import Ledger, Limits, sensitive, sensitive_workspace
from .provider import LocalProvider, OllamaProvider, TRIAL_MEMORY_MINIMUM
from .system import status
from . import tasks, dify, drafts


class Chat(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    model: str
    messages: list[dict] = Field(min_length=1)
    stream: bool = False
    tools: list[dict] | None = None
    temperature: float | None = Field(None, ge=0, le=2)
    top_p: float | None = Field(None, ge=0, le=1)
    max_tokens: int | None = Field(None, gt=0)
    stop: str | list[str] | None = None
    reasoning_effort: Literal["none", "low", "medium", "high"] | None = None


@asynccontextmanager
async def lifespan(app):
    tasks.initialise()
    dify.initialize()
    app.state.ledger = Ledger(tasks.DB, Limits.model_validate_json(os.getenv("LP_LIMITS","{}")))
    app.state.provider = OllamaProvider()
    try:
        yield
    finally:
        await app.state.provider.client.aclose()


app = FastAPI(title="LocalPilot AI", version="0.6.0", lifespan=lifespan)
app.include_router(tasks.router)
app.include_router(dify.router)


@app.middleware("http")
async def restrict_docker(request,call_next):
    if request.url.hostname=="host.docker.internal" and request.url.path!="/integrations/dify/review":
        return JSONResponse({"error":"Integration only"},403)
    return await call_next(request)


app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1","host.docker.internal"])
history = deque(maxlen=100)


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse({"errors": [dict(field=e["loc"], reason=e["type"])
                                    for e in exc.errors()]}, 422)


@app.exception_handler(httpx.HTTPError)
async def offline(request, exc):
    code = 504 if isinstance(exc, httpx.TimeoutException) else 503
    logging.getLogger("uvicorn.error").warning("Ollama %s", type(exc).__name__)
    return JSONResponse({"error": {"message": "Ollama unavailable or timed out"}}, code)


@app.get("/health")
def health():
    return {"status": "ok", "version": app.version}


app.get("/api/system/status")(status)


@app.get("/api/providers")
async def providers():
    try:
        await app.state.provider.models()
        online = True
    except httpx.HTTPError:
        online = False
    return [{"name": "ollama", "available": online}]


@app.get("/api/models/status")
async def inventory():
    p = app.state.provider
    running = await p.running()
    installed = []
    for model in await p.models():
        reason = None
        if model.get("local_port")==11439:
            if any(m.get("local_port")==11434 for m in running):
                reason = "共享 Ollama 正在使用，稍后刷新模型"
            elif psutil.virtual_memory().available<TRIAL_MEMORY_MINIMUM:
                reason = "14B 试运行需要至少 5 GiB 可用内存"
        installed.append(dict(model,unavailable_reason=reason))
    return dict(installed=installed,running=running)


@app.get("/v1/models")
async def models():
    return {"object": "list", "data": [
        dict(id=m["name"], object="model", created=0, owned_by="ollama")
        for m in await app.state.provider.models()]}


@app.get("/api/budget")
def budget():
    profile = tasks.credentials.selected()
    return dict(cloud_enabled=bool(tasks.credentials.configured()),cloud_model=tasks.credentials.configured(),
                cloud_base=profile.base if profile else os.getenv("LP_CLOUD_BASE"),**app.state.ledger.status())


class CloudChat(BaseModel):
    profile: str
    model: str
    base: str
    prompt: str = Field(min_length=1,max_length=16000)
    workspace: bool = False


@app.get("/api/cloud/models")
def cloud_models():
    return [dict(profile=k,model=p.model,base=p.base) for k,p in
            tasks.credentials.profiles().items() if p.location().is_file()]


def chat_profile(body):
    p=tasks.credentials.profiles().get(body.profile)
    if not p or (p.model,p.base)!=(body.model,body.base) or not p.location().is_file():
        raise HTTPException(409,"接口配置已变化，请刷新")
    blocked = sensitive_workspace(body.prompt) if body.workspace else sensitive(body.prompt)
    if blocked or len(body.prompt.encode())>16000:
        raise HTTPException(400,"内容敏感或过长，请使用本地模型")
    return p


@app.post("/api/cloud/preview",dependencies=[Depends(tasks.auth)])
def cloud_preview(body:CloudChat):
    p=chat_profile(body)
    pricing=Pricing(p.input,p.output,p.cached,p.fx)
    return {"reserve_cny":estimate(body.prompt,pricing,1024)/1e6}


@app.post("/api/cloud/chat",dependencies=[Depends(tasks.auth)])
async def cloud_chat(body:CloudChat):
    p=chat_profile(body)
    try:
        client,pricing=p.client()
        reply=await metered(uuid4().hex,body.prompt,client,app.state.ledger,pricing,
                            "workspace" if body.workspace else "chat",1024)
        if body.workspace:
            return {"answer":reply["advice"],"estimated_cny":reply["estimated_cny"]}
        return {"answer":reply["advice"]}
    except PermissionError as exc:
        raise HTTPException(403,str(exc)) from exc
    except (httpx.HTTPError,ValueError,OSError,KeyError,IndexError,TypeError) as exc:
        raise HTTPException(502,"接口调用失败，请检查模型配置和预算") from exc


@app.get("/api/routing/history")
def routes():
    return list(history)


@app.post("/v1/chat/completions")
async def chat(body: Chat, request: Request):
    provider: LocalProvider = request.app.state.provider
    first=body.messages[0]
    if (not body.stream and not body.tools and len(body.messages)>=2 and isinstance(body.messages[1].get("content"),str) and first.get("role")=="system"
            and str(first.get("content","")).startswith(drafts.LEGACY_PREFIX)):
        result=await drafts.generate(provider,body.model_dump(exclude_none=True))
        history.append(dict(time=datetime.now(timezone.utc).isoformat(),
                            model=body.model,level="L2",upstream_status=200))
        return result
    response = await provider.chat(body.model_dump(exclude_none=True))
    history.append(dict(time=datetime.now(timezone.utc).isoformat(),
                        model=body.model, level="L1", upstream_status=response.status_code))
    if not response.is_success:
        await response.aclose()
        raise HTTPException(response.status_code, "Ollama rejected request")
    if body.stream:
        async def chunks():
            try:
                async for chunk in response.aiter_bytes():
                    yield chunk
            finally:
                await response.aclose()
        return StreamingResponse(chunks(), media_type="text/event-stream")
    try:
        await response.aread()
        return response.json()
    finally:
        await response.aclose()


