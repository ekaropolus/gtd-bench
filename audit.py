"""Recheck local records and export aggregate results without model text."""
import argparse
import csv
from pathlib import Path
import json
import sys
from bench import HASH, grade


def audit(record):
    if record["prompt_sha256"] != HASH:
        raise ValueError("Unexpected prompt")
    score = grade(record["response"],record["done_reason"])
    if score != record["grade"]:
        raise ValueError("Score mismatch")
    flags = []
    if score["status"] == "valid":
        a = json.loads(record["response"])
        if not 1/3 < a["lo"] < 1 < a["hi"]:
            flags.append("domain_or_branch")
        for k in ("lo","hi"):
            v = a[k]
            if v <= 1/3 or abs((3-1/v)**2 - 3.6*v) > 0.0001:
                flags.append("residual_"+k)
        if a["Q"] <= 0:
            flags.append("variance_ratio")
    return [record["model"], record["digest"], record["version"],
            record["options"]["seed"],record["options"]["num_predict"],
            record["eval_count"],score["status"],score.get("problems",""),
            score.get("correct",""),",".join(flags)]


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("directory",type=Path,nargs="?",default=Path(__file__).parent/"runs")
    args=parser.parse_args()
    writer=csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow("model digest ollama seed budget generated status problems fields flags".split())
    for row in sorted(audit(json.loads(p.read_text())) for p in args.directory.glob("*.json")):
        writer.writerow(row)
