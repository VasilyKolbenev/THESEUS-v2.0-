"""NOUS 17. External state, isolated observations and simultaneous market clearing.
The environment never selects a participant's order, goal or occupation.
"""
from pathlib import Path
import json
from random import Random
from copy import deepcopy
from .atlas import HOME,CITIES,network,inheritance,validate
from .economy_data import FILE
from .core2 import Models
from .foresight import mix

REG=json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {"regions":{},"towns":{}}
GOODS='FTE'
PEOPLE=range(4)
PAST=['запасы','прогноз','взаимопомощь','отдых']
ROOT=FILE.parents[1]
SOL=ROOT/'results'/'sol-17.json'
TEXT=('goal','next','note','basis')
def product(town):
    return REG['regions'][REG['towns'][town]]['yield']

def check_action(a):
    if not isinstance(a,dict) or set(a)!={'job','sell','buy','forecast',*TEXT}:raise ValueError('schema')
    for key in ('job','sell','buy'):
        if a[key] not in list(GOODS+('' if key=='job' else 'X')): raise ValueError(key)
    if any(type(a[k]) is not str or len(a[k])>240 for k in TEXT):raise ValueError('text')
    p=a['forecast']
    if p is not None and (not isinstance(p,list) or len(p)!=3 or any(type(n)!=int or not 0<=n<=1000 for n in p)):
        raise ValueError('forecast')

def initial(i):
    w,trust,_,_=inheritance()[i]
    return dict(preference=PAST[i],prior=list(w),trust=[round(v,2) for v in trust],
                goal='',plan='',episodes=[],market=[[0,0] for _ in GOODS],errors=[0.]*3)

