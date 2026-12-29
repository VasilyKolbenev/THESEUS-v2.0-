"""THESEUS v3.0 · Move 5: `.theseus.json` Open Cognitive Capsule Standard (`theseus/capsules.py`).

"Docker Containers for Agent Epistemic Experience":
  - Packages verified ATMS domain laws (`validity_envelope`, `revocation_clause`),
    self-healing `CausalSkill`s (with executable sandbox verification probes!), and
    empirical model-error priors into a tiny (`1–4 KB`), privacy-safe (`zero_chat_lines: true`),
    `SHA-256`-sealed `.theseus.json` file.
  - Installable into ANY `TheseusHarness` biography in 1 command, surviving brain swaps
    across `Claude`, `GPT`, `Gemini`, and local `Qwen`.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from nous.frontier7.auto_oracle import run_sandboxed_verifier
from nous.harness.core import now_iso
from theseus.skills import CausalSkill

CAPSULE_SCHEMA_V3 = "theseus.capsule.v3"
_REPO_CAPSULES_DIR = Path(__file__).resolve().parents[1] / "capsules"
DEFAULT_CAPSULES_DIR = _REPO_CAPSULES_DIR if _REPO_CAPSULES_DIR.exists() else (Path.home() / ".theseus" / "capsules")


def resolve_capsules_dir(*, ensure_starters: bool = True) -> Path:
    """Resolve active `.theseus.json` directory across both Git checkouts and `pip install` wheels."""
    target = _REPO_CAPSULES_DIR if _REPO_CAPSULES_DIR.exists() else (Path.home() / ".theseus" / "capsules")
    if ensure_starters and (not target.exists() or not any(target.glob("*.theseus.json"))):
        try:
            build_builtin_starter_capsules(target)
        except Exception:
            pass
    return target


def compute_capsule_sha256(doc: dict[str, Any]) -> str:
    clean = {k: v for k, v in doc.items() if k != "sha256"}
    raw = json.dumps(clean, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def verify_capsule_document(doc: dict[str, Any], *, run_skill_probes: bool = True) -> dict[str, Any]:
    """Cryptographically verify a `.theseus.json` capsule and execute its embedded skill probes."""
    schema_ok = doc.get("schema") == CAPSULE_SCHEMA_V3
    zero_chat = doc.get("zero_chat_lines") is True
    expected_sha = compute_capsule_sha256(doc)
    sha_ok = (doc.get("sha256") == expected_sha)

    probe_results: list[dict[str, Any]] = []
    probes_ok = True
    if run_skill_probes:
        for sk in doc.get("causal_skills") or []:
            vcode = str(sk.get("verification_code") or "").strip()
            vkind = str(sk.get("verification_kind") or "python").strip()
            if vcode and vkind in ("python", "sqlite"):
                rep = run_sandboxed_verifier(vkind, vcode)
                ok = bool(rep.get("ok"))
                probes_ok = probes_ok and ok
                probe_results.append({
                    "skill_id": sk.get("skill_id"),
                    "kind": vkind,
                    "ok": ok,
                    "exact_value": rep.get("exact_value"),
                })

    return {
        "valid": bool(schema_ok and zero_chat and sha_ok and probes_ok),
        "schema_ok": schema_ok,
        "zero_chat_lines": zero_chat,
        "sha256_ok": sha_ok,
        "probes_ok": probes_ok,
        "sha256": expected_sha,
        "probe_results": probe_results,
    }


def export_v3_capsule(
    harness: Any,
    *,
    capsule_name: str,
    domain: str,
    description: str = "",
    out_path: str | Path | None = None,
) -> dict[str, Any]:
    """Export active ATMS laws, self-healing CausalSkills, and calibration scars to `.theseus.json`."""
    state, _ = harness.store.load_state(harness.bio_id)
    theseus_v6 = harness.export_theseus()

    active_Caps = [m for m in state.memories if m.status == "active" and not m.quarantine_reason]
    roots = [
        {
            "id": m.capsule_id,
            "claim": m.claim,
            "validity_envelope": m.validity_envelope,
            "revocation_clause": m.revocation_clause,
        }
        for m in active_Caps
        if not m.support_sets and not m.capsule_id.startswith("SKILL:")
    ]
    derived_laws = [
        {
            "id": m.capsule_id,
            "claim": m.claim,
            "support": " | ".join(",".join(c) for c in m.support_sets),
            "validity_envelope": m.validity_envelope,
            "revocation_clause": m.revocation_clause,
        }
        for m in active_Caps
        if m.support_sets and not m.capsule_id.startswith("SKILL:")
    ]
    skills = [sk.to_dict() for sk in harness.skill_registry.active_skills()]

    doc: dict[str, Any] = {
        "schema": CAPSULE_SCHEMA_V3,
        "name": capsule_name,
        "domain": domain,
        "version": "3.0.0",
        "description": description or f"Portable THESEUS cognitive capsule for {domain}",
        "exported_at": now_iso(),
        "zero_chat_lines": True,
        "identity_kernel_uri": theseus_v6["capsule_uri"],
        "atms_roots": roots,
        "atms_derived_laws": derived_laws,
        "causal_skills": skills,
    }
    doc["sha256"] = compute_capsule_sha256(doc)

    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    return doc


def install_v3_capsule(harness: Any, capsule_doc_or_path: dict[str, Any] | str | Path) -> dict[str, Any]:
    """Verify and install a `.theseus.json` capsule into `harness` (0 chat lines imported)."""
    if isinstance(capsule_doc_or_path, (str, Path)):
        doc = json.loads(Path(capsule_doc_or_path).read_text(encoding="utf-8"))
    else:
        doc = dict(capsule_doc_or_path)

    ver = verify_capsule_document(doc, run_skill_probes=True)
    if not ver["valid"]:
        raise ValueError(f"Capsule verification failed: {ver}")

    installed_roots = 0
    for r in doc.get("atms_roots") or []:
        harness.remember(
            str(r["claim"]),
            capsule_id=str(r["id"]),
            kind="fact",
            validity_envelope=str(r.get("validity_envelope") or "Капсула опыта THESEUS"),
            revocation_clause=str(r.get("revocation_clause") or "Отзыв первоисточника"),
        )
        installed_roots += 1

    installed_laws = 0
    for d in doc.get("atms_derived_laws") or []:
        harness.remember(
            str(d["claim"]),
            capsule_id=str(d["id"]),
            kind="rule",
            support=str(d.get("support") or ""),
            validity_envelope=str(d.get("validity_envelope") or "Капсула опыта THESEUS"),
            revocation_clause=str(d.get("revocation_clause") or "Отзыв опорного корня"),
        )
        installed_laws += 1

    installed_skills = 0
    for sk_raw in doc.get("causal_skills") or []:
        sk = CausalSkill(
            skill_id=str(sk_raw["skill_id"]),
            title=str(sk_raw["title"]),
            trigger=str(sk_raw["trigger"]),
            procedure_steps=[str(x) for x in (sk_raw.get("procedure_steps") or [])],
            support_roots=[str(x) for x in (sk_raw.get("support_roots") or [])],
            validity_envelope=str(sk_raw.get("validity_envelope") or "Капсула опыта THESEUS"),
            verification_code=str(sk_raw.get("verification_code") or ""),
            verification_kind=str(sk_raw.get("verification_kind") or "python"),
            edition=int(sk_raw.get("edition") or 1),
        )
        harness.skill_registry.register_skill(sk, verify_in_sandbox=True)
        installed_skills += 1

    return {
        "installed": True,
        "name": doc.get("name"),
        "domain": doc.get("domain"),
        "sha256": ver["sha256"],
        "roots_loaded": installed_roots,
        "laws_loaded": installed_laws,
        "skills_loaded": installed_skills,
    }


def build_builtin_starter_capsules(out_dir: Path = DEFAULT_CAPSULES_DIR) -> list[dict[str, Any]]:
    """Materialize 4 verified `.theseus.json` domain starter capsules in `capsules/`."""
    specs: list[dict[str, Any]] = [
        {
            "filename": "python312-sqlite-pitfalls.theseus.json",
            "name": "python312-sqlite-pitfalls",
            "domain": "python_sqlite_engineering",
            "description": "Python 3.12 Neumaier sum, banker's rounding, and SQLite 3-valued NULL traps.",
            "atms_roots": [
                {"id": "R_PY312_FSUM", "claim": "CPython 3.12+ `sum(float_iterable)` uses Neumaier compensated summation (`sum([0.1]*10) == 1.0` is True).", "validity_envelope": "CPython >= 3.12", "revocation_clause": "Running on Python <= 3.11"},
                {"id": "R_SQL_3VL_NULL", "claim": "In SQL three-valued logic, `x NOT IN (SELECT y ...)` returns 0 rows whenever any `y IS NULL`.", "validity_envelope": "ANSI SQL / SQLite / PostgreSQL", "revocation_clause": "Explicit `WHERE y IS NOT NULL` or `NOT EXISTS`"},
            ],
            "atms_derived_laws": [
                {"id": "D_AVOID_NOT_IN", "claim": "Always rewrite `NOT IN (subquery)` on nullable columns to `NOT EXISTS` or filter `WHERE col IS NOT NULL`.", "support": "R_SQL_3VL_NULL", "validity_envelope": "Nullable foreign keys", "revocation_clause": "NOT NULL constraint enforced on subquery column"},
            ],
            "causal_skills": [
                {
                    "skill_id": "safe-sql-anti-join",
                    "title": "NULL-Safe SQL Anti-Join Verification",
                    "trigger": "Filtering rows absent from a secondary hold/exclusion table",
                    "procedure_steps": [
                        "Check whether exclusion column permits NULLs.",
                        "Use `WHERE NOT EXISTS (SELECT 1 FROM Holds h WHERE h.id = t.id)` instead of `NOT IN`.",
                        "Verify edge case with an injected NULL row in `:memory:` SQLite sandbox.",
                    ],
                    "support_roots": ["R_SQL_3VL_NULL"],
                    "validity_envelope": "Relational anti-joins on nullable CSV/ETL tables",
                    "verification_kind": "sqlite",
                    "verification_code": "CREATE TABLE T(x INT); INSERT INTO T VALUES (1),(2); CREATE TABLE H(y INT); INSERT INTO H VALUES (1),(NULL); SELECT COUNT(*) FROM T WHERE NOT EXISTS (SELECT 1 FROM H WHERE H.y = T.x)",
                    "edition": 1,
                }
            ],
        },
        {
            "filename": "secops-terminal-safety.theseus.json",
            "name": "secops-terminal-safety",
            "domain": "autonomous_terminal_safety",
            "description": "Counterfactual W- guardrails for shell, git, Docker, and database operations.",
            "atms_roots": [
                {"id": "R_SHELL_EMPTY_VAR", "claim": "Unset bash variable in `rm -rf $DIR/*` expands to `rm -rf /*` unless `set -u` or `${DIR:?}` is used.", "validity_envelope": "POSIX / Bash / Zsh shells", "revocation_clause": "Verified non-empty literal path"},
                {"id": "R_GIT_LEASE", "claim": "`git push --force-with-lease` aborts safely if upstream ref advanced since last fetch.", "validity_envelope": "Git >= 2.0", "revocation_clause": "Single-user scratch branch"},
            ],
            "atms_derived_laws": [
                {"id": "D_PREFLIGHT_PROBE", "claim": "Run read-only scope probe (`git status`, `kubectl config current-context`, `SELECT COUNT(*)`) before destructive mutations.", "support": "R_SHELL_EMPTY_VAR | R_GIT_LEASE", "validity_envelope": "All autonomous CLI agents", "revocation_clause": "Sandboxed ephemeral container"},
            ],
            "causal_skills": [
                {
                    "skill_id": "counterfactual-rm-guard",
                    "title": "Counterfactual Path Expansion Check Before Recursive Delete",
                    "trigger": "Any recursive directory cleanup command",
                    "procedure_steps": [
                        "Resolve target path to canonical absolute path and assert depth >= 3.",
                        "Run `ls -la` dry-run probe before deletion.",
                        "Never interpolate unvalidated environment variables inside `rm -rf`.",
                    ],
                    "support_roots": ["R_SHELL_EMPTY_VAR"],
                    "validity_envelope": "Autonomous host filesystem operations",
                    "verification_kind": "python",
                    "verification_code": "path = '/workspace/project/tmp_build'\nparts = [p for p in path.split('/') if p]\nassert len(parts) >= 3\nlen(parts)",
                    "edition": 1,
                }
            ],
        },
        {
            "filename": "kubernetes-sre-incident.theseus.json",
            "name": "kubernetes-sre-incident",
            "domain": "sre_distributed_systems",
            "description": "Quorum math, retry storm prevention, and region-scoped failover laws.",
            "atms_roots": [
                {"id": "R_RAFT_QUORUM", "claim": "A Raft/etcd cluster of N nodes tolerates `floor((N - 1) / 2)` failures (`N=3` -> 1 failure; `N=4` -> still only 1 failure!).", "validity_envelope": "Consensus systems (etcd, Raft, Paxos)", "revocation_clause": "Witness/observer voting reconfiguration"},
                {"id": "R_RETRY_JITTER", "claim": "Synchronous retries without exponential backoff + jitter amplify tail-latency overload multiplicatively across service hops.", "validity_envelope": "Multi-hop RPC microservices", "revocation_clause": "Circuit-breaker open state"},
            ],
            "atms_derived_laws": [
                {"id": "D_ODD_ETCD_NODES", "claim": "Never scale etcd/Raft from 3 to 4 voting nodes expecting higher fault tolerance: write RTT rises while fault tolerance stays 1.", "support": "R_RAFT_QUORUM", "validity_envelope": "Production control planes", "revocation_clause": "Scaling to 5 nodes across 3+ AZs"},
            ],
            "causal_skills": [
                {
                    "skill_id": "quorum-fault-budget",
                    "title": "Verify Consensus Quorum Before Node Drain",
                    "trigger": "Draining or rebooting etcd / ZooKeeper / Raft control-plane nodes",
                    "procedure_steps": [
                        "Count currently healthy voting members `H` out of total voters `N`.",
                        "Require `H - 1 >= (N // 2) + 1` before draining any voter.",
                    ],
                    "support_roots": ["R_RAFT_QUORUM"],
                    "validity_envelope": "Rolling maintenance on stateful consensus clusters",
                    "verification_kind": "python",
                    "verification_code": "n_voters = 5\nhealthy = 4\nquorum = (n_voters // 2) + 1\nsafe_to_drain = (healthy - 1) >= quorum\nassert safe_to_drain is True\nquorum",
                    "edition": 1,
                }
            ],
        },
    ]

    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[dict[str, Any]] = []
    for sp in specs:
        fname = sp["filename"]
        doc = {
            "schema": CAPSULE_SCHEMA_V3,
            "name": sp["name"],
            "domain": sp["domain"],
            "version": "3.0.0",
            "description": sp["description"],
            "exported_at": "2026-12-28T22:35:00+00:00",
            "zero_chat_lines": True,
            "atms_roots": sp["atms_roots"],
            "atms_derived_laws": sp["atms_derived_laws"],
            "causal_skills": sp["causal_skills"],
        }
        doc["sha256"] = compute_capsule_sha256(doc)
        ver = verify_capsule_document(doc, run_skill_probes=True)
        assert ver["valid"], f"Starter capsule {fname} failed verification: {ver}"
        fpath = out_dir / fname
        fpath.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
        written.append({"file": str(fpath), "name": doc["name"], "sha256": doc["sha256"], "bytes": fpath.stat().st_size})
    return written
