"""NOUS 16. Private action values, old decoder and separate wallet per agent."""
from collections import deque
import json
from .preference import ChoiceRule
from .social import SocialNous
from .experiment14 import alternatives,priced,vector,SEND

SILENT,PASS=2,4
EPSILON=.18
RESCUE=alternatives(1,priced(SEND))
BASE=alternatives(1)


def distribution(row,options):
    best=max(row[k] for k in options)
    winners=[k for k in options if row[k]==best]
    return [int(k in winners)/len(winners) for k in range(len(row))]


def pick(row,options,rng):
    explore=rng.random()<EPSILON
    if explore:
        return rng.choice(options),True
    best=max(row[k] for k in options)
    winners=[k for k in options if row[k]==best]
    return (winners[0] if len(winners)==1 else rng.choice(winners)),False


class Trader:
    def __init__(self,mind):
        self.mind=mind
        self.read=mind.rule(1)
        self.old=mind.rule(0)
        self.values=[0.]*5
        self.advice=[[[[.1*int(action==self.old[x]) for action in range(3)]
                       for _ in range(2)] for x in range(2)] for _ in range(4)]
        self.gift=ChoiceRule(mind.choice_rule.w)
        self.wallet=0
        self.chances=self.paid=self.rescued=0
        self.memory=deque(maxlen=128)

    def approach(self,available,rng):
        return pick(self.values,available+(PASS,),rng)

    def signal(self,other,x,tariff,rng):
        return pick(self.advice[other][x][tariff],(0,1,SILENT),rng)

    def settle(self,other,amount):
        self.values[other]+=.08*(amount-self.values[other])
        self.wallet+=amount
        self.memory.append(("ask",other,amount))

    def credit(self,other,x,tariff,action,amount):
        q=self.advice[other][x][tariff]
        q[action]+=.18*(amount-q[action])
        self.wallet+=amount
        self.memory.append(("reply",other,x,tariff,action,amount))

    def cover(self,draw,free=False):
        offers=BASE if free else RESCUE
        p=self.gift.probabilities(offers)
        k=self.gift.select(p,draw)
        paid=int(k==SEND and not free)
        self.chances+=1
        self.paid+=paid
        self.wallet-=paid
        # Same contrast as in experiment 14. Only donor payoffs enter the update.
        self.gift.adjust(offers,p,k,0 if free else .25-paid)
        self.memory.append(("choice",k,-paid))
        return k==SEND

    def snapshot(self):
        return json.dumps(dict(schema="nous-trade-1",mind=json.loads(self.mind.store_social()),
                               values=self.values,advice=self.advice,gift=self.gift.w,
                               wallet=self.wallet,chances=self.chances,paid=self.paid,
                               rescued=self.rescued,memory=list(self.memory)),
                          allow_nan=False,separators=(",",":"))

    @classmethod
    def restore(cls,raw):
        data=json.loads(raw)
        if data.get("schema")!="nous-trade-1":
            raise ValueError("invalid trade archive")
        obj=cls(SocialNous.restore_social(json.dumps(data["mind"])))
        obj.gift=ChoiceRule(data["gift"])
        for name in ("values","advice","wallet","chances","paid","rescued"):
            setattr(obj,name,data[name])
        obj.memory.extend(tuple(x) for x in data["memory"])
        return obj


def donation(rule,gap=1,price=1):
    return vector(rule,gap,priced(SEND,price))[SEND]
