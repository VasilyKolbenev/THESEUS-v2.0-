"""Run from the root with python -B -m nous.experiment02. No network or live state."""
import csv
import json
from math import ceil
from pathlib import Path
from statistics import median

from .agency import POLICIES, MIN_BITS, CONFIDENCE
from .trial import MODES, WINDOW, WARMUP, make_tape, run, score, presentation
from .mind import ERROR, HAZARD

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def summarize(records):
    n = len(records)
    counts = {key:sum(r[key] for r in records)
              for key in ("ready","early","ungrounded","held","false_steady","false_mirror")}
    for label in ("probe","loss","recovery"):
        vals = sorted(r[label] for r in records if r[label] is not None)
        counts[label] = dict(n=len(vals),median=median(vals) if vals else None,
                            p90=vals[ceil(.9*len(vals))-1] if vals else None)
    counts["by24"] = sum(r["loss"] is not None and r["loss"]<=24 for r in records)
    for name in ("opposed","hits"):
        counts[name] = round(sum(r[name] for r in records)/(n*WINDOW),6)
    return dict(n=n,**counts)


def batch(first,n,noise):
    rows = {p:[] for p in POLICIES}
    for seed in range(first,first+n):
        tape = make_tape(seed,noise)
        for policy in POLICIES:
            direct, replay, mirror = [run(tape,policy,mode) for mode in MODES]
            result = score(tape,policy,direct,replay,mirror)
            rows[policy].append(dict(seed=seed,noise=noise,policy=policy,**result))
    summary = dict(first=first,last=first+n-1,noise=noise,
                   strategies={p:summarize(rows[p]) for p in POLICIES})
    return summary, [r for p in POLICIES for r in rows[p]]


def main():
    OUT.mkdir(exist_ok=True)
    stats = dict(protocol="PROTOCOL-02.md",threshold=CONFIDENCE,info=MIN_BITS,
                 assumed_noise=ERROR,hazard=HAZARD,warmup=WARMUP,window=WINDOW)
    flat = []
    for label,first,n,noise in (("primary",20000,1000,.10),("stress",30000,300,.20)):
        stats[label], rows = batch(first,n,noise)
        flat.extend(rows)
        print(label,"complete",flush=True)
    # No output until all paired controls have passed.
    (OUT/"experiment-02.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="utf-8")
    (OUT/"agency-42.json").write_text(json.dumps(presentation(42,"active","replay"),indent=2)+"\n",encoding="utf-8")
    with (OUT/"experiment-02.csv").open("w",encoding="utf-8-sig",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=flat[0].keys(),delimiter=";")
        writer.writeheader()
        writer.writerows(flat)


if __name__=="__main__":
    main()
