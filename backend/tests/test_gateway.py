import httpx
import pytest
from fastapi.testclient import TestClient
from localpilot.api import app
from localpilot.provider import OllamaProvider

path = "/v1/chat/completions"
body = dict(model="tiny", messages=[dict(role="user", content="hello")])


@pytest.fixture
def client(monkeypatch):
    def respond(req):
        if req.url.path == "/api/tags":
            return httpx.Response(200, json={"models": [
                dict(name="tiny", digest="abc"), dict(name="other", digest="b", remote_host="external")]})
        assert req.url.path == path
        if b'"stream":true' in req.content.replace(b" ", b""):
            return httpx.Response(200, content=b"data: [DONE]\n\n")
        assert b"tools" in req.content
        return httpx.Response(200, json={"choices":[{"message":{"tool_calls":[{"id":"abc"}]}}]})

    monkeypatch.setattr("localpilot.api.OllamaProvider", lambda: OllamaProvider(httpx.MockTransport(respond)))
    with TestClient(app, base_url="http://localhost") as c:
        yield c


def test_inventory(client):
    assert [m["id"] for m in client.get("/v1/models").json()["data"]] == ["tiny"]
    assert client.post(path, json=dict(body, model="other")).status_code == 404


def test_validate(client):
    r = client.post(path, json=dict(body, unknown="secret"))
    assert r.status_code == 422 and "secret" not in r.text


def test_tools(client):
    r = client.post(path, json=dict(body, tools=[dict(type="function", function=dict(name="test"))]))
    assert r.json()["choices"][0]["message"]["tool_calls"][0]["id"] == "abc"


def test_stream(client):
    assert client.post(path, json=dict(body, stream=True)).text.strip() == "data: [DONE]"


@pytest.mark.parametrize("error,code", [(httpx.ConnectError,503),(httpx.ReadTimeout,504)])
def test_failure(client, monkeypatch, error, code):
    async def fail():
        raise error("private")
    monkeypatch.setattr(app.state.provider, "models", fail)
    r = client.post(path, json=body)
    assert r.status_code == code and "private" not in r.text
    assert client.get("/health").status_code == 200


def test_gpu_missing(monkeypatch):
    from localpilot.system import status
    def missing(*args, **kwargs):
        raise FileNotFoundError()
    monkeypatch.setattr("subprocess.check_output", missing)
    assert status()["gpu"] is None
