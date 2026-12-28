"""Control for Experiment 01. Hide report, hide access, or erase learned weights.

Uses only synthetic histories. No write to the live agent's database.
Run with python -B -m nous.access_control
"""
from dataclasses import replace
from pathlib import Path
import json
from .mind import Mind, PRIOR, HYPOTHESES, decide, observe, forecast
from .world import stimulus, response


def learn(seed, mode):
    m = Mind(f"control-{seed}-{mode}")
    for t in range(24):
        cue = stimulus(seed, t)
        d = decide(m, cue)
        y = response(mode, seed, t, cue, d["command"])
        m = observe(m, cue, d["command"], y, d["probing"])
    return m


def probe(m, seed, mode):
    # Test both commands. The agent receives no feedback or training between probes.
    loss = 0.0
    for t in range(24, 36):
        cue = stimulus(seed, t)
        for command in (-1, 1):
            right = response(mode, seed, t, cue, command) == 1
            loss += (forecast(m, cue, command)-int(right))**2
    return loss/24


def experiment(seeds=100):
    total = seeds*len(HYPOTHESES)
    rows = {}
    conditions = ("report_off", "access_blocked", "weights_erased")
    for condition in conditions:
        before = after = 0.
        for seed in range(1000, 1000+seeds):
            for mode in HYPOTHESES:
                m = learn(seed, mode)
                stored = replace(m, beliefs=PRIOR) if condition=="weights_erased" else m
                used = replace(stored, beliefs=PRIOR) if condition=="access_blocked" else stored
                # A separate observer can score predictions. In all three conditions
                # the report channel is deliberately muted during the first probe.
                before += probe(used, seed, mode)
                after += probe(stored, seed, mode)
        rows[condition] = dict(public_report_during=None, brier_during=round(before/total,6),
                               brier_after_access_returns=round(after/total,6))
    return dict(synthetic_histories=total,paired_probes_per_history=24,
                learning_steps=24,seeds=[1000,999+seeds],conditions=rows,
                scope="Designed ablation of learned probabilities. No inference about human subjects or subjective experience.")


if __name__=="__main__":
    result = json.dumps(experiment(), indent=2)
    out = Path(__file__).resolve().parents[1]/"results"/"access-control.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(result+"\n", encoding="utf-8")
    print(result)
