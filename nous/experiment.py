"""NOUS 01: fixed simulator grid, repeatable locally without external services."""
from dataclasses import replace
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from . import store
from .mind import PRIOR, HYPOTHESES, decide, forecast, observe, self_report
from .world import stimulus, response

ROOT = Path(__file__).resolve().parents[1]
RUNS, LEARN, HOLDOUT = 100, 24, 12


def cases():
    for seed in range(RUNS):
        for i,mode in enumerate(HYPOTHESES):
            yield f"{seed:03d}-{i}", seed, mode


def future(m,seed,mode):
    trial=[]
    for step in range(LEARN, LEARN+HOLDOUT):
        cue=stimulus(seed,step)
        d=decide(m,cue)
        y=response(mode,seed,step,cue,d['command'])
        m=observe(m,cue,d['command'],y,d['probing'])
        trial.append((d,y,m.beliefs))
    return trial


def learn(data):
    db=store.connect(data)
    with db:
        for name,seed,mode in cases():
            m=store.create(db,name)
            store.advance(db,m,mode,seed,LEARN,"learning")
    db.close()


def evaluate(data):
    db=store.connect(data)
    # Predictions use the checkpoint directly. The history is not replayed for inference.
    samples={name:store.load(db,name) for name,_,_ in cases()}
    db.close()
    scores={name:0. for name in ('restored','blank','swapped')}
    states=continuations=classifications=changed=0
    by_mode={k:dict(correct=0,changed=0,count=0) for k in HYPOTHESES}
    switches=[]
    for name,seed,mode in cases():
        m=samples[name]
        # Independent reference, no file reads or interruption during learning.
        from .mind import Mind
        ref=Mind(name)
        for t in range(LEARN):
            cue=stimulus(seed,t)
            d=decide(ref,cue)
            y=response(mode,seed,t,cue,d['command'])
            ref=observe(ref,cue,d['command'],y,d['probing'])
        states+=int(m==ref)
        continuations+=int(future(ref,seed,mode)==future(m,seed,mode))
        ok=int(self_report(m)['likely']==mode)
        classifications+=ok
        unknown=replace(m,beliefs=PRIOR)
        other=samples[f"{seed:03d}-{(HYPOTHESES.index(mode)+1)%3}"]
        swapped=replace(m,beliefs=other.beliefs)
        cue=stimulus(seed,LEARN)
        diff=int(decide(m,cue)['command']!=decide(unknown,cue)['command'])
        changed+=diff
        by_mode[mode]['correct']+=ok
        by_mode[mode]['changed']+=diff
        by_mode[mode]['count']+=1
        # Freeze the state and measure both actions with identical cue and noise in each arm.
        for j,command in enumerate((-1,1)):
            y=response(mode,seed,LEARN+j,cue,command)
            for label,agent in (('restored',m),('blank',unknown),('swapped',swapped)):
                scores[label]+=(forecast(agent,cue,command)-int(y==1))**2
        # Hidden change of actuator. An isolated alternate continuation.
        next_mode=HYPOTHESES[(HYPOTHESES.index(mode)+1)%3]
        for j in range(1,25):
            t=LEARN+j-1
            cue=stimulus(seed,t)
            d=decide(m,cue)
            y=response(next_mode,seed,t,cue,d['command'])
            m=observe(m,cue,d['command'],y,d['probing'])
            if self_report(m)['likely']==next_mode:
                switches.append(j)
                break
    total=RUNS*len(HYPOTHESES)
    return dict(timestamp=datetime.now(timezone.utc).isoformat(timespec='seconds'),
        episodes=total,learn=LEARN,holdout=HOLDOUT,states=states,continuations=continuations,
        correct=classifications,changed=changed,by_mode=by_mode,
        brier={k:round(v/(total*2),6) for k,v in scores.items()},
        adapted=len(switches),adapt_limit=24)


def launch():
    with tempfile.TemporaryDirectory(prefix="nous01-") as tmp:
        path=Path(tmp)/"test.sqlite"
        def child(stage):
            return json.loads(subprocess.check_output(
                [sys.executable,"-B","-m","nous.experiment",stage,str(path)],
                cwd=ROOT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0)))
        a=child("learn")
        b=child("evaluate")
    report=b['result']
    report.update(writer_pid=a['pid'],reader_pid=b['pid'])
    if report['states']!=report['episodes'] or report['continuations']!=report['episodes']:
        raise RuntimeError("Разрыв траектории после восстановления")
    where=ROOT/'results'/'experiment-01.json'
    where.parent.mkdir(exist_ok=True)
    temp=where.with_suffix('.tmp')
    temp.write_text(json.dumps(report,indent=2),encoding="utf-8")
    temp.replace(where)
    print(json.dumps(report, indent=2))


if __name__=="__main__":
    if len(sys.argv)==1:
        launch()
    else:
        stage,path=sys.argv[1:]
        run={'learn':learn,'evaluate':evaluate}[stage]
        print(json.dumps(dict(pid=os.getpid(),result=run(path))))
