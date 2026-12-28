"""NOUS 08. Longitudinal identification and reciprocal interventions."""
import csv
import json
from itertools import combinations
from random import Random
from statistics import mean
from .experiment05 import OUT
from .individual import Memory,compressed,shadow,SLOTS

N=10
FIRST=66000
COUNT=40
TIMES=(0,256,2048,8192)
KINDS=("self","world","both","archive","replay","reset")
PER_SLOT=64
TOTAL=PER_SLOT*SLOTS


def cost(r,group=None):
    base=r.randint(8,63) if group is None else 8+14*group+r.randrange(14)
    return base,r.randint(2,28),r.randint(1,16)


def batteries(seed):
    rng=Random(f"08/test/{seed}")
    used=set()
    def block():
        values=[]
        for group in range(4):
            while len(values)<16*(group+1):
                p=cost(rng,group)
                if p not in used:
                    values.append(p)
                    used.add(p)
        return tuple(values)
    gallery,exam=block(),block()
    return gallery,exam,used


def event(r,used):
    p=cost(r)
    while p in used:
        p=cost(r)
    return p,r.random()<.55,r.random()<.25


def live(m,tape,keep=False):
    log=[]
    for i,(p,need,failed) in enumerate(tape):
        slot=i%SLOTS
        a=m.action(slot,p)
        m.update(slot,need,failed)
        if keep:
            log.append((slot,*p,a,int(need),int(failed)))
    return log


def answer(m,questions):
    return tuple(m.action(j,p) for j in range(SLOTS) for p in questions)


def signature(actions,anonymous=False):
    if len(actions)!=TOTAL:
        raise ValueError("incomplete battery")
    chunks=[actions[k:k+16] for k in range(0,TOTAL,16)]
    if anonymous:
        chunks=[sum(chunks[i::4],()) for i in range(4)]
    return tuple(block.count(a) for block in chunks for a in range(4))


def recognize(gallery,actions,anonymous=False):
    query=signature(actions,anonymous)
    distances=[sum((x-y)**2 for x,y in zip(query,sample,strict=True)) for sample in gallery]
    best=min(distances)
    ties=distances.count(best)
    return tuple(1/ties if value==best else 0. for value in distances)


def score(matrix):
    return mean(row[i] for i,row in enumerate(matrix))


def mismatch(a,b):
    return sum(x!=y for x,y in zip(a,b,strict=True))


def evaluate(galleries,actions):
    full=[recognize(galleries[0],x) for x in actions]
    hidden=[recognize(galleries[1],x,True) for x in actions]
    spread=mean(mismatch(a,b)/TOTAL for a,b in combinations(actions,2))
    return dict(id=score(full),style=score(hidden),spread=spread,unique=len(set(actions)),
                matrix=full,masked=hidden)


def crossing(owner,donor,new):
    left=right=other=common_change=0
    for a,b,c in zip(owner,donor,new,strict=True):
        if a==b:
            common_change+=int(a!=c)
        elif c==a:
            left+=1
        elif c==b:
            right+=1
        else:
            other+=1
    return dict(own=left,donor=right,third=other,changed_common=common_change,
                contested=left+right+other)


