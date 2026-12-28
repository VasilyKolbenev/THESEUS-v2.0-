"""NOUS Core · Embeddable Python SDK (`from nous import CognitiveHarness`).

Drop-in epistemic & cognitive wrapper around ANY callable LLM, OpenAI/Anthropic/Gemini
client, LangGraph node, or local Ollama model — zero external pip dependencies.

Self-contained Quickstart (runs cleanly on a fresh SQLite DB):
    from nous import CognitiveHarness

    nh = CognitiveHarness(bio_id="prod-sre-agent", db_path="runtime/nous_sdk.sqlite")
    nh.remember("Incident #14: EU replica lag elevated", capsule_id="inc-14", kind="fact")
    nh.remember("CPU <= 72% -> READ_LOCAL; > 72% -> REPLICA_SHED", capsule_id="rule-eu", support="inc-14")
    rev = nh.revoke("inc-14")  # Atomically quarantines 'rule-eu' in the same SQLite transaction
    crystal = nh.sleep_512b()  # L1 constitutional law cache <= 512 compressed bytes
    out = nh.wrap_call(
        "Посчитай 14 шагов: x = 17; x = (x * 73 + 19) % 9973",
        llm=lambda enriched_prompt: enriched_prompt,
        allow_code_execution=True,
    )
"""
from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any, Callable

from nous.frontier7.auto_oracle import (
    infer_dag_from_raw_documents,
    run_sandboxed_verifier,
    synthesize_and_run_end_to_end_oracle,
)
from nous.frontier7.metabolic_sleep import HARD_BYTE_CEILING
from nous.frontier7.mrna import transcribe_mrna
from nous.frontier7.pulse import NoeticPulseDaemon
from nous.frontier7.society import compute_cross_agent_independent_roots
from nous.frontier7.studio_api import bind_path_to_pulse_radar, crystallize_metabolic_sleep_512b
from nous.harness.core import (
    CognitiveState,
    MemoryCapsule,
    compete_workspace,
    detect_domain,
    now_iso,
    parse_support_sets_spec,
    propagate_memory_dag,
)
from nous.harness.cortex import CortexRouter
from nous.harness.proprioception import live_proprioceptive_check
from nous.harness.store import DEFAULT_DB, BiographyStore, NoeticEngine


