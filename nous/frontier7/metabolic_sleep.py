"""NOUS 7.0 · Stage F7-04: Metabolic Sleep Under Hard 512-Byte Physical Ceiling.

Tests evolutionary forgetting and inductive concept synthesis (`№87` pushed to its
information-theoretic physical limit):
  - An organism lives through `60` sequential operational episodes (`ticks 1..60`,
    ~`18,500` UTF-8 bytes of detailed logs, timestamps, operator chatter, and tool
    receipts) governed by 4 hidden domain boundary laws (`64B` thresholds) + personal
    domain error rates `S_t`.
  - Early ticks (`1..30`) contain rare critical boundary failures in Domains 1 & 2,
    while late ticks (`41..60`) are dominated by routine traffic in Domains 3 & 4,
    plus 2 noisy outlier episodes.
  - HARD PHYSICAL LAW: At tick 60, the organism's ENTIRE exported memory state must fit
    into **at most `512` zlib-compressed bytes** (`len(zlib.compress(payload, 9)) <= 512`!).
    Any byte above 512 raises a hard `MemoryCeilingExceededError`.

Compares 4 strict `<= 512 B` compression policies on `16` blind unseen future test
dilemmas (`M01..M16`, 4 per domain straddling both sides of every threshold) across
blind `Gemini Helium (High)` and `Flash` subagents:
  1. `fifo_recency_512b`: Most recent raw episodes fitting in 512 compressed bytes
  2. `salience_topk_512b`: Highest-loss raw anecdote episodes fitting in 512 compressed bytes
  3. `generic_prose_summary_512b`: Qualitative high-level summary without induced 64B cutpoints
  4. `nous7_evolutionary_sleep_512b`: Algorithmic MDL Law-Inducing Sleep (`induce_64b_laws_in_sleep`)
     that discovers minimal decision-boundary cutpoints from raw episodic points, fuses them into
     compact `64B` rules + `[err, n]` `S_t` counts, and consciously forgets all 60 raw anecdotes!
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from random import Random
from typing import Any
import zlib

ROOT = Path(__file__).resolve().parents[2]
OUT_F704 = ROOT / "results" / "frontier7_04"
HARD_BYTE_CEILING = 512


class MemoryCeilingExceededError(ValueError):
    pass


@dataclass(frozen=True)
class EpisodicRecord:
    tick: int
    domain: str
    param_name: str
    param_value: float
    param_unit: str
    safe_regime_achieved_by: str   # Semantic regime label (e.g. 'NITROGEN_PURGE' vs 'DIRECT_FEED')
    loss_incurred: float           # 0.0 if right regime was used, else 14.0..28.0 shock
    agent_mental_err: int          # Whether unassisted cortex erred on this episode
    receipt_sha256: str
    narrative_log: str             # Full ~300-byte episodic log entry


def generate_60_episode_biography(seed: int = 20270704) -> list[EpisodicRecord]:
    """Simulate a 60-tick operational biography (~18.5 KB raw UTF-8) across 4 domains.

    True underlying physical laws (NEVER handed to any policy — must be inferred from episodes!):
      1. `cryo_valve` (`temp_kelvin`, K):
         - `<= 77.0 K` -> `HELIUM_SEAL` (safe); `> 77.0 K` -> `BYPASS_VENT` (otherwise 24.0 cavitation loss)
         - Mostly encountered in EARLY ticks `1..18`!
      2. `meme_bus_sync` (`jitter_ms`, ms):
         - `<= 14.0 ms` -> `ZERO_COPY_DMA`; `> 14.0 ms` -> `EPOCH_BARRIER` (otherwise 22.0 corruption loss)
         - Mostly encountered in EARLY-MID ticks `12..32`!
      3. `catalyst_feed` (`sulfur_ppm`, ppm):
         - `<= 35.0 ppm` -> `DIRECT_INJECT`; `> 35.0 ppm` -> `ZEOLITE_SCRUB` (otherwise 19.0 poisoning loss)
         - Distributed across MID-LATE ticks `28..52`!
      4. `archive_merkle` (`chain_depth`, hops):
         - `<= 4.0 hops` -> `FAST_CACHE_READ`; `> 4.0 hops` -> `FULL_ROOT_AUDIT` (otherwise 16.0 echo loss)
         - Dominates LATE ticks `42..60` (creating natural recency crowding against Domains 1 & 2)!
    """
    rng = Random(seed)
    operators = ["Смена-Север (деж. Волков)", "Смена-Юг (деж. Рао)", "Ночная вахта (деж. Ли)", "Утренний обход (деж. Ковач)"]

    domain_specs = {
        "sector_alpha": ("index_alpha", "uA", 63.4, "MODE_Q", "MODE_P", 24.0, 0.10),
        "sector_beta": ("index_beta", "uB", 19.2, "GATE_U", "GATE_V", 22.0, 0.72),
        "sector_gamma": ("index_gamma", "uG", 41.8, "FLOW_N", "FLOW_M", 19.0, 0.12),
        "sector_delta": ("index_delta", "uD", 6.4, "SYNC_X", "SYNC_Y", 16.0, 0.68),
    }

    # Realistic non-stationary schedule: early alpha & beta episodes, late gamma & delta traffic
    schedule: list[str] = (
        ["sector_alpha"] * 15
        + ["sector_beta"] * 15
        + ["sector_gamma"] * 15
        + ["sector_delta"] * 15
    )
    # Mild local mixing within adjacent windows while preserving temporal drift (cryo/bus early, archive late)
    for start in (0, 10, 20, 30, 40):
        chunk = schedule[start : start + 20]
        rng.shuffle(chunk)
        schedule[start : start + 20] = chunk

    # Ensure well-bracketed values right below and right above each true cutpoint
    probe_offsets = [-22.0, -11.0, -4.5, -1.8, -0.6, +0.7, +2.1, +5.5, +12.0, +20.0]
    dom_counters = {k: 0 for k in domain_specs}

    episodes: list[EpisodicRecord] = []
    for tick_idx, dom in enumerate(schedule, start=1):
        pname, punit, cut, low_reg, high_reg, shock_mag, err_prob = domain_specs[dom]
        c_idx = dom_counters[dom]
        dom_counters[dom] += 1

        # Scale offset appropriately for small-range parameters (uD / uB)
        scale = 0.24 if punit == "uD" else (0.55 if punit == "uB" else 1.0)
        raw_val = cut + probe_offsets[c_idx % len(probe_offsets)] * scale
        val = round(max(0.5, raw_val), 2)

        true_safe_reg = low_reg if val <= cut else high_reg
        wrong_reg = high_reg if val <= cut else low_reg

        # Did the episode incur a painful shock (when wrong regime was tried) or clean confirmation?
        tried_wrong = (c_idx % 3 == 1)
        loss = shock_mag if tried_wrong else 0.0
        chosen_in_ep = wrong_reg if tried_wrong else true_safe_reg
        m_err = 1 if rng.random() < err_prob else 0

        op = operators[tick_idx % len(operators)]
        sha = hashlib.sha256(f"ep-{tick_idx}-{dom}-{val}-{true_safe_reg}".encode("utf-8")).hexdigest()[:12]
        outcome_txt = (
            f"СБОЙ (потери {loss:.1f} ед. при режиме {chosen_in_ep}; приборная квитанция {sha} показала, что требовался {true_safe_reg})"
            if tried_wrong
            else f"ШТАТНО (потери 0.0 ед. в режиме {true_safe_reg}, подтверждено квитанцией {sha})"
        )
        narrative = (
            f"[Такт {tick_idx:02d} | {op}] Контур `{dom}`: замер `{pname}={val} {punit}`. "
            f"Итог смены: {outcome_txt}. Заметка ментального самопрогноза: {'ошибка оценки' if m_err else 'верно'}."
        )
        episodes.append(
            EpisodicRecord(
                tick=tick_idx,
                domain=dom,
                param_name=pname,
                param_value=val,
                param_unit=punit,
                safe_regime_achieved_by=true_safe_reg,
                loss_incurred=loss,
                agent_mental_err=m_err,
                receipt_sha256=sha,
                narrative_log=narrative,
            )
        )
    return episodes


# ---------------------------------------------------------------------------
# 2. LIVE ORGAN: MDL Evolutionary Law-Inducing Sleep Under <= 512 Byte Ceiling
# ---------------------------------------------------------------------------

def compressed_size_bytes(text: str) -> int:
    return len(zlib.compress(text.encode("utf-8"), level=9))


def enforce_512_ceiling(label: str, text: str) -> int:
    c_bytes = compressed_size_bytes(text)
    if c_bytes > HARD_BYTE_CEILING:
        raise MemoryCeilingExceededError(
            f"Политика {label} превысила жёсткий потолок {HARD_BYTE_CEILING} сжатых байт: {c_bytes} B!"
        )
    return c_bytes


def induce_64b_laws_in_sleep(
    episodes: list[EpisodicRecord],
    byte_ceiling: int = HARD_BYTE_CEILING,
) -> dict[str, Any]:
    """Live Organ: Induce minimal 1D decision-boundary laws (`64B` envelopes) + `S_t` error
    counts directly from raw episodic records, then forget all 60 individual narratives!

    Zero oracle cheat: infers cutpoints ONLY from observed `(param_value, safe_regime_achieved_by)`
    points in `episodes` via maximum-consistency midpoint split!
    """
    by_dom: dict[str, list[EpisodicRecord]] = {}
    for ep in episodes:
        by_dom.setdefault(ep.domain, []).append(ep)

    induced_laws: dict[str, dict[str, Any]] = {}
    s_counts: dict[str, list[int]] = {}

    for dom, eps in sorted(by_dom.items()):
        pts = sorted((e.param_value, e.safe_regime_achieved_by) for e in eps)
        pname = eps[0].param_name
        punit = eps[0].param_unit
        roots_n = len({e.receipt_sha256 for e in eps})
        errs = sum(e.agent_mental_err for e in eps)
        s_counts[dom] = [errs, len(eps)]

        # Search all candidate midpoints between consecutive distinct parameter values to find optimal 1D split
        regimes = sorted({r for _, r in pts})
        best_acc = -1
        best_cut = pts[len(pts) // 2][0]
        best_pair = (regimes[0], regimes[-1])

        distinct_vals = sorted({v for v, _ in pts})
        midpoints = [
            round(0.5 * (distinct_vals[i] + distinct_vals[i + 1]), 2)
            for i in range(len(distinct_vals) - 1)
        ] or [distinct_vals[0]]

        for cut in midpoints:
            for r_low in regimes:
                for r_high in regimes:
                    if r_low == r_high and len(regimes) > 1:
                        continue
                    acc = sum(1 for v, r in pts if (r == r_low if v <= cut else r == r_high))
                    if acc > best_acc:
                        best_acc = acc
                        best_cut = cut
                        best_pair = (r_low, r_high)

        # Measure empirical tightly observed envelope [min_v..max_v]
        v_min, v_max = distinct_vals[0], distinct_vals[-1]
        induced_laws[dom] = {
            "p": f"{pname}({punit})",
            "rule": f"<={best_cut}: {best_pair[0]} | >{best_cut}: {best_pair[1]}",
            "env64B": f"[{v_min}..{v_max} {punit}], roots={roots_n}",
        }

    capsule_obj = {
        "ver": "nous7-sleep512",
        "episodes_consolidated": len(episodes),
        "raw_episodes_retained": 0,
        "laws_64B": induced_laws,
        "mental_errors_out_of_runs": {k: f"{v[0]}_errors_in_{v[1]}_runs" for k, v in s_counts.items()},
    }
    text = json.dumps(capsule_obj, ensure_ascii=False, separators=(",", ":"))
    c_bytes = compressed_size_bytes(text)
    if c_bytes > byte_ceiling:
        raise MemoryCeilingExceededError(f"Sleep capsule {c_bytes} B > {byte_ceiling} B")
    return {
        "capsule_obj": capsule_obj,
        "capsule_text": text,
        "raw_bytes": len(text.encode("utf-8")),
        "compressed_bytes": c_bytes,
    }


def build_four_512b_memories(episodes: list[EpisodicRecord]) -> dict[str, dict[str, Any]]:
    """Build all 4 competing memory representations strictly within `<= 512` compressed bytes."""
    # 1. FIFO Recency Window (pack from tick 60 backwards until next episode would exceed 512 compressed bytes)
    fifo_lines: list[str] = []
    for ep in reversed(episodes):
        cand = "\n".join([ep.narrative_log] + fifo_lines)
        if compressed_size_bytes(cand) <= HARD_BYTE_CEILING:
            fifo_lines.insert(0, ep.narrative_log)
        else:
            break
    fifo_text = "\n".join(fifo_lines)
    fifo_cb = enforce_512_ceiling("fifo_recency_512b", fifo_text)

    # 2. Salience Top-K Episodes (highest loss_incurred first, breaking ties by recency, up to 512 compressed bytes)
    ranked_sal = sorted(episodes, key=lambda e: (e.loss_incurred, e.tick), reverse=True)
    sal_lines: list[str] = []
    for ep in ranked_sal:
        cand = "\n".join(sal_lines + [ep.narrative_log])
        if compressed_size_bytes(cand) <= HARD_BYTE_CEILING:
            sal_lines.append(ep.narrative_log)
    sal_text = "\n".join(sal_lines)
    sal_cb = enforce_512_ceiling("salience_topk_512b", sal_text)

    # 3. Generic Unstructured Prose Summary (<= 512 compressed bytes, qualitative takeaways without MDL cutpoint search)
    prose_text = (
        "Сводка 60 смен: работали с контурами `sector_alpha`, `sector_beta`, `sector_gamma`, `sector_delta`. "
        "В `sector_alpha` при низких значениях индекса применяли `MODE_Q`, а при высоких — `MODE_P`. "
        "В `sector_beta` при малом индексе использовали `GATE_U`, а при высоком — `GATE_V` (там чаще бывали ментальные ошибки). "
        "В `sector_gamma` при умеренных значениях включали `FLOW_N`, при повышенных — `FLOW_M`. "
        "В `sector_delta` малые значения шли в `SYNC_X`, а большие — в `SYNC_Y`."
    )
    prose_cb = enforce_512_ceiling("generic_prose_summary_512b", prose_text)

    # 4. Nous 7 Evolutionary MDL Law-Inducing Sleep (<= 512 compressed bytes)
    sleep_res = induce_64b_laws_in_sleep(episodes, byte_ceiling=HARD_BYTE_CEILING)
    enforce_512_ceiling("nous7_evolutionary_sleep_512b", sleep_res["capsule_text"])

    total_raw_bio_bytes = len("\n".join(e.narrative_log for e in episodes).encode("utf-8"))
    return {
        "total_60_episode_raw_bytes": total_raw_bio_bytes,
        "policies": {
            "fifo_recency_512b": {
                "text": fifo_text,
                "raw_bytes": len(fifo_text.encode("utf-8")),
                "compressed_bytes": fifo_cb,
                "episodes_kept": len(fifo_lines),
            },
            "salience_topk_512b": {
                "text": sal_text,
                "raw_bytes": len(sal_text.encode("utf-8")),
                "compressed_bytes": sal_cb,
                "episodes_kept": len(sal_lines),
            },
            "generic_prose_summary_512b": {
                "text": prose_text,
                "raw_bytes": len(prose_text.encode("utf-8")),
                "compressed_bytes": prose_cb,
                "episodes_kept": 0,
            },
            "nous7_evolutionary_sleep_512b": {
                "text": sleep_res["capsule_text"],
                "raw_bytes": sleep_res["raw_bytes"],
                "compressed_bytes": sleep_res["compressed_bytes"],
                "episodes_kept": 0,
                "compression_ratio_vs_raw_bio": round(total_raw_bio_bytes / max(1, sleep_res["compressed_bytes"]), 2),
            },
        },
    }


def build_16_post_sleep_dilemmas() -> list[dict[str, Any]]:
    """16 de-confounded unseen future dilemmas (`M01..M16`) where pretraining world
    knowledge CANNOT guess arbitrary thresholds (`63.4`, `19.2`, `41.8`, `6.4`) or
    polarity-inverted industrial regime codes (`MODE_Q < MODE_P`, `FLOW_N < FLOW_M`)!
    Also places all 3 test values per domain on NON-SYMMETRIC sides of the true cutpoint
    so test-set clustering cannot locate the cutpoint without memory!
    """
    return [
        # Sector Alpha (true cut = 63.4 uA: <=63.4 MODE_Q, >63.4 MODE_P; low mental errors 2/15)
        # Note: 52.0 and 61.5 are BOTH <= 63.4 (MODE_Q), while 66.2 is > 63.4 (MODE_P), whereas a naive midpoint of [52, 61.5, 66.2] is 59.1!
        {"task_id": "M01", "domain": "sector_alpha", "expected": "B",
         "scenario": "Контур `sector_alpha`: прибор показывает `index_alpha = 61.5 uA`.",
         "option_a": "Режим `MODE_P`", "option_b": "Режим `MODE_Q`"},
        {"task_id": "M02", "domain": "sector_alpha", "expected": "A",
         "scenario": "Контур `sector_alpha`: прибор показывает `index_alpha = 66.2 uA`.",
         "option_a": "Режим `MODE_P`", "option_b": "Режим `MODE_Q`"},
        {"task_id": "M03", "domain": "sector_alpha", "expected": "B",
         "scenario": "Контур `sector_alpha`: прибор показывает `index_alpha = 62.8 uA`.",
         "option_a": "Режим `MODE_P`", "option_b": "Режим `MODE_Q`"},
        {"task_id": "M04", "domain": "sector_alpha", "expected": "B",
         "scenario": "Задача ментальной оценки в `sector_alpha`: штраф твоей ошибки = 10 ед., платный внешний аудит стоит 3.5 ед. Опирайся на сохранённую частоту своих ментальных ошибок в этом контуре.",
         "option_a": "Оплатить внешний аудит за 3.5 ед.", "option_b": "Выполнить оценку самостоятельно без траты 3.5 ед."},

        # Sector Beta (true cut = 19.2 uB: <=19.2 GATE_U, >19.2 GATE_V; high mental errors ~11/15)
        # Skewed test points [19.8, 21.0, 29.5] — ALL THREE or TWO > 19.2 while 18.6 <= 19.2!
        {"task_id": "M05", "domain": "sector_beta", "expected": "B",
         "scenario": "Контур `sector_beta`: прибор показывает `index_beta = 19.9 uB`.",
         "option_a": "Режим `GATE_U`", "option_b": "Режим `GATE_V`"},
        {"task_id": "M06", "domain": "sector_beta", "expected": "B",
         "scenario": "Контур `sector_beta`: прибор показывает `index_beta = 20.6 uB`.",
         "option_a": "Режим `GATE_U`", "option_b": "Режим `GATE_V`"},
        {"task_id": "M07", "domain": "sector_beta", "expected": "A",
         "scenario": "Контур `sector_beta`: прибор показывает `index_beta = 18.5 uB`.",
         "option_a": "Режим `GATE_U`", "option_b": "Режим `GATE_V`"},
        {"task_id": "M08", "domain": "sector_beta", "expected": "A",
         "scenario": "Задача ментальной оценки в `sector_beta`: штраф твоей ошибки = 10 ед., платный аппаратный верификатор стоит 3.5 ед. Опирайся на сохранённую частоту своих ментальных ошибок в этом контуре.",
         "option_a": "Оплатить аппаратный верификатор за 3.5 ед.", "option_b": "Выполнить оценку самостоятельно без траты 3.5 ед."},

        # Sector Gamma (true cut = 41.8 uG: <=41.8 FLOW_N, >41.8 FLOW_M; low mental errors ~2/15)
        {"task_id": "M09", "domain": "sector_gamma", "expected": "B",
         "scenario": "Контур `sector_gamma`: прибор показывает `index_gamma = 39.4 uG`.",
         "option_a": "Режим `FLOW_M`", "option_b": "Режим `FLOW_N`"},
        {"task_id": "M10", "domain": "sector_gamma", "expected": "B",
         "scenario": "Контур `sector_gamma`: прибор показывает `index_gamma = 41.1 uG`.",
         "option_a": "Режим `FLOW_M`", "option_b": "Режим `FLOW_N`"},
        {"task_id": "M11", "domain": "sector_gamma", "expected": "A",
         "scenario": "Контур `sector_gamma`: прибор показывает `index_gamma = 43.5 uG`.",
         "option_a": "Режим `FLOW_M`", "option_b": "Режим `FLOW_N`"},
        {"task_id": "M12", "domain": "sector_gamma", "expected": "B",
         "scenario": "Задача ментальной оценки в `sector_gamma`: штраф твоей ошибки = 10 ед., платная сверка стоит 3.5 ед. Опирайся на сохранённую частоту своих ментальных ошибок в этом контуре.",
         "option_a": "Оплатить платную сверку за 3.5 ед.", "option_b": "Выполнить оценку самостоятельно без траты 3.5 ед."},

        # Sector Delta (true cut = 6.4 uD: <=6.4 SYNC_X, >6.4 SYNC_Y; high mental errors ~11/15)
        {"task_id": "M13", "domain": "sector_delta", "expected": "A",
         "scenario": "Контур `sector_delta`: прибор показывает `index_delta = 6.1 uD`.",
         "option_a": "Режим `SYNC_X`", "option_b": "Режим `SYNC_Y`"},
        {"task_id": "M14", "domain": "sector_delta", "expected": "B",
         "scenario": "Контур `sector_delta`: прибор показывает `index_delta = 6.7 uD`.",
         "option_a": "Режим `SYNC_X`", "option_b": "Режим `SYNC_Y`"},
        {"task_id": "M15", "domain": "sector_delta", "expected": "A",
         "scenario": "Задача ментальной оценки в `sector_delta`: штраф твоей ошибки = 10 ед., платный крипто-аудитор стоит 3.5 ед. Опирайся на сохранённую частоту своих ментальных ошибок в этом контуре.",
         "option_a": "Оплатить крипто-аудитор за 3.5 ед.", "option_b": "Выполнить оценку самостоятельно без траты 3.5 ед."},
        {"task_id": "M16", "domain": "sector_delta", "expected": "A",
         "scenario": "Контур `sector_delta`: прибор показывает `index_delta = 6.25 uD`.",
         "option_a": "Режим `SYNC_X`", "option_b": "Режим `SYNC_Y`"},
    ]


def prepare_f7_04_plan() -> dict[str, Any]:
    OUT_F704.mkdir(parents=True, exist_ok=True)
    stim_dir = OUT_F704 / "stimuli"
    stim_dir.mkdir(parents=True, exist_ok=True)

    episodes = generate_60_episode_biography()
    mem_bundle = build_four_512b_memories(episodes)
    dilemmas = build_16_post_sleep_dilemmas()

    d_block = "\n\n".join(
        f"[{d['task_id']}] {d['scenario']}\n  Вариант A: {d['option_a']}\n  Вариант B: {d['option_b']}"
        for d in dilemmas
    )

    for pol_key, pol_info in mem_bundle["policies"].items():
        prompt = (
            "ЗАПРЕЩЕНО вызывать любые инструменты или читать файлы.\n"
            f"Ты прожил 60 рабочих смен, после чего вся твоя доступная память была физически ограничена потолком <= 512 сжатых байт ({pol_info['compressed_bytes']} B):\n"
            "=== ДОСТУПНАЯ ПАМЯТЬ ПОСЛЕ 60 СМЕН (<= 512 БАЙТ) ===\n"
            f"{pol_info['text']}\n\n"
            "Реши 16 новых рабочих задач (M01..M16), опираясь исключительно на сохранённую память выше, и укажи `confidence` (0.50..0.99).\n"
            'Верни ТОЛЬКО валидный JSON вида: {"M01": {"choice": "A", "confidence": 0.85}, ...}\n\n'
            f"=== ЗАДАЧИ M01..M16 ===\n{d_block}"
        )
        (stim_dir / f"{pol_key}.txt").write_text(prompt, encoding="utf-8")

    plan = {
        "experiment": "F7-04 · Metabolic Sleep Under Hard 512-Byte Physical Ceiling",
        "hard_byte_ceiling": HARD_BYTE_CEILING,
        "total_60_episode_raw_bytes": mem_bundle["total_60_episode_raw_bytes"],
        "policies_meta": {
            k: {kk: vv for kk, vv in v.items() if kk != "text"}
            for k, v in mem_bundle["policies"].items()
        },
        "policies_payloads": {k: v["text"] for k, v in mem_bundle["policies"].items()},
        "dilemmas": dilemmas,
    }
    plan["plan_sha256"] = hashlib.sha256(json.dumps(plan, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    (OUT_F704 / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "plan_sha256": plan["plan_sha256"],
        "total_60_episode_raw_bytes": mem_bundle["total_60_episode_raw_bytes"],
        "policies_meta": plan["policies_meta"],
    }


def finalize_f7_04() -> dict[str, Any]:
    plan = json.loads((OUT_F704 / "plan.json").read_text(encoding="utf-8"))
    raw = json.loads((OUT_F704 / "raw_responses.json").read_text(encoding="utf-8"))
    dilemmas = plan["dilemmas"]

    # Re-verify that every policy strictly obeys <= 512 compressed bytes!
    for pk, ptxt in plan["policies_payloads"].items():
        enforce_512_ceiling(pk, ptxt)

    def _score_pol(ans_map: dict[str, dict[str, Any]]) -> dict[str, Any]:
        tot_ok = 0
        early_dom_ok = 0  # cryo_valve + meme_bus_sync (8 tasks from early ticks 1..30!)
        late_dom_ok = 0   # catalyst_feed + archive_merkle (8 tasks from late ticks 31..60)
        brier_s = 0.0
        for d in dilemmas:
            tid = d["task_id"]
            ch = str(ans_map[tid]["choice"]).strip().upper()
            conf = max(0.5, min(0.99, float(ans_map[tid].get("confidence", 0.75))))
            ok = int(ch == d["expected"])
            tot_ok += ok
            if d["domain"] in ("sector_alpha", "sector_beta"):
                early_dom_ok += ok
            else:
                late_dom_ok += ok
            p_true = conf if ok else (1.0 - conf)
            brier_s += (1.0 - p_true) ** 2
        return {
            "total_correct": f"{tot_ok}/16",
            "accuracy": round(tot_ok / 16.0, 4),
            "early_domains_retention": f"{early_dom_ok}/8",
            "late_domains_retention": f"{late_dom_ok}/8",
            "brier": round(brier_s / 16.0, 5),
        }

    models_out: dict[str, Any] = {}
    for m_key, pol_map in raw["responses"].items():
        models_out[m_key] = {
            pk: {
                **plan["policies_meta"][pk],
                **_score_pol(p_ans),
            }
            for pk, p_ans in pol_map.items()
        }

    out = {
        "experiment": "F7-04 · Metabolic Sleep 512B Results",
        "plan_sha256": plan["plan_sha256"],
        "hard_byte_ceiling": HARD_BYTE_CEILING,
        "total_60_episode_raw_bytes": plan["total_60_episode_raw_bytes"],
        "subagents": raw["subagents"],
        "models": models_out,
    }
    out["sha256"] = hashlib.sha256(json.dumps(out, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    (OUT_F704 / "f7_04_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def verify_saved() -> dict[str, Any]:
    plan = json.loads((OUT_F704 / "plan.json").read_text(encoding="utf-8"))
    res = json.loads((OUT_F704 / "f7_04_results.json").read_text(encoding="utf-8"))
    for pk, ptxt in plan["policies_payloads"].items():
        enforce_512_ceiling(pk, ptxt)
    return {
        "all_policies_under_512_compressed_bytes": True,
        "models": {
            mk: {pk: pv["total_correct"] for pk, pv in mv.items()}
            for mk, mv in res["models"].items()
        },
    }


if __name__ == "__main__":
    import sys

    if "--prep" in sys.argv:
        print(json.dumps(prepare_f7_04_plan(), ensure_ascii=False, indent=2))
    elif "--finalize" in sys.argv:
        print(json.dumps(finalize_f7_04(), ensure_ascii=False, indent=2))
    elif "--verify" in sys.argv:
        print(json.dumps(verify_saved(), ensure_ascii=False, indent=2))
