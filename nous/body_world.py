"""Ground truth and scoring, separated from the body learner. Indices in code start at 0."""
from dataclasses import dataclass
from random import Random
from .body import BodyMap, Coupling, find_twins

N=10
LENGTH=144


@dataclass(frozen=True)
class Object:
    role: str
    channel: int
    sign: int


@dataclass(frozen=True)
class World:
    objects: tuple
    cues: tuple
    disturbances: tuple
    changes: tuple
    switches: int
    victim: int
    copy: int


def world(seed,noise=.10):
    if type(seed) is not int or not 0<=seed<=999999:
        raise ValueError("invalid id")
    config=Random(f"body/layout/{seed}")
    count=config.randint(2,4)
    owners=set(config.sample(range(6),count))
    objects=[Object("self" if j in owners else "peer",j%3,config.choice((-1,1))) for j in range(6)]
    objects.extend(Object(role,config.randrange(3),config.choice((-1,1)))
                   for role in ("free","pulse","signal","delay"))
    config.shuffle(objects)
    victim=config.choice([i for i,o in enumerate(objects) if o.role=="self"])
    copy=next(i for i,o in enumerate(objects) if o.role=="free")
    cue=Random(f"body/target/{seed}")
    err=Random(f"body/noise/{seed}")
    act=Random(f"body/policy/{seed}")
    free=Random(f"body/free/{seed}")
    cues=tuple(tuple(cue.choice((-1,1)) for _ in range(3)) for t in range(LENGTH))
    jitter=tuple(tuple(-1 if err.random()<noise else 1 for o in objects)+(free.choice((-1,1)),)
                 for t in range(LENGTH))
    switches=Random(f"body/transfer/{seed}").randint(65,80)
    return World(tuple(objects),cues,jitter,tuple(act.randrange(3) for _ in cues),switches,victim,copy)


def peer_action(cues):
    # A separate, deterministic goal follower. No access to Nous.
    return cues


def motion(w,t,commands,roles):
    guide=w.cues[t]
    other=peer_action(guide)
    noise=w.disturbances[t]
    result=[]
    for i,o in enumerate(w.objects):
        role=roles[i]
        j=o.channel
        if role=="self":
            u=commands[j]
        elif role=="peer":
            u=other[j]
        elif role=="signal":
            u=guide[j]
        elif role=="delay":
            u=w.cues[t-1][j] if t else 1
        elif role=="free":
            u=noise[-1]
        elif role=="pulse":
            u=1 if t%6<3 else -1
        else:
            raise ValueError("invalid role")
        result.append(o.sign*u*noise[i])
    return tuple(result)


def owner_ids(w):
    return [i for i,o in enumerate(w.objects) if o.role=="self"]


def run(w,policy,victim=None,when=None):
    if when is None:
        when=w.switches
    if victim is not None and (type(victim) is not int or victim not in owner_ids(w)):
        raise ValueError("choose a controlled object")
    if type(when) is not int or not 1<=when<=LENGTH:
        raise ValueError("invalid switch")
    learner=BodyMap(N)
    roles=[o.role for o in w.objects]
    trace=[]
    for t in range(LENGTH):
        cues=w.cues[t]
        choice=learner.choose(cues,policy,w.changes[t] if policy=="random" else None)
        if t+1==when and victim is not None:
            roles[victim]="peer"
        y=motion(w,t,choice.command,roles)
        trace.append(learner.observe(cues,choice,y))
    return trace


def labels(w,victim=None):
    return tuple("linked" if i!=victim and o.role=="self" else "lost" for i,o in enumerate(w.objects))


def assess(w,policy,normal,changed):
    a=w.switches-1
    v=w.victim
    motor=w.objects[v].channel
    owned=labels(w)
    after=labels(w,v)
    probe=next((k for k in range(a,LENGTH) if normal[k].action.probe==motor),None)
    stop=probe if probe is not None else LENGTH
    if normal[:stop]!=changed[:stop] or (policy=="passive" and normal!=changed):
        raise AssertionError("information leak")
    if probe is not None:
        if normal[probe].action!=changed[probe].action or normal[probe].motion[v]==changed[probe].motion[v]:
            raise AssertionError("first distinguishing action")
    def check(i,truth):
        return [r.status==s for r,s in zip(changed[i].inferred,truth)]
    before=check(a-1,owned)
    final=check(a+47,after)
    def loss(track):
        return next((t for t in range(a,a+64) if track[t].inferred[v].status=="lost"),None)
    first=loss(changed)
    delay=first-a+1 if before[v] and first is not None and probe is not None and first>=probe else None
    views=changed[a-1].inferred
    drives=owner_ids(w)
    return dict(start=w.switches,object=v+1,owned=len(drives),before=all(before),after=all(final),
                both=all(before) and all(final),pre_nodes=sum(before),post_nodes=sum(final),
                uncertain=sum(r.status=="unknown" for r in views),
                other_errors=sum(not x for j,x in enumerate(final) if j!=v),
                signed=sum(views[j].status=="linked" and views[j].channel==w.objects[j].channel
                           and views[j].sign==w.objects[j].sign for j in drives),
                ready=before[v],delay=delay,false_loss=before[v] and loss(normal) is not None,
                first_probe=None if probe is None else probe-a+1)


def paired(w,policy,swap=False):
    # In the swapped scene the original motor assembly and its noise move
    # to the other site. The display at the first site becomes the copy.
    roles=[o.role for o in w.objects]
    learner=BodyMap(N)
    src,ghost=(w.copy,w.victim) if swap else (w.victim,w.copy)
    history=[]
    for t in range(64):
        cues=w.cues[t]
        action=learner.choose(cues,policy,w.changes[t] if policy=="random" else None)
        y=list(motion(w,t,action.command,roles))
        signal=y[w.victim]
        y[src]=signal
        y[ghost]=y[src]
        history.append(learner.observe(cues,action,tuple(y)))
    return history,src


def sense(seed,history,source,null=False):
    pair=find_twins(history)
    if pair is None:
        return None,[],None
    # Two pre-drawn streams, reused with the same seed across mirror worlds.
    meter=Coupling(pair)
    error=Random(f"body/touch/{seed}")
    random_bit=Random(f"body/nothing/{seed}")
    log=[]
    for _ in range(24):
        node,direction=meter.choose()
        measured=direction*(-1 if error.random()<.1 else 1)
        unrelated=random_bit.choice((-1,1))
        value=measured if node==source and not null else unrelated
        p=meter.update(node,direction,value)
        log.append(dict(node=node,load=direction,sensed=value,left=p))
    result=pair[0] if p>=.9 else pair[1] if p<=.1 else None
    return pair,log,result
