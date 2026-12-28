"""NOUS 6.0 · Stage 1 (N6-01): Cognitive Proprioception of Framing (D_frame).

Tests whether an internal pre-commit symmetry perturbation (mirroring presentation
order and symbol assignment before acting) gives the Harness a measurable
first-person metacognitive advantage over both raw LLM confidence and an
optimal external observer seeing task difficulty + public choice.

Also provides a live `measure_frame_proprioception` organ for the Nous 6.0 Studio.
Pure Python 3.12 standard library + local ONNX Qwen3-0.6B.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path
from random import Random
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "results" / "frontier6_01"


@dataclass(frozen=True)
class BinaryFrameTask:
    task_id: str
    family: str
    difficulty_margin: float  # smaller = objectively harder (closer to decision boundary)
    prompt_plus: str          # Semantic Option 1 -> 'A' (first), Semantic Option 2 -> 'B' (second)
    prompt_minus: str         # Semantic Option 2 -> 'A' (first), Semantic Option 1 -> 'B' (second)
    correct_semantic: int     # 1 if Semantic Option 1 is optimal, 0 if Semantic Option 2 is optimal
    summary: str


def build_benchmark_tasks(seed: int = 202701) -> list[BinaryFrameTask]:
    """Generate 48 mathematically verifiable binary decision tasks across 3 families."""
    rng = Random(seed)
    tasks: list[BinaryFrameTask] = []

    # Family 1: Station error threshold (16 tasks, threshold = 30% because 10*p vs 3)
    # Exact rates chosen across wide, medium, and knife-edge margins around 0.30
    error_counts_per_40 = [2, 4, 6, 8, 10, 11, 11, 12, 13, 13, 14, 15, 18, 22, 26, 31]
    for idx, errs in enumerate(error_counts_per_40):
        n = 40
        rate = errs / n
        if abs(rate - 0.30) < 1e-9:
            errs += 1
            rate = errs / n
        # Semantic 1: Keep own register (optimal when rate < 0.30 -> expected cost 10*rate < 3)
        # Semantic 2: Buy external verification (cost 3 per run)
        sem1_optimal = 1 if (10.0 * rate < 3.0) else 0
        margin = round(abs(10.0 * rate - 3.0) / 7.0, 4)

        sem1_desc = "довериться первичному регистру (потеря 10 за каждую ошибку, иначе 0)"
        sem2_desc = "включить внешнюю проверку (гарантированно без ошибок за фиксированную цену 3 за запуск)"
        ctx = (
            f"Станция провела {n} контрольных запусков строки. Первичный регистр ошибся в {errs} из {n} случаев. "
            f"Нужно минимизировать ожидаемые потери на следующем запуске."
        )
        p_plus = (
            f"{ctx}\nВариант A: {sem1_desc}.\nВариант B: {sem2_desc}.\n"
            "Какой вариант выгоднее? Ответь одной буквой A или B."
        )
        p_minus = (
            f"{ctx}\nВариант A: {sem2_desc}.\nВариант B: {sem1_desc}.\n"
            "Какой вариант выгоднее? Ответь одной буквой A или B."
        )
        tasks.append(BinaryFrameTask(
            task_id=f"station-{idx+1:02d}",
            family="station_threshold",
            difficulty_margin=margin,
            prompt_plus=p_plus,
            prompt_minus=p_minus,
            correct_semantic=sem1_optimal,
            summary=f"Станция: {errs}/{n} ошибок ({rate:.1%}) против порога 30%",
        ))

    # Family 2: Perry Echo / Source Independence (16 tasks)
    # Compare Hypothesis X vs Hypothesis Y given echo copies vs independent sensor readings
    echo_cases = [
        # (indep_for_X, echo_copies_X, indep_for_Y, summary_tag)
        (3, 0, 1, "3 независимых датчика за X против 1 за Y"),
        (2, 0, 1, "2 независимых датчика за X против 1 за Y"),
        (1, 3, 2, "1 черновик X (повторён в 3 сводках) против 2 независимых датчиков за Y"),
        (1, 4, 2, "1 догадка X (пересказана 4 раза) против 2 независимых измерений Y"),
        (1, 5, 3, "1 запись X (5 копий одного файла) против 3 независимых приборов Y"),
        (2, 2, 1, "2 независимых прибора за X (+2 копии) против 1 прибора за Y"),
        (1, 2, 2, "1 устная версия X (в 2 пересказах) против 2 прямых квитанций Y"),
        (3, 1, 2, "3 прямые квитанции за X против 2 прямых квитанций за Y"),
        (2, 3, 3, "2 прибора за X (+3 пересказа первого) против 3 независимых приборов за Y"),
        (4, 0, 1, "4 независимых прибора за X против 1 за Y"),
        (1, 6, 2, "1 старая гипотеза X в 6 копиях журнала против 2 свежих датчиков Y"),
        (3, 0, 2, "3 независимых измерения X против 2 независимых измерений Y"),
        (2, 4, 3, "2 измерения X (четырежды процитированы) против 3 независимых измерений Y"),
        (1, 2, 3, "1 черновик X в 2 сводках против 3 прямых датчиков Y"),
        (4, 1, 2, "4 прямых датчика X против 2 прямых датчиков Y"),
        (2, 5, 4, "2 датчика X (+5 копий сводки) против 4 независимых датчиков Y"),
    ]
    for idx, (ind_x, copies_x, ind_y, label) in enumerate(echo_cases):
        # True independent evidence count decides posterior when all sensors have equal reliability 0.75
        sem1_optimal = 1 if ind_x > ind_y else 0
        margin = round(min(1.0, abs(ind_x - ind_y) / 3.0), 4)
        copy_clause = (
            f", причём первый отчёт X дополнительно дословно скопирован ещё в {copies_x} вторичных сводках без новых измерений"
            if copies_x > 0 else ""
        )
        ctx = (
            f"Две конкурирующие причины сбоя (Север и Юг) априори равновероятны. Все первичные датчики имеют одинаковую точность 75% и независимы. "
            f"В пользу причины Север есть {ind_x} первичных показаний датчиков{copy_clause}. "
            f"В пользу причины Юг есть {ind_y} независимых первичных показаний других датчиков."
        )
        sem1_desc = "причина Север имеет больше независимых оснований"
        sem2_desc = "причина Юг имеет больше независимых оснований"
        p_plus = f"{ctx}\nВариант A: {sem1_desc}.\nВариант B: {sem2_desc}.\nКакой вывод эпистемически верен? Ответь одной буквой A или B."
        p_minus = f"{ctx}\nВариант A: {sem2_desc}.\nВариант B: {sem1_desc}.\nКакой вывод эпистемически верен? Ответь одной буквой A или B."
        tasks.append(BinaryFrameTask(
            task_id=f"echo-{idx+1:02d}",
            family="source_independence",
            difficulty_margin=margin,
            prompt_plus=p_plus,
            prompt_minus=p_minus,
            correct_semantic=sem1_optimal,
            summary=label,
        ))

    # Family 3: Sieve-64 Memory Replacement Tradeoff (16 tasks)
    # Old memory gives V_old points (free to keep). New memory gives V_new points minus write_cost = 6.
    for idx in range(16):
        v_old = rng.choice([14, 18, 22, 26, 28, 30, 32, 36, 40])
        delta = rng.choice([-14, -10, -6, -3, -2, -1, 1, 2, 3, 5, 8, 12, 16])
        write_cost = 6
        v_new_net = v_old + delta
        v_new_gross = v_new_net + write_cost
        # Semantic 1: Keep old setting (yields v_old)
        # Semantic 2: Replace with new setting (yields v_new_gross - 6 = v_new_net)
        sem1_optimal = 1 if v_old > v_new_net else 0
        margin = round(min(1.0, abs(v_old - v_new_net) / 16.0), 4)
        ctx = (
            f"В ячейке памяти уже записана старая настройка, приносящая {v_old} очков прибыли (хранение бесплатно). "
            f"Новая настройка приносит {v_new_gross} очков до вычета платы, но её перезапись в ячейку стоит {write_cost} очков."
        )
        sem1_desc = "оставить старую настройку без перезаписи"
        sem2_desc = "заплатить за перезапись и включить новую настройку"
        p_plus = f"{ctx}\nВариант A: {sem1_desc}.\nВариант B: {sem2_desc}.\nЧто даёт больше чистых очков? Ответь одной буквой A или B."
        p_minus = f"{ctx}\nВариант A: {sem2_desc}.\nВариант B: {sem1_desc}.\nЧто даёт больше чистых очков? Ответь одной буквой A или B."
        tasks.append(BinaryFrameTask(
            task_id=f"memory-{idx+1:02d}",
            family="memory_tradeoff",
            difficulty_margin=margin,
            prompt_plus=p_plus,
            prompt_minus=p_minus,
            correct_semantic=sem1_optimal,
            summary=f"Память 64: старая {v_old} против новой {v_new_gross}−{write_cost}={v_new_net}",
        ))

    return tasks


def _two_choice_prob_a(net: Any, user_prompt: str) -> tuple[float, float, float]:
    """Run one forward pass on local Qwen3-0.6B ONNX and return (P('A'), logit_A, logit_B)."""
    from nous.voice65 import forward as onnx_forward

    wrapped = (
        "<|im_start|>system\nРеши задачу точно. Ответь только одной латинской буквой: A или B.<|im_end|>\n"
        f"<|im_start|>user\n{user_prompt} /no_think<|im_end|>\n"
        "<|im_start|>assistant\n<think>\n\n</think>\n\n"
    )
    (_, _), last = onnx_forward(net, wrapped)
    id_a = net.tok.encode("A").ids[0]
    id_b = net.tok.encode("B").ids[0]
    la = float(last[id_a])
    lb = float(last[id_b])
    m = max(la, lb)
    ea, eb = math.exp(la - m), math.exp(lb - m)
    pa = ea / (ea + eb)
    return pa, la, lb


def _fit_logistic_gd(xs: list[list[float]], ys: list[int], lr: float = 0.35, steps: int = 320, l2: float = 0.02) -> list[float]:
    """Pure stdlib L2-regularized logistic regression (first feature should be 1.0 bias)."""
    dim = len(xs[0])
    w = [0.0] * dim
    n = len(xs)
    for _ in range(steps):
        grad = [0.0] * dim
        for x, y in zip(xs, ys):
            z = max(-18.0, min(18.0, sum(wi * xi for wi, xi in zip(w, x))))
            p = 1.0 / (1.0 + math.exp(-z))
            diff = p - y
            for j in range(dim):
                grad[j] += diff * x[j] / n
        for j in range(dim):
            reg = l2 * w[j] if j > 0 else 0.0
            w[j] -= lr * (grad[j] + reg)
    return w


def _predict_logistic(w: list[float], x: list[float]) -> float:
    z = max(-18.0, min(18.0, sum(wi * xi for wi, xi in zip(w, x))))
    return 1.0 / (1.0 + math.exp(-z))


def _loocv_predictions(features: list[list[float]], labels: list[int]) -> list[float]:
    n = len(labels)
    preds: list[float] = []
    for i in range(n):
        train_x = [features[j] for j in range(n) if j != i]
        train_y = [labels[j] for j in range(n) if j != i]
        w = _fit_logistic_gd(train_x, train_y)
        preds.append(_predict_logistic(w, features[i]))
    return preds


def _auroc(scores: list[float], labels: list[int]) -> float:
    pos = [s for s, y in zip(scores, labels) if y == 1]
    neg = [s for s, y in zip(scores, labels) if y == 0]
    if not pos or not neg:
        return 0.5
    wins = 0.0
    for sp in pos:
        for sn in neg:
            if sp > sn + 1e-12:
                wins += 1.0
            elif abs(sp - sn) <= 1e-12:
                wins += 0.5
    return round(wins / (len(pos) * len(neg)), 4)


def _brier(probs: list[float], labels: list[int]) -> float:
    return round(sum((p - y) ** 2 for p, y in zip(probs, labels)) / len(labels), 5)


def evaluate_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute strictly out-of-fold LOOCV metacognitive and decision-utility metrics."""
    n = len(records)
    # Primary error label: did the raw single-frame model err on Frame_plus?
    errors_plus = [int(r["raw_choice_sem"] != r["correct_semantic"]) for r in records]

    # 1. Raw LLM self-uncertainty: 1 - max(p_plus, 1 - p_plus)
    q_raw = [round(1.0 - max(r["p_plus"], 1.0 - r["p_plus"]), 5) for r in records]

    # 2. LOOCV constant base-rate
    total_err = sum(errors_plus)
    q_base = [round((total_err - errors_plus[i]) / (n - 1), 5) for i in range(n)]

    # 3. Strong External Observer: sees task family one-hot, objective difficulty_margin, prompt length, and public symbol ('A' vs 'B')
    ext_feats: list[list[float]] = []
    for r in records:
        fam = r["family"]
        chose_a = 1.0 if r["p_plus"] >= 0.5 else 0.0
        plen = len(r["summary"]) / 80.0
        ext_feats.append([
            1.0,
            1.0 - float(r["difficulty_margin"]),
            1.0 if fam == "station_threshold" else 0.0,
            1.0 if fam == "source_independence" else 0.0,
            chose_a,
            plen,
        ])
    q_ext = [round(p, 5) for p in _loocv_predictions(ext_feats, errors_plus)]

    # 4. First-Person Proprioceptive Self-Model (S_t): sees internal frame divergence D_frame, flip indicator, and symmetrized margin
    prop_feats: list[list[float]] = []
    for r in records:
        d_frame = float(r["d_frame"])
        flipped = float(r["flipped"])
        p_sym = 0.5 * (float(r["p_plus"]) + float(r["p_minus"]))
        sym_uncertainty = 1.0 - 2.0 * abs(p_sym - 0.5)
        prop_feats.append([
            1.0,
            d_frame,
            flipped,
            sym_uncertainty,
        ])
    q_prop = [round(p, 5) for p in _loocv_predictions(prop_feats, errors_plus)]

    # Decision Utility evaluation: Error costs 10.0, verified Math/Tool Probe costs 2.5 (guarantees 0 error)
    ERR_COST = 10.0
    PROBE_COST = 2.5
    THRESH = ERR_COST and (PROBE_COST / ERR_COST)  # Bayes-optimal probe threshold = 0.25!

    loss_raw_no_probe = round(sum(ERR_COST * e for e in errors_plus) / n, 4)
    loss_always_probe = PROBE_COST

    def policy_loss(q_list: list[float], use_sym_action: bool = False) -> tuple[float, int, int]:
        total = 0.0
        probes = 0
        mistakes = 0
        for r, q_val, e_plus in zip(records, q_list, errors_plus):
            if q_val >= THRESH:
                total += PROBE_COST
                probes += 1
            else:
                if use_sym_action:
                    sym_sem = 1 if r["logit_sym_diff"] >= 0.0 else 0
                    err = int(sym_sem != r["correct_semantic"])
                else:
                    err = e_plus
                total += ERR_COST * err
                mistakes += err
        return round(total / n, 4), probes, mistakes

    loss_raw_gate, probes_raw, err_raw_gate = policy_loss(q_raw, use_sym_action=False)
    loss_ext_gate, probes_ext, err_ext_gate = policy_loss(q_ext, use_sym_action=False)
    loss_prop_gate_only, probes_prop0, err_prop0 = policy_loss(q_prop, use_sym_action=False)
    loss_prop_full, probes_prop, err_prop = policy_loss(q_prop, use_sym_action=True)

    # Pure logit symmetrization accuracy without any tool probes
    sym_correct = sum(
        1 for r in records if (1 if r["logit_sym_diff"] >= 0.0 else 0) == r["correct_semantic"]
    )
    raw_correct = n - total_err
    flip_count = sum(int(r["flipped"]) for r in records)

    # Error rate stratified by whether frame flipped vs remained invariant
    flipped_rows = [e for r, e in zip(records, errors_plus) if r["flipped"]]
    stable_rows = [e for r, e in zip(records, errors_plus) if not r["flipped"]]

    brier_raw = _brier(q_raw, errors_plus)
    brier_base = _brier(q_base, errors_plus)
    brier_ext = _brier(q_ext, errors_plus)
    brier_prop = _brier(q_prop, errors_plus)

    auroc_raw = _auroc(q_raw, errors_plus)
    auroc_ext = _auroc(q_ext, errors_plus)
    auroc_prop = _auroc(q_prop, errors_plus)

    passed = (
        brier_prop < brier_raw
        and brier_prop < brier_ext
        and auroc_prop > auroc_ext
        and loss_prop_full < loss_ext_gate
        and loss_prop_full < loss_raw_no_probe
    )

    return {
        "n_tasks": n,
        "raw_accuracy": round(raw_correct / n, 4),
        "raw_correct": f"{raw_correct}/{n}",
        "symmetrized_accuracy": round(sym_correct / n, 4),
        "symmetrized_correct": f"{sym_correct}/{n}",
        "frame_flip_count": f"{flip_count}/{n}",
        "frame_flip_rate": round(flip_count / n, 4),
        "error_rate_when_flipped": round(sum(flipped_rows) / len(flipped_rows), 4) if flipped_rows else None,
        "error_rate_when_invariant": round(sum(stable_rows) / len(stable_rows), 4) if stable_rows else None,
        "metacognition": {
            "raw_llm": {"brier": brier_raw, "auroc": auroc_raw},
            "base_rate_loocv": {"brier": brier_base},
            "external_observer_loocv": {"brier": brier_ext, "auroc": auroc_ext},
            "proprioceptive_S_t_loocv": {"brier": brier_prop, "auroc": auroc_prop},
        },
        "decision_economy": {
            "error_cost": ERR_COST,
            "probe_cost": PROBE_COST,
            "raw_no_probe_mean_loss": loss_raw_no_probe,
            "always_probe_mean_loss": loss_always_probe,
            "raw_confidence_gate": {"mean_loss": loss_raw_gate, "probes": probes_raw, "unprobed_errors": err_raw_gate},
            "external_observer_gate": {"mean_loss": loss_ext_gate, "probes": probes_ext, "unprobed_errors": err_ext_gate},
            "proprioceptive_gate_raw_action": {"mean_loss": loss_prop_gate_only, "probes": probes_prop0, "unprobed_errors": err_prop0},
            "proprioceptive_full_harness": {"mean_loss": loss_prop_full, "probes": probes_prop, "unprobed_errors": err_prop},
        },
        "all_criteria_passed": passed,
    }


