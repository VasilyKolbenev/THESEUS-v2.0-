"""Paired replay of the same self-monitoring records with the neutral instruction."""
import sys
import time
from types import FunctionType
from . import revise34 as ex
from . import monitor34 as m
from . import channel34 as ch
from . import qwen34 as q

DIR = ex.OUT/'reread'


def inputs():
    files = [ex.ROOT/v for v in ('PROTOCOL-34F.md','nous/reread34.py')]
    return {f.relative_to(ex.ROOT).as_posix():ex.digest(f)
            for f in files+sorted(m.DIR.glob('*.json'))+[ch.DIR/'plan.json']}


def run():
    ex.check(all(v['passed'] for v in ch.verify()['preflight']['neutral'].values()),'Calibration')
    m.verify()
    if not (DIR/'plan.json').exists():
        ex.save(DIR/'plan.json',dict(at=time.time_ns(),files=inputs()))
    ex.check(ex.read(DIR/'plan.json')['files']==inputs(),'Lock')
    net=q.model()
    choose = FunctionType(q.choose.__code__,dict(q.choose.__globals__,question=ch.neutral))
    for r in m.trials():
        dest = DIR/(r['name']+'.json')
        if not dest.exists():
            ans = choose(net,r['screen'],'AB')
            ex.save(dest,dict(at=time.time_ns(),answer=ans,**r))


def verify():
    p = ex.read(DIR/'plan.json')
    ex.check(inputs()==p['files'],'Recheck data')
    for r in m.trials():
        row=ex.read(DIR/(r['name']+'.json'))
        ex.check(row['at']>=p['at'] and row['screen']==ex.read(m.DIR/(r['name']+'.json'))['screen'],'Recheck pairing')
    # Reuse the same decision rule with the second set of files.
    return FunctionType(m.verify.__code__,dict(m.verify.__globals__,DIR=DIR,lock=inputs))()


if __name__ == '__main__':
    if '--run' in sys.argv:
        run()
    print(verify()['stats'])
