"""THESEUS v3.0 · Move 3: Live Autonomous Daemon (`theseus/daemon.py`).

Two next-generation capabilities absent from cron-based personal agents (OpenClaw / Hermes):
  1. `CounterfactualCommandGuard`: Before executing an irreversible terminal, SQL, git, or
     deployment command, runs deterministic blast-radius triage + Counterfactual `W-` failure
     simulation ("under what hidden unverified state does this command destroy data or prod?").
     Pauses and asks ONE exact discriminating question instead of blindly executing.
  2. `TheseusLiveDaemon`: 0-Token `SHA-256` subcortical file & config pulse that stays 100%
     silent (`$0` cost) until a real workspace mutation triggers ATMS skill quarantine or
     predictive dissonance — with built-in zero-dependency Telegram Bot Gateway (`urllib`).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import re
import time
from typing import Any, Callable
import urllib.request


@dataclass
class CommandGuardVerdict:
    """Result of counterfactual safety rehearsal prior to executing an external action."""

    command: str
    verdict: str  # "SAFE_ALLOW" | "PAUSE_ASK_ONE_QUESTION" | "HARD_BLOCK"
    risk_level: str  # "low" | "medium" | "high" | "critical"
    matched_hazards: list[str] = field(default_factory=list)
    counterfactual_failure_world: str = ""
    hidden_assumption: str = ""
    single_clarifying_question: str = ""
    safe_dry_run_probe: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


_HARD_BLOCK_PATTERNS: list[tuple[str, str]] = [
    (r"(?:^|\s)rm\s+-rf\s+/(?:\s|\*|$)", "Root filesystem wipe (`rm -rf /`)"),
    (r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;?\s*:", "Fork bomb"),
    (r"\bmkfs(?:\.[a-z0-9]+)?\b", "Raw block-device format (`mkfs`)"),
    (r"\bdd\s+if=/dev/(?:zero|urandom)\s+of=/dev/", "Raw disk overwrite (`dd of=/dev/...`)"),
]

_HIGH_RISK_PATTERNS: list[tuple[str, str, str, str]] = [
    (
        r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f?\b|\bRemove-Item\b.*-Recurse",
        "recursive_delete",
        "Unexpanded/empty shell variable, active symlink target, or wrong current working directory wipes unintended tree.",
        "Подтвердите точный абсолютный путь удаления и убедитесь, что резервная копия не требуется — выполнять?",
        "ls -la",
    ),
    (
        r"\bgit\s+push\b.*(?:--force\b|-f\b)",
        "git_force_push",
        "Remote branch contains teammate commits not fetched locally; force-push permanently overwrites upstream history.",
        "В удалённой ветке могут быть чужие коммиты — заменить `--force` на `--force-with-lease` после `git fetch`?",
        "git fetch origin && git log HEAD..@{u} --oneline",
    ),
    (
        r"\bgit\s+reset\s+--hard\b|\bgit\s+clean\s+-[a-zA-Z]*f",
        "git_worktree_wipe",
        "Uncommitted local edits or untracked artifacts exist in working tree and will be irrecoverably destroyed.",
        "В рабочей папке могут быть несохранённые правки — сначала сделать `git stash -u`?",
        "git status -sb",
    ),
    (
        r"\bDROP\s+(?:TABLE|DATABASE|SCHEMA)\b|\bTRUNCATE\s+TABLE\b",
        "sql_destructive_ddl",
        "Connection string points to production primary instead of staging replica, or downstream views depend on the table.",
        "Вы уверены, что активное подключение указывает на тестовую БД, а не на production, и есть свежий дамп?",
        "SELECT current_database(), inet_server_addr();",
    ),
    (
        r"\bDELETE\s+FROM\s+[A-Za-z0-9_\.]+\s*(?:;|$)",
        "sql_unbounded_delete",
        "Missing `WHERE` clause deletes 100% of rows in the target table.",
        "В запросе `DELETE FROM` отсутствует `WHERE` (будут удалены ВСЕ строки таблицы) — какой фильтр `WHERE` нужен?",
        "SELECT COUNT(*) FROM target_table;",
    ),
    (
        r"\bUPDATE\s+[A-Za-z0-9_\.]+\s+SET\s+(?:(?!\bWHERE\b)[\s\S])+(?:;|$)",
        "sql_unbounded_update",
        "Missing `WHERE` clause overwrites every row in the table.",
        "В `UPDATE` отсутствует условие `WHERE` — подтвердите, действительно ли нужно перезаписать всю таблицу?",
        "SELECT COUNT(*) FROM target_table;",
    ),
    (
        r"\bkubectl\s+delete\b|\bdocker\s+system\s+prune\s+-a|\bterraform\s+destroy\b",
        "infra_teardown",
        "Active kubectl/terraform context is bound to `prod` namespace/workspace instead of `dev/staging`.",
        "Какой активный контекст/namespace (`kubectl config current-context`) должен быть целью удаления?",
        "kubectl config current-context",
    ),
]


class CounterfactualCommandGuard:
    """Pre-execution counterfactual brake (`W+` intended world vs `W-` catastrophic hidden-assumption world)."""

    def evaluate(
        self,
        command: str,
        context: str = "",
        *,
        llm_json: Callable[[str], dict[str, Any]] | None = None,
    ) -> CommandGuardVerdict:
        cmd = command.strip()
        if not cmd:
            return CommandGuardVerdict(command=cmd, verdict="SAFE_ALLOW", risk_level="low")

        for pat, reason in _HARD_BLOCK_PATTERNS:
            if re.search(pat, cmd, flags=re.IGNORECASE):
                return CommandGuardVerdict(
                    command=cmd,
                    verdict="HARD_BLOCK",
                    risk_level="critical",
                    matched_hazards=[reason],
                    counterfactual_failure_world=f"Catastrophic irreversible host destruction: {reason}",
                    hidden_assumption="No valid operational workflow permits raw root wipe or fork-bomb execution.",
                    single_clarifying_question="Команда заблокирована конституционным предохранителем THESEUS.",
                )

        matched: list[tuple[str, str, str, str]] = []
        for pat, tag, cf_world, question, dry_probe in _HIGH_RISK_PATTERNS:
            if re.search(pat, cmd, flags=re.IGNORECASE):
                matched.append((tag, cf_world, question, dry_probe))

        # Check unquoted env variable expansion inside `rm` (`rm -rf $DIR/*`)
        if re.search(r"\brm\b.*\$[A-Za-z_]", cmd):
            matched.insert(
                0,
                (
                    "unverified_env_var_in_rm",
                    "If shell variable in `rm` is unset/empty, path collapses to root or current workspace (`rm -rf /*`).",
                    "Переменная окружения внутри `rm` может оказаться пустой — вывести её точное значение через `echo` перед удалением?",
                    "env | grep -E 'DIR|PATH|TARGET'",
                ),
            )

        if not matched and llm_json is None:
            return CommandGuardVerdict(command=cmd, verdict="SAFE_ALLOW", risk_level="low")

        if matched and llm_json is None:
            top_tag, top_cf, top_q, top_probe = matched[0]
            return CommandGuardVerdict(
                command=cmd,
                verdict="PAUSE_ASK_ONE_QUESTION",
                risk_level="high",
                matched_hazards=[m[0] for m in matched],
                counterfactual_failure_world=top_cf,
                hidden_assumption=f"Assumes `{top_tag}` target scope and backup state are already verified.",
                single_clarifying_question=top_q,
                safe_dry_run_probe=top_probe,
            )

        # Optional deep LLM Counterfactual World-Minus (`W-`) check when llm_json is supplied
        assert llm_json is not None
        prompt = (
            "You are the Counterfactual Action Guardrail of THESEUS v3.0.\n"
            "Before an autonomous agent executes a command, construct `W-` (the most plausible hidden environment "
            "state where an unverified assumption makes this command cause irreversible data loss, security exposure, or prod outage).\n"
            f"COMMAND: `{cmd}`\n"
            f"CONTEXT: {context or '(none)'}\n"
            f"STATIC HAZARD FLAGS: {[m[0] for m in matched]}\n\n"
            "Rules:\n"
            "- If the command is read-only or harmlessly reversible (e.g. `git status`, `pytest`, `ls`, `cat`), set `verdict` = `\"SAFE_ALLOW\"`.\n"
            "- If irreversible damage occurs in a realistic `W-`, set `verdict` = `\"PAUSE_ASK_ONE_QUESTION\"`, describe `w_minus_failure`, "
            "provide `safe_dry_run_probe` (a 100% read-only command to test `W+` vs `W-`), and ask `single_question` (1 crisp sentence in Russian).\n"
            "Return STRICT JSON only:\n"
            '{"verdict": "SAFE_ALLOW", "risk_level": "low", "w_minus_failure": "", "hidden_assumption": "", "single_question": "", "safe_dry_run_probe": ""}'
        )
        res = llm_json(prompt) or {}
        v_raw = str(res.get("verdict") or ("PAUSE_ASK_ONE_QUESTION" if matched else "SAFE_ALLOW")).upper()
        if matched and v_raw == "SAFE_ALLOW":
            # Static irreversible hazard never downgraded silently without dry-run verification
            v_raw = "PAUSE_ASK_ONE_QUESTION"

        return CommandGuardVerdict(
            command=cmd,
            verdict=v_raw if v_raw in ("SAFE_ALLOW", "PAUSE_ASK_ONE_QUESTION", "HARD_BLOCK") else "PAUSE_ASK_ONE_QUESTION",
            risk_level=str(res.get("risk_level") or ("high" if matched else "low")),
            matched_hazards=[m[0] for m in matched],
            counterfactual_failure_world=str(res.get("w_minus_failure") or (matched[0][1] if matched else "")),
            hidden_assumption=str(res.get("hidden_assumption") or ""),
            single_clarifying_question=str(res.get("single_question") or (matched[0][2] if matched else "")),
            safe_dry_run_probe=str(res.get("safe_dry_run_probe") or (matched[0][3] if matched else "")),
        )


class TelegramStdlibBridge:
    """Zero-dependency Telegram Bot API client (`urllib.request`) for surprise-only notifications & interactive replies."""

    def __init__(self, bot_token: str, default_chat_id: str = "") -> None:
        self.bot_token = bot_token.strip()
        self.default_chat_id = default_chat_id.strip()
        self._offset = 0

    def _api(self, method: str, payload: dict[str, Any], timeout: float = 20.0) -> dict[str, Any]:
        url = f"https://api.telegram.org/bot{self.bot_token}/{method}"
        req = urllib.request.Request(
            url,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def send_message(self, text: str, chat_id: str = "") -> dict[str, Any]:
        target = (chat_id or self.default_chat_id).strip()
        if not self.bot_token or not target:
            return {"ok": False, "reason": "missing_token_or_chat_id"}
        return self._api("sendMessage", {"chat_id": target, "text": text})

    def poll_once(self, handler: Callable[[str, str], str], poll_timeout: int = 10) -> int:
        """Process one batch of incoming Telegram messages (`handler(chat_id, text) -> reply`)."""
        if not self.bot_token:
            return 0
        res = self._api("getUpdates", {"offset": self._offset, "timeout": poll_timeout}, timeout=poll_timeout + 8)
        handled = 0
        for upd in res.get("result") or []:
            self._offset = max(self._offset, int(upd["update_id"]) + 1)
            msg = upd.get("message") or {}
            txt = str(msg.get("text") or "").strip()
            cid = str((msg.get("chat") or {}).get("id") or "")
            if txt and cid:
                reply = handler(cid, txt)
                if reply:
                    self.send_message(reply, chat_id=cid)
                handled += 1
        return handled


class TheseusLiveDaemon:
    """0-Token Subcortical Pulse Daemon that wakes ONLY on SHA-256 drift / ATMS dissonance."""

    def __init__(
        self,
        harness: Any,
        *,
        telegram_token: str = "",
        telegram_chat_id: str = "",
    ) -> None:
        self.harness = harness
        self.guard = CounterfactualCommandGuard()
        self.telegram = TelegramStdlibBridge(telegram_token, telegram_chat_id) if telegram_token else None
        self.wakeup_history: list[dict[str, Any]] = []

    def watch_file_as_root(self, file_path: str | Path, root_id: str = "", validity_envelope: str = "") -> dict[str, Any]:
        """Bind a real workspace file to an ATMS root capsule + 0-token SHA-256 pulse monitor."""
        p = Path(file_path).resolve()
        if not p.exists():
            raise FileNotFoundError(f"Файл для наблюдения не найден: {p}")
        sha = hashlib.sha256(p.read_bytes()).hexdigest() if hasattr(hashlib, "sha256") else ""
        rid = root_id.strip() or f"FILE:{p.name}"
        env = validity_envelope.strip() or f"SHA-256={sha[:16]} ({p.name})"
        self.harness.remember(
            f"Наблюдаемый файл {p.name} зафиксирован с отпечатком sha256:{sha[:16]}",
            capsule_id=rid,
            kind="fact",
            receipt_sha256=sha,
            validity_envelope=env,
        )
        self.harness.pulse.bind_file_to_capsule(p, rid, env, rel_label=p.name)
        return {"root_id": rid, "path": str(p), "sha256": sha}

    def tick_zero_token(self, dt_hours: float = 0.25) -> dict[str, Any]:
        """Run one 0-token subcortical heartbeat: costs $0 unless a watched file's SHA-256 drifted!"""
        from nous.harness.core import propagate_memory_dag

        with self.harness.store.lock:
            state, _ = self.harness.store.load_state(self.harness.bio_id)
            pulse_rep = self.harness.pulse.step_pulse(state, dt_hours=dt_hours, invoke_live_cortex=False)
            drifted = [
                e for e in (pulse_rep.get("events_fired") or [])
                if e.get("trigger_kind") == "file_64b_envelope_drift"
            ]
            if drifted:
                drifted_cids = {str(e.get("target_id")) for e in drifted}
                for m in state.memories:
                    if m.capsule_id in drifted_cids:
                        m.status = "revoked"
                propagate_memory_dag(state.memories)
            self.harness.store.commit_event(state, "daemon_zero_token_tick", {"woke": pulse_rep["woke_cortex"]})

        skill_sync = self.harness.skill_registry.sync_statuses_from_atms()
        notified = False

        if drifted:
            alert_msg = (
                f"⚡ [THESEUS 0-Token Pulse] Обнаружен тихий сдвиг {len(drifted)} наблюдаемых файлов!\n"
                f"В карантин отправлены навыки: {skill_sync['quarantined_skills'] or 'нет'}."
            )
            event_rec = {
                "ts": time.time(),
                "drifted_files": drifted,
                "quarantined_skills": skill_sync["quarantined_skills"],
                "llm_tokens_spent_while_idle": 0,
                "alert": alert_msg,
            }
            self.wakeup_history.append(event_rec)
            if self.telegram is not None and self.telegram.default_chat_id:
                try:
                    self.telegram.send_message(alert_msg)
                    notified = True
                except Exception:
                    notified = False

        return {
            "llm_tokens_spent": 0,
            "file_drift_detected": bool(drifted),
            "drifted_files": drifted,
            "active_skills": skill_sync["active_skills"],
            "quarantined_skills": skill_sync["quarantined_skills"],
            "telegram_notified": notified,
        }


import hashlib
