"""World, paired controls and scoring for experiment 02. All indices are 1-based in logs."""
from dataclasses import dataclass
from random import Random
from .mind import Mind, observe
from .agency import choose, Detector, POLICIES

SIZE, WARMUP, WINDOW = 160, 24, 48
MODES = ("steady", "replay", "mirror")


@dataclass(frozen=True)
class Tape:
    cues: tuple
    signs: tuple
    recorded: tuple
    start: int


def make_tape(seed, noise=.10):
    if type(seed) is not int or not 0 <= seed <= 999999 or not 0 <= noise <= 1:
        raise ValueError("invalid tape")
    cues = Random(f"02/goal/{seed}")
    flips = Random(f"02/error/{seed}")
    start = Random(f"02/switch/{seed}").randint(33, 64)
    x = tuple(cues.choice((-1, 1)) for _ in range(SIZE))
    signs = tuple(-1 if flips.random() < noise else 1 for _ in range(SIZE))
    # Pre-record a goal-following twin with a direct actuator, before any choice.
    return Tape(x, signs, tuple(c*s for c,s in zip(x,signs)), start)


def schedule(tape, mode, manual=""):
    if mode == "manual":
        if not isinstance(manual,str) or len(manual)!=SIZE-WARMUP or set(manual)-set("DRM"):
            raise ValueError("invalid schedule")
        return "D"*WARMUP + manual
    if mode not in MODES or manual != "":
        raise ValueError("invalid mode")
    a = tape.start-1
    code = {"steady":"D","replay":"R","mirror":"M"}[mode]
    return "D"*a + code*WINDOW + "D"*(SIZE-a-WINDOW)


def move(tape, index, mode, command):
    if mode == "R":
        return tape.recorded[index]
    if mode == "D":
        return command*tape.signs[index]
    if mode == "M":
        return -command*tape.signs[index]
    raise ValueError("invalid mechanism")


def run(tape, policy, mode, manual=""):
    if policy not in POLICIES:
        raise ValueError("invalid policy")
    mechanism = schedule(tape, mode, manual)
    m = Mind("nous-02")
    meter = Detector()
    trace = []
    for i,cue in enumerate(tape.cues):
        # Commit both predictions before consulting the physical mechanism.
        action = choose(m, cue, policy if i >= WARMUP else "original")
        cmd = action["command"]
        effect = move(tape, i, mechanism[i], cmd)
        m = observe(m, cue, cmd, effect, action["probing"])
        event = meter.update(m.beliefs)
        trace.append(dict(step=i+1,cue=cue,**action,outcome=effect,
                          direct=m.beliefs[0],mirror=m.beliefs[1],external=m.beliefs[2],
                          status=meter.status,event=event))
    return trace


def paired_check(tape, policy, direct, replay):
    """Compare every observable up to, but excluding, the first divergent outcome."""
    a = tape.start-1
    first = next((i for i in range(a,a+WINDOW) if direct[i]["command"]!=direct[i]["cue"]),None)
    stop = first if first is not None else SIZE
    if direct[:stop] != replay[:stop]:
        raise AssertionError("information leak before probe")
    if first is not None:
        for key in ("cue","command","left","right","gain","probing"):
            if direct[first][key]!=replay[first][key]:
                raise AssertionError("first action differs")
        if direct[first]["outcome"]==replay[first]["outcome"]:
            raise AssertionError("ineffective paired probe")
    if policy == "passive" and first is not None:
        raise AssertionError("passive policy intervened")
    return None if first is None else first-a+1


def first_event(segment, label):
    return next((i for i,r in enumerate(segment,1) if r["event"]==label),None)


def score(tape, policy, direct, replay, mirror):
    a = tape.start-1
    b = a+WINDOW
    if direct[:a]!=mirror[:a]:
        raise AssertionError("mirror diverged before treatment")
    probe = paired_check(tape,policy,direct,replay)
    if probe is None and replay!=direct:
        raise AssertionError("unidentifiable histories differed")
    early = any(r["event"]=="lost" for r in replay[WARMUP:a])
    ready = replay[a-1]["status"]=="linked" and not early
    lag = first_event(replay[a:b], "lost") if ready else None
    ungrounded = lag is not None and (probe is None or lag < probe)
    if ungrounded:
        lag = None  # a common false alarm cannot count as discrimination
    held = lag is not None and all(r["status"]=="lost" for r in replay[a+lag-1:b])
    recovered = first_event(replay[b:b+WINDOW], "linked") if held else None
    return dict(start=tape.start,ready=ready,early=early,ungrounded=ungrounded,probe=probe,loss=lag,held=held,
                recovery=recovered,
                false_steady=first_event(direct[a:b],"lost") is not None,
                false_mirror=first_event(mirror[a:b],"lost") is not None,
                opposed=sum(r["command"]!=r["cue"] for r in direct[a:b]),
                hits=sum(r["outcome"]==r["cue"] for r in direct[a:b]))


def presentation(seed, policy, mode, manual=""):
    tape = make_tape(seed)
    trace = run(tape,policy,mode,manual)
    track = schedule(tape,mode,manual)
    # The onset model sees no switch, mechanism, seed, or future observations.
    from .onset import at_alarm
    alarm = next((r for r in trace if r["event"]=="lost"),None)
    if alarm is not None:
        alarm["onset"]=at_alarm(trace,alarm["step"])
    # This layer is for observers only. It never feeds back into the agent.
    for i,row in enumerate(trace):
        row.update(source=track[i], twin=tape.recorded[i],
                   direct_outcome=tape.signs[i]*row["command"])
    return dict(seed=seed,policy=policy,mode=mode,history=trace,warmup=WARMUP,
                start=tape.start if mode not in ("manual","steady") else None,window=WINDOW)
