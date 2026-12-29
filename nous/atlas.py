"""NOUS Atlas. Deterministic simultaneous decisions and time-of-flight receipts."""
from functools import lru_cache
import json
from math import asin,ceil,cos,exp,hypot,log2,radians,sin,sqrt
from random import Random

from .atlas_data import TOWNS
from .experiment16 import OUT,IDS,TYPES,PEERS,check
from .trade import Trader

DAYS=120
HOME=(0,54,3,14)
CUTS=("block","dark","crop","reset")
CITIES=json.loads(TOWNS.read_text(encoding="utf-8")) if TOWNS.exists() else []
WORK,LOOK,SHIP,REST,BUILD=range(5)
UPGRADES=("greenhouse","store","post")


@lru_cache(maxsize=1)
def inheritance():
    # Keep immutable coefficients only. No run writes back into a previous life.
    agents=[]
    for name in TYPES:
        a=Trader.restore((OUT/f"trade-42-{name}.json").read_text(encoding="utf-8"))
        agents.append((tuple(a.gift.w),tuple(a.values[:4]),tuple(a.old),tuple(a.read)))
    return tuple(agents)


def distance(a,b):
    lat1,lat2=map(radians,(a["lat"],b["lat"]))
    dlon=radians(b["lon"]-a["lon"])
    z=sin((lat2-lat1)/2)**2+cos(lat1)*cos(lat2)*sin(dlon/2)**2
    return max(1,round(12742.0176*asin(sqrt(min(1,z)))))


def demand(town):
    return min(7,max(2,round(2+log2(1+town["pop"]/100000)/1.45)))


@lru_cache(maxsize=128)
def network(homes):
    bases=[CITIES[k] for k in homes]
    others=[t for t in CITIES if t['id'] not in homes]
    links={}
    for i,a in enumerate(bases):
        for j in range(i+1,4):
            b=bases[j]
            x,y=(a['x']+b['x'])/2,(a['y']+b['y'])/2
            mid=min(others,key=lambda t:hypot(x-t["x"],y-t["y"]))
            km=distance(a,b)
            left,right=distance(a,mid),distance(mid,b)
            for s,t,first in ((i,j,left),(j,i,right)):
                links[s,t]=dict(src=s,dst=t,km=km,via=mid['id'],leg=first,detour=left+right,
                                direct=ceil(km/640),transit=ceil((left+right)/640)+1)
    return links


def choose(scores,draw):
    m=max(x for x in scores if x is not None)
    mass=[0 if x is None else exp(x-m) for x in scores]
    probs=[x/sum(mass) for x in mass]
    last=0
    for i,v in enumerate(probs):
        if v:
            last=i
        draw-=v
        if draw<0:
            return i,probs
    return last,probs


class Resident:
    def __init__(self,index,city,prior):
        self.i=index
        self.city=city
        self.w,self.trust,self.send,self.read=prior
        self.food=11
        self.cap=18
        self.power=7
        self.level=0
        self.need=demand(city)
        self.insight=0
        self.quality=[.88,.65]
        self.deficit=0
        self.count=0

    def harvest(self,d,weather,shock):
        # Fictional supply curve. North and high terrain increase the seasonal penalty.
        cold=max(0,(self.city['lat']-48)/15)+max(0,self.city['h'])/1500
        season=cos(2*3.141592653589793*(d-60)/120)
        output=round(4.0+season*.95-cold*.68+weather)+int(self.level>=1)
        return 0 if shock else max(0,output)

    def plan(self,obs,links,draw,coin):
        i=self.i
        def rating(j):
            return 3*obs[j]+.29*self.trust[j]-links[i,j]["km"]/4000
        peer=max(PEERS[i],key=rating)
        gap=int(obs[peer])
        w=self.w
        surplus=self.food-self.need
        # The old policy supplies a prior. Physiology and feasibility are new.
        scores=[.53*w[0]+1.45-.30*surplus if self.power>=2 and self.food<self.cap else None,
                .51*w[1]+.3-1.6*int(self.insight>0) if self.power>=1 else None,
                .7*w[2]+w[4]*gap+.42*w[5]+gap*1.65-1.5+min(1.7,.19*surplus)
                if self.food>=3 and self.power>=1 else None,
                .62*w[3]+max(0,4-self.power)*1.12-.45,
                .25+.36*surplus+.36*int(self.level==0)
                if self.level<3 and self.food>=6 and self.power>=2 else None]
        action,p=choose(scores,draw)
        info=links[i,peer]
        times=[max(1,v-int(self.level==3)) for v in (info['direct'],info['transit'])]
        route,q=choose([4.3*prob-.36*t for prob,t in zip(self.quality,times)],coin)
        return dict(i=i,stock=self.food,energy=self.power,need=self.need,level=self.level,
                    capacity=self.cap,scan=self.insight,seen=obs,peer=peer,request=gap,
                    chance=[round(v,6) for v in p],choice=action,draw=round(draw,8),
                    rates=[round(x,4) for x in self.quality],route=route if action==SHIP else None,
                    alternate=round(q[1],6),times=times,missing=self.deficit)

    def work(self,r):
        a=r["choice"]
        self.insight=max(0,self.insight-1)
        if a==WORK:
            self.food=min(self.cap,self.food+5)
            self.power-=2
        elif a==LOOK:
            self.food=min(self.cap,self.food+1)
            self.power-=1
            self.insight=3
        elif a==SHIP:
            self.food-=3
            self.power-=1
            self.count+=1
        elif a==REST:
            self.power=min(8,self.power+4)
        else:
            self.food-=4
            self.power-=2
            self.level+=1
            if self.level==2:
                self.cap+=8
        r.update(end=self.food,levelEnd=self.level,charge=self.power)
        assert 0<=self.food<=self.cap and 0<=self.power<=8


