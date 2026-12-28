"""A reproducible one-dimensional environment. The controller never goes to decide()."""
from random import Random


def stimulus(seed, step):
    rng = Random(f"cue/{seed}/{step}")
    return rng.choice((-1, 1))


def response(mode, seed, step, cue, command):
    intended = {"direct":command,"mirror":-command,"auto":cue}[mode]
    flip = Random(f"noise/{seed}/{step}").random() < .10
    return -intended if flip else intended
