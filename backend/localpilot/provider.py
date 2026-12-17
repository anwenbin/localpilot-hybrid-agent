import os
from typing import Protocol
import httpx
from fastapi import HTTPException


class LocalProvider(Protocol):
    async def models(self) -> list[dict]: ...
    async def running(self) -> list[dict]: ...
    async def chat(self, payload: dict) -> httpx.Response: ...


class OllamaProvider:
    def __init__(self, transport=None):
        self.client = httpx.AsyncClient(
            base_url="http://127.0.0.1:11434", trust_env=False, transport=transport,
            timeout=httpx.Timeout(float(os.getenv("LP_TIMEOUT", "120")), connect=3))

    async def inventory(self, path):
        response = await self.client.get(path, timeout=5)
        response.raise_for_status()
        rows = response.json()["models"]
        return [m for m in rows if m.get("digest") and not m.get("remote_host")
                and not m.get("remote_model") and "cloud" not in m["name"].lower()]

    async def models(self):
        return await self.inventory("/api/tags")

    async def running(self):
        return await self.inventory("/api/ps")

    async def chat(self, payload):
        if not any(m["name"] == payload["model"] for m in await self.models()):
            raise HTTPException(404, "Local model unavailable")
        request = self.client.build_request("POST", "/v1/chat/completions", json=payload)
        return await self.client.send(request, stream=True)
