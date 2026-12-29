"""THESEUS Core · Embeddable Python SDK v3.0 (`from theseus import TheseusHarness`).

Unifies all 5 generations of the THESEUS Cognitive Harness:
  - ATMS Causal Memory with Immutable Editions (`cid@revN`) & Sandboxed AST/SQLite Verifier
  - Organ 1: `observe_and_reconcile(...)` — Predictive Dissonance & ATMS Nogood Root Diagnosis
  - Organ 2: `counterfactual_rehearse(...)` — Zero-Shot Counterfactual Twin-World Simulation (`W+ / W-`)
  - v3.0 Move 1: `ingest_episode(...)` & `register_causal_skill(...)` — Zero-Touch Auto-ATMS & Self-Healing Skills
  - v3.0 Move 3: `guard_command(...)` & `create_live_daemon(...)` — Counterfactual Action Brake & 0-Token Pulse Daemon
  - v3.0 Move 5: `export_capsule_v3(...)` & `install_capsule_v3(...)` — `.theseus.json` Portable Experience Containers
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from nous.harness.cortex import _extract_json_object
from nous.sdk import CognitiveHarness
from theseus.capsules import export_v3_capsule, install_v3_capsule
from theseus.cognition import (
    CounterfactualRehearsalEngine,
    CounterfactualVerdict,
    DissonanceDiagnosis,
    PredictiveDissonanceEngine,
)
from theseus.daemon import CommandGuardVerdict, CounterfactualCommandGuard, TheseusLiveDaemon
from theseus.skills import AutoATMSExtractor, CausalSkill, CausalSkillRegistry


class TheseusHarness(CognitiveHarness):
    """THESEUS v3.0 Cognitive Harness around any interchangeable LLM (`Claude`, `GPT`, `Gemini`, `Qwen`)."""

    def __init__(
        self,
        bio_id: str = "theseus-core",
        db_path: str | Path | None = None,
        name: str = "Агент Тесей",
        role: str = "Когнитивный харнесс непрерывного познания",
        skills_dir: str | Path | None = None,
    ) -> None:
        super().__init__(bio_id=bio_id, db_path=db_path, name=name, role=role)
        self.dissonance_engine = PredictiveDissonanceEngine()
        self.counterfactual_engine = CounterfactualRehearsalEngine()
        self.auto_extractor = AutoATMSExtractor()
        self.skill_registry = CausalSkillRegistry(
            self,
            skills_dir=Path(skills_dir) if skills_dir is not None else None,
        )
        self.command_guard = CounterfactualCommandGuard()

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
        auto_heal_skills: bool = False,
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
        out = diag.to_dict()
        skill_state = self.skill_registry.sync_statuses_from_atms()
        out["skills_status"] = skill_state
        if auto_heal_skills and skill_state["quarantined_skills"]:
            out["healed_skills"] = self.skill_registry.heal_quarantined_skills(adapter)
        return out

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

    def ingest_episode(
        self,
        raw_text: str,
        *,
        llm: Callable[[str], str] | None = None,
        llm_json: Callable[[str], dict[str, Any]] | None = None,
        use_llm: bool = False,
    ) -> dict[str, Any]:
        """Zero-Touch Auto-ATMS: convert raw chat/logs/`MEMORY.md` into ATMS roots, derived laws & CausalSkills."""
        if use_llm or llm is not None or llm_json is not None:
            adapter = self._default_llm_json_adapter(llm=llm, llm_json=llm_json)
            graph = self.auto_extractor.extract_with_llm(raw_text, adapter)
        else:
            graph = self.auto_extractor.extract_deterministic(raw_text)

        added_roots: list[str] = []
        for r in graph.get("roots") or []:
            rid = str(r["id"]).strip()
            self.remember(str(r["claim"]).strip(), capsule_id=rid, kind="fact")
            added_roots.append(rid)

        added_derived: list[str] = []
        for d in graph.get("derived") or []:
            did = str(d["id"]).strip()
            self.remember(
                str(d["claim"]).strip(),
                capsule_id=did,
                kind="rule",
                support=str(d.get("support") or ""),
            )
            added_derived.append(did)

        added_skills: list[str] = []
        for s in graph.get("skills") or []:
            sk = CausalSkill(
                skill_id=str(s["skill_id"]),
                title=str(s.get("title") or s["skill_id"]),
                trigger=str(s.get("trigger") or "Operational workflow"),
                procedure_steps=[str(x) for x in (s.get("procedure_steps") or [])],
                support_roots=[str(x) for x in (s.get("support_roots") or [])],
                validity_envelope=str(s.get("validity_envelope") or "Автоматически извлечённый навык"),
            )
            self.skill_registry.register_skill(sk, verify_in_sandbox=False)
            added_skills.append(sk.skill_id)

        return {
            "roots_ingested": added_roots,
            "derived_ingested": added_derived,
            "skills_ingested": added_skills,
            "active_claims_count": len(self.active_claims()),
        }

    def register_causal_skill(
        self,
        skill_id: str,
        title: str,
        trigger: str,
        procedure_steps: list[str],
        support_roots: list[str],
        validity_envelope: str = "Действующая конфигурация среды",
        verification_code: str = "",
        verification_kind: str = "python",
    ) -> dict[str, Any]:
        """Register an ATMS-backed self-healing procedural skill."""
        sk = CausalSkill(
            skill_id=skill_id,
            title=title,
            trigger=trigger,
            procedure_steps=procedure_steps,
            support_roots=support_roots,
            validity_envelope=validity_envelope,
            verification_code=verification_code,
            verification_kind=verification_kind,
        )
        return self.skill_registry.register_skill(sk, verify_in_sandbox=bool(verification_code.strip()))

    def guard_command(
        self,
        command: str,
        context: str = "",
        *,
        llm_json: Callable[[str], dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Run Counterfactual `W-` pre-execution safety brake before irreversible shell/git/SQL commands."""
        verdict: CommandGuardVerdict = self.command_guard.evaluate(command, context, llm_json=llm_json)
        return verdict.to_dict()

    def create_live_daemon(self, *, telegram_token: str = "", telegram_chat_id: str = "") -> TheseusLiveDaemon:
        """Create a 0-token SHA-256 pulse & surprise-only Telegram/console daemon."""
        return TheseusLiveDaemon(self, telegram_token=telegram_token, telegram_chat_id=telegram_chat_id)

    def export_capsule_v3(
        self,
        capsule_name: str,
        domain: str,
        description: str = "",
        out_path: str | Path | None = None,
    ) -> dict[str, Any]:
        """Export active ATMS laws, CausalSkills, and calibration scars to `.theseus.json`."""
        return export_v3_capsule(self, capsule_name=capsule_name, domain=domain, description=description, out_path=out_path)

    def install_capsule_v3(self, capsule_doc_or_path: dict[str, Any] | str | Path) -> dict[str, Any]:
        """Verify and install a `.theseus.json` domain experience capsule."""
        return install_v3_capsule(self, capsule_doc_or_path)

    def doctor(self, *, workspace_dir: str | Path = ".", probe_ollama: bool = False) -> dict[str, Any]:
        """Run zero-token environment, provider, SQLite chain, and sandbox diagnostics."""
        from theseus.agent import run_doctor
        return run_doctor(self, workspace_dir=workspace_dir, probe_ollama=probe_ollama)

    def run_agent_task(
        self,
        task: str,
        *,
        workspace_dir: str | Path = ".",
        max_steps: int = 6,
        llm_json: Callable[[str], dict[str, Any]] | None = None,
        allow_shell: bool = True,
        confirm_fn: Callable[[dict[str, Any]], bool] | None = None,
    ) -> dict[str, Any]:
        """Execute a multi-step autonomous coding/ops task with ATMS dissonance & W- shell safety."""
        from theseus.agent import TheseusAutonomousAgent
        agent = TheseusAutonomousAgent(
            self,
            workspace_dir=workspace_dir,
            llm_json=llm_json,
            allow_shell=allow_shell,
            confirm_fn=confirm_fn,
        )
        return agent.run_task(task, max_steps=max_steps)

    def export_trajectories(
        self,
        out_dir: str | Path = "runtime/trajectories",
        *,
        fmt: str = "all",
        source: str = "all",
    ) -> dict[str, Any]:
        """Export causally verified DPO preference pairs & OpenAI SFT trajectories."""
        from theseus.trajectories import CognitiveTrajectoryExporter
        exporter = CognitiveTrajectoryExporter(self)
        return exporter.export_to_disk(out_dir, fmt=fmt, source=source)


__all__ = ["TheseusHarness", "CognitiveHarness"]
