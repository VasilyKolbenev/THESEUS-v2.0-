"""Post hoc check. Can an observer distinguish the order of the two training samples?"""
from itertools import product, combinations
from math import dist
import sys
from .kernel45 import learn
from .world45 import PRACTICE
from .station45 import OUT, get, save, need


def library():
    return {path:learn([PRACTICE[i][k] for i,k in enumerate(path)])
            for length in (0,1,2) for path in product(range(3), repeat=length)}


def decode(trace):
    # No free question, target code, author label or new response as input.
    ordered=sorted((dist(trace,t),p) for p,t in library().items())
    need(ordered[0][0]<ordered[1][0],'ambiguous')
    return list(ordered[0][1])


def inspect(write=False):
    candidates=library()
    gap=min(dist(a,b) for a,b in combinations(candidates.values(),2))
    need(gap>0,'collision')
    traces=get(OUT/'traces.json')
    paths={l:decode(t) for l,t in traces.items()}
    authors=get(OUT/'sealed.json')['authors']
    need(set(paths)==set(authors),'missing')
    out=dict(count=len(candidates),gap=gap,paths=paths,
             exact=sum(seq==authors[l]['picks'] for l,seq in paths.items()),
             first=sum(bool(seq) and seq[0]==authors[l]['goal'] for l,seq in paths.items()),
             last=sum(bool(seq) and seq[-1]==authors[l]['goal'] for l,seq in paths.items()))
    f=OUT/'readback.json'
    if write and not f.exists():
        save(f,out)
    need(get(f)==out,'readback')
    return out


if __name__=='__main__':
    print(inspect(sys.argv[1:]==['--write']))
