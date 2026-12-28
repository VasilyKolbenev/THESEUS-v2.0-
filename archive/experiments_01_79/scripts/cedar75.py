"""Paired station experiment. Print screens and record one response per fresh session."""
import sys
from nous import station75 as w, archive75 as a, measure75 as m
def main(argv):
    cmd,*args=argv
    if cmd=='--plan':
        a.plan(True)
        print(a.sha(a.PLAN))
    elif cmd in ('author','mail'):
        z=a.plan()
        for arg in args:
            i,sep,raw=arg.partition(':')
            if cmd=='author':
                if sep:
                    rec=a.turn(z,i,raw,True)
                    msg=rec['fields']['N']
                    print(i,rec['fields'],a.mailkey(rec['model'],msg) if msg!='-' else '')
                else:print(i,z['world']['lines'][i[:2]]['author'],a.turn(z,i))
            elif sep:print(i,a.letter(z,i,raw)['answer'])
            else:print(i,w.neighbor(i.split('-')[1]))
    elif cmd=='--grid':
        g=a.grid(True)
        print(len(g['jobs']),g['links'])
    elif cmd=='--local':a.local()
    elif cmd=='dusk':
        g=a.grid()
        for j in args or sorted(g['jobs']):
            j,sep,raw=j.partition(':')
            job=g['jobs'][j]
            print(j,job['reader'],a.receive(g,j,job['reader'],raw)['answer'] if sep else job['prompt'])
    elif cmd in ('--verify','--close'):
        out=m.close(cmd=='--close')
        for v in out['rows']:
            print(v['id'],v['observer'],v['truth'],[k+':'+','.join(d['answer'] for d in b['arms'].values()) for k,b in v['branches'].items()])
        print(out['stats'],a.sha(a.STOP))
    else:raise ValueError(cmd)
if __name__=='__main__':main(sys.argv[1:])
