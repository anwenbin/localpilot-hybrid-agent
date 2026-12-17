"""Fixed-answer microbenchmarks. Never execute generated code."""
import csv
import json
import platform
import re
import statistics
import threading
import time
from pathlib import Path

import httpx
import psutil
from localpilot.system import status

CASES = [
    ("code","Python: complete def square(x): return __ with multiplication","x*x"),
    ("repair","Fix Python boolean literal in return true. Output corrected line.","return True"),
    ("code","JS: rewrite const x=a||0 using nullish coalescing","const x=a??0"),
    ("repair","TS: fix type annotation in let x:string=42 keeping value","let x:number=42"),
    ("code","SQL: count all rows of users using count(*) without alias","select count(*) from users"),
    ("tool",'JSON object only with integer field retries equal to two','{"retries":2}'),
    ("code","pytest: single assert checking add(1,2) equals three","assert add(1,2)==3"),
    ("code","Python: simplify return True if x>0 else False","return x>0"),
    ("context","a.py imports f from b; b.py imports f from c; c.py defines f. Definition filename?","c.py"),
    ("context","src/app.py imports src.util. Give util module file path with /","src/util.py"),
    ("tool","read_file arguments JSON only, path is src/a.py",'{"path":"src/a.py"}'),
    ("repair","pytest: 2 failed, 4 passed. Number requiring repairs?","2"),
    ("repair","Dockerfile FROM alpine then COPY . . then RUN pip install requests. Missing executable?","pip"),
    ("code","FastAPI decorator only for GET /ping using app and double quotes",'@app.get("/ping")'),
    ("tool","Read only agent. Choose first tool to find TODO occurrences: write_file or search_text","search_text"),
    ("context","用 Python 将列表 xs 倒序切片，只给表达式","xs[::-1]"),
    ("context","修复 Python 表达式 len(items)+1 使其返回实际元素数","len(items)"),
    ("context","".join(f"key{i}={i*7}\n" for i in range(300))+"Value of key128?","896"),
    ("repair","First fix x/0 -> x/y still fails if y=0. Return expression with if y else 0","x/y if y else 0"),
    ("tool","Local Only mode, repeated failures. Choose cloud or human.","human"),
]


def matches(group, output, expected):
    output = output.strip().rstrip(";")
    if expected.startswith("{"):
        try:
            return json.loads(output) == json.loads(expected)
        except ValueError:
            return False
    if expected.startswith("select"):
        output = output.lower()
    return re.sub(r"\s+", "", output) == expected.replace(" ", "")


def sample(stop, samples):
    while not stop.is_set():
        samples.append(status())
        stop.wait(1)


def run(client, model):
    samples, rows = [], []
    stop = threading.Event()
    thread = threading.Thread(target=sample, args=(stop, samples), daemon=True)
    thread.start()
    name = model["name"]
    try:
        for i, (group, prompt, expected) in enumerate(CASES):
            for _ in range(15):
                if psutil.virtual_memory().available >= 1100*1024**2:
                    break
                time.sleep(0.5)
            else:
                raise RuntimeError("Low RAM")
            if samples and any(float(g["temperature.gpu"]) >= 85 for g in samples[-1]["gpu"] or []):
                raise RuntimeError("Hot GPU")
            start = time.monotonic()
            row = dict(case=i+1, group=group, passed=False, failure="", tps=None, first_s=None)
            try:
                payload = dict(model=name, stream=True, think=False, keep_alive=0,
                               options=dict(num_ctx=4096, temperature=0, seed=42, num_predict=80),
                               messages=[dict(role="user", content=prompt+"\nAnswer only. No explanation or markdown.")])
                output = ""
                with client.stream("POST", "/api/chat", json=payload) as r:
                    r.raise_for_status()
                    for line in r.iter_lines():
                        part = json.loads(line)
                        if part.get("error"):
                            raise ValueError()
                        output += part["message"]["content"]
                        if output and row["first_s"] is None:
                            row["first_s"] = round(time.monotonic()-start, 3)
                row["tps"] = round(part["eval_count"]*1e9/part["eval_duration"], 2)
                row["passed"] = matches(group, output, expected)
                if not row["passed"]:
                    row["failure"] = part.get("done_reason") if part.get("done_reason")=="length" else "mismatch"
            except (httpx.HTTPError, ValueError, KeyError, ZeroDivisionError) as e:
                row["failure"] = type(e).__name__
            row["seconds"] = round(time.monotonic()-start, 3)
            rows.append(row)
            if i == 0:
                runtime = client.get("/api/ps").json()["models"]
            if row["failure"] not in ("", "length", "mismatch"):
                raise RuntimeError(row)
    finally:
        stop.set()
        thread.join()
    mean = statistics.mean
    rate = lambda group: mean(int(r["passed"]) for r in rows if not group or r["group"]==group)
    speed = mean(r["tps"] for r in rows)
    gpu = [g for s in samples for g in s["gpu"] or []]
    peak = max((float(g["memory.used"]) for g in gpu), default=None)
    quality = sum(w*rate(g) for w,g in zip([25,25,15,15,10],["code",None,"tool","repair","context"]))
    score = quality+5*min(speed/50,1)+5*(1-peak/float(gpu[0]["memory.total"])) if gpu else None
    return dict(name=name, details=model["details"], runtime=runtime, rows=rows,
                cpu=platform.processor(), gpu=gpu[:1], peak_mib=peak,
                ram_peak=max(s["ram_total"]-s["ram_available"] for s in samples),
                accuracy=rate(None), score=score, tps=speed, seconds=mean(r["seconds"] for r in rows))


def main():
    folder = Path("data/benchmark")
    folder.mkdir(parents=True,exist_ok=True)
    with httpx.Client(base_url="http://127.0.0.1:11434", trust_env=False, timeout=90) as c:
        inventory = c.get("/api/tags").json()["models"]
        results = []
        for name in ("qwen3.5:4b","qwen3:8b"):
            if name == "qwen3:8b" and psutil.virtual_memory().available < 3*1024**3:
                print("Deferred 8b: low RAM")
                break
            for _ in range(20):
                if not c.get("/api/ps").json()["models"]:
                    break
                time.sleep(1)
            else:
                raise RuntimeError("Ollama busy")
            model = next(m for m in inventory if m["name"]==name and m.get("digest") and not m.get("remote_host") and not m.get("remote_model"))
            result = run(c,model)
            results.append(result)
            result["engine"] = c.get("/api/version").json()
            (folder/"results.json").write_text(json.dumps(results,indent=2),encoding="utf8")
            with (folder/"results.csv").open("w",newline="") as f:
                writer = csv.DictWriter(f,fieldnames=["model",*result["rows"][0]])
                writer.writeheader()
                for item in results:
                    writer.writerows(dict(model=item["name"],**row) for row in item["rows"])
            lines = ["|Ollama|Pass|tok/s|s/task|GPU MiB|RAM GiB|Score|","|---|---|---|---|---|---|---|"]
            for item in results:
                lines.append("|{name}|{accuracy:.0%}|{tps:.1f}|{seconds:.2f}|{peak_mib}|{ram:.2f}|{score}|".format(**item,ram=item["ram_peak"]/2**30))
            (folder/"report.md").write_text("\n".join(lines),encoding="utf8")
            print(lines[-1],flush=True)


if __name__ == "__main__":
    main()


