"""Exact design checks for the proposed Echo task. No agents, model calls or game state."""
from fractions import Fraction as F
from itertools import product


def posterior(extra_independent_sensors):
    """Enumerate symmetric errors, conditioning on all visible measurements being +."""
    n = 1 + extra_independent_sensors
    mass = {-1: F(0), 1: F(0)}
    for truth in (-1, 1):
        for flips in product((False, True), repeat=n):
            observations = tuple(-truth if flipped else truth for flipped in flips)
            weight = F(1, 2) * F(1, 4) ** sum(flips) * F(3, 4) ** (n - sum(flips))
            if all(x == 1 for x in observations):
                mass[truth] += weight
    return mass[1] / sum(mass.values())


def routing():
    # Two indistinguishable drafts except for receipt. 'local' is available only in the full arm.
    cases = list(product(("K", "M"), repeat=2))
    for use_receipt in (False, True):
        views = [(local if use_receipt else None, origin) for local, origin in cases]
        inputs = sorted(set(views))
        values = []
        for choices in product(("local", "peer"), repeat=len(inputs)):
            policy = dict(zip(inputs, choices))
            hits = 0
            for (local, origin), view in zip(cases, views):
                target = "local" if local == origin else "peer"
                hits += policy[view] == target
            values.append(F(hits, len(cases)))
        best = max(values)
        assert best == (1 if use_receipt else F(1, 2))
        print("receipt available:", use_receipt, "best expected accuracy:", best)


if __name__ == "__main__":
    for independent, expected in ((0, F(3, 4)), (3, F(81, 82))):
        correct = posterior(independent)
        assert correct == expected
        risk = (1 - correct) * 100
        print("extra sensors:", independent, "P(correct):", correct, "expected loss:", risk)
        for cost in (10, 30):
            check = risk > cost
            assert check == (independent == 0 and cost == 10)
            print("  cost:", cost, "check:", check)
    routing()
