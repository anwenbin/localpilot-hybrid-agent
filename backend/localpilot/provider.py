import os
import asyncio
import psutil
from typing import Protocol
import httpx
from fastapi import HTTPException

TRIAL_MEMORY_MINIMUM = 5 * 1024**3

class LocalProvider(Protocol):
    async def models(self) -> list[dict]: ...
    async def running(self) -> list[dict]: ...
    async def chat(self, payload: dict) -> httpx.Response: ...


class OllamaProvider:
    def __init__(self, transport=None):
        self.client = httpx.AsyncClient(
            base_url="http://127.0.0.1:11434", trust_env=False, transport=transport,
            timeout=httpx.Timeout(float(os.getenv("LP_TIMEOUT", "120")), connect=3))

    async def inventory(self, path, base=""):
        response = await self.client.get(base+path, timeout=5)
        response.raise_for_status()
        rows = response.json()["models"]
        return [m for m in rows if m.get("digest") and not m.get("remote_host")
                and not m.get("remote_model") and "cloud" not in m["name"].lower()]

    async def combined(self,path):
        if os.getenv("LP_EXTRA_OLLAMA")!="1":
            return await self.inventory(path)
        results=await asyncio.gather(self.inventory(path),self.inventory(path,"http://127.0.0.1:11439"),
                                     return_exceptions=True)
        merged={}
        for index,rows in enumerate(results):
            if isinstance(rows,Exception):
                continue
            for item in rows:
                merged.setdefault(item["name"],dict(item,local_port=11439 if index else 11434))
        if not merged and isinstance(results[0],Exception):
            raise results[0]
        return list(merged.values())

    async def models(self):
        return await self.combined("/api/tags")

    async def running(self):
        return await self.combined("/api/ps")

    async def chat(self, payload):
        match=next((m for m in await self.models() if m["name"]==payload["model"]),None)
        if not match:
            raise HTTPException(404, "Local model unavailable")
        extra=match.get("local_port")==11439
        if extra:
            if await self.inventory("/api/ps"):
                raise HTTPException(409,"Shared Ollama busy. Retry after unloading.")
            if psutil.virtual_memory().available<TRIAL_MEMORY_MINIMUM:
                raise HTTPException(503,"14B requires at least 5 GiB available RAM for this trial")
        elif os.getenv("LP_EXTRA_OLLAMA")=="1":
            try:
                busy=await self.inventory("/api/ps","http://127.0.0.1:11439")
            except httpx.ConnectError:
                busy=[]
            if busy:
                raise HTTPException(409,"14B server busy")
        path=("http://127.0.0.1:11439" if extra else "")+"/v1/chat/completions"
        request = self.client.build_request("POST", path, json=payload)
        return await self.client.send(request, stream=True)