class World:
    def __init__(self,seed=42,homes=HOME):
        validate(seed,homes,None)
        self.seed=seed
        self.homes=list(homes)
        self.routes=network(tuple(homes))
        self.stock=[[10]*3 for _ in PEOPLE]
        self.wallet=[18]*4
        self.minds=[initial(i) for i in PEOPLE]
        self.news=[]
        self.days=[]
        self.trips=[]
        self.tot=dict(sent=0,delivered=0,turnover=0,short=0,missing=0)
        self.balance=[40]*3
        self.round=0

    def observe(self,i,memory=True):
        m=self.minds[i]
        city=self.homes[i]
        x=dict(actor=i+1,city=CITIES[city]['name'],cycle=self.round+1,stock=list(self.stock[i]),
               cash=self.wallet[i],output=product(city),public=deepcopy(self.news))
        if memory:
            x['self']=dict(value=m['preference'],trust=m['trust'].copy(),goal=m['goal'],plan=m['plan'],
                recent=deepcopy(m['episodes'][-2:]),buySuccess=[round(Models.rate(pair),2) for pair in m['market']],
                bias=[round(z,2) for z in m['errors']])
        return x

    def run(self,orders,mode='open',memory=True):
        if mode not in ('open','closed') or len(orders)!=4:raise ValueError('mode')
        for a in orders:check_action(a)
        start=len(self.days)+1
        obs=[self.observe(i,memory) for i in PEOPLE]
        sent=[None]*4
        bought=[None]*4
        errors=[[] for _ in PEOPLE]
        candidates=[]
        for i,a in enumerate(orders):
            k=GOODS.index(a['job'])
            gain=obs[i]['output'][k]
            self.stock[i][k]+=gain
            self.balance[k]+=gain
            if a['sell']!='X' and self.stock[i][GOODS.index(a['sell'])]<6:errors[i].append('нет партии на складе')
            if a['buy']!='X' and self.wallet[i]<6:errors[i].append('недостаточно монет')
        for i,a in enumerate(orders):
            if a['sell']=='X' or self.stock[i][GOODS.index(a['sell'])]<6:continue
            for j,b in enumerate(orders):
                if i!=j and a['sell']==b['buy'] and self.wallet[j]>=6:candidates.append((i,j))
        # Lottery only for competing compatible orders. No seller or buyer repeats.
        Random(self.seed*1000+self.round).shuffle(candidates)
        for i,j in candidates if mode=='open' else []:
            if sent[i] is not None or bought[j] is not None:continue
            sent[i],bought[j]=j,i
            g=orders[i]['sell']
            self.stock[i][GOODS.index(g)]-=6
            self.wallet[i]+=6
            self.wallet[j]-=6
            self.tot['turnover']+=6
            self.tot['sent']+=1
            self.trips.append(dict(day=start,eta=start+self.routes[i,j]['direct'],src=i,dst=j,
                                   good=g,qty=6,price=6,route=0,broken=False))
        self.news=[dict(actor=i+1,sell=a['sell'],buy=a['buy'],note=a['note']) for i,a in enumerate(orders)]
        self.round+=1
        for day in range(start,start+6):
            receipts=[t for t in self.trips if t['eta']==day]
            for t in receipts:self.stock[t['dst']][GOODS.index(t['good'])]+=t['qty']
            self.tot['delivered']+=len(receipts)
            cargo=[t for t in self.trips if t['eta']>day]
            moves=[]
            for i,a in enumerate(orders):
                missing=[]
                for k,g in enumerate(GOODS):
                    if self.stock[i][k]:
                        self.stock[i][k]-=1
                        self.balance[k]-=1
                    else:missing.append(g)
                self.tot['short']+=int(bool(missing))
                self.tot['missing']+=len(missing)
                moves.append(dict(i=i,action=a,stock=self.stock[i].copy(),missing=len(missing),lack=missing,
                                  cash=self.wallet[i],sold=sent[i],bought=bought[i],rejected=errors[i],
                                  levelEnd=0,obs=obs[i]))
            assert sum(self.wallet)==72 and min(self.wallet)>=0
            assert self.tot['sent']==self.tot['delivered']+len(cargo)
            for k,g in enumerate(GOODS):
                assert min(s[k] for s in self.stock)>=0
                assert sum(s[k] for s in self.stock)+sum(t['qty'] for t in cargo if t['good']==g)==self.balance[k]
            self.days.append(dict(day=day,cycle=self.round,cargo=cargo,receipts=receipts,
                             moves=moves,totals=self.tot.copy()))
        for i,a in enumerate(orders):
            m=self.minds[i]
            p=a['forecast']
            delta=None if p is None else [x-y for x,y in zip(self.stock[i],p)]
            if delta is not None:
                m['errors']=[mix(x,y,.5) for x,y in zip(m['errors'],delta)]
            if a['buy']!='X':
                stat=m['market'][GOODS.index(a['buy'])]
                stat[0]+=1
                stat[1]+=int(bought[i]!=None)
            m['goal'],m['plan']=a['goal'],a['next']
            event=dict(cycle=self.round,choice=a['job']+a['sell']+a['buy'],forecast=p,actual=list(self.stock[i]),
                       delta=delta,soldTo=None if sent[i]==None else sent[i]+1,
                       boughtFrom=None if bought[i]==None else bought[i]+1,
                       delivered=[t['good'] for t in self.trips if t['dst']==i and start<=t['eta']<start+6])
            m['episodes'].append(event)
            self.days[-1]['moves'][i]['feedback']=event
        return self.days[-6:]

    def result(self,brain):
        return dict(schema='nous-economy-1',brain=brain,homes=self.homes,seed=self.seed,
                    paths=list(self.routes.values()),days=self.days,minds=self.minds)

def replay(rounds,mode='open',blind=False):
    w=World()
    for n,orders in enumerate(rounds):w.run(orders,mode,not (blind and n>0))
    return w

if __name__=='__main__':
    import sys
    rounds=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else SOL).read_text(encoding='utf-8'))
    w=replay(rounds)
    print(w.tot,w.wallet,w.stock)
    print([(t['src']+1,t['dst']+1,t['good'],t['eta']) for t in w.trips])
    if len(sys.argv)>2:
        out=ROOT/'runtime'/'sol-17'
        out.mkdir(exist_ok=True)
        for i in PEOPLE:
            for mode in ('full','now'):
                obs=w.observe(i,mode=='full')
                (out/f'{w.round+1}-{i+1}-{mode}.json').write_text(json.dumps(obs,ensure_ascii=False),encoding='utf-8')