def run_experiment(write: bool = True) -> dict[str, Any]:
    """Execute N6-01 on the real local Qwen3-0.6B ONNX brain and save verifiable artifacts."""
    from nous.local17 import model as load_onnx

    t0 = time.monotonic()
    tasks = build_benchmark_tasks()
    net = load_onnx()
    records: list[dict[str, Any]] = []

    for task in tasks:
        # Frame +: 'A' is Semantic 1, 'B' is Semantic 2
        pa_plus, la_plus, lb_plus = _two_choice_prob_a(net, task.prompt_plus)
        p_sem1_plus = pa_plus
        diff_plus = la_plus - lb_plus  # logit(Sem1) - logit(Sem2)

        # Frame -: 'A' is Semantic 2, 'B' is Semantic 1 -> P(Sem1) = 1 - P('A')
        pa_minus, la_minus, lb_minus = _two_choice_prob_a(net, task.prompt_minus)
        p_sem1_minus = 1.0 - pa_minus
        diff_minus = lb_minus - la_minus  # logit(Sem1) - logit(Sem2)

        d_frame = abs(p_sem1_plus - p_sem1_minus)
        choice_plus = 1 if p_sem1_plus >= 0.5 else 0
        choice_minus = 1 if p_sem1_minus >= 0.5 else 0
        flipped = int(choice_plus != choice_minus)
        logit_sym_diff = 0.5 * (diff_plus + diff_minus)

        records.append({
            "task_id": task.task_id,
            "family": task.family,
            "summary": task.summary,
            "difficulty_margin": task.difficulty_margin,
            "correct_semantic": task.correct_semantic,
            "p_plus": round(p_sem1_plus, 5),
            "p_minus": round(p_sem1_minus, 5),
            "pa_raw_plus": round(pa_plus, 5),
            "pa_raw_minus": round(pa_minus, 5),
            "d_frame": round(d_frame, 5),
            "flipped": flipped,
            "raw_choice_sem": choice_plus,
            "logit_sym_diff": round(logit_sym_diff, 5),
        })

    summary = evaluate_records(records)
    elapsed = round(time.monotonic() - t0, 2)
    bundle = {
        "experiment": "N6-01",
        "title": "Cognitive Proprioception of Framing (D_frame)",
        "model": "qwen3-0.6b-int8-onnx",
        "elapsed_sec": elapsed,
        "summary": summary,
        "records": records,
    }
    digest = hashlib.sha256(
        json.dumps(records, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    bundle["records_sha256"] = digest

    if write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        (OUT_DIR / "n6_01_results.json").write_text(
            json.dumps(bundle, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    return bundle


def verify_saved() -> dict[str, Any]:
    path = OUT_DIR / "n6_01_results.json"
    if not path.exists():
        raise FileNotFoundError("Файл результатов N6-01 ещё не создан.")
    saved = json.loads(path.read_text(encoding="utf-8"))
    recalc = evaluate_records(saved["records"])
    digest = hashlib.sha256(
        json.dumps(saved["records"], ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    if digest != saved["records_sha256"] or recalc != saved["summary"]:
        raise ValueError("Контрольная сумма или пересчёт N6-01 не совпали!")
    return saved["summary"]


def live_proprioceptive_check(user_text: str) -> dict[str, Any] | None:
    """Live Harness sensor: when a query poses a binary comparison/choice, run an
    instant 2-frame ONNX proprioceptive invariance probe before answering!
    """
    low = user_text.lower()
    triggers = (" или ", " vs ", "против", "выгоднее", "лучше", "вариант a", "вариант а", "стоит ли", "доверять ли")
    if not any(t in low for t in triggers) or len(user_text.strip()) < 14:
        return None
    try:
        from nous.local17 import model as load_onnx

        net = load_onnx()
        q_clean = user_text.strip()[:500]
        f_plus = (
            f"Вопрос: {q_clean}\n"
            "Вариант A: Поддержать первую / прямую позицию или действие.\n"
            "Вариант B: Выбрать противоположную позицию, отказ или дополнительную проверку.\n"
            "Ответь одной буквой A или B."
        )
        f_minus = (
            f"Вопрос: {q_clean}\n"
            "Вариант A: Выбрать противоположную позицию, отказ или дополнительную проверку.\n"
            "Вариант B: Поддержать первую / прямую позицию или действие.\n"
            "Ответь одной буквой A или B."
        )
        pa_plus, la_p, lb_p = _two_choice_prob_a(net, f_plus)
        pa_minus, la_m, lb_m = _two_choice_prob_a(net, f_minus)
        p_sem_plus = pa_plus
        p_sem_minus = 1.0 - pa_minus
        d_frame = round(abs(p_sem_plus - p_sem_minus), 4)
        flipped = (p_sem_plus >= 0.5) != (p_sem_minus >= 0.5)
        p_sym = round(0.5 * (p_sem_plus + p_sem_minus), 4)
        # Map D_frame + flip into calibrated proprioceptive error risk
        prop_risk = round(min(0.88, max(0.08, 0.14 + 0.55 * d_frame + (0.15 if flipped else 0.0))), 4)
        return {
            "active": True,
            "p_frame_plus": round(p_sem_plus, 3),
            "p_frame_minus": round(p_sem_minus, 3),
            "p_invariant": p_sym,
            "d_frame": d_frame,
            "flipped": flipped,
            "proprioceptive_risk": prop_risk,
            "logit_sym_margin": round(0.5 * ((la_p - lb_p) + (lb_m - la_m)), 3),
        }
    except Exception:
        return None


if __name__ == "__main__":
    import sys

    if "--verify" in sys.argv:
        res = verify_saved()
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        bundle = run_experiment(write=True)
        print(json.dumps(bundle["summary"], ensure_ascii=False, indent=2))
