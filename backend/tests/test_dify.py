from fastapi.testclient import TestClient
import httpx
from localpilot.api import app
from localpilot import dify


def test_dify(monkeypatch):
    async def respond(payload):
        assert payload["model"]=="qwen3.5:4b"
        assert "tools" not in payload
        return httpx.Response(200,request=httpx.Request("POST","http://localhost"),
            json={"choices":[{"message":{"content":"local"}}]})
    with TestClient(app,base_url="http://host.docker.internal") as client:
        url="/integrations/dify/review"
        monkeypatch.setattr(app.state.provider,"chat",respond)
        assert client.get("/api/tasks").status_code==403
        assert client.post(url,content="test").status_code==401
        client.headers["Authorization"]="Bearer "+dify.KEY.read_text()
        assert client.post(url,content="test").text=="local"
        assert client.post(url,content="a"*8001).status_code==413
