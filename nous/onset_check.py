"""Exploratory post-hoc check, separate from the fixed primary outcomes."""
import csv
import json
from pathlib import Path
from statistics import median
from .trial import make_tape,run
from .onset import at_alarm

OUT=Path(__file__).resolve().parents[1]/"results"


def main():
    with (OUT/"experiment-02.csv").open(encoding="utf-8-sig",newline="") as file:
        records=list(csv.DictReader(file,delimiter=';'))
    result={}
    for policy in ("active","original"):
        matched=unique=unique_correct=indistinct=0
        widths=[]
        for r in records:
            if r["policy"]!=policy or r["noise"]!="0.1" or not r["loss"]:
                continue
            tape=make_tape(int(r["seed"]))
            trace=run(tape,policy,"replay")
            alarm=int(r["start"])+int(r["loss"])-1
            if trace[alarm-1]["event"]!="lost":
                raise ValueError("Non-reproducible alarm")
            estimate=at_alarm(trace,alarm)
            choices=[s for a,b in estimate["spans"] for s in range(a,b+1)]
            ok=tape.start in choices
            only=len(choices)==1 and not estimate["no_change"]
            matched+=int(ok)
            unique+=int(only)
            unique_correct+=int(only and ok)
            indistinct+=int(estimate["no_change"])
            widths.append(len(choices))
        result[policy]=dict(alarms=len(widths),median_candidates=median(widths),
                            included_true_start=matched,unique=unique,unique_correct=unique_correct,
                            no_change_tied_or_best=indistinct)
    output=json.dumps(result,indent=2)
    (OUT/"onset-02.json").write_text(output+"\n",encoding="utf-8")
    print(output)


if __name__=="__main__":
    main()
