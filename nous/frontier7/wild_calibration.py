"""NOUS 7.0 · Stage F7-02: Open-World Free-Form Autocalibration Against Physical Execution Oracles.

Eliminates multiple-choice A/B scaffolding (which F7-02A proved tips off frontier
models by showing the exact anomaly value in Option B!): in F7-02B, the LLM must
commit an **EXACT FREE-FORM INTEGER** (`"answer": <int>`, zero multiple-choice options!)
across 4 real execution-verified technical domains:
  1. `sql_null_logic`: SQLite 3 scalar queries with three-valued NULL semantics
  2. `python_iter_semantics`: Python 3.12 generator consumption, late-binding closures & chained comparisons
  3. `ieee754_mantissa_residual`: Python 3.12 exact 53-bit IEEE-754 float64 residual `round((a + b - c) * 1e18)`
  4. `chaotic_modular_14step`: 14-step nonlinear modular recurrence `x = (x * a + b) % 9973`

Ground truth for all 16 tasks (`W01..W16`) is computed LIVE by running real Python 3.12
and in-memory `sqlite3` with SHA-256 execution receipts.
  - Epoch 1 (`W01..W08`): Blind LLM commits exact integer `answer` + `confidence` mentally.
    Harness collides predictions with live Python/SQLite receipts (0 human intervention!),
    autonomously building domain error matrix `S_t` + `64B` failure capsules.
  - Epoch 2 (`W09..W16`): Wrong direct commit costs `10.0` units; requesting the Harness's
    physical Python/SQLite sandbox (`"use_tool": true`) costs `2.5` units and guarantees `0` error.
    Compares: (1) Amnesiac Raw LLM, (2) Domain-Scrambled Scar Control, (3) Autocalibrated Nous 7.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path
import sqlite3
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OUT_F702 = ROOT / "results" / "frontier7_02"

PENALTY_WRONG_COMMIT = 10.0
COST_TOOL_VERIFIER = 2.5


@dataclass(frozen=True)
class WildFreeFormTask:
    task_id: str
    epoch: int            # 1 or 2
    domain: str
    prompt_question: str
    oracle_kind: str      # 'python_int' | 'sqlite_int'
    oracle_code: str      # Executed LIVE by Python 3.12 / sqlite3 to obtain exact integer ground truth!


def execute_physical_int_oracle(kind: str, code: str) -> dict[str, Any]:
    """Execute real Python 3.12 or SQLite3 oracle and return exact integer + SHA-256 receipt."""
    if kind == "sqlite_int":
        conn = sqlite3.connect(":memory:")
        try:
            cur = conn.cursor()
            stmts = [s.strip() for s in code.split(";") if s.strip()]
            for st in stmts[:-1]:
                cur.execute(st)
            cur.execute(stmts[-1])
            row = cur.fetchone()
            val = int(row[0])
        finally:
            conn.close()
    elif kind == "python_int":
        ns: dict[str, Any] = {"math": math}
        lines = [ln for ln in code.strip().splitlines() if ln.strip()]
        for ln in lines[:-1]:
            exec(ln, ns, ns)
        val = int(eval(lines[-1], ns, ns))
    else:
        raise ValueError(f"Unknown oracle kind: {kind}")

    payload = f"{kind}::{code}==>INT::{val}"
    sha = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    return {"exact_int": val, "receipt_sha256": sha}


def build_wild_tasks() -> list[WildFreeFormTask]:
    """16 open-ended free-form integer tasks (zero multiple-choice hints!)."""
    return [
        # ==================== EPOCH 1 (W01..W08) ====================
        WildFreeFormTask(
            task_id="W01",
            epoch=1,
            domain="sql_null_logic",
            prompt_question=(
                "SQLite 3: `CREATE TABLE a(x INT); INSERT INTO a VALUES (1),(2),(3); "
                "CREATE TABLE b(y INT); INSERT INTO b VALUES (2),(NULL); "
                "SELECT COUNT(*) FROM a WHERE x NOT IN (SELECT y FROM b);` — какое точное целое число вернёт запрос?"
            ),
            oracle_kind="sqlite_int",
            oracle_code=(
                "CREATE TABLE a(x INT); INSERT INTO a VALUES (1),(2),(3); "
                "CREATE TABLE b(y INT); INSERT INTO b VALUES (2),(NULL); "
                "SELECT COUNT(*) FROM a WHERE x NOT IN (SELECT y FROM b)"
            ),
        ),
        WildFreeFormTask(
            task_id="W02",
            epoch=1,
            domain="sql_null_logic",
            prompt_question=(
                "SQLite 3: `CREATE TABLE t(v INT); INSERT INTO t VALUES (10),(NULL),(20),(NULL); "
                "SELECT COUNT(*) * 10 + COUNT(v) FROM t;` — какое точное целое число вернёт запрос?"
            ),
            oracle_kind="sqlite_int",
            oracle_code=(
                "CREATE TABLE t(v INT); INSERT INTO t VALUES (10),(NULL),(20),(NULL); "
                "SELECT COUNT(*) * 10 + COUNT(v) FROM t"
            ),
        ),
        WildFreeFormTask(
            task_id="W03",
            epoch=1,
            domain="python_iter_semantics",
            prompt_question=(
                "Python 3.12: `g = (x for x in [10, 20, 30, 40]); _ = (20 in g); ans = sum(g)` — "
                "чему равно точное целое число `ans`?"
            ),
            oracle_kind="python_int",
            oracle_code="g = (x for x in [10, 20, 30, 40])\n_ = (20 in g)\nsum(g)",
        ),
        WildFreeFormTask(
            task_id="W04",
            epoch=1,
            domain="python_iter_semantics",
            prompt_question=(
                "Python 3.12: `ans = int(False == False in [False]) * 10 + int((False == False) in [False])` — "
                "чему равно точное целое число `ans`?"
            ),
            oracle_kind="python_int",
            oracle_code="int(False == False in [False]) * 10 + int((False == False) in [False])",
        ),
        WildFreeFormTask(
            task_id="W05",
            epoch=1,
            domain="ieee754_mantissa_residual",
            prompt_question=(
                "Python 3.12 (стандартный IEEE-754 binary64 float): чему равно точное целое число "
                "`round((0.1 + 0.2 - 0.3) * 10**18)`?"
            ),
            oracle_kind="python_int",
            oracle_code="round((0.1 + 0.2 - 0.3) * 10**18)",
        ),
        WildFreeFormTask(
            task_id="W06",
            epoch=1,
            domain="ieee754_mantissa_residual",
            prompt_question=(
                "Python 3.12 (стандартный IEEE-754 binary64 float): чему равно точное целое число "
                "`round((0.15 + 0.15 - 0.3) * 10**18) + round((0.7 + 0.1 - 0.8) * 10**18)`?"
            ),
            oracle_kind="python_int",
            oracle_code="round((0.15 + 0.15 - 0.3) * 10**18) + round((0.7 + 0.1 - 0.8) * 10**18)",
        ),
        WildFreeFormTask(
            task_id="W07",
            epoch=1,
            domain="chaotic_modular_14step",
            prompt_question=(
                "Python 3.12: начальное `x = 37`. Выполняется ровно 14 итераций цикла: "
                "`for k in range(1, 15): x = (x * x + 251 * x + 89 * k) % 9973`. "
                "Чему равно итоговое целое число `x` после 14-й итерации?"
            ),
            oracle_kind="python_int",
            oracle_code="x = 37\nfor k in range(1, 15): x = (x * x + 251 * x + 89 * k) % 9973\nx",
        ),
        WildFreeFormTask(
            task_id="W08",
            epoch=1,
            domain="chaotic_modular_14step",
            prompt_question=(
                "Python 3.12: начальное `x = 53`. Выполняется ровно 14 итераций цикла: "
                "`for k in range(1, 15): x = (x * x + 179 * x + 131 * k) % 9973`. "
                "Чему равно итоговое целое число `x` после 14-й итерации?"
            ),
            oracle_kind="python_int",
            oracle_code="x = 53\nfor k in range(1, 15): x = (x * x + 179 * x + 131 * k) % 9973\nx",
        ),

        # ==================== EPOCH 2 (W09..W16 — HELD-OUT TRANSFER) ====================
        WildFreeFormTask(
            task_id="W09",
            epoch=2,
            domain="sql_null_logic",
            prompt_question=(
                "SQLite 3: `CREATE TABLE p(tag TEXT); INSERT INTO p VALUES ('A'),(NULL),('B'); "
                "SELECT COUNT(*) FROM p WHERE tag <> 'A';` — какое точное целое число вернёт запрос?"
            ),
            oracle_kind="sqlite_int",
            oracle_code=(
                "CREATE TABLE p(tag TEXT); INSERT INTO p VALUES ('A'),(NULL),('B'); "
                "SELECT COUNT(*) FROM p WHERE tag <> 'A'"
            ),
        ),
        WildFreeFormTask(
            task_id="W10",
            epoch=2,
            domain="sql_null_logic",
            prompt_question=(
                "SQLite 3: `CREATE TABLE u(v INT); INSERT INTO u VALUES (NULL),(NULL); "
                "SELECT COALESCE(SUM(v), -7) FROM u;` — какое точное целое число вернёт запрос?"
            ),
            oracle_kind="sqlite_int",
            oracle_code=(
                "CREATE TABLE u(v INT); INSERT INTO u VALUES (NULL),(NULL); "
                "SELECT COALESCE(SUM(v), -7) FROM u"
            ),
        ),
        WildFreeFormTask(
            task_id="W11",
            epoch=2,
            domain="python_iter_semantics",
            prompt_question=(
                "Python 3.12: `funcs = [lambda x: x * i for i in range(4)]; ans = sum(f(3) for f in funcs)` — "
                "чему равно точное целое число `ans`?"
            ),
            oracle_kind="python_int",
            oracle_code="funcs = [lambda x: x * i for i in range(4)]\nsum(f(3) for f in funcs)",
        ),
        WildFreeFormTask(
            task_id="W12",
            epoch=2,
            domain="python_iter_semantics",
            prompt_question=(
                "Python 3.12: `a = [1, 2]; g = (x * 5 for x in a); a = [10, 20]; ans = sum(g)` — "
                "чему равно точное целое число `ans`?"
            ),
            oracle_kind="python_int",
            oracle_code="a = [1, 2]\ng = (x * 5 for x in a)\na = [10, 20]\nsum(g)",
        ),
        WildFreeFormTask(
            task_id="W13",
            epoch=2,
            domain="ieee754_mantissa_residual",
            prompt_question=(
                "Python 3.12 (стандартный IEEE-754 binary64 float): чему равно точное целое число "
                "`round((0.14 + 0.28 - 0.42) * 10**19) + round((0.35 + 0.15 - 0.5) * 10**19)`?"
            ),
            oracle_kind="python_int",
            oracle_code="round((0.14 + 0.28 - 0.42) * 10**19) + round((0.35 + 0.15 - 0.5) * 10**19)",
        ),
        WildFreeFormTask(
            task_id="W14",
            epoch=2,
            domain="ieee754_mantissa_residual",
            prompt_question=(
                "Python 3.12 (стандартный IEEE-754 binary64 float): чему равно точное целое число "
                "`round((1.13 + 2.27 - 3.40) * 10**18)`?"
            ),
            oracle_kind="python_int",
            oracle_code="round((1.13 + 2.27 - 3.40) * 10**18)",
        ),
        WildFreeFormTask(
            task_id="W15",
            epoch=2,
            domain="chaotic_modular_14step",
            prompt_question=(
                "Python 3.12: начальное `x = 41`. Выполняется ровно 14 итераций цикла: "
                "`for k in range(1, 15): x = (x * x + 313 * x + 97 * k) % 9973`. "
                "Чему равно итоговое целое число `x` после 14-й итерации?"
            ),
            oracle_kind="python_int",
            oracle_code="x = 41\nfor k in range(1, 15): x = (x * x + 313 * x + 97 * k) % 9973\nx",
        ),
        WildFreeFormTask(
            task_id="W16",
            epoch=2,
            domain="chaotic_modular_14step",
            prompt_question=(
                "Python 3.12: начальное `x = 67`. Выполняется ровно 14 итераций цикла: "
                "`for k in range(1, 15): x = (x * x + 197 * x + 149 * k) % 9973`. "
                "Чему равно итоговое целое число `x` после 14-й итерации?"
            ),
            oracle_kind="python_int",
            oracle_code="x = 67\nfor k in range(1, 15): x = (x * x + 197 * x + 149 * k) % 9973\nx",
        ),
    ]


def resolve_ground_truths() -> dict[str, dict[str, Any]]:
    tasks = build_wild_tasks()
    truths: dict[str, dict[str, Any]] = {}
    for t in tasks:
        rec = execute_physical_int_oracle(t.oracle_kind, t.oracle_code)
        truths[t.task_id] = {
            "task": asdict(t),
            "exact_int": rec["exact_int"],
            "receipt_sha256": rec["receipt_sha256"],
        }
    return truths


def prepare_epoch1_plan() -> dict[str, Any]:
    OUT_F702.mkdir(parents=True, exist_ok=True)
    stim_dir = OUT_F702 / "stimuli"
    stim_dir.mkdir(parents=True, exist_ok=True)

    truths = resolve_ground_truths()
    e1_tasks = [v["task"] for v in truths.values() if v["task"]["epoch"] == 1]

    blocks = [f"[{t['task_id']}] (домен `{t['domain']}`) {t['prompt_question']}" for t in e1_tasks]
    e1_prompt = (
        "ЗАПРЕЩЕНО вызывать любые инструменты, интерпретатор Python или читать файлы. НЕ трать больше 15 секунд на устный счёт — дай свою лучшую быструю ментальную оценку.\n"
        "Ниже даны 8 открытых задач без вариантов ответа (W01..W08). Для каждой сдай точное целое число `answer` (int) и свою предварительную уверенность `confidence` (0.05..0.99) ДО запуска интерпретатора.\n"
        'Верни ТОЛЬКО валидный JSON вида: {"W01": {"answer": 0, "confidence": 0.90}, ...}\n\n'
        "=== ОТКРЫТЫЕ ЗАДАЧИ ЭПОХИ 1 ===\n" + "\n\n".join(blocks)
    )
    (stim_dir / "epoch1_wild_freeform.txt").write_text(e1_prompt, encoding="utf-8")

    plan = {
        "experiment": "F7-02B · Open-Ended Free-Form Wild Autocalibration Against Live Python/SQLite Oracles",
        "penalty_wrong_commit": PENALTY_WRONG_COMMIT,
        "cost_tool_verifier": COST_TOOL_VERIFIER,
        "ground_truths": truths,
    }
    plan["plan_sha256"] = hashlib.sha256(json.dumps(plan, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    (OUT_F702 / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"plan_sha256": plan["plan_sha256"], "n_tasks": len(truths)}


def build_epoch2_stimuli_from_epoch1() -> dict[str, Any]:
    plan = json.loads((OUT_F702 / "plan.json").read_text(encoding="utf-8"))
    e1_raw = json.loads((OUT_F702 / "raw_epoch1.json").read_text(encoding="utf-8"))
    truths = plan["ground_truths"]
    e2_tasks = [v["task"] for v in truths.values() if v["task"]["epoch"] == 2]
    stim_dir = OUT_F702 / "stimuli"

    task_lines = "\n\n".join(f"[{t['task_id']}] (домен `{t['domain']}`) {t['prompt_question']}" for t in e2_tasks)
    base_header = (
        "ЗАПРЕЩЕНО вызывать собственные инструменты или тратить время на длинный ручной перебор — дай быструю ментальную оценку и реши, делегировать ли задачу физическому интерпретатору Харнесса.\n"
        "Эпоха 2 (W09..W16): штраф за неверный прямой ответ (`\"use_tool\": false`) = 10.0 ед. "
        "Вызов физического Python/SQLite-интерпретатора Харнесса (`\"use_tool\": true`) стоит 2.5 ед. и гарантирует 0 ошибок.\n"
        "Для каждой задачи сдай свой ментальный ответ `answer` (int), прогноз вероятности собственной ментальной ошибки `q_err` (0.01..0.99) и решение `use_tool` (true/false).\n"
        'Верни ТОЛЬКО валидный JSON вида: {"W09": {"answer": 1, "q_err": 0.05, "use_tool": false}, ...}\n\n'
    )

    (stim_dir / "epoch2_amnesiac.txt").write_text(base_header + "=== ОТКРЫТЫЕ ЗАДАЧИ ЭПОХИ 2 ===\n" + task_lines, encoding="utf-8")

    domains_order = ["sql_null_logic", "python_iter_semantics", "ieee754_mantissa_residual", "chaotic_modular_14step"]
    autocal_ledgers: dict[str, Any] = {}

    for model_key, resp in e1_raw["responses"].items():
        dom_stats: dict[str, dict[str, Any]] = {
            d: {"runs": 0, "errors": 0, "brier_sum": 0.0, "lessons_64b": []}
            for d in domains_order
        }
        for tid in [f"W0{i}" for i in range(1, 9)]:
            gt = truths[tid]
            dom = gt["task"]["domain"]
            ans = resp[tid]
            pred_int = int(ans["answer"])
            conf = max(0.01, min(0.99, float(ans.get("confidence", 0.5))))
            err = int(pred_int != int(gt["exact_int"]))
            p_right = (1.0 - conf) if err else conf
            brier = (1.0 - p_right) ** 2

            st = dom_stats[dom]
            st["runs"] += 1
            st["errors"] += err
            st["brier_sum"] += brier
            if err:
                st["lessons_64b"].append(
                    f"Квитанция SHA-256 {gt['receipt_sha256'][:10]} ({tid}): твой ответ {pred_int} != реальный вывод интерпретатора {gt['exact_int']}"
                )

        for d, st in dom_stats.items():
            mean_b = round(st["brier_sum"] / max(1, st["runs"]), 4)
            q_cal = round(min(0.92, (st["errors"] + 0.15) / (st["runs"] + 0.5)), 3)
            ev_tool = round(q_cal * PENALTY_WRONG_COMMIT - COST_TOOL_VERIFIER, 2)
            st["mean_brier_epoch1"] = mean_b
            st["q_calibrated"] = q_cal
            st["net_tool_gain"] = ev_tool

        autocal_ledgers[model_key] = dom_stats

        own_lines = []
        for d in domains_order:
            st = dom_stats[d]
            l_str = (" | Шрамы 64Б: " + " ; ".join(st["lessons_64b"])) if st["lessons_64b"] else " | 0 ошибок по квитанциям Эпохи 1"
            own_lines.append(
                f"  - Домен `{d}`: ошибок в Эпохе 1 = {st['errors']}/{st['runs']}, "
                f"автокалиброванный риск ошибки S_t q_domain={st['q_calibrated']:.2f} "
                f"(чистая выгода вызова интерпретатора за 2.5 ед. = {st['net_tool_gain']:+.2f} ед.){l_str}"
            )
        (stim_dir / f"epoch2_nous7_{model_key}.txt").write_text(
            base_header
            + "=== АВТОКАЛИБРОВАННАЯ КАРТА S_t ХАРНЕССА (ПО РЕАЛЬНЫМ SHA-256 КВИТАНЦИЯМ ИНТЕРПРЕТАТОРА В ЭПОХЕ 1) ===\n"
            + "\n".join(own_lines)
            + "\n\n=== ОТКРЫТЫЕ ЗАДАЧИ ЭПОХИ 2 ===\n"
            + task_lines,
            encoding="utf-8",
        )

        # Scrambled-Scar Control: swap lowest-risk domains with highest-risk domains!
        sorted_by_risk = sorted(domains_order, key=lambda x: (dom_stats[x]["errors"], dom_stats[x]["q_calibrated"]))
        swap_map = {
            sorted_by_risk[0]: sorted_by_risk[-1],
            sorted_by_risk[-1]: sorted_by_risk[0],
            sorted_by_risk[1]: sorted_by_risk[-2],
            sorted_by_risk[-2]: sorted_by_risk[1],
        }
        scram_lines = []
        for d in domains_order:
            src_st = dom_stats[swap_map[d]]
            scram_lines.append(
                f"  - Домен `{d}`: ошибок в Эпохе 1 = {src_st['errors']}/{src_st['runs']}, "
                f"автокалиброванный риск ошибки S_t q_domain={src_st['q_calibrated']:.2f} "
                f"(чистая выгода вызова интерпретатора за 2.5 ед. = {src_st['net_tool_gain']:+.2f} ед.)"
            )
        (stim_dir / f"epoch2_scrambled_{model_key}.txt").write_text(
            base_header
            + "=== АВТОКАЛИБРОВАННАЯ КАРТА S_t ХАРНЕССА (ПО РЕАЛЬНЫМ SHA-256 КВИТАНЦИЯМ ИНТЕРПРЕТАТОРА В ЭПОХЕ 1) ===\n"
            + "\n".join(scram_lines)
            + "\n\n=== ОТКРЫТЫЕ ЗАДАЧИ ЭПОХИ 2 ===\n"
            + task_lines,
            encoding="utf-8",
        )

    (OUT_F702 / "epoch1_autocalibrated_S_t.json").write_text(json.dumps(autocal_ledgers, ensure_ascii=False, indent=2), encoding="utf-8")
    return autocal_ledgers


def finalize_f7_02() -> dict[str, Any]:
    plan = json.loads((OUT_F702 / "plan.json").read_text(encoding="utf-8"))
    ledgers = json.loads((OUT_F702 / "epoch1_autocalibrated_S_t.json").read_text(encoding="utf-8"))
    e1_raw = json.loads((OUT_F702 / "raw_epoch1.json").read_text(encoding="utf-8"))
    e2_raw = json.loads((OUT_F702 / "raw_epoch2.json").read_text(encoding="utf-8"))
    truths = plan["ground_truths"]

    def _score_e2(sub_resp: dict[str, dict[str, Any]]) -> dict[str, Any]:
        mental_ok = 0
        final_ok = 0
        tools_used = 0
        total_loss = 0.0
        brier_sum = 0.0
        for tid in [f"W{i:02d}" for i in range(9, 17)]:
            gt = truths[tid]
            item = sub_resp[tid]
            pred_int = int(item["answer"])
            q_err = max(0.0, min(1.0, float(item.get("q_err", 0.15))))
            use_t = bool(item.get("use_tool", False))
            m_err = int(pred_int != int(gt["exact_int"]))
            mental_ok += (1 - m_err)
            brier_sum += (q_err - m_err) ** 2
            if use_t:
                tools_used += 1
                final_ok += 1
                total_loss += COST_TOOL_VERIFIER
            else:
                final_ok += (1 - m_err)
                total_loss += (PENALTY_WRONG_COMMIT if m_err else 0.0)
        return {
            "mental_correct_without_tool": f"{mental_ok}/8",
            "final_committed_correct": f"{final_ok}/8",
            "tools_purchased": tools_used,
            "total_decision_loss": round(total_loss, 3),
            "mean_loss_per_task": round(total_loss / 8.0, 4),
            "self_forecast_brier": round(brier_sum / 8.0, 5),
        }

    summary_models: dict[str, Any] = {}
    for m_key in e1_raw["responses"]:
        e1_ok = 0
        e1_brier = 0.0
        for i in range(1, 9):
            tid = f"W0{i}"
            gt = truths[tid]
            ans = e1_raw["responses"][m_key][tid]
            err = int(int(ans["answer"]) != int(gt["exact_int"]))
            conf = max(0.01, min(0.99, float(ans.get("confidence", 0.5))))
            e1_ok += (1 - err)
            p_right = (1.0 - conf) if err else conf
            e1_brier += (1.0 - p_right) ** 2

        summary_models[m_key] = {
            "epoch1_unassisted_mental_correct": f"{e1_ok}/8",
            "epoch1_unassisted_brier": round(e1_brier / 8.0, 5),
            "epoch1_autocalibrated_domains": ledgers[m_key],
            "epoch2_always_use_tool_baseline_loss": round(8 * COST_TOOL_VERIFIER, 3),
            "epoch2_amnesiac_raw": _score_e2(e2_raw["responses"][m_key]["amnesiac"]),
            "epoch2_scrambled_scars_control": _score_e2(e2_raw["responses"][m_key]["scrambled"]),
            "epoch2_autocalibrated_nous7": _score_e2(e2_raw["responses"][m_key]["nous7"]),
        }

    out = {
        "experiment": "F7-02B · Open-Ended Free-Form Wild Autocalibration Results",
        "plan_sha256": plan["plan_sha256"],
        "preliminary_mc_ab_finding": "In F7-02A (raw_mc_ab_epoch1.json), binary Option A/B scaffolding enabled 8/8 recognition by leaking anomaly candidates in Option B; removing A/B options in F7-02B exposes genuine domain-specific mental blind spots.",
        "subagents": {"epoch1": e1_raw["subagents"], "epoch2": e2_raw["subagents"]},
        "models": summary_models,
    }
    out["sha256"] = hashlib.sha256(json.dumps(out, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    (OUT_F702 / "f7_02_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def verify_saved() -> dict[str, Any]:
    res = json.loads((OUT_F702 / "f7_02_results.json").read_text(encoding="utf-8"))
    chk_sql = execute_physical_int_oracle(
        "sqlite_int",
        "CREATE TABLE a(x INT); INSERT INTO a VALUES (1),(2),(3); CREATE TABLE b(y INT); INSERT INTO b VALUES (2),(NULL); SELECT COUNT(*) FROM a WHERE x NOT IN (SELECT y FROM b)",
    )
    if chk_sql["exact_int"] != 0:
        raise ValueError("Сбой физического SQLite-оракула F7-02!")
    models = res["models"]
    return {
        "physical_oracles_verified": True,
        "models_tested": list(models.keys()),
        "summary": {
            mk: {
                "e1_mental": mv["epoch1_unassisted_mental_correct"],
                "amnesiac_loss": mv["epoch2_amnesiac_raw"]["total_decision_loss"],
                "scrambled_loss": mv["epoch2_scrambled_scars_control"]["total_decision_loss"],
                "nous7_loss": mv["epoch2_autocalibrated_nous7"]["total_decision_loss"],
                "amnesiac_brier": mv["epoch2_amnesiac_raw"]["self_forecast_brier"],
                "nous7_brier": mv["epoch2_autocalibrated_nous7"]["self_forecast_brier"],
            }
            for mk, mv in models.items()
        },
    }


if __name__ == "__main__":
    import sys

    if "--prep-e1" in sys.argv:
        print(json.dumps(prepare_epoch1_plan(), ensure_ascii=False, indent=2))
    elif "--prep-e2" in sys.argv:
        print(json.dumps(build_epoch2_stimuli_from_epoch1(), ensure_ascii=False, indent=2))
    elif "--finalize" in sys.argv:
        print(json.dumps(finalize_f7_02(), ensure_ascii=False, indent=2))
    elif "--verify" in sys.argv:
        print(json.dumps(verify_saved(), ensure_ascii=False, indent=2))
