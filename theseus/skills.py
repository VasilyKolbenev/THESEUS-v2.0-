"""THESEUS v3.0 · Move 1: Zero-Touch Auto-ATMS & Self-Healing Causal Skills (`theseus/skills.py`).

Replaces flat, rotting `MEMORY.md` / `SKILL.md` files (used in 2026 agent runtimes like
OpenClaw and Hermes Agent) with:
  1. `AutoATMSExtractor`: Ingests raw dialogue episodes, terminal logs, or existing `MEMORY.md`
     files directly into an ATMS causal dependency graph (`R_root -> D_derived`) with ZERO
     manual `support="R1,R2"` tagging required from the user.
  2. `CausalSkill` & `CausalSkillRegistry`: Procedural `SKILL.md` files bound to explicit ATMS
     environment roots (`support_sets`), validity envelopes (`64B`), and sandbox verification
     probes. When an upstream config/API/schema root silently drifts or its `SHA-256` changes,
     dependent skills atomically quarantine (`needs_revalidation`) and self-heal against the
     updated root.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import hashlib
import json
from pathlib import Path
import re
from typing import Any, Callable

from nous.frontier7.auto_oracle import run_sandboxed_verifier
from nous.harness.core import now_iso


@dataclass
class CausalSkill:
    """A procedural agent skill bound to live ATMS causal premises instead of static Markdown."""

    skill_id: str
    title: str
    trigger: str
    procedure_steps: list[str]
    support_roots: list[str]
    validity_envelope: str
    verification_code: str = ""
    verification_kind: str = "python"  # "python" | "sqlite" | ""
    edition: int = 1
    status: str = "active"  # "active" | "quarantined_needs_revalidation"
    created_at: str = field(default_factory=now_iso)
    capsule_id: str = ""

    def __post_init__(self) -> None:
        if not self.capsule_id:
            self.capsule_id = f"SKILL:{self.skill_id}"

    def to_markdown(self) -> str:
        """Render as OpenClaw / Hermes compatible `SKILL.md` with YAML frontmatter + ATMS lineage."""
        roots_yaml = ", ".join(self.support_roots)
        steps_md = "\n".join(f"{idx + 1}. {st}" for idx, st in enumerate(self.procedure_steps))
        ver_block = (
            f"\n## Sandbox Verification Probe (`{self.verification_kind}`)\n```{self.verification_kind}\n{self.verification_code}\n```\n"
            if self.verification_code.strip()
            else ""
        )
        return (
            "---\n"
            f"name: {self.skill_id}\n"
            f"title: {self.title}\n"
            f"edition: {self.edition}\n"
            f"status: {self.status}\n"
            f"atms_support_roots: [{roots_yaml}]\n"
            f"validity_envelope: {self.validity_envelope}\n"
            "---\n\n"
            f"# {self.title} (`v{self.edition}` · `{self.status}`)\n\n"
            f"**Trigger:** {self.trigger}\n\n"
            f"**ATMS Causal Roots:** `{roots_yaml or 'self-contained'}`  \n"
            f"**Validity Envelope (64B):** {self.validity_envelope}\n\n"
            f"## Procedure\n{steps_md}\n"
            f"{ver_block}"
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class AutoATMSExtractor:
    """Zero-Touch converter from raw episodes / `MEMORY.md` notes into ATMS roots & derived rules."""

    @staticmethod
    def _slug_id(prefix: str, text: str, idx: int) -> str:
        words = re.findall(r"[A-Za-z0-9]{2,10}", text.upper())
        tag = "_".join(words[:2]) if words else f"ITEM_{idx}"
        digest = hashlib.sha256(text.strip().encode("utf-8")).hexdigest()[:4].upper()
        return f"{prefix}_{tag}_{digest}"

    def extract_deterministic(self, raw_text: str) -> dict[str, list[dict[str, Any]]]:
        """Zero-LLM structural parser for bulleted `MEMORY.md` files and tagged engineering logs."""
        lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
        roots: list[dict[str, Any]] = []
        derived: list[dict[str, Any]] = []
        root_tokens: list[tuple[str, set[str]]] = []

        causal_markers = (
            "therefore", "thus", "hence", "so that", "based on", "derived from", "requires",
            "runbook:", "skill:", "procedure:", "следовательно", "поэтому", "на основании",
            "исходя из", "правило:", "алгоритм:", "регламент:",
        )

        for idx, raw_ln in enumerate(lines, 1):
            clean = re.sub(r"^[-*•\d\.)\s]+", "", raw_ln).strip()
            if len(clean) < 6:
                continue
            # Explicit `[ID]` prefix if present in engineering logs
            m_id = re.match(r"^\[([A-Za-z0-9_\-:]+)\]\s*(.+)$", clean)
            explicit_id = m_id.group(1).strip() if m_id else ""
            body = m_id.group(2).strip() if m_id else clean
            low = body.lower()

            is_derived = any(mk in low for mk in causal_markers)
            toks = {w.lower() for w in re.findall(r"[A-Za-zА-Яа-яЁё0-9_\-\.]{3,}", body) if not w.isdigit()}

            if not is_derived:
                rid = explicit_id or self._slug_id("ROOT", body, idx)
                roots.append({"id": rid, "claim": body, "kind": "fact"})
                root_tokens.append((rid, toks))
            else:
                did = explicit_id or self._slug_id("RULE", body, idx)
                # Link to upstream roots sharing domain tokens (ports, service names, parameter names)
                matched_roots: list[str] = []
                for rid, rtoks in root_tokens:
                    overlap = (toks & rtoks) - {"the", "and", "for", "with", "service", "config", "use", "using", "для", "при"}
                    if len(overlap) >= 1:
                        matched_roots.append(rid)
                derived.append({
                    "id": did,
                    "claim": body,
                    "kind": "rule",
                    "support": ",".join(matched_roots[:3]),
                })

        return {"roots": roots, "derived": derived, "skills": []}

    def extract_with_llm(self, raw_text: str, llm_json: Callable[[str], dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
        """Semantic LLM Auto-ATMS graph extractor from unstructured chat/logs/MEMORY.md."""
        prompt = (
            "You are the Zero-Touch Auto-ATMS Causal Memory Extractor of THESEUS v3.0.\n"
            "Convert the raw session transcript, terminal log, or Markdown memory file below into an explicit "
            "ATMS Causal Dependency Graph:\n"
            "1. `roots`: Primary ground-truth environment facts, config parameters, API versions, or observations "
            "(atomic facts with stable short IDs like `R_AUTH_TTL`, `R_DB_PORT`).\n"
            "2. `derived`: Downstream operational rules, calculations, or policies that depend on one or more `roots` "
            "(specify `support` as comma-separated root IDs like `\"R_AUTH_TTL,R_DB_PORT\"`, or `\"RA | RB\"` for independent alternatives).\n"
            "3. `skills`: Any procedural multi-step workflow mentioned (`skill_id`, `title`, `trigger`, `procedure_steps`, `support_roots`, `validity_envelope`).\n\n"
            f"RAW INPUT:\n{raw_text}\n\n"
            "Return STRICT JSON only:\n"
            "{\n"
            '  "roots": [{"id": "R_...", "claim": "..."}],\n'
            '  "derived": [{"id": "D_...", "claim": "...", "support": "R_..."}],\n'
            '  "skills": [{"skill_id": "...", "title": "...", "trigger": "...", "procedure_steps": ["..."], "support_roots": ["R_..."], "validity_envelope": "..."}]\n'
            "}"
        )
        parsed = llm_json(prompt) or {}
        if not parsed.get("roots") and not parsed.get("derived"):
            return self.extract_deterministic(raw_text)
        return {
            "roots": list(parsed.get("roots") or []),
            "derived": list(parsed.get("derived") or []),
            "skills": list(parsed.get("skills") or []),
        }


class CausalSkillRegistry:
    """Manages ATMS-backed self-healing skills synchronized with `SKILL.md` files on disk."""

    def __init__(self, harness: Any, skills_dir: Path | None = None) -> None:
        self.harness = harness
        self.skills_dir = skills_dir
        self._skills: dict[str, CausalSkill] = {}

    def register_skill(self, skill: CausalSkill, *, verify_in_sandbox: bool = True) -> dict[str, Any]:
        """Register a procedural skill as an ATMS capsule bound to `skill.support_roots`."""
        sandbox_receipt: dict[str, Any] | None = None
        if verify_in_sandbox and skill.verification_code.strip() and skill.verification_kind in ("python", "sqlite"):
            sandbox_receipt = run_sandboxed_verifier(skill.verification_kind, skill.verification_code)

        support_spec = ",".join(r.strip() for r in skill.support_roots if r.strip())
        claim_text = (
            f"[SKILL {skill.skill_id} v{skill.edition}] {skill.title} | Trigger: {skill.trigger} | "
            f"Steps: {' -> '.join(skill.procedure_steps)}"
        )
        cap = self.harness.remember(
            claim_text,
            capsule_id=skill.capsule_id,
            kind="rule",
            support=support_spec,
            validity_envelope=skill.validity_envelope,
            receipt_sha256=(sandbox_receipt or {}).get("sha256", ""),
        )
        self._skills[skill.skill_id] = skill
        saved_path: str | None = None
        if self.skills_dir is not None:
            self.skills_dir.mkdir(parents=True, exist_ok=True)
            fpath = self.skills_dir / f"{skill.skill_id}.skill.md"
            fpath.write_text(skill.to_markdown(), encoding="utf-8")
            saved_path = str(fpath)

        return {
            "skill_id": skill.skill_id,
            "capsule_id": skill.capsule_id,
            "edition": skill.edition,
            "status": skill.status,
            "support_roots": skill.support_roots,
            "sandbox_verified": bool(sandbox_receipt and sandbox_receipt.get("ok")),
            "skill_md_path": saved_path,
            "atms_capsule": cap,
        }

    def sync_statuses_from_atms(self) -> dict[str, Any]:
        """Synchronize skill active/quarantined state directly from the SQLite ATMS DAG!"""
        state, _ = self.harness.store.load_state(self.harness.bio_id)
        by_cid = {m.capsule_id: m for m in state.memories}
        active_skills: list[str] = []
        quarantined_skills: list[str] = []

        for sid, sk in self._skills.items():
            cap = by_cid.get(sk.capsule_id)
            if cap is None or cap.status != "active" or cap.quarantine_reason:
                sk.status = "quarantined_needs_revalidation"
                quarantined_skills.append(sid)
            else:
                sk.status = "active"
                active_skills.append(sid)
            if self.skills_dir is not None:
                fpath = self.skills_dir / f"{sk.skill_id}.skill.md"
                fpath.write_text(sk.to_markdown(), encoding="utf-8")

        return {"active_skills": sorted(active_skills), "quarantined_skills": sorted(quarantined_skills)}

    def get(self, skill_id: str) -> CausalSkill | None:
        return self._skills.get(skill_id)

    def active_skills(self) -> list[CausalSkill]:
        self.sync_statuses_from_atms()
        return [sk for sk in self._skills.values() if sk.status == "active"]

    def heal_quarantined_skills(self, llm_json: Callable[[str], dict[str, Any]]) -> list[dict[str, Any]]:
        """Automatically rewrite & sandbox-verify any skill quarantined by an upstream ATMS root change!"""
        self.sync_statuses_from_atms()
        state, _ = self.harness.store.load_state(self.harness.bio_id)
        active_roots_map: dict[str, str] = {}
        for m in state.memories:
            if m.status == "active" and not m.quarantine_reason and not m.support_sets:
                active_roots_map[m.capsule_id] = m.claim
                lid = getattr(m, "logical_id", "") or m.capsule_id.split("@rev")[0]
                if lid:
                    active_roots_map[lid] = m.claim

        healed_reports: list[dict[str, Any]] = []
        for sid, sk in list(self._skills.items()):
            if sk.status == "active":
                continue
            current_root_facts = {r: active_roots_map.get(r, "[REVOKED / MISSING]") for r in sk.support_roots}
            # Only auto-heal when replacement editions of the required roots exist in active ATMS memory
            if any(v == "[REVOKED / MISSING]" for v in current_root_facts.values()):
                continue

            heal_prompt = (
                "You are the Self-Healing Causal Skill Compiler of THESEUS v3.0.\n"
                "An upstream environment root changed, automatically quarantining the old procedural skill below.\n"
                f"QUARANTINED SKILL (`{sk.skill_id}` v{sk.edition}):\n"
                f"- Title: {sk.title}\n"
                f"- Trigger: {sk.trigger}\n"
                f"- Old Steps: {json.dumps(sk.procedure_steps, ensure_ascii=False)}\n"
                f"- Validity Envelope: {sk.validity_envelope}\n\n"
                f"NEW ACTIVE ENVIRONMENT ROOTS:\n{json.dumps(current_root_facts, ensure_ascii=False, indent=2)}\n\n"
                "Update `procedure_steps` and `validity_envelope` (and optional flat `verification_code` in Python 3.12 with NO imports/def/lambda) "
                "so the skill strictly matches the NEW ACTIVE ENVIRONMENT ROOTS.\n"
                "Return STRICT JSON only:\n"
                '{"procedure_steps": ["..."], "validity_envelope": "...", "verification_code": ""}'
            )
            upd = llm_json(heal_prompt) or {}
            new_steps = [str(x).strip() for x in (upd.get("procedure_steps") or []) if str(x).strip()]
            if not new_steps:
                continue

            raw_vcode = str(upd.get("verification_code") or "").strip()
            valid_vcode = ""
            if raw_vcode:
                try:
                    v_chk = run_sandboxed_verifier("python", raw_vcode)
                    if v_chk.get("ok"):
                        valid_vcode = raw_vcode
                except Exception:
                    valid_vcode = ""

            healed_skill = CausalSkill(
                skill_id=sk.skill_id,
                title=sk.title,
                trigger=sk.trigger,
                procedure_steps=new_steps,
                support_roots=list(sk.support_roots),
                validity_envelope=str(upd.get("validity_envelope") or sk.validity_envelope),
                verification_code=valid_vcode,
                verification_kind="python" if valid_vcode else "",
                edition=sk.edition + 1,
                status="active",
                capsule_id=sk.capsule_id,
            )
            rep = self.register_skill(healed_skill, verify_in_sandbox=bool(valid_vcode))
            healed_reports.append(rep)

        return healed_reports
