"""NOUS 2.0. Limited global access to forecasts. No simulation or evaluation imports."""
import json
from dataclasses import dataclass,asdict
from .body import Reading
from .agency import Detector
from .intention import Finding
from copy import deepcopy
from .core2 import Nous2, Models

CHANNELS=range(6)
PORTS=range(3)
SLOTS=("trained","random","blind","mean")
GATES=("open","sleep","pause","closed","amnesia","record")
FLAT=(1/3,)*3


@dataclass(frozen=True)
class Packet:
    source:int
    symbol:int
    token:int
    risks:tuple


class Reader:
    """One local decoder. Conditional frequencies decay. Feedback always comes last."""
    def __init__(self):
        self.rows=[[0.]*3 for _ in PORTS]
        self.merit=0.

    def predict(self,symbol):
        v=self.rows[symbol]
        total=sum(v)+1.5
        return tuple((x+.5)/total for x in v)

    def update(self,symbol,p,y):
        error=sum((x-int(j==y))**2 for j,x in enumerate(p))/3
        self.merit=.88*self.merit+.12*(2/9-error)
        for row in self.rows:
            for j in PORTS:
                row[j]*=.94
        self.rows[symbol][y]+=1.


class Workspace:
    """The report, current plan and next motor probe subscribe separately."""
    def __init__(self):
        self.readers=[[Reader() for _ in CHANNELS] for _ in range(3)]
        self.archive={}
        self.focus=None
        self.slot=None
        self.steps=0
        self.pending=None
        self.intent=None

    def offer(self,t,context,signals,mode,gate,lottery):
        if self.pending is not None or mode not in SLOTS or gate not in GATES or gate=="pause":
            raise ValueError("invalid turn")
        if len(signals)!=6 or context not in (0,1):
            raise ValueError("invalid perception")
        groups=(self.readers[context],self.readers[2])
        guesses=[[reader.predict(x) for reader,(x,token) in zip(row,signals)] for row in groups]
        self.pending=(groups,guesses,[x for x,_ in signals])
        k=int(mode=="blind")
        scores=[v.merit for v in groups[k]]
        # Equal priorities use a pre-drawn independent rotation, never the identity of the source.
        local=max(CHANNELS,key=lambda i:(scores[i],-(i-lottery)%6))
        picked=lottery if mode=="random" else local
        self.slot=None
        self.intent=None
        if gate not in ("sleep","closed"):
            if mode=="mean":
                self.slot=Packet(-1,-1,-1,tuple(sum(v[j] for v in guesses[0])/6 for j in PORTS))
            else:
                x,token=signals[picked]
                self.slot=Packet(picked,x,token,guesses[k][picked])
            if gate!="amnesia" and self.slot.source>=0:
                self.archive[t]=(self.slot.source,self.slot.symbol,self.slot.token)
            if gate!="record":
                self.intent=self.slot.risks
        return local,scores,guesses[k]

    def lock_probe(self,readings):
        self.focus=None
        if self.slot and readings:
            p=self.slot.risks
            i=max(PORTS,key=p.__getitem__)
            if p[i]>.50:
                self.focus=readings[i].channel

    def update(self,y):
        groups,guesses,symbols=self.pending
        for row,ps in zip(groups,guesses):
            for decoder,x,p in zip(row,symbols,ps):
                decoder.update(x,p,y)
        self.steps+=1
        self.pending=None

    def recall(self,t,source):
        item=self.archive.get(t)
        return item[2] if item and item[0]==source else None


class AccessModels(Models):
    """The existing core still compares wait, backup and rerouting with the same loss."""
    current=None

    def predict(self,i,s,linked,kind,weights):
        if self.current is not None:
            return self.current[i]
        return super().predict(i,s,linked,kind,weights)


