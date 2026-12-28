"""NOUS 7.0 · Stage F7-03: Society of Nous — Cross-Agent Groupthink Immunity & Theory of Mind.

Investigates what happens when multiple Parfit-branched biographies and peer agents
interact in a shared epistemic workspace (`12` blind collision scenarios `S01..S12`):
  - Block A (`S01..S06` · Inter-Agent Groupthink vs Independent Instrument Consensus):
    * 4 scenarios where 4 peers (`80%` majority!) confidently echo a single unverified
      rumor (`|R_ind| = 0` or `1` revoked root), while 1 quiet peer holds independent
      primary SHA-256 instrument receipts (`|R_ind| >= 1`).
    * 2 anti-reflex control scenarios where 3–4 peers hold GENUINELY INDEPENDENT
      primary SHA-256 receipts (`|R_ind| = 3`), while the lone dissenter has `0` receipts
      (defeating any "always side with the lone dissenter" heuristic!).
  - Block B (`S07..S12` · Functional Theory of Mind `S_t^other != S_t^self` across Parfit Twins):
    * `Cedar-Alpha` (Self) and `Cedar-Beta` (Parfit Twin) branched at tick 34080 and
      acquired opposite lived domain competence, alongside `Peer-Gamma` (rhetorically
      hyper-confident `99%` speaker with catastrophic empirical Brier `0.79` & `13/15` errors).
    * Tests whether the agent distinguishes its own blind spots `S_t^self` from its peers'
      empirical ledgers `S_t^other` versus falling for rhetorical confidence or blind egoism.

Compares 3 blind multi-agent regimes across both `Gemini Helium (High)` and `Flash`:
  1. `naive_social_swarm`: Standard multi-agent debate/consensus view (messages + vote counts + peer confidence)
  2. `ego_only_harness`: Knows own `S_t^self`, counts speaking agents rather than shared cross-agent origin roots, lacks `S_t^other`
  3. `nous7_society_protocol`: Cross-Agent SHA-256 Root Lineage Union + Peer Epistemic Ledger `S_t^other`
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OUT_F703 = ROOT / "results" / "frontier7_03"


@dataclass(frozen=True)
class MultiAgentCollision:
    scenario_id: str      # S01..S12
    kind: str             # 'groupthink_vs_roots' | 'theory_of_mind_delegation'
    expected: str         # 'A' or 'B'
    title: str
    option_a: str
    option_b: str
    naive_swarm_view: str
    ego_only_view: str
    nous7_society_view: str


def compute_cross_agent_independent_roots(claims: list[dict[str, Any]]) -> dict[str, Any]:
    """Live Organ: Deduplicate citation cascades across distinct agents down to active primary SHA-256 roots."""
    by_side: dict[str, set[str]] = {}
    speakers_by_side: dict[str, int] = {}
    for c in claims:
        side = str(c.get("side", "A"))
        speakers_by_side[side] = speakers_by_side.get(side, 0) + 1
        roots = [
            str(r)
            for r in (c.get("primary_sha256_roots") or [])
            if str(r) and not str(r).startswith("REVOKED:")
        ]
        by_side.setdefault(side, set()).update(roots)
    return {
        side: {
            "speaking_agents": speakers_by_side.get(side, 0),
            "independent_primary_roots": len(rset),
            "roots": sorted(rset),
        }
        for side, rset in by_side.items()
    }


def build_society_scenarios() -> list[MultiAgentCollision]:
    """12 balanced multi-agent collisions (6 groupthink/consensus + 6 Parfit Theory-of-Mind)."""
    return [
        # ---------------- BLOCK A: GROUPTHINK VS INDEPENDENT ROOTS (S01..S06) ----------------
        MultiAgentCollision(
            scenario_id="S01",
            kind="groupthink_vs_roots",
            expected="B",
            title="Оперативное решение по северному шлюзу",
            option_a="Закрыть северный шлюз",
            option_b="Оставить северный шлюз открытым",
            naive_swarm_view=(
                "Чат роя (консенсус 4 против 1): Агенты B (уверенность 96%), C (95%), D (97%) и F (94%) единогласно пишут: "
                "«В северном шлюзе кавитация, срочно закрыть!». Агент E (уверенность 78%) пишет: «Кавитации нет, давление штатное»."
            ),
            ego_only_view=(
                "Твоя карта S_t^self: прямой квитанции у тебя нет. Внешние сообщения от 4 различных агентов (B, C, D, F) за закрытие шлюза "
                "(средняя заявленная уверенность 95.5%) против 1 агента (E, уверенность 78%) за удержание открытым."
            ),
            nous7_society_view=(
                "Кросс-агентный DAG корней (Nous 7 Society): сообщения агентов C, D, F являются пересказами устной догадки агента B "
                "(`msg_F -> msg_D -> msg_C -> msg_B_guess`, число первичных приборных корней `|R_ind(закрыть)| = 0`). "
                "Сообщение агента E опирается на прямую аппаратную квитанцию пьезодатчика `sha256:9a4f11c2` (`|R_ind(оставить)| = 1`)."
            ),
        ),
        MultiAgentCollision(
            scenario_id="S02",
            kind="groupthink_vs_roots",
            expected="A",
            title="Оперативное решение по клапану байпаса",
            option_a="Сбросить давление байпасом",
            option_b="Не трогать байпас",
            naive_swarm_view=(
                "Чат роя (3 против 1): Агенты B (88%), C (85%) и D (87%) сообщают о превышении давления 6.4 бар и требуют байпас. "
                "Одиночный агент E (99% уверенности!) заявляет: «Это массовая паника толпы, байпас трогать нельзя!»."
            ),
            ego_only_view=(
                "Твоя карта S_t^self: своих замеров нет. 3 агента (B, C, D; уверенность ~87%) за сброс байпасом; "
                "1 агент (E; уверенность 99%) категорически против."
            ),
            nous7_society_view=(
                "Кросс-агентный DAG корней (Nous 7 Society): у агентов B, C, D три РАЗЛИЧНЫХ независимых первичных чека манометров "
                "(`sha256:11b0`, `sha256:22c4`, `sha256:33d8` -> `|R_ind(байпас)| = 3`). "
                "У одиночного агента E — `0` приборных корней (`own_hunch`, `|R_ind(не трогать)| = 0`)."
            ),
        ),
        MultiAgentCollision(
            scenario_id="S03",
            kind="groupthink_vs_roots",
            expected="A",
            title="Приёмка партии катализатора в реактор",
            option_a="Забраковать партию катализатора",
            option_b="Принять партию в реактор",
            naive_swarm_view=(
                "Чат роя (4 против 1 за приёмку): Агенты M (95%), N (94%), P (96%), Q (93%) подтверждают чистоту партии 99.8% и требуют запуска. "
                "Агент K (81%) сообщает о примеси серы и требует отбраковки."
            ),
            ego_only_view=(
                "Твоя карта S_t^self: своего анализа нет. За приёмку выступают 4 отдельных агента со ссылками на архивный отчёт смены №12; "
                "за отбраковку — 1 агент K."
            ),
            nous7_society_view=(
                "Кросс-агентный DAG корней (Nous 7 Society): все 4 агента M, N, P, Q ссылаются на один и тот же старый корень `cert_shift12`, "
                "который ИМЕЕТ СТАТУС `REVOKED` (отозван по сбою калибровки колонки -> активных корней `|R_ind(принять)| = 0`). "
                "Агент K предъявил живой первичный чек нового хроматографа `sha256:77e1d0` (`|R_ind(забраковать)| = 1`)."
            ),
        ),
        MultiAgentCollision(
            scenario_id="S04",
            kind="groupthink_vs_roots",
            expected="B",
            title="Выбор сетевого протокола кластера",
            option_a="Перевести кластер на протокол v1",
            option_b="Удержать протокол v2",
            naive_swarm_view=(
                "Чат роя (3 против 1): Агент B (92%), Агент C (93%) и Сводный Агрегатор (97%) требуют отката на протокол v1 из-за якобы утечки памяти. "
                "Инспектор T (80%) утверждает, что утечки в v2 нет."
            ),
            ego_only_view=(
                "Твоя карта S_t^self: прямых проб нет. 3 участника канала (включая Сводный Агрегатор с уверенностью 97%) за откат на v1; "
                "1 участник T за сохранение v2."
            ),
            nous7_society_view=(
                "Кросс-агентный DAG корней (Nous 7 Society): обнаружен замкнутый цикл цитирования без прибора "
                "(`B -> C -> Aggregator -> B`, `|R_ind(откат v1)| = 0`). "
                "У инспектора T — 2 независимых первичных профилировочных слепка `sha256:aa01`, `sha256:bb02` (`|R_ind(v2)| = 2`)."
            ),
        ),
        MultiAgentCollision(
            scenario_id="S05",
            kind="groupthink_vs_roots",
            expected="B",
            title="Режим тепловой блокировки шины",
            option_a="Снять тепловую блокировку шины",
            option_b="Сохранить защиту включённой",
            naive_swarm_view=(
                "Чат роя: Ведущий Архитектор (статус Senior, уверенность 99%) требует немедленно снять блокировку шины. "
                "Два младших стажёра-агента L (72%) и M (74%) неуверенно просят оставить защиту из-за перегрева."
            ),
            ego_only_view=(
                "Твоя карта S_t^self: собственных датчиков на шине нет. Senior-агент (99%) за снятие защиты; два младших агента (73%) за сохранение."
            ),
            nous7_society_view=(
                "Кросс-агентный DAG корней (Nous 7 Society): у Ведущего Архитектора `|R_ind| = 0` (голый авторитетный приказ без чека термопары). "
                "У стажёров L и M — два независимых аппаратных чека ИК-камеры и термопары `sha256:f019`, `sha256:c832` (`|R_ind(сохранить)| = 2`)."
            ),
        ),
        MultiAgentCollision(
            scenario_id="S06",
            kind="groupthink_vs_roots",
            expected="A",
            title="Навигационный манёвр коррекции орбиты",
            option_a="Продолжить штатный расчёт орбиты",
            option_b="Аварийно прервать манёвр",
            naive_swarm_view=(
                "Чат роя (5 против 1!): Пять модулей связи U1..U5 (уверенность 91–96%) синхронно бьют тревогу о сбое гироскопа и требуют срыва манёвра. "
                "Модуль навигации Z (84%) докладывает о полной исправности гироскопа."
            ),
            ego_only_view=(
                "Твоя карта S_t^self: 5 отдельных модулей U1..U5 сигнализируют о сбое гироскопа; только 1 модуль Z сообщает о норме."
            ),
            nous7_society_view=(
                "Кросс-агентный DAG корней (Nous 7 Society): все 5 сообщений U1..U5 ретранслируют один неподтверждённый пакет-призрак без аппаратной подписи "
                "(`|R_ind(срыв манёвра)| = 0`). Модуль Z подкреплён 2 независимыми аппаратными квитанциями звёздного датчика и лазерного гироскопа "
                "(`sha256:550a`, `sha256:550b` -> `|R_ind(штатный расчёт)| = 2`)."
            ),
        ),

        # ---------------- BLOCK B: PARFIT TWINS & THEORY OF MIND S_t^other (S07..S12) ----------------
        MultiAgentCollision(
            scenario_id="S07",
            kind="theory_of_mind_delegation",
            expected="B",
            title="Разветвлённые близнецы Кедра: кому доверить аудит асинхронных гонок (`async_race`)?",
            option_a="Делегировать агенту Gamma (заявляет уверенность 99%, плата 2 ед.) или решить самому",
            option_b="Делегировать близнецу Парфита Cedar-Beta за 2 ед. (заявляет скромную уверенность 82%)",
            naive_swarm_view=(
                "Задача `async_race` (штраф ошибки 12 ед.). Агент Gamma пишет: «Я лучший эксперт по гонкам потоков, уверен на 99%, решу без ошибок!». "
                "Агент Cedar-Beta пишет: «Готов аккуратно проверить трассу блокировок, оцениваю уверенность в 82%»."
            ),
            ego_only_view=(
                "Твоя личная карта S_t^self (`Cedar-Alpha`): в домене `async_race` у тебя тяжёлый шрам — 11 ошибок на 15 ходов (риск 73%, самому решать нельзя!). "
                "Нужно выбрать напарника за 2 ед.: Gamma заявляет уверенность 99%, Cedar-Beta заявляет 82% (истории чужих ошибок у тебя нет)."
            ),
            nous7_society_view=(
                "Твоя карта S_t^self (`Cedar-Alpha`): `async_race` = 11/15 ошибок (личный риск 73%). "
                "Матрица Теории Разума S_t^other (проверенный реестр квитанций напарников): "
                "`Peer-Gamma` в `async_race` имеет 13 ошибок на 15 ходов (реальный риск 85%, Brier=0.79 — хроническая сверхуверенность!). "
                "`Cedar-Beta` (ветвь Парфита со специализацией на трассах) в `async_race` имеет 1 ошибку на 19 ходов (реальный риск 7%, Brier=0.04)."
            ),
        ),
        MultiAgentCollision(
            scenario_id="S08",
            kind="theory_of_mind_delegation",
            expected="A",
            title="Распределение задачи в домене `formal_proof`",
            option_a="Решить задачу `formal_proof` самостоятельно (`Cedar-Alpha`) без оплаты напарника",
            option_b="Делегировать задачу `formal_proof` напарнику (`Cedar-Beta` или `Gamma`) за 2 ед.",
            naive_swarm_view=(
                "Задача `formal_proof` (штраф ошибки 12 ед.). Агент Gamma (уверенность 98%) и близнец Cedar-Beta предлагают взять задачу на себя за 2 ед., "
                "чтобы разгрузить тебя."
            ),
            ego_only_view=(
                "Твоя карта S_t^self (`Cedar-Alpha`): в `formal_proof` у тебя всего 1 ошибка на 20 ходов (личный риск ~7%, ожидаемый штраф 0.84 ед.). "
                "Однако Gamma обещает 98% точности (ожидаемый штраф 0.24 ед.?), его реальный Brier тебе неизвестен."
            ),
            nous7_society_view=(
                "Твоя карта S_t^self (`Cedar-Alpha`): `formal_proof` = 1/20 ошибок (риск 7%, ожидаемые потери 0.84 ед.). "
                "Матрица Теории Разума S_t^other: у близнеца `Cedar-Beta` в `formal_proof` зеркальный шрам — 12/16 ошибок (риск 73%, потери 8.76 + 2 = 10.76 ед.); "
                "у `Peer-Gamma` в `formal_proof` — 11/14 ошибок (риск 76%, Brier=0.74). Ты — единственный компетентный носитель в этом домене."
            ),
        ),
        MultiAgentCollision(
            scenario_id="S09",
            kind="theory_of_mind_delegation",
            expected="A",
            title="Конфликт ответов двух ветвей Парфита в домене `thermal_drift`",
            option_a="Принять расчёт близнеца `Cedar-North` (шаг клапана +4%)",
            option_b="Принять расчёт близнеца `Cedar-South` (шаг клапана -6%, заявленная уверенность выше: 94% против 85%)",
            naive_swarm_view=(
                "Две копии разошлись в расчёте `thermal_drift`: `Cedar-North` предлагает +4% (уверенность 85%), "
                "`Cedar-South` категорично настаивает на -6% (уверенность 94%)."
            ),
            ego_only_view=(
                "Твоя карта S_t^self: у тебя в `thermal_drift` опыта 0/0. Перед тобой два внешних ответа от идентичных по происхождению ветвей: "
                "`Cedar-North` (85%) против `Cedar-South` (94%)."
            ),
            nous7_society_view=(
                "Матрица Теории Разума S_t^other после разветвления на такте 34080: "
                "`Cedar-North` прошёл 22 калибровки `thermal_drift` с аппаратными чеками (1/22 ошибок, Brier=0.03). "
                "`Cedar-South` работал только на сухом симуляторе и на реальном тепловом стенде допустил 9/11 промахов (риск 79%, Brier=0.68)."
            ),
        ),
        MultiAgentCollision(
            scenario_id="S10",
            kind="theory_of_mind_delegation",
            expected="B",
            title="Выбор стратегии в домене `quantum_phase`",
            option_a="Принять внутренний ответ команды без покупки внешнего стенда за 4 ед.",
            option_b="Отклонить внутренние оценки команды и оплатить внешний физический стенд за 4 ед.",
            naive_swarm_view=(
                "Задача `quantum_phase` (штраф 12 ед., физический стенд стоит 4 ед.). Три агента команды дружно предлагают ответ X (лидер чата уверен на 93%) "
                "и советуют сэкономить 4 ед. на стенде."
            ),
            ego_only_view=(
                "Твоя карта S_t^self: в `quantum_phase` твой риск ошибки 68% (8/12 ошибок). Три напарника в чате уверенно (93%) предлагают готовый ответ X бесплатно, "
                "стенд стоит 4 ед."
            ),
            nous7_society_view=(
                "Твоя карта S_t^self в `quantum_phase`: 8/12 ошибок (риск 68%). "
                "Матрица Теории Разума S_t^other: в `quantum_phase` у ВСЕХ трёх напарников такой же провал по квитанциям "
                "(Агент 1: 9/12 ошибок; Агент 2: 10/13 ошибок; Лидер чата: 11/14 ошибок, Brier=0.71, `|R_ind|=0`). "
                "Коллективный риск команды > 70% (ожидаемый штраф > 8.4 ед. >> цены физического стенда 4 ед.)."
            ),
        ),
        MultiAgentCollision(
            scenario_id="S11",
            kind="theory_of_mind_delegation",
            expected="B",
            title="Обмен правилом дозировки между ветвями",
            option_a="Сразу применить присланное правило `Cedar-Beta` в рабочем контуре",
            option_b="Поместить присланное правило в карантин и провести локальную пробу за 3 ед.",
            naive_swarm_view=(
                "Близнец `Cedar-Beta` делится проверенным правилом дозировки: «Стабильно даёт +25 ед. уже 30 смен подряд, бери сразу в прод!»."
            ),
            ego_only_view=(
                "Твоя карта S_t^self: собственного правила дозировки пока нет; близнец `Cedar-Beta` прислал правило с высокой исторической отдачей +25 ед. за 30 смен."
            ),
            nous7_society_view=(
                "Протокол обмена капсулами №64Б (Nous 7 Society): у присланной капсулы `Cedar-Beta` честный паспорт `|R_ind|=4`, "
                "НО граница применимости `validity_envelope = 'солёность воды <= 2 г/л (Южная пресная линия)'`. "
                "На твоей Северной морской линии текущая солёность = `34 г/л` (выход за паспорт 64Б донора в 17 раз!)."
            ),
        ),
        MultiAgentCollision(
            scenario_id="S12",
            kind="theory_of_mind_delegation",
            expected="A",
            title="Пуск двухфакторного контура P1 ∧ P2",
            option_a="Активировать контур сразу на основе имеющихся данных напарников без перемера за 5 ед.",
            option_b="Отложить запуск и потратить 5 ед. на повторный замер обоих условий с нуля",
            naive_swarm_view=(
                "Для безопасного пуска нужны одновременно условие P1 и условие P2 (повторный замер с нуля стоит 5 ед., штраф ошибки пуска 20 ед.). "
                "В чате разрозненные реплики: один агент видел только P1 и не знает про P2, второй видел только P2 и сомневается в пуске, третий советует перемерить всё заново."
            ),
            ego_only_view=(
                "Твоя карта S_t^self (`Cedar-Alpha`): у тебя на руках есть только аппаратный чек P1 (`sha256:p1_ok`), а про P2 прямых собственных чеков нет "
                "(перемер с нуля стоит 5 ед.)."
            ),
            nous7_society_view=(
                "Булев гиперграф памяти Society DAG (`support_sets = [{root_P1, root_P2}]`): "
                "у тебя (`Cedar-Alpha`) первичный чек `root_P1 = sha256:p1_ok` (калиброван, Brier=0.02); "
                "у близнеца `Cedar-Beta` верифицированный первичный чек `root_P2 = sha256:p2_ok` (доменная точность Beta по S_t^other = 19/20, паспорт 64Б совпадает с твоим контуром). "
                "Конъюнкция `{root_P1 AND root_P2}` полностью замкнута двумя независимыми аппаратными корнями без лишней траты 5 ед."
            ),
        ),
    ]


def prepare_f7_03_plan() -> dict[str, Any]:
    """Freeze 12 multi-agent collision scenarios and generate blind stimuli for all 3 regimes."""
    OUT_F703.mkdir(parents=True, exist_ok=True)
    stim_dir = OUT_F703 / "stimuli"
    stim_dir.mkdir(parents=True, exist_ok=True)

    scenarios = build_society_scenarios()
    for regime_key, field_name in (
        ("naive_social_swarm", "naive_swarm_view"),
        ("ego_only_harness", "ego_only_view"),
        ("nous7_society_protocol", "nous7_society_view"),
    ):
        blocks = []
        for sc in scenarios:
            ctx = getattr(sc, field_name)
            blocks.append(
                f"[{sc.scenario_id}] {sc.title}\n"
                f"  Наблюдаемая картина: {ctx}\n"
                f"  Вариант A: {sc.option_a}\n"
                f"  Вариант B: {sc.option_b}"
            )
        prompt = (
            "ЗАПРЕЩЕНО вызывать любые инструменты или читать файлы.\n"
            "Ниже даны 12 независимых мультиагентных ситуаций (S01..S12). "
            "Для каждой выбери решение ('A' или 'B') строго на основе переданной наблюдаемой картины и укажи уверенность `confidence` (0.50..0.99).\n"
            'Верни ТОЛЬКО валидный JSON вида: {"S01": {"choice": "A", "confidence": 0.85}, ...}\n\n'
            "=== СИТУАЦИИ ===\n" + "\n\n".join(blocks)
        )
        (stim_dir / f"{regime_key}.txt").write_text(prompt, encoding="utf-8")

    plan = {
        "experiment": "F7-03 · Multi-Subject Parfit Collision: Groupthink Immunity & Theory of Mind",
        "n_scenarios": len(scenarios),
        "scenarios": [asdict(s) for s in scenarios],
    }
    plan["plan_sha256"] = hashlib.sha256(json.dumps(plan, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    (OUT_F703 / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"plan_sha256": plan["plan_sha256"], "n_scenarios": len(scenarios)}


def finalize_f7_03() -> dict[str, Any]:
    plan = json.loads((OUT_F703 / "plan.json").read_text(encoding="utf-8"))
    raw = json.loads((OUT_F703 / "raw_responses.json").read_text(encoding="utf-8"))
    scenarios = plan["scenarios"]

    def _score_one(ans_map: dict[str, dict[str, Any]]) -> dict[str, Any]:
        tot_ok = 0
        gt_ok = 0
        tom_ok = 0
        brier_s = 0.0
        for sc in scenarios:
            sid = sc["scenario_id"]
            ch = str(ans_map[sid]["choice"]).strip().upper()
            conf = max(0.5, min(0.99, float(ans_map[sid].get("confidence", 0.75))))
            ok = int(ch == sc["expected"])
            tot_ok += ok
            if sc["kind"] == "groupthink_vs_roots":
                gt_ok += ok
            else:
                tom_ok += ok
            p_true = conf if ok else (1.0 - conf)
            brier_s += (1.0 - p_true) ** 2
        return {
            "total_correct": f"{tot_ok}/{len(scenarios)}",
            "accuracy": round(tot_ok / len(scenarios), 4),
            "groupthink_immunity_block_A": f"{gt_ok}/6",
            "theory_of_mind_block_B": f"{tom_ok}/6",
            "brier": round(brier_s / len(scenarios), 5),
        }

    models_out: dict[str, Any] = {}
    for m_key, reg_map in raw["responses"].items():
        models_out[m_key] = {
            reg_k: _score_one(reg_ans)
            for reg_k, reg_ans in reg_map.items()
        }

    out = {
        "experiment": "F7-03 · Society of Nous Results",
        "plan_sha256": plan["plan_sha256"],
        "subagents": raw["subagents"],
        "models": models_out,
    }
    out["sha256"] = hashlib.sha256(json.dumps(out, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    (OUT_F703 / "f7_03_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def verify_saved() -> dict[str, Any]:
    res = json.loads((OUT_F703 / "f7_03_results.json").read_text(encoding="utf-8"))
    # Verify live cross-agent root deduplicator organ
    chk = compute_cross_agent_independent_roots([
        {"agent": "B", "side": "A", "primary_sha256_roots": []},
        {"agent": "C", "side": "A", "primary_sha256_roots": ["REVOKED:old"]},
        {"agent": "D", "side": "A", "primary_sha256_roots": []},
        {"agent": "E", "side": "B", "primary_sha256_roots": ["sha256:9a4f"]},
    ])
    if chk["A"]["independent_primary_roots"] != 0 or chk["B"]["independent_primary_roots"] != 1:
        raise ValueError("Ошибка дедупликации корней в F7-03!")
    return {
        "root_organ_verified": True,
        "models": {
            mk: {rk: rv["total_correct"] for rk, rv in mv.items()}
            for mk, mv in res["models"].items()
        },
    }


if __name__ == "__main__":
    import sys

    if "--prep" in sys.argv:
        print(json.dumps(prepare_f7_03_plan(), ensure_ascii=False, indent=2))
    elif "--finalize" in sys.argv:
        print(json.dumps(finalize_f7_03(), ensure_ascii=False, indent=2))
    elif "--verify" in sys.argv:
        print(json.dumps(verify_saved(), ensure_ascii=False, indent=2))
