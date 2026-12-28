"""NOUS 14. Separate a learned choice distribution from recent outcomes."""
from collections import deque
from math import exp,fsum
from typing import NamedTuple
import json
from .inquiry import InquiryNous


class Offer(NamedTuple):
    token:int
    missing:int
    price:int


class ChoiceRule:
    """Anonymous effects and two observed features. No life or event labels."""
    def __init__(self,weights=None):
        self.w=list(weights) if weights is not None else [0.]*6

    def probabilities(self,offers):
        w=self.w
        scores=[w[i]+w[4]*gap+w[5]*price for i,gap,price in offers]
        m=max(scores)
        mass=[exp(x-m) for x in scores]
        total=fsum(mass)
        return tuple(v/total for v in mass)

    @staticmethod
    def select(probabilities,draw):
        for i,p in enumerate(probabilities):
            draw-=p
            if draw<0:
                return i
        return len(probabilities)-1

    def adjust(self,offers,probs,index,delta,rate=.015):
        if not delta:
            return
        for j,(i,gap,price) in enumerate(offers):
            step=rate*delta*(int(index==j)-probs[j])
            self.w[i]+=step
            self.w[4]+=step*gap
            self.w[5]+=step*price


class ValueNous(InquiryNous):
    def begin_life(self):
        self.choice_rule=ChoiceRule()
        self.events=deque(maxlen=256)
        self.turns=0

    def respond(self,offers,draw):
        probs=self.choice_rule.probabilities(offers)
        return probs,self.choice_rule.select(probs,draw)

    def finish(self,offers,probs,index,outcomes,missing):
        if len(offers)!=4 or {x.token for x in offers}!={0,1,2,3}:
            raise ValueError("one observation per outcome required")
        self.turns+=1
        # The same contingencies are disclosed for ALL actions, chosen or not.
        for x,reward in zip(offers,outcomes,strict=True):
            self.inquiry.learn((14,missing),x.token,reward)
        delta=outcomes[index]-sum(outcomes)/len(outcomes)
        self.choice_rule.adjust(offers,probs,index,delta)
        x=offers[index]
        self.events.append((self.turns,x.token,missing,x.price,outcomes[index],delta))
        return x.token

    def estimates(self,missing):
        return self.inquiry.values((14,missing))

    def store_life(self):
        return json.dumps(dict(schema="nous-preferences-1",agent=json.loads(self.archive()),
                               weights=self.choice_rule.w,turns=self.turns,events=list(self.events)),
                          separators=(",",":"),allow_nan=False)

    @classmethod
    def restore_life(cls,raw):
        d=json.loads(raw)
        if d["schema"]!="nous-preferences-1" or len(d["weights"])!=6:
            raise ValueError("invalid preference snapshot")
        agent=cls.reopen(json.dumps(d["agent"]))
        agent.choice_rule=ChoiceRule(d["weights"])
        agent.turns=d["turns"]
        agent.events=deque((tuple(v) for v in d["events"]),maxlen=256)
        return agent
