"""Engineering check only. Run the first period through the proposed successor in a disposable copy."""
from tempfile import TemporaryDirectory
from pathlib import Path
import sys
import audit70
from nous import future70 as u,field70 as f,view70
from nous.field70 import OUT,sha,check,read,stamp
def probe(write=False):
    z,m,s,head,receipt=view70.prepare()
    current=s['identity']['previous']
    new=s['identity']['version']
    cases=f.script(z['seed'],640)[512:]
    check(cases[0]['reset'] and not s['identity']['p'] and not s['identity']['left'],'starting budget and memory')
    with TemporaryDirectory() as d:
        folder=Path(d)
        for _ in range(4):state,tail=view70.resume(32,folder)
        check(state['age']==15576 and len(tail)==128,'preview')
        data=[read(path)['outcome'] for path in sorted(folder.glob('batch-*.json'))]
    def alternative(k):
        mem=f.begin()
        rows=[]
        for t,c in enumerate(cases,513):
            a=f.intent(m.act,k,mem,c,t)
            test=a['action']&1
            fault=int(c['depth']==3)
            rows.append(f.update(mem,a,2*fault*(1-test),fault if test else -1))
        return rows
    other=alternative(current)
    check(data==alternative(new),'preview replay')
    obj=dict(parent=sha(audit70.REPORT),probe=sha(Path(__file__)),transition=sha(f.ROOT/'nous/view70.py'),
             horizon=128,first=14553,last=15576,current=current,proposed=new,
             before=f.result(other),after=f.result(data),
             changed=sum(r['action']!=q['action'] for r,q in zip(other,data,strict=True)))
    return stamp(OUT/'probe.json',obj,write,read(audit70.REPORT)['at'])
if __name__=='__main__':print(probe(sys.argv[1:]==['--record']))
