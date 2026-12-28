"""NOUS 4.0, single-episode exact flow up to a deadline. No world labels or outcomes."""
from dataclasses import dataclass, replace, asdict
from math import exp, isfinite, log

D = 8 * log(4) / 3
U = 4 ** (-1 / 3)
C = 0.36
CUT = 0.8
EPS = 1e-14


def posterior(errors):
    if type(errors) is not int or not 0 <= errors <= 16:
        raise ValueError("expected an integer error count in [0,16]")
    return (errors + 1) / 18


def unit(x):
    if not isfinite(x) or not 0 <= x <= 1:
        raise ValueError("probability or amplitude outside [0,1]")
    return x


def flow(r, u, dt):
    """Exact solution of 8 dr/dt=-r, 2 du/dt=r-u for dt >= 0."""
    if not isfinite(dt) or dt < 0:
        raise ValueError("nonnegative finite time required")
    a, b = exp(-dt / 8), exp(-dt / 2)
    return r * a, u * b + 4 * r * (a - b) / 3


@dataclass(frozen=True)
class Episode:
    t: float
    r: float
    u: float
    q: float
    fired: float | None = None

    @classmethod
    def open(cls, q, strength=1.0):
        return cls(0., unit(strength), 0., unit(q))

    def observe(self, q):
        """Replace one private estimate, keeping an already issued request."""
        q = unit(q)
        hit = self.fired
        if hit is None and q * self.u + EPS >= C:
            hit = self.t
        return replace(self, q=q, fired=hit)

    def advance(self, until):
        if not self.t <= until <= D:
            raise ValueError("time outside this episode")
        r, u = flow(self.r, self.u, until - self.t)
        hit = self.fired
        # All reachable trajectories have monotone u on [0,D].
        # A tangency at the peak is ill-conditioned for floating-point bisection.
        if hit is None and until == D and abs(self.q * u - C) <= EPS:
            hit = D
        elif hit is None and self.q * u + EPS >= C:
            lo, hi = self.t, until
            for _ in range(43):
                mid = (lo + hi) / 2
                if self.q * flow(self.r, self.u, mid - self.t)[1] < C:
                    lo = mid
                else:
                    hi = mid
            hit = hi
        return Episode(until, r, u, self.q, hit)

    def snapshot(self):
        return asdict(self)


def live(q, after=None, strength=1., ticks=32):
    """Sampled monitoring, with exact crossing search within each interval."""
    if type(ticks) is not int or ticks < 1:
        raise ValueError("expected a positive tick count")
    e = Episode.open(q, strength)
    for t in sorted({CUT, D} | {D * i / ticks for i in range(1, ticks)}):
        e = e.advance(t)
        if t == CUT and after is not None:
            e = e.observe(after)
    return e


def direct(q, after=None, strength=1.):
    """Reconstruct from the start and at most one logged edit. No calls to flow."""
    unit(q)
    unit(strength)
    if after is not None:
        unit(after)
    def score(p, t):
        z = exp(-t / 8)
        return p * strength * 4 * (z - z ** 4) / 3
    def first(p, lo, hi):
        if score(p, hi) + EPS < C:
            return None
        if hi == D and abs(score(p, D) - C) <= EPS:
            return D
        if score(p, lo) >= C:
            return lo
        for _ in range(47):
            mid = (lo + hi) / 2
            if score(p, mid) < C:
                lo = mid
            else:
                hi = mid
        return hi
    if after is None:
        return first(q, 0, D)
    hit = first(q, 0, CUT)
    return hit if hit is not None else first(after, CUT, D)
