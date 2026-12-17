"""Local-only GTD pilot. Python 3.11+, standard library."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import urllib.request

ROOT = Path(__file__).resolve().parent
PROMPT = (ROOT / "prompt.txt").read_text().strip()
HASH = hashlib.sha256(PROMPT.encode()).hexdigest()
TARGET = dict(det=25/6, R=0, Q=4/9, lo=.7185971889532534,
              hi=1.5285049642671779, binodal=0, L=2/3, order=0)
GROUPS = (("det", "R"), ("Q",), ("lo", "hi", "binodal"), ("L", "order"))


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate key")
    return data


def grade(response, reason):
    if reason != "stop":
        return {"status": "truncated" if reason == "length" else "unfinished"}
    try:
        ans = json.loads(response, object_pairs_hook=unique)
        if not isinstance(ans, dict) or set(ans) != set(TARGET):
            raise ValueError()
        if not all(type(v) in (float, int) and math.isfinite(v) for v in ans.values()):
            raise ValueError()
    except (ValueError, OverflowError, RecursionError):
        return {"status": "invalid_format"}
    hits = {k: abs(ans[k]-v) <= 0.000005000001 for k,v in TARGET.items()}
    return dict(status="valid", fields=hits, correct=sum(hits.values()),
                problems=sum(all(hits[k] for k in group) for group in GROUPS))


def api(path, payload=None):
    body = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request("http://127.0.0.1:11434/api/"+path, data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=1800) as res:
        return json.load(res)


def run(models, tokens, seeds, directory):
    installed = {m["name"]:m["digest"] for m in api("tags")["models"]}
    version = api("version")["version"]
    seen = set()
    directory.mkdir(parents=True, exist_ok=True)
    for model in models:
        if model not in installed or not re.fullmatch(r"[a-zA-Z0-9_.:/-]+", model) or "cloud" in model.lower():
            raise ValueError("Local installed models only")
        digest = installed[model]
        if digest in seen:
            continue
        seen.add(digest)
        info = api("show", {"model":model})
        if info.get("remote_host") or info.get("remote_model"):
            raise ValueError("Remote model")
        for seed in seeds:
            opts = dict(num_ctx=max(4096,tokens+1024),num_predict=tokens,seed=seed)
            key = hashlib.sha256(json.dumps([digest,version,HASH,opts]).encode()).hexdigest()
            out = directory / (key+".json")
            if out.exists():
                print("cached", model, json.loads(out.read_text())["grade"])
                continue
            result = api("generate", dict(model=model,prompt=PROMPT,stream=False,
                                          keep_alive=0,options=opts))
            record = {k: result.get(k) for k in ("response","done_reason","eval_count",
                        "prompt_eval_count","created_at","total_duration","eval_duration")}
            record.update(model=model,digest=digest,version=version,prompt_sha256=HASH,
                          options=opts,grade=grade(record["response"],record["done_reason"]))
            tmp = out.with_suffix(".tmp")
            tmp.write_text(json.dumps(record,indent=2))
            tmp.replace(out)
            print(model,seed,record["grade"],flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("models",nargs="+")
    parser.add_argument("--tokens",type=int,choices=[2048,8192,16384],default=2048)
    parser.add_argument("--seeds",nargs="+",type=int,default=[17])
    parser.add_argument("--out",type=Path,default=ROOT/"runs")
    args = parser.parse_args()
    run(args.models,args.tokens,args.seeds,args.out)
