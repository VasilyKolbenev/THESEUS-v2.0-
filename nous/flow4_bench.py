"""Reproducible, paired stress test. python -B -m nous.flow4_bench [--write]."""
from pathlib import Path
from statistics import mean, stdev
from random import Random
from math import sqrt
import csv
import io
import json
import sys
from .flow4 import CUT, D, C, U, live, direct, posterior

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "flow4"
N = 1024
TOL = 1e-8
MODES = ("flow", "public", "cut", "other", "table", "mixture")
LABEL = ("Модель", "Публичная история", "Разрыв связи", "Чужая история", "Таблица", "Две частоты")


def same(a, b):
    return a is b if None in (a, b) else abs(a - b) <= TOL


def generate(seed, reverse):
    rng = Random(seed)
    rows = []
    for _ in range(N):
        ps = [.2, .8]
        rng.shuffle(ps)
        for p in ps:
            errors = sum(rng.random() < p for _ in range(16))
            rows.append((errors, int(rng.random() < (1 - p if reverse else p)), p))
    return rows


def choices(k, other, table):
    """Only error counts available, no future or regime information."""
    q = posterior(k)
    qo = posterior(other)
    qm = .2 + .6 / (1 + 4. ** (16 - 2*k))
    hit = live(q).fired
    no_update = live(q, q).fired
    edit = live(q, 1-q).fired
    recalc = direct(q, 1-q)
    scores = {
        "flow": (q, hit),
        "public": (.5, direct(.5)),
        "cut": (q, direct(.5)),
        "other": (qo, direct(qo)),
        "table": table[k],
        "mixture": (qm, direct(qm)),
    }
    return scores, no_update, edit, recalc


def metrics(forecast, hit, y):
    buy = int(hit is not None)
    return ((forecast-y)**2, C if buy else U*y, buy, buy*y, buy*(1-y), (1-buy)*y)


def interval(delta):
    a = [(x+y)/2 for x, y in zip(delta[::2], delta[1::2])]
    m, e = mean(a), 1.96 * stdev(a) / sqrt(len(a))
    return [m, m-e, m+e]


def study(seed, reverse, writer):
    rows = generate(seed, reverse)
    table = [(posterior(i), direct(posterior(i))) for i in range(17)]
    records = {key: [] for key in MODES}
    counts = dict(sham=0, schedule=0, replay=0, stale=0, switches=0)
    worst = 0.
    for i, (k, y, p) in enumerate(rows):
        other = rows[(i+2) % len(rows)][0]
        scores, sham, edit, replay = choices(k, other, table)
        hit, base = scores["flow"][1], scores["table"][1]
        counts["sham"] += not same(sham, hit)
        counts["schedule"] += not same(hit, base)
        counts["replay"] += not same(edit, replay)
        counts["stale"] += not same(edit, base)
        counts["switches"] += (edit is None) != (hit is None)
        for x, z in ((hit, base), (edit, replay)):
            if x is not None and z is not None:
                worst = max(worst, abs(x-z))
        for mode, decision in scores.items():
            records[mode].append(metrics(*decision, y))
        writer.writerow(["R" if reverse else "S", i//2, i%2, p, k, other, y,
                         *(x for mode in MODES for x in scores[mode]), sham, edit, replay])
    if any(counts[a] for a in ("sham","schedule","replay")):
        raise ArithmeticError(str(counts))
    out = {}
    for mode, seq in records.items():
        bs, loss, buy, useful, false, miss = zip(*seq)
        out[mode] = dict(brier=mean(bs), loss=mean(loss), buy=sum(buy),
                         useful=sum(useful), false=sum(false), miss=sum(miss))
    gaps = {metric: interval([a[col]-b[col] for a,b in zip(records["public"], records["flow"])])
            for col, metric in enumerate(("brier","loss"))}
    return dict(seed=seed, n=len(rows), errors=sum(y for k,y,p in rows),
                results=out, difference=gaps, check=counts, max_time_error=worst)


def build():
    if live(1., strength=0).fired is not None:
        raise ArithmeticError("nonzero rest")
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["regime","pair","side","past_p","k","other_k","would_err",
                *(mode+"_"+s for mode in MODES for s in ("q","time")), "sham_time","edit_time","replay_time"])
    data = dict(n_pairs=N, price=C, peak=U, deadline=D, intervention=CUT, labels=dict(zip(MODES, LABEL)),
                S=study(41400, False, w), R=study(41401, True, w))
    data["lookup"] = [dict(k=i, q=posterior(i), time=direct(posterior(i)), edited=direct(posterior(i), 1-posterior(i))) for i in range(17)]
    return data, buf.getvalue()


def outputs():
    data, rows = build()
    pretty = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    objs = {OUT / "scores.json": pretty, OUT / "episodes.csv": rows}
    return data, objs


def verify(write=False):
    data, objs = outputs()
    if write:
        OUT.mkdir(exist_ok=True, parents=True)
    for path, content in objs.items():
        if write and not path.exists():
            with path.open("x", encoding="utf-8", newline="") as f:
                f.write(content)
        if path.read_text("utf-8") != content:
            raise ValueError(f"{path.name} differs from regenerated results")
    return data


if __name__ == "__main__":
    d = verify(sys.argv[1:] == ["--write"])
    for mode in "SR":
        print(mode, json.dumps(d[mode],ensure_ascii=False))
    print("verified", 4*N, "episodes")
