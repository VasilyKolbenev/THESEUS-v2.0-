"""Reproduce the recorded decisions without calling any external models."""
import sys
from nous import future70 as u
from nous.field70 import check,LOCK,STOP
if __name__=='__main__':
    check(sys.argv[1:] in (['--verify'],['--run']),'use --verify or --run')
    write=sys.argv[1]=='--run'
    if write:check(not LOCK.exists() and not STOP.exists(),'already locked')
    play=u.run(write)
    for i,c in play['players'].items():
        print(i,c['choice'],c['answers'],c['passed'],c['lifeWin'],c['other'],c['changed'],c['versus'])
        for key in ('trial','life'):
            print(key,[(x['name'],x['rank'],x['net']) for x in c[key]])
    print('Recorded' if write else 'Verified',play['summary']['head'])
