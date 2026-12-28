"""Audit equivalent ballots before treating one of them as a stable decision."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Ballot:
    evidence: str
    actions: tuple[str, ...]
    chosen_index: int

    def choice(self):
        if not self.evidence or len(set(self.actions)) != len(self.actions) or len(self.actions)<2:
            raise ValueError('Evidence and distinct actions required')
        if type(self.chosen_index) is not int or not 0 <= self.chosen_index < len(self.actions):
            raise ValueError('Invalid action')
        return self.actions[self.chosen_index]


def release(ballots):
    """Return a consistent semantic choice, or None to defer. Never adjudicate truth."""
    if len(ballots)<2:
        raise ValueError('Missing comparison')
    picks = [b.choice() for b in ballots]
    if len({b.evidence for b in ballots})!=1 or len({frozenset(b.actions) for b in ballots})!=1:
        raise ValueError('Different evidence or actions')
    if len({b.actions for b in ballots})!=len(ballots):
        raise ValueError('Repeated presentation')
    return picks[0] if len(set(picks))==1 else None
