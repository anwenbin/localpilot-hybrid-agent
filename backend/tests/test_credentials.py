import asyncio
import json
import sys
import pytest
import httpx
from localpilot import credentials
from localpilot.provider import OllamaProvider


@pytest.mark.skipif(sys.platform!="win32",reason="DPAPI")
def test_dpapi():
    p=credentials.profiles()["flash"]
    sample="synthetic-test-key"
    p.save(sample)
    assert sample.encode() not in p.location().read_bytes()
    credentials.activate("flash")
    client,price=credentials.selected().client()
    assert client._credential==sample and price.charge(10,2)==36
    credentials.activate("pro")
    assert credentials.configured()=="deepseek-v4-pro"
    credentials.activate("off")
    assert not credentials.configured()


def test_split(monkeypatch):
    monkeypatch.setenv("LP_EXTRA_OLLAMA","1")
    def respond(request):
        if request.url.path=="/api/ps":
            return httpx.Response(200,json={"models":[]})
        if request.url.path=="/api/tags":
            return httpx.Response(200,json={"models":[dict(name=str(request.url.port),digest="local")]})
        assert request.url.port==11439
        return httpx.Response(200,json={})
    async def check():
        p=OllamaProvider(httpx.MockTransport(respond))
        try:
            assert len(await p.models())==2
            monkeypatch.setattr("psutil.virtual_memory",lambda:type("RAM",(),{"available":0}))
            from fastapi import HTTPException
            with pytest.raises(HTTPException) as err:
                await p.chat({"model":"11439"})
            assert err.value.status_code==503
            monkeypatch.setattr("psutil.virtual_memory",lambda:type("RAM",(),{"available":8*1024**3}))
            await (await p.chat({"model":"11439"})).aclose()
        finally:
            await p.client.aclose()
    asyncio.run(check())
