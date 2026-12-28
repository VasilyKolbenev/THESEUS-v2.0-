"""An empirical two-step decision table. Inputs are discrete observations,
available motor codes and observed reward increments only."""
import json
from .dream_agent import DreamNous


class Table:
    def __init__(self):
        # (state, motor) -> [visits, sum of increments, successor counts]
        self.rows={}

    def observe(self,state,motor,increment,following=None):
        key=(state,motor)
        if key not in self.rows:
            self.rows[key]=[0,0,{}]
        row=self.rows[key]
        row[0]+=1
        row[1]+=increment
        if following is not None:
            row[2][following]=row[2].get(following,0)+1

    def mean(self,state,motor):
        row=self.rows.get((state,motor))
        return 0. if row is None else row[1]/row[0]

    def value(self,state,motor,last):
        row=self.rows.get((state,motor))
        if not row:
            return 0.
        n,total,following=row
        for obs,count in following.items():
            total+=count*max(self.mean(obs,a) for a in last)
        return total/n

    def pick(self,state,actions,last=(),rng=None):
        if rng is not None and rng.random()<.30:
            return rng.choice(actions)
        if not last:
            return max(actions,key=lambda a:self.mean(state,a))
        return max(actions,key=lambda a:self.value(state,a,last))

    def export(self):
        return [[s,a,n,r,list(children.items())] for (s,a),(n,r,children) in self.rows.items()]

    @classmethod
    def restore(cls,rows):
        obj=cls()
        for state,a,n,r,children in rows:
            obj.rows[tuple(state),a]=[n,r,{tuple(s):v for s,v in children}]
        return obj


class RecallNous(DreamNous):
    """The decision module cannot read the episodic store or the old monitor."""
    def start_decisions(self):
        self.decisions=Table()

    def checkpoint(self):
        return json.dumps(dict(schema="nous-choices-1",life=json.loads(self.awakening()),
                               table=self.decisions.export()),separators=(",",":"),allow_nan=False)

    @classmethod
    def resume(cls,raw):
        state=json.loads(raw)
        if state["schema"]!="nous-choices-1":
            raise ValueError("invalid decision snapshot")
        agent=cls.resume_awake(json.dumps(state["life"]))
        agent.decisions=Table.restore(state["table"])
        return agent
