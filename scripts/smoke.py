from pathlib import Path
import httpx

port = Path(".runtime").read_text().split()[1]
with httpx.Client(base_url=f"http://127.0.0.1:{port}", trust_env=False, timeout=120) as c:
    for path in ("health", "api/providers", "api/system/status", "api/models/status",
                 "v1/models", "api/routing/history", "api/budget"):
        print(path, str(c.get("/"+path).raise_for_status().json())[:300])
    body = dict(model="qwen3.5:4b", reasoning_effort="none", max_tokens=256, temperature=0,
                messages=[dict(role="user", content="Return only the result of 17+25.")])
    path = "/v1/chat/completions"
    assert c.post(path, json=dict(body, model="missing")).status_code == 404
    r = c.post(path, json=body)
    print(r.status_code, r.json().get("usage"), r.json().get("choices",[{}])[0].get("message",{}).get("content"))
    assert "42" in r.json()["choices"][0]["message"]["content"]
    with c.stream("POST", path, json=dict(body, stream=True)) as stream:
        lines = list(stream.raise_for_status().iter_lines())
        print(lines[-3:])
        assert "data: [DONE]" in lines
