"""THESEUS v3.0 · Move 2: Drop-In Cognitive Bridges for OpenClaw, Hermes Agent, Claude Code & Cursor.

Turns THESEUS into a 1-command prefrontal cortex upgrade (`python -m theseus init --target ...`)
for existing agent ecosystems without forcing users to abandon their favorite tools/messengers.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]


def build_mcp_server_entry(disable_code_exec: bool = False) -> dict[str, Any]:
    py_exe = sys.executable.replace("\\", "/")
    local_script = REPO_ROOT / "theseus_mcp.py"
    if local_script.exists():
        args = ["-B", "-X", "utf8", str(local_script.resolve()).replace("\\", "/")]
    else:
        args = ["-B", "-X", "utf8", "-m", "theseus_mcp"]
    if disable_code_exec:
        args.append("--disable-code-exec")
    return {"command": py_exe, "args": args}


def render_openclaw_skill_md() -> str:
    mcp_script = str((REPO_ROOT / "theseus_mcp.py").resolve()).replace("\\", "/")
    return (
        "---\n"
        "name: theseus-cognitive-cortex\n"
        "description: Replaces flat rotting MEMORY.md notes with THESEUS ATMS causal memory, predictive dissonance belief revision, self-healing causal skills, and counterfactual command guardrails.\n"
        "version: 3.0.0\n"
        "---\n\n"
        "# THESEUS Cognitive Cortex Bridge for OpenClaw\n\n"
        "Use THESEUS whenever recording durable facts, updating changing project assumptions, learning reusable skills, or running irreversible shell/SQL/git commands:\n\n"
        "1. **Causal Memory Instead of Flat `MEMORY.md` Append:**\n"
        "   - Call MCP tool `theseus_remember` (with `capsule_id` and `support` roots) or `theseus_ingest_episode` so downstream derived rules/skills automatically quarantine when upstream premises change.\n"
        "2. **Silent Drift Reconciliation (`0` revocation keywords needed):**\n"
        "   - When new logs, sensor outputs, or API errors contradict prior expectations, call `theseus_reconcile_dissonance` to isolate the broken root assumption.\n"
        "3. **Counterfactual Guardrail Before Irreversible Commands:**\n"
        "   - Before running `rm -rf`, `git push --force`, `git reset --hard`, `DROP/DELETE/UPDATE`, or `kubectl delete`, call `theseus_guard_command` (or `python -m theseus guard \"<cmd>\"`) and obey `PAUSE_ASK_ONE_QUESTION`.\n\n"
        f"**MCP Server Path:** `{mcp_script}`\n"
    )


def render_hermes_skill_md() -> str:
    mcp_script = str((REPO_ROOT / "theseus_mcp.py").resolve()).replace("\\", "/")
    return (
        "---\n"
        "name: theseus-atms-cortex\n"
        "description: Upgrades Hermes Agent procedural skills and MEMORY.md with THESEUS v3.0 ATMS provenance, self-healing causal skills, and zero-shot counterfactual verification.\n"
        "version: 3.0.0\n"
        "tags: [memory, atms, counterfactual, safety, mcp]\n"
        "---\n\n"
        "# THESEUS Prefrontal Cortex for Hermes Agent\n\n"
        "Connect Hermes Agent's MCP client to `theseus_mcp.py` (`stdio` transport) to prevent long-horizon `MEMORY.md` and `SKILL.md` rot:\n\n"
        "- **Ingest & Migrate Flat Memory:** `python -m theseus import-markdown ~/.hermes/MEMORY.md`\n"
        "- **Self-Healing Skills:** Register procedural workflows via `theseus_register_causal_skill` with `support_roots` so skills quarantine automatically when APIs/configs drift.\n"
        "- **Counterfactual Command Brake:** Call `theseus_guard_command` prior to destructive shell/database actions.\n\n"
        f"**MCP Entrypoint:** `python -B -X utf8 {mcp_script}`\n"
    )


def install_bridge(
    target: str,
    *,
    workspace_dir: str | Path = ".",
    dry_run: bool = False,
) -> dict[str, Any]:
    """Install THESEUS MCP & skill bridge into `claude-code`, `cursor`, `openclaw`, `hermes`, or `all`."""
    ws = Path(workspace_dir).resolve()
    targets = ["claude-code", "cursor", "openclaw", "hermes"] if target == "all" else [target.lower()]
    entry = build_mcp_server_entry()
    actions: list[dict[str, Any]] = []

    for tgt in targets:
        if tgt in ("claude-code", "antigravity"):
            mcp_file = ws / ".mcp.json"
            existing = json.loads(mcp_file.read_text(encoding="utf-8")) if mcp_file.exists() else {}
            existing.setdefault("mcpServers", {})["theseus"] = entry
            if not dry_run:
                mcp_file.parent.mkdir(parents=True, exist_ok=True)
                mcp_file.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
            actions.append({"target": tgt, "path": str(mcp_file), "written": not dry_run})

        elif tgt == "cursor":
            mcp_file = ws / ".cursor" / "mcp.json"
            existing = json.loads(mcp_file.read_text(encoding="utf-8")) if mcp_file.exists() else {}
            existing.setdefault("mcpServers", {})["theseus"] = entry
            if not dry_run:
                mcp_file.parent.mkdir(parents=True, exist_ok=True)
                mcp_file.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
            actions.append({"target": "cursor", "path": str(mcp_file), "written": not dry_run})

        elif tgt == "openclaw":
            sk_file = ws / ".openclaw" / "skills" / "theseus-cognitive-cortex" / "SKILL.md"
            content = render_openclaw_skill_md()
            if not dry_run:
                sk_file.parent.mkdir(parents=True, exist_ok=True)
                sk_file.write_text(content, encoding="utf-8")
            actions.append({"target": "openclaw", "path": str(sk_file), "written": not dry_run})

        elif tgt == "hermes":
            sk_file = ws / ".hermes" / "skills" / "theseus-atms-cortex" / "SKILL.md"
            content = render_hermes_skill_md()
            if not dry_run:
                sk_file.parent.mkdir(parents=True, exist_ok=True)
                sk_file.write_text(content, encoding="utf-8")
            actions.append({"target": "hermes", "path": str(sk_file), "written": not dry_run})

        else:
            raise ValueError(f"Неизвестная цель интеграции: {tgt}")

    return {"ok": True, "workspace": str(ws), "dry_run": dry_run, "installed_bridges": actions}
