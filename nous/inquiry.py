"""NOUS 13. A bounded empirical return table and a delayed episodic store."""
from collections import deque
from typing import NamedTuple
import json
from .consequences import RecallNous


class Decision(NamedTuple):
    action:int
    unique:bool
    values:tuple


def summarize_stream(pairs):
    answers={}
    conflict=False
    for symbol,value in pairs:
        if symbol in answers and answers[symbol]!=value:
            conflict=True
        answers[symbol]=value
    return (3 in answers,conflict),answers.get(3)


class Recent:
    """No bonus, target model, knowledge label or environment in policy."""
    def __init__(self,width=64):
        if width<1:
            raise ValueError("width")
        self.width=width
        self.rows={}

    def values(self,state):
        row=self.rows.get(state)
        if row is None:
            return (0.,)*4
        return tuple(sum(q)/len(q) if q else 0. for q in row)

    def act(self,state,rng,explore=False):
        vals=self.values(state)
        best=max(vals)
        ids=[i for i,v in enumerate(vals) if v==best]
        if explore and rng.random()<.30:
            choice=rng.randrange(4)
        else:
            choice=rng.choice(ids)
        return Decision(choice,len(ids)==1,vals)

    def learn(self,state,action,net):
        if state not in self.rows:
            self.rows[state]=[deque(maxlen=self.width) for _ in range(4)]
        self.rows[state][action].append(net)

    def export(self):
        return dict(width=self.width,rows=[[k,[list(q) for q in v]] for k,v in self.rows.items()])

    @classmethod
    def load(cls,record):
        obj=cls(record["width"])
        for state,row in record["rows"]:
            obj.rows[tuple(state)]=[deque(q,maxlen=obj.width) for q in row]
        return obj


class Entry(NamedTuple):
    day:int
    state:tuple
    action:int
    hints:tuple
    reading:int|None

    def answers(self,decoder,guesses,forget=False):
        result=[]
        for i,v in enumerate(self.hints):
            if self.action==i and not forget:
                v=self.reading
            result.append(decoder[guesses[i] if v is None else v])
        return tuple(result)


class InquiryNous(RecallNous):
    def begin(self,ends):
        self.inquiry=Recent()
        # Two terminal choices of the previously trained 12th experiment.
        self.decoder=tuple(ends.index(self.decisions.pick((hint,3,1),tuple(sorted(ends))))
                           for hint in (0,1))
        self.diary=deque(maxlen=256)

    def archive(self):
        return json.dumps(dict(schema="nous-inquiry-1",life=json.loads(self.checkpoint()),
                               inquiry=self.inquiry.export(),decoder=self.decoder,
                               diary=self.diary_as_data()),allow_nan=False,separators=(",",":"))

    def diary_as_data(self):
        return [list(row) for row in self.diary]

    @classmethod
    def reopen(cls,raw):
        d=json.loads(raw)
        if d["schema"]!="nous-inquiry-1":
            raise ValueError("schema")
        a=cls.resume(json.dumps(d["life"]))
        a.inquiry=Recent.load(d["inquiry"])
        a.decoder=tuple(d["decoder"])
        a.diary=deque((Entry(t,tuple(s),k,tuple(v),r) for t,s,k,v,r in d["diary"]),maxlen=256)
        return a
