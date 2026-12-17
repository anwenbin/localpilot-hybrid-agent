import httpx
from pathlib import Path

port = Path(".runtime").read_text().split()[1]
with httpx.Client(base_url=f"http://127.0.0.1:{port}",trust_env=False,timeout=90) as c:
    data=dict(model="qwen3.5:4b",stream=True,reasoning_effort="none",max_tokens=160,
              messages=[dict(role="user",content="List the integers 1 through 100")])
    with c.stream("POST","/v1/chat/completions",json=data) as r:
        r.raise_for_status()
        assert next(r.iter_lines()).startswith("data: ")
    assert c.get("/health").raise_for_status().json()["status"]=="ok"
    data.update(stream=False,messages=[dict(role="user",content="Reply with the integer 42 only")])
    assert "42" in c.post("/v1/chat/completions",json=data).raise_for_status().json()["choices"][0]["message"]["content"]
    print("Disconnected after first SSE event; subsequent inference passed")
