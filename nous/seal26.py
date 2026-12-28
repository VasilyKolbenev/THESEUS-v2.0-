"""Seal complete records and show only the twelve free-hour descriptions."""
from .watch26 import OUT,ARMS,IDS,digest,read,save,phase,replay,time
def seal():
    m=read(OUT/'plan.json')
    if set((i,r) for i,r,k in m['players'].values())!={(i,r) for i in IDS for r in ARMS}:
        raise ValueError('roster')
    blind={}
    for code,(i,r,k) in m['players'].items():
        s=replay(m,code)
        if phase(s):raise ValueError('still running')
        blind[k]=s['hour']
    if len(blind)!=12:raise ValueError('mask')
    files={f.relative_to(OUT).as_posix():digest(read(f)) for f in sorted((OUT/'raw').glob('*/*.json'))}
    v=dict(plan=digest(m),answers=digest(files),n=len(files),free=dict(sorted(blind.items())))
    return v
if __name__=='__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    data=seal()
    if not (OUT/'lock.json').exists():
        save(OUT/'lock.json',dict(**data,closed=time.time_ns()))
    print(data['n'],data['answers'])
    for k,item in data['free'].items():print(k,item)
