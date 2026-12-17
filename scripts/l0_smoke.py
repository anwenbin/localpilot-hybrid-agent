from pathlib import Path
import httpx
import time
import json

port=Path(".runtime").read_text().split()[1]
with httpx.Client(base_url=f"http://127.0.0.1:{port}",trust_env=False,
                  headers={"Authorization":"Bearer "+Path(".runtime.key").read_text().strip()}) as c:
    key=c.post("/api/tasks",json=dict(model="deliberately-missing",goal="inspect workspace",
        checks=["list_directory","search_text","get_gpu_status"],search="execute_tool",
        tools_only=True)).raise_for_status().json()["id"]
    for _ in range(50):
        item=c.get("/api/tasks/"+key).raise_for_status().json()
        if item["state"] in ["Completed","Failed"]:
            break
        time.sleep(.2)
    assert item["state"]=="Completed",item["state"]
    evidence=json.loads(item["result"])
    assert evidence["search_text"]
    print(list(evidence),item["state"])
