"""THESEUS v3.5 Unified CLI (`python -m theseus` / `theseus`).

Commands:
  theseus doctor                                                    # Zero-token environment & provider check
  theseus run "<task>" [--workspace .] [--max-steps 6] [--yes]      # Autonomous causal coding/ops agent
  theseus chat [--workspace .]                                      # Interactive terminal agent REPL
  theseus export-trajectories [--format all|dpo|openai-sft]         # Export verified DPO & SFT datasets
  theseus init --target <all|openclaw|hermes|claude-code|cursor>    # 1-command ecosystem bridges
  theseus import-markdown <path/to/MEMORY.md> [--bio theseus-core]  # Migrate flat MEMORY.md -> ATMS graph
  theseus guard "<shell/git/sql command>"                           # Pre-execution Counterfactual W- brake
  theseus capsule <list|build-starters|verify|install|export> ...   # Portable .theseus.json containers
  theseus daemon --watch <file_or_dir> [--once]                     # 0-token SHA-256 file pulse + Telegram
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time

from nous.harness.cortex import _load_local_env
from theseus.agent import TheseusAutonomousAgent, run_doctor
from theseus.capsules import (
    DEFAULT_CAPSULES_DIR,
    build_builtin_starter_capsules,
    verify_capsule_document,
)
from theseus.install import install_bridge
from theseus.sdk import TheseusHarness
from theseus.trajectories import CognitiveTrajectoryExporter


def _interactive_confirm(guard_verdict: dict) -> bool:
    if not sys.stdin.isatty():
        return False
    print("\n[THESEUS Counterfactual W- Safety Brake]", flush=True)
    print(f"  Command : {guard_verdict.get('command')}", flush=True)
    print(f"  W- World: {guard_verdict.get('counterfactual_failure_world')}", flush=True)
    print(f"  Question: {guard_verdict.get('single_clarifying_question')}", flush=True)
    ans = input("  Approve execution? [y/N]: ").strip().lower()
    return ans in ("y", "yes")


def main() -> None:
    parser = argparse.ArgumentParser(description="THESEUS v3.5 · Unified Cognitive Harness & Autonomous Agent CLI")
    sub = parser.add_subparsers(dest="cmd")

    # 1. doctor
    p_doc = sub.add_parser("doctor", help="Zero-token environment, provider, SQLite chain, and sandbox diagnostics")
    p_doc.add_argument("--workspace", default=".", help="Workspace directory to inspect")
    p_doc.add_argument("--no-ollama-probe", action="store_true", help="Skip localhost:11434 HTTP probe")

    # 2. run (Autonomous causal ReAct coding/ops agent)
    p_run = sub.add_parser("run", help="Execute an autonomous task with ATMS dissonance & Counterfactual W- safety")
    p_run.add_argument("task", help="Engineering or operations task description")
    p_run.add_argument("--workspace", default=".", help="Target workspace directory")
    p_run.add_argument("--bio", default="theseus-core", help="Biography ID")
    p_run.add_argument("--db", default="", help="Optional SQLite DB path")
    p_run.add_argument("--max-steps", type=int, default=6, help="Maximum ReAct tool iterations")
    p_run.add_argument("--no-shell", action="store_true", help="Disable shell execution")
    p_run.add_argument("--yes", action="store_true", help="Auto-approve non-HARD_BLOCK W- prompts")

    # 3. chat (Interactive terminal REPL)
    p_chat = sub.add_parser("chat", help="Start interactive terminal REPL with THESEUS autonomous agent")
    p_chat.add_argument("--workspace", default=".", help="Target workspace directory")
    p_chat.add_argument("--bio", default="theseus-core", help="Biography ID")
    p_chat.add_argument("--db", default="", help="Optional SQLite DB path")
    p_chat.add_argument("--max-steps", type=int, default=6, help="Max tool iterations per user turn")

    # 4. export-trajectories (DPO & OpenAI SFT dataset generator)
    p_exp = sub.add_parser("export-trajectories", help="Export verified DPO preference pairs & OpenAI SFT JSONL datasets")
    p_exp.add_argument("--format", default="all", choices=["all", "dpo", "openai-sft"], help="Dataset export format")
    p_exp.add_argument("--source", default="all", choices=["all", "sqlite", "benchmarks"], help="Trajectory sources")
    p_exp.add_argument("--out", default="runtime/trajectories", help="Output directory for JSONL & SHA-256 manifest")
    p_exp.add_argument("--bio", default="theseus-core", help="Biography ID for SQLite @revN harvest")
    p_exp.add_argument("--db", default="", help="Optional SQLite DB path")

    # 5. init (Trojan-horse bridge installer)
    p_init = sub.add_parser("init", help="Install THESEUS bridge into OpenClaw, Hermes, Claude Code, or Cursor")
    p_init.add_argument("--target", default="all", choices=["all", "openclaw", "hermes", "claude-code", "cursor", "antigravity"])
    p_init.add_argument("--workspace", default=".", help="Target workspace directory")
    p_init.add_argument("--dry-run", action="store_true", help="Preview generated bridge paths without writing")

    # 6. import-markdown (Migrate flat MEMORY.md -> ATMS graph)
    p_imp = sub.add_parser("import-markdown", help="Migrate flat OpenClaw/Hermes MEMORY.md into ATMS SQLite graph")
    p_imp.add_argument("path", help="Path to MEMORY.md or daily markdown log")
    p_imp.add_argument("--bio", default="theseus-core", help="Target biography ID")
    p_imp.add_argument("--db", default="", help="Optional SQLite DB path")

    # 7. guard (Counterfactual command guardrail)
    p_grd = sub.add_parser("guard", help="Evaluate a shell/git/SQL/kubectl command with Counterfactual W- Guardrail")
    p_grd.add_argument("command_str", help="Command string to inspect before execution")
    p_grd.add_argument("--context", default="", help="Optional execution context")

    # 8. capsule (.theseus.json ecosystem)
    p_cap = sub.add_parser("capsule", help="Manage .theseus.json portable cognitive experience capsules")
    p_cap.add_argument("action", choices=["list", "build-starters", "verify", "install", "export"])
    p_cap.add_argument("--file", default="", help="Path to .theseus.json file")
    p_cap.add_argument("--bio", default="theseus-core", help="Target/source biography ID")
    p_cap.add_argument("--db", default="", help="Optional SQLite DB path")
    p_cap.add_argument("--name", default="custom-capsule", help="Capsule name (for export)")
    p_cap.add_argument("--domain", default="general_engineering", help="Capsule domain (for export)")

    # 9. daemon (0-Token Pulse & Surprise-Only Wakeup + optional Telegram)
    p_dmn = sub.add_parser("daemon", help="Run 0-Token SHA-256 Pulse & Surprise-Only Wakeup Daemon")
    p_dmn.add_argument("--watch", default="ROADMAP-100.md", help="File path to bind as watched ATMS root")
    p_dmn.add_argument("--bio", default="theseus-core", help="Biography ID")
    p_dmn.add_argument("--db", default="", help="Optional SQLite DB path")
    p_dmn.add_argument("--interval", type=float, default=10.0, help="Seconds between 0-token SHA-256 ticks")
    p_dmn.add_argument("--once", action="store_true", help="Run a single 0-token tick and exit")

    args = parser.parse_args()

    if args.cmd == "doctor":
        rep = run_doctor(workspace_dir=args.workspace, probe_ollama=not args.no_ollama_probe)
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return

    if args.cmd == "run":
        th = TheseusHarness(bio_id=args.bio, db_path=args.db or None)
        confirm = (lambda _g: True) if args.yes else _interactive_confirm
        agent = TheseusAutonomousAgent(
            th,
            workspace_dir=args.workspace,
            allow_shell=not args.no_shell,
            confirm_fn=confirm,
        )
        rep = agent.run_task(args.task, max_steps=args.max_steps)
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return

    if args.cmd == "chat":
        th = TheseusHarness(bio_id=args.bio, db_path=args.db or None)
        agent = TheseusAutonomousAgent(th, workspace_dir=args.workspace, confirm_fn=_interactive_confirm)
        print(f"THESEUS v3.5 Interactive Session (workspace={Path(args.workspace).resolve()})", flush=True)
        print("Type a task, `/doctor`, `/export`, or `exit`.", flush=True)
        while True:
            try:
                user_in = input("\ntheseus> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not user_in:
                continue
            if user_in.lower() in ("exit", "quit", "/exit", "/quit"):
                break
            if user_in.lower() == "/doctor":
                print(json.dumps(run_doctor(th, workspace_dir=args.workspace), ensure_ascii=False, indent=2))
                continue
            if user_in.lower() == "/export":
                exp = CognitiveTrajectoryExporter(th).export_to_disk("runtime/trajectories")
                print(json.dumps(exp, ensure_ascii=False, indent=2))
                continue
            res = agent.run_task(user_in, max_steps=args.max_steps)
            print(f"\n[THESEUS · {res['steps_taken']} steps · {res['elapsed_ms']} ms]\n{res['final_answer']}", flush=True)
        return

    if args.cmd == "export-trajectories":
        th = TheseusHarness(bio_id=args.bio, db_path=args.db or None)
        manifest = CognitiveTrajectoryExporter(th).export_to_disk(args.out, fmt=args.format, source=args.source)
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
        return

    if args.cmd == "init":
        rep = install_bridge(args.target, workspace_dir=args.workspace, dry_run=args.dry_run)
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return

    if args.cmd == "import-markdown":
        md_text = Path(args.path).read_text(encoding="utf-8")
        th = TheseusHarness(bio_id=args.bio, db_path=args.db or None)
        rep = th.ingest_episode(md_text, use_llm=False)
        print(json.dumps({"imported_from": args.path, "bio_id": args.bio, **rep}, ensure_ascii=False, indent=2))
        return

    if args.cmd == "guard":
        th = TheseusHarness()
        rep = th.guard_command(args.command_str, context=args.context)
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return

    if args.cmd == "capsule":
        if args.action == "build-starters":
            built = build_builtin_starter_capsules()
            print(json.dumps({"built_capsules": built}, ensure_ascii=False, indent=2))
            return
        if args.action == "list":
            if not DEFAULT_CAPSULES_DIR.exists():
                build_builtin_starter_capsules()
            items = []
            for fp in sorted(DEFAULT_CAPSULES_DIR.glob("*.theseus.json")):
                doc = json.loads(fp.read_text(encoding="utf-8"))
                ver = verify_capsule_document(doc, run_skill_probes=False)
                items.append({
                    "file": fp.name,
                    "name": doc.get("name"),
                    "domain": doc.get("domain"),
                    "skills": len(doc.get("causal_skills") or []),
                    "laws": len(doc.get("atms_roots") or []) + len(doc.get("atms_derived_laws") or []),
                    "sha256_valid": ver["sha256_ok"],
                })
            print(json.dumps({"capsules": items}, ensure_ascii=False, indent=2))
            return
        if args.action == "verify":
            doc = json.loads(Path(args.file).read_text(encoding="utf-8"))
            ver = verify_capsule_document(doc, run_skill_probes=True)
            print(json.dumps(ver, ensure_ascii=False, indent=2))
            if not ver["valid"]:
                raise SystemExit(1)
            return
        if args.action == "install":
            th = TheseusHarness(bio_id=args.bio, db_path=args.db or None)
            rep = th.install_capsule_v3(args.file)
            print(json.dumps(rep, ensure_ascii=False, indent=2))
            return
        if args.action == "export":
            th = TheseusHarness(bio_id=args.bio, db_path=args.db or None)
            out_p = args.file or f"capsules/{args.name}.theseus.json"
            doc = th.export_capsule_v3(args.name, args.domain, out_path=out_p)
            print(json.dumps({"exported": out_p, "sha256": doc["sha256"]}, ensure_ascii=False, indent=2))
            return

    if args.cmd == "daemon":
        env = _load_local_env()
        th = TheseusHarness(bio_id=args.bio, db_path=args.db or None)
        dmn = th.create_live_daemon(
            telegram_token=env.get("TELEGRAM_BOT_TOKEN", ""),
            telegram_chat_id=env.get("TELEGRAM_CHAT_ID", ""),
        )
        bound = dmn.watch_file_as_root(args.watch)
        if args.once:
            tick = dmn.tick_zero_token()
            print(json.dumps({"bound": bound, "tick": tick}, ensure_ascii=False, indent=2))
            return
        print(f"THESEUS Live 0-Token Daemon watching {bound['path']} (0 tokens spent while idle)...", flush=True)
        try:
            while True:
                tick = dmn.tick_zero_token()
                if tick["file_drift_detected"]:
                    print(json.dumps(tick, ensure_ascii=False), flush=True)
                time.sleep(args.interval)
        except KeyboardInterrupt:
            return

    parser.print_help()


if __name__ == "__main__":
    main()
