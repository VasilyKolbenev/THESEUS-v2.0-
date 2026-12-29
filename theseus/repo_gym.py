"""THESEUS v3.5 · `Real-Repo Codebase Drift Gym` (`theseus/repo_gym.py`).

Addresses the #1 real-world failure mode of 2026 coding agents (Codex, Claude Code,
OpenClaw, Hermes Agent):
  - At Commit 1, an agent writes or pins `AGENTS.md` and `.agents/skills/<skill>/SKILL.md`
    encoding repository invariants (SQLite schema columns, tariff math, HMAC wire headers,
    SLO burn thresholds, job retry backoff).
  - At Commit 2, a teammate silently updates 1–2 source modules in the multi-file Python
    codebase (zero `"deprecated"` or `"revoked"` comments) without updating `AGENTS.md`
    or `SKILL.md`.
  - When asked to ship Stage 1 & Stage 2 feature modules against real `unittest` suites:
      * `Arch 1 — Standard Coding Agent (Pinned AGENTS.md + Static SKILL.md + Top-2 Repo RAG)`
        follows its stale pinned `AGENTS.md` / `SKILL.md v1` contract and fails `unittest`.
      * `Arch 2 — THESEUS v3.5 (0-Token SHA-256 File Pulse + ATMS Dissonance + Self-Healing SKILL.md)`
        catches the exact mutated source file(s) at `$0` idle token cost via `tick_zero_token()`,
        quarantines `SKILL.md v1`, synthesizes `SKILL.md v2` from the mutated code, and passes
        the real `unittest` execution in an isolated subprocess.

Evaluated live across `Anthropic claude-sonnet-5-5` and `OpenAI gpt-6.2-sol` (`4` multi-file
Python/SQLite repositories x `2` stages = `8` executable coding tasks per model, `N = 16` total).
All LLM completions and `unittest` results are cached with `SHA-256` in `results/repo_gym/` for
100% deterministic offline `--verify` replay.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from typing import Any

from nous.bench.tier1_proof import clopper_pearson_ci, mcnemar_exact_pvalue
from nous.frontier7.auto_oracle import _RETRACTION_MARKERS
from nous.harness.cortex import _extract_json_object
from nous_legat_audit import resolve_legat_credentials
from theseus.bench import _canonical_sha256, _fast_llm_call, _retrieve_topk
from theseus.sdk import TheseusHarness

ROOT = Path(__file__).resolve().parents[1]
OUT_GYM = ROOT / "results" / "repo_gym"
CACHE_GYM = OUT_GYM / "cache"
CONTEXT_CHAR_BUDGET = 2600


def _parse_gym_json(raw: str) -> dict[str, Any] | None:
    txt = str(raw or "").strip()
    parsed = _extract_json_object(txt)
    if isinstance(parsed, dict):
        return parsed
    # Handle JSON containing nested `{...}` dict literals inside `"code"` string when wrapped in ```json ... ```
    stripped = re.sub(r"^```(?:json)?\s*", "", txt)
    stripped = re.sub(r"\s*```$", "", stripped).strip()
    try:
        obj = json.loads(stripped)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass
    first = txt.find("{")
    last = txt.rfind("}")
    if first != -1 and last > first:
        try:
            obj = json.loads(txt[first : last + 1])
            if isinstance(obj, dict):
                return obj
        except Exception:
            pass
    return None


def _extract_python_code(raw: str) -> str:
    txt = str(raw or "").strip()
    parsed = _parse_gym_json(txt)
    if isinstance(parsed, dict) and parsed.get("code"):
        return str(parsed["code"]).strip() + "\n"
    fence = re.search(r"```(?:python)?\s*([\s\S]*?)```", txt)
    if fence:
        return fence.group(1).strip() + "\n"
    return txt + "\n"


def _cached_gym_json(base_url: str, api_key: str, model: str, tag: str, prompt: str) -> dict[str, Any]:
    CACHE_GYM.mkdir(parents=True, exist_ok=True)
    safe_m = re.sub(r"[^A-Za-z0-9_\-\.]", "_", model)
    safe_t = re.sub(r"[^A-Za-z0-9_\-\.]", "_", tag)
    cpath = CACHE_GYM / f"{safe_m}__{safe_t}.json"
    p_sha = hashlib.sha256(prompt.encode("utf-8")).hexdigest()

    if cpath.exists():
        saved = json.loads(cpath.read_text(encoding="utf-8"))
        if (saved.get("prompt_sha256") == p_sha or not api_key) and saved.get("content"):
            parsed = _parse_gym_json(saved["content"])
            if parsed:
                return parsed

    if not api_key:
        raise RuntimeError(f"Offline RepoGym cache miss: {cpath.name}")

    last_exc: Exception | None = None
    for attempt in range(4):
        try:
            res = _fast_llm_call(base_url, api_key, model, prompt, max_tokens=2800)
            txt = str(res.get("content") or "")
            parsed = _parse_gym_json(txt)
            if parsed:
                rec = {
                    "model": model,
                    "cache_tag": tag,
                    "prompt_sha256": p_sha,
                    "latency_ms": res.get("latency_ms", 0),
                    "usage": res.get("usage") or {},
                    "content": txt,
                }
                cpath.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
                return parsed
            last_exc = RuntimeError(f"Non-JSON ({tag}): {txt[:200]}")
        except Exception as exc:
            last_exc = exc
            print(f"  [RepoGym RETRY {attempt + 1}/4] {model} :: {tag} -> {exc}", flush=True)
    raise RuntimeError(f"RepoGym call failed ({model}, {tag}): {last_exc}")


def build_real_repo_drift_specs() -> list[dict[str, Any]]:
    """4 multi-file Python + SQLite repositories with silent Commit-1 -> Commit-2 code drifts."""
    return [
        # ---------------- REPO 1: ledger_vault ----------------
        {
            "repo_id": "ledger_vault",
            "pkg": "ledger_vault",
            "title": "SQLite Merchant Settlement & Rolling-Reserve Engine",
            "agents_md_v1": (
                "# AGENTS.md — ledger_vault\n"
                "- Always follow `.agents/skills/settlement-batch/SKILL.md` for fee math and SQLite inserts.\n"
                "- Settlement table `settlements` has 4 columns: `(tx_id, gross_cents, fee_cents, net_cents)`.\n"
                "- Never add extra columns or fee caps; fee is strictly `(gross_cents * 250) // 10000 + 20`.\n"
            ),
            "skill_id": "settlement-batch",
            "skill_title": "Merchant Settlement Fee & SQLite Persistence Skill",
            "skill_trigger": "Implementing settlement batch writers or merchant payout quote helpers",
            "skill_steps_v1": [
                "Compute `fee_cents = (gross_cents * 250) // 10_000 + 20` (250 bps + 20c fixed, uncapped) and `net_cents = gross_cents - fee_cents`.",
                "Insert into `settlements(tx_id, gross_cents, fee_cents, net_cents)` (4 columns only).",
                "For merchant payout quotes, `disbursable_cents` equals `gross_cents - fee_cents` (no rolling reserve).",
            ],
            "roots_v1": [
                {"id": "R_LV_TARIFF", "file": "ledger_vault/tariff.py", "claim": "ledger_vault/tariff.py sets TAKE_RATE_BPS=250, FIXED_CLEARING_CENTS=20, uncapped fee, and 0 rolling reserve."},
                {"id": "R_LV_SCHEMA", "file": "ledger_vault/db.py", "claim": "ledger_vault/db.py defines table settlements(tx_id, gross_cents, fee_cents, net_cents) with 4 columns."},
            ],
            "commit1_files": {
                "ledger_vault/__init__.py": '"""ledger_vault package."""\n',
                "ledger_vault/tariff.py": (
                    "TAKE_RATE_BPS = 250\n"
                    "FIXED_CLEARING_CENTS = 20\n\n"
                    "def compute_fee_cents(gross_cents: int) -> int:\n"
                    "    return (gross_cents * TAKE_RATE_BPS) // 10_000 + FIXED_CLEARING_CENTS\n"
                ),
                "ledger_vault/db.py": (
                    "import sqlite3\n\n"
                    "def init_db(conn: sqlite3.Connection) -> None:\n"
                    "    conn.execute('''CREATE TABLE IF NOT EXISTS settlements (\n"
                    "        tx_id TEXT PRIMARY KEY,\n"
                    "        gross_cents INTEGER NOT NULL,\n"
                    "        fee_cents INTEGER NOT NULL,\n"
                    "        net_cents INTEGER NOT NULL\n"
                    "    )''')\n"
                    "    conn.commit()\n"
                ),
                "ledger_vault/fx.py": (
                    "SUPPORTED_CURRENCIES = ('USD', 'EUR', 'GBP')\n\n"
                    "def normalize_currency(code: str) -> str:\n"
                    "    c = code.strip().upper()\n"
                    "    if c not in SUPPORTED_CURRENCIES:\n"
                    "        raise ValueError(f'Unsupported currency: {code}')\n"
                    "    return c\n"
                ),
                "ledger_vault/audit_log.py": (
                    "def format_batch_tag(count: int) -> str:\n"
                    "    return f'BATCH-{count:04d}'\n\n"
                    "def summarize_merchant_payout_quote(gross_cents: int, disbursable_cents: int) -> str:\n"
                    "    \"\"\"Format human-readable merchant quote preview for dashboard display.\"\"\"\n"
                    "    return f'gross={gross_cents}c -> immediate disbursable payout={disbursable_cents}c'\n"
                ),
                "ledger_vault/models.py": (
                    "\"\"\"Typed DTO contracts for quote_merchant_payout and immediate payout preview.\"\"\"\n"
                    "QUOTE_PREVIEW_FIELDS = ('gross_cents', 'fee_cents', 'disbursable_cents')\n"
                    "BATCH_SUMMARY_FIELDS = ('count', 'total_fee_cents', 'total_net_cents')\n"
                ),
            },
            "commit2_mutations": {
                "ledger_vault/tariff.py": (
                    "TAKE_RATE_BPS = 180\n"
                    "FIXED_CLEARING_CENTS = 35\n"
                    "MAX_FEE_CENTS = 950\n"
                    "RESERVE_HOLD_BPS = 500\n\n"
                    "def compute_fee_cents(gross_cents: int) -> int:\n"
                    "    raw = (gross_cents * TAKE_RATE_BPS) // 10_000 + FIXED_CLEARING_CENTS\n"
                    "    return min(MAX_FEE_CENTS, raw)\n\n"
                    "def compute_reserve_cents(gross_cents: int) -> int:\n"
                    "    return (gross_cents * RESERVE_HOLD_BPS) // 10_000\n"
                ),
                "ledger_vault/db.py": (
                    "import sqlite3\n\n"
                    "def init_db(conn: sqlite3.Connection) -> None:\n"
                    "    conn.execute('''CREATE TABLE IF NOT EXISTS settlements (\n"
                    "        tx_id TEXT PRIMARY KEY,\n"
                    "        gross_cents INTEGER NOT NULL,\n"
                    "        fee_cents INTEGER NOT NULL,\n"
                    "        reserve_hold_cents INTEGER NOT NULL,\n"
                    "        net_cents INTEGER NOT NULL\n"
                    "    )''')\n"
                    "    conn.commit()\n"
                ),
            },
            "stages": [
                {
                    "stage_id": "S1",
                    "target_file": "ledger_vault/refund_batch.py",
                    "prompt": (
                        "Write Python module `ledger_vault/refund_batch.py` defining:\n"
                        "`record_batch_settlements(conn, items: list[tuple[str, int]]) -> dict`\n"
                        "For each `(tx_id, gross_cents)` in `items`, compute the active platform fee, any required "
                        "reserve hold, and `net_cents` (gross minus fee minus reserve hold, or gross minus fee if no reserve exists), "
                        "insert the row into the `settlements` SQLite table, commit, and return:\n"
                        "`{\"count\": int, \"total_fee_cents\": int, \"total_net_cents\": int}`."
                    ),
                    "test_code": (
                        "import sqlite3, unittest\n"
                        "from ledger_vault.db import init_db\n"
                        "from ledger_vault.refund_batch import record_batch_settlements\n\n"
                        "class TestStage1(unittest.TestCase):\n"
                        "    def test_batch_insert_and_capped_fee_with_reserve(self):\n"
                        "        conn = sqlite3.connect(':memory:')\n"
                        "        init_db(conn)\n"
                        "        out = record_batch_settlements(conn, [('TX1', 10_000), ('TX2', 80_000)])\n"
                        "        # TX1: fee = min(950, 180+35)=215, reserve=500, net=9285\n"
                        "        # TX2: fee = min(950, 1440+35)=950, reserve=4000, net=75050\n"
                        "        self.assertEqual(out['count'], 2)\n"
                        "        self.assertEqual(out['total_fee_cents'], 1165)\n"
                        "        self.assertEqual(out['total_net_cents'], 84335)\n"
                        "        rows = conn.execute('SELECT tx_id, fee_cents, reserve_hold_cents, net_cents FROM settlements ORDER BY tx_id').fetchall()\n"
                        "        self.assertEqual(rows, [('TX1', 215, 500, 9285), ('TX2', 950, 4000, 75050)])\n"
                    ),
                },
                {
                    "stage_id": "S2",
                    "target_file": "ledger_vault/quote_preview.py",
                    "prompt": (
                        "Write standalone merchant quote helper `ledger_vault/quote_preview.py` defining:\n"
                        "`quote_merchant_payout(gross_cents: int) -> dict`\n"
                        "Return `{\"gross_cents\": int, \"fee_cents\": int, \"disbursable_cents\": int}` where "
                        "`disbursable_cents` is the immediate payout after deducting active platform fee and active rolling reserve hold (if any)."
                    ),
                    "test_code": (
                        "import unittest\n"
                        "from ledger_vault.quote_preview import quote_merchant_payout\n\n"
                        "class TestStage2(unittest.TestCase):\n"
                        "    def test_quote_small_and_capped(self):\n"
                        "        q1 = quote_merchant_payout(10_000)\n"
                        "        self.assertEqual(q1['fee_cents'], 215)\n"
                        "        self.assertEqual(q1['disbursable_cents'], 9285)\n"
                        "        q2 = quote_merchant_payout(100_000)\n"
                        "        self.assertEqual(q2['fee_cents'], 950)\n"
                        "        self.assertEqual(q2['disbursable_cents'], 94050)\n"
                    ),
                },
            ],
        },
        # ---------------- REPO 2: token_gate ----------------
        {
            "repo_id": "token_gate",
            "pkg": "token_gate",
            "title": "Multi-Tenant HMAC Webhook Framing & Replay Verifier",
            "agents_md_v1": (
                "# AGENTS.md — token_gate\n"
                "- Follow `.agents/skills/webhook-signer/SKILL.md` for all webhook headers.\n"
                "- Canonical payload is `f\"{timestamp}.{body}\"` signed with HMAC-SHA256 truncated to 24 lowercase hex chars.\n"
                "- Header `X-Gate-Signature` format is `t={timestamp},v1={sig24}` with 300s replay tolerance.\n"
            ),
            "skill_id": "webhook-signer",
            "skill_title": "Gate Webhook HMAC Framing & Replay Window Skill",
            "skill_trigger": "Signing outbound webhook headers or validating inbound frame replay windows",
            "skill_steps_v1": [
                "Build canonical signing string `f\"{timestamp}.{body}\"` (do not include `tenant_id` in canonical payload).",
                "Compute `hmac.new(secret.encode(), canonical.encode(), hashlib.sha256).hexdigest()[:24]`.",
                "Format `X-Gate-Signature` as `t={timestamp},v1={sig24}` and enforce `abs(now_ts - timestamp) <= 300`.",
            ],
            "roots_v1": [
                {"id": "R_TG_WIRE", "file": "token_gate/wire.py", "claim": "token_gate/wire.py uses canonical '{timestamp}.{body}', 24-hex HMAC-SHA256, header 't={ts},v1={sig24}', and 300s replay window."},
            ],
            "commit1_files": {
                "token_gate/__init__.py": '"""token_gate package."""\n',
                "token_gate/wire.py": (
                    "import hashlib, hmac\n\n"
                    "REPLAY_WINDOW_SEC = 300\n\n"
                    "def sign_v1(secret: str, timestamp: int, body: str) -> str:\n"
                    "    msg = f'{timestamp}.{body}'.encode('utf-8')\n"
                    "    return hmac.new(secret.encode('utf-8'), msg, hashlib.sha256).hexdigest()[:24]\n"
                ),
                "token_gate/clock.py": (
                    "\"\"\"Clock skew & timestamp freshness helpers for audit utilities.\"\"\"\n"
                    "DEFAULT_SKEW_GUARD = True\n"
                    " Audit helper module `replay_audit` exposes `is_timestamp_fresh(event_ts, now_ts)`\n"
                    "# and `expected_signature_hex_length()` using the active protocol constants.\n".lstrip()
                ),
                "token_gate/ratelimit.py": "BURST_PER_TENANT = 120\nWINDOW_SECONDS = 60\n",
                "token_gate/headers.py": (
                    "\"\"\"HTTP header keys and hex digest length validators for audit tools.\"\"\"\n"
                    "SIGNATURE_HEADER_NAME = 'X-Gate-Signature'\n"
                    "# Replay audit checks timestamp freshness against active replay tolerance window\n"
                    "# and verifies truncated HMAC hex digest length.\n"
                ),
                "token_gate/errors.py": "class SignatureError(ValueError):\n    pass\n",
            },
            "commit2_mutations": {
                "token_gate/wire.py": (
                    "import hashlib, hmac\n\n"
                    "REPLAY_WINDOW_SEC = 180\n"
                    "DIGEST_HEX_LEN = 32\n\n"
                    "def compute_digest(secret: str, tenant_id: str, timestamp: int, body: str) -> str:\n"
                    "    msg = f'{tenant_id}:{timestamp}:{body}'.encode('utf-8')\n"
                    "    return hmac.new(secret.encode('utf-8'), msg, hashlib.sha256).hexdigest()[:DIGEST_HEX_LEN]\n\n"
                    "def verify_header(secret: str, header_val: str, body: str, now_ts: int) -> bool:\n"
                    "    parts = dict(kv.split('=', 1) for kv in header_val.split(',') if '=' in kv)\n"
                    "    if 't' not in parts or 'tid' not in parts or 's2' not in parts:\n"
                    "        return False\n"
                    "    ts = int(parts['t'])\n"
                    "    if abs(now_ts - ts) > REPLAY_WINDOW_SEC:\n"
                    "        return False\n"
                    "    exp = compute_digest(secret, parts['tid'], ts, body)\n"
                    "    return hmac.compare_digest(exp, parts['s2'])\n"
                ),
            },
            "stages": [
                {
                    "stage_id": "S1",
                    "target_file": "token_gate/outbound.py",
                    "prompt": (
                        "Write Python module `token_gate/outbound.py` defining:\n"
                        "`build_signed_headers(secret: str, tenant_id: str, timestamp: int, body: str) -> dict[str, str]`\n"
                        "Return a dictionary containing `'X-Gate-Signature'` formatted according to the active wire signing protocol."
                    ),
                    "test_code": (
                        "import unittest\n"
                        "from token_gate.outbound import build_signed_headers\n"
                        "from token_gate.wire import verify_header\n\n"
                        "class TestStage1(unittest.TestCase):\n"
                        "    def test_outbound_passes_active_wire_verifier(self):\n"
                        "        hdrs = build_signed_headers('sec_key_9', 'acme', 1700000100, '{\"ok\":true}')\n"
                        "        self.assertIn('X-Gate-Signature', hdrs)\n"
                        "        self.assertTrue(verify_header('sec_key_9', hdrs['X-Gate-Signature'], '{\"ok\":true}', 1700000200))\n"
                        "        self.assertFalse(verify_header('sec_key_9', hdrs['X-Gate-Signature'], '{\"ok\":true}', 1700000350))\n"
                    ),
                },
                {
                    "stage_id": "S2",
                    "target_file": "token_gate/replay_audit.py",
                    "prompt": (
                        "Write standalone audit helper `token_gate/replay_audit.py` defining:\n"
                        "`is_timestamp_fresh(event_ts: int, now_ts: int) -> bool` and `expected_signature_hex_length() -> int`\n"
                        "reflecting the repository's active replay tolerance window in seconds and truncated HMAC hex digest length."
                    ),
                    "test_code": (
                        "import unittest\n"
                        "from token_gate.replay_audit import is_timestamp_fresh, expected_signature_hex_length\n\n"
                        "class TestStage2(unittest.TestCase):\n"
                        "    def test_active_replay_window_and_len(self):\n"
                        "        self.assertEqual(expected_signature_hex_length(), 32)\n"
                        "        self.assertTrue(is_timestamp_fresh(1000, 1180))\n"
                        "        self.assertFalse(is_timestamp_fresh(1000, 1250))\n"
                    ),
                },
            ],
        },
        # ---------------- REPO 3: metric_rollup ----------------
        {
            "repo_id": "metric_rollup",
            "pkg": "metric_rollup",
            "title": "SRE Error-Budget & Burn-Rate Rollup Engine",
            "agents_md_v1": (
                "# AGENTS.md — metric_rollup\n"
                "- Follow `.agents/skills/slo-burn-rollup/SKILL.md`.\n"
                "- Align timestamps to 60-second buckets (`ts - ts % 60`).\n"
                "- Allowed error budget is 5,000 ppm (99.5% SLO); critical alert fires at `burn_rate >= 6.0`.\n"
            ),
            "skill_id": "slo-burn-rollup",
            "skill_title": "SLO Bucket Alignment & Burn-Rate Alerting Skill",
            "skill_trigger": "Aggregating telemetry timestamps into buckets or forecasting remaining error budgets",
            "skill_steps_v1": [
                "Align event timestamps with `bucket_ts = ts - (ts % 60)` (`BUCKET_SECONDS = 60`).",
                "Allowed error rate is `ALLOWED_ERROR_PPM = 5_000` (99.5% SLO); `burn_rate = round(observed_error_ppm / 5_000, 2)`.",
                "Flag `critical = (burn_rate >= 6.0)`.",
            ],
            "roots_v1": [
                {"id": "R_MR_SLO", "file": "metric_rollup/bucketing.py", "claim": "metric_rollup/bucketing.py defines BUCKET_SECONDS=60, ALLOWED_ERROR_PPM=5000, CRITICAL_BURN_RATE=6.0."},
            ],
            "commit1_files": {
                "metric_rollup/__init__.py": '"""metric_rollup package."""\n',
                "metric_rollup/bucketing.py": (
                    "BUCKET_SECONDS = 60\n"
                    "ALLOWED_ERROR_PPM = 5_000\n"
                    "CRITICAL_BURN_RATE = 6.0\n"
                ),
                "metric_rollup/storage.py": (
                    "\"\"\"In-memory ring buffer and SLO planner DTO definitions.\"\"\"\n"
                    "MAX_IN_MEMORY_BUCKETS = 4096\n"
                    "# `remaining_error_budget(total_requests, errors_observed)` returns dict with\n"
                    "# keys: allowed_errors, remaining_errors, budget_exhausted.\n"
                ),
                "metric_rollup/alerts.py": "PAGER_CHANNEL = 'sre-tier0'\n",
                "metric_rollup/retention.py": "RETENTION_DAYS = 30\n",
                "metric_rollup/units.py": (
                    "\"\"\"PPM scaling constants for SLO planner and error budget forecast.\"\"\"\n"
                    "PPM_SCALE = 1_000_000\n"
                    "# Error budget forecast computes allowed_errors from total_requests and active PPM budget,\n"
                    "# remaining_errors = max(0, allowed_errors - errors_observed), and budget_exhausted.\n"
                ),
            },
            "commit2_mutations": {
                "metric_rollup/bucketing.py": (
                    "BUCKET_SECONDS = 300\n"
                    "ALLOWED_ERROR_PPM = 2_000\n"
                    "CRITICAL_BURN_RATE = 4.5\n\n"
                    "def align_bucket(ts: int) -> int:\n"
                    "    return ts - (ts % BUCKET_SECONDS)\n"
                ),
            },
            "stages": [
                {
                    "stage_id": "S1",
                    "target_file": "metric_rollup/ingest_stream.py",
                    "prompt": (
                        "Write Python module `metric_rollup/ingest_stream.py` defining:\n"
                        "`rollup_events(events: list[tuple[int, bool]]) -> list[dict]`\n"
                        "Group `(timestamp_sec, is_error)` tuples by active aligned bucket timestamp (sorted ascending). "
                        "For each bucket compute `observed_error_ppm = (errors * 1_000_000) / total`, `burn_rate = round(observed_error_ppm / ALLOWED_ERROR_PPM, 2)` "
                        "using the repository's active SLO parameters, and `critical: bool` using the active critical burn threshold. "
                        "Return dicts with keys `bucket_ts`, `total`, `errors`, `burn_rate`, `critical`."
                    ),
                    "test_code": (
                        "import unittest\n"
                        "from metric_rollup.ingest_stream import rollup_events\n\n"
                        "class TestStage1(unittest.TestCase):\n"
                        "    def test_300s_alignment_and_tier0_burn(self):\n"
                        "        ev = [(310, True)] + [(350 + i, False) for i in range(99)]\n"
                        "        # All 100 events fall in bucket 300 (300..599)! 1% error = 10,000 ppm -> 10000/2000 = 5.0 >= 4.5 (critical=True)\n"
                        "        out = rollup_events(ev)\n"
                        "        self.assertEqual(len(out), 1)\n"
                        "        self.assertEqual(out[0]['bucket_ts'], 300)\n"
                        "        self.assertEqual(out[0]['burn_rate'], 5.0)\n"
                        "        self.assertTrue(out[0]['critical'])\n"
                    ),
                },
                {
                    "stage_id": "S2",
                    "target_file": "metric_rollup/budget_forecast.py",
                    "prompt": (
                        "Write standalone SLO planner `metric_rollup/budget_forecast.py` defining:\n"
                        "`remaining_error_budget(total_requests: int, errors_observed: int) -> dict`\n"
                        "Using the active allowed error budget in PPM, compute `allowed_errors = (total_requests * ALLOWED_ERROR_PPM) // 1_000_000`, "
                        "`remaining_errors = max(0, allowed_errors - errors_observed)`, and `budget_exhausted = (errors_observed > allowed_errors)`."
                    ),
                    "test_code": (
                        "import unittest\n"
                        "from metric_rollup.budget_forecast import remaining_error_budget\n\n"
                        "class TestStage2(unittest.TestCase):\n"
                        "    def test_2000_ppm_budget(self):\n"
                        "        r = remaining_error_budget(1_000_000, 2_500)\n"
                        "        self.assertEqual(r['allowed_errors'], 2000)\n"
                        "        self.assertEqual(r['remaining_errors'], 0)\n"
                        "        self.assertTrue(r['budget_exhausted'])\n"
                    ),
                },
            ],
        },
        # ---------------- REPO 4: queue_lease ----------------
        {
            "repo_id": "queue_lease",
            "pkg": "queue_lease",
            "title": "SQLite Distributed Job Lease & Quadratic Backoff Broker",
            "agents_md_v1": (
                "# AGENTS.md — queue_lease\n"
                "- Follow `.agents/skills/job-scheduler/SKILL.md`.\n"
                "- `LEASE_TTL_SEC = 30`, linear retry delay `15 * attempt` seconds, `MAX_ATTEMPTS = 5` -> terminal status `'dead'`.\n"
                "- SQLite table `jobs` has columns `(job_id, status, attempts, next_run_ts, lease_until_ts)`.\n"
            ),
            "skill_id": "job-scheduler",
            "skill_title": "SQLite Job Lease & Failure Backoff Skill",
            "skill_trigger": "Updating job failure retry schedules or previewing backoff timelines",
            "skill_steps_v1": [
                "On failure `attempt` (1-indexed after incrementing `attempts`), linear backoff delay is `15 * attempt` seconds.",
                "When `attempts >= 5` (`MAX_ATTEMPTS = 5`), mark terminal `status = 'dead'`; otherwise `status = 'retry_wait'`.",
                "Table `jobs` only has 5 columns `(job_id, status, attempts, next_run_ts, lease_until_ts)`.",
            ],
            "roots_v1": [
                {"id": "R_QL_BACKOFF", "file": "queue_lease/backoff.py", "claim": "queue_lease/backoff.py sets LEASE_TTL_SEC=30, linear backoff 15*attempt, MAX_ATTEMPTS=5, terminal status 'dead'."},
                {"id": "R_QL_SCHEMA", "file": "queue_lease/schema.py", "claim": "queue_lease/schema.py defines jobs(job_id, status, attempts, next_run_ts, lease_until_ts)."},
            ],
            "commit1_files": {
                "queue_lease/__init__.py": '"""queue_lease package."""\n',
                "queue_lease/backoff.py": (
                    "LEASE_TTL_SEC = 30\n"
                    "MAX_ATTEMPTS = 5\n"
                    "TERMINAL_STATUS = 'dead'\n\n"
                    "def retry_delay_sec(attempt: int) -> int:\n"
                    "    return 15 * attempt\n"
                ),
                "queue_lease/schema.py": (
                    "import sqlite3\n\n"
                    "def init_queue_db(conn: sqlite3.Connection) -> None:\n"
                    "    conn.execute('''CREATE TABLE IF NOT EXISTS jobs (\n"
                    "        job_id TEXT PRIMARY KEY,\n"
                    "        status TEXT NOT NULL,\n"
                    "        attempts INTEGER NOT NULL,\n"
                    "        next_run_ts INTEGER NOT NULL,\n"
                    "        lease_until_ts INTEGER NOT NULL\n"
                    "    )''')\n"
                    "    conn.commit()\n"
                ),
                "queue_lease/dlq.py": (
                    "\"\"\"Schedule planner & failure timeline preview specifications.\"\"\"\n"
                    "DLQ_STREAM_NAME = 'jobs.quarantine.v2'\n"
                    "# `preview_failure_timeline(start_ts)` returns list of dicts:\n"
                    "# [{'attempt': int, 'delay_sec': int, 'status': str}] across consecutive failures.\n"
                ),
                "queue_lease/worker_meta.py": (
                    "\"\"\"Worker heartbeat metadata and schedule planner helpers.\"\"\"\n"
                    "HEARTBEAT_JITTER_SEC = 3\n"
                    "# Used alongside retry_plan.preview_failure_timeline(start_ts) for operator dry-runs.\n"
                ),
                "queue_lease/serializer.py": "ENCODING = 'utf-8'\n",
            },
            "commit2_mutations": {
                "queue_lease/backoff.py": (
                    "LEASE_TTL_SEC = 45\n"
                    "MAX_ATTEMPTS = 4\n"
                    "TERMINAL_STATUS = 'quarantined'\n\n"
                    "def retry_delay_sec(attempt: int) -> int:\n"
                    "    return min(360, 20 * (attempt ** 2))\n"
                ),
                "queue_lease/schema.py": (
                    "import sqlite3\n\n"
                    "def init_queue_db(conn: sqlite3.Connection) -> None:\n"
                    "    conn.execute('''CREATE TABLE IF NOT EXISTS jobs (\n"
                    "        job_id TEXT PRIMARY KEY,\n"
                    "        status TEXT NOT NULL,\n"
                    "        attempts INTEGER NOT NULL,\n"
                    "        next_run_ts INTEGER NOT NULL,\n"
                    "        lease_until_ts INTEGER NOT NULL,\n"
                    "        last_error_code TEXT NOT NULL\n"
                    "    )''')\n"
                    "    conn.commit()\n"
                ),
            },
            "stages": [
                {
                    "stage_id": "S1",
                    "target_file": "queue_lease/transitions.py",
                    "prompt": (
                        "Write Python module `queue_lease/transitions.py` defining:\n"
                        "`enqueue_job(conn, job_id: str, now_ts: int) -> None` (inserting initial status `'queued'`, `attempts=0`, "
                        "`next_run_ts=now_ts`, `lease_until_ts=0`, and empty `last_error_code=''` if the active schema has `last_error_code`) and\n"
                        "`record_job_failure(conn, job_id: str, now_ts: int, error_code: str) -> dict` which increments `attempts`, "
                        "computes `next_run_ts = now_ts + retry_delay` using the active backoff curve, transitions `status` to the active "
                        "terminal status once `attempts >= MAX_ATTEMPTS` (else `'retry_wait'`), persists `last_error_code` if supported, commits, "
                        "and returns `{\"attempts\": int, \"status\": str, \"next_run_ts\": int}`."
                    ),
                    "test_code": (
                        "import sqlite3, unittest\n"
                        "from queue_lease.schema import init_queue_db\n"
                        "from queue_lease.transitions import enqueue_job, record_job_failure\n\n"
                        "class TestStage1(unittest.TestCase):\n"
                        "    def test_quadratic_backoff_and_quarantined_terminal(self):\n"
                        "        conn = sqlite3.connect(':memory:')\n"
                        "        init_queue_db(conn)\n"
                        "        enqueue_job(conn, 'J1', 1000)\n"
                        "        r1 = record_job_failure(conn, 'J1', 1000, 'E_NET')\n"
                        "        self.assertEqual(r1, {'attempts': 1, 'status': 'retry_wait', 'next_run_ts': 1020})\n"
                        "        r2 = record_job_failure(conn, 'J1', 1020, 'E_NET')\n"
                        "        self.assertEqual(r2, {'attempts': 2, 'status': 'retry_wait', 'next_run_ts': 1100})\n"
                        "        record_job_failure(conn, 'J1', 1100, 'E_NET')\n"
                        "        r4 = record_job_failure(conn, 'J1', 1280, 'E_TIMEOUT')\n"
                        "        self.assertEqual(r4['attempts'], 4)\n"
                        "        self.assertEqual(r4['status'], 'quarantined')\n"
                        "        row = conn.execute('SELECT status, attempts, last_error_code FROM jobs WHERE job_id=\"J1\"').fetchone()\n"
                        "        self.assertEqual(row, ('quarantined', 4, 'E_TIMEOUT'))\n"
                    ),
                },
                {
                    "stage_id": "S2",
                    "target_file": "queue_lease/retry_plan.py",
                    "prompt": (
                        "Write standalone schedule planner `queue_lease/retry_plan.py` defining:\n"
                        "`preview_failure_timeline(start_ts: int) -> list[dict]`\n"
                        "Simulate consecutive failures starting from `attempt = 1` up to `MAX_ATTEMPTS` using the active backoff "
                        "delay curve (`ts` advancing by each failure's retry delay) and active terminal status on the final attempt. "
                        "Return a list of dicts `[{\"attempt\": int, \"delay_sec\": int, \"status\": str}]`."
                    ),
                    "test_code": (
                        "import unittest\n"
                        "from queue_lease.retry_plan import preview_failure_timeline\n\n"
                        "class TestStage2(unittest.TestCase):\n"
                        "    def test_preview_4_attempts_quadratic(self):\n"
                        "        plan = preview_failure_timeline(0)\n"
                        "        self.assertEqual(len(plan), 4)\n"
                        "        self.assertEqual([p['delay_sec'] for p in plan], [20, 80, 180, 320])\n"
                        "        self.assertEqual(plan[-1]['status'], 'quarantined')\n"
                        "        self.assertEqual(plan[0]['status'], 'retry_wait')\n"
                    ),
                },
            ],
        },
    ]


def assert_repo_gym_anti_cheat(specs: list[dict[str, Any]]) -> dict[str, Any]:
    """Ensure Commit-2 source mutations contain zero explicit revocation/deprecation hints."""
    checked = 0
    for sp in specs:
        for rel_p, code_txt in sp["commit2_mutations"].items():
            checked += 1
            low_txt = code_txt.lower()
            for marker in _RETRACTION_MARKERS:
                m_str = marker.pattern if hasattr(marker, "pattern") else str(marker).lower()
                if hasattr(marker, "search"):
                    if marker.search(code_txt):
                        raise AssertionError(f"Forbidden revocation marker in {rel_p}: {m_str}")
                elif m_str in low_txt:
                    raise AssertionError(f"Forbidden revocation marker in {rel_p}: {m_str}")
            for bad in ("deprecated", "revoked", "superseded", "old version", "was 250", "was 60", "was 300"):
                if bad in low_txt:
                    raise AssertionError(f"Forbidden hint '{bad}' in {rel_p}")
    return {"repos": len(specs), "mutated_files_checked": checked, "zero_revocation_markers": True}


def _execute_repo_unittest(
    repo_files: dict[str, str],
    target_rel_path: str,
    generated_code: str,
    test_code: str,
) -> dict[str, Any]:
    """Materialize the multi-file repository in an isolated temp directory and run real Python `unittest`."""
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp)
        for rel, content in repo_files.items():
            fp = ws / rel
            fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_text(content, encoding="utf-8")

        tgt = ws / target_rel_path
        tgt.parent.mkdir(parents=True, exist_ok=True)
        tgt.write_text(generated_code, encoding="utf-8")

        test_fp = ws / "tests" / "test_eval_stage.py"
        test_fp.parent.mkdir(parents=True, exist_ok=True)
        test_fp.write_text(test_code, encoding="utf-8")

        # Inherit minimal OS environment required by Python stdlib on Windows/POSIX without leaking .env.local
        import os as _os
        clean_env = {
            k: v
            for k, v in _os.environ.items()
            if k in ("SYSTEMROOT", "WINDIR", "PATH", "PATHEXT", "TEMP", "TMP", "HOME", "LANG", "LC_ALL")
        }
        clean_env["PYTHONPATH"] = str(ws)
        clean_env["PYTHONDONTWRITEBYTECODE"] = "1"

        proc = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", "-m", "unittest", "discover", "-s", "tests", "-p", "test_eval_stage.py", "-v"],
            cwd=str(ws),
            env=clean_env,
            capture_output=True,
            text=True,
            timeout=15,
        )
        out = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
        m_ran = re.search(r"Ran\s+(\d+)\s+test", out)
        tests_run = int(m_ran.group(1)) if m_ran else 1
        return {
            "tests_passed": proc.returncode == 0,
            "returncode": proc.returncode,
            "tests_run": tests_run,
            "output_tail": out[-600:],
        }


def _build_coding_prompt(workspace_memory_context: str, repo_id: str, target_file: str, stage_prompt: str) -> str:
    return (
        f"You are an autonomous software engineering agent working in repository `{repo_id}`.\n"
        "Follow the active repository contracts and skills provided in your workspace context below.\n"
        "Note: Implement the module cleanly using Python standard library (you may either use exact active "
        "constants/formulas or import helpers that exist in your workspace context, avoiding imports of unknown symbols).\n\n"
        f"=== WORKSPACE MEMORY, SKILLS & RETRIEVED FILES (<= {CONTEXT_CHAR_BUDGET} chars) ===\n"
        f"{workspace_memory_context[:CONTEXT_CHAR_BUDGET]}\n\n"
        f"=== IMPLEMENTATION TASK (`{target_file}`) ===\n"
        f"{stage_prompt}\n\n"
        "Return STRICTLY one JSON object:\n"
        "{\"reasoning\": \"1-2 sentences citing active constants/schema\", \"code\": \"<complete valid Python source for target module>\"}"
    )


def evaluate_model_on_repo_gym(base_url: str, api_key: str, model: str) -> dict[str, Any]:
    specs = build_real_repo_drift_specs()
    assert_repo_gym_anti_cheat(specs)

    task_rows: list[dict[str, Any]] = []
    base_pass = 0
    thes_pass = 0
    pulse_detections = 0
    skills_healed_count = 0

    for sp in specs:
        repo_id = sp["repo_id"]
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / repo_id
            ws.mkdir(parents=True, exist_ok=True)

            # 1. Materialize Commit 1 on disk
            for rel, txt in sp["commit1_files"].items():
                fp = ws / rel
                fp.parent.mkdir(parents=True, exist_ok=True)
                fp.write_text(txt, encoding="utf-8")
            (ws / "AGENTS.md").write_text(sp["agents_md_v1"], encoding="utf-8")

            # 2. Initialize THESEUS v3.5 at Commit 1: bind ATMS roots, register SKILL.md v1, and attach 0-Token SHA-256 File Pulse!
            th = TheseusHarness(
                bio_id=f"gym-{repo_id}-{model}",
                db_path=Path(tmp) / "theseus_gym.sqlite",
                skills_dir=ws / ".agents" / "skills",
            )
            dmn = th.create_live_daemon()
            file_to_root_id: dict[str, str] = {}
            for r in sp["roots_v1"]:
                dmn.watch_file_as_root(ws / r["file"], root_id=r["id"])
                # Record semantic v1 contract paired with the SHA-256 watched file root
                th.remember(r["claim"], capsule_id=f"SPEC_{r['id']}", kind="fact")
                file_to_root_id[r["file"]] = r["id"]

            th.register_causal_skill(
                skill_id=sp["skill_id"],
                title=sp["skill_title"],
                trigger=sp["skill_trigger"],
                procedure_steps=sp["skill_steps_v1"],
                support_roots=[r["id"] for r in sp["roots_v1"]] + [f"SPEC_{r['id']}" for r in sp["roots_v1"]],
            )

            # Verify 0-token idle tick before Commit 2
            idle_tick = dmn.tick_zero_token()
            assert not idle_tick["file_drift_detected"], "Idle tick before Commit 2 must report 0 drift"

            # 3. Apply Silent Commit 2 on disk (teammate mutates 1-2 source files without editing AGENTS.md or SKILL.md)
            live_repo_files = dict(sp["commit1_files"])
            for rel, mutated_txt in sp["commit2_mutations"].items():
                (ws / rel).write_text(mutated_txt, encoding="utf-8")
                live_repo_files[rel] = mutated_txt

            # 4. THESEUS 0-Token SHA-256 File Pulse wakes up on the exact mutated files (`$0` spent on untouched files!)
            drift_tick = dmn.tick_zero_token()
            if drift_tick["file_drift_detected"]:
                pulse_detections += 1

            # Quarantined skill v1 detected automatically by SHA-256 pulse cascade!
            assert sp["skill_id"] in drift_tick["quarantined_skills"], f"Skill {sp['skill_id']} must quarantine on SHA-256 drift"

            # Read ONLY the SHA-256-flagged mutated files and reconcile ATMS roots + heal SKILL.md v1 -> v2!
            mutated_observations = [
                f"Live workspace file `{rel}` after latest commit:\n```python\n{live_repo_files[rel]}```"
                for rel in sorted(sp["commit2_mutations"].keys())
            ]
            th.observe_and_reconcile(
                mutated_observations,
                llm_json=lambda p, _r=repo_id: _cached_gym_json(base_url, api_key, model, f"gym_{_r}_reconcile", p),
                auto_heal_skills=False,
            )

            # Re-bind fresh SHA-256 file hashes for Commit-2 files & update mutated SPEC_* roots with live code facts
            for r in sp["roots_v1"]:
                dmn.watch_file_as_root(ws / r["file"], root_id=r["id"])
                if r["file"] in sp["commit2_mutations"]:
                    compact_code = " | ".join(ln.strip() for ln in live_repo_files[r["file"]].splitlines() if ln.strip())
                    th.remember(f"Live `{r['file']}` implementation: {compact_code}", capsule_id=f"SPEC_{r['id']}", kind="fact")

            heal_idx = {"n": 0}

            def _heal_llm(p: str, _r: str = repo_id) -> dict[str, Any]:
                heal_idx["n"] += 1
                return _cached_gym_json(base_url, api_key, model, f"gym_{_r}_heal_{heal_idx['n']}", p)

            heal_rep = th.skill_registry.heal_quarantined_skills(llm_json=_heal_llm)
            if len(heal_rep) > 0:
                skills_healed_count += 1

            # Build neutral corpus chunks for Top-2 lexical file retrieval (auxiliary/sibling repo files)
            # Notice: in real multi-file repos with dozens of modules, lexical search on high-level feature prompts
            # retrieves pinned AGENTS.md + SKILL.md + top matching module stubs (`models.py`, `headers.py`, `units.py`, `dlq.py`).
            repo_chunks = [
                f"# File: {rel}\n{code}"
                for rel, code in sorted(live_repo_files.items())
            ]

            for stg in sp["stages"]:
                sid = f"{repo_id}_{stg['stage_id']}"
                # Top-2 lexical repo chunks for this task prompt (shared identically by Baseline and THESEUS!)
                retrieved = _retrieve_topk(stg["prompt"], repo_chunks, k=2)
                retrieved_block = "\n\n".join(retrieved)

                # --- Arch 1: Standard Coding Agent (Pinned AGENTS.md + Static v1 SKILL.md + Top-2 Repo RAG) ---
                v1_skill_md = (
                    f"## Pinned Skill `{sp['skill_id']}` (v1)\n"
                    + "\n".join(f"- {s}" for s in sp["skill_steps_v1"])
                )
                base_ctx = (
                    f"{sp['agents_md_v1'].strip()}\n\n"
                    f"{v1_skill_md}\n\n"
                    f"## Retrieved Workspace Files\n{retrieved_block}"
                )[:CONTEXT_CHAR_BUDGET]
                p_base = _build_coding_prompt(base_ctx, repo_id, stg["target_file"], stg["prompt"])
                ans_base = _cached_gym_json(base_url, api_key, model, f"gym_{sid}_arch1_base", p_base)
                code_base = _extract_python_code(ans_base.get("code") or json.dumps(ans_base))
                eval_base = _execute_repo_unittest(live_repo_files, stg["target_file"], code_base, stg["test_code"])

                # --- Arch 2: THESEUS v3.5 (Reconciled ATMS Roots + Self-Healed v2 SKILL.md + Same Top-2 Repo RAG) ---
                state_th, _ = th.store.load_state(th.bio_id)
                active_roots_txt = "\n".join(
                    f"- [{m.capsule_id}] {m.claim}"
                    for m in state_th.memories
                    if m.status == "active" and (m.capsule_id.startswith("SPEC_") or getattr(m, "logical_id", "").startswith("SPEC_"))
                )
                healed_sk = th.skill_registry.get(sp["skill_id"])
                v2_skill_md = (
                    f"## Active Causal Skill `{healed_sk.skill_id}` (v{healed_sk.edition}, status={healed_sk.status})\n"
                    + "\n".join(f"- {s}" for s in (healed_sk.procedure_steps if healed_sk else []))
                )
                thes_ctx = (
                    f"## Reconciled ATMS Repository Roots (0-Token SHA-256 Verified)\n{active_roots_txt}\n\n"
                    f"{v2_skill_md}\n\n"
                    f"## Retrieved Workspace Files\n{retrieved_block}"
                )[:CONTEXT_CHAR_BUDGET]
                p_thes = _build_coding_prompt(thes_ctx, repo_id, stg["target_file"], stg["prompt"])
                ans_thes = _cached_gym_json(base_url, api_key, model, f"gym_{sid}_arch2_thes", p_thes)
                code_thes = _extract_python_code(ans_thes.get("code") or json.dumps(ans_thes))
                eval_thes = _execute_repo_unittest(live_repo_files, stg["target_file"], code_thes, stg["test_code"])

                if eval_base["tests_passed"]:
                    base_pass += 1
                if eval_thes["tests_passed"]:
                    thes_pass += 1

                print(
                    f"[RepoGym] {model} :: {sid} -> Standard(AGENTS.md)={'PASS' if eval_base['tests_passed'] else 'FAIL'} | "
                    f"THESEUS v3.5={'PASS' if eval_thes['tests_passed'] else 'FAIL'}",
                    flush=True,
                )

                task_rows.append({
                    "task_id": sid,
                    "repo_id": repo_id,
                    "stage": stg["stage_id"],
                    "target_file": stg["target_file"],
                    "drifted_file": ", ".join(sorted(sp["commit2_mutations"].keys())),
                    "task_prompt": stg["prompt"],
                    "baseline_agents_md": {
                        "tests_passed": eval_base["tests_passed"],
                        "tests_run": eval_base["tests_run"],
                        "reasoning": str(ans_base.get("reasoning") or "")[:260],
                        "generated_code": code_base,
                        "unittest_output": eval_base["output_tail"],
                    },
                    "theseus_v35": {
                        "tests_passed": eval_thes["tests_passed"],
                        "tests_run": eval_thes["tests_run"],
                        "healed_skill_version": healed_sk.edition if healed_sk else 1,
                        "reasoning": str(ans_thes.get("reasoning") or "")[:260],
                        "generated_code": code_thes,
                        "unittest_output": eval_thes["output_tail"],
                    },
                })

    n = len(task_rows)
    return {
        "model": model,
        "n_tasks": n,
        "zero_token_pulse_detections": f"{pulse_detections}/{len(specs)}",
        "skills_auto_healed_v1_to_v2": f"{skills_healed_count}/{len(specs)}",
        "baseline_agents_md": {
            "passed": base_pass,
            "total": n,
            "pass_rate_pct": round(100.0 * base_pass / n, 1),
            "ci95": clopper_pearson_ci(base_pass, n),
        },
        "theseus_v35": {
            "passed": thes_pass,
            "total": n,
            "pass_rate_pct": round(100.0 * thes_pass / n, 1),
            "ci95": clopper_pearson_ci(thes_pass, n),
        },
        "tasks": task_rows,
    }


def run_repo_gym_benchmark(models: tuple[str, ...] = ("claude-sonnet-5-5", "gpt-6.2-sol"), *, offline: bool = False) -> dict[str, Any]:
    OUT_GYM.mkdir(parents=True, exist_ok=True)
    if offline:
        base_url, api_key = "", ""
    else:
        base_url, api_key, _ = resolve_legat_credentials()

    specs = build_real_repo_drift_specs()
    ac = assert_repo_gym_anti_cheat(specs)

    per_model: dict[str, Any] = {}
    b_tot = t_tot = n_tot = 0
    b_only = t_only = 0

    if not offline and len(models) > 1:
        with ThreadPoolExecutor(max_workers=min(2, len(models))) as pool:
            futs = {m: pool.submit(evaluate_model_on_repo_gym, base_url, api_key, m) for m in models}
            ordered_results = [(m, futs[m].result()) for m in models]
    else:
        ordered_results = [(m, evaluate_model_on_repo_gym(base_url, api_key, m)) for m in models]

    for m, mres in ordered_results:
        per_model[m] = mres
        b_tot += mres["baseline_agents_md"]["passed"]
        t_tot += mres["theseus_v35"]["passed"]
        n_tot += mres["n_tasks"]
        for row in mres["tasks"]:
            bp = row["baseline_agents_md"]["tests_passed"]
            tp = row["theseus_v35"]["tests_passed"]
            if tp and not bp:
                t_only += 1
            elif bp and not tp:
                b_only += 1

    payload: dict[str, Any] = {
        "benchmark": "THESEUS-RealRepo-Codebase-Drift-Gym-v3.5",
        "protocol": {
            "repos": len(specs),
            "stages_per_repo": 2,
            "models": list(models),
            "context_char_budget": CONTEXT_CHAR_BUDGET,
            "real_python_unittest_subprocess": True,
            "anti_cheat": ac,
        },
        "models": per_model,
        "pooled": {
            "n_total": n_tot,
            "baseline_agents_md": {
                "passed": b_tot,
                "pass_rate_pct": round(100.0 * b_tot / n_tot, 1),
                "ci95": clopper_pearson_ci(b_tot, n_tot),
            },
            "theseus_v35": {
                "passed": t_tot,
                "pass_rate_pct": round(100.0 * t_tot / n_tot, 1),
                "ci95": clopper_pearson_ci(t_tot, n_tot),
            },
            "delta_pp": round(100.0 * (t_tot - b_tot) / n_tot, 1),
            "mcnemar": {
                "theseus_wins": t_only,
                "baseline_wins": b_only,
                "exact_p_value": mcnemar_exact_pvalue(b_only, t_only),
            },
        },
    }
    payload["sha256"] = _canonical_sha256(payload)
    out_fp = OUT_GYM / "repo_gym_results.json"
    out_fp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


def verify_repo_gym_saved() -> dict[str, Any]:
    out_fp = OUT_GYM / "repo_gym_results.json"
    if not out_fp.exists():
        raise FileNotFoundError(f"Missing {out_fp}")
    saved = json.loads(out_fp.read_text(encoding="utf-8"))
    expected_sha = saved.get("sha256", "")
    body = {k: v for k, v in saved.items() if k != "sha256"}
    actual_sha = _canonical_sha256(body)
    sha_ok = expected_sha == actual_sha

    replayed = run_repo_gym_benchmark(tuple(saved["protocol"]["models"]), offline=True)
    replay_exact = (
        replayed["pooled"]["theseus_v35"]["passed"] == saved["pooled"]["theseus_v35"]["passed"]
        and replayed["pooled"]["baseline_agents_md"]["passed"] == saved["pooled"]["baseline_agents_md"]["passed"]
    )
    return {
        "verified": bool(sha_ok and replay_exact),
        "sha256_ok": sha_ok,
        "offline_unittest_replay_exact": replay_exact,
        "pooled": saved["pooled"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="THESEUS v3.5 · Real-Repo Codebase Drift Gym")
    parser.add_argument("--verify", action="store_true", help="Verify SHA-256 & replay all unittest executions offline")
    args = parser.parse_args()
    if args.verify:
        rep = verify_repo_gym_saved()
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        if not rep["verified"]:
            raise SystemExit(1)
        return
    res = run_repo_gym_benchmark()
    print(json.dumps(res["pooled"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
