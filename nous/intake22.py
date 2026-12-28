"""Prepare participant packets and archive inputs and decisions. No contact with external services."""
from .seat22 import *
import sys

def sync(root,groups,collect):
    for group in groups:
        for i in range(4):
            path=root/f'{group}{i+1}'
            for n,p in enumerate(series(i,group),1):
                q=path/f'q{n}.json'
                put(q,p)
                if collect:
                    dest=OUT/'raw'/path.name
                    a=load(path/f'a{n}.json')
                    check(a,p)
                    put(dest/q.name,p);put(dest/f'a{n}.json',a)
    print('archived' if collect else 'ready',groups)

if __name__=='__main__':sync(Path(sys.argv[1]),sys.argv[3:],sys.argv[2]=='collect')
