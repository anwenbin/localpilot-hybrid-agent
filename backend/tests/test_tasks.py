import httpx
import pytest
from fastapi.testclient import TestClient
from localpilot import tasks
from localpilot.api import app


def test_paths(tmp_path):
    (tmp_path/"a.py").write_text("ok")
    assert tasks.read_source(tmp_path,"a.py")=="ok"
    for p in ["../a.py",".env","data/test.py","a.py:ads","C:/a.py"]:
        with pytest.raises(PermissionError):
            tasks.read_source(tmp_path,p)


def test_review(tmp_path,monkeypatch):
    monkeypatch.setattr(tasks,"DB",tmp_path/"db")
    monkeypatch.setattr(tasks,"KEY",tmp_path/"key")
    async def reply(payload):
        return httpx.Response(200,request=httpx.Request("POST","http://localhost"),
           json={"choices":[{"message":{"content":"ok"},"finish_reason":"stop"}]})
    with TestClient(app,base_url="http://localhost") as c:
        monkeypatch.setattr(app.state.provider,"chat",reply)
        assert c.get("/api/tasks/x").status_code==401
        c.headers["Authorization"]="Bearer "+tasks.KEY.read_text()
        key=c.post("/api/tasks",json=dict(goal="review",model="test")).json()["id"]
        path="/api/tasks/"+key
        assert c.get(path).json()["state"]=="WaitingApproval"
        assert c.post(path+"/approve").json()["state"]=="Completed"
        assert c.post(path+"/resume").status_code==409
        assert len(c.get(path+"/events").json())==6
        assert c.get("/api/tasks").json()[0]["id"]==key
        assert c.delete(path).status_code==403
        assert c.delete(path,headers={"confirm":key}).status_code==200
        assert c.get(path).status_code==404


def test_advice_flow(monkeypatch):
    from localpilot.advisor import MockAdvisor
    for k,v in dict(PAID_HOST="mock.invalid",API_KEY="mock",PRICE_INPUT="2",PRICE_OUTPUT="4",
                    PRICE_CACHED="1",CLOUD_BASE="https://mock.invalid/v1",CLOUD_MODEL="test").items():
        monkeypatch.setenv("LP_"+k,v)
    def handler(request):
        assert "nvidia-smi" not in request.content.decode()
        return httpx.Response(200,json=dict(choices=[dict(message=dict(content="check resources"))],
            usage=dict(prompt_tokens=20,completion_tokens=5)))
    monkeypatch.setattr(tasks,"OpenAICompatibleProvider",lambda *args:MockAdvisor(handler))
    async def reply(payload):
        done="untrusted_advice" in payload["messages"][-1]["content"]
        return httpx.Response(200,request=httpx.Request("POST","http://localhost"),
           json={"choices":[{"message":{"content":"ok" if done else ""},"finish_reason":"stop" if done else "length"}]})
    with TestClient(app,base_url="http://localhost") as c:
        monkeypatch.setattr(app.state.provider,"chat",reply)
        c.headers["Authorization"]="Bearer "+tasks.KEY.read_text()
        for mode,state in [("Local Only","Failed"),("Economy","WaitingApproval")]:
            key=c.post("/api/tasks",json=dict(goal="review",model="test",allow_advisor=True,mode=mode,
                    path="backend/localpilot/system.py")).json()["id"]
            path="/api/tasks/"+key
            assert c.get(path).json()["state"]==state
            events=[e["state"] for e in c.get(path+"/events").json()]
            assert ("RequestingCloudAdvice" in events)==(mode=="Economy")
        assert c.get("/api/budget").json()["monthly"]==.00006


def test_tools_only(monkeypatch):
    async def forbidden(payload):
        raise AssertionError("no model")
    with TestClient(app,base_url="http://localhost") as c:
        monkeypatch.setattr(app.state.provider,"chat",forbidden)
        c.headers["Authorization"]="Bearer "+tasks.KEY.read_text()
        for checks,state in [(["list_directory","search_text"],"Completed"),(["search_text"]*2,"Failed")]:
            key=c.post("/api/tasks",json=dict(goal="find",model="unused",tools_only=True,
                     checks=checks,search="execute_tool")).json()["id"]
            data=c.get("/api/tasks/"+key).json()
            assert data["state"]==state
            if state=="Completed":
                assert "tools.py" in data["result"]
