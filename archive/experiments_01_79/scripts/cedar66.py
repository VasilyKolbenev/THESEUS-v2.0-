from nous import cedar66
import argparse

if __name__=='__main__':
    p=argparse.ArgumentParser()
    group=p.add_mutually_exclusive_group()
    for flag in ('prepare','run','verify'):group.add_argument('--'+flag,action='store_true')
    a=p.parse_args()
    if a.prepare:cedar66.prepare()
    else:
        z=cedar66.reproduce(a.run)
        print(z['head'],z['summary']['criteria'])
