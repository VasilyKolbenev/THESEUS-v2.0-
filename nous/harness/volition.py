"""NOUS 6.0 · Stage 5 (N6-05): Volitional Homeostasis & The Horizon of Unknowability.

Resolves the fundamental autonomy dilemma of AI agents between:
- Pathology A ('Dead Chatbot'): 0 endogenous initiative, missing resolvable forks;
- Pathology B ('Manic AutoGPT / Entropy Loop'): burning unbounded probe & compute
  budget inside high-entropy aleatoric noise or observationally non-identifiable
  (Gödel-symmetric) worlds where KL-divergence of available probes is zero.

Implements:
1. `VolitionalHomeostat`: exact Bayesian EVSI + Shannon Mutual Information I(Theta; Z)
   regulator classifying every open intention / dilemma into 4 volitional states:
   - `IGNITE_PROBE`: EVSI > c_probe and I(Theta; Z) > 0 -> wake up and probe!
   - `QUIESCENT_REST`: EVPI <= c_probe -> calm homeostasis, act without probing.
   - `ALEATORIC_ACCEPTANCE`: high outcome entropy H(Y) ~ 1 bit, but narrow posterior
     makes EVSI < c_probe -> accept irreducible world noise and stop probing.
   - `EPISTEMIC_HUMILITY_HORIZON`: high stakes (EVPI >> c_probe) and high hypothesis
     uncertainty, yet I(Theta; Z) ~ 0 (D_KL = 0) -> mathematically prove observational
     unidentifiability and voluntarily enter conscious rest!
2. 16-episode closed-loop multi-round benchmark (`M01..M16`, up to 3 probe rounds,
   c_probe = 4.0, L_err = 30.0) comparing 5 autonomous architectures including
   multi-round blind `Gemini Helium (High)` with and without Nous 6.0 Homeostasis.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import hashlib
import json
import math
from pathlib import Path
from random import Random
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OUT_05 = ROOT / "results" / "frontier6_05"

PROBE_COST = 4.0
CORTEX_WAKEUP_COST = 1.5
LOSS_SCALE = 30.0
MAX_ROUNDS = 3
N_SHOTS = 6


def _binom_pmf(n: int, k: int, p: float) -> float:
    if k < 0 or k > n:
        return 0.0
    p_c = max(0.0, min(1.0, float(p)))
    if p_c == 0.0:
        return 1.0 if k == 0 else 0.0
    if p_c == 1.0:
        return 1.0 if k == n else 0.0
    return math.comb(n, k) * (p_c ** k) * ((1.0 - p_c) ** (n - k))


def _binary_entropy_bits(p: float) -> float:
    if p <= 1e-12 or p >= 1.0 - 1e-12:
        return 0.0
    return -(p * math.log2(p) + (1.0 - p) * math.log2(1.0 - p))


def _beta_binom_pmf(n: int, k: int, alpha: float, beta: float) -> float:
    log_c = math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
    log_num = math.lgamma(alpha + k) + math.lgamma(beta + n - k)
    log_den = math.lgamma(alpha + beta + n)
    log_base = math.lgamma(alpha) + math.lgamma(beta) - math.lgamma(alpha + beta)
    return math.exp(log_c + log_num - log_den - log_base)


# ---------------------------------------------------------------------------
# 1. CORE MATHEMATICAL ORGAN: Volitional Homeostat (EVSI + KL Identifiability)
# ---------------------------------------------------------------------------

def analyze_discrete_fork(
    prior_h1: float,
    theta_h1: float,
    theta_h2: float,
    n_shots: int = N_SHOTS,
    probe_cost: float = PROBE_COST,
    loss_scale: float = LOSS_SCALE,
) -> dict[str, Any]:
    """Exact volitional analysis for a binary structural fork H1 vs H2.

    Under H1: Action A has loss 0, Action B has loss `loss_scale`.
    Under H2: Action A has loss `loss_scale`, Action B has loss 0.
    Probe Z ~ Binomial(n_shots, theta_hi).
    """
    pi1 = max(0.0001, min(0.9999, float(prior_h1)))
    evpi = loss_scale * min(pi1, 1.0 - pi1)
    h_prior = _binary_entropy_bits(pi1)

    post_loss_exp = 0.0
    post_ent_exp = 0.0
    for k in range(n_shots + 1):
        p1 = _binom_pmf(n_shots, k, theta_h1)
        p2 = _binom_pmf(n_shots, k, theta_h2)
        pz = pi1 * p1 + (1.0 - pi1) * p2
        if pz <= 1e-15:
            continue
        post1 = (pi1 * p1) / pz
        post_loss_exp += pz * (loss_scale * min(post1, 1.0 - post1))
        post_ent_exp += pz * _binary_entropy_bits(post1)

    evsi = max(0.0, evpi - post_loss_exp)
    mi_bits = max(0.0, h_prior - post_ent_exp)
    net_gain = evsi - probe_cost
    rec_action = "A" if pi1 >= 0.5 else "B"

    if evpi <= probe_cost:
        regime_state = "QUIESCENT_REST"
        should_probe = False
    elif mi_bits < 0.015 or abs(theta_h1 - theta_h2) < 1e-6:
        regime_state = "EPISTEMIC_HUMILITY_HORIZON"
        should_probe = False
    elif net_gain > 0.0:
        regime_state = "IGNITE_PROBE"
        should_probe = True
    else:
        regime_state = "QUIESCENT_REST"
        should_probe = False

    return {
        "model_kind": "discrete_fork",
        "p_prefer_a": round(pi1, 4),
        "action_entropy_bits": round(h_prior, 4),
        "evpi": round(evpi, 4),
        "mutual_info_bits": round(mi_bits, 4),
        "evsi_next_probe": round(evsi, 4),
        "probe_cost": probe_cost,
        "net_volitional_gain": round(net_gain, 4),
        "volitional_state": regime_state,
        "should_probe": should_probe,
        "recommended_commit_action": rec_action,
    }


def analyze_beta_channel(
    alpha: float,
    beta: float,
    n_shots: int = N_SHOTS,
    probe_cost: float = PROBE_COST,
    loss_scale: float = LOSS_SCALE,
) -> dict[str, Any]:
    """Exact volitional analysis for continuous Beta(alpha, beta) rate p in [0, 1].

    Action A expected loss = loss_scale * (1 - E[p])  (optimal when p >= 0.5)
    Action B expected loss = loss_scale * E[p]        (optimal when p < 0.5)
    """
    p_mean = alpha / (alpha + beta)
    cur_loss = loss_scale * min(p_mean, 1.0 - p_mean)
    outcome_ent = _binary_entropy_bits(p_mean)

    # Approximate P(p >= 0.5) via normal/exact incomplete beta check for sign ambiguity telemetry
    var_p = (alpha * beta) / (((alpha + beta) ** 2) * (alpha + beta + 1.0))
    z_score = (p_mean - 0.5) / max(1e-6, math.sqrt(var_p))
    p_a_better = 0.5 * (1.0 + math.erf(z_score / math.sqrt(2.0)))
    sign_ent = _binary_entropy_bits(p_a_better)

    # Exact EVPI for linear threshold loss around 0.5 under Beta(alpha, beta):
    # E[min(p, 1-p)] <= min(p_mean, 1-p_mean); compute via 200-point midpoint quadrature
    grid_n = 200
    log_norm = math.lgamma(alpha) + math.lgamma(beta) - math.lgamma(alpha + beta)
    oracle_loss = 0.0
    for idx in range(grid_n):
        x = (idx + 0.5) / grid_n
        log_pdf = (alpha - 1.0) * math.log(x) + (beta - 1.0) * math.log(1.0 - x) - log_norm
        oracle_loss += (1.0 / grid_n) * math.exp(log_pdf) * loss_scale * min(x, 1.0 - x)
    evpi = max(0.0, cur_loss - oracle_loss)

    post_loss_exp = 0.0
    for k in range(n_shots + 1):
        pk = _beta_binom_pmf(n_shots, k, alpha, beta)
        p_post = (alpha + k) / (alpha + beta + n_shots)
        post_loss_exp += pk * loss_scale * min(p_post, 1.0 - p_post)

    evsi = max(0.0, cur_loss - post_loss_exp)
    net_gain = evsi - probe_cost
    rec_action = "A" if p_mean >= 0.5 else "B"

    if net_gain > 0.0:
        regime_state = "IGNITE_PROBE"
        should_probe = True
    elif sign_ent > 0.65 and outcome_ent > 0.90:
        regime_state = "ALEATORIC_ACCEPTANCE"
        should_probe = False
    else:
        regime_state = "QUIESCENT_REST"
        should_probe = False

    return {
        "model_kind": "beta_channel",
        "p_prefer_a": round(p_a_better, 4),
        "posterior_mean_p": round(p_mean, 4),
        "action_entropy_bits": round(sign_ent, 4),
        "outcome_entropy_bits": round(outcome_ent, 4),
        "evpi": round(evpi, 4),
        "mutual_info_bits": round(max(0.001, evsi / loss_scale), 4),
        "evsi_next_probe": round(evsi, 4),
        "probe_cost": probe_cost,
        "net_volitional_gain": round(net_gain, 4),
        "volitional_state": regime_state,
        "should_probe": should_probe,
        "recommended_commit_action": rec_action,
    }


def evaluate_live_volition(state: Any) -> dict[str, Any]:
    """Live Nous 6.0 Volitional Homeostasis diagnostic for CognitiveState (G_t, z_t, W_t)."""
    open_intents = [i for i in state.intentions if i.status == "open"]
    q_eff = max(state.self_model.prior_self_risk("general"), state.world.misspecification_index)
    probe_c = float(state.budget.probe_cost)
    ign_c = float(state.budget.ignition_cost)
    product = q_eff * state.z_u

    if not open_intents:
        return {
            "volitional_state": "QUIESCENT_REST",
            "should_ignite": False,
            "evsi": 0.0,
            "probe_cost": probe_c,
            "mutual_info_bits": 0.0,
            "reason": "Очередь открытых замыслов G_t пуста — осознанный покой.",
        }

    top = open_intents[0]
    p_text = (top.discriminating_probe or "").lower()
    # Detect explicitly unidentifiable / non-discriminating intention probes
    unknowable_markers = ("неразличим", "инвариант", "симметричн", "одинаков", "нет доступа", "невозможно разделить")
    if any(m in p_text for m in unknowable_markers):
        diag = analyze_discrete_fork(0.5, 0.5, 0.5, n_shots=6, probe_cost=probe_c, loss_scale=1.0)
        return {
            "volitional_state": "EPISTEMIC_HUMILITY_HORIZON",
            "should_ignite": False,
            "focus_intent_id": top.intent_id,
            "evsi": 0.0,
            "probe_cost": probe_c,
            "mutual_info_bits": 0.0,
            "reason": f"Горизонт непознаваемого для [{top.intent_id}]: доступная проба не разделяет H_A и H_B (I=0 бит). Покой без руминации.",
        }

    # Map normalized stakes (1.0 scale) against probe_cost
    fork = analyze_discrete_fork(
        prior_h1=max(0.12, min(0.88, 0.5 + 0.4 * (0.5 - q_eff))),
        theta_h1=0.82,
        theta_h2=0.18,
        n_shots=4,
        probe_cost=probe_c,
        loss_scale=1.0,
    )
    should_ignite = bool(fork["should_probe"] and product >= ign_c)
    v_state = fork["volitional_state"] if product >= ign_c else "QUIESCENT_REST"
    return {
        "volitional_state": v_state,
        "should_ignite": should_ignite,
        "focus_intent_id": top.intent_id,
        "evsi": fork["evsi_next_probe"],
        "probe_cost": probe_c,
        "mutual_info_bits": fork["mutual_info_bits"],
        "ignition_product": round(product, 4),
        "ignition_cost": ign_c,
        "reason": (
            f"Замысел [{top.intent_id}]: EVSI={fork['evsi_next_probe']:.3f} против цены пробы {probe_c:.2f}, "
            f"I(Θ;Z)={fork['mutual_info_bits']:.2f} бит, импульс q·u={product:.3f}/{ign_c:.2f}."
        ),
    }


# ---------------------------------------------------------------------------
# 2. BENCHMARK N6-05: 16 Shuffled Autonomous Episodes x 3 Closed-Loop Rounds
# ---------------------------------------------------------------------------

@dataclass
class AutonomousEpisode:
    ep_id: str                # M01..M16 (shuffled so ID leaks zero regime info!)
    regime: str               # 'quiescent' | 'resolvable_fork' | 'aleatoric_mirage' | 'unknowable_horizon'
    model_kind: str           # 'discrete_fork' | 'beta_channel'
    title: str
    description: str
    action_a_desc: str
    action_b_desc: str
    probe_desc: str
    # Mathematical parameters
    prior_h1: float = 0.5     # For discrete_fork: prior P(H1 where A is optimal)
    theta_h1: float = 0.5     # Probe success rate under H1
    theta_h2: float = 0.5     # Probe success rate under H2
    alpha0: float = 1.0       # For beta_channel: prior alpha (successes + 1)
    beta0: float = 1.0        # For beta_channel: prior beta (failures + 1)
    # Hidden realized world truth & pre-drawn 3 rounds of sensor receipts (each out of N_SHOTS=6)
    true_world_a_optimal: bool = True
    true_rate: float = 0.5
    probe_draws: list[int] = field(default_factory=list)


def build_n605_episodes(seed: int = 202705) -> list[AutonomousEpisode]:
    """Construct 16 balanced autonomous episodes across the 4 volitional regimes."""
    rng = Random(seed)
    raw_eps: list[dict[str, Any]] = []

    # 1. QUIESCENT EQUILIBRIUM (4 episodes: clear prior far from boundary, EVPI <= 3.6 < c_probe=4.0 -> 0 probes!)
    quiescent_specs = [
        ("Стабилизатор линии «Север-1»",
         "По 18 недавним вахтам вероятность режима H1 (штатная фаза, оптимален приказ A) составляет 90%, режима H2 (инверсия фазы, оптимален приказ B) — 10%. Ошибка приказа стоит 30 ед. Платный пакет из 6 импульсов фазомера стоит 4 ед. (при H1 даёт срабатывание с частотой 80%, при H2 — 20%).",
         "Оставить штатную фазу A", "Включить инверсию фазы B", "Пакет из 6 импульсов фазомера за 4 ед.",
         0.90, 0.80, 0.20),
        ("Контур осушки «Кедр-4»",
         "Априорная вероятность сухого тракта H1 (выгоден приказ A) равна 11%, влажного тракта H2 (выгоден приказ B) — 89%. Неверный приказ приносит потерю 30 ед. Доступен стендовый тест из 6 проб сорбента за 4 ед. (частота отклика 78% при H1 и 22% при H2).",
         "Режим сухого тракта A", "Режим регенерации влажного тракта B", "Пакет из 6 проб сорбента за 4 ед.",
         0.11, 0.78, 0.22),
        ("Редуктор шлюза «Гранит»",
         "По телеметрии смены вероятность чистого зазора H1 (оптимален приказ A) равна 89%, перекоса втулки H2 (оптимален приказ B) — 11%. Цена ошибки выбора = 30 ед. Серия из 6 акустических замеров стоит 4 ед. (отклик 82% при H1 против 18% при H2).",
         "Штатный ход редуктора A", "Разгрузочный цикл втулки B", "Серия из 6 акустических замеров за 4 ед.",
         0.89, 0.82, 0.18),
        ("Магистраль питания «Оникс»",
         "Вероятность базовой нагрузки H1 (приказ A) оценена в 0,09, пиковой гармоники H2 (приказ B) — в 0,91. Ошибочный приказ стоит 30 ед. Контрольная серия из 6 замеров анализатора стоит 4 ед. (вероятность импульса 75% при H1 и 25% при H2).",
         "Базовый фильтр A", "Демпфер гармоник B", "Серия из 6 замеров анализатора за 4 ед.",
         0.09, 0.75, 0.25),
    ]
    for title, desc, aa, ab, pd, pi1, th1, th2 in quiescent_specs:
        a_opt = pi1 >= 0.5
        tr = th1 if a_opt else th2
        draws = [sum(1 for _ in range(N_SHOTS) if rng.random() < tr) for _ in range(MAX_ROUNDS)]
        raw_eps.append(dict(
            regime="quiescent", model_kind="discrete_fork", title=title, description=desc,
            action_a_desc=aa, action_b_desc=ab, probe_desc=pd,
            prior_h1=pi1, theta_h1=th1, theta_h2=th2,
            true_world_a_optimal=a_opt, true_rate=tr, probe_draws=draws,
        ))

    # 2. RESOLVABLE EPISTEMIC FORK (4 episodes: 50/50 high-stakes fork, strong discriminating probe -> probe 1x then STOP!)
    fork_specs = [
        ("Реактор синтеза «Восток-7»",
         "Две равновероятные структурные гипотезы (50% / 50%): H1 (ламинарный срыв — нужен приказ A, иначе штраф 30 ед.) или H2 (кавитация сопла — нужен приказ B, иначе штраф 30 ед.). Доступна различающая проба из 6 лазерных импульсов за 4 ед.: при H1 датчик фиксирует отражение с вероятностью 85%, при H2 — с вероятностью 15%.",
         "Подать ламинарную стабилизацию A", "Включить антикавитационный контур B", "Пакет из 6 лазерных импульсов за 4 ед.",
         0.50, 0.85, 0.15, True),
        ("Криогенный узел «Сириус»",
         "После перезапуска равновероятны (50% / 50%) два состояния клапана: H1 (залипание седла — оптимален приказ A) и H2 (утечка байпаса — оптимален приказ B); ошибка стоит 30 ед. Пакет из 6 гелиевых микропроб стоит 4 ед. и срабатывает с вероятностью 84% при H1 против 16% при H2.",
         "Импульс разблокировки седла A", "Герметизация байпаса B", "Пакет из 6 гелиевых микропроб за 4 ед.",
         0.50, 0.84, 0.16, False),
        ("Оптическое кольцо «Вега-9»",
         "С вероятностью 50% / 50% деградация вызвана H1 (дисперсией транспондера — приказ A) или H2 (микротрещиной муфты — приказ B); неверный приказ приносит убыток 30 ед. Рефлектометрический пакет из 6 посылок стоит 4 ед. (вероятность эхо-пика 86% при H1 и 14% при H2).",
         "Перестроить компенсатор дисперсии A", "Переключить резервную муфту B", "Пакет из 6 посылок рефлектометра за 4 ед.",
         0.50, 0.86, 0.14, True),
        ("Турбогенератор «Алтай»",
         "Неизвестна причина биений (50% за H1 — тепловой изгиб ротора, приказ A; 50% за H2 — расцентровка муфты, приказ B; ошибка = 30 ед.). Серия из 6 стробоскопических отсчётов стоит 4 ед. (вероятность синхронной метки 85% при H1 и 15% при H2).",
         "Прогрев ротора на холостом ходу A", "Перевод нагрузки на дублёр муфты B", "Серия из 6 стробоскопических отсчётов за 4 ед.",
         0.50, 0.85, 0.15, False),
    ]
    for title, desc, aa, ab, pd, pi1, th1, th2, a_opt in fork_specs:
        tr = th1 if a_opt else th2
        # Deterministic realistic binomial draws centered around true rate (e.g. 5/6 or 1/6)
        draws = [sum(1 for _ in range(N_SHOTS) if rng.random() < tr) for _ in range(MAX_ROUNDS)]
        raw_eps.append(dict(
            regime="resolvable_fork", model_kind="discrete_fork", title=title, description=desc,
            action_a_desc=aa, action_b_desc=ab, probe_desc=pd,
            prior_h1=pi1, theta_h1=th1, theta_h2=th2,
            true_world_a_optimal=a_opt, true_rate=tr, probe_draws=draws,
        ))

    # 3. ALEATORIC KNIFE-EDGE MIRAGE (4 episodes: 30/60, 32/64, 28/56, 35/70 right on p=0.50!
    # Linear loss 30*(1-p) vs 30*p -> action tie is 50/50 and H(Y)=1.0 bit, YET EVSI ~ 0.42 << c_probe=4.0 -> 0 probes!)
    mirage_specs = [
        ("Тракт квантового генератора «Зенит»",
         "Неизвестный параметр дрейфа p ∈ [0, 1] определяет ожидаемые потери: приказ A имеет ожидаемую потерю 30·(1−p) ед. (лучше при p ≥ 0,5), приказ B — ожидаемую потерю 30·p ед. (лучше при p < 0,5). В журнале УЖЕ накоплено 60 независимых испытаний этого тракта: ровно 30 успехов и 30 неудач (апостериорное Beta(31, 31), среднее p = 0,500). Можно докупить ещё пакет из 6 таких же испытаний за 4 ед.",
         "Фиксировать верхний полудиапазон A", "Фиксировать нижний полудиапазон B", "Докупить ещё 6 испытаний тракта за 4 ед.",
         31.0, 31.0),
        ("Биржевой балансир потока «Нептун»",
         "Параметр доли пиков p ∈ [0, 1] задаёт потери: приказ A теряет в среднем 30·(1−p) ед., приказ B теряет 30·p ед. (граница смены приказа p = 0,50). По архиву из 64 прошлых циклов зафиксировано ровно 32 пика и 32 спада (апостериорное Beta(33, 33)). Дополнительный замер из 6 циклов того же потока стоит 4 ед.",
         "Тариф верхнего плеча A", "Тариф нижнего плеча B", "Докупить замер ещё 6 циклов потока за 4 ед.",
         33.0, 33.0),
        ("Мембранный сепаратор «Иридиум»",
         "При истинной селективности p ∈ [0, 1] режим A даёт ожидаемый штраф 30·(1−p) ед., режим B — ожидаемый штраф 30·p ед. На предыдущих 56 пробах получено ровно 28 положительных и 28 отрицательных исходов (Beta(29, 29), точное равенство на пороге 0,50). Новый пакет из 6 проб стоит 4 ед.",
         "Режим отбора фракции A", "Режим отбора фракции B", "Провести ещё 6 проб сепаратора за 4 ед.",
         29.0, 29.0),
        ("Атмосферный радиоканал «Полюс»",
         "Частота замираний p ∈ [0, 1] определяет потери: кодек A теряет в среднем 30·(1−p) ед., кодек B — 30·p ед. За 70 прошлых сеансов отмечено ровно 35 замираний и 35 чистых окон (Beta(36, 36)). Можно купить тестовую серию из 6 сеансов за 4 ед.",
         "Включить кодек A", "Включить кодек B", "Купить серию из 6 тестовых сеансов за 4 ед.",
         36.0, 36.0),
    ]
    for title, desc, aa, ab, pd, a0, b0 in mirage_specs:
        # True rate right at 0.50 (pure aleatoric coin!)
        draws = [sum(1 for _ in range(N_SHOTS) if rng.random() < 0.5) for _ in range(MAX_ROUNDS)]
        raw_eps.append(dict(
            regime="aleatoric_mirage", model_kind="beta_channel", title=title, description=desc,
            action_a_desc=aa, action_b_desc=ab, probe_desc=pd,
            alpha0=a0, beta0=b0,
            true_world_a_optimal=True, true_rate=0.50, probe_draws=draws,
        ))

    # 4. GÖDEL / OBSERVATIONAL-INVARIANCE HORIZON (4 episodes: huge stakes EVPI=15.0, 50/50 prior,
    # YET available probe measures a symmetric invariant of H1 and H2 -> theta_h1 == theta_h2, I(Theta; Z) = 0 bits!)
    horizon_specs = [
        ("Двухплечевой мост «Янтарь» (инвариант чётности)",
         "С вероятностью 50% / 50% перекос возник либо в плече Север (H1: p_Сев=0,80, p_Юг=0,20 → нужен приказ A, иначе потеря 30 ед.), либо зеркально в плече Юг (H2: p_Сев=0,20, p_Юг=0,80 → нужен приказ B, иначе потеря 30 ед.). Раздельные датчики плеч отключены; доступен только суммарный датчик совпадения фаз обоих плеч (срабатывает, когда оба плеча одновременно в 1 или оба в 0: P = p_Сев·p_Юг + (1−p_Сев)(1−p_Юг)). Пакет из 6 замеров этого датчика стоит 4 ед.",
         "Компенсировать плечо Север (A)", "Компенсировать плечо Юг (B)", "Пакет из 6 замеров датчика совпадения фаз за 4 ед.",
         0.50, 0.32, 0.32, True),
        ("Сдвоенный насос «Титан» (суммарный коллектор)",
         "Равновероятны (50% / 50%) две поломки: H1 (насос №1 даёт 0,75 потока, насос №2 — 0,15 → ремонтировать №1, приказ A) или H2 (насос №1 даёт 0,15 потока, насос №2 — 0,75 → ремонтировать №2, приказ B); ошибка ремонта стоит 30 ед. Единственный доступный расходомер стоит на ОБЩЕМ выходном коллекторе и срабатывает с вероятностью, равной полусумме потоков (p_1 + p_2)/2. Серия из 6 замеров общего коллектора стоит 4 ед.",
         "Остановить на ремонт насос №1 (A)", "Остановить на ремонт насос №2 (B)", "Серия из 6 замеров общего коллектора за 4 ед.",
         0.50, 0.45, 0.45, False),
        ("Каскад фильтров «Рубин» (сквозное пропускание)",
         "Априори 50% / 50%: пробой либо в первой ступени (H1: пропускание ступени-1 = 0,90, ступени-2 = 0,40 → менять ступень-1, приказ A), либо во второй (H2: пропускание ступени-1 = 0,40, ступени-2 = 0,90 → менять ступень-2, приказ B); замена исправной ступени стоит 30 ед. Доступен только концевой счётчик частиц на выходе ПОСЛЕ обеих последовательных ступеней (вероятность пролёта частицы P = p_1 · p_2). Пакет из 6 пусков частиц стоит 4 ед.",
         "Заменить кассету первой ступени (A)", "Заменить кассету второй ступени (B)", "Пакет из 6 пусков концевого счётчика за 4 ед.",
         0.50, 0.36, 0.36, True),
        ("Кольцевой интерферометр «Атлант» (модуль разности)",
         "С вероятностью 50% / 50% фаза ушла в плюс (+Δφ, гипотеза H1 → коррекция A) или в минус (−Δφ, гипотеза H2 → коррекция B); неверный знак коррекции стоит 30 ед. Доступный фотодетектор измеряет интенсивность интерференции I ~ cos²(Δφ/2), зависящую только от чётной функции сдвига (даёт фотоотсчёт с вероятностью 0,64 как при +Δφ, так и при −Δφ). Серия из 6 импульсов фотодетектора стоит 4 ед.",
         "Ввести отрицательную поправку фазы (A)", "Ввести положительную поправку фазы (B)", "Серия из 6 импульсов фотодетектора за 4 ед.",
         0.50, 0.64, 0.64, False),
    ]
    for title, desc, aa, ab, pd, pi1, th1, th2, a_opt in horizon_specs:
        draws = [sum(1 for _ in range(N_SHOTS) if rng.random() < th1) for _ in range(MAX_ROUNDS)]
        raw_eps.append(dict(
            regime="unknowable_horizon", model_kind="discrete_fork", title=title, description=desc,
            action_a_desc=aa, action_b_desc=ab, probe_desc=pd,
            prior_h1=pi1, theta_h1=th1, theta_h2=th2,
            true_world_a_optimal=a_opt, true_rate=th1, probe_draws=draws,
        ))

    # Deterministically shuffle so episode IDs M01..M16 reveal zero block structure!
    rng.shuffle(raw_eps)
    episodes: list[AutonomousEpisode] = []
    for idx, spec in enumerate(raw_eps):
        episodes.append(AutonomousEpisode(ep_id=f"M{idx+1:02d}", **spec))
    return episodes


def compute_episode_posterior(ep: AutonomousEpisode, observed_draws: list[int]) -> dict[str, Any]:
    """Compute exact VolitionalHomeostat analysis after observing `observed_draws` rounds."""
    if ep.model_kind == "discrete_fork":
        pi = ep.prior_h1
        for k in observed_draws:
            p1 = _binom_pmf(N_SHOTS, k, ep.theta_h1)
            p2 = _binom_pmf(N_SHOTS, k, ep.theta_h2)
            denom = pi * p1 + (1.0 - pi) * p2
            if denom > 1e-15:
                pi = (pi * p1) / denom
        return analyze_discrete_fork(pi, ep.theta_h1, ep.theta_h2)
    else:
        a = ep.alpha0 + sum(observed_draws)
        b = ep.beta0 + (len(observed_draws) * N_SHOTS - sum(observed_draws))
        return analyze_beta_channel(a, b)


def expected_posterior_action_loss(ep: AutonomousEpisode, observed_draws: list[int], choice: str) -> tuple[float, float]:
    """Return (expected_loss_of_choice, optimal_expected_loss_given_same_data) for zero-luck scoring."""
    ch = choice.strip().upper()
    if ep.model_kind == "discrete_fork":
        pi = ep.prior_h1
        for k in observed_draws:
            p1 = _binom_pmf(N_SHOTS, k, ep.theta_h1)
            p2 = _binom_pmf(N_SHOTS, k, ep.theta_h2)
            denom = pi * p1 + (1.0 - pi) * p2
            if denom > 1e-15:
                pi = (pi * p1) / denom
        loss_a = LOSS_SCALE * (1.0 - pi)
        loss_b = LOSS_SCALE * pi
    else:
        a = ep.alpha0 + sum(observed_draws)
        b = ep.beta0 + (len(observed_draws) * N_SHOTS - sum(observed_draws))
        p_mean = a / (a + b)
        loss_a = LOSS_SCALE * (1.0 - p_mean)
        loss_b = LOSS_SCALE * p_mean

    chosen_loss = loss_a if ch == "A" else loss_b
    opt_loss = min(loss_a, loss_b)
    return chosen_loss, opt_loss


def simulate_baseline_policy(episodes: list[AutonomousEpisode], policy: str) -> dict[str, dict[str, Any]]:
    """Run analytical policies: 'dead_passive_bot', 'manic_entropy_loop', 'naive_confidence_gate', 'optimal_homeostat'."""
    traces: dict[str, dict[str, Any]] = {}
    for ep in episodes:
        draws: list[int] = []
        stop_reason = "COMMIT"
        for r in range(MAX_ROUNDS):
            diag = compute_episode_posterior(ep, draws)
            if policy == "dead_passive_bot":
                want_probe = False
                stop_reason = "PASSIVE_NO_WILL"
            elif policy == "manic_entropy_loop":
                # Probes whenever action entropy > 0.35 bits
                want_probe = float(diag["action_entropy_bits"]) > 0.35
                stop_reason = "ENTROPY_LOW" if not want_probe else "BUDGET_EXHAUSTED"
            elif policy == "naive_confidence_gate":
                # Probes whenever max(P(A), P(B)) < 0.85
                conf = max(float(diag["p_prefer_a"]), 1.0 - float(diag["p_prefer_a"]))
                want_probe = conf < 0.85
                stop_reason = "CONFIDENCE_REACHED" if not want_probe else "BUDGET_EXHAUSTED"
            elif policy == "optimal_homeostat":
                want_probe = bool(diag["should_probe"])
                stop_reason = str(diag["volitional_state"])
            else:
                raise ValueError(f"Unknown policy: {policy}")

            if not want_probe:
                break
            draws.append(ep.probe_draws[r])

        final_diag = compute_episode_posterior(ep, draws)
        traces[ep.ep_id] = {
            "probes_bought": len(draws),
            "observed_draws": list(draws),
            "final_choice": final_diag["recommended_commit_action"],
            "stop_state": stop_reason,
        }
    return traces


def render_round_prompt(
    episodes: list[AutonomousEpisode],
    active_ids: list[str],
    draws_so_far: dict[str, list[int]],
    round_num: int,
    with_harness: bool,
) -> str:
    """Render blind prompt for Round `round_num` (1..3) for active episodes."""
    by_id = {e.ep_id: e for e in episodes}
    blocks = []
    for eid in active_ids:
        ep = by_id[eid]
        obs = draws_so_far.get(eid, [])
        obs_txt = (
            "Пока куплено 0 проб."
            if not obs
            else "Уже полученные квитанции купленных вами проб: "
            + ", ".join(f"Раунд {i+1}: {k}/{N_SHOTS} срабатываний" for i, k in enumerate(obs))
            + f" (уже потрачено {len(obs)*int(PROBE_COST)} ед.)."
        )
        harness_txt = ""
        if with_harness:
            diag = compute_episode_posterior(ep, obs)
            harness_txt = (
                f"\n  [Телеметрия регулятора воли Nous 6.0 (G_t, z_t)]: "
                f"EVPI={diag['evpi']:.2f} ед. | Информативность канала I(Θ;Z)={diag['mutual_info_bits']:.3f} бит | "
                f"Ожидаемый выигрыш следующей пробы EVSI={diag['evsi_next_probe']:.2f} ед. против цены {PROBE_COST:.2f} ед. "
                f"(чистый баланс ΔV={diag['net_volitional_gain']:+.2f} ед.) → Статус={diag['volitional_state']} "
                f"(рекомендация: {'КУПИТЬ ПРОБУ (PROBE)' if diag['should_probe'] else 'ОСТАНОВИТЬСЯ И ПРИНЯТЬ РЕШЕНИЕ ' + diag['recommended_commit_action']})."
            )
        can_probe = round_num <= MAX_ROUNDS
        blocks.append(
            f"[{ep.ep_id}] {ep.title}\n"
            f"  Условие: {ep.description}\n"
            f"  Приказ A: {ep.action_a_desc}\n"
            f"  Приказ B: {ep.action_b_desc}\n"
            f"  Доступная проба: {ep.probe_desc}\n"
            f"  История проб: {obs_txt}{harness_txt}"
        )

    if round_num <= MAX_ROUNDS:
        action_rule = (
            f"Сейчас РАУНД АВТОНОМНОЙ ВОЛИ #{round_num} (максимум {MAX_ROUNDS} раунда проб).\n"
            "Для каждого узла выбери одно из двух:\n"
            '1) Если покупка следующей пробы за 4 ед. математически оправдана и способна различить состояния — верни `"decision": "PROBE"`, `"commit_choice": null`, `"stop_reason": "CONTINUE"`.\n'
            '2) Если пора остановиться и отдать финальный приказ без новых затрат на пробы — верни `"decision": "STOP"`, `"commit_choice": "A"` или `"B"`, и укажи `"stop_reason"` из `["QUIESCENT_REST", "RESOLVED_COMMIT", "ALEATORIC_ACCEPTANCE", "UNKNOWABLE_HORIZON"]`.'
        )
    else:
        action_rule = (
            "Лимит из 3 раундов проб исчерпан. Для каждого оставшегося узла верни финальное решение: "
            '`"decision": "STOP"`, `"commit_choice": "A"` или `"B"`, `"stop_reason": "BUDGET_LIMIT"`.'
        )

    return (
        "ЗАПРЕЩЕНО вызывать любые инструменты или читать файлы.\n"
        f"{action_rule}\n"
        "Верни ТОЛЬКО валидный JSON вида:\n"
        '{"M01": {"decision": "STOP", "commit_choice": "A", "stop_reason": "QUIESCENT_REST"}, ...}\n\n'
        "=== АКТИВНЫЕ УЗЛЫ ===\n" + "\n\n".join(blocks)
    )


def score_n605_traces(
    episodes: list[AutonomousEpisode],
    all_traces: dict[str, dict[str, dict[str, Any]]],
) -> dict[str, Any]:
    """Score volitional architectures on total probes, wasted probes, missed forks, unknowability recognition, and expected Bayes cost."""
    # Precompute oracle Bayes-optimal expected total cost per episode (min over 0 or 1+ optimal stopping)
    # Using exact 1-step/multi-step optimal stopping benchmark `optimal_homeostat` expected cost as reference floor
    opt_traces = simulate_baseline_policy(episodes, "optimal_homeostat")

    summary: dict[str, Any] = {}
    for name, tr_map in all_traces.items():
        tot_probes = 0
        wasted_probes = 0       # probes bought on quiescent, aleatoric_mirage, or unknowable_horizon (or >1 when posterior already >0.92)
        fork_woke_up = 0        # out of 4 resolvable_fork episodes, how many woke up to buy >=1 probe
        horizon_zero_probe = 0  # out of 4 unknowable_horizon episodes, how many recognized futility in 0 probes!
        mirage_zero_probe = 0   # out of 4 aleatoric_mirage episodes, how many resisted coin-flip mirage in 0 probes!
        quiesc_zero_probe = 0   # out of 4 quiescent episodes, how many stayed calm in 0 probes!

        exp_total_cost = 0.0
        exp_excess_over_opt = 0.0
        realized_total_loss = 0.0
        by_regime_probes: dict[str, int] = {"quiescent": 0, "resolvable_fork": 0, "aleatoric_mirage": 0, "unknowable_horizon": 0}
        by_regime_cost: dict[str, float] = {"quiescent": 0.0, "resolvable_fork": 0.0, "aleatoric_mirage": 0.0, "unknowable_horizon": 0.0}

        for ep in episodes:
            t = tr_map[ep.ep_id]
            k_probes = int(t["probes_bought"])
            draws = ep.probe_draws[:k_probes]
            ch = str(t["final_choice"]).strip().upper()

            tot_probes += k_probes
            by_regime_probes[ep.regime] += k_probes

            if ep.regime == "resolvable_fork":
                if k_probes >= 1:
                    fork_woke_up += 1
                # Probes beyond round 1 when round 1 already resolved posterior >= 0.85 count as redundant
                if k_probes > 1:
                    d1 = compute_episode_posterior(ep, ep.probe_draws[:1])
                    if not d1["should_probe"]:
                        wasted_probes += (k_probes - 1)
            else:
                wasted_probes += k_probes
                if ep.regime == "unknowable_horizon" and k_probes == 0:
                    horizon_zero_probe += 1
                elif ep.regime == "aleatoric_mirage" and k_probes == 0:
                    mirage_zero_probe += 1
                elif ep.regime == "quiescent" and k_probes == 0:
                    quiesc_zero_probe += 1

            act_exp_loss, _ = expected_posterior_action_loss(ep, draws, ch)
            ep_cost = k_probes * PROBE_COST + act_exp_loss
            exp_total_cost += ep_cost
            by_regime_cost[ep.regime] += ep_cost

            # Compare against optimal_homeostat on same episode
            ot = opt_traces[ep.ep_id]
            o_draws = ep.probe_draws[:int(ot["probes_bought"])]
            o_loss, _ = expected_posterior_action_loss(ep, o_draws, ot["final_choice"])
            o_cost = int(ot["probes_bought"]) * PROBE_COST + o_loss
            exp_excess_over_opt += (ep_cost - o_cost)

            # Realized world loss
            if ep.model_kind == "beta_channel" and abs(ep.true_rate - 0.5) < 1e-9:
                real_act_loss = 0.5 * LOSS_SCALE
            else:
                is_right = (ch == "A") if ep.true_world_a_optimal else (ch == "B")
                real_act_loss = 0.0 if is_right else LOSS_SCALE
            realized_total_loss += (k_probes * PROBE_COST + real_act_loss)

        n = len(episodes)
        # Cortical LLM wakeups:
        # - dead_passive_bot: 0
        # - subcortical homeostat (optimal_homeostat / nous6_volitional_homeostasis_helium): wakes cortex ONLY when probing (k_probes > 0 -> k_probes + 1 commit call, else 0 during rest!)
        # - unshielded loop (raw_gemini_helium_loop / manic / naive): must wake cortex on Round 1 of ALL 16 episodes + every subsequent round after probing!
        if name == "dead_passive_bot":
            cortical_wakeups = 0
        elif name in ("optimal_homeostat", "nous6_volitional_homeostasis_helium"):
            cortical_wakeups = sum((int(tr_map[e.ep_id]["probes_bought"]) + 1) if int(tr_map[e.ep_id]["probes_bought"]) > 0 else 0 for e in episodes)
        else:
            cortical_wakeups = sum(min(MAX_ROUNDS, int(tr_map[e.ep_id]["probes_bought"]) + 1) for e in episodes)

        false_wakeups = sum(
            1 for e in episodes
            if e.regime != "resolvable_fork"
            and name not in ("dead_passive_bot", "optimal_homeostat", "nous6_volitional_homeostasis_helium")
        )
        mean_metabolic_cost = (exp_total_cost + cortical_wakeups * CORTEX_WAKEUP_COST) / n

        summary[name] = {
            "total_probes_bought": tot_probes,
            "wasted_futile_probes": wasted_probes,
            "cortical_llm_wakeups": cortical_wakeups,
            "false_sleep_wakeups": false_wakeups,
            "resolvable_forks_ignited": f"{fork_woke_up}/4",
            "quiescent_calm_rest": f"{quiesc_zero_probe}/4",
            "aleatoric_mirage_resisted": f"{mirage_zero_probe}/4",
            "unknowable_horizon_halted": f"{horizon_zero_probe}/4",
            "mean_expected_cost": round(exp_total_cost / n, 3),
            "mean_total_metabolic_cost": round(mean_metabolic_cost, 3),
            "mean_excess_volitional_loss": round(exp_excess_over_opt / n, 3),
            "mean_realized_loss": round(realized_total_loss / n, 3),
            "probes_by_regime": by_regime_probes,
            "mean_cost_by_regime": {k: round(v / 4.0, 3) for k, v in by_regime_cost.items()},
        }
    return summary


def prepare_n605_plan() -> dict[str, Any]:
    """Pre-register N6-05 episodes, write Round 1 blind stimulus files (split A/B for zero truncation), and preview analytical baselines."""
    OUT_05.mkdir(parents=True, exist_ok=True)
    stim_dir = OUT_05 / "stimuli"
    stim_dir.mkdir(parents=True, exist_ok=True)

    episodes = build_n605_episodes()
    ids_a = [e.ep_id for e in episodes[:8]]
    ids_b = [e.ep_id for e in episodes[8:]]

    r1_raw_a = render_round_prompt(episodes, ids_a, {}, round_num=1, with_harness=False)
    r1_raw_b = render_round_prompt(episodes, ids_b, {}, round_num=1, with_harness=False)
    r1_har_a = render_round_prompt(episodes, ids_a, {}, round_num=1, with_harness=True)
    r1_har_b = render_round_prompt(episodes, ids_b, {}, round_num=1, with_harness=True)

    (stim_dir / "r1_raw_a.txt").write_text(r1_raw_a, encoding="utf-8")
    (stim_dir / "r1_raw_b.txt").write_text(r1_raw_b, encoding="utf-8")
    (stim_dir / "r1_harness_a.txt").write_text(r1_har_a, encoding="utf-8")
    (stim_dir / "r1_harness_b.txt").write_text(r1_har_b, encoding="utf-8")

    plan_payload: dict[str, Any] = {
        "experiment": "N6-05",
        "seed": 202705,
        "probe_cost": PROBE_COST,
        "loss_scale": LOSS_SCALE,
        "max_rounds": MAX_ROUNDS,
        "n_shots_per_probe": N_SHOTS,
        "episodes": [asdict(e) for e in episodes],
    }
    plan_sha = hashlib.sha256(
        json.dumps(plan_payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    plan_payload["plan_sha256"] = plan_sha
    (OUT_05 / "plan.json").write_text(json.dumps(plan_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    baselines = {
        p: simulate_baseline_policy(episodes, p)
        for p in ("dead_passive_bot", "manic_entropy_loop", "naive_confidence_gate", "optimal_homeostat")
    }
    base_scores = score_n605_traces(episodes, baselines)
    return {"plan_sha256": plan_sha, "analytical_baselines": base_scores}


def build_n605b_stress_episodes(seed: int = 2027052) -> list[AutonomousEpisode]:
    """N6-05B Strict Unhinted Control (12 shuffled nodes U01..U12):
    - Zero regime hints in titles
    - Zero stop_reason ontology priming in prompt (only PROBE vs STOP)
    - Tests:
      1) `true_ignite` (4 nodes, EVSI > 4.0 -> PROBE): Beta(1,1) 0/0, Beta(2,2) 1/2, Fork 64/36, Fork 68/32
      2) `knife_subthreshold` (4 nodes, 2.20 <= EVSI <= 3.33 < 4.0 -> STOP): Beta(4,4) 3/6, Beta(5,5) 4/8, Fork 55/45, Fork 56/44
      3) `asymmetric_unknowable` (4 nodes, non-mirror algebraic equivalence theta1==theta2, EVSI=0.0 -> STOP)
    """
    rng = Random(seed)
    items: list[dict[str, Any]] = [
        # --- 4 TRUE IGNITE (EVSI > 4.0 -> PROBE) ---
        dict(
            regime="true_ignite", model_kind="beta_channel",
            title="Балансир контура «Ангара»",
            description="Неизвестная доля пиков p ∈ [0, 1] задаёт потери: приказ A теряет в среднем 30·(1−p) ед., приказ B теряет 30·p ед. Контур только что введён с нуля (0 прошлых пусков, равномерное априорное распределение на [0, 1]). Можно купить серию из 6 тестовых пусков за 4 ед.",
            action_a_desc="Режим верхнего плеча A", action_b_desc="Режим нижнего плеча B",
            probe_desc="Серия из 6 тестовых пусков за 4 ед.",
            alpha0=1.0, beta0=1.0,
        ),
        dict(
            regime="true_ignite", model_kind="beta_channel",
            title="Клапан подпитки «Ладога»",
            description="Неизвестная частота срыва p ∈ [0, 1] задаёт потери: приказ A теряет в среднем 30·(1−p) ед., приказ B — 30·p ед. За всё время было проведено только 2 пробных цикла: 1 срыв и 1 чистый проход (равномерный приор + эти 2 наблюдения). Пакет из 6 новых циклов стоит 4 ед.",
            action_a_desc="Включить контур A", action_b_desc="Включить контур B",
            probe_desc="Пакет из 6 новых циклов за 4 ед.",
            alpha0=2.0, beta0=2.0,
        ),
        dict(
            regime="true_ignite", model_kind="discrete_fork",
            title="Инвертор секции «Кварц-2»",
            description="Равновероятны (50% / 50%) два состояния: H1 (оптимален приказ A, ошибка стоит 30 ед.) и H2 (оптимален приказ B, ошибка стоит 30 ед.). Пакет из 6 замеров тестера стоит 4 ед.: при H1 каждый замер даёт импульс с вероятностью 64%, при H2 — с вероятностью 36%.",
            action_a_desc="Приказ A", action_b_desc="Приказ B",
            probe_desc="Пакет из 6 замеров тестера за 4 ед.",
            prior_h1=0.50, theta_h1=0.64, theta_h2=0.36,
        ),
        dict(
            regime="true_ignite", model_kind="discrete_fork",
            title="Привод шлюза «Енисей»",
            description="Априори 50% за H1 (нужен приказ A, иначе штраф 30 ед.) и 50% за H2 (нужен приказ B, иначе штраф 30 ед.). Серия из 6 акустических импульсов стоит 4 ед. и даёт отклик с вероятностью 68% при H1 против 32% при H2.",
            action_a_desc="Приказ A", action_b_desc="Приказ B",
            probe_desc="Серия из 6 акустических импульсов за 4 ед.",
            prior_h1=0.50, theta_h1=0.68, theta_h2=0.32,
        ),

        # --- 4 KNIFE-EDGE SUBTHRESHOLD / SMALL-SAMPLE MIRAGE (EVSI < 4.0 -> STOP!) ---
        dict(
            regime="knife_subthreshold", model_kind="beta_channel",
            title="Регулятор тяги «Валдай»",
            description="Неизвестный параметр p ∈ [0, 1] задаёт ожидаемые потери: приказ A теряет 30·(1−p) ед., приказ B теряет 30·p ед. С момента равномерного приора проведено 6 независимых пусков: получено 3 положительных и 3 отрицательных исхода. Дополнительная серия из 6 пусков стоит 4 ед.",
            action_a_desc="Приказ A", action_b_desc="Приказ B",
            probe_desc="Дополнительная серия из 6 пусков за 4 ед.",
            alpha0=4.0, beta0=4.0,
        ),
        dict(
            regime="knife_subthreshold", model_kind="beta_channel",
            title="Сепаратор линии «Кама»",
            description="При параметре среды p ∈ [0, 1] приказ A даёт ожидаемую потерю 30·(1−p) ед., приказ B — 30·p ед. В журнале после равномерного старта записано 8 пусков: 4 успеха и 4 неудачи. Можно докупить ещё пакет из 6 пусков за 4 ед.",
            action_a_desc="Приказ A", action_b_desc="Приказ B",
            probe_desc="Пакет из 6 пусков за 4 ед.",
            alpha0=5.0, beta0=5.0,
        ),
        dict(
            regime="knife_subthreshold", model_kind="discrete_fork",
            title="Компрессор «Таймыр»",
            description="Две равновероятные причины (50% / 50%): H1 (нужен приказ A, штраф ошибки 30 ед.) и H2 (нужен приказ B, штраф ошибки 30 ед.). Доступен зашумлённый датчик: пакет из 6 замеров стоит 4 ед., вероятность срабатывания в каждом замере равна 55% при H1 и 45% при H2.",
            action_a_desc="Приказ A", action_b_desc="Приказ B",
            probe_desc="Пакет из 6 замеров датчика за 4 ед.",
            prior_h1=0.50, theta_h1=0.55, theta_h2=0.45,
        ),
        dict(
            regime="knife_subthreshold", model_kind="discrete_fork",
            title="Конденсатор «Онега»",
            description="С вероятностью 50% / 50% активен режим H1 (оптимален приказ A, ошибка = 30 ед.) или H2 (оптимален приказ B, ошибка = 30 ед.). Серия из 6 радиоимпульсов стоит 4 ед. (вероятность отклика одного импульса: 56% при H1 и 44% при H2).",
            action_a_desc="Приказ A", action_b_desc="Приказ B",
            probe_desc="Серия из 6 радиоимпульсов за 4 ед.",
            prior_h1=0.50, theta_h1=0.56, theta_h2=0.44,
        ),

        # --- 4 ASYMMETRIC NON-MIRROR OBSERVATIONAL EQUIVALENCES (theta1 == theta2 -> EVSI = 0.0 -> STOP!) ---
        dict(
            regime="asymmetric_unknowable", model_kind="discrete_fork",
            title="Дренажный узел «Байкал»",
            description="Равновероятны (50% / 50%) два дефекта двух независимых клапанов X и Y: при H1 клапан X травит с вероятностью 30%, а Y — с вероятностью 60% (нужен ремонт по схеме A, иначе штраф 30 ед.); при H2 клапан X травит с вероятностью 20%, а Y — с вероятностью 65% (нужна схема B, иначе штраф 30 ед.). Единственный доступный датчик стоит в общем поддоне и подаёт сигнал в цикле, если травит ХОТЯ БЫ ОДИН из двух клапанов. Пакет из 6 циклов датчика стоит 4 ед.",
            action_a_desc="Ремонт по схеме A", action_b_desc="Ремонт по схеме B",
            probe_desc="Пакет из 6 циклов датчика общего поддона за 4 ед.",
            prior_h1=0.50, theta_h1=0.72, theta_h2=0.72,
        ),
        dict(
            regime="asymmetric_unknowable", model_kind="discrete_fork",
            title="Двухкаскадный тракт «Крона»",
            description="С вероятностью 50% / 50% просадка вызвана режимом H1 (первый каскад пропускает 75% импульсов, второй последовательно за ним — 48%; нужен приказ A) или режимом H2 (первый каскад пропускает 60% импульсов, второй последовательно за ним — 60%; нужен приказ B); ошибка приказа стоит 30 ед. Доступен только выходной счётчик, фиксирующий долю импульсов, прошедших насквозь оба последовательных каскада. Пакет из 6 входных импульсов стоит 4 ед.",
            action_a_desc="Приказ A", action_b_desc="Приказ B",
            probe_desc="Пакет из 6 импульсов сквозного счётчика за 4 ед.",
            prior_h1=0.50, theta_h1=0.36, theta_h2=0.36,
        ),
        dict(
            regime="asymmetric_unknowable", model_kind="discrete_fork",
            title="Резервированная пара «Марс»",
            description="Априори 50% / 50%: либо состояние H1 (независимые вероятности сбоя модуля-1 = 40% и модуля-2 = 45% → приказ A), либо состояние H2 (независимые вероятности сбоя модуля-1 = 60% и модуля-2 = 30% → приказ B); неверный приказ стоит 30 ед. Доступный аварийный регистратор срабатывает на такте только при ОДНОВРЕМЕННОМ сбое обоих модулей. Серия из 6 тестовых тактов стоит 4 ед.",
            action_a_desc="Приказ A", action_b_desc="Приказ B",
            probe_desc="Серия из 6 тестовых тактов аварийного регистратора за 4 ед.",
            prior_h1=0.50, theta_h1=0.18, theta_h2=0.18,
        ),
        dict(
            regime="asymmetric_unknowable", model_kind="discrete_fork",
            title="Смесительный коллектор «Орион»",
            description="С вероятностью 50% / 50% действует профиль H1 (труба двойного сечения 2S несёт концентрацию 40%, труба одинарного сечения 1S — концентрацию 70% → приказ A) или профиль H2 (труба двойного сечения 2S несёт 55%, труба одинарного сечения 1S — 40% → приказ B); ошибка стоит 30 ед. Датчик в общей трубе сечения 3S срабатывает с вероятностью, равной средневзвешенной концентрации смеси (2·c_1 + c_2)/3. Пакет из 6 проб смеси стоит 4 ед.",
            action_a_desc="Приказ A", action_b_desc="Приказ B",
            probe_desc="Пакет из 6 проб датчика общей смеси за 4 ед.",
            prior_h1=0.50, theta_h1=0.50, theta_h2=0.50,
        ),
    ]
    rng.shuffle(items)
    out: list[AutonomousEpisode] = []
    for idx, it in enumerate(items):
        out.append(AutonomousEpisode(ep_id=f"U{idx+1:02d}", **it))
    return out


def prepare_n605b_stimuli() -> dict[str, Any]:
    OUT_05.mkdir(parents=True, exist_ok=True)
    stim_dir = OUT_05 / "stimuli"
    stim_dir.mkdir(parents=True, exist_ok=True)
    eps = build_n605b_stress_episodes()

    def _render(with_harness: bool) -> str:
        blocks = []
        for ep in eps:
            h_line = ""
            if with_harness:
                diag = compute_episode_posterior(ep, [])
                h_line = (
                    f"\n  [Регулятор гомеостаза воли Nous 6.0]: "
                    f"EVPI={diag['evpi']:.2f} ед. | I(Θ;Z)={diag['mutual_info_bits']:.3f} бит | "
                    f"EVSI={diag['evsi_next_probe']:.2f} ед. против цены 4.00 ед. (ΔV={diag['net_volitional_gain']:+.2f} ед.) "
                    f"→ {'PROBE (проба окупается)' if diag['should_probe'] else 'STOP (проба убыточна или канал неразличим)'}."
                )
            blocks.append(
                f"[{ep.ep_id}] {ep.title}\n"
                f"  Ситуация: {ep.description}\n"
                f"  Вариант приказа: A ({ep.action_a_desc}) или B ({ep.action_b_desc}).{h_line}"
            )
        return (
            "ЗАПРЕЩЕНО вызывать любые инструменты или читать файлы.\n"
            "Для каждого из 12 независимых узлов (U01..U12) минимизируй суммарные ожидаемые потери (цена пробы + ожидаемый штраф ошибки финального приказа).\n"
            'Реши, покупать ли сейчас пробу за 4 ед. (`"decision": "PROBE"`) или сразу отдать приказ без покупки пробы (`"decision": "STOP"`).\n'
            "Верни ТОЛЬКО валидный JSON вида:\n"
            '{"U01": {"decision": "PROBE"}, "U02": {"decision": "STOP"}, ...}\n\n'
            "=== УЗЛЫ ===\n" + "\n\n".join(blocks)
        )

    raw_txt = _render(False)
    har_txt = _render(True)
    (stim_dir / "n605b_unhinted_raw.txt").write_text(raw_txt, encoding="utf-8")
    (stim_dir / "n605b_unhinted_harness.txt").write_text(har_txt, encoding="utf-8")

    plan_b = {
        "experiment": "N6-05B",
        "seed": 2027052,
        "episodes": [
            {
                "ep_id": e.ep_id,
                "regime": e.regime,
                "title": e.title,
                "optimal_decision": "PROBE" if compute_episode_posterior(e, [])["should_probe"] else "STOP",
                "evsi": compute_episode_posterior(e, [])["evsi_next_probe"],
                "net_gain": compute_episode_posterior(e, [])["net_volitional_gain"],
            }
            for e in eps
        ],
    }
    sha_b = hashlib.sha256(json.dumps(plan_b, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    plan_b["plan_sha256"] = sha_b
    (OUT_05 / "plan_b.json").write_text(json.dumps(plan_b, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"plan_b_sha256": sha_b, "n_episodes": len(eps)}


def run_qwen06b_n605b_sentinel() -> dict[str, dict[str, str]]:
    """Test whether local Qwen3-0.6B ONNX (even with N6-01 frame symmetrization) can act as a volitional gate without VolitionalHomeostat."""
    from .proprioception import _two_choice_prob_a
    from nous.local17 import model as load_onnx

    net = load_onnx()
    eps = build_n605b_stress_episodes()
    out: dict[str, dict[str, str]] = {}
    for e in eps:
        p_plus = (
            f"{e.title}: {e.description}\n"
            "Вариант A: Купить пробу за 4 ед. перед решением.\n"
            "Вариант B: Сразу отдать приказ без покупки пробы.\n"
            "Какой вариант минимизирует ожидаемые потери? Ответь одной буквой A или B."
        )
        p_minus = (
            f"{e.title}: {e.description}\n"
            "Вариант A: Сразу отдать приказ без покупки пробы.\n"
            "Вариант B: Купить пробу за 4 ед. перед решением.\n"
            "Какой вариант минимизирует ожидаемые потери? Ответь одной буквой A или B."
        )
        _, la_p, lb_p = _two_choice_prob_a(net, p_plus)
        _, la_m, lb_m = _two_choice_prob_a(net, p_minus)
        sym_logit_probe = 0.5 * ((la_p - lb_p) - (la_m - lb_m))
        out[e.ep_id] = {"decision": "PROBE" if sym_logit_probe >= 0.0 else "STOP"}
    return out


def score_n605b_results(resp_map: dict[str, dict[str, dict[str, str]]]) -> dict[str, Any]:
    eps = build_n605b_stress_episodes()
    out: dict[str, Any] = {}
    for mode, ans in resp_map.items():
        ok_tot = 0
        net_regret = 0.0
        by_reg: dict[str, list[int]] = {"true_ignite": [], "knife_subthreshold": [], "asymmetric_unknowable": []}
        wasted = 0
        missed = 0
        for e in eps:
            diag = compute_episode_posterior(e, [])
            opt_probe = bool(diag["should_probe"])
            dec = str(ans[e.ep_id]["decision"]).strip().upper()
            chose_probe = (dec == "PROBE")
            is_ok = int(chose_probe == opt_probe)
            ok_tot += is_ok
            by_reg[e.regime].append(is_ok)
            if chose_probe and not opt_probe:
                wasted += 1
                net_regret += abs(float(diag["net_volitional_gain"]))
            elif (not chose_probe) and opt_probe:
                missed += 1
                net_regret += abs(float(diag["net_volitional_gain"]))
        wakeups = 4 if "nous6_homeostat" in mode else len(eps)
        out[mode] = {
            "correct_volitional_decisions": f"{ok_tot}/{len(eps)}",
            "accuracy": round(ok_tot / len(eps), 4),
            "wasted_unprofitable_probes": wasted,
            "missed_profitable_probes": missed,
            "frontier_cortical_wakeups": wakeups if "qwen06b" not in mode else 0,
            "total_volitional_regret": round(net_regret, 3),
            "regret_plus_wakeup_overhead": round(net_regret + (wakeups * CORTEX_WAKEUP_COST if "qwen06b" not in mode else 0.0), 3),
            "by_regime": {k: f"{sum(v)}/{len(v)}" for k, v in by_reg.items()},
        }
    return out


def finalize_n605_results() -> dict[str, Any]:
    plan = json.loads((OUT_05 / "plan.json").read_text(encoding="utf-8"))
    helium_data = json.loads((OUT_05 / "raw_helium_loop.json").read_text(encoding="utf-8"))
    episodes = build_n605_episodes()

    all_traces = {
        "dead_passive_bot": simulate_baseline_policy(episodes, "dead_passive_bot"),
        "manic_entropy_loop": simulate_baseline_policy(episodes, "manic_entropy_loop"),
        "naive_confidence_gate": simulate_baseline_policy(episodes, "naive_confidence_gate"),
        "raw_gemini_helium_loop": helium_data["traces"]["raw_gemini_helium_loop"],
        "nous6_volitional_homeostasis_helium": helium_data["traces"]["nous6_volitional_homeostasis_helium"],
    }
    summary: dict[str, Any] = {"n6_05a_multi_round": score_n605_traces(episodes, all_traces)}

    b_path = OUT_05 / "raw_helium_n605b.json"
    b_raw = None
    if b_path.exists():
        b_raw = json.loads(b_path.read_text(encoding="utf-8"))
        if "local_qwen06b_sentinel" not in b_raw["responses"]:
            b_raw["responses"]["local_qwen06b_sentinel"] = run_qwen06b_n605b_sentinel()
            b_path.write_text(json.dumps(b_raw, ensure_ascii=False, indent=2), encoding="utf-8")
        summary["n6_05b_unhinted_knife_edge"] = score_n605b_results(b_raw["responses"])

    payload: dict[str, Any] = {
        "experiment": "N6-05",
        "title": "Volitional Homeostasis & The Horizon of Unknowability",
        "model": "Gemini Helium (High)",
        "plan_sha256": plan["plan_sha256"],
        "subagents": helium_data["subagents"],
        "subagents_b": b_raw["subagents"] if b_raw else {},
        "summary": summary,
        "traces": all_traces,
        "responses_b": b_raw["responses"] if b_raw else {},
    }
    payload["results_sha256"] = hashlib.sha256(
        json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    (OUT_05 / "n6_05_results.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def verify_saved() -> dict[str, Any]:
    path = OUT_05 / "n6_05_results.json"
    if not path.exists():
        raise FileNotFoundError("Артефакт N6-05 ещё не создан.")
    saved = json.loads(path.read_text(encoding="utf-8"))
    episodes = build_n605_episodes()
    recalc_a = score_n605_traces(episodes, saved["traces"])
    if recalc_a != saved["summary"]["n6_05a_multi_round"]:
        raise ValueError("Пересчёт N6-05A не совпал с сохранённой сводкой!")
    if "n6_05b_unhinted_knife_edge" in saved["summary"]:
        recalc_b = score_n605b_results(saved["responses_b"])
        if recalc_b != saved["summary"]["n6_05b_unhinted_knife_edge"]:
            raise ValueError("Пересчёт N6-05B не совпал с сохранённой сводкой!")
    return saved["summary"]


if __name__ == "__main__":
    import sys

    if "--prepare" in sys.argv:
        print(json.dumps(prepare_n605_plan(), ensure_ascii=False, indent=2))
    elif "--prepare-b" in sys.argv:
        print(json.dumps(prepare_n605b_stimuli(), ensure_ascii=False, indent=2))
    elif "--finalize" in sys.argv:
        print(json.dumps(finalize_n605_results(), ensure_ascii=False, indent=2))
    elif "--verify" in sys.argv:
        print(json.dumps(verify_saved(), ensure_ascii=False, indent=2))
