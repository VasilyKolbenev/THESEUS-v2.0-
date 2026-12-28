import argparse
from nous import station79 as s, archive79 as ar, local79

def main():
    parser=argparse.ArgumentParser()
    group=parser.add_mutually_exclusive_group(required=True)
    for k in ('plan','local','verify'):
        group.add_argument('--'+k,action='store_true')
    args=parser.parse_args()
    if args.plan:
        ar.plan(True)
        print(s.sha(s.PLAN))
        return
    d=local79.run(args.local)
    print('Local',d['totals'],s.sha(local79.LOCAL/'closed.json'))
    for i,row in d['details'].items():
        for arm,r in row.items():
            print(i,arm,r['buy'],r['strong'],r['reactive'])
    if args.verify:
        from nous.view79 import verify
        verify()

if __name__=='__main__':main()
