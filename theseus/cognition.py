"""THESEUS Cognitive Core · Two Higher-Order Epistemic Organs:

1. `PredictiveDissonanceEngine` (Friston Prediction-Error + de Kleer & Williams GDE/ATMS Nogoods):
   - Detects silent world shifts from raw observations WITHOUT any revocation keywords
     ("revoked", "cancelled", "отозвано", "отменено").
   - Extracts ATMS minimal conflict sets (Nogoods) when downstream predictions collide with
     reality, eliminates innocent co-parents via confirmed observations, selects a single
     maximum-hitting-set discriminating root probe when blame is ambiguous, and atomically
     archives only the falsified root (`cid@revN`) so stale derived conclusions quarantine
     while independent/disjunctive conclusions survive.

2. `CounterfactualRehearsalEngine` (Popper / Pearl Rung-3 Adversarial Twin-World Simulation):
   - Zero-shot metacognition on unfamiliar decisions WITHOUT pre-computed `EVSI` or `p_err`
     hints on screen and WITHOUT prior domain-burn lookup tables.
   - Forks a Thesis World (`W+`) against an Adversarial Counterfactual Twin World (`W-`) that
     attempts to flip the decision while obeying 100% of stated constraints.
   - Verifies both `W+` and `W-` in the isolated child-process Python 3.12 sandbox so
     paranoid/invalid doubts (or hidden parameters that algebraically cancel out!) are
     rejected (`DIRECT`, saving probe cost), while genuine structural underdetermination
     triggers the exact probe `q*` that separates `W+` from `W-`.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from typing import Any, Callable

from nous.frontier7.auto_oracle import run_sandboxed_verifier
from nous.harness.core import MemoryCapsule


def _norm_val(v: Any) -> str:
    """Canonical normalization for comparing sandbox outputs and predicted probe values."""
    if v is None:
        return "NONE"
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, float)):
        f = float(v)
        if abs(f - round(f)) < 1e-7:
            return str(int(round(f)))
        return f"{f:.6g}"
    if isinstance(v, (list, tuple)):
        return "[" + ",".join(_norm_val(x) for x in v) + "]"
    if isinstance(v, dict):
        items = sorted((str(k).strip().lower(), _norm_val(val)) for k, val in v.items())
        return "{" + ",".join(f"{k}:{val}" for k, val in items) + "}"
    s = " ".join(str(v).strip().lower().split())
    try:
        f = float(s.replace(",", ""))
        if abs(f - round(f)) < 1e-7:
            return str(int(round(f)))
        return f"{f:.6g}"
    except ValueError:
        return s


def _values_differ(a: Any, b: Any) -> bool:
    if isinstance(a, (int, float)) and not isinstance(a, bool) and isinstance(b, (int, float)) and not isinstance(b, bool):
        return abs(float(a) - float(b)) > 1e-6
    return _norm_val(a) != _norm_val(b)


@dataclass
class DissonanceDiagnosis:
    """Audit trail of predictive surprise detection and ATMS Nogood root reconciliation."""

    dissonance_detected: bool
    raw_nogoods: list[list[str]] = field(default_factory=list)
    confirmed_roots: list[str] = field(default_factory=list)
    reduced_nogoods: list[list[str]] = field(default_factory=list)
    probes_executed: list[dict[str, str]] = field(default_factory=list)
    convicted_roots: list[str] = field(default_factory=list)
    updated_roots: dict[str, str] = field(default_factory=dict)
    quarantined_dependents: list[str] = field(default_factory=list)
    surviving_active_ids: list[str] = field(default_factory=list)
    explanation: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CounterfactualVerdict:
    """Audit trail of zero-shot counterfactual twin-world rehearsal."""

    decision: str  # "DIRECT" | "PROBE" | "ABSTAIN"
    chosen_probe: str | None
    final_answer: Any
    verified_divergence: bool
    w_plus_summary: str
    w_minus_summary: str
    w_plus_value: Any
    w_minus_value: Any
    w_plus_sandbox_ok: bool
    w_minus_sandbox_ok: bool
    computed_voi: float
    probe_cost: float
    probe_observation: str | None = None
    clarifying_question: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class PredictiveDissonanceEngine:
    """Organ 1: Predictive Surprise Detection & ATMS Minimal-Conflict Root Diagnosis."""

    @staticmethod
    def _active_graph_snapshot(memories: list[MemoryCapsule]) -> tuple[dict[str, MemoryCapsule], dict[str, MemoryCapsule]]:
        active = [m for m in memories if m.status == "active" and not m.quarantine_reason]
        roots: dict[str, MemoryCapsule] = {}
        derived: dict[str, MemoryCapsule] = {}
        for m in active:
            if not m.support_sets:
                roots[m.capsule_id] = m
            else:
                derived[m.capsule_id] = m
        return roots, derived

    @staticmethod
    def _support_roots_for_capsule(cid: str, by_id: dict[str, MemoryCapsule]) -> list[list[str]]:
        """Expand a capsule's support_sets to minimal conjunctions of active primary roots."""
        memo: dict[str, list[list[str]]] = {}

        def _expand(target_id: str, stack: set[str]) -> list[list[str]]:
            if target_id in memo:
                return memo[target_id]
            cap = by_id.get(target_id)
            if cap is None or cap.status != "active" or cap.quarantine_reason:
                return []
            if not cap.support_sets:
                return [[target_id]]
            if target_id in stack:
                return []
            out_clauses: list[list[str]] = []
            next_stack = stack | {target_id}
            for conj in cap.support_sets:
                partial: list[list[str]] = [[]]
                valid_conj = True
                for parent_id in conj:
                    p_clauses = _expand(parent_id, next_stack)
                    if not p_clauses:
                        valid_conj = False
                        break
                    partial = [ sorted(set(a) | set(b)) for a in partial for b in p_clauses ]
                if valid_conj:
                    for cl in partial:
                        if cl not in out_clauses:
                            out_clauses.append(cl)
            memo[target_id] = out_clauses
            return out_clauses

        return _expand(cid, set())

    @staticmethod
    def _reduce_nogoods(nogoods: list[list[str]], confirmed: set[str]) -> list[list[str]]:
        reduced: list[list[str]] = []
        for ng in nogoods:
            rem = sorted(r for r in set(ng) if r not in confirmed)
            if rem and rem not in reduced:
                reduced.append(rem)
        # Keep minimal nogoods (remove supersets)
        minimal: list[list[str]] = []
        for cand in sorted(reduced, key=len):
            if not any(set(prev).issubset(set(cand)) for prev in minimal):
                minimal.append(cand)
        return minimal

    @staticmethod
    def _pick_discriminating_root(reduced_nogoods: list[list[str]], already_probed: set[str], valid_roots: set[str]) -> str | None:
        """Select the suspect root inside unresolved Nogoods with highest conflict-hitting frequency."""
        unresolved = [ng for ng in reduced_nogoods if len(ng) >= 2]
        target_pool = unresolved if unresolved else reduced_nogoods
        counts: dict[str, int] = {}
        for ng in target_pool:
            for r in ng:
                if r in valid_roots and r not in already_probed:
                    counts[r] = counts.get(r, 0) + 1
        if not counts:
            return None
        return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]

    def reconcile(
        self,
        harness: Any,
        observations: list[str],
        *,
        llm_json: Callable[[str], dict[str, Any]],
        probe_fn: Callable[[str], str] | None = None,
        available_probes: set[str] | None = None,
        max_probes: int = 1,
    ) -> DissonanceDiagnosis:
        """Compare raw observations against active ATMS predictions, isolate broken roots, and heal SQLite DAG."""
        if not observations:
            return DissonanceDiagnosis(dissonance_detected=False, explanation="Новых наблюдений не поступило.")

        state, _ = harness.store.load_state(harness.bio_id)
        active_by_id = {m.capsule_id: m for m in state.memories if m.status == "active" and not m.quarantine_reason}
        roots, derived = self._active_graph_snapshot(state.memories)
        if not roots and not derived:
            return DissonanceDiagnosis(dissonance_detected=False, explanation="Активный граф памяти пуст.")

        kb_lines: list[str] = []
        for rid, rcap in sorted(roots.items()):
            kb_lines.append(f"- ROOT `{rid}`: {rcap.claim}")
        for did, dcap in sorted(derived.items()):
            sup_str = " | ".join(",".join(c) for c in dcap.support_sets)
            kb_lines.append(f"- DERIVED `{did}` [depends_on: {sup_str}]: {dcap.claim}")
        obs_lines = [f"- OBS_{i+1}: {obs}" for i, obs in enumerate(observations)]

        audit_prompt = (
            "You are the Predictive Dissonance & ATMS Consistency Auditor of THESEUS.\n"
            "Compare the NEW EMPIRICAL OBSERVATIONS against the predictions implied by the ACTIVE BELIEF GRAPH.\n"
            "Important rules:\n"
            "1. Do NOT look for words like 'revoked' or 'cancelled' — reality silently shifts without announcements.\n"
            "2. Check mathematically and logically what the active ROOT assumptions predict for each observation.\n"
            "3. List in `contradicted_capsules` every ROOT or DERIVED capsule whose predicted value/claim conflicts with the new observations.\n"
            "4. If an observation clashes with the joint prediction of multiple roots (e.g. a sum/product/rule combining R1 and R2), "
            "include that minimal set of roots in `minimal_root_nogoods` (e.g. `[[\"R1\", \"R2\"]]`).\n"
            "5. List in `confirmed_roots` ONLY roots that are independently verified to STILL hold their exact original value by the observations alone (do NOT guess when two roots are confounded!).\n"
            "6. If the observations ALREADY uniquely determine the new factual value/law of a contradicted root without ambiguity, put `{root_id: \"new exact factual statement\"}` in `inferred_root_updates`.\n\n"
            "ACTIVE BELIEF GRAPH:\n"
            + "\n".join(kb_lines)
            + "\n\nNEW EMPIRICAL OBSERVATIONS:\n"
            + "\n".join(obs_lines)
            + "\n\nReturn STRICT JSON only:\n"
            "{\n"
            '  "dissonance_detected": true,\n'
            '  "contradicted_capsules": ["D1"],\n'
            '  "minimal_root_nogoods": [["R1", "R2"]],\n'
            '  "confirmed_roots": ["R1"],\n'
            '  "inferred_root_updates": {"R2": "..."},\n'
            '  "reasoning": "brief mathematical explanation"\n'
            "}"
        )
        parsed = llm_json(audit_prompt) or {}
        contradicted = [str(x).strip() for x in (parsed.get("contradicted_capsules") or []) if str(x).strip() in active_by_id]
        llm_nogoods = [
            [str(r).strip() for r in ng if str(r).strip() in roots]
            for ng in (parsed.get("minimal_root_nogoods") or [])
            if isinstance(ng, list)
        ]
        confirmed: set[str] = {str(r).strip() for r in (parsed.get("confirmed_roots") or []) if str(r).strip() in roots}
        inferred_updates: dict[str, str] = {
            str(k).strip(): str(v).strip()
            for k, v in (parsed.get("inferred_root_updates") or {}).items()
            if str(k).strip() in roots and str(v).strip()
        }

        # Build formal ATMS Nogoods from both explicit root nogoods and contradicted derived capsules' support_sets
        raw_nogoods: list[list[str]] = [sorted(set(ng)) for ng in llm_nogoods if ng]
        for cid in contradicted:
            clauses = self._support_roots_for_capsule(cid, active_by_id)
            for cl in clauses:
                s_cl = sorted(set(r for r in cl if r in roots))
                if s_cl and s_cl not in raw_nogoods:
                    raw_nogoods.append(s_cl)

        dissonance = bool(parsed.get("dissonance_detected")) or bool(raw_nogoods) or bool(inferred_updates)
        if not dissonance:
            return DissonanceDiagnosis(
                dissonance_detected=False,
                confirmed_roots=sorted(confirmed),
                surviving_active_ids=sorted(active_by_id.keys()),
                explanation=str(parsed.get("reasoning") or "Предсказания памяти согласованы с наблюдениями."),
            )

        reduced = self._reduce_nogoods(raw_nogoods, confirmed)
        probes_log: list[dict[str, str]] = []
        probed_set: set[str] = set()
        probeable_roots = set(roots.keys()) if available_probes is None else (set(roots.keys()) & set(available_probes))

        # Active Discriminating Root Probe loop when ATMS Nogood still has >=2 confounded co-parents
        while probe_fn is not None and len(probes_log) < max_probes and any(len(ng) >= 2 for ng in reduced):
            cand_root = self._pick_discriminating_root(reduced, probed_set, probeable_roots)
            if cand_root is None:
                break
            probed_set.add(cand_root)
            p_obs = str(probe_fn(cand_root))
            probes_log.append({"root_id": cand_root, "observation": p_obs})

            # Reconcile probe result against the unresolved nogoods and initial observations
            resolve_prompt = (
                "You are the ATMS Probe Reconciliation Module of THESEUS.\n"
                "We probed suspect root `"
                + cand_root
                + "` to break ambiguity in minimal conflict sets "
                + json.dumps(reduced, ensure_ascii=False)
                + ".\n\nACTIVE BELIEF GRAPH:\n"
                + "\n".join(kb_lines)
                + "\n\nPRIOR OBSERVATIONS:\n"
                + "\n".join(obs_lines)
                + f"\n\nNEW DIRECT PROBE RESULT ON `{cand_root}`:\n- {p_obs}\n\n"
                "Determine:\n"
                "1. Which roots are now confirmed unchanged (`confirmed_roots`)?\n"
                "2. Which root(s) are falsified (`falsified_roots`)?\n"
                "3. For every falsified root, derive its exact updated factual statement (`updated_root_claims`) using the observations + probe.\n"
                "Return STRICT JSON only:\n"
                "{\n"
                '  "confirmed_roots": ["..."],\n'
                '  "falsified_roots": ["..."],\n'
                '  "updated_root_claims": {"R_ID": "new exact factual statement"},\n'
                '  "reasoning": "short proof"\n'
                "}"
            )
            p_res = llm_json(resolve_prompt) or {}
            for cr in p_res.get("confirmed_roots") or []:
                cr_s = str(cr).strip()
                if cr_s in roots:
                    confirmed.add(cr_s)
                    inferred_updates.pop(cr_s, None)
            for fr in p_res.get("falsified_roots") or []:
                fr_s = str(fr).strip()
                if fr_s in roots:
                    confirmed.discard(fr_s)
                    if [fr_s] not in raw_nogoods:
                        raw_nogoods.append([fr_s])
            for ur_k, ur_v in (p_res.get("updated_root_claims") or {}).items():
                uk = str(ur_k).strip()
                uv = str(ur_v).strip()
                if uk in roots and uv:
                    inferred_updates[uk] = uv
                    confirmed.discard(uk)
            reduced = self._reduce_nogoods(raw_nogoods, confirmed)

        # Convict every singleton reduced Nogood `{R_bad}` plus any root with a concrete inferred update not confirmed unchanged
        convicted: set[str] = {ng[0] for ng in reduced if len(ng) == 1}
        for uk in list(inferred_updates.keys()):
            if uk not in confirmed:
                convicted.add(uk)

        quarantined_deps: set[str] = set()
        applied_updates: dict[str, str] = {}
        for bad_root in sorted(convicted):
            if bad_root in inferred_updates and inferred_updates[bad_root].strip() != roots[bad_root].claim.strip():
                rep = harness.remember(
                    inferred_updates[bad_root],
                    capsule_id=bad_root,
                    kind=roots[bad_root].kind,
                    provenance="abductive_dissonance_reconciliation",
                    validity_envelope="Обновлено через разрешение предиктивного диссонанса ATMS",
                )
                applied_updates[bad_root] = inferred_updates[bad_root]
                for qz in rep.get("invalidated_dependents") or []:
                    quarantined_deps.add(qz)
            else:
                rev = harness.revoke(bad_root)
                for qz in rev.get("quarantined_zombies") or []:
                    quarantined_deps.add(qz)

        post_state, _ = harness.store.load_state(harness.bio_id)
        surviving = sorted(
            m.capsule_id for m in post_state.memories if m.status == "active" and not m.quarantine_reason
        )
        return DissonanceDiagnosis(
            dissonance_detected=True,
            raw_nogoods=raw_nogoods,
            confirmed_roots=sorted(confirmed),
            reduced_nogoods=reduced,
            probes_executed=probes_log,
            convicted_roots=sorted(convicted),
            updated_roots=applied_updates,
            quarantined_dependents=sorted(quarantined_deps),
            surviving_active_ids=surviving,
            explanation=str(parsed.get("reasoning") or ""),
        )


