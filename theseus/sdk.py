"""THESEUS Core · Embeddable Python SDK (`from theseus import TheseusHarness`).

Extends the ATMS Causal Memory & Sandboxed Verification core (`CognitiveHarness`) with
the two higher-order cognitive organs:
  1. `observe_and_reconcile(...)` — Predictive Dissonance & ATMS Nogood Root Diagnosis
     (autonomous belief revision from raw observations with zero revocation keywords).
  2. `counterfactual_rehearse(...)` — Zero-Shot Counterfactual Twin-World Simulation
     (`W+` vs `W-` with isolated Python sandbox witness verification and zero screen hints).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from nous.harness.cortex import _extract_json_object
from nous.sdk import CognitiveHarness
from theseus.cognition import (
    CounterfactualRehearsalEngine,
    CounterfactualVerdict,
    DissonanceDiagnosis,
    PredictiveDissonanceEngine,
)


class TheseusHarness(CognitiveHarness):
    """THESEUS Cognitive Harness around any interchangeable LLM (`Claude`, `GPT`, `Gemini`, `Qwen`)."""

    def __init__(
        self,
        bio_id: str = "theseus-core",
        db_path: str | Path | None = None,
        name: str = "Агент Тесей",
        role: str = "Когнитивный харнесс непрерывного познания",
    ) -> None:
        super().__init__(bio_id=bio_id, db_path=db_path, name=name, role=role)
        self.dissonance_engine = PredictiveDissonanceEngine()
        self.counterfactual_engine = CounterfactualRehearsalEngine()

    def _default_llm_json_adapter(
        self,
        llm: Callable[[str], str] | None = None,
        llm_json: Callable[[str], dict[str, Any]] | None = None,
    ) -> Callable[[str], dict[str, Any]]:
        if llm_json is not None:
            return llm_json
        if llm is not None:
            def _from_text_llm(prompt: str) -> dict[str, Any]:
                raw = llm(prompt)
                return _extract_json_object(raw) or {}
            return _from_text_llm

        def _from_engine(prompt: str) -> dict[str, Any]:
            state, _ = self.store.load_state(self.bio_id)
            resp = self.router.generate(
                state.self_model.active_cortex,
                state,
                [{"role": "user", "content": prompt}],
                allow_tools=False,
            )
            return _extract_json_object(resp.reply) or {}

        return _from_engine

    def observe_and_reconcile(
        self,
        observations: list[str],
        *,
        llm: Callable[[str], str] | None = None,
        llm_json: Callable[[str], dict[str, Any]] | None = None,
        probe_fn: Callable[[str], str] | None = None,
        available_probes: set[str] | None = None,
        max_probes: int = 1,
    ) -> dict[str, Any]:
        """Reconcile active ATMS beliefs against raw observations via Predictive Dissonance & Nogood diagnosis."""
        adapter = self._default_llm_json_adapter(llm=llm, llm_json=llm_json)
        diag: DissonanceDiagnosis = self.dissonance_engine.reconcile(
            self,
            observations,
            llm_json=adapter,
            probe_fn=probe_fn,
            available_probes=available_probes,
            max_probes=max_probes,
        )
        return diag.to_dict()

    def counterfactual_rehearse(
        self,
        problem: str,
        candidate_probes: dict[str, str] | None = None,
        *,
        llm: Callable[[str], str] | None = None,
        llm_json: Callable[[str], dict[str, Any]] | None = None,
        probe_exec_fn: Callable[[str], str] | None = None,
        error_penalty: float = 10.0,
        probe_cost: float = 2.5,
    ) -> dict[str, Any]:
        """Run zero-shot Counterfactual Twin-World simulation (`W+` vs `W-`) before acting."""
        adapter = self._default_llm_json_adapter(llm=llm, llm_json=llm_json)
        verdict: CounterfactualVerdict = self.counterfactual_engine.rehearse(
            problem,
            candidate_probes=candidate_probes,
            llm_json=adapter,
            probe_exec_fn=probe_exec_fn,
            error_penalty=error_penalty,
            probe_cost=probe_cost,
        )
        return verdict.to_dict()


__all__ = ["TheseusHarness", "CognitiveHarness"]
