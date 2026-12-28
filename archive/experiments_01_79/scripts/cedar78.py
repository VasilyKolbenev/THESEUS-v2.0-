"""Reproduce the two sealed forecasts without new LLM calls."""
import argparse
from nous import station78 as s, measure78 as m

def main():
    parser=argparse.ArgumentParser()
    group=parser.add_mutually_exclusive_group(required=True)
    for k in ('plan','first','batch','close','verify'):
        group.add_argument('--'+k,action='store_true')
    args=parser.parse_args()
    if args.plan or args.first:
        if args.first:s.lock('first',True)
        z=s.plan(args.plan)
        print('Plan',s.sha(s.PLAN))
        for i in s.IDS:print(i,z['screens'][i]['first' if args.plan else 'batch'])
    elif args.batch:
        s.lock('batch',True)
        print(s.probes())
    else:
        d=m.close(args.close)
        for r in d['rows']:
            print(r['id'], 'hidden',r['main']['agent'],'pass',r['primary'],'batch',r['hit'],'novel',r['novel'],'pass',r['generalized'])
        print('OK',s.sha(s.OUT/'closed.json'))

if __name__=='__main__':main()