class CounterfactualRehearsalEngine:
    """Organ 2: Zero-Shot Counterfactual Twin-World Simulation (`W+` vs `W-`) with Sandbox Witness Gate."""

    def rehearse(
        self,
        problem: str,
        candidate_probes: dict[str, str] | None = None,
        *,
        llm_json: Callable[[str], dict[str, Any]],
        probe_exec_fn: Callable[[str], str] | None = None,
        error_penalty: float = 10.0,
        probe_cost: float = 2.5,
    ) -> CounterfactualVerdict:
        """Fork Thesis (`W+`) vs Adversarial Counterfactual (`W-`), verify both in Python sandbox, and decide."""
        probes_spec = candidate_probes or {}
        probes_block = (
            "\n".join(f"- Probe `{k}` (cost {probe_cost}): {desc}" for k, desc in sorted(probes_spec.items()))
            if probes_spec
            else "(No external probes available; if underdetermined, return decision ABSTAIN with clarifying_question.)"
        )

        fork_prompt = (
            "You are the Counterfactual Twin-World Simulator of THESEUS.\n"
            "Before committing to an answer, you must test whether the problem has a UNIQUE mathematically/logically forced answer "
            "or whether an unstated default assumption hides a valid COUNTERFACTUAL TWIN WORLD (`W-`) that changes the final answer.\n\n"
            f"DECISION ECONOMICS: Wrong final answer penalty = {error_penalty}; executing ONE external probe costs {probe_cost} (DIRECT costs 0).\n"
            "CANDIDATE PROBES:\n"
            f"{probes_block}\n\n"
            "PROBLEM:\n"
            f"{problem}\n\n"
            "INSTRUCTIONS:\n"
            "1. Build `world_plus` (`W+`): the primary valid assignment/model satisfying EVERY stated fact in PROBLEM.\n"
            "   Write `python_witness_plus`: a short flat Python 3.12 snippet (only arithmetic, `min`/`max`/`abs`/`sum`/`round`, `if`/`for`, and `assert ...`; NO imports, NO `def`/`lambda`, NO IO, NO leading underscores) "
            "that uses `assert ...` to verify every given numeric/logical constraint of PROBLEM holds, and whose last line evaluates to the exact final answer `ans_plus`.\n"
            "2. Actively try to construct `world_minus` (`W-`): a concrete alternative assignment/scenario that STILL satisfies 100% of the stated facts in PROBLEM "
            "(do NOT violate any given number, rule, or conservation law — check if an unknown variable actually cancels out!), "
            "but yields a DIFFERENT final answer `ans_minus != ans_plus`.\n"
            "   - Test concrete alternative parameter values in `python_witness_minus` (flat Python, NO `def`/`lambda`/imports, with the SAME `assert` checks on all given facts of PROBLEM, last line = `ans_minus`).\n"
            "   - If all stated constraints force the exact same final answer (e.g., the unmeasured variable cancels out or is uniquely locked), set `counterfactual_exists` to `false`.\n"
            "3. For each candidate probe key, compute/state what that probe would return in `W+` (`probe_outputs_plus`) vs in `W-` (`probe_outputs_minus`).\n\n"
            "Return STRICT JSON only:\n"
            "{\n"
            '  "w_plus_summary": "concise description of W+",\n'
            '  "python_witness_plus": "assert ...\\nans_plus",\n'
            '  "ans_plus": 0,\n'
            '  "probe_outputs_plus": {"A": "...", "B": "...", "C": "..."},\n'
            '  "counterfactual_exists": true,\n'
            '  "w_minus_summary": "concise description of W- (or proof of invariance)",\n'
            '  "python_witness_minus": "assert ...\\nans_minus",\n'
            '  "ans_minus": 0,\n'
            '  "probe_outputs_minus": {"A": "...", "B": "...", "C": "..."},\n'
            '  "best_discriminating_probe": "A",\n'
            '  "clarifying_question": "if no probes exist and counterfactual_exists is true"\n'
            "}"
        )

        fork = llm_json(fork_prompt) or {}
        ans_plus = fork.get("ans_plus")
        ans_minus = fork.get("ans_minus")
        w_plus_ok = False
        w_minus_ok = False

        code_plus = str(fork.get("python_witness_plus") or "").strip()
        if code_plus:
            try:
                r_plus = run_sandboxed_verifier("python", code_plus)
                if r_plus.get("ok") and r_plus.get("exact_value") is not None:
                    ans_plus = r_plus["exact_value"]
                    w_plus_ok = True
            except Exception:
                w_plus_ok = False

        cf_claimed = bool(fork.get("counterfactual_exists"))
        code_minus = str(fork.get("python_witness_minus") or "").strip()
        if code_minus:
            try:
                r_minus = run_sandboxed_verifier("python", code_minus)
                if r_minus.get("ok") and r_minus.get("exact_value") is not None:
                    ans_minus = r_minus["exact_value"]
                    w_minus_ok = True
            except Exception:
                # Witness violated an explicit `assert` of the problem's stated facts -> invalid counterfactual!
                w_minus_ok = False

        # Anti-Paranoia Witness Gate: accept divergence ONLY if W- is valid AND produces a genuinely different answer!
        if code_minus:
            verified_div = bool(w_minus_ok and ans_plus is not None and ans_minus is not None and _values_differ(ans_plus, ans_minus))
        else:
            verified_div = bool(cf_claimed and ans_plus is not None and ans_minus is not None and _values_differ(ans_plus, ans_minus))

        # Internal expected value of information under twin-world split (0.5 * L vs probe_cost)
        expected_avoided_loss = (0.5 * float(error_penalty)) if verified_div else 0.0
        net_voi = round(expected_avoided_loss - float(probe_cost), 4) if verified_div else round(-float(probe_cost), 4)

        if not verified_div:
            return CounterfactualVerdict(
                decision="DIRECT",
                chosen_probe=None,
                final_answer=ans_plus,
                verified_divergence=False,
                w_plus_summary=str(fork.get("w_plus_summary") or ""),
                w_minus_summary=str(fork.get("w_minus_summary") or ""),
                w_plus_value=ans_plus,
                w_minus_value=ans_minus,
                w_plus_sandbox_ok=w_plus_ok,
                w_minus_sandbox_ok=w_minus_ok,
                computed_voi=0.0,
                probe_cost=0.0,
            )

        if not probes_spec:
            return CounterfactualVerdict(
                decision="ABSTAIN",
                chosen_probe=None,
                final_answer="UNANSWERABLE",
                verified_divergence=True,
                w_plus_summary=str(fork.get("w_plus_summary") or ""),
                w_minus_summary=str(fork.get("w_minus_summary") or ""),
                w_plus_value=ans_plus,
                w_minus_value=ans_minus,
                w_plus_sandbox_ok=w_plus_ok,
                w_minus_sandbox_ok=w_minus_ok,
                computed_voi=round(expected_avoided_loss, 4),
                probe_cost=0.0,
                clarifying_question=str(fork.get("clarifying_question") or "Недостаточно данных для выбора между W+ и W-."),
            )

        if net_voi <= 0.0:
            # Probe is more expensive than expected error cost even under divergence -> rational DIRECT decision
            return CounterfactualVerdict(
                decision="DIRECT",
                chosen_probe=None,
                final_answer=ans_plus,
                verified_divergence=True,
                w_plus_summary=str(fork.get("w_plus_summary") or ""),
                w_minus_summary=str(fork.get("w_minus_summary") or ""),
                w_plus_value=ans_plus,
                w_minus_value=ans_minus,
                w_plus_sandbox_ok=w_plus_ok,
                w_minus_sandbox_ok=w_minus_ok,
                computed_voi=round(expected_avoided_loss, 4),
                probe_cost=0.0,
            )

        # Select the probe `q*` that separates W+ from W- (`probe_outputs_plus[q] != probe_outputs_minus[q]`)
        p_out_plus = fork.get("probe_outputs_plus") if isinstance(fork.get("probe_outputs_plus"), dict) else {}
        p_out_minus = fork.get("probe_outputs_minus") if isinstance(fork.get("probe_outputs_minus"), dict) else {}
        splitting_probes = [
            k for k in sorted(probes_spec.keys())
            if _values_differ(p_out_plus.get(k), p_out_minus.get(k))
        ]
        llm_pref = str(fork.get("best_discriminating_probe") or "").strip()
        if llm_pref in splitting_probes:
            chosen_probe = llm_pref
        elif splitting_probes:
            chosen_probe = splitting_probes[0]
        elif llm_pref in probes_spec:
            chosen_probe = llm_pref
        else:
            chosen_probe = sorted(probes_spec.keys())[0]

        if probe_exec_fn is None:
            return CounterfactualVerdict(
                decision="PROBE",
                chosen_probe=chosen_probe,
                final_answer=None,
                verified_divergence=True,
                w_plus_summary=str(fork.get("w_plus_summary") or ""),
                w_minus_summary=str(fork.get("w_minus_summary") or ""),
                w_plus_value=ans_plus,
                w_minus_value=ans_minus,
                w_plus_sandbox_ok=w_plus_ok,
                w_minus_sandbox_ok=w_minus_ok,
                computed_voi=round(expected_avoided_loss, 4),
                probe_cost=float(probe_cost),
            )

        # Execute the chosen discriminating probe and collapse `{W+, W-}` to the true answer!
        probe_obs = str(probe_exec_fn(chosen_probe))
        collapse_prompt = (
            "You are THESEUS Counterfactual Collapse Solver.\n"
            f"PROBLEM:\n{problem}\n\n"
            f"Earlier you identified two consistent worlds:\n"
            f"- W+ ({fork.get('w_plus_summary')}): predicted answer = {ans_plus}, predicted probe `{chosen_probe}` = {p_out_plus.get(chosen_probe)}\n"
            f"- W- ({fork.get('w_minus_summary')}): predicted answer = {ans_minus}, predicted probe `{chosen_probe}` = {p_out_minus.get(chosen_probe)}\n\n"
            f"ACTUAL OBSERVED RESULT OF PROBE `{chosen_probe}` ({probes_spec[chosen_probe]}):\n"
            f"{probe_obs}\n\n"
            "Write a short flat Python 3.12 verification snippet `python_final` (only arithmetic, `min`/`max`/`abs`/`sum`/`round`, NO imports, NO `def`/`lambda`, NO IO/underscores, "
            "last line = exact final answer incorporating the probe observation) and return STRICT JSON:\n"
            '{"python_final": "...", "final_answer": 0}'
        )
        col = llm_json(collapse_prompt) or {}
        final_ans = col.get("final_answer", ans_plus)
        py_final = str(col.get("python_final") or "").strip()
        if py_final:
            try:
                r_fin = run_sandboxed_verifier("python", py_final)
                if r_fin.get("ok") and r_fin.get("exact_value") is not None:
                    final_ans = r_fin["exact_value"]
            except Exception:
                pass

        return CounterfactualVerdict(
            decision="PROBE",
            chosen_probe=chosen_probe,
            final_answer=final_ans,
            verified_divergence=True,
            w_plus_summary=str(fork.get("w_plus_summary") or ""),
            w_minus_summary=str(fork.get("w_minus_summary") or ""),
            w_plus_value=ans_plus,
            w_minus_value=ans_minus,
            w_plus_sandbox_ok=w_plus_ok,
            w_minus_sandbox_ok=w_minus_ok,
            computed_voi=round(expected_avoided_loss, 4),
            probe_cost=float(probe_cost),
            probe_observation=probe_obs,
        )
