"""NOUS 2.0. No world, schedule, identity labels, random generator or evaluation inputs."""
import json
from math import exp,log
from .body import BodyMap
from .motives import Memory,COST
from .intention import Mind as Intention,deficit
from .foresight import select,mix

PORTS=range(3)
FEATURES=("all","p0","p1","p2","s0","s1","s2","response")
POLICIES=("active","passive","round","batch")
# Expected morning deficit for either outcome, estimated from calibration observations.
def forecast_loss(gauges,paid):
    return sum(deficit(max(0,e-paid),c) for e,c in gauges)/len(gauges)


def categories(i,s,linked):
    return (0,int(i==0),int(i==1),int(i==2),int(s==0),int(s==1),int(s==2),int(i in linked))


class Models:
    """Same Bernoulli estimator for every partition. No privileged winner."""
    def __init__(self):
        self.bins=[[[0,0],[0,0]] for _ in FEATURES]
        self.scores=[0.]*len(FEATURES)
        self.recent=[.5]*3
        self.port=[[0,0] for _ in PORTS]
        self.site=[[0,0] for _ in PORTS]
        self.records=0

    @staticmethod
    def rate(pair):
        n,k=pair
        return (1+k)/(2+n)

    def weights(self,omit=False):
        scores=self.scores[:-1] if omit else self.scores
        peak=max(scores)
        mass=[exp(x-peak) for x in scores]
        total=sum(mass)
        return [v/total for v in mass]

    def predict(self,i,s,linked,kind,weights):
        if kind=="serial": return self.rate(self.port[i])
        if kind=="place": return self.rate(self.site[s])
        if kind=="recent": return self.recent[i]
        if kind=="pooled": return self.rate(self.bins[0][0])
        return sum(w*self.rate(self.bins[k][v]) for k,(w,v) in
                   enumerate(zip(weights,categories(i,s,linked))))

    def observe(self,sites,linked,outcomes):
        # Prequential score of all three forecasts BEFORE learning any of the outcomes.
        groups=[categories(i,s,linked) for i,s in enumerate(sites)]
        for k,buckets in enumerate(self.bins):
            score=.97*self.scores[k]
            for i,y in enumerate(outcomes):
                p=self.rate(buckets[groups[i][k]])
                score+=log(p if y else 1-p)
            self.scores[k]=score
            for i,y in enumerate(outcomes):
                cell=buckets[groups[i][k]]
                cell[0]+=1
                cell[1]+=y
        for i,y in enumerate(outcomes):
            self.recent[i]=mix(self.recent[i],y,.20)
            for cell in (self.port[i],self.site[sites[i]]):
                cell[0]+=1
                cell[1]+=y
        self.records+=1


