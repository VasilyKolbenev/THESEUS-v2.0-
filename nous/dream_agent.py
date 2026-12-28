"""NOUS 2.0 plus a durable route policy and source monitor. No access to the world."""
import json
from dataclasses import asdict
from random import Random
from .workspace import WorkspaceNous
from .dreaming import Routes,Monitor,Trace,compose,COUNT,WIDTH


class DreamNous(WorkspaceNous):
    def absorb(self,episodes):
        self.episodes=tuple(episodes)
        self.navigation=Routes(self.episodes)
        self.monitor=Monitor.learn(self.episodes[:COUNT])
        self.imagined=()

    def rehearse(self,entropy):
        # The program does not step the outside environment here.
        self.imagined=compose(self.episodes,Random(f"compose/{entropy}"))
        for scene in self.imagined:
            for x in reversed(scene):
                self.navigation.revise(x)
        return self.imagined

    def choose(self,room,goal):
        return self.navigation.choose(room,goal)

    def origin_score(self,shades):
        return self.monitor.assess(shades)

    def awakening(self):
        def encode(scenes):
            return [[[x.room,x.door,x.end,x.shade] for x in row] for row in scenes]
        return json.dumps(dict(schema="nous-dream-1",core=json.loads(self.snapshot()),
            episodes=encode(self.episodes),imagined=encode(self.imagined),
            policy=self.navigation.rows,updates=self.navigation.updates,
            monitor=asdict(self.monitor)),separators=(",",":"),allow_nan=False)

    @classmethod
    def resume_awake(cls,raw):
        state=json.loads(raw)
        if state.get("schema")!="nous-dream-1":
            raise ValueError("invalid dream snapshot")
        agent=cls.load_snapshot(json.dumps(state["core"]))
        def decode(rows):
            if any(len(scene)!=WIDTH for scene in rows):
                raise ValueError("invalid scene")
            return tuple(tuple(Trace(*v) for v in row) for row in rows)
        agent.absorb(decode(state["episodes"]))
        agent.imagined=decode(state["imagined"])
        agent.navigation.rows={int(i):{int(g):tuple(v) for g,v in row.items()}
                               for i,row in state["policy"].items()}
        agent.navigation.updates=state["updates"]
        agent.monitor=Monitor(**state["monitor"])
        return agent
