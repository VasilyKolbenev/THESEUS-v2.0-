"""Post-hoc forks. Read-only with respect to the life and the preregistered score."""
from .life65 import *

def replay(swapped=False):
    state=brain.fresh()
    summary=[]
    for i,spec in enumerate(plan()['worlds'],1):
        # Exogenous clock, no read of brain.pulse in the passive world.
        word=brain.ALPHABET[(i-1)%8] if swapped else brain.pulse(state)
        p,h=sim.make(spec,word)
        m=state['model'] or brain.fit([])
        out=sim.trial(lambda panel,q:brain.decide(m,panel,q),p,h)
        feedback=dict(cal=h['cal'],miss=h['miss'],hit=out['hit'],brier=out['brier'],receipt=receipt if i>1 else None)
        brain.advance(state,m,p,out,feedback,i<=96 or (not swapped and i>144))
        receipt=h['truth'][2*out['keep']+1]
        if not swapped and i<=144:check(digest(state)==read(frame(i))['state'],'fork')
        summary.append(dict(i=i,signal=word,rule=m['split'],out=out))
    return dict(train=totals([z['out'] for z in summary[:96]]),
                transfer=totals([z['out'] for z in summary[96:144]]),
                echo=totals([z['out'] for z in summary[144:]]),last=state['model']['split'],
                traces=summary)

def upper():
    # Echo, one independent day only. With extra access to generator structure,
    # after alarm the source is either X or Y. Six equiprobable worlds.
    # Columns: test Xlive, Xpast, Ylive, Ypast, any other sample. Last item = required correction.
    cases=[(1,1,1,1,1,'-')]*2+[(1,1,0,0,0,'X'),(0,0,1,1,0,'Y'),(0,1,0,0,0,'x'),(0,0,0,1,0,'y')]
    def best(group,d):
        if not group:return 0
        if d==0:return max(Counter(x[-1] for x in group).values())
        return max(sum(best([x for x in group if x[i]==v],d-1) for v in (0,1)) for i in range(5))
    return [best(cases,d) for d in range(4)]

def audit(write=False):
    data=dict(closed=sha(STOP),source=sha(Path(__file__)),online=replay(),passive=replay(True),limit=upper())
    if write:save(OUT/'audit.json',data)
    check(read(OUT/'audit.json')==data,'audit')
    return data

if __name__=='__main__':
    import sys
    d=audit('--write' in sys.argv)
    for k in ('online','passive'):
        x=d[k]
        print(k,x['last'],x['transfer'],x['echo'])
    print('Bound with oracle',d['limit'])
