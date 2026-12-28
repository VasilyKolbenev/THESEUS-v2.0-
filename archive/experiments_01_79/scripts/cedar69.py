from nous import review69 as review,future69
import sys
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='--plan':review.prepare()
    elif cmd=='--decide':
        l,_=review.decide(True)
        print('Locked',l['main'],l['selection']['proposal'],flush=True)
    elif cmd in ('--verify','--run'):
        l,fns=review.decide()
        d=future69.run(review.plan(),l,fns,cmd=='--run',True)['summary']
        print('Age',d['end'],'head',d['head'],'balance',round(d['credits'],2))
        print(d['primary']['criteria'],d['replicas'],'/16')
    else:raise SystemExit('Use --verify to replay')
