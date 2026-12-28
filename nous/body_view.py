"""Views for the observer. Simulator labels are added only after the learner finishes."""
from .body import POLICIES
from .body_world import world,run,owner_ids,paired,sense,LENGTH
from .body_audit import alternatives


def view(obs):
    return dict(cues=obs.cues,commands=obs.action.command,probe=obs.action.probe,
                gains=obs.action.gains,right=obs.action.right,motion=obs.motion,
                objects=[vars(x) for x in obs.inferred])


def twin_view(seed,w):
    trace,original=paired(w,"active")
    other,swapped=paired(w,"active",True)
    if trace!=other:
        raise ValueError("different twin histories")
    pair=None
    scenarios=[]
    for src in (original,swapped):
        for null in (False,True):
            pair,probes,_=sense(seed,trace,src,null)
            extended,_=alternatives(pair,probes)
            scenarios.append(dict(source=src,null=null,probes=probes,extended=extended))
    return dict(pair=pair,scenarios=scenarios,possible=[original,swapped],
                paths=[] if not pair else [[r.motion[i] for r in trace] for i in pair],
                beliefs=[] if not pair else [trace[-1].inferred[i].p for i in pair])


def presentation(seed,policy,mode,target=None,when=None):
    if policy not in POLICIES or mode not in ("transfer","steady","manual"):
        raise ValueError("invalid options")
    w=world(seed)
    if mode=="manual":
        if type(target) is not int or type(when) is not int or not 2<=when<=LENGTH:
            raise ValueError("invalid transfer")
        victim=target-1
        if victim not in owner_ids(w):
            raise ValueError("not a motor")
    else:
        if target is not None or when is not None:
            raise ValueError("unexpected manual transfer")
        victim=w.victim if mode=="transfer" else None
        when=w.switches if victim is not None else None
    trace=run(w,policy,victim,when)
    probe=alarm=None
    if victim is not None:
        channel=w.objects[victim].channel
        probe=next((k for k,r in enumerate(trace,1) if k>=when and r.action.probe==channel),None)
        if trace[when-2].inferred[victim].status=="linked":
            first=next((k for k,r in enumerate(trace,1) if k>=when and r.inferred[victim].status=="lost"),None)
            if first and probe and first>=probe:
                alarm=first
    return dict(seed=seed,policy=policy,mode=mode,when=when,victim=victim,probe=probe,
                alarm=alarm,initial=[vars(o) for o in w.objects],history=list(map(view,trace)),
                twins=twin_view(seed,w))


def save_demo():
    import json
    from pathlib import Path
    p=Path(__file__).resolve().parents[1]/"results"/"body-42.json"
    p.write_text(json.dumps(presentation(42,"active","transfer"),ensure_ascii=False)+"\n",encoding="utf-8")


if __name__=="__main__":
    save_demo()
