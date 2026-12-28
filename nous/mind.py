"""Beliefs and decisions. No access to the simulator, storage, clock or seed."""
from dataclasses import dataclass, asdict, replace
from math import isclose, isfinite, log2

PRIOR = (1/3, 1/3, 1/3)
HYPOTHESES = ("direct", "mirror", "auto")
ERROR = .10
HAZARD = .015
REVISION = 1


@dataclass(frozen=True)
class Mind:
    identity: str
    steps: int = 0
    beliefs: tuple[float, float, float] = PRIOR
    attempts: int = 0
    hits: int = 0
    loss: float = 0.0
    last: tuple[int, int, int] | None = None

    def snapshot(self):
        return {"version": REVISION, **asdict(self)}

    @classmethod
    def load(cls, raw):
        raw = dict(raw)
        if raw.pop("version") != REVISION:
            raise ValueError("Несовместимая версия состояния")
        raw["beliefs"] = tuple(raw["beliefs"])
        if raw["last"] is not None:
            raw["last"] = tuple(raw["last"])
        m = cls(**raw)
        if not (isinstance(m.identity, str) and m.identity
                and len(m.beliefs) == 3 and isclose(sum(m.beliefs), 1.0, abs_tol=1e-10)
                and all(isfinite(x) and 0 <= x <= 1 for x in m.beliefs)
                and all(type(n) is int for n in (m.steps, m.attempts, m.hits))
                and 0 <= m.hits <= m.attempts <= m.steps
                and isfinite(m.loss) and 0 <= m.loss <= m.steps
                and ((m.last is None and m.steps == 0) or
                     (m.last and len(m.last) == 3 and m.steps > 0 and all(x in (-1, 1) for x in m.last)))):
            raise ValueError("Повреждено состояние")
        return m


def prior(m):
    # A small independent possibility of a changed actuator on each new step.
    return tuple((1-HAZARD)*p + HAZARD/3 for p in m.beliefs)


def likelihood(cue, command):
    assert cue in (-1, 1) and command in (-1, 1)
    return tuple(1-ERROR if direction == 1 else ERROR for direction in (command, -command, cue))


def entropy(q):
    return -q*log2(q) - (1-q)*log2(1-q)


def forecast(m, cue, command):
    return sum(p*q for p,q in zip(prior(m), likelihood(cue, command)))


def decide(m, cue):
    """Choose information during probes, otherwise accuracy. Target is the cue."""
    options = []
    for command in (-cue, cue):
        right = forecast(m, cue, command)
        info = max(0, entropy(right) - entropy(ERROR))
        success = right if cue == 1 else 1-right
    # Periodic checks help detect silent switches.
        options.append(dict(command=command, right=right, info=info, success=success))
    probe = m.steps % 7 == 0 or max(m.beliefs) < .85
    for o in options:
        o["score"] = (o["info"] if probe else o["success"])
    best = max(options, key=lambda x: round(x["score"], 12))
    return dict(cue=cue, command=best["command"], right=best["right"],
                probing=probe, options=options)


def observe(m, cue, command, outcome, probing):
    if outcome not in (-1, 1):
        raise ValueError("Некорректное наблюдение")
    right = forecast(m, cue, command)
    weights = [p*(q if outcome == 1 else 1-q) for p,q in zip(prior(m), likelihood(cue, command))]
    return replace(m, steps=m.steps+1, beliefs=tuple(w/sum(weights) for w in weights),
                   last=(cue, command, outcome), attempts=m.attempts+int(not probing),
                   hits=m.hits+int(not probing and cue==outcome),
                   loss=m.loss+(right-int(outcome==1))**2)


def self_report(m):
    p=prior(m)
    return dict(agency=p[0]+p[1], influence=forecast(m,1,1)-forecast(m,1,-1),
                likely=HYPOTHESES[max(range(3),key=p.__getitem__)] if max(p)>=.8 else 'unknown',
                right_if_left=forecast(m,1,-1), right_if_right=forecast(m,1,1))
