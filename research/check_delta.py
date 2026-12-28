"""Audit only the printed normal-tail claim after eq. 13. No raw patient data."""
import json
from math import erfc, sqrt
from pathlib import Path


def tail(delta):
    two_sided = erfc(abs(delta)/sqrt(2))
    return dict(z=round(delta, 8), right_tail=round(erfc(delta/sqrt(2))/2, 8),
                two_sided=round(two_sided, 8))


def calculate():
    assert abs(tail(1.959964)["two_sided"]-0.05)<1e-6
    out = dict(source="https://pmc.ncbi.nlm.nih.gov/articles/PMC13556340/",
               location="Results, increments in Q, near equation 13",
               reported="delta Q ~ N(0,1), p < 0.01",
               scope="Uses delta itself as Z as printed. No additional standardization specified in this statement. Does not assess other tests or the raw data.",
               groups={})
    for name,q1,q0,printed in [("A",0.4985,0.3720,0.126),("B",0.5212,0.3890,0.132)]:
        out["groups"][name]=dict(q1=q1,q0=q0,printed=tail(printed),difference=tail(q1-q0))
    return out


if __name__ == "__main__":
    result=json.dumps(calculate(),indent=2)
    Path(__file__).with_name("delta.json").write_text(result+"\n",encoding="utf-8")
    print(result)
