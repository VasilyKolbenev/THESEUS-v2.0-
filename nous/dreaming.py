"""NOUS 11. Closed replay and source monitoring. No world, dates, map or goal list."""
from dataclasses import dataclass
from math import log,exp
from random import Random

WIDTH=4
COUNT=72
ARMS=("rest","replay","dream","shuffle")


@dataclass(frozen=True,slots=True)
class Trace:
    room:int
    door:int
    end:int
    shade:int


def path(scene):
    return (scene[0].room,)+tuple(x.end for x in scene)


def spans(scene):
    seq=path(scene)
    return {(r,s) for i,r in enumerate(seq) for s in seq[i+1:] if s!=r}


def catalog(scenes):
    table={}
    for scene in scenes:
        for x in scene:
            table.setdefault(x.room,{}).setdefault(x.door,[]).append(x)
    return table


def compose(memories,rng):
    # No destination or held-out pairs are passed to this procedure.
    options=catalog(memories)
    visits={i:0 for i in options}
    usage={(i,k):0 for i in options for k in options[i]}
    def least(keys,counts):
        low=min(counts[k] for k in keys)
        return rng.choice([k for k in keys if counts[k]==low])
    result=[]
    for _ in range(COUNT):
        room=least(list(options),visits)
        scene=[]
        for _ in range(WIDTH):
            i,door=least([(room,k) for k in options[room]],usage)
            x=rng.choice(options[i][door])
            scene.append(x)
            visits[i]+=1
            usage[i,door]+=1
            room=x.end
        result.append(tuple(scene))
    return tuple(result)


class Routes:
    """Cached first step and estimated distance. No online search at recall."""
    def __init__(self,memories):
        self.rows={room:{room:(0,None)} for room in catalog(memories)}
        self.updates=0
        for scene in memories:
            for j,x in enumerate(scene):
                row=self.rows[x.room]
                for n,y in enumerate(scene[j:],1):
                    if y.end not in row or n<row[y.end][0]:
                        row[y.end]=(n,x.door)

    def revise(self,x):
        self.updates+=1
        row=self.rows[x.room]
        for g,(d,_) in self.rows[x.end].items():
            if g not in row or d+1<row[g][0]:
                row[g]=(d+1,x.door)

    def choose(self,room,goal):
        return self.rows[room].get(goal,(None,None))[1]


def controls(memories,entropy,dreams,trained=None):
    replay=Random(f"play/{entropy}").sample(memories,COUNT)
    def backwards(scenes):
        return [v for scene in scenes for v in reversed(scene)]
    ordered=backwards(dreams)
    mixed=ordered.copy()
    Random(f"mix/{entropy}").shuffle(mixed)
    schedules=dict(rest=[],replay=backwards(replay),dream=ordered,shuffle=mixed)
    plans={}
    for kind,sequence in schedules.items():
        if kind=="dream" and trained is not None:
            plans[kind]=trained
            continue
        plan=Routes(memories)
        for x in sequence: plan.revise(x)
        plans[kind]=plan
    return plans,schedules


def consolidate(memories,entropy):
    dreams=compose(memories,Random(f"compose/{entropy}"))
    plans,schedules=controls(memories,entropy,dreams)
    return dreams,plans,schedules


def adjacent(shades):
    return sum(a==b for a,b in zip(shades,shades[1:]))


@dataclass(frozen=True)
class Monitor:
    continuous:float
    independent:float

    @classmethod
    def learn(cls,calibration):
        colors=[tuple(x.shade for x in s) for s in calibration]
        all_shades=[x for c in colors for x in c]
        observed=(1+sum(adjacent(c) for c in colors))/(2+sum(len(c)-1 for c in colors))
        independent=sum(((1+all_shades.count(i))/(4+len(all_shades)))**2 for i in range(4))
        return cls(observed,independent)

    def assess(self,shades):
        # The only query input is the sequence of sensory values. Empty = no cue.
        n=max(0,len(shades)-1)
        k=adjacent(shades)
        a,b=self.continuous,self.independent
        odds=k*log(a/b)+(n-k)*log((1-a)/(1-b))
        return 1/(1+exp(-odds))

    def imagined_context(self,n,rng):
        shades=[rng.randrange(4)]
        for _ in range(1,n):
            v=shades[-1]
            shades.append(v if rng.random()<self.continuous else (v+rng.randint(1,3))%4)
        return tuple(shades)


def rebuild(calibration,query,rng):
    # Independent retrieval of real transitions from another part of life.
    library=catalog(calibration)
    return tuple(rng.choice(library[x.room][x.door]) for x in query)
