"""NOUS 04. Read-only observer view and reproducible journal."""
import json
from .experiment04 import OUT,log_row
from .freeworld import make_world,story,LENGTH,FORK,WIDTH,HEIGHT,calibration
from .motives import BASELINES,BRANCHES,COST,GAMMA
from .audit04 import violations


def cooling_probe(w,seed,trace):
    """Replay the last pause at the charger before a departure. No changes to the run."""
    turn=next((k for k in range(len(trace)-1,1,-1)
               if trace[k-2].cell==trace[k-1].cell==w.battery and trace[k].cell!=w.battery),None)
    if turn is None:
        return None
    from .freeworld import initial
    agent=initial(w,seed).mind
    for row in trace[:turn]:
        agent.memory.observe(row.cell,row.observed)
    state=trace[turn-1]
    choices=[]
    for value in range(101):
        d=agent.choose(state.cell,state.charge,value,"combined")
        choices.append((d.next_cell,d.goal))
    return dict(turn=turn,cell=state.cell,actual=state.cooling,choices=choices)


def presentation(seed,condition):
    if condition not in BASELINES+BRANCHES+("review",):
        raise ValueError("invalid experiment")
    w=make_world(seed)
    trace=story(w,seed,condition)
    moved=condition in ("moved","review")
    stats=log_row(w,seed,condition,trace)
    hit=violations(w,trace)
    seen={w.start}
    full=None
    for t,r in enumerate(trace,1):
        seen.add(r.cell)
        if len(seen)==len(w.layout.floor):
            full=t
            break
    return dict(seed=seed,condition=condition,start=w.start,floor=w.layout.floor,
                width=WIDTH,height=HEIGHT,charge=w.battery,cooling=w.coolant,
                relocation=w.replacement if moved else None,axes=calibration()[0],cost=COST,gamma=GAMMA,
                fork=FORK,length=LENGTH,metrics=stats,violations=hit,full=full,
                probe=cooling_probe(w,seed,trace) if condition=='combined' else None,
                last_move=next((k for k in range(LENGTH,0,-1) if any(trace[k-1].command)),0),
                fields=trace[0]._fields,
                history=[(s.cell,s.charge,s.cooling,s.observed,s.new,s.goal,round(s.novelty,7),
                          round(s.relief,7),round(s.options,7),round(s.utility,7),round(s.wait,7),
                          s.command) for s in trace])


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    (OUT/"free-42.json").write_text(json.dumps(presentation(42,"combined"),separators=(",",":"))+"\n",
                                   encoding="utf-8")
