"""Write-once interface for the station. --verify uses no model."""
import sys
from nous import station76 as w, archive76 as a,measure76 as m

def main(cmd,*args):
    if cmd=='--plan':
        a.plan(True)
        print(a.sha(a.PLAN))
    elif cmd=='authors':
        z=a.plan()
        for arg in args:
            key,sep,out=arg.partition(':')
            i=key[:2]
            stage=int(key[2])
            if sep:
                d=a.author(z,i,stage,out)
                print(key,d['action'],d['note'])
            else:print(key,z['base'][i]['tag'],a.author(z,i,stage,screen=True))
    elif cmd=='--grid':print(a.grid(True)['links'])
    elif cmd=='screens':
        g=a.grid()
        for j in args or sorted(g['jobs']):print(j,g['jobs'][j]['prompt'])
    elif cmd in ('sol','terra'):
        g=a.grid()
        for arg in args:
            j,s=arg.split(':')
            print(j,a.record(g,j,cmd,s)['action'])
    elif cmd=='--local':a.local()
    elif cmd in ('--verify','--close'):
        d=m.close(cmd=='--close')
        for r in d['rows']:
            print(r['id'],[t['avg'] for t in r['exams']],r['learned'],r['note'])
            for env in ('lamp','dock'):
                v=r['transfer'][env]
                print(env,[(mode,[v[mode][k]['avg'] for k in ('own','blank','swap')],v[mode]['ok']) for mode in ('same','switch','local')])
        print(d['counts'],d['success'],a.sha(a.STOP))
    else:raise ValueError(cmd)
if __name__=='__main__':main(*sys.argv[1:])