class WorkspaceNous(Nous2):
    def __init__(self,policy="active"):
        super().__init__(policy)
        self.models=AccessModels()
        self.workspace=Workspace()
        self.trace=[]

    @classmethod
    def continue_from(cls,agent):
        if agent.day is not None or type(agent) is not Nous2:
            raise ValueError("plain core checkpoint required")
        # Transfer an independent copy of the complete previous state.
        other=cls(agent.policy)
        state=deepcopy(vars(agent))
        vars(other.models).update(vars(state.pop("models")))
        vars(other).update(state)
        return other

    def start_cycle(self,t,sites,setting,gate):
        if gate=="pause" or gate not in GATES:
            raise ValueError("cannot execute")
        self.gate=gate
        self.tick=t
        self.forced=None if gate in ("closed","sleep") else self.workspace.focus
        self.begin(sites,setting,True)

    def motor(self,cues):
        if self.gate=="sleep" or (not self.day["observations"] and self.forced is not None):
            c=tuple(cues)
            probe=None if self.gate=="sleep" else self.forced
            a=self.body.choose(c,"passive" if probe is None else "random",probe)
            if probe is not None:
                self.probes.observe(probe,1)
                self.paid+=1
            self.pending=(c,a)
            return a.command
        return self.command(cues)

    def attend(self,signals,mode,lottery):
        w=self.workspace
        local,scores,guesses=w.offer(self.tick,self.day["setting"]&1,signals,mode,self.gate,lottery)
        w.lock_probe(self.last)
        if self.gate!="sleep":
            self.models.current=w.intent
            try:
                self.plan()
            finally:
                self.models.current=None
        return local,scores,guesses

    def finish_cycle(self,y,gauges):
        # The local teaching signal is independent of which port received a backup.
        self.workspace.update(y)
        if self.gate=="sleep":
            if self.turn is not None or gauges is not None or self.paid:
                raise RuntimeError("sleeping agent acted")
            self.day=None
        else:
            self.sleep([int(j==y) for j in PORTS],gauges)
        # Reproducibility bookkeeping contains no private signal or token.
        self.trace.append((self.tick,self.gate))
        self.workspace.slot=None
        self.workspace.intent=None

    def save(self):
        # A core-v2 command replay alone cannot restore adaptive sensor tables.
        if self.trace:
            raise ValueError("use the workspace snapshot")
        return super().save()

    def snapshot(self):
        if self.day is not None or self.workspace.pending is not None:
            raise ValueError("unfinished turn")
        w=self.workspace
        state=dict(schema="nous-work-1",policy=self.policy,journal=self.journal,
                   temps=self.temps,calibration=self.calibration,losses=self.losses,
                   models=vars(self.models),probes=asdict(self.probes),purpose=asdict(self.purpose),
                   rows=self.body.rows,detectors=[asdict(x) for x in self.body.detectors],
                   last=[asdict(x) for x in self.last],trace=self.trace,focus=w.focus,
                   readers=[[vars(x) for x in group] for group in w.readers],
                   archive=w.archive,steps=w.steps)
        return json.dumps(state,allow_nan=False,separators=(",",":"))

    @classmethod
    def load_snapshot(cls,raw):
        v=json.loads(raw)
        if v["schema"]!="nous-work-1":
            raise ValueError("unknown snapshot")
        a=cls(v["policy"])
        a.journal=v["journal"]
        a.temps=v["temps"]
        a.calibration=v["calibration"]
        a.losses=v["losses"]
        a.body.rows=[tuple(row) for row in v["rows"]]
        a.body.detectors=[Detector(**x) for x in v["detectors"]]
        a.last=[Reading(**x) for x in v["last"]]
        vars(a.models).update(v["models"])
        vars(a.probes).update(v["probes"])
        goal=v["purpose"]
        for key in ("goal","candidate"):
            if goal[key]: goal[key]=Finding(**goal[key])
        for key in ("links","data"):
            goal[key]={int(k):x for k,x in goal[key].items()}
        vars(a.purpose).update(goal)
        a.trace=[tuple(x) for x in v["trace"]]
        w=a.workspace
        w.focus=v["focus"]
        w.archive={int(k):tuple(x) for k,x in v["archive"].items()}
        w.steps=v["steps"]
        for row,rawrow in zip(w.readers,v["readers"],strict=True):
            for reader,rawreader in zip(row,rawrow,strict=True):
                reader.rows=rawreader["rows"]
                reader.merit=rawreader["merit"]
        return a
