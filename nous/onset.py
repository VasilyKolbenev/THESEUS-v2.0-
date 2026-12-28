"""Secondary analysis after experiment 02. Only cue, action and outcome, up to the alarm.
Direct control -> replay, one change, equal noise on either side (< 0.5).
"""
from itertools import groupby


def infer(observations):
    """Use integers in units log((1-error)/error) and allow no change."""
    history = list(observations)
    score = 0
    evidence = {}
    for step in range(len(history),0,-1):
        cue, command, outcome = history[step-1]
        if command!=cue:
            score += 1 if outcome==cue else -1
        evidence[step] = score
    best = max([0,*evidence.values()])
    options = sorted(t for t,value in evidence.items() if value==best)
    spans = []
    for _,g in groupby(enumerate(options),lambda x:x[1]-x[0]):
        steps = [t for _,t in g]
        spans.append([steps[0],steps[-1]])
    return dict(spans=spans,no_change=best==0)


def at_alarm(trace, step):
    return infer((r["cue"],r["command"],r["outcome"]) for r in trace[:step])