class Nous2:
    """One running agent, with a replayable autobiography of its public experience."""
    def __init__(self,policy="active"):
        if policy not in POLICIES:
            raise ValueError("policy")
        self.policy=policy
        self.body=BodyMap(3)
        self.probes=Memory.empty(3)
        self.purpose=Intention(4)
        self.models=Models()
        self.journal=[]
        self.temps=[100,100]
        self.losses=None
        self.last=[]
        self.calibration=[]
        self.day=None

    def begin(self,sites,setting,enabled):
        if self.day is not None:
            raise RuntimeError("previous day not closed")
        self.day=dict(sites=list(sites),setting=setting,enabled=enabled,observations=[])
        self.queue=[]
        self.paid=0
        self.pending=None
        self.turn=None

    def command(self,cues):
        if self.pending is not None:
            raise RuntimeError("outcome expected")
        c=tuple(cues)
        if not self.day["enabled"] or self.policy=="passive":
            a=self.body.choose(c,"passive")
        elif self.policy=="round":
            a=self.body.choose(c,"random",len(self.day["observations"])%3)
        else:
            d=self.body.choose(c,"active")
            # Cost of curiosity is modulated by yesterday's sensed depletion.
            price=COST*(1+deficit(*self.temps))
            values=[v+.08*self.probes.novelty[j] for j,v in enumerate(d.gains)]
            probe=max(PORTS,key=values.__getitem__) if max(values)>price else None
            a=d if probe==d.probe else self.body.choose(c,"passive" if probe is None else "random",probe)
        if a.probe is not None:
            self.probes.observe(a.probe,1)
            self.paid+=1
        self.pending=(c,a)
        return a.command

    def commit(self):
        for cues,act,motion in self.queue:
            self.last=self.body.observe(cues,act,motion).inferred
        self.queue.clear()

    def perceive(self,motion):
        c,a=self.pending
        self.day["observations"].append([list(c),list(a.command),list(motion)])
        self.queue.append((c,a,tuple(motion)))
        self.pending=None
        if self.policy!="batch":
            self.commit()

    @property
    def linked(self):
        return [i for i,v in enumerate(self.last) if v.status=="linked"]

    def plan(self,kind="full"):
        self.commit()
        links=self.linked
        sites=self.day["sites"]
        m=self.models
        w=m.weights(kind=="ablated")
        def price(i,s):
            return m.predict(i,s,links,kind,w)
        risk=[price(i,s) for i,s in enumerate(sites)]
        setting=self.day["setting"]
        goal=self.purpose.goal
        default=dict(action="wait",port=None,dest=None,cost=self.paid)
        if not self.day["enabled"] or goal is None or not self.losses:
            plan=default
        else:
            for j,d in enumerate(goal.text):
                if d!="*" and (setting>>j)&1!=int(d):
                    setting^=1<<j
            def expected(values,extra):
                low,high=self.losses[self.paid+extra]
                return mix(low,high,sum(values)/3)
            choices=[(expected(risk,0),default)]
            # Compare future losses with a backup or a rerouted request.
            gains=[]
            for i in PORTS:
                note=risk.copy()
                note[i]=0.
                gains.append(dict(note_gain=choices[0][0]-expected(note,16)))
                for s in PORTS:
                    if sites[i]==s: continue
                    alt=risk.copy()
                    alt[i]=price(i,s)
                    choices.append((expected(alt,4),dict(action="move",port=i,dest=s,cost=self.paid+4)))
            notes=select(gains,("note",),1)
            if "note" in notes:
                i=notes.index("note")
                choices.append((choices[0][0]-gains[i]["note_gain"],
                                dict(action="note",port=i,dest=None,cost=self.paid+16)))
            plan=min(choices,key=lambda p:(p[0],p[1]["cost"]))[1]
        decision=dict(**plan,setting=setting,p=risk)
        if kind=="full":
            self.turn=decision
        return decision

    def sleep(self,outcomes,gauges):
        if self.turn is None or (self.day["enabled"] and (outcomes is None)!=(gauges is None)):
            raise ValueError("missing action or incomplete observation")
        d=self.day
        if gauges is not None:
            self.temps=list(gauges)
            if not d["enabled"]:
                self.purpose.remember(d["setting"],*gauges)
                self.calibration.append(list(gauges))
                ordered=sorted(self.calibration,key=lambda x:x[1])
                if self.purpose.goal:
                    # Infer the cut between observed morning resource regimes.
                    k=max(range(1,len(ordered)),key=lambda i:ordered[i][1]-ordered[i-1][1])
                    self.losses=[(forecast_loss(ordered[k:],c),forecast_loss(ordered[:k],c))
                                 for c in range(23)]
            else:
                self.models.observe(d["sites"],self.linked,outcomes)
        d.update(turn=self.turn,outcomes=outcomes,gauges=gauges)
        self.journal.append(d)
        self.day=None

    def save(self):
        if self.day is not None:
            raise ValueError("unfinished day")
        return json.dumps(dict(schema=2,policy=self.policy,days=self.journal),allow_nan=False,
                          separators=(",",":"))

    @classmethod
    def restore(cls,raw):
        data=json.loads(raw)
        if data.get("schema")!=2:
            raise ValueError("unsupported schema")
        agent=cls(data["policy"])
        for d in data["days"]:
            agent.begin(d["sites"],d["setting"],d["enabled"])
            for c,a,y in d["observations"]:
                if list(agent.command(c))!=a: raise ValueError("different command")
                agent.perceive(y)
            if agent.plan()!=d["turn"]: raise ValueError("different plan")
            agent.sleep(d["outcomes"],d["gauges"])
        return agent