def validate(seed,homes,cut):
    check(seed)
    if (not isinstance(homes,(list,tuple)) or len(homes)!=4 or
            any(type(i) is not int or not 0<=i<len(CITIES) for i in homes) or len(set(homes))!=4):
        raise ValueError("four unique towns")
    if cut is not None and (not isinstance(cut,dict) or set(cut)!={"kind","agent","day"} or
        cut['kind'] not in CUTS or type(cut['agent']) is not int or cut['agent'] not in IDS or
        type(cut['day']) is not int or not 1<=cut['day']<=DAYS):
        raise ValueError("intervention")


def simulate(seed=42,homes=HOME,cut=None):
    validate(seed,homes,cut)
    agents=[Resident(i,CITIES[k],inheritance()[i]) for i,k in enumerate(homes)]
    links=network(tuple(homes))
    # Each source consumes exactly the same number of draws, including on idle days.
    rng={key:Random(f"atlas/v1/{seed}/{key}") for key in ("climate","acts","paths","noise")}
    log=[]
    cargo=[]
    totals=dict(sent=0,delivered=0,lost=0,waste=0,short=0,builds=0)
    for d in range(1,DAYS+1):
        active=cut is not None and d>=cut["day"]
        actor=cut["agent"] if active else None
        mode=cut["kind"] if active else None
        if mode=="reset" and d==cut["day"]:
            agents[actor].trust=(0.,)*4
            agents[actor].w=(0.,)*6
            agents[actor].quality=[.88,.65]
        arrivals=[0]*4
        receipts=[]
        flying=[]
        for box in cargo:
            if box['eta']!=d:
                flying.append(box)
                continue
            source=agents[box["src"]]
            route=box["route"]
            success=not box["broken"]
            if success:
                arrivals[box["dst"]]+=3
                totals["delivered"]+=3
            else:
                totals["lost"]+=3
            visible=not (mode=="dark" and source.i==actor and box["day"]>=cut["day"])
            if visible:
                source.quality[route]+=.42*(int(success)-source.quality[route])
            receipts.append(dict(src=source.i,dst=box['dst'],day=box['day'],route=route,
                                 success=success,seen=visible))
        cargo=flying
        weather=[]
        for i,a in enumerate(agents):
            shock=mode=="crop" and actor==i and d<cut["day"]+12
            harvest=a.harvest(d,rng["climate"].randint(-2,2),shock)
            available=a.food+harvest+arrivals[i]
            totals["waste"]+=max(available-a.cap,0)
            a.food=min(a.cap,available)
            a.deficit=max(0,a.need-a.food)
            a.food=max(0,a.food-a.need)
            totals["short"]+=int(a.deficit>0)
            weather.append(harvest)
        requests=[int(a.food<a.need) for a in agents]
        moves=[]
        for i,a in enumerate(agents):
            seen=[None]*4
            for j in PEERS[i]:
                noise=rng["noise"].random()
                if a.insight:
                    seen[j]=requests[j]
                else:
                    symbol=agents[j].send[requests[j]]
                    seen[j]=a.read[symbol^int(noise<.12)]
            r=a.plan(seen,links,rng["acts"].random(),rng["paths"].random())
            r.update(income=weather[i],received=arrivals[i],asking=requests[i])
            moves.append(r)
        for i,(a,r) in enumerate(zip(agents,moves)):
            a.work(r)
            if r["choice"]==BUILD:
                totals["builds"]+=1
            if r["choice"]==SHIP:
                via=r["route"]
                broken=actor==i and mode in ("block","dark") and via==0
                cargo.append(dict(day=d,eta=d+r["times"][via],src=i,dst=r["peer"],
                                  route=via,broken=broken))
                totals["sent"]+=3
        assert totals["sent"]==totals["delivered"]+totals["lost"]+3*len(cargo)
        log.append(dict(day=d,moves=moves,receipts=receipts,cargo=cargo.copy(),totals=totals.copy()))
    priors=[dict(w=list(w),trust=list(t),send=list(s),read=list(r)) for w,t,s,r in inheritance()]
    return dict(schema="nous-atlas-1",seed=seed,homes=list(homes),cut=cut,paths=list(links.values()),
                priors=priors,days=log)
