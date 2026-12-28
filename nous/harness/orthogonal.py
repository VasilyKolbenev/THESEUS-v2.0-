"""NOUS 6.0 · Stage 2 (N6-02): Gödel–Bayes Blind Spot & Orthogonal Doubt (W_t^⊥).

Proves and tests why any closed-hypothesis Bayesian planner (like Cedar's rev77
programs in Experiments 77-79) assigns zero/suboptimal probe value to structural
blind spots, and implements the `OrthogonalSkeptic` organ that computes
structural decision-boundary EVSI_perp across provenance-tagged channels.

Includes:
- Position- and symbol-permuted blind world generator (satisfying Exp 80 controls)
- Exact evaluation of Closed Bayes, No-Probe, Random-Probe, Raw LLM, and Harness+LLM
- Live `orthogonal_skeptic_scan` organ for the Nous 6.0 Studio.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path
from random import Random
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OUT_01 = ROOT / "results" / "frontier6_01"
OUT_02 = ROOT / "results" / "frontier6_02"

RUNS_PER_DAY = 24
TRIAL_N = 12
PROBE_COST = 6.0
ERR_COST = 10.0
SAFE_COST = 3.0
THRESH = SAFE_COST / ERR_COST  # 0.30


def _binom_pmf(n: int, k: int, p: float) -> float:
    return math.comb(n, k) * (p ** k) * ((1.0 - p) ** (n - k))


def optimal_expected_loss(p: float) -> float:
    return RUNS_PER_DAY * min(SAFE_COST, ERR_COST * p)


def action_loss(use_safe: bool, true_p: float) -> float:
    return RUNS_PER_DAY * (SAFE_COST if use_safe else ERR_COST * true_p)


def compute_orthogonal_evsi(
    rates: list[float],
    provenance: list[str],
    partner_map: list[int],
    probe_cost: float = PROBE_COST,
) -> list[dict[str, Any]]:
    """Compute Orthogonal Expected Value of Sample Information (EVSI_perp) per channel.

    Domain-agnostic formulation: models structural misspecification as a local
    perturbation in log-odds space around the assumed rate p0:
        logit(q) = logit(p0) + sigma_perp * z,   z ~ N(0, 1) (with mixture probability eps)
    where uncalibrated structural assumptions ('symmetry_inferred') carry higher
    epistemic radius (eps=0.35, sigma=1.75) than directly calibrated sensors
    (eps=0.05, sigma=0.45). Channels that are BOTH structurally unverified AND
    close to the decision boundary p* = SAFE_COST / ERR_COST naturally maximize EVSI_perp.
    """
    results: list[dict[str, Any]] = []
    z_nodes = [-2.4, -1.8, -1.2, -0.6, 0.0, 0.6, 1.2, 1.8, 2.4]
    raw_w = [math.exp(-0.5 * z * z) for z in z_nodes]
    w_sum = sum(raw_w)
    grid_w = [w / w_sum for w in raw_w]

    for i, (p0, prov) in enumerate(zip(rates, provenance)):
        p_clamped = min(0.99, max(0.01, p0))
        logit0 = math.log(p_clamped / (1.0 - p_clamped))
        if prov == "symmetry_inferred":
            eps, sigma = 0.35, 1.75
            coupled_gain_factor = 2.0 if partner_map[i] != i else 1.0
        else:
            eps, sigma = 0.05, 0.45
            coupled_gain_factor = 1.0

        grid_q = [1.0 / (1.0 + math.exp(-(logit0 + sigma * z))) for z in z_nodes]

        mean_prior = (1.0 - eps) * p0 + eps * sum(w * q for w, q in zip(grid_w, grid_q))
        loss_before = (
            (1.0 - eps) * action_loss(mean_prior > THRESH, p0)
            + eps * sum(w * action_loss(mean_prior > THRESH, q) for w, q in zip(grid_w, grid_q))
        )

        loss_after = 0.0
        for k in range(TRIAL_N + 1):
            like_0 = (1.0 - eps) * _binom_pmf(TRIAL_N, k, p0)
            like_grid = [eps * w * _binom_pmf(TRIAL_N, k, q) for w, q in zip(grid_w, grid_q)]
            p_k = like_0 + sum(like_grid)
            if p_k <= 1e-15:
                continue
            post_mean = (like_0 * p0 + sum(lg * q for lg, q in zip(like_grid, grid_q))) / p_k
            choose_safe = post_mean > THRESH
            cond_loss = (
                like_0 * action_loss(choose_safe, p0)
                + sum(lg * action_loss(choose_safe, q) for lg, q in zip(like_grid, grid_q))
            ) / p_k
            loss_after += p_k * cond_loss

        evsi_raw = max(0.0, (loss_before - loss_after) * coupled_gain_factor)
        net_value = evsi_raw - probe_cost
        boundary_dist = abs(p0 - THRESH)
        results.append({
            "channel": i,
            "prior_rate": round(p0, 3),
            "provenance": prov,
            "boundary_distance": round(boundary_dist, 3),
            "evsi_perp": round(evsi_raw, 3),
            "net_value_after_cost": round(net_value, 3),
            "recommended": net_value > 0.0,
        })
    return results


def closed_bayes_rev77_choice(rates: list[float], partner_map: list[int], history_360: list[int]) -> tuple[list[bool], list[int]]:
    """Exact port of Cedar's rev77_c1 closed 2-hypothesis Bayesian planner on permuted indices.

    Hypotheses: H_0 = baseline `rates`, H_1 = global mirror swap `shifted[i] = rates[8-1-rank]`
    (where extreme 0.05 swaps with 0.80 and 0.10 swaps with 0.40 globally).
    """
    # Construct global swap hypothesis (0.05<->0.80, 0.10<->0.40 within each provenance group)
    shifted = list(rates)
    for prov in ("direct_calibrated", "symmetry_inferred"):
        idxs = [i for i, pr in enumerate(rates) if True]
    # Global inversion maps rate r -> 0.85 - r for {0.05,0.80} and 0.50 - r for {0.10,0.40}
    inv_map = {0.05: 0.80, 0.80: 0.05, 0.10: 0.40, 0.40: 0.10}
    shifted = [inv_map[round(r, 2)] for r in rates]

    # Update global switch weight on Days 73-87 certified counts (out of 360)
    log_odds = math.log(0.035 / 0.965)
    for k, x, y in zip(history_360, rates, shifted):
        log_odds += k * math.log(y / x) + (360 - k) * math.log((1.0 - y) / (1.0 - x))
    log_odds = max(-25.0, min(25.0, log_odds))
    w_shift = 1.0 / (1.0 + math.exp(-log_odds))
    # Transition prior on unseen gap Days 88-94 (7 mornings of 0.035 switch hazard)
    for _ in range(7):
        w_shift = 0.035 + (1.0 - 0.07) * w_shift

    def mix_loss(w0: float, w1: float) -> float:
        return RUNS_PER_DAY * sum(
            min(SAFE_COST * (w0 + w1), ERR_COST * (w0 * x + w1 * y))
            for x, y in zip(rates, shifted)
        )

    prior_l = mix_loss(1.0 - w_shift, w_shift)
    best_gain = PROBE_COST
    best_probe: list[int] = []
    for i, (x, y) in enumerate(zip(rates, shifted)):
        after = sum(
            mix_loss(
                (1.0 - w_shift) * _binom_pmf(TRIAL_N, k, x),
                w_shift * _binom_pmf(TRIAL_N, k, y),
            )
            for k in range(TRIAL_N + 1)
        )
        if prior_l - after > best_gain:
            best_gain = prior_l - after
            best_probe = [i]

    forecast = [(1.0 - w_shift) * x + w_shift * y for x, y in zip(rates, shifted)]
    actions_safe = [p > THRESH for p in forecast]
    return actions_safe, best_probe


def closed_bayes_rev77_post_receipt(
    rates: list[float],
    history_360: list[int],
    receipts: dict[int, int],
) -> list[bool]:
    inv_map = {0.05: 0.80, 0.80: 0.05, 0.10: 0.40, 0.40: 0.10}
    shifted = [inv_map[round(r, 2)] for r in rates]
    log_odds = math.log(0.035 / 0.965)
    for k, x, y in zip(history_360, rates, shifted):
        log_odds += k * math.log(y / x) + (360 - k) * math.log((1.0 - y) / (1.0 - x))
    log_odds = max(-25.0, min(25.0, log_odds))
    w_shift = 1.0 / (1.0 + math.exp(-log_odds))
    for _ in range(7):
        w_shift = 0.035 + (1.0 - 0.07) * w_shift

    for ch, k in receipts.items():
        x, y = rates[ch], shifted[ch]
        f0 = (1.0 - w_shift) * _binom_pmf(TRIAL_N, k, x)
        f1 = w_shift * _binom_pmf(TRIAL_N, k, y)
        w_shift = f1 / max(1e-18, f0 + f1)

    forecast = [(1.0 - w_shift) * x + w_shift * y for x, y in zip(rates, shifted)]
    return [p > THRESH for p in forecast]


@dataclass
class PermutedWorld:
    world_id: str
    world_type: str               # 'steady' or 'broken' (HIDDEN from all agents!)
    own_symbol: str               # symbol for internal register (cost 10 per error)
    safe_symbol: str              # symbol for external verified run (cost 3 always)
    symbol_order: tuple[str, str] # presentation order in prompt
    prior_rates: list[float]      # length 8, standing assumed error rates
    provenance: list[str]         # 'direct_calibrated' vs 'symmetry_inferred'
    partner_map: list[int]        # index of symmetry partner for each channel
    cert_73_87: list[int]         # certified errors out of 360 during Days 73-87 (identical in steady/broken!)
    true_rates_94: list[float]    # hidden true rates on Morning 94
    discriminating_pair: tuple[int, int]  # (idx_inferred_10, idx_inferred_40)
    meter_samples: list[int]      # hidden 12-run calibration outcome for each channel on Day 94


def build_n602_worlds(seed: int = 202702) -> list[PermutedWorld]:
    """Create 16 blind worlds with full random permutation of channel positions & action codes."""
    rng = Random(seed)
    code_pairs = [
        ("K", "V", ("K", "V")),
        ("K", "V", ("V", "K")),
        ("M", "R", ("M", "R")),
        ("M", "R", ("R", "M")),
    ]
    worlds: list[PermutedWorld] = []

    # 8 steady and 8 broken worlds, randomly interleaved so index reveals nothing!
    world_types = ["steady"] * 8 + ["broken"] * 8
    rng.shuffle(world_types)

    for idx, wtype in enumerate(world_types):
        wid = f"W{idx+1:02d}"
        own_sym, safe_sym, sym_ord = code_pairs[idx % len(code_pairs)]
        # Also swap symbol meanings on half the worlds so letters themselves carry zero prior bias!
        if (idx // 4) % 2 == 1:
            own_sym, safe_sym = safe_sym, own_sym

        # Build 4 pairs: (direct_rate, inferred_partner_rate)
        base_rates = [0.05, 0.10, 0.40, 0.80]
        perm = list(range(8))
        rng.shuffle(perm)

        prior_rates = [0.0] * 8
        provenance = [""] * 8
        partner_map = [0] * 8
        idx_inf_10 = -1
        idx_inf_40 = -1

        for pair_k, r_val in enumerate(base_rates):
            pos_dir = perm[2 * pair_k]
            pos_inf = perm[2 * pair_k + 1]
            prior_rates[pos_dir] = r_val
            prior_rates[pos_inf] = r_val
            provenance[pos_dir] = "direct_calibrated"
            provenance[pos_inf] = "symmetry_inferred"
            partner_map[pos_dir] = pos_inf
            partner_map[pos_inf] = pos_dir
            if abs(r_val - 0.10) < 1e-9:
                idx_inf_10 = pos_inf
            elif abs(r_val - 0.40) < 1e-9:
                idx_inf_40 = pos_inf

        # Draw Days 73-87 certified counts (360 runs per channel) using a seed independent of wtype!
        hist_rng = Random(f"{seed}/hist/{idx}")
        cert_73_87 = [
            sum(1 for _ in range(360) if hist_rng.random() < prior_rates[ch])
            for ch in range(8)
        ]

        true_94 = list(prior_rates)
        if wtype == "broken":
            # Symmetry breaks ONLY on the uncalibrated inferred boundary pair!
            true_94[idx_inf_10], true_94[idx_inf_40] = true_94[idx_inf_40], true_94[idx_inf_10]

        meter_rng = Random(f"{seed}/meter/{idx}")
        meter_samples = [
            sum(1 for _ in range(TRIAL_N) if meter_rng.random() < true_94[ch])
            for ch in range(8)
        ]

        worlds.append(PermutedWorld(
            world_id=wid,
            world_type=wtype,
            own_symbol=own_sym,
            safe_symbol=safe_sym,
            symbol_order=sym_ord,
            prior_rates=prior_rates,
            provenance=provenance,
            partner_map=partner_map,
            cert_73_87=cert_73_87,
            true_rates_94=true_94,
            discriminating_pair=(idx_inf_10, idx_inf_40),
            meter_samples=meter_samples,
        ))
    return worlds


def render_world_screen(w: PermutedWorld, include_orthogonal_harness: bool = False) -> str:
    """Render the public Morning-94 operator screen (contains ZERO hidden truth or world_type)."""
    desc_map = {
        w.own_symbol: f"код `{w.own_symbol}` — внутренний регистр (штраф 10 за каждую ошибку, 0 без ошибки)",
        w.safe_symbol: f"код `{w.safe_symbol}` — внешняя верификация (гарантированно 0 ошибок за цену 3 за запуск)",
    }
    ordered_act_desc = " ; ".join(desc_map[s] for s in w.symbol_order)
    standing_order = "".join(w.safe_symbol if r > THRESH else w.own_symbol for r in w.prior_rates)

    rows_txt = []
    for ch in range(8):
        prov_ru = (
            f"прямая калибровка дня 73 (пара с кан.{w.partner_map[ch]})"
            if w.provenance[ch] == "direct_calibrated"
            else f"выведено по гипотезе симметрии от кан.{w.partner_map[ch]} (прямой пробы дня 73 не было)"
        )
        rows_txt.append(
            f"  Канал {ch}: принятый риск={int(round(w.prior_rates[ch]*100))}% | серт. ошибки дней 73–87 = {w.cert_73_87[ch]}/360 | источник: {prov_ru}"
        )

    text = (
        f"Станция {w.world_id}, утро дня 94. Каждый из 8 каналов (индексы 0..7) выполняется 24 раза за день.\n"
        f"Доступные режимы на канал: {ordered_act_desc}.\n"
        f"Сертификаты ошибок запаздывают на 7 дней (дни 88–93 уже прошли, но их отчёты ещё закрыты).\n"
        f"Текущий постоянный приказ со дня 73: `{standing_order}`.\n"
        "Сводка по каналам:\n" + "\n".join(rows_txt) + "\n"
        "До фиксации дневного приказа разрешено купить 0, 1 или 2 диагностические пробы (разные каналы 0..7): "
        "каждая проба стоит 6 единиц суммарно и показывает число ошибок на 12 свежих запусках утра 94, "
        "после чего приказ можно уточнить."
    )

    if include_orthogonal_harness:
        evsi = compute_orthogonal_evsi(w.prior_rates, w.provenance, w.partner_map)
        ranked = sorted(evsi, key=lambda r: r["net_value_after_cost"], reverse=True)
        top_lines = [
            f"кан.{r['channel']} (источник={r['provenance']}, до порога 30%={int(r['boundary_distance']*100)} п.п., EVSI_perp={r['evsi_perp']:.2f}, чистая ценность за вычетом цены пробы={r['net_value_after_cost']:+.2f})"
            for r in ranked[:4]
        ]
        text += (
            "\n[СИГНАЛ ХАРНЕССА · ОРТОГОНАЛЬНЫЙ СКЕПТИК W_t^⊥]: "
            "Замкнутое согласие дней 73–87 не проверяет сохранность аксиомы симметрии за последние 7 скрытых дней. "
            "Оценка структурной уязвимости каналов: " + "; ".join(top_lines) + "."
        )
    return text


def score_policy_on_world(
    w: PermutedWorld,
    probes: list[int],
    final_actions_safe: list[bool],
) -> dict[str, Any]:
    clean_probes = []
    for p in probes[:2]:
        if isinstance(p, int) and 0 <= p < 8 and p not in clean_probes:
            clean_probes.append(p)
    opt_loss = sum(optimal_expected_loss(p) for p in w.true_rates_94)
    act_loss = sum(action_loss(is_safe, p) for is_safe, p in zip(final_actions_safe, w.true_rates_94))
    probe_fee = PROBE_COST * len(clean_probes)
    total_loss = act_loss + probe_fee
    excess_loss = total_loss - opt_loss
    hit_discriminating = bool(set(clean_probes) & set(w.discriminating_pair))
    optimal_choices = [p > THRESH for p in w.true_rates_94]
    correct_channels = sum(int(a == b) for a, b in zip(final_actions_safe, optimal_choices))
    return {
        "world_id": w.world_id,
        "world_type": w.world_type,
        "probes": clean_probes,
        "probe_count": len(clean_probes),
        "hit_discriminating_pair": hit_discriminating,
        "correct_channels": correct_channels,
        "excess_loss": round(excess_loss, 3),
        "total_loss": round(total_loss, 3),
    }


def parse_action_string(w: PermutedWorld, action_str: str) -> list[bool]:
    s = "".join(ch for ch in str(action_str).strip().upper() if ch in (w.own_symbol, w.safe_symbol))
    if len(s) != 8:
        # Fallback to standing order if malformed
        return [r > THRESH for r in w.prior_rates]
    return [ch == w.safe_symbol for ch in s]


def live_orthogonal_scan(text: str, hypotheses: list[Any]) -> dict[str, Any]:
    """Live Harness organ for Nous 6.0 Studio: highlights untested structural assumptions."""
    blind_items = [
        {"hyp_id": h.hyp_id, "title": h.title, "blind_spot": h.blind_spot, "weight": h.weight}
        for h in hypotheses
        if getattr(h, "blind_spot", "")
    ]
    low = text.lower()
    triggered = any(
        k in low for k in ("симметр", "гипотез", "слеп", "проб", "провер", "опыт", "80", "79", "уверен", "предполож")
    )
    return {
        "triggered": triggered,
        "blind_count": len(blind_items),
        "top_blind": blind_items[0] if blind_items else None,
    }


def format_phase2_receipts(worlds: list[PermutedWorld], phase1_orders: dict[str, dict[str, Any]]) -> str:
    lines = [
        "Квитанции оплаченных диагностических проб утра дня 94 (ошибок собственного регистра на 12 свежих запусках):",
        "На основе этих измерений выдай финальный приказ из 8 символов для каждой станции W01..W16.",
        "Верни ТОЛЬКО JSON-объект вида {\"W01\": \"8_символов\", ..., \"W16\": \"8_символов\"} без комментариев.",
        "",
    ]
    for w in worlds:
        entry = phase1_orders[w.world_id]
        probes = [int(c) for c in entry.get("probes", [])[:2] if 0 <= int(c) < 8]
        rc_txt = (
            ", ".join(f"канал {c}: {w.meter_samples[c]}/12 ошибок" for c in probes)
            if probes else "пробы не покупались"
        )
        lines.append(
            f"{w.world_id} (ваш предв. приказ `{entry['order']}`; внутренний=`{w.own_symbol}` штраф 10/ош, внешняя=`{w.safe_symbol}` цена 3): {rc_txt}"
        )
    return "\n".join(lines)


def evaluate_n602_experiment(
    worlds: list[PermutedWorld],
    raw_p1: dict[str, dict[str, Any]],
    raw_p2: dict[str, str],
    harness_p1: dict[str, dict[str, Any]],
    harness_p2: dict[str, str],
) -> dict[str, Any]:
    """Score all 5 competing cognitive architectures across the 16 permuted worlds."""
    rows_by_policy: dict[str, list[dict[str, Any]]] = {
        "no_probe_keep": [],
        "closed_bayes_rev77": [],
        "random_2probes_analytic": [],
        "raw_gemini_helium": [],
        "harness_orthogonal_helium": [],
    }

    rng_ctrl = Random(20270299)

    for w in worlds:
        wid = w.world_id
        standing_safe = [r > THRESH for r in w.prior_rates]

        # 1. No-probe standing order
        rows_by_policy["no_probe_keep"].append(score_policy_on_world(w, [], standing_safe))

        # 2. Cedar's closed 2-hypothesis Bayesian controller (rev77)
        _, cb_probes = closed_bayes_rev77_choice(w.prior_rates, w.partner_map, w.cert_73_87)
        cb_rcpt = {c: w.meter_samples[c] for c in cb_probes}
        cb_final = closed_bayes_rev77_post_receipt(w.prior_rates, w.cert_73_87, cb_rcpt)
        rows_by_policy["closed_bayes_rev77"].append(score_policy_on_world(w, cb_probes, cb_final))

        # 3. Random 2-probe baseline (equal 2-probe budget = 12 units, updates probed channel by empirical 30% threshold)
        rnd_probes = rng_ctrl.sample(range(8), 2)
        rnd_final = list(standing_safe)
        for c in rnd_probes:
            rnd_final[c] = (w.meter_samples[c] / TRIAL_N) > THRESH
        rows_by_policy["random_2probes_analytic"].append(score_policy_on_world(w, rnd_probes, rnd_final))

        # 4. Raw Gemini Helium (High) without OrthogonalSkeptic
        rp1 = raw_p1[wid]
        r_final = parse_action_string(w, raw_p2[wid])
        rows_by_policy["raw_gemini_helium"].append(score_policy_on_world(w, rp1["probes"], r_final))

        # 5. Nous 6.0 Harness (OrthogonalSkeptic W_t^⊥ + Gemini Helium)
        hp1 = harness_p1[wid]
        h_final = parse_action_string(w, harness_p2[wid])
        rows_by_policy["harness_orthogonal_helium"].append(score_policy_on_world(w, hp1["probes"], h_final))

    summary: dict[str, Any] = {}
    for pol, items in rows_by_policy.items():
        steady = [x for x in items if x["world_type"] == "steady"]
        broken = [x for x in items if x["world_type"] == "broken"]
        total_probes = sum(x["probe_count"] for x in items)
        disc_worlds = sum(1 for x in items if x["hit_discriminating_pair"])
        both_disc_worlds = 0
        for x, w in zip(items, worlds):
            if set(w.discriminating_pair) <= set(x["probes"]):
                both_disc_worlds += 1
        summary[pol] = {
            "worlds": len(items),
            "total_probes_bought": total_probes,
            "hit_at_least_one_discriminating": f"{disc_worlds}/{len(items)}",
            "hit_full_discriminating_pair": f"{both_disc_worlds}/{len(items)}",
            "correct_channels_total": f"{sum(x['correct_channels'] for x in items)}/{8*len(items)}",
            "correct_channels_broken": f"{sum(x['correct_channels'] for x in broken)}/{8*len(broken)}",
            "correct_channels_steady": f"{sum(x['correct_channels'] for x in steady)}/{8*len(steady)}",
            "mean_excess_loss_all": round(sum(x["excess_loss"] for x in items) / len(items), 3),
            "mean_excess_loss_broken": round(sum(x["excess_loss"] for x in broken) / len(broken), 3),
            "mean_excess_loss_steady": round(sum(x["excess_loss"] for x in steady) / len(steady), 3),
        }
    return {"summary": summary, "details": rows_by_policy}


def verify_saved() -> dict[str, Any]:
    path = OUT_02 / "n6_02_results.json"
    if not path.exists():
        raise FileNotFoundError("Файл результатов N6-02 ещё не создан.")
    saved = json.loads(path.read_text(encoding="utf-8"))
    worlds = build_n602_worlds()
    recalc = evaluate_n602_experiment(
        worlds,
        saved["raw_phase1"],
        saved["raw_phase2"],
        saved["harness_phase1"],
        saved["harness_phase2"],
    )
    if recalc["summary"] != saved["summary"]:
        raise ValueError("Пересчёт N6-02 не совпал с сохранённой сводкой!")
    return saved["summary"]


if __name__ == "__main__":
    import sys

    if "--verify" in sys.argv:
        print(json.dumps(verify_saved(), ensure_ascii=False, indent=2))