class CognitiveHarness:
    """Embeddable Epistemic & Cognitive Harness around any interchangeable LLM."""

    def __init__(
        self,
        bio_id: str = "cedar-v6",
        db_path: str | Path | None = None,
        name: str = "NOUS Agent",
        role: str = "Автономный инженерный контур",
    ) -> None:
        resolved_db = Path(db_path) if db_path is not None else DEFAULT_DB
        self.store = BiographyStore(resolved_db)
        self.router = CortexRouter()
        self.engine = NoeticEngine(store=self.store, router=self.router)
        self.pulse = NoeticPulseDaemon(self.store, bio_id=bio_id)
        self.bio_id = bio_id

        with self.store.lock:
            existing = {b["bio_id"] for b in self.store.list_biographies()}
            if bio_id not in existing:
                seed = CognitiveState(
                    bio_id=bio_id,
                    name=name,
                    role=role,
                    values=["Точность и инструментальная проверяемость выше гладкого рассказа."],
                )
                compete_workspace("", seed, autonomous=False)
                self.store.save_new_biography(seed, genesis_note="SDK initialization")

    def status(self) -> dict[str, Any]:
        """Return calibrated self-risk matrix S_t, memory health, and SHA-256 chain status."""
        snap = self.engine.snapshot_view(self.bio_id)
        chain = self.store.verify_chain(self.bio_id)
        sm = snap.get("self_model") or {}
        dom_cal = (sm.get("metrics") or {}).get("per_domain") or sm.get("domains") or {}
        return {
            "bio_id": self.bio_id,
            "tick": snap["tick"],
            "active_cortex": sm.get("active_cortex", ""),
            "domain_calibration": dom_cal,
            "active_memories": sum(1 for m in snap["memories"] if m["status"] == "active" and not m["quarantine_reason"]),
            "quarantined_zombies": sum(1 for m in snap["memories"] if m["quarantine_reason"] or m["status"] == "revoked"),
            "chain_verified": chain["valid"],
            "head_sha256": chain["head_hash"],
        }

    def remember(
        self,
        claim: str,
        *,
        capsule_id: str = "",
        kind: str = "rule",
        provenance: str = "",
        receipt_sha256: str = "",
        validity_envelope: str = "Рабочий инвариант среды",
        revocation_clause: str = "Отзыв первоисточника",
        support: str = "",
        overwrite: bool = True,
    ) -> dict[str, Any]:
        """Record an epistemic capsule with honest provenance, 64B envelope, and causal support DAG.

        Note: `provenance` defaults to `'user_statement'` unless `receipt_sha256` is supplied
        (which upgrades provenance to `'direct_tool_receipt'`), preventing unverified claims
        from masquerading as tool-verified receipts.
        """
        eff_prov = provenance.strip() or ("direct_tool_receipt" if receipt_sha256.strip() else "user_statement")
        receipts = [receipt_sha256.strip()] if receipt_sha256.strip() else []

        with self.store.lock:
            state, _ = self.store.load_state(self.bio_id)
            superseded_rev_id: str | None = None
            if capsule_id.strip():
                cid = capsule_id.strip()
                existing_idx = next((i for i, m in enumerate(state.memories) if m.capsule_id == cid), None)
                if existing_idx is not None:
                    if not overwrite:
                        raise ValueError(f"Капсула '{cid}' уже существует в биографии '{self.bio_id}'.")
                    old_cap = state.memories[existing_idx]
                    if old_cap.claim == claim.strip() and old_cap.status == "active" and not old_cap.quarantine_reason:
                        old_cap.n_confirm += 1
                        self.store.commit_event(state, "sdk_reconfirm", {"capsule_id": cid, "n_confirm": old_cap.n_confirm})
                        return asdict(old_cap)
                    # ATMS Immutable Edition Rule: archive mutated capsule under `cid@revN` (revoked) and
                    # rebind existing dependents to `cid@revN` so stale derived claims (e.g. old totals/estimates)
                    # are atomically quarantined until explicitly recomputed against the new edition!
                    rev_num = sum(1 for m in state.memories if m.capsule_id.startswith(f"{cid}@rev")) + 1
                    superseded_rev_id = f"{cid}@rev{rev_num}"
                    old_cap.capsule_id = superseded_rev_id
                    old_cap.status = "revoked"
                    for dep in state.memories:
                        if dep is old_cap or not dep.support_sets:
                            continue
                        dep.support_sets = [
                            [superseded_rev_id if tok == cid else tok for tok in conj]
                            for conj in dep.support_sets
                        ]
            else:
                existing_ids = {m.capsule_id for m in state.memories}
                seq = len(state.memories) + 1
                cid = f"cap-{state.tick}-{seq}"
                while cid in existing_ids:
                    seq += 1
                    cid = f"cap-{state.tick}-{seq}"

            sup_sets = parse_support_sets_spec(support) if support.strip() else []
            known_ids = {m.capsule_id for m in state.memories} | {cid}
            for clause in sup_sets:
                for ext_id in clause:
                    if ext_id not in known_ids:
                        state.memories.append(
                            MemoryCapsule(
                                capsule_id=ext_id,
                                tick=state.tick,
                                created_at=now_iso(),
                                author_cortex="nous-sdk",
                                kind="fact",
                                claim=f"[Внешняя первичная опора: {ext_id}]",
                                provenance="user_statement",
                                validity_envelope="Автоматически зарегистрированный внешний источник",
                                revocation_clause=f"Отзыв через nh.revoke('{ext_id}')",
                            )
                        )
                        known_ids.add(ext_id)
            cap = MemoryCapsule(
                capsule_id=cid,
                tick=state.tick,
                created_at=now_iso(),
                author_cortex="nous-sdk",
                kind=kind,
                claim=claim.strip(),
                provenance=eff_prov,
                validity_envelope=validity_envelope,
                revocation_clause=revocation_clause,
                receipt_hashes=receipts,
                support_sets=sup_sets,
            )
            state.memories.append(cap)
            dag_rep = propagate_memory_dag(state.memories)
            self.store.commit_event(
                state,
                "sdk_remember",
                {
                    "capsule_id": cid,
                    "superseded_edition": superseded_rev_id,
                    "invalidated_dependents": dag_rep.get("quarantined_zombies", []) if superseded_rev_id else [],
                    "provenance": eff_prov,
                    "support": sup_sets,
                },
            )
            out_cap = asdict(cap)
            if superseded_rev_id:
                out_cap["superseded_edition"] = superseded_rev_id
                out_cap["invalidated_dependents"] = dag_rep.get("quarantined_zombies", [])
            return out_cap

    def revoke(self, capsule_id: str) -> dict[str, Any]:
        """Atomically retract a root capsule (or external source ID) and quarantine dependent rules in one transaction."""
        target = capsule_id.strip()
        if not target:
            raise ValueError("Пустой идентификатор для отзыва.")

        with self.store.lock:
            state, _ = self.store.load_state(self.bio_id)
            hit = next((m for m in state.memories if m.capsule_id == target), None)
            referenced_as_external = any(
                any(target in clause for clause in (m.support_sets or []))
                for m in state.memories
            )
            if hit is None and not referenced_as_external:
                raise KeyError(f"Источник или капсула '{target}' не найдены в биографии '{self.bio_id}'.")

            if hit is not None:
                hit.status = "revoked"
            else:
                # Materialize a tombstoned root capsule so `propagate_memory_dag` atomically quarantines all dependents
                state.memories.append(
                    MemoryCapsule(
                        capsule_id=target,
                        tick=state.tick,
                        created_at=now_iso(),
                        author_cortex="nous-sdk",
                        kind="fact",
                        claim=f"[ОТОЗВАННЫЙ ПЕРВОИСТОЧНИК {target}]",
                        provenance="revocation_tombstone",
                        validity_envelope="Томбстоун внешнего первоисточника",
                        revocation_clause="Отозван через SDK.revoke()",
                        status="revoked",
                    )
                )

            dag_report = propagate_memory_dag(state.memories)
            self.store.commit_event(
                state,
                "sdk_revoke_atomic",
                {"revoked_id": target, "quarantined_zombies": dag_report.get("quarantined_zombies", [])},
            )
            return {
                "revoked_id": target,
                "atomic_commit": True,
                "quarantined_zombies": dag_report.get("quarantined_zombies", []),
            }

    def active_claims(self) -> list[str]:
        """Return only currently active, non-quarantined memory claims."""
        snap = self.engine.snapshot_view(self.bio_id)
        return [
            m["claim"]
            for m in snap["memories"]
            if m["status"] == "active" and not m["quarantine_reason"]
        ]

    def sleep_512b(self) -> dict[str, Any]:
        """Consolidate active laws & domain scars into the L1 Constitutional Cache (`<= 512` compressed bytes)."""
        res = crystallize_metabolic_sleep_512b(self.engine, self.bio_id, inject_zombie_demo=False)
        c = res["crystal"]
        return {
            "compressed_bytes": c["compressed_bytes"],
            "hard_ceiling_bytes": HARD_BYTE_CEILING,
            "compression_ratio": c["compression_ratio"],
            "sha256": c["sha256"],
            "payload": c["payload"],
        }

    def filter_raw_rag(self, raw_documents: list[str]) -> dict[str, Any]:
        """Filter raw untagged RAG chunks end-to-end, quarantining zombie derived notes after retractions."""
        return infer_dag_from_raw_documents(raw_documents)

    def verify(self, kind: str, code: str, *, isolate_process: bool = True) -> dict[str, Any]:
        """Run isolated child-process Python 3.12 (`kind='python'`) or `:memory:` SQLite3 (`kind='sqlite'`)."""
        return run_sandboxed_verifier(kind, code, isolate_process=isolate_process)

    def audit_consensus(self, peer_claims: list[dict[str, Any]]) -> dict[str, Any]:
        """Deduplicate multi-agent debate claims to active primary SHA-256 roots and Brier `S_t^other` weights."""
        roots = compute_cross_agent_independent_roots(peer_claims)
        scored: dict[str, float] = {}
        for side, r_info in roots.items():
            peers = [c for c in peer_claims if str(c.get("side", "A")) == side]
            best_comp = max((max(0.02, 1.0 - float(p.get("brier", 0.25))) ** 2 for p in peers), default=0.25)
            scored[side] = round(int(r_info["independent_primary_roots"]) * 1.35 + best_comp, 4)
        winner = max(scored, key=lambda k: scored[k]) if scored else None
        return {"recommended_side": winner, "weights": scored, "root_lineage": roots}

    def bind_radar(self, path: str, validity_envelope: str = "") -> dict[str, Any]:
        """Bind a workspace file or folder to 0-token SHA-256 proprioceptive drift monitoring (`F7-05`)."""
        return bind_path_to_pulse_radar(self.engine, self.pulse, self.bio_id, path, validity_envelope)

    def check_radar(self, dt_hours: float = 0.25) -> dict[str, Any]:
        """Run a 0-token subcortical heartbeat checking all bound files for SHA-256 drift."""
        with self.store.lock:
            state, _ = self.store.load_state(self.bio_id)
            step = self.pulse.step_pulse(state, dt_hours=dt_hours, invoke_live_cortex=False)
            self.store.commit_event(state, "sdk_radar_pulse", {"woke_cortex": step["woke_cortex"]})
            return step

    def export_theseus(self) -> dict[str, Any]:
        """Export the `~1 KB` Portable Identity & Calibration Kernel (`0` chat lines, `N6-04`)."""
        return self.engine.export_theseus(self.bio_id)

    def transplant_theseus(self, capsule_uri: str, new_name: str = "NOUS Vessel") -> dict[str, Any]:
        """Transplant a Theseus identity capsule into a clean vessel biography."""
        return self.engine.transplant_theseus(capsule_uri, name=new_name)

    def wrap_call(
        self,
        prompt: str,
        llm: Callable[[str], str] | None = None,
        rag_chunks: list[str] | None = None,
        *,
        allow_code_execution: bool = False,
    ) -> dict[str, Any]:
        """Wrap ANY user LLM function `llm(enriched_prompt) -> str` with NOUS cognitive organs.

        Security default: `allow_code_execution=False` disables automatic code/SQL execution on
        untrusted user prompts unless explicitly opted in (`allow_code_execution=True`), in which
        case verification runs in a secret-scrubbed isolated child process with a 4.0s OS timeout.
        """
        state, _ = self.store.load_state(self.bio_id)
        domain = detect_domain(prompt)
        prop = live_proprioceptive_check(prompt)
        ws = compete_workspace(prompt, state, autonomous=False, proprioception=prop)
        capsule_uri = self.engine.export_theseus(self.bio_id)["capsule_uri"]
        mrna = transcribe_mrna(capsule_uri, prompt)
        oracle = (
            synthesize_and_run_end_to_end_oracle(prompt, router=self.router, active_cid=state.self_model.active_cortex)
            if allow_code_execution
            else None
        )

        rag_report = self.filter_raw_rag(rag_chunks) if rag_chunks else None
        p_risk = float(prop["proprioceptive_risk"]) if (prop and prop.get("active")) else None
        cal_risk = state.self_model.blend_self_risk(p_risk if p_risk is not None else 0.18, domain)
        if oracle is not None:
            cal_risk = round(min(cal_risk, 0.04), 4)

        active_rules = [
            m.claim for m in state.memories
            if m.status == "active" and not m.quarantine_reason and m.kind in ("rule", "fact")
        ]
        injected_rules = active_rules[-8:]

        mrna_body = mrna.get("mrna_text") or mrna.get("codon_text") or ""
        context_lines = [
            f"[NOUS L1 mRNA ({mrna['locus']}:{mrna['subkey']}, {mrna['mrna_bytes']}B)]: {mrna_body}",
            f"[Калиброванный риск домена {domain}]: {round(cal_risk * 100, 1)}%",
        ]
        if injected_rules:
            context_lines.append("[Активные правила памяти]:\n" + "\n".join(f"- {r}" for r in injected_rules))
        if rag_report:
            context_lines.append(
                f"[Каузальный фильтр RAG (активно {len(rag_report['active_docs'])}, в карантине {len(rag_report['quarantined_docs'])})]:\n"
                + "\n".join(f"- {d}" for d in rag_report["active_docs"])
            )
        if oracle:
            context_lines.append(
                f"[Вывод изолированного верификатора ({oracle['kind']}, sha256:{oracle['sha256'][:12]})]: {oracle['exact_value']}"
            )

        enriched_prompt = "\n".join(context_lines) + f"\n\n[Запрос]: {prompt}"
        if llm is not None:
            reply = llm(enriched_prompt)
        else:
            # Pass unified enriched context (RAG filter + verifier receipt) to built-in engine too!
            res = self.engine.step_turn(self.bio_id, enriched_prompt)
            reply = res["reply"]

        return {
            "reply": reply,
            "enriched_prompt": enriched_prompt,
            "domain": domain,
            "calibrated_risk": cal_risk,
            "active_rules_total": len(active_rules),
            "active_rules_injected": len(injected_rules),
            "code_execution_enabled": allow_code_execution,
            "mrna": mrna,
            "oracle_receipt": oracle,
            "rag_filter": rag_report,
            "workspace_winners": [w["title"] for w in ws.winners],
        }
