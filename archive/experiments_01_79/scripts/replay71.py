"""Receipt adapter for 3 Windows equal-time records. Original byte streams are unchanged."""
from contextlib import contextmanager
from time import time_ns,sleep
from nous import panel71 as p,measure71 as m
TIED={'sol/gy/b-resolved.json':'be78e234f5e7dd1b381eb15d65bfa8cbe9d7e6f594e3042c81dd2667618723dd',
      'sol/hz/a-resolved.json':'bb7acb2e2ad4a771c7458d3db38144f5c369bf3a0d7143c562624cb571cc4252',
      'sol/nl/b-resolved.json':'754d9e43b7ed1f09d7544410443a0c02ce422850b547c4fab8c65c593f36e25c'}
@contextmanager
def clocks():
    original=p.stamp
    def receipt(path,payload,write,after):
        name=path.relative_to(p.OUT).as_posix()
        if name in TIED:
            z=p.read(path)
            prev=path.with_name(path.name.replace('resolved','register'))
            p.check(p.sha(path)==TIED[name] and z==dict(at=after,**payload),'same-time record')
            p.check(p.sha(prev)==z['command'] and p.read(prev)['at']==after,'register order')
            return z
        if write and not path.exists() and time_ns()<=after:sleep(.005)
        return original(path,payload,write,after)
    p.stamp=receipt
    try:yield
    finally:p.stamp=original
def run(write=False):
    with clocks():return m.close(write)
if __name__=='__main__':
    import sys
    p.check(sys.argv[1:] in (['--record'],['--verify']),'option')
    run(sys.argv[1]=='--record')
