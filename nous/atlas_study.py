"""Matched worlds. A logistics test, not a test of subjective experience."""
from random import Random
import json
from .atlas import simulate,DAYS,HOME
from .experiment16 import OUT,write_results,interval,avg

START,WHO=31,2
FIRST,N=84000,60


def extract(g):
    days=g["days"][START-1:]
    boxes=[b for day in days for b in day["cargo"] if b["day"]==day["day"] and b["src"]==WHO]
    results=[r for day in days for r in day["receipts"] if r["src"]==WHO and r["day"]>=START]
    return dict(arrived=3*sum(r["success"] for r in results),sent=3*len(boxes),
        detours=sum(b["route"] for b in boxes),enroute=3*(len(boxes)-len(results)),
        short=sum(r["missing"]>0 for d in days for r in d["moves"]))


def trial(seed,save=False):
    base=simulate(seed)
    row={"seed":seed}
    for k in ("open","block","dark"):
        g=base if k=="open" else simulate(seed,cut=dict(kind=k,day=START,agent=WHO))
        assert g["days"][:START-1]==base["days"][:START-1]
        assert g["days"][START-1]["moves"]==base["days"][START-1]["moves"]
        row.update({k+"_"+field:v for field,v in extract(g).items()})
        if save:
            (OUT/f"atlas-{seed}-{k}.json").write_text(json.dumps(g,allow_nan=False,
                ensure_ascii=False,separators=(',',':'))+"\n",encoding="utf-8")
    row["gain"]=row["block_arrived"]-row["dark_arrived"]
    row["short_delta"]=row["block_short"]-row["dark_short"]
    return row


def summary(rows):
    assert [r["seed"] for r in rows]==list(range(FIRST,FIRST+N))
    rng=Random("atlas-paired")
    return dict(n=N,homes=list(HOME),days=DAYS,cut=START,who=WHO,
        means={k:avg(r[k] for r in rows) for k in rows[0] if k!="seed"},
        tests={k:interval([r[k] for r in rows],rng) for k in ("gain","short_delta")},
        positive=sum(r["gain"]>0 for r in rows),demo=trial(42))


if __name__=="__main__":
    rows=[trial(n) for n in range(FIRST,FIRST+N)]
    stats=summary(rows)
    write_results("atlas-study",rows,stats)
    assert trial(42,True)==stats["demo"]
    print(stats)
