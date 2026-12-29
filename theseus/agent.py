"""THESEUS v3.5 · Zero-Friction Autonomous Agent & Environment Doctor (`theseus/agent.py`).

Provides:
  1. `run_doctor(...)`: Instant zero-token environment, provider, SQLite ATMS chain,
     sandboxed Python verifier, and `.theseus.json` capsule health check (`theseus doctor`).
  2. `WorkspaceToolbox`: Path-jailed developer tools (`list_files`, `read_file`, `search_code`,
     `write_file`, `edit_file`, `run_python_check`, `run_shell`) where EVERY shell/test command
     passes through `CounterfactualCommandGuard` (`W-` pre-execution safety brake) before running.
  3. `TheseusAutonomousAgent`: Multi-step ReAct coding & operations loop (`theseus run` / `theseus chat`)
     wired directly into `TheseusHarness` (ATMS active beliefs + `CausalSkill` injection, mid-loop
     predictive dissonance & skill self-healing on test/runtime failures, and automatic cognitive
     trajectory logging for `theseus export-trajectories`).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from typing import Any, Callable
import urllib.request

from nous.frontier7.auto_oracle import run_sandboxed_verifier
from nous.harness.cortex import _extract_json_object, _load_local_env
from theseus.capsules import resolve_capsules_dir, verify_capsule_document
from theseus.sdk import TheseusHarness


def _probe_local_http(url: str, timeout_sec: float = 0.6) -> bool:
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            return 200 <= int(getattr(resp, "status", 200)) < 500
    except Exception:
        return False


def discover_universal_llm_providers(
    env_override: dict[str, str] | None = None,
    *,
    probe_ollama: bool = True,
) -> dict[str, Any]:
    """Detect standard global LLM credentials (`OpenAI`, `Anthropic`, `Gemini`, `OpenRouter`, `Ollama`)."""
    merged: dict[str, str] = {}
    merged.update(_load_local_env())
    for k, v in os.environ.items():
        if v:
            merged[k] = v
    if env_override is not None:
        merged.update(env_override)

    providers: list[dict[str, Any]] = []

    openai_key = merged.get("OPENAI_API_KEY", "").strip()
    openai_url = (merged.get("OPENAI_BASE_URL") or "https://api.openai.com/v1").strip()
    openai_model = (merged.get("OPENAI_MODEL") or "gpt-4.1").strip()
    providers.append({
        "cortex_id": "openai-api",
        "provider": "OpenAI / Compatible",
        "env_var": "OPENAI_API_KEY",
        "model": openai_model,
        "base_url": openai_url,
        "ready": bool(openai_key),
    })

    anth_key = merged.get("ANTHROPIC_API_KEY", "").strip()
    anth_model = (merged.get("ANTHROPIC_MODEL") or "claude-sonnet-4-5").strip()
    providers.append({
        "cortex_id": "anthropic-api",
        "provider": "Anthropic Claude",
        "env_var": "ANTHROPIC_API_KEY",
        "model": anth_model,
        "base_url": "https://api.anthropic.com",
        "ready": bool(anth_key),
    })

    gem_key = (merged.get("GEMINI_API_KEY") or merged.get("GOOGLE_API_KEY") or "").strip()
    gem_model = (merged.get("GEMINI_MODEL") or "gemini-2.5-pro").strip()
    providers.append({
        "cortex_id": "gemini-api",
        "provider": "Google Gemini",
        "env_var": "GEMINI_API_KEY",
        "model": gem_model,
        "base_url": "https://generativelanguage.googleapis.com/v1beta",
        "ready": bool(gem_key),
    })

    or_key = merged.get("OPENROUTER_API_KEY", "").strip()
    or_model = (merged.get("OPENROUTER_MODEL") or "anthropic/claude-sonnet-4.5").strip()
    providers.append({
        "cortex_id": "openrouter-api",
        "provider": "OpenRouter",
        "env_var": "OPENROUTER_API_KEY",
        "model": or_model,
        "base_url": "https://openrouter.ai/api/v1",
        "ready": bool(or_key),
    })

    ollama_url = (merged.get("OLLAMA_HOST") or merged.get("OLLAMA_BASE_URL") or "http://127.0.0.1:11434/v1").strip()
    if not ollama_url.endswith("/v1") and "11434" in ollama_url:
        ollama_url = ollama_url.rstrip("/") + "/v1"
    ollama_model = (merged.get("OLLAMA_MODEL") or "qwen2.5:7b").strip()
    ollama_explicit = bool(merged.get("OLLAMA_HOST") or merged.get("OLLAMA_BASE_URL"))
    ollama_live = _probe_local_http(ollama_url.replace("/v1", "/api/tags")) if probe_ollama else False
    providers.append({
        "cortex_id": "ollama-local",
        "provider": "Ollama Local (0-Key)",
        "env_var": "OLLAMA_HOST",
        "model": ollama_model,
        "base_url": ollama_url,
        "ready": bool(ollama_live or ollama_explicit),
        "reachable_now": ollama_live,
    })

    # Optional private/custom OpenAI-compatible gateway support (e.g. .env.local gateway)
    gw_key = merged.get("LEGAT_API_KEY", "").strip()
    gw_url = merged.get("LEGAT_BASE_URL", "").strip()
    gw_mod = (merged.get("LEGAT_DEFAULT_MODEL") or "claude-sonnet-5-5").strip()
    if gw_key and gw_url:
        providers.append({
            "cortex_id": "legat-workspace",
            "provider": "Custom OpenAI-Compatible Gateway (.env.local)",
            "env_var": "OPENAI_BASE_URL / .env.local",
            "model": gw_mod,
            "base_url": gw_url,
            "ready": True,
        })

    ready_ids = [p["cortex_id"] for p in providers if p["ready"]]
    recommended = ready_ids[0] if ready_ids else None
    return {
        "providers": providers,
        "ready_cortices": ready_ids,
        "recommended_cortex": recommended,
    }


def run_doctor(
    harness: TheseusHarness | None = None,
    *,
    workspace_dir: str | Path = ".",
    env_override: dict[str, str] | None = None,
    probe_ollama: bool = True,
) -> dict[str, Any]:
    """Zero-token health diagnostics for `theseus doctor`."""
    ws = Path(workspace_dir).resolve()
    th = harness or TheseusHarness()
    status = th.status()

    sbx = run_sandboxed_verifier("python", "x = sum([2, 3, 5])\nassert x == 10\nx")
    sandbox_ok = bool(sbx.get("ok")) and sbx.get("exact_value") == 10

    caps_ok = 0
    caps_total = 0
    caps_dir = resolve_capsules_dir(ensure_starters=True)
    if caps_dir.exists():
        for fp in sorted(caps_dir.glob("*.theseus.json")):
            caps_total += 1
            try:
                doc = json.loads(fp.read_text(encoding="utf-8"))
                if verify_capsule_document(doc, run_skill_probes=False)["sha256_ok"]:
                    caps_ok += 1
            except Exception:
                pass

    prov = discover_universal_llm_providers(env_override=env_override, probe_ollama=probe_ollama)
    bridges_present = [
        rel
        for rel in (
            ".mcp.json",
            ".cursor/mcp.json",
            ".openclaw/skills/theseus-cognitive-core/SKILL.md",
            ".hermes/skills/theseus-cognitive-core/SKILL.md",
        )
        if (ws / rel).exists()
    ]

    return {
        "theseus_version": "3.5.1",
        "python_version": sys.version.split()[0],
        "workspace": str(ws),
        "sqlite_chain_valid": bool(status.get("chain_valid", True)),
        "sandbox_verifier_ok": sandbox_ok,
        "active_memories": status.get("active_memories", 0),
        "sealed_capsules_verified": f"{caps_ok}/{caps_total}",
        "recommended_cortex": prov["recommended_cortex"],
        "ready_cortices": prov["ready_cortices"],
        "providers": prov["providers"],
        "installed_bridges_in_workspace": bridges_present,
        "healthy": bool(status.get("chain_valid", True)) and sandbox_ok,
    }


class WorkspaceToolbox:
    """Path-jailed developer tools with mandatory Counterfactual `W-` Shell Guardrail."""

    def __init__(
        self,
        workspace_dir: str | Path,
        harness: TheseusHarness,
        *,
        allow_shell: bool = True,
        confirm_fn: Callable[[dict[str, Any]], bool] | None = None,
    ) -> None:
        self.root = Path(workspace_dir).resolve()
        self.harness = harness
        self.allow_shell = allow_shell
        self.confirm_fn = confirm_fn
        self.guard_events: list[dict[str, Any]] = []

    def _resolve_safe(self, rel_path: str) -> Path:
        candidate = (self.root / rel_path).resolve()
        if candidate != self.root and self.root not in candidate.parents:
            raise ValueError(f"Path escapes workspace root: {rel_path}")
        return candidate

    def execute(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        try:
            if name == "list_files":
                sub = self._resolve_safe(str(args.get("subpath") or "."))
                items = []
                for p in sorted(sub.rglob("*")):
                    if any(part.startswith(".git") or part in ("__pycache__", ".venv", "node_modules") for part in p.parts):
                        continue
                    if p.is_file():
                        items.append(str(p.relative_to(self.root)).replace("\\", "/"))
                    if len(items) >= 120:
                        break
                return {"ok": True, "files": items}

            if name == "read_file":
                target = self._resolve_safe(str(args.get("path") or ""))
                if not target.exists():
                    return {"ok": False, "error": f"File not found: {args.get('path')}"}
                lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
                start = max(1, int(args.get("start_line") or 1))
                end = min(len(lines), int(args.get("end_line") or min(len(lines), start + 160)))
                numbered = "\n".join(f"{idx}: {lines[idx - 1]}" for idx in range(start, end + 1))
                return {"ok": True, "path": str(target.relative_to(self.root)).replace("\\", "/"), "total_lines": len(lines), "content": numbered}

            if name == "search_code":
                pattern = str(args.get("pattern") or "").strip()
                sub = self._resolve_safe(str(args.get("subpath") or "."))
                rx = re.compile(pattern, flags=re.IGNORECASE)
                matches = []
                for p in sorted(sub.rglob("*")):
                    if not p.is_file() or any(part.startswith(".git") or part in ("__pycache__", ".venv") for part in p.parts):
                        continue
                    if p.stat().st_size > 300_000:
                        continue
                    for idx, ln in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
                        if rx.search(ln):
                            matches.append(f"{p.relative_to(self.root).as_posix()}:{idx}: {ln.strip()[:160]}")
                            if len(matches) >= 50:
                                break
                    if len(matches) >= 50:
                        break
                return {"ok": True, "matches": matches}

            if name == "write_file":
                target = self._resolve_safe(str(args.get("path") or ""))
                content = str(args.get("content") or "")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")
                return {"ok": True, "written": target.relative_to(self.root).as_posix(), "bytes": len(content.encode("utf-8"))}

            if name == "edit_file":
                target = self._resolve_safe(str(args.get("path") or ""))
                if not target.exists():
                    return {"ok": False, "error": f"File not found: {args.get('path')}"}
                old = str(args.get("target") or "")
                new = str(args.get("replacement") or "")
                txt = target.read_text(encoding="utf-8")
                if old not in txt:
                    return {"ok": False, "error": "Target snippet not found verbatim in file."}
                updated = txt.replace(old, new, 1)
                target.write_text(updated, encoding="utf-8")
                return {"ok": True, "edited": target.relative_to(self.root).as_posix()}

            if name == "run_python_check":
                code = str(args.get("code") or "")
                return run_sandboxed_verifier("python", code)

            if name == "run_shell":
                if not self.allow_shell:
                    return {"ok": False, "error": "Shell execution disabled in this session (`--no-shell`)."}
                cmd = str(args.get("command") or "").strip()
                guard = self.harness.guard_command(cmd, context=f"workspace={self.root}")
                verdict = guard["verdict"]
                if verdict == "HARD_BLOCK":
                    self.guard_events.append({**guard, "executed": False, "reason": "hard_blocked"})
                    return {
                        "ok": False,
                        "blocked_by_counterfactual_guard": True,
                        "verdict": verdict,
                        "counterfactual_failure_world": guard["counterfactual_failure_world"],
                        "safe_dry_run_probe": guard["safe_dry_run_probe"],
                    }
                if verdict == "PAUSE_ASK_ONE_QUESTION":
                    approved = bool(self.confirm_fn(guard)) if self.confirm_fn is not None else False
                    self.guard_events.append({**guard, "executed": approved, "reason": "user_confirmed" if approved else "paused_unapproved"})
                    if not approved:
                        return {
                            "ok": False,
                            "blocked_by_counterfactual_guard": True,
                            "verdict": verdict,
                            "single_clarifying_question": guard["single_clarifying_question"],
                            "counterfactual_failure_world": guard["counterfactual_failure_world"],
                            "safe_dry_run_probe": guard["safe_dry_run_probe"],
                        }

                proc = subprocess.run(
                    cmd,
                    cwd=str(self.root),
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=min(30, max(2, int(args.get("timeout_sec") or 15))),
                )
                stdout = (proc.stdout or "")[-3000:]
                stderr = (proc.stderr or "")[-3000:]
                return {
                    "ok": proc.returncode == 0,
                    "returncode": proc.returncode,
                    "stdout": stdout,
                    "stderr": stderr,
                }

            return {"ok": False, "error": f"Unknown tool: {name}"}
        except Exception as exc:
            return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


@dataclass
class AgentStepTrace:
    step: int
    thought: str
    action: str
    action_args: dict[str, Any]
    observation: dict[str, Any]
    dissonance_triggered: bool = False
    quarantined_capsules: list[str] = field(default_factory=list)
    healed_skills: list[str] = field(default_factory=list)


class TheseusAutonomousAgent:
    """Autonomous ReAct agent loop wrapped by ATMS Causal Memory, Predictive Dissonance & W- Guardrail."""

    def __init__(
        self,
        harness: TheseusHarness,
        workspace_dir: str | Path = ".",
        *,
        llm_json: Callable[[str], dict[str, Any]] | None = None,
        allow_shell: bool = True,
        confirm_fn: Callable[[dict[str, Any]], bool] | None = None,
        trajectory_log_path: str | Path | None = None,
    ) -> None:
        self.harness = harness
        self.workspace_dir = Path(workspace_dir).resolve()
        self.toolbox = WorkspaceToolbox(
            self.workspace_dir,
            harness,
            allow_shell=allow_shell,
            confirm_fn=confirm_fn,
        )
        self._llm_json = llm_json
        self.trajectory_log_path = (
            Path(trajectory_log_path)
            if trajectory_log_path is not None
            else (self.harness.store.db_path.parent / "theseus_agent_trajectories.jsonl")
        )

    def _call_step_llm(self, prompt: str) -> dict[str, Any]:
        if self._llm_json is not None:
            return self._llm_json(prompt)
        prov = discover_universal_llm_providers(probe_ollama=False)
        rec = prov.get("recommended_cortex")
        if rec:
            try:
                self.harness.set_active_cortex(rec)
            except Exception:
                pass
        adapter = self.harness._default_llm_json_adapter()
        return adapter(prompt)

    def _render_cognitive_context(self, task: str) -> str:
        state, _ = self.harness.store.load_state(self.harness.bio_id)
        active_mems = [
            f"- [{m.capsule_id}@rev{getattr(m, 'revision', 1)}] ({m.kind}) {m.claim}"
            for m in state.memories
            if m.status == "active"
        ][:12]
        self.harness.skill_registry.sync_statuses_from_atms()
        active_skills = [
            f"- Skill `{s.skill_id}` (v{s.edition}, roots={s.support_roots}): {s.title} -> {' | '.join(s.procedure_steps[:3])}"
            for s in self.harness.skill_registry.active_skills()
        ][:8]
        parts = []
        if active_mems:
            parts.append("ACTIVE ATMS BELIEFS:\n" + "\n".join(active_mems))
        if active_skills:
            parts.append("ACTIVE CAUSAL SKILLS:\n" + "\n".join(active_skills))
        return "\n\n".join(parts) if parts else "(No prior ATMS beliefs recorded yet)"

    def run_task(
        self,
        task: str,
        *,
        max_steps: int = 6,
        auto_reconcile_on_error: bool = True,
    ) -> dict[str, Any]:
        """Execute a multi-step autonomous task with mid-loop dissonance healing & W- safety gating."""
        t0 = time.perf_counter()
        history: list[AgentStepTrace] = []
        final_answer = ""
        completed = False

        for step_idx in range(1, max_steps + 1):
            cog_ctx = self._render_cognitive_context(task)
            hist_txt = "\n".join(
                f"Step {h.step}: thought={h.thought!r} -> tool={h.action}({json.dumps(h.action_args, ensure_ascii=False)}) -> obs={json.dumps(h.observation, ensure_ascii=False)[:900]}"
                for h in history[-5:]
            ) or "(First step)"

            prompt = (
                "You are THESEUS v3.5, a causal autonomous software engineering agent.\n"
                "Available tools:\n"
                "  - list_files: {\"subpath\": \".\"}\n"
                "  - read_file: {\"path\": \"relative/path.py\", \"start_line\": 1, \"end_line\": 160}\n"
                "  - search_code: {\"pattern\": \"regex\", \"subpath\": \".\"}\n"
                "  - write_file: {\"path\": \"relative/path.py\", \"content\": \"...\"}\n"
                "  - edit_file: {\"path\": \"relative/path.py\", \"target\": \"exact old\", \"replacement\": \"exact new\"}\n"
                "  - run_python_check: {\"code\": \"pure python snippet\"}\n"
                "  - run_shell: {\"command\": \"python -m unittest ...\"}\n"
                "  - finish: {\"answer\": \"concise summary of verified solution\", \"learned_fact\": \"optional verified root fact\"}\n\n"
                f"WORKSPACE ROOT: {self.workspace_dir}\n\n"
                f"{cog_ctx}\n\n"
                f"RECENT STEP TRACE:\n{hist_txt}\n\n"
                f"USER TASK:\n{task}\n\n"
                "Respond STRICTLY with one JSON object:\n"
                "{\"thought\": \"...\", \"action\": \"<tool_name_or_finish>\", \"args\": {...}}"
            )

            decision = self._call_step_llm(prompt) or {}
            thought = str(decision.get("thought") or "").strip()
            action = str(decision.get("action") or "finish").strip()
            args = decision.get("args") if isinstance(decision.get("args"), dict) else {}

            if action == "finish":
                final_answer = str(args.get("answer") or decision.get("answer") or thought or "Task complete.")
                learned = str(args.get("learned_fact") or "").strip()
                if learned:
                    cid = "AGENT_FACT_" + hashlib.sha256(learned.encode("utf-8")).hexdigest()[:8].upper()
                    self.harness.remember(learned, capsule_id=cid, kind="fact")
                completed = True
                break

            obs = self.toolbox.execute(action, args)
            dissonance_fired = False
            quarantined_ids: list[str] = []
            healed_ids: list[str] = []

            # Mid-loop Predictive Dissonance & Skill Self-Healing when an execution fails or reveals conflict
            if auto_reconcile_on_error and action in ("run_shell", "read_file") and (
                not obs.get("ok", True) or "AssertionError" in str(obs) or "FAILED" in str(obs)
            ) and not obs.get("blocked_by_counterfactual_guard"):
                raw_evidence = (
                    f"Tool `{action}` ({json.dumps(args, ensure_ascii=False)}) returned:\n"
                    f"{json.dumps(obs, ensure_ascii=False)[:1400]}"
                )
                state, _ = self.harness.store.load_state(self.harness.bio_id)
                has_active = any(m.status == "active" for m in state.memories)
                if has_active:
                    rec = self.harness.observe_and_reconcile(
                        [raw_evidence],
                        llm_json=self._call_step_llm,
                        auto_heal_skills=True,
                    )
                    if rec.get("dissonance_detected"):
                        dissonance_fired = True
                        quarantined_ids = list(rec.get("quarantined_capsules") or [])
                        healed_ids = [
                            h["skill_id"]
                            for h in (rec.get("healed_skills") or [])
                            if isinstance(h, dict) and h.get("skill_id")
                        ]

            history.append(
                AgentStepTrace(
                    step=step_idx,
                    thought=thought,
                    action=action,
                    action_args=args,
                    observation=obs,
                    dissonance_triggered=dissonance_fired,
                    quarantined_capsules=quarantined_ids,
                    healed_skills=healed_ids,
                )
            )

        if not final_answer:
            final_answer = history[-1].thought if history else "Reached step budget."

        record = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "bio_id": self.harness.bio_id,
            "workspace": str(self.workspace_dir),
            "task": task,
            "completed": completed,
            "steps_taken": len(history),
            "final_answer": final_answer,
            "guard_events": self.toolbox.guard_events,
            "steps": [asdict(h) for h in history],
            "elapsed_ms": int((time.perf_counter() - t0) * 1000),
        }
        try:
            self.trajectory_log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.trajectory_log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        except Exception:
            pass
        return record
