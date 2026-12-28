"""NOUS 16. Replicate, remove incentives, swap the old policy, prolong costs."""
from concurrent.futures import ProcessPoolExecutor
from random import Random

from .experiment16 import (Market,PHASE,IDS,ChoiceRule,avg,aggregate,donation,trust,
                            residents,write_results)
from .experiment14 import vector,priced,SEND

FIRST,GROUPS,EXTRA=83000,60,1200


def branch(seed,minds,arm):
    room=Market(seed,minds)
    a=room.people
    if arm=="swap":
        a[0].gift,a[2].gift=a[2].gift,a[0].gift
    elif arm=="reset":
        for trader in a:
            trader.gift=ChoiceRule()
    end=room.run(blind=arm=="blind",flat=arm=="flat")[-1]
    return room,end


def signature(room):
    return [(v.values,v.advice,v.chances) for v in room.people]


def trial(seed):
    minds=residents(seed)
    main,end=branch(seed,minds,"base")
    _,blind=branch(seed,minds,"blind")
    _,flat=branch(seed,minds,"flat")
    swapped,exchange=branch(seed,minds,"swap")
    blank,reset=branch(seed,minds,"reset")
    assert signature(swapped)==signature(main)==signature(blank)
    a=main.people
    for trader in a:
        trader.values=[0.]*5
    erased,_=trust(a,main.ports,True)
    base=end["signals"]["switch"]
    def delta(other):
        return None if base is None else base-other
    noisy=blind["signals"]["switch"]
    fixed=flat["signals"]["switch"]
    donor=a[2]
    before=donation(donor.gift)
    mode=vector(donor.gift,1,priced(SEND,1))
    top=int(mode[SEND]>max(x for k,x in enumerate(mode) if k!=SEND))
    rng=Random(f"16/additional/{seed}")
    paid=sum(donor.cover(rng.random()) for _ in range(EXTRA))
    after=donation(donor.gift)
    total=main.count["aid"]
    return dict(seed=seed,trust=end["trust"]["gap"],erased=erased["gap"],
                trust_gain=end["trust"]["gap"]-erased["gap"],switch=base,
                noisy=noisy,fixed=fixed,noise_loss=delta(noisy),removed=delta(fixed),
                donations=total,neutral=blank.count["aid"],aid_loss=total-blank.count["aid"],
                paid0=a[0].paid,paid2=end["gifts"][2]["paid"],
                moved0=swapped.people[0].paid,moved2=swapped.people[2].paid,
                move_gain=swapped.people[0].paid-a[0].paid,
                move_loss=end["gifts"][2]["paid"]-swapped.people[2].paid,
                neutral_end=avg(z["yes"][1] for z in reset["gifts"]),
                before=before,after=after,decline=before-after,top=top,
                free=end["gifts"][2]["yes"][0],double=end["gifts"][2]["yes"][2],
                four=end["gifts"][2]["yes"][3],no_signal=end["gifts"][2]["no"][1],
                paid_extra=paid/EXTRA,free_after=donation(donor.gift,1,0))


def summary(rows):
    r=aggregate(rows,FIRST,GROUPS,"16/independent")
    def gain(k):
        lo=r["tests"][k][1]
        return lo is not None and lo>0
    r["criteria"]=dict(memory=gain("trust_gain"),private=gain("noise_loss"),
        tariff=gain("removed"),migration=gain("move_gain") and gain("move_loss") and gain("aid_loss"),
        persistence=r["means"]["after"]>=.5)
    return r


def series():
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(trial,range(FIRST,FIRST+GROUPS)))
    result=summary(rows)
    write_results("audit-16",rows,result)
    print(result["criteria"],result["means"])


if __name__=="__main__":
    series()
