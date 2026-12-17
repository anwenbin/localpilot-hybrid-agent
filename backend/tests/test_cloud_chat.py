from decimal import Decimal
import httpx
from fastapi.testclient import TestClient
from localpilot.api import app
from localpilot import credentials, tasks
from localpilot.advisor import MockAdvisor, Pricing


def test_cloud_chat(monkeypatch):
    p=next(iter(credentials.profiles().values()))
    p.location().parent.mkdir(parents=True,exist_ok=True)
    p.location().write_bytes(b"dummy")
    def respond(req):
        assert b"test prompt" in req.content
        return httpx.Response(200,json={"usage":{"prompt_tokens":20,"completion_tokens":3},
                                      "choices":[{"message":{"content":"response"}}]})
    monkeypatch.setattr(credentials.Profile,"client",lambda self:(MockAdvisor(respond),Pricing(*[Decimal(1)]*3)))
    with TestClient(app,base_url="http://localhost") as c:
        route="/api/cloud/chat"
        row=c.get("/api/cloud/models").json()[0]
        assert set(row)=={"base","model","profile"}
        payload=dict(**row,prompt="test prompt")
        assert c.post(route,json=payload).status_code in (401,403)
        c.headers["Authorization"]="Bearer "+tasks.KEY.read_text().strip()
        assert c.post(route,json={**payload,"base":"https://invalid.example"}).status_code==409
        assert c.post(route,json={**payload,"prompt":"password=demo"}).status_code==400
        assert c.post("/api/cloud/preview",json={**payload,"workspace":True,"prompt":"def reset_password(): pass"}).json()["reserve_cny"]>0
        assert c.post("/api/cloud/preview",json={**payload,"workspace":True,"prompt":"password=demo"}).status_code==400
        assert c.get("/api/budget").json()["monthly"]==0
        assert c.post(route,json={**payload,"workspace":True}).json()=={"answer":"response","estimated_cny":0.000023}
        assert c.post(route,json=payload).json()=={"answer":"response"}
        assert c.get("/api/budget").json()["monthly"]>0

