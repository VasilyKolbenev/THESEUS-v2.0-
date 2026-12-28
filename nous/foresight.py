"""NOUS 07. Forecast tomorrow's decisions from public observations only."""
from dataclasses import dataclass
from statistics import mean
from .doubt import PRIOR,SUPPORT,ERROR,entropy,posterior


def success(weights,settings):
    return min(1.,sum(map(weights.__getitem__,SUPPORT[settings])))


def mix(a,b,p):
    return (1-p)*a+p*b


def recall_risk(history):
    return (sum(history)+1)/(len(history)+2)


@dataclass(frozen=True)
class Topic:
    seen:tuple        # (evening indicator reading, observed final cooling)
    mornings:tuple    # possible starting values, no outcomes


@dataclass(frozen=True)
class Future:
    current:int
    blank:int
    now_error:float
    blank_error:float
    lesson_error:float


@dataclass(frozen=True)
class Outlook:
    belief:tuple
    question:int
    answer_chance:float
    futures:tuple

    def estimate(self,risk):
        # If retrieval fails, tomorrow chooses from the prior. Today's knowledge
        # can still evaluate the consequences of that less informed action.
        errors=[mix(f.now_error,f.blank_error,risk) for f in self.futures]
        changes=[risk if f.current!=f.blank else 0. for f in self.futures]
        saved=[f.now_error for f in self.futures]
        checked=[mix(f.lesson_error,f.blank_error,risk) for f in self.futures]
        base=mean(errors)
        return dict(risk=risk,errors=errors,changes=changes,base=base,
                    note=mean(saved),lesson=mean(checked),
                    note_gain=base-mean(saved),lesson_gain=base-mean(checked))


def outlook(k,topic):
    weights=PRIOR
    for v,c in topic.seen:
        weights=posterior(weights,v,c>k.cut)
    unused=set(range(32))-set(topic.mornings)-{v for v,c in topic.seen}
    def expected_bits(x):
        return entropy(ERROR+(1-2*ERROR)*success(weights,x))
    q=max(sorted(unused),key=expected_bits)
    chance=ERROR+(1-2*ERROR)*success(weights,q)
    outcomes=[posterior(weights,q,high) for high in (False,True)]
    predictions=[]
    for x in topic.mornings:
        full=k.choose(weights,x,0)[0]
        blank=k.choose(PRIOR,x,0)[0]
        practice=[k.choose(updated,x,0)[0] for updated in outcomes]
        predictions.append(Future(full.mask,blank.mask,max(0.,1-full.p),
                                  1-success(weights,blank.end),
                                  max(0.,mix(1-practice[0].p,1-practice[1].p,chance))))
    return Outlook(weights,q,chance,tuple(predictions))


def select(estimates,allowed=("note","lesson"),budget=2):
    if not 0<=budget<=len(estimates):
        raise ValueError("invalid study budget")
    ranked=[]
    for i,estimate in enumerate(estimates):
        action=max(allowed,key=lambda s:estimate[s+"_gain"])
        improvement=estimate[action+"_gain"]
        if improvement>1e-12:
            ranked.append((-improvement,i,action))
    plan=["none"]*len(estimates)
    for _,i,action in sorted(ranked)[:budget]:
        plan[i]=action
    return tuple(plan)


def plan_day(outlooks,history,other,random_plan):
    personal=tuple(map(recall_risk,history))
    alternatives=dict(own=personal,pooled=(mean(personal),)*len(personal),
                      swapped=tuple(map(recall_risk,other)),present=(0.,)*len(personal))
    forecasts={name:tuple(o.estimate(p) for o,p in zip(outlooks,risks))
               for name,risks in alternatives.items()}
    idle=("none",)*len(outlooks)
    plans=dict(today=idle,idle=idle,random=random_plan,
               notes=select(forecasts["own"],("note",)),
               lessons=select(forecasts["own"],("lesson",)))
    plans.update({name:select(e) for name,e in forecasts.items()})
    return forecasts,plans
