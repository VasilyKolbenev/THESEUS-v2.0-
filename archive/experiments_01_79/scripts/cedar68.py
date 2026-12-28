"""Run from ProjectNous. Replay reads the sealed policies without any API."""
import sys
from nous import cedar68 as run,measure68
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='--seal':print(run.programs(True))
    elif cmd in ('--verify','--run'):
        z=measure68.inspect(cmd=='--run',True)['summary']
        print('Age',z['end'],'head',z['head'],'balance',round(z['credits'],2))
        for label,g in z['primary']['groups'].items():
            print(label,'eligible',g['strict'],'checked in time',g['stats']['sol']['strict'],'passed',g['passed'])
        print('Repeat successes',z['replicas'],'/ 16')
    else:raise SystemExit('Use --verify to replay')
