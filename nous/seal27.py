"""Seal trajectories before reading artefacts under unrelated labels."""
import sys,time
from .silence27 import CAP,OUT,PLAN,fingerprints,read,save,digest,replay

def seal():
    m=read(PLAN)
    if m['files']!=fingerprints() or m['cap']!=CAP:raise ValueError('Inputs')
    ss=m['sessions']
    if len(ss)!=16 or {(n,a) for n,a,b in ss.values()}!={(n,a) for n in range(1,5) for a in 'GCTD'}:
        raise ValueError('Design')
    if set(x.name for x in (OUT/'raw').iterdir())!=set(ss):raise ValueError('Unexpected trial')
    blinded={}
    for code,(n,a,mask) in ss.items():
        events=replay(m,code)
        if not events or not events[-1]['closed']:raise ValueError('Incomplete '+code)
        blinded[mask]=[e['note'] for e in events if e['note']]
    if len(blinded)!=16:raise ValueError('Mask')
    files={p.relative_to(OUT).as_posix():digest(p) for p in sorted((OUT/'raw').glob('*/*.json'))}
    return dict(plan=digest(PLAN),files=files,notes=dict(sorted(blinded.items())))

def verify():
    closed=read(OUT/'lock.json')
    closed.pop('at')
    if closed!=seal():raise ValueError('Lock mismatch')

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    data=seal()
    if not (OUT/'lock.json').exists():
        save(OUT/'lock.json',dict(at=time.time_ns(),**data))
    verify()
    for b,quotes in data['notes'].items():
        print(b,*quotes,sep='\n  ')
