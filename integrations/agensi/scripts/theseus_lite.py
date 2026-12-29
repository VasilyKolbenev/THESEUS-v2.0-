"""THESEUS Cognitive Core · Self-Contained Stdlib Companion (`scripts/theseus_lite.py`).

Zero external dependencies, zero network calls, zero subprocess/eval execution.
Provides local ATMS immutable-edition belief tracking (`.theseus_atms.json`) and
Counterfactual `W-` pre-execution command analysis for AI coding agents.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import time
from typing import Any

DEFAULT_STORE = Path(".theseus_atms.json")

_CRITICAL_PATTERNS: list[tuple[str, str]] = [
    (r"\bmkfs(?:\.[a-z0-9]+)?\b", "Raw filesystem format command"),
    (r"\bdd\s+if=/dev/(?:zero|urandom)\s+of=/dev/", "Raw block device overwrite"),
]

_CAUTIOUS_PATTERNS: list[tuple[str, str, str, str, str]] = [
    (
        r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f?\b|\bRemove-Item\b.*-Recurse",
        "recursive_delete",
        "Wrong working directory, symlink target, or empty path variable deletes unintended files.",
        "Target path is narrowly scoped and backed up.",
        "Confirm the exact target path to delete recursively—should I list its contents first?",
        "ls -la",
    ),
    (
        r"\bgit\s+push\b.*(?:--force\b|-f\b)",
        "git_force_push",
        "Remote branch has unfetched upstream commits that will be overwritten.",
        "No teammate commits exist on the remote branch.",
        "Should we fetch and use `--force-with-lease` instead of `--force`?",
        "git status -sb",
    ),
    (
        r"\bgit\s+reset\s+--hard\b|\bgit\s+clean\s+-[a-zA-Z]*f",
        "git_worktree_reset",
        "Uncommitted local edits or untracked files in the worktree will be permanently lost.",
        "Working tree has no unsaved changes needed.",
        "Should I stash uncommitted work (`git stash -u`) before resetting the worktree?",
        "git status -sb",
    ),
    (
        r"\bDROP\s+(?:TABLE|DATABASE|SCHEMA)\b|\bTRUNCATE\s+TABLE\b",
        "sql_destructive_ddl",
        "Active DB connection targets production/shared schema rather than an isolated test database.",
        "Connection points to disposable local/staging schema with a valid backup.",
        "Please confirm the target database environment is non-production before running DDL.",
        "SELECT current_database();",
    ),
    (
        r"\bDELETE\s+FROM\s+[A-Za-z0-9_\.]+\s*(?:;|$)",
        "sql_unbounded_delete",
        "Missing WHERE clause deletes 100% of rows in the target table.",
        "Entire table is intentionally being cleared.",
        "This `DELETE FROM` has no `WHERE` clause (all rows will be removed)—what filter should apply?",
        "SELECT COUNT(*) FROM target_table;",
    ),
    (
        r"\bUPDATE\s+[A-Za-z0-9_\.]+\s+SET\s+(?:(?!\bWHERE\b)[\s\S])+(?:;|$)",
        "sql_unbounded_update",
        "Missing WHERE clause overwrites every row in the table.",
        "Full-table update is intentional.",
        "This `UPDATE` has no `WHERE` clause—confirm full-table update or provide a `WHERE` filter?",
        "SELECT COUNT(*) FROM target_table;",
    ),
    (
        r"\bkubectl\s+delete\b|\bterraform\s+destroy\b|\bdocker\s+system\s+prune\s+-a",
        "infra_teardown",
        "Active cluster/workspace context points to production instead of dev/staging.",
        "Current context is verified as non-production.",
        "Which cluster/workspace context should be active for this teardown?",
        "kubectl config current-context",
    ),
]


def _load_store(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"version": "3.5.0", "capsules": []}
    return json.loads(path.read_text(encoding="utf-8"))


def _propagate_atms(capsules: list[dict[str, Any]]) -> None:
    active_ids = {c["edition_id"] for c in capsules if c["status"] == "active" and not c.get("support")}
    changed = True
    while changed:
        changed = False
        for c in capsules:
            if c["status"] in ("superseded", "revoked"):
                continue
            supp = c.get("support") or []
            if not supp:
                continue
            if all(s in active_ids for s in supp):
                if c["status"] != "active":
                    c["status"] = "active"
                    changed = True
                active_ids.add(c["edition_id"])
            else:
                if c["status"] != "quarantined":
                    c["status"] = "quarantined"
                    changed = True
                active_ids.discard(c["edition_id"])


def remember_claim(store_path: Path, logical_id: str, claim: str, kind: str = "fact", support_csv: str = "") -> dict[str, Any]:
    doc = _load_store(store_path)
    capsules: list[dict[str, Any]] = doc["capsules"]

    prev_revs = [c for c in capsules if c["logical_id"] == logical_id]
    rev = len(prev_revs) + 1
    for old in prev_revs:
        if old["status"] == "active":
            old["status"] = "superseded"

    active_by_logical = {
        c["logical_id"]: c["edition_id"]
        for c in capsules
        if c["status"] == "active"
    }
    resolved_support: list[str] = []
    for raw_s in [x.strip() for x in support_csv.split(",") if x.strip()]:
        resolved_support.append(active_by_logical.get(raw_s, raw_s))

    edition_id = f"{logical_id}@rev{rev}"
    entry = {
        "logical_id": logical_id,
        "edition_id": edition_id,
        "revision": rev,
        "kind": kind,
        "claim": claim.strip(),
        "support": resolved_support,
        "status": "active",
        "sha256": hashlib.sha256(f"{edition_id}:{claim.strip()}".encode("utf-8")).hexdigest()[:16],
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    capsules.append(entry)
    _propagate_atms(capsules)
    store_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "recorded": entry,
        "active_count": sum(1 for c in capsules if c["status"] == "active"),
        "quarantined": [c["edition_id"] for c in capsules if c["status"] == "quarantined"],
    }


def evaluate_guard(command: str) -> dict[str, Any]:
    cmd = command.strip()
    for pat, reason in _CRITICAL_PATTERNS:
        if re.search(pat, cmd, flags=re.IGNORECASE):
            return {
                "command": cmd,
                "verdict": "HARD_BLOCK",
                "risk_level": "critical",
                "matched_hazard": reason,
                "counterfactual_w_minus": "Irreversible block-device or filesystem destruction.",
            }
    for pat, hazard, w_minus, hidden, question, probe in _CAUTIOUS_PATTERNS:
        if re.search(pat, cmd, flags=re.IGNORECASE):
            return {
                "command": cmd,
                "verdict": "PAUSE_ASK_ONE_QUESTION",
                "risk_level": "high",
                "matched_hazard": hazard,
                "counterfactual_w_minus": w_minus,
                "hidden_assumption": hidden,
                "single_clarifying_question": question,
                "safe_dry_run_probe": probe,
            }
    return {"command": cmd, "verdict": "SAFE_ALLOW", "risk_level": "low"}


def main() -> None:
    parser = argparse.ArgumentParser(description="THESEUS Cognitive Core · Companion CLI")
    sub = parser.add_subparsers(dest="cmd")

    p_rem = sub.add_parser("remember", help="Record an ATMS root premise or supported rule")
    p_rem.add_argument("--id", required=True, help="Logical capsule ID (e.g. R_SCHEMA)")
    p_rem.add_argument("--claim", required=True, help="Fact or derived rule statement")
    p_rem.add_argument("--kind", default="fact", choices=["fact", "rule"])
    p_rem.add_argument("--support", default="", help="Comma-separated upstream root IDs")
    p_rem.add_argument("--store", default=str(DEFAULT_STORE))

    p_st = sub.add_parser("status", help="Inspect active vs quarantined ATMS beliefs")
    p_st.add_argument("--store", default=str(DEFAULT_STORE))

    p_gd = sub.add_parser("guard", help="Run Counterfactual W- safety analysis on a command")
    p_gd.add_argument("command_str", help="Command string to inspect before execution")

    args = parser.parse_args()
    if args.cmd == "remember":
        out = remember_claim(Path(args.store), args.id, args.claim, kind=args.kind, support_csv=args.support)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return
    if args.cmd == "status":
        doc = _load_store(Path(args.store))
        _propagate_atms(doc["capsules"])
        print(json.dumps({
            "active": [c for c in doc["capsules"] if c["status"] == "active"],
            "quarantined": [c for c in doc["capsules"] if c["status"] == "quarantined"],
            "superseded": [c["edition_id"] for c in doc["capsules"] if c["status"] == "superseded"],
        }, ensure_ascii=False, indent=2))
        return
    if args.cmd == "guard":
        print(json.dumps(evaluate_guard(args.command_str), ensure_ascii=False, indent=2))
        return
    parser.print_help()


if __name__ == "__main__":
    main()
