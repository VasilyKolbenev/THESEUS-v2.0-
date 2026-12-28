"""NOUS 06. Observer-only replays. No hypothetical observations are fed to the agent."""
from .experiment06 import presentation,setup
from .doubt import PATTERNS,entropy,ERROR,FLOOR,SUPPORT,drift,posterior


def inspect(seed,case,policy):
    result=presentation(seed,case,policy)
    _,_,k,_,_,_=setup(seed)
    result["routes"]=k.routes
    if policy!="legacy":
        weights=k.belief
        for row in result["history"]:
            before=drift(weights)
            scores=[]
            for mask,cost,keys in k.routes:
                p=sum(map(before.__getitem__,SUPPORT[row["x"]^mask]))
                low,high=k.losses[cost]
                risk=low+(high-low)*p
                info=max(0.,entropy(ERROR+(1-2*ERROR)*min(1.,p))-FLOOR)
                scores.append([risk,info])
            row["forecast"]=scores
            labels=sorted({result["initial"], "*****", result["metrics"]["law"]} |
                          {name for name,_ in row["alternatives"]+row["updated"]})
            row["before"]={p:before[PATTERNS.index(p)] for p in labels}
            weights=posterior(before,row["end"],row["night"][1]>k.cut)
            row["weights"]={p:weights[PATTERNS.index(p)] for p in labels}
    return result
