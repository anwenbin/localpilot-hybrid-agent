import time
from pathlib import Path
import httpx

port = Path(".runtime").read_text().split()[1]
with httpx.Client(base_url=f"http://127.0.0.1:{port}",trust_env=False,timeout=30,
                  headers={"Authorization":"Bearer "+Path(".runtime.key").read_text().strip()}) as c:
    def create():
        return "/api/tasks/"+c.post("/api/tasks",json=dict(model="qwen3.5:4b",
             goal="Explain the purpose of status() in one sentence.",path="backend/localpilot/system.py")).raise_for_status().json()["id"]
    path = create()
    for command, expected in [("pause","Paused"),("resume","Created"),("cancel","Cancelled")]:
        assert c.post(path+"/"+command).raise_for_status().json()["state"]==expected
    print(c.get(path+"/events").json())
    path=create()
    for _ in range(90):
        item=c.get(path).raise_for_status().json()
        if item["state"] in ("WaitingApproval","Failed"):
            break
        time.sleep(1)
    print(item["state"],item["result"][:300])
    assert item["state"]=="WaitingApproval"
    print(c.get(path+"/events").json())
