import json
from pathlib import Path
import httpx

port=Path(".runtime").read_text().split()[1]
tool=dict(type="function",function=dict(name="read_file",description="Read a local file",
    parameters=dict(type="object",properties=dict(path=dict(type="string")),required=["path"])))
with httpx.Client(base_url=f"http://127.0.0.1:{port}",trust_env=False,timeout=90) as c:
    reply=c.post("/v1/chat/completions",json=dict(model="qwen3.5:4b",reasoning_effort="none",
        messages=[dict(role="user",content="Call read_file with path README.md now.")],
        tools=[tool],temperature=0,max_tokens=128)).raise_for_status().json()
    call=reply["choices"][0]["message"]["tool_calls"][0]["function"]
    assert call["name"]=="read_file" and json.loads(call["arguments"])=={"path":"README.md"}
    print("read_file arguments verified; no execution")
