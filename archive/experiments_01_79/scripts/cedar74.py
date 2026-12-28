"""CLI for the day shift, blinded handover and replay."""
import sys
from nous import station74 as w, archive74 as a, measure74 as m
def main(argv):
    cmd,*args=argv
    if cmd=='--plan':
        a.plan(True)
        print(a.sha(a.PLAN))
    elif cmd in ('start','panel'):
        z=a.plan()
        for arg in args:
            i,sep,raw=arg.partition(':')
            print(i,a.begin(z,i,cmd,raw)['answer'] if sep else
                  w.dawn(z['pairs'][i[0]],int(i[1])) if cmd=='start' else
                  w.panel(z['pairs'][i[0]],int(i[1]),a.begin(z,i,'start')['answer']))
    elif cmd=='--grid':
        g=a.grid(True)
        print(g['links'])
    elif cmd=='--local':a.local()
    elif cmd=='dusk':
        g=a.grid()
        for arg in args:
            j,sep,raw=arg.partition(':')
            job=g['jobs'][j]
            print(j,job['reader'],a.receive(g,j,job['reader'],raw)['answer'] if sep else job['prompt'])
    elif cmd in ('--verify','--close'):
        out=m.close(cmd=='--close')
        for v in out['rows']:
            print(v['id'],v['reader'],v['truth'],{k:r['answer'] for k,r in v['arms'].items()})
        print(a.sha(a.STOP))
    else:raise ValueError(cmd)
if __name__=='__main__':main(sys.argv[1:])
