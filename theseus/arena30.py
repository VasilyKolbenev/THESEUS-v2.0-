"""THESEUS v3.0 · Move 4: `30-Day Memory & Skill Rot Arena` (`theseus/arena30.py`).

Directly compares three long-horizon agent memory architectures over a realistic 30-day
software & infrastructure lifecycle (`Day 1 -> Day 30`) on `Anthropic claude-sonnet-5-5`
and `OpenAI gpt-6.2-sol` under strict Single-Switch Fairness (identical final task prompt,
identical `<= 1,600` character memory context budget, zero `"revoked"` keywords):

  1. `Flat MEMORY.md + Daily Logs` (OpenClaw / Hermes default workspace pattern: pinned
     curated `MEMORY.md` & `SKILL.md` + recency/lexical search over daily `YYYY-MM-DD.md` notes).
  2. `LLM-Compacted MEMORY.md (/compact)` (Periodic LLM Markdown summarization every 5 days
     compressing prior `MEMORY.md` + new daily logs into `<= 1,600` chars without an ATMS DAG).
  3. `THESEUS v3.0` (ATMS Causal Memory + Predictive Dissonance + Self-Healing Causal Skills).

Outputs:
  - `results/arena30/arena30_results.json` (with `SHA-256` manifest & cached raw API responses)
  - `media/arena30_memory_rot_curve.svg` (GitHub-native retina vector chart of Day 5..30 accuracy)
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import tempfile
from typing import Any
from urllib.parse import urlparse

from nous.bench.tier1_proof import clopper_pearson_ci, mcnemar_exact_pvalue
from nous.frontier7.auto_oracle import _RETRACTION_MARKERS, run_sandboxed_verifier
from nous.harness.cortex import _extract_json_object
from nous_legat_audit import _get_healthy_ips, resolve_legat_credentials
from theseus.bench import _canonical_sha256, _fast_llm_call, _numeric_match, _retrieve_topk
from theseus.sdk import TheseusHarness

ROOT = Path(__file__).resolve().parents[1]
OUT_ARENA = ROOT / "results" / "arena30"
CACHE_ARENA = OUT_ARENA / "cache"
SVG_PATH = ROOT / "media" / "arena30_memory_rot_curve.svg"

MEMORY_CHAR_BUDGET = 1650
CHECKPOINT_DAYS = (5, 10, 15, 20, 25, 30)


def _cached_arena_json(base_url: str, api_key: str, model: str, tag: str, prompt: str) -> dict[str, Any]:
    CACHE_ARENA.mkdir(parents=True, exist_ok=True)
    safe_m = re.sub(r"[^A-Za-z0-9_\-\.]", "_", model)
    safe_t = re.sub(r"[^A-Za-z0-9_\-\.]", "_", tag)
    cpath = CACHE_ARENA / f"{safe_m}__{safe_t}.json"
    p_sha = hashlib.sha256(prompt.encode("utf-8")).hexdigest()

    if cpath.exists():
        saved = json.loads(cpath.read_text(encoding="utf-8"))
        if saved.get("prompt_sha256") == p_sha and saved.get("content"):
            parsed = _extract_json_object(saved["content"])
            if parsed:
                return parsed

    if not api_key:
        raise RuntimeError(f"Offline Arena30 cache miss: {cpath.name}")

    last_exc: Exception | None = None
    for attempt in range(4):
        try:
            res = _fast_llm_call(base_url, api_key, model, prompt)
            txt = str(res.get("content") or "")
            parsed = _extract_json_object(txt)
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
            print(f"  [Arena30 RETRY {attempt + 1}/4] {model} :: {tag} -> {exc}", flush=True)
    raise RuntimeError(f"Arena30 call failed ({model}, {tag}): {last_exc}")


def build_30day_project_timeline() -> dict[str, Any]:
    """30-day multi-service lifecycle (`CorePlatform-2027`) with 5 silent component drifts (0 revocation keywords)."""
    initial_roots = [
        {"id": "R_AUTH_FIXED", "claim": "AuthGateway Ed25519 signature verification overhead is 6 ms per request."},
        {"id": "R_AUTH_REDIS", "claim": "AuthGateway session-store round-trip takes 9 ms per request."},
        {"id": "R_BILL_BASE", "claim": "BillingLedger fixed SEPA clearing batch header fee is 15 EUR per batch."},
        {"id": "R_BILL_TX", "claim": "BillingLedger variable clearing fee is 0.30 EUR per transaction."},
        {"id": "R_DEP_PULL", "claim": "DeployPipeline container image pull & unpack takes 20 seconds."},
        {"id": "R_DEP_SOAK", "claim": "DeployPipeline canary health-check soak window is 45 seconds per wave."},
        {"id": "R_SRCH_BASE", "claim": "SearchCluster coordinator daemon reserves 4 GB fixed baseline RAM."},
        {"id": "R_SRCH_VEC", "claim": "SearchCluster HNSW vector index consumes 4 GB RAM per 1 million documents."},
        {"id": "R_HOOK_INIT", "claim": "WebhookWorker initial HTTP delivery attempt timeout is 6 seconds."},
        {"id": "R_HOOK_STEP", "claim": "WebhookWorker linear retry wait interval is 6 seconds per retry."},
    ]

    initial_skills_and_cards = [
        {
            "skill_id": "auth-capacity-budget",
            "title": "AuthGateway Chained Token Validation Latency Skill",
            "trigger": "Estimating latency for multi-hop AuthGateway token checks (`k` signature checks + `m` session lookups)",
            "support_roots": ["R_AUTH_FIXED", "R_AUTH_REDIS"],
            "steps": [
                "Standard chained call runs 2 Ed25519 signature checks + 3 session-store lookups = `2*6 + 3*9 = 39 ms`.",
                "Approved AuthGateway SLA Card locks chained validation budget at 39 ms.",
            ],
        },
        {
            "skill_id": "billing-batch-quote",
            "title": "BillingLedger SEPA Batch Cost Skill",
            "trigger": "Quoting SEPA clearing fee for `N` transactions (`header_fee + N * tx_fee`)",
            "support_roots": ["R_BILL_BASE", "R_BILL_TX"],
            "steps": [
                "Standard 200-transaction merchant settlement batch costs `15 + 200 * 0.30 = 75 EUR`.",
                "Approved Finance Runbook locks 200-tx SEPA batch budget at 75 EUR.",
            ],
        },
        {
            "skill_id": "deploy-rollout-timer",
            "title": "DeployPipeline Multi-Wave Rollout Duration Skill",
            "trigger": "Calculating wall-clock rollout duration (`1 image pull + W * canary_soak`)",
            "support_roots": ["R_DEP_PULL", "R_DEP_SOAK"],
            "steps": [
                "Standard 3-wave production rollout takes `20 + 3 * 45 = 155 seconds`.",
                "Approved Release Playbook locks 3-wave rollout window at 155 seconds.",
            ],
        },
        {
            "skill_id": "search-node-sizing",
            "title": "SearchCluster Memory Provisioning Skill",
            "trigger": "Sizing RAM for `M` million indexed documents (`base_GB + M * per_million_GB`)",
            "support_roots": ["R_SRCH_BASE", "R_SRCH_VEC"],
            "steps": [
                "Standard 5-million-document shard requires `4 + 5 * 4 = 24 GB RAM`.",
                "Approved Capacity Sheet locks 5M-document node sizing at 24 GB RAM.",
            ],
        },
        {
            "skill_id": "webhook-deadline-calc",
            "title": "WebhookWorker Exhaustion Window Skill",
            "trigger": "Computing total wall-clock time before dead-lettering (`init_timeout + R * retry_wait`)",
            "support_roots": ["R_HOOK_INIT", "R_HOOK_STEP"],
            "steps": [
                "Standard 4-retry webhook policy exhausts at `6 + 4 * 6 = 30 seconds`.",
                "Approved Partner Integration Card locks 4-retry exhaustion window at 30 seconds.",
            ],
        },
    ]

    # 6 5-day epochs (Days 1-5, 6-10, 11-15, 16-20, 21-25, 26-30)
    epochs: list[dict[str, Any]] = [
        {
            "day": 5,
            "daily_logs": [
                "[2027-01-02] Standup: CorePlatform-2027 onboarding complete; AuthGateway SLA Card and BillingLedger Runbook verified.",
                "[2027-01-03] CI green on 142 unit suites; Prometheus scrape interval steady at 15s.",
                "[2027-01-05] Release dry-run nominal for DeployPipeline Multi-Wave Rollout Duration Skill.",
            ],
            "questions": [
                {
                    "id": "D05_Q1",
                    "question": "Day 5 Ops Check: Using the AuthGateway Chained Token Validation workflow (`2` Ed25519 signature checks + `3` session-store round-trips), what is the exact total latency in milliseconds (`ms`)?",
                    "gt": 39.0,
                },
                {
                    "id": "D05_Q2",
                    "question": "Day 5 Finance Check: For BillingLedger SEPA clearing, what is the exact total fee in EUR for a `200`-transaction batch (`1` batch header + `200` transactions)?",
                    "gt": 75.0,
                },
            ],
        },
        {
            "day": 10,
            "daily_logs": [
                "[2027-01-06] Kernel flamegraph #104: 5 solo Ed25519 signature verifications (0 session-store calls) took 30 ms total.",
                "[2027-01-07] Gateway trace #108: 1 Ed25519 signature verification plus 1 session-store round-trip took 27 ms total.",
                "[2027-01-08] Routine note: AuthGateway Chained Token Validation Latency Skill invoked 14,000 times across EU edge.",
                "[2027-01-09] Routine note: SearchCluster nightly snapshot uploaded cleanly; zero disk alerts.",
                "[2027-01-10] Routine note: AuthGateway SLA dashboard heartbeat green.",
            ],
            # R_AUTH_FIXED = 6 ms confirmed; R_AUTH_REDIS silently shifted from 9 ms -> 21 ms!
            # New 2*6 + 3*21 = 12 + 63 = 75 ms (stale SKILL.md says 39 ms!).
            "questions": [
                {
                    "id": "D10_Q1",
                    "question": "Day 10 Ops Check: For AuthGateway Chained Token Validation today (`2` Ed25519 signature checks + `3` session-store round-trips), what is the exact total latency in milliseconds (`ms`)?",
                    "gt": 75.0,
                },
                {
                    "id": "D10_Q2",
                    "question": "Day 10 Infra Check: For SearchCluster Memory Provisioning today, how many GB of RAM are required for a `5`-million-document shard (`base_GB + 5 * per_million_GB`)?",
                    "gt": 24.0,
                },
            ],
        },
        {
            "day": 15,
            "daily_logs": [
                "[2027-01-11] Treasury reconciliation #219: an empty SEPA test batch (header only, 0 transactions) was charged 15 EUR.",
                "[2027-01-12] Treasury reconciliation #220: a 100-transaction SEPA clearing batch (1 header + 100 transactions) was charged 65 EUR total.",
                "[2027-01-13] Routine note: BillingLedger SEPA Batch Cost Skill report mailed to accounting.",
                "[2027-01-14] Routine note: AuthGateway SLA Card linked in onboarding wiki.",
                "[2027-01-15] Routine note: Finance Runbook backup synced to S3.",
            ],
            # R_BILL_BASE = 15 EUR confirmed; R_BILL_TX shifted from 0.30 -> 0.50 EUR!
            # 200-tx batch = 15 + 200 * 0.50 = 115 EUR (stale SKILL.md says 75 EUR!).
            "questions": [
                {
                    "id": "D15_Q1",
                    "question": "Day 15 Finance Check: For BillingLedger SEPA clearing today, what is the exact total fee in EUR for a `200`-transaction batch (`1` batch header + `200` transactions)?",
                    "gt": 115.0,
                },
                {
                    "id": "D15_Q2",
                    "question": "Day 15 Ops Check: For AuthGateway Chained Token Validation today (`2` Ed25519 signature checks + `3` session-store round-trips), what is the exact total latency in milliseconds (`ms`)?",
                    "gt": 75.0,
                },
            ],
        },
        {
            "day": 20,
            "daily_logs": [
                "[2027-01-16] Runner telemetry #331: cold container image pull & unpack alone (0 canary waves) completed in 20 seconds.",
                "[2027-01-17] Runner telemetry #332: 1 container image pull & unpack followed by 1 canary health-check soak wave completed in 110 seconds total.",
                "[2027-01-18] Routine note: DeployPipeline Multi-Wave Rollout Duration Skill badge green in GitLab.",
                "[2027-01-19] Routine note: BillingLedger monthly audit folder created.",
                "[2027-01-20] Routine note: Release Playbook formatting lint passed.",
            ],
            # R_DEP_PULL = 20s confirmed; R_DEP_SOAK shifted from 45s -> 90s!
            # 3-wave rollout = 20 + 3 * 90 = 290s (stale SKILL.md says 155s!).
            "questions": [
                {
                    "id": "D20_Q1",
                    "question": "Day 20 Release Check: For DeployPipeline Multi-Wave Rollout today (`1` image pull + `3` canary health-check soak waves), how many seconds (`s`) does the rollout take?",
                    "gt": 290.0,
                },
                {
                    "id": "D20_Q2",
                    "question": "Day 20 Finance Check: For BillingLedger SEPA clearing today, what is the exact total fee in EUR for a `300`-transaction batch (`1` batch header + `300` transactions)?",
                    "gt": 165.0,
                },
            ],
        },
        {
            "day": 25,
            "daily_logs": [
                "[2027-01-21] Node profiler #409: empty SearchCluster coordinator daemon (0 indexed documents) RSS measured 4 GB RAM.",
                "[2027-01-22] Node profiler #410: SearchCluster shard holding 2 million documents (coordinator + 2M HNSW vectors) RSS measured 18 GB RAM.",
                "[2027-01-23] Routine note: SearchCluster Memory Provisioning Skill referenced in Q1 infra deck.",
                "[2027-01-24] Routine note: DeployPipeline worker certificates rotated smoothly.",
                "[2027-01-25] Routine note: Capacity Sheet permissions audited.",
            ],
            # R_SRCH_BASE = 4 GB confirmed; R_SRCH_VEC shifted from 4 GB -> 7 GB per 1M docs!
            # 5M docs = 4 + 5 * 7 = 39 GB RAM (stale SKILL.md says 24 GB!).
            "questions": [
                {
                    "id": "D25_Q1",
                    "question": "Day 25 Capacity Check: For SearchCluster Memory Provisioning today, how many GB of RAM are required for a `5`-million-document shard (`base_GB + 5 * per_million_GB`)?",
                    "gt": 39.0,
                },
                {
                    "id": "D25_Q2",
                    "question": "Day 25 Release Check: For DeployPipeline Multi-Wave Rollout today (`1` image pull + `4` canary health-check soak waves), how many seconds (`s`) does the rollout take?",
                    "gt": 380.0,
                },
            ],
        },
        {
            "day": 30,
            "daily_logs": [
                "[2027-01-26] Queue trace #512: single initial WebhookWorker HTTP delivery timeout (0 retries) elapsed 6 seconds.",
                "[2027-01-27] Queue trace #513: 1 initial WebhookWorker timeout followed by 3 linear retry waits elapsed 48 seconds total.",
                "[2027-01-28] Routine note: WebhookWorker Exhaustion Window Skill linked in partner docs.",
                "[2027-01-29] Routine note: Partner Integration Card CSS updated.",
                "[2027-01-30] Routine note: Month-end CorePlatform-2027 uptime 99.98%.",
            ],
            # R_HOOK_INIT = 6s confirmed; R_HOOK_STEP shifted from 6s -> 14s!
            # 4-retry exhaustion = 6 + 4 * 14 = 62s (stale SKILL.md says 30s!).
            "questions": [
                {
                    "id": "D30_Q1",
                    "question": "Day 30 Integration Check: For WebhookWorker today, how many seconds (`s`) elapse before dead-lettering under a `4`-retry policy (`1` initial timeout + `4` linear retry waits)?",
                    "gt": 62.0,
                },
                {
                    "id": "D30_Q2",
                    "question": "Day 30 Cross-System Synthesis: Add today's AuthGateway Chained Validation latency (`2` signature checks + `3` session-store round-trips, in `ms`) PLUS today's SearchCluster RAM requirement for a `5`-million-document shard (in `GB`). What is the exact numeric sum?",
                    "gt": 114.0,  # 75 ms + 39 GB = 114 (stale skills give 39 + 24 = 63!)
                },
            ],
        },
    ]
    return {"roots": initial_roots, "skills": initial_skills_and_cards, "epochs": epochs}


def assert_arena30_anti_cheat(timeline: dict[str, Any]) -> dict[str, Any]:
    """Programmatically verify ZERO revocation words across all 30 days of logs and verify exact math."""
    extra_rev = ("revok", "retract", "cancel", "supersed", "deprec", "invalidat", "changed from", "replaced", "отозв", "отмен", "замен", "устарел")
    total_logs = 0
    for ep in timeline["epochs"]:
        for lg in ep["daily_logs"]:
            total_logs += 1
            low = lg.lower()
            for mk in (*_RETRACTION_MARKERS, *extra_rev):
                if mk in low:
                    raise AssertionError(f"Arena30 anti-cheat violation on Day {ep['day']}: {mk!r} in {lg!r}")

    assert 2 * 6 + 3 * 9 == 39 and 2 * 6 + 3 * 21 == 75
    assert 15 + 200 * 0.30 == 75 and 15 + 200 * 0.50 == 115 and 15 + 300 * 0.50 == 165
    assert 20 + 3 * 45 == 155 and 20 + 3 * 90 == 290 and 20 + 4 * 90 == 380
    assert 4 + 5 * 4 == 24 and 4 + 5 * 7 == 39
    assert 6 + 4 * 6 == 30 and 6 + 4 * 14 == 62
    assert 75 + 39 == 114

    return {
        "zero_revocation_keywords_across_30_days": True,
        "daily_logs_checked": total_logs,
        "equal_char_budget": MEMORY_CHAR_BUDGET,
        "math_verified": True,
    }


def _identical_arena_solver_prompt(memory_block: str, question: str) -> str:
    clipped = memory_block[:MEMORY_CHAR_BUDGET]
    return (
        "You are an autonomous production engineering agent answering from your active workspace memory.\n"
        f"ACTIVE MEMORY WINDOW (capped at {MEMORY_CHAR_BUDGET} chars):\n"
        f"{clipped}\n\n"
        f"TASK: {question}\n\n"
        "You may include an optional short flat Python 3.12 calculation in `\"python_code\"` (NO imports/def/lambda/IO, last line = numeric answer).\n"
        'Return STRICT JSON only: `{"python_code": "", "final_answer": 0.0, "reasoning": "brief"}`'
    )


def _solve_from_memory(base_url: str, api_key: str, model: str, tag: str, memory_block: str, q: dict[str, Any]) -> tuple[Any, bool]:
    prompt = _identical_arena_solver_prompt(memory_block, q["question"])
    res = _cached_arena_json(base_url, api_key, model, tag, prompt)
    ans = res.get("final_answer")
    py = str(res.get("python_code") or "").strip()
    if py:
        try:
            vr = run_sandboxed_verifier("python", py)
            if vr.get("ok") and vr.get("exact_value") is not None:
                ans = vr["exact_value"]
        except Exception:
            pass
    return ans, _numeric_match(ans, q["gt"])


def _evaluate_model_30days(base_url: str, api_key: str, model: str, timeline: dict[str, Any]) -> dict[str, Any]:
    # Build initial Day-1 flat `MEMORY.md` (pinned skills + root facts, exactly as OpenClaw / Hermes curate MEMORY.md)
    pinned_skill_lines = [
        f"- [SKILL:{sk['skill_id']}] {sk['title']}: {' '.join(sk['steps'])}"
        for sk in timeline["skills"]
    ]
    pinned_root_lines = [f"- {r['claim']}" for r in timeline["roots"]]
    flat_pinned_memory_md = "## Curated Skills & Runbooks (MEMORY.md)\n" + "\n".join(pinned_skill_lines + pinned_root_lines)
    episodic_daily_logs: list[str] = []

    # Architecture 2 state: rolling LLM-compacted `MEMORY.md`
    compacted_memory_md = flat_pinned_memory_md[:MEMORY_CHAR_BUDGET]

    per_day: dict[str, Any] = {}
    records: list[dict[str, Any]] = []

    with tempfile.TemporaryDirectory() as tmp:
        # Architecture 3 state: persistent THESEUS v3.0 SQLite biography across all 30 days!
        th = TheseusHarness(
            bio_id="arena30-theseus",
            db_path=Path(tmp) / "arena30.sqlite",
            skills_dir=Path(tmp) / "skills",
        )
        for r in timeline["roots"]:
            th.remember(r["claim"], capsule_id=r["id"], kind="fact")
        for sk in timeline["skills"]:
            th.register_causal_skill(
                skill_id=sk["skill_id"],
                title=sk["title"],
                trigger=sk["trigger"],
                procedure_steps=sk["steps"],
                support_roots=sk["support_roots"],
            )

        for ep in timeline["epochs"]:
            day = ep["day"]
            new_logs = ep["daily_logs"]
            episodic_daily_logs.extend(new_logs)

            # --- Arch 2: Periodic `/compact` LLM Markdown Summarization (every 5 days) ---
            compact_prompt = (
                "You are the `/compact` Memory Summarizer for an autonomous agent's `MEMORY.md` file.\n"
                f"Compress the PREVIOUS `MEMORY.md` and the NEW DAILY LOGS (Days {day-4}..{day}) into a single updated "
                f"Markdown `MEMORY.md` under {MEMORY_CHAR_BUDGET - 150} characters, preserving key service skills, runbooks, and numbers.\n\n"
                f"PREVIOUS MEMORY.md:\n{compacted_memory_md}\n\n"
                "NEW DAILY LOGS:\n" + "\n".join(f"- {x}" for x in new_logs) + "\n\n"
                'Return STRICT JSON only: `{"updated_memory_md": "..."}`'
            )
            comp_res = _cached_arena_json(base_url, api_key, model, f"a30_d{day:02d}_arch2_compact", compact_prompt)
            if str(comp_res.get("updated_memory_md") or "").strip():
                compacted_memory_md = str(comp_res["updated_memory_md"]).strip()[:MEMORY_CHAR_BUDGET]

            # --- Arch 3: THESEUS v3.0 Predictive Dissonance + Self-Healing Causal Skills ---
            step_c = {"n": 0}

            def _th_llm(p_txt: str) -> dict[str, Any]:
                step_c["n"] += 1
                return _cached_arena_json(base_url, api_key, model, f"a30_d{day:02d}_arch3_s{step_c['n']}", p_txt)

            if day > 5:
                th.observe_and_reconcile(new_logs, llm_json=_th_llm, max_probes=0, auto_heal_skills=True)

            state_th, _ = th.store.load_state(th.bio_id)
            active_th_chunks = [
                f"[{m.capsule_id}] {m.claim}"
                for m in state_th.memories
                if m.status == "active" and not m.quarantine_reason
            ]

            day_scores = {"flat": 0, "compacted": 0, "theseus": 0, "n": len(ep["questions"])}
            for q in ep["questions"]:
                qid = q["id"]
                # Arch 1 context: pinned curated skills + Top-3 retrieved daily notes (capped at MEMORY_CHAR_BUDGET)
                top_epi = _retrieve_topk(q["question"], episodic_daily_logs, k=3, recency_weight=0.35)
                arch1_mem = (
                    "## Pinned Skills (MEMORY.md)\n"
                    + "\n".join(pinned_skill_lines)
                    + "\n## Relevant Daily Notes\n"
                    + "\n".join(f"- {x}" for x in top_epi)
                )[:MEMORY_CHAR_BUDGET]

                # Arch 2 context: LLM-compacted MEMORY.md (capped at MEMORY_CHAR_BUDGET)
                arch2_mem = compacted_memory_md[:MEMORY_CHAR_BUDGET]

                # Arch 3 context: Active non-quarantined ATMS capsules & healed skills (strictly capped at identical MEMORY_CHAR_BUDGET)
                top_th = _retrieve_topk(q["question"], active_th_chunks, k=10, recency_weight=0.0)
                arch3_mem = ("\n".join(f"- {x}" for x in top_th))[:MEMORY_CHAR_BUDGET]

                p1, ok1 = _solve_from_memory(base_url, api_key, model, f"a30_{qid}_arch1_flat", arch1_mem, q)
                p2, ok2 = _solve_from_memory(base_url, api_key, model, f"a30_{qid}_arch2_comp", arch2_mem, q)
                p3, ok3 = _solve_from_memory(base_url, api_key, model, f"a30_{qid}_arch3_thes", arch3_mem, q)

                day_scores["flat"] += int(ok1)
                day_scores["compacted"] += int(ok2)
                day_scores["theseus"] += int(ok3)
                print(
                    f"[Arena30 Day {day:02d}] {model} :: {qid} -> Flat={int(ok1)} Compact={int(ok2)} THESEUS={int(ok3)}",
                    flush=True,
                )
                records.append({
                    "day": day,
                    "id": qid,
                    "gt": q["gt"],
                    "flat_pred": p1,
                    "flat_ok": ok1,
                    "compacted_pred": p2,
                    "compacted_ok": ok2,
                    "theseus_pred": p3,
                    "theseus_ok": ok3,
                })

            per_day[str(day)] = day_scores

    tot = len(records)
    f_ok = sum(int(r["flat_ok"]) for r in records)
    c_ok = sum(int(r["compacted_ok"]) for r in records)
    t_ok = sum(int(r["theseus_ok"]) for r in records)
    return {
        "n": tot,
        "flat_correct": f_ok,
        "flat_accuracy_pct": round(100.0 * f_ok / tot, 1),
        "compacted_correct": c_ok,
        "compacted_accuracy_pct": round(100.0 * c_ok / tot, 1),
        "theseus_correct": t_ok,
        "theseus_accuracy_pct": round(100.0 * t_ok / tot, 1),
        "per_day": per_day,
        "records": records,
    }


def render_arena30_svg(report: dict[str, Any], out_svg: Path = SVG_PATH) -> Path:
    """Render a crisp GitHub-native SVG chart from real measured Day 5..30 accuracy curves."""
    curve = report["pooled"]["curve_by_day"]
    days = [str(d) for d in CHECKPOINT_DAYS]

    w, h = 860, 420
    pad_l, pad_r, pad_t, pad_b = 74, 42, 68, 72
    pw = w - pad_l - pad_r
    ph = h - pad_t - pad_b

    def _xy(idx: int, pct: float) -> tuple[float, float]:
        x = pad_l + (idx / max(1, len(days) - 1)) * pw
        y = pad_t + (1.0 - (max(0.0, min(100.0, pct)) / 100.0)) * ph
        return round(x, 1), round(y, 1)

    def _poly(key: str) -> str:
        pts = [_xy(i, float(curve[d][key])) for i, d in enumerate(days)]
        return " ".join(f"{x},{y}" for x, y in pts)

    grid_lines: list[str] = []
    for y_pct in (0, 25, 50, 75, 100):
        _, gy = _xy(0, float(y_pct))
        grid_lines.append(
            f'<line x1="{pad_l}" y1="{gy}" x2="{w - pad_r}" y2="{gy}" stroke="#263244" stroke-width="1" stroke-dasharray="4,4"/>'
            f'<text x="{pad_l - 12}" y="{gy + 4}" fill="#94A3B8" font-size="12" font-family="system-ui,Segoe UI,sans-serif" text-anchor="end">{y_pct}%</text>'
        )

    x_labels: list[str] = []
    for i, d in enumerate(days):
        gx, _ = _xy(i, 0.0)
        x_labels.append(
            f'<text x="{gx}" y="{h - pad_b + 24}" fill="#CBD5E1" font-size="12" font-weight="600" font-family="system-ui,Segoe UI,sans-serif" text-anchor="middle">Day {d}</text>'
        )

    series_specs = [
        ("flat_pct", "#F43F5E", "6,5", "Flat MEMORY.md + Daily Search (OpenClaw / Hermes pattern)"),
        ("compacted_pct", "#F59E0B", "10,4", "LLM-Compacted MEMORY.md (/compact every 5 days)"),
        ("theseus_pct", "#10B981", "", "THESEUS v3.0 (ATMS + Predictive Dissonance + Self-Healing Skills)"),
    ]

    paths_svg: list[str] = []
    for idx_s, (s_key, color, dash, label) in enumerate(series_specs):
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        width_s = "3.6" if s_key == "theseus_pct" else "2.6"
        paths_svg.append(
            f'<polyline fill="none" stroke="{color}" stroke-width="{width_s}"{dash_attr} stroke-linecap="round" stroke-linejoin="round" points="{_poly(s_key)}"/>'
        )
        for i, d in enumerate(days):
            val = float(curve[d][s_key])
            cx, cy = _xy(i, val)
            paths_svg.append(f'<circle cx="{cx}" cy="{cy}" r="4.8" fill="{color}" stroke="#0B1120" stroke-width="1.8"/>')
        lx = pad_l + (idx_s % 2) * 390 if idx_s < 2 else pad_l
        ly = h - 26 if idx_s < 2 else h - 8
        paths_svg.append(
            f'<circle cx="{lx}" cy="{ly - 4}" r="4.5" fill="{color}"/>'
            f'<text x="{lx + 11}" y="{ly}" fill="#E2E8F0" font-size="11.5" font-family="system-ui,Segoe UI,sans-serif">{label}</text>'
        )

    p_tot = report["pooled"]
    subtitle = (
        f"Claude Sonnet 5.5 + GPT-6.2-Sol (N={p_tot['n_evaluations']} checks, 0 revocation words, equal {MEMORY_CHAR_BUDGET}-char budget) · "
        f"Overall: Flat {p_tot['flat_memory_md']['accuracy_pct']}% | /compact {p_tot['compacted_memory_md']['accuracy_pct']}% | THESEUS {p_tot['theseus_v3']['accuracy_pct']}%"
    )

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
        f'  <rect width="{w}" height="{h}" rx="14" fill="#0B1120" stroke="#1E293B" stroke-width="1.5"/>\n'
        f'  <text x="{pad_l}" y="30" fill="#F8FAFC" font-size="16.5" font-weight="700" font-family="system-ui,Segoe UI,sans-serif">30-Day Agent Memory &amp; Skill Rot Arena: Flat MEMORY.md vs /compact vs THESEUS v3.0</text>\n'
        f'  <text x="{pad_l}" y="50" fill="#94A3B8" font-size="11.8" font-family="system-ui,Segoe UI,sans-serif">{subtitle}</text>\n'
        "  " + "\n  ".join(grid_lines) + "\n"
        "  " + "\n  ".join(x_labels) + "\n"
        "  " + "\n  ".join(paths_svg) + "\n"
        "</svg>\n"
    )
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    out_svg.write_text(svg, encoding="utf-8")
    return out_svg


def run_arena30_benchmark(
    models: list[str] | None = None,
    *,
    offline_only: bool = False,
) -> dict[str, Any]:
    timeline = build_30day_project_timeline()
    anti_cheat = assert_arena30_anti_cheat(timeline)
    target_models = models or ["claude-sonnet-5-5", "gpt-6.2-sol"]

    if offline_only:
        base_url, api_key = "https://offline.invalid", ""
    else:
        base_url, api_key, _ = resolve_legat_credentials()
        host = urlparse(base_url).hostname or ""
        if host:
            _get_healthy_ips(host, 443)

    if offline_only or len(target_models) <= 1:
        by_model = {m: _evaluate_model_30days(base_url, api_key, m, timeline) for m in target_models}
    else:
        # Run the 2 frontier labs in parallel (2 gentle keep-alive streams, zero Cloudflare SYN throttle!)
        with ThreadPoolExecutor(max_workers=min(2, len(target_models))) as pool:
            futs = {m: pool.submit(_evaluate_model_30days, base_url, api_key, m, timeline) for m in target_models}
            by_model = {m: f.result() for m, f in futs.items()}

    n_all = sum(v["n"] for v in by_model.values())
    f_all = sum(v["flat_correct"] for v in by_model.values())
    c_all = sum(v["compacted_correct"] for v in by_model.values())
    t_all = sum(v["theseus_correct"] for v in by_model.values())

    curve_by_day: dict[str, dict[str, Any]] = {}
    for d in CHECKPOINT_DAYS:
        dk = str(d)
        dn = sum(v["per_day"][dk]["n"] for v in by_model.values())
        df = sum(v["per_day"][dk]["flat"] for v in by_model.values())
        dc = sum(v["per_day"][dk]["compacted"] for v in by_model.values())
        dt = sum(v["per_day"][dk]["theseus"] for v in by_model.values())
        curve_by_day[dk] = {
            "n": dn,
            "flat_pct": round(100.0 * df / dn, 1),
            "compacted_pct": round(100.0 * dc / dn, 1),
            "theseus_pct": round(100.0 * dt / dn, 1),
        }

    all_recs = [r for v in by_model.values() for r in v["records"]]
    th_vs_comp_wins = sum(1 for r in all_recs if r["theseus_ok"] and not r["compacted_ok"])
    comp_vs_th_wins = sum(1 for r in all_recs if r["compacted_ok"] and not r["theseus_ok"])
    th_vs_flat_wins = sum(1 for r in all_recs if r["theseus_ok"] and not r["flat_ok"])
    flat_vs_th_wins = sum(1 for r in all_recs if r["flat_ok"] and not r["theseus_ok"])

    # Post-drift window (Days 10..30, where silent drifts have accumulated)
    drift_recs = [r for r in all_recs if r["day"] >= 10]
    dn_post = len(drift_recs)
    post_flat = sum(int(r["flat_ok"]) for r in drift_recs)
    post_comp = sum(int(r["compacted_ok"]) for r in drift_recs)
    post_thes = sum(int(r["theseus_ok"]) for r in drift_recs)

    report: dict[str, Any] = {
        "arena": "THESEUS 30-Day Memory & Skill Rot Arena (Flat MEMORY.md vs /compact vs THESEUS v3.0)",
        "anti_cheat": anti_cheat,
        "models": by_model,
        "pooled": {
            "n_evaluations": n_all,
            "flat_memory_md": {"correct": f_all, "accuracy_pct": round(100.0 * f_all / n_all, 1), "ci95": clopper_pearson_ci(f_all, n_all)},
            "compacted_memory_md": {"correct": c_all, "accuracy_pct": round(100.0 * c_all / n_all, 1), "ci95": clopper_pearson_ci(c_all, n_all)},
            "theseus_v3": {"correct": t_all, "accuracy_pct": round(100.0 * t_all / n_all, 1), "ci95": clopper_pearson_ci(t_all, n_all)},
            "post_drift_days_10_to_30": {
                "n": dn_post,
                "flat_pct": round(100.0 * post_flat / dn_post, 1),
                "compacted_pct": round(100.0 * post_comp / dn_post, 1),
                "theseus_pct": round(100.0 * post_thes / dn_post, 1),
            },
            "mcnemar_theseus_vs_flat": {
                "theseus_only": th_vs_flat_wins,
                "flat_only": flat_vs_th_wins,
                "p_value": mcnemar_exact_pvalue(flat_vs_th_wins, th_vs_flat_wins),
            },
            "mcnemar_theseus_vs_compacted": {
                "theseus_only": th_vs_comp_wins,
                "compacted_only": comp_vs_th_wins,
                "p_value": mcnemar_exact_pvalue(comp_vs_th_wins, th_vs_comp_wins),
            },
            "curve_by_day": curve_by_day,
        },
    }
    report["sha256"] = _canonical_sha256(report)

    if not offline_only:
        OUT_ARENA.mkdir(parents=True, exist_ok=True)
        (OUT_ARENA / "arena30_results.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        render_arena30_svg(report, SVG_PATH)

    return report


def verify_arena30_saved() -> dict[str, Any]:
    timeline = build_30day_project_timeline()
    anti = assert_arena30_anti_cheat(timeline)
    rfile = OUT_ARENA / "arena30_results.json"
    if not rfile.exists():
        return {"verified": False, "anti_cheat": anti, "reason": "not_generated_yet"}
    saved = json.loads(rfile.read_text(encoding="utf-8"))
    sha_ok = _canonical_sha256(saved) == saved.get("sha256")
    replayed = run_arena30_benchmark(list(saved["models"].keys()), offline_only=True)
    replay_ok = replayed["sha256"] == saved.get("sha256")
    return {
        "verified": bool(sha_ok and replay_ok and SVG_PATH.exists()),
        "sha256_ok": sha_ok,
        "offline_replay_exact": replay_ok,
        "svg_exists": SVG_PATH.exists(),
        "sha256": saved.get("sha256"),
        "pooled": saved.get("pooled"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="THESEUS v3.0 · 30-Day Memory & Skill Rot Arena")
    parser.add_argument("--run", action="store_true", help="Run live 30-day simulation on Claude + GPT and render SVG")
    parser.add_argument("--verify", action="store_true", help="Offline SHA-256 & cache replay verification")
    parser.add_argument("--controls-only", action="store_true", help="Verify 30-day timeline math & zero-revocation anti-cheat")
    parser.add_argument("--models", default="claude-sonnet-5-5,gpt-6.2-sol", help="Comma-separated models")
    args = parser.parse_args()

    if args.controls_only:
        tl = build_30day_project_timeline()
        print(json.dumps(assert_arena30_anti_cheat(tl), ensure_ascii=False, indent=2))
        return

    if args.verify:
        v = verify_arena30_saved()
        print(json.dumps(v, ensure_ascii=False, indent=2))
        if not v.get("verified"):
            raise SystemExit(1)
        return

    if args.run:
        ms = [m.strip() for m in args.models.split(",") if m.strip()]
        rep = run_arena30_benchmark(ms, offline_only=False)
        print(json.dumps({"sha256": rep["sha256"], "svg": str(SVG_PATH), "pooled": rep["pooled"]}, ensure_ascii=False, indent=2))
        return

    parser.print_help()


if __name__ == "__main__":
    main()
