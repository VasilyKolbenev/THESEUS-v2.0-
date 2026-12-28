"""Exploratory replay. Does persistence need an accurate map of self and peers?"""
from itertools import permutations
from .judge19 import learn, novice, TARGET, PEOPLE, rebuild, OUT, put
from math import fsum

def shadow(history,source,actor=TARGET,cut=12):
    # Same concentration of evidence for pooled, faithful and swapped.
    peers=tuple(j for j in PEOPLE if j!=actor)
    m=novice()
    if source!='reset':
        for d in history[:cut]:
            tick(m,d,actor)
        for k in ('out','inc'):
            old=m[k].copy()
            if source=='pooled':
                for j in peers:m[k][j]=sum(old)/len(peers)
            else:
                if set(source)!=set(peers) or len(source)!=len(peers):raise ValueError('assignment')
                for j,u in zip(peers,source):m[k][j]=old[u]
    future=[]
    for d in history[cut:]:
        log=tick(m,d,actor)
        future.append(dict(season=d['season'],log=log))
    score={}
    for k in ('out','inc'):
        sq=[e['error']**2 for d in future for e in d['log'] if e['kind']==k]
        score[k]=round(fsum(sq)/len(sq),6)
    return dict(source=source,score=score,sequence=future)

def tick(m,d,actor):
    a=d['moves'][actor]
    return learn(m,actor,{j-1 for j in a['out']},{j-1 for j in a['inc']})

def compare(history,actor=TARGET,cut=12):
    peers=tuple(j for j in PEOPLE if j!=actor)
    return {name:shadow(history,source,actor,cut) for name,source in
            [('reset','reset'),('pooled','pooled')]+
            [('own' if perm==peers else ''.join(str(v+1) for v in perm),perm) for perm in permutations(peers)]}

if __name__=='__main__':
    _,worlds=rebuild()
    data=compare(worlds['Z'].history)
    put(OUT/'continuity.json',data)
    for k,v in data.items():print(k,v['score'])
