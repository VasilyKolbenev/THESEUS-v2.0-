"""NOUS 15. Local observations, two views and two binary action policies."""
from collections import deque
from math import exp
import json

from .preference import ValueNous


def probability(logit):
    return 1/(1+exp(-logit))


class SocialNous(ValueNous):
    def join(self):
        # track x sensor x view x observed token. No lookup of peer objects.
        self.counts=[[[[0]*4 for _ in range(2)] for _ in range(2)] for _ in range(6)]
        self.logits=[[0.,0.],[0.,0.]]
        self.recent_social=deque(maxlen=128)
        self.games=0
        return self

    def observe(self,track,cue,layouts,position):
        for row,layout in zip(self.counts[track][cue],layouts,strict=True):
            row[layout[position]]+=1

    def consistency(self,track):
        rows=self.counts[track]
        total=sum(sum(pair[0]) for pair in rows)
        return sum(max(map(max,pair)) for pair in rows)/max(1,total)

    def locate(self,tracks):
        return max(sorted(tracks),key=self.consistency)

    def predict(self,track,cue,layouts,force_view=None,own=False):
        rows=self.counts[track][cue]
        view=max(range(2),key=lambda j:max(rows[j]))
        token=max(range(4),key=rows[view].__getitem__)
        if own:
            # Same visible effects as in the room. No access to anyone else's actor.
            w=self.choice_rule.w
            token=max(range(4),key=lambda t:w[t]+(w[4] if t==2 else 0))
        v=view if force_view is None else force_view
        return layouts[v].index(token),v,token

    def act_binary(self,role,stimulus,draw=None):
        logit=self.logits[role][stimulus]
        if draw is None:
            return int(logit>0)
        return int(draw < .06+.88*probability(logit))

    def reinforce(self,role,stimulus,action,success):
        # Bernoulli policy gradient under the same exploration mixture as act_binary.
        row=self.logits[role]
        p=probability(row[stimulus])
        q=.06+.88*p
        gradient=(action-q)*.88*p*(1-p)/(q*(1-q))
        row[stimulus]+=.45*(success-.5)*gradient
        self.games+=1
        self.recent_social.append((self.games,role,stimulus,action,success))

    def rule(self,role):
        return [self.act_binary(role,x) for x in range(2)]

    def store_social(self):
        return json.dumps(dict(schema="nous-social-1",life=json.loads(self.store_life()),
                               counts=self.counts,logits=self.logits,games=self.games,
                               recent=list(self.recent_social)),separators=(",",":"),allow_nan=False)

    @classmethod
    def restore_social(cls,raw):
        data=json.loads(raw)
        if data.get("schema")!="nous-social-1":
            raise ValueError("invalid social snapshot")
        agent=cls.restore_life(json.dumps(data["life"])).join()
        agent.counts=data["counts"]
        agent.games=data["games"]
        agent.logits=data["logits"]
        agent.recent_social.extend(tuple(r) for r in data["recent"])
        return agent
