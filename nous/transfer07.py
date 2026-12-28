"""Descriptive audit after the main series. Did success mean an exact learned rule?"""
from .audit07 import test,OUT,FIRST,COUNT,METHODS,json


def measure(sample):
    fields={}
    for name in METHODS:
        selected=sample["plans"][name]
        rows=sample["topics"]
        exact=sum(t["law"]==t["results"][name]["after"][0] for t in rows)
        correct=sum(rows[i]["law"]==rows[i]["results"][name]["after"][0] for i in selected)
        before=sum(rows[i]["law"]==rows[i]["leading"][0] for i in selected)
        outcomes=[r for t in rows for r in t["results"][name]["scores"]]
        fields[name]=dict(exact=exact,before=before,correct=correct,selected=len(selected),
                          energy=sum(d["cost"] for d in outcomes),actions=sum(len(d["keys"]) for d in outcomes))
    return fields


def series():
    data=[]
    for seed in range(FIRST,FIRST+COUNT):
        data.append(measure(test(seed,True)))
    stats={m:{k:sum(r[m][k] for r in data) for k in data[0][m]} for m in METHODS}
    (OUT/"transfer-07.json").write_text(json.dumps(stats,separators=(",",":"))+"\n",encoding="utf-8")
    print(stats)


if __name__=="__main__":
    series()
