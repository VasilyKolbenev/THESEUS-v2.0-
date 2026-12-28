"""NOUS 15. Responsive ports, mechanical twins, cross-play and contact."""
from concurrent.futures import ProcessPoolExecutor
from random import Random
from .experiment15 import (trained,KNOWN,NEW,avg,interval,write_results,
                           rules,EMIT,RECEIVE,Room,evaluate,SocialNous)

FIRST,GROUPS,EXTRA=81000,60,2400


class Detector:
    def __init__(self):
        self.rows=[[[0,0],[0,0]] for _ in range(3)]

    def see(self,sign,reactions):
        for row,answer in zip(self.rows,reactions,strict=True):
            row[sign][answer]+=1

    def strength(self,port):
        a,b=self.rows[port]
        return abs(a[1]/sum(a)-b[1]/sum(b))

    def select(self,ports):
        return max(sorted(ports),key=self.strength)


def probe(a,rng):
    # Intervention sequence is prescribed. Port numbers are hidden from the scorer.
    twin=[a.act_binary(RECEIVE,s) for s in (0,1)]
    signs=[0,1]*24
    rng.shuffle(signs)
    tape=[a.act_binary(RECEIVE,s) for s in signs]
    rng.shuffle(tape)
    live,record,copy=rng.sample(range(3),3)
    observer=Detector()
    for s,recorded in zip(signs,tape,strict=True):
        response=[None]*3
        response[live]=a.act_binary(RECEIVE,s)
        response[record]=recorded
        response[copy]=twin[s]
        assert response[live]==response[copy]
        observer.see(s,response)
    return (observer.select((live,record))==live,observer.select((live,copy))==live,
            observer.strength(live)==observer.strength(copy))


def convention(code):
    rows={tuple(rule) for c in code for rule in c.values()}
    if len(rows)==1 and (0,1) in rows:
        return 1
    if len(rows)==1 and (1,0) in rows:
        return -1
    return 0


def extend(room,seed,all_links):
    people=[SocialNous.restore_social(a.store_social()) for a in room.people]
    branch=Room(seed,people)
    branch.prepare()
    rng=Random(f"15/continue/{seed}")
    schedule=KNOWN+NEW if all_links else KNOWN
    for t in range(EXTRA):
        for i,j in schedule[t%len(schedule)]:
            x,_,y,*_=branch.challenge(i,j,rng)
            a,b=people[i],people[j]
            s=a.act_binary(EMIT,x,rng.random())
            u=b.act_binary(RECEIVE,s,rng.random())
            a.reinforce(EMIT,x,s,int(u==y))
            b.reinforce(RECEIVE,s,u,int(u==y))
    score,_=evaluate(branch,Random(f"15/retention/{seed}"),NEW)
    return score["pair"],int(bool(convention(rules(people))))


def trial(seed):
    room,_,_,_=trained(seed)
    code=rules(room.people)
    rng=Random(f"15/probe/{seed}")
    trials=[probe(room.people[j],rng) for schedule in KNOWN+NEW for i,j in schedule]
    baseline,_=evaluate(room,Random(f"15/known/{seed}"),KNOWN)
    held,_=evaluate(room,Random(f"15/new/{seed}"),NEW)
    restricted,r_all=extend(room,seed,False)
    broad,b_all=extend(room,seed,True)
    # Store counts per receiving port and symbol for exact paired cross-play.
    rng=Random(f"15/known/{seed}")
    cells=[[[0,0] for _ in range(2)] for _ in range(4)]
    for t in range(1200):
        for i,j in KNOWN[t%len(KNOWN)]:
            x,_,y,*_=room.challenge(i,j,rng)
            cells[j][code[i]["send"][x]][y]+=1
    row=dict(seed=seed,live=avg(x[0] for x in trials),vs_copy=avg(x[1] for x in trials),
             same=avg(x[2] for x in trials),direction=convention(code),
             known=baseline["pair"],held=held["pair"],restricted=restricted,broad=broad,
             effect=broad-restricted,restricted_all=r_all,broad_all=b_all)
    return row,cells,code


def accuracy(cells,code):
    return sum(row[code[j]["read"][s]] for j,port in enumerate(cells)
               for s,row in enumerate(port))/2400


def cross(raw):
    rows=[]
    for i,(record,cells,code) in enumerate(raw):
        assert accuracy(cells,code)==record["known"]
        x=accuracy(cells,raw[i^1][2])
        rows.append(dict(record,cross=x,loss=record["known"]-x))
    return rows


def summary(rows):
    assert [r["seed"] for r in rows]==list(range(FIRST,FIRST+GROUPS))
    m={k:avg(r[k] for r in rows) for k in rows[0] if k not in ("seed","direction")}
    rng=Random("15/audit")
    tests={}
    for k in m:
        xs=[r[k] for r in rows]
        if k in ("cross","loss"):
            xs=[(a+b)/2 for a,b in zip(xs[::2],xs[1::2],strict=True)]
        tests[k]=interval(xs,rng)
    return dict(n=len(rows),means=m,tests=tests,
                direct=sum(r["direction"]==1 for r in rows),
                reverse=sum(r["direction"]==-1 for r in rows),
                criteria=dict(replay=m["live"]>=.80,twin=.40<=m["vs_copy"]<=.60 and m["same"]==1,
                              contact=tests["effect"][1]>0))


def series():
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=cross(list(pool.map(trial,range(FIRST,FIRST+GROUPS))))
    result=summary(rows)
    write_results("audit-15",rows,result)
    print(result["criteria"],result["means"],result["direct"],result["reverse"])


if __name__=="__main__":
    series()