def characterize(seed,detail=False):
    if type(seed) is not int or not 0<=seed<=999999:
        raise ValueError("invalid cohort")
    gallery,exam,used=batteries(seed)
    minds=[Memory() for _ in range(N)]
    start=answer(minds[0],exam)
    assert all(m==minds[0] for m in minds)
    logs=[]
    for j,m in enumerate(minds):
        r=Random(f"08/life/{seed}/{j}")
        logs.append(live(m,[event(r,used) for _ in range(256)],detail))
    known=[answer(m,gallery) for m in minds]
    galleries=[[signature(z,hidden) for z in known] for hidden in (False,True)]
    original=[answer(m,exam) for m in minds]
    base=evaluate(galleries,original)
    matches=[None]*N
    pairing=Random(f"08/pair/{seed}").sample(range(N),N)
    for i,j in zip(pairing[::2],pairing[1::2]):
        matches[i],matches[j]=j,i
    transfer=[]
    shadow_errors=0
    for i,m in enumerate(minds):
        d=matches[i]
        for kind in KINDS:
            copy=m.transfer(minds[d],kind)
            new=answer(copy,exam)
            found=recognize(galleries[0],new)
            row=dict(seed=seed,owner=i,other=d,kind=kind,
                     own_id=found[i],donor_id=found[d],**crossing(original[i],original[d],new))
            transfer.append(row)
        summary=compressed(m.episodes)
        assert tuple(m.beliefs)==summary
        simple=tuple(shadow(summary,j,p) for j in range(SLOTS) for p in exam)
        shadow_errors+=mismatch(original[i],simple)
        assert answer(m.transfer(minds[d],"archive"),exam)==original[i]
        assert answer(Memory([],[],m.beliefs.copy()),exam)==original[i]
        assert answer(m.transfer(minds[d],"both"),exam)==original[d]
        assert answer(m.transfer(minds[d],"replay"),exam)==original[d]
        assert answer(m.transfer(minds[d],"reset"),exam)==start
        shuffled=m.episodes.copy()
        Random(f"08/shuffle/{seed}/{i}").shuffle(shuffled)
        assert answer(Memory.from_episodes(shuffled),exam)==original[i]
    duplicate=[Memory.from_episodes(minds[0].episodes) for _ in range(N)]
    same=[answer(m,exam) for m in duplicate]
    assert len(set(same))==1
    null=evaluate(galleries,same)
    virgin=evaluate(galleries,[start]*N)
    assert abs(null["id"]-.1)<1e-10 and abs(virgin["id"]-.1)<1e-10
    # One memory has two independent continuations; identical experience produces
    # identical actions, a later different tape can be studied separately.
    twins=[minds[j].transfer(minds[0],"both") for j in (1,2)]
    assert twins[0]==twins[1] and twins[0].counts[0] is not twins[1].counts[0]
    snapshots=[]
    stats=dict(seed=seed,shadow_errors=shadow_errors,tied=null["id"],initial=virgin["id"])
    rng=Random(f"08/shared/{seed}")
    for t in TIMES:
        if t:
            tape=[event(rng,used) for _ in range(t-last)]
            for m in minds:
                live(m,tape)
            for m in twins:
                live(m,tape)
            assert twins[0]==twins[1]==minds[0]
        answers=[answer(m,exam) for m in minds] if t else original
        frame=evaluate(galleries,answers) if t else base
        for key in ("id","style","spread","unique"):
            stats[key+str(t)]=frame[key]
        snapshot=dict(t=t,**frame)
        if detail:
            snapshot.update(actions=answers,estimates=[m.beliefs.copy() for m in minds])
        snapshots.append(snapshot)
        last=t
    result=dict(stats=stats,transfer=transfer,stages=snapshots)
    if detail:
        # Observer-only combinations. They never affect the primary random matching.
        fresh=[Memory.from_episodes([(e[0],bool(e[5]),bool(e[6])) for e in log]) for log in logs]
        mixed={}
        for i,j in combinations(range(N),2):
            for u,v in ((i,j),(j,i)):
                mixed[f"{u}-{v}"]=answer(fresh[u].transfer(fresh[v],"self"),exam)
        result.update(matches=matches,logs=logs,gallery=gallery,exam=exam,
                      virgin=start,mixed=mixed,known=known)
    return result


def summarize(groups):
    rng=Random("08/bootstrap")
    draws=[rng.choices(range(len(groups)),k=len(groups)) for _ in range(5000)]
    def ci(values):
        points=sorted(sum(map(values.__getitem__,idx))/len(groups) for idx in draws)
        return [mean(values),points[125],points[-126]]
    frames=[]
    rand=Random("08/labels")
    for pos,t in enumerate(TIMES):
        item=dict(t=t)
        for key in ("id","style","spread","unique"):
            item[key]=ci([g["stats"][key+str(t)] for g in groups])
        for key,metric in (("matrix","id"),("masked","style")):
            matrices=[g["stages"][pos][key] for g in groups]
            higher=0
            for _ in range(5000):
                total=0.
                for mat in matrices:
                    perm=rand.sample(range(N),N)
                    total+=sum(row[j] for row,j in zip(mat,perm))
                higher+=int(total/(N*len(groups))>=item[metric][0]-1e-12)
            item[metric+"_p"]=(1+higher)/5001
            item[metric+"_pass"]=item[metric][0]>.30 and item[metric][1]>.10
        frames.append(item)
    swaps={}
    for kind in KINDS:
        rows=[r for g in groups for r in g["transfer"] if r["kind"]==kind]
        swaps[kind]={key:sum(r[key] for r in rows) for key in
                     ("own","donor","third","contested","changed_common")}
        swaps[kind].update(own_id=mean(r["own_id"] for r in rows),
                           donor_id=mean(r["donor_id"] for r in rows))
    return dict(n=len(groups),stages=frames,swaps=swaps,
                shadow_errors=sum(g["stats"]["shadow_errors"] for g in groups),
                control=mean(g["stats"]["tied"] for g in groups),
                initial=mean(g["stats"]["initial"] for g in groups))


def write_data(stem,rows):
    with (OUT/(stem+".csv")).open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0],delimiter=";")
        writer.writeheader()
        writer.writerows(rows)


def series():
    data=[characterize(i) for i in range(FIRST,FIRST+COUNT)]
    result=summarize(data)
    write_data("experiment-08",[g["stats"] for g in data])
    write_data("transfers-08",[r for g in data for r in g["transfer"]])
    for name,value in (("experiment-08",result),("identity-42",characterize(42,True))):
        (OUT/(name+".json")).write_text(json.dumps(value,separators=(",",":"))+"\n",encoding="utf-8")
    print([(d["t"],d["id"][0],d["style"][0],d["spread"][0]) for d in result["stages"]])
    print("Stateless mismatches",result["shadow_errors"])


if __name__=="__main__":
    series()
