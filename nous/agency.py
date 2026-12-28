"""NOUS 02. Decision rules and detector, with no simulator imports."""
from dataclasses import dataclass
from .mind import decide, forecast

MIN_BITS = 0.18
CONFIDENCE = 0.90
POLICIES = ("original", "active", "passive")


def choose(mind, cue, policy):
    """No clock or periodic probe in the active policy. Use only forecasts."""
    if policy not in POLICIES:
        raise ValueError("unknown policy")
    if policy == "passive":
        return dict(command=cue, probing=False, left=forecast(mind, cue, -1),
                    right=forecast(mind, cue, 1), gain=None)
    d = decide(mind, cue)
    options = d["options"]
    if policy == "original":
        probing, command = d["probing"], d["command"]
    else:
        # Only info and success are read. Ignore the original clock-based score.
        probing = max(o["info"] for o in options) >= MIN_BITS
        key = "info" if probing else "success"
        command = max(options, key=lambda o:round(o[key], 12))["command"]
    predictions = {o["command"]:o["right"] for o in options}
    return dict(command=command, probing=probing, left=predictions[-1], right=predictions[1],
                gain=max(o["info"] for o in options))


@dataclass
class Detector:
    status: str = "unknown"
    run: int = 0

    def update(self, beliefs):
        direct, mirror, external = beliefs
        if external >= CONFIDENCE:
            self.run = min(self.run, 0) - 1
        elif direct + mirror >= CONFIDENCE:
            self.run = max(self.run, 0) + 1
        else:
            self.run = 0
        old = self.status
        if self.run <= -2:
            self.status = "lost"
        if self.run >= 2:
            self.status = "linked"
        return self.status if old != self.status else None
