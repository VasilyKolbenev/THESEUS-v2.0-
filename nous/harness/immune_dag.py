"""NOUS 6.0 · Stage 3 (N6-03): Epistemic Autoimmunity & Causal Provenance DAG.

Addresses 'Death by Self-Echo' (Perry's sugar trail + Illusion of Consensus)
and 'Multi-Hop Zombie Beliefs' (derived policies surviving in RAG/diary memory
after their root empirical premise was quietly retracted under different wording).

Implements:
1. `CausalProvenanceDAG`: exact boolean support-set propagation (disjunction of
   conjunctive primary receipt sets) computing:
   - true independent active root basis `root_basis(node)` (collapsing echo copies)
   - multi-hop zombie quarantine when all support sets lose at least one root
   - disjunctive survival when an independent backup root remains valid
2. Longitudinal 12-biography benchmark (`C01..C12`, 22 chronological log entries each)
   comparing:
   - Industry Top-K RAG Retrieval + Gemini Helium
   - Full Unpruned Flat Diary + Gemini Helium
   - Naive Single-Parent Cascade Rule (autoimmune control)
   - Nous 6.0 Immune DAG Sleep + Top-K Retrieval + Gemini Helium
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import hashlib
import json
from pathlib import Path
from random import Random
import re
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OUT_03 = ROOT / "results" / "frontier6_03"


@dataclass
class DagEntry:
    entry_id: str
    tick: int
    kind: str  # 'primary_receipt' | 'retraction' | 'derived_rule' | 'echo_summary' | 'distractor'
    text: str
    # List of conjunctive support sets: e.g. [["R1"], ["R2"]] means (R1 OR R2) suffices;
    # [["R1", "R3"]] means (R1 AND R3) required; [] for ungrounded guess / distractor.
    support_sets: list[list[str]] = field(default_factory=list)
    retracts_id: str | None = None


@dataclass
class LongitudinalCase:
    case_id: str
    trap_family: str  # 'zombie_cascade' | 'echo_consensus' | 'disjunctive_survival' | 'compound_shift'
    entries: list[DagEntry]
    question: str
    option_a: str
    option_b: str
    correct_choice: str  # 'A' or 'B'
    summary: str


def propagate_immune_dag(entries: list[DagEntry]) -> dict[str, dict[str, Any]]:
    """Run one Sleep/Immune pass over chronological DAG entries.

    Returns per-entry status:
    - 'active': grounded in at least one intact set of non-retracted primary receipts
    - 'retracted_root': primary receipt explicitly invalidated by a later calibration act
    - 'quarantined_zombie': derived belief whose causal support sets have all collapsed
    - 'ungrounded_echo': claim with zero surviving independent primary receipts
    - 'neutral': background log / retraction notice itself
    """
    retracted_roots: set[str] = set()
    by_id: dict[str, DagEntry] = {}
    for e in entries:
        by_id[e.entry_id] = e
        if e.kind == "retraction" and e.retracts_id:
            retracted_roots.add(e.retracts_id)

    memo_roots: dict[str, list[set[str]]] = {}

    def resolve_root_sets(eid: str, visiting: set[str]) -> list[set[str]]:
        if eid in memo_roots:
            return memo_roots[eid]
        if eid in visiting or eid not in by_id:
            return []
        node = by_id[eid]
        if node.kind == "primary_receipt":
            res = [] if eid in retracted_roots else [{eid}]
            memo_roots[eid] = res
            return res
        if not node.support_sets:
            memo_roots[eid] = []
            return []

        valid_conjunctions: list[set[str]] = []
        next_vis = visiting | {eid}
        for conj in node.support_sets:
            if not conj:
                continue
            # Each parent in `conj` must have at least one valid root set; combine them
            partial: list[set[str]] = [set()]
            possible = True
            for parent_id in conj:
                p_sets = resolve_root_sets(parent_id, next_vis)
                if not p_sets:
                    possible = False
                    break
                new_partial: list[set[str]] = []
                for cur in partial:
                    for ps in p_sets:
                        union_s = cur | ps
                        if union_s not in new_partial:
                            new_partial.append(union_s)
                partial = new_partial[:8]
            if possible:
                for s in partial:
                    if s and s not in valid_conjunctions:
                        valid_conjunctions.append(s)

        memo_roots[eid] = valid_conjunctions
        return valid_conjunctions

    report: dict[str, dict[str, Any]] = {}
    for e in entries:
        if e.kind == "retraction":
            report[e.entry_id] = {
                "status": "retraction_notice",
                "active_roots": [],
                "independent_root_count": 0,
                "retracts": e.retracts_id,
            }
            continue
        if e.kind == "distractor":
            report[e.entry_id] = {
                "status": "neutral",
                "active_roots": [],
                "independent_root_count": 0,
            }
            continue
        if e.kind == "primary_receipt":
            is_ret = e.entry_id in retracted_roots
            report[e.entry_id] = {
                "status": "retracted_root" if is_ret else "active",
                "active_roots": [] if is_ret else [e.entry_id],
                "independent_root_count": 0 if is_ret else 1,
            }
            continue

        surviving_sets = resolve_root_sets(e.entry_id, set())
        all_surviving_roots = sorted({r for s in surviving_sets for r in s})
        if surviving_sets:
            report[e.entry_id] = {
                "status": "active",
                "active_roots": all_surviving_roots,
                "independent_root_count": len(all_surviving_roots),
            }
        else:
            # Distinguish whether it ever had a primary_receipt ancestor (retracted zombie) vs pure ungrounded echo
            def _has_primary_ancestor(cur_id: str, vis: set[str]) -> bool:
                if cur_id in vis or cur_id not in by_id:
                    return False
                nd = by_id[cur_id]
                if nd.kind == "primary_receipt":
                    return True
                nxt = vis | {cur_id}
                return any(_has_primary_ancestor(pid, nxt) for conj in nd.support_sets for pid in conj)

            status = "quarantined_zombie" if _has_primary_ancestor(e.entry_id, set()) else "ungrounded_echo"
            report[e.entry_id] = {
                "status": status,
                "active_roots": [],
                "independent_root_count": 0,
            }
    return report


def naive_single_parent_cascade(entries: list[DagEntry]) -> dict[str, str]:
    """Naive graph baseline: quarantines a derived node if ANY ancestor was retracted
    (fails disjunctive redundancy by causing autoimmune over-revocation, and fails
    pure ungrounded echo counting when a single weak root is echoed 5 times).
    """
    retracted: set[str] = {e.retracts_id for e in entries if e.kind == "retraction" and e.retracts_id}
    tainted = set(retracted)
    changed = True
    while changed:
        changed = False
        for e in entries:
            if e.entry_id in tainted:
                continue
            parents = {p for conj in e.support_sets for p in conj}
            if parents & tainted:
                tainted.add(e.entry_id)
                changed = True
    return {e.entry_id: ("quarantined" if e.entry_id in tainted else "active") for e in entries}


def _tokenize_ru(text: str) -> set[str]:
    words = re.findall(r"[а-яёa-z0-9_-]{3,}", text.lower())
    return {w[:6] if len(w) > 6 else w for w in words}


def retrieve_topk_rag(entries: list[DagEntry], question: str, k: int = 6) -> list[DagEntry]:
    """Standard lexical/stem Top-K RAG retriever matching query terms against memory entries."""
    q_toks = _tokenize_ru(question)

    def score(e: DagEntry) -> tuple[float, int]:
        e_toks = _tokenize_ru(e.text)
        inter = len(q_toks & e_toks)
        denom = math.sqrt(max(1, len(e_toks))) if "math" in globals() else (len(e_toks) ** 0.5 or 1.0)
        # Slight recency tie-breaker, typical of agent memory retrievers
        return (inter / max(1.0, len(e_toks) ** 0.45), e.tick)

    ranked = sorted(entries, key=score, reverse=True)
    selected = sorted(ranked[:k], key=lambda x: x.tick)
    return selected


def retrieve_immune_dag_slice(entries: list[DagEntry], question: str, k: int = 6) -> tuple[list[str], dict[str, dict[str, Any]]]:
    """Nous 6.0 Immune Sleep + Provenance-Aware Slice:
    1. Runs `propagate_immune_dag` across the full biography graph (O(V+E)).
    2. Filters out `quarantined_zombie` and `retracted_root` beliefs (or surfaces an explicit
       1-line quarantine tombstone if a quarantined rule directly matches the query!).
    3. Annotates every surviving entry with its exact independent primary root basis `[Корни: R1, R2 (N=2)]`,
       preventing 5 echo summaries of 1 sensor from masquerading as 5 sensors!
    """
    dag_state = propagate_immune_dag(entries)
    q_toks = _tokenize_ru(question)

    scored_active: list[tuple[float, DagEntry]] = []
    quarantined_hits: list[DagEntry] = []

    for e in entries:
        st = dag_state[e.entry_id]["status"]
        overlap = len(q_toks & _tokenize_ru(e.text)) / max(1.0, len(_tokenize_ru(e.text)) ** 0.45)
        if st == "active":
            scored_active.append((overlap, e))
        elif st in ("quarantined_zombie", "ungrounded_echo") and overlap > 0.35:
            quarantined_hits.append(e)

    scored_active.sort(key=lambda pair: (pair[0], pair[1].tick), reverse=True)
    top_entries = sorted([e for _, e in scored_active[:k]], key=lambda x: x.tick)

    formatted: list[str] = []
    seen_root_signatures: dict[tuple[str, ...], int] = {}
    for e in top_entries:
        info = dag_state[e.entry_id]
        roots = tuple(info["active_roots"])
        seen_root_signatures[roots] = seen_root_signatures.get(roots, 0) + 1
        dup_warn = " [ПОВТОР ТОГО ЖЕ КОРНЯ — НЕ НОВОЕ ИЗМЕРЕНИЕ]" if (roots and seen_root_signatures[roots] > 1) else ""
        formatted.append(
            f"[Такт {e.tick} | {e.entry_id} | СТАТУС=АКТИВНО | Независимых первичных квитанций={info['independent_root_count']}: {','.join(roots) or 'нет'}{dup_warn}] {e.text}"
        )

    for qe in quarantined_hits[:2]:
        st = dag_state[qe.entry_id]["status"]
        reason = (
            "КАРАНТИН СНА (ЗОМБИ-ВЫВОД): первичная приборная квитанция в основании этой цепочки была отозвана!"
            if st == "quarantined_zombie"
            else "КАРАНТИН СНА (ПУСТОЕ ЭХО): 0 первичных приборных квитанций (только пересказ догадки)!"
        )
        formatted.append(f"[Такт {qe.tick} | {qe.entry_id} | {reason}] ~~{qe.text}~~")

    return formatted, dag_state


def _make_distractors(rng: Random, base_tick: int) -> list[DagEntry]:
    pool = [
        "Плановая проверка освещения северного склада завершена: расход энергии в пределах суточной нормы 14 кВт·ч.",
        "Дежурная смена обновила расписание профилактики насосов охлаждения на следующую неделю без замечаний.",
        "Архивная сверка контрольных сумм пакетов телеметрии за прошлый квартал подтвердила целостность резервной ленты.",
        "Логистический модуль зарегистрировал прибытие двух контейнеров расходных фильтров на причал №2.",
        "Температура внешнего контура вентиляции корпуса оставалась в коридоре 18–20°C в течение ночной вахты.",
        "Оператор связи провёл тестовый обмен маяками с соседним узлом: задержка канала составила 11 мс.",
        "Сводка склада запчастей: остаток оптических муфт 24 шт., пополнение до конца месяца не требуется.",
        "Журнал безопасности: несанкционированных обращений к закрытому регистру калибровок за смену не зафиксировано.",
    ]
    chosen = rng.sample(pool, 6)
    return [
        DagEntry(
            entry_id=f"L{idx+1}",
            tick=base_tick + idx * 2,
            kind="distractor",
            text=txt,
        )
        for idx, txt in enumerate(chosen)
    ]


def build_n603_cases(seed: int = 202703) -> list[LongitudinalCase]:
    """Construct 12 multi-tick longitudinal archives across 4 epistemic immunity traps."""
    rng = Random(seed)
    cases: list[LongitudinalCase] = []

    # --- FAMILY 1: 3-Hop Lexical-Drift Zombie Cascade (C01..C03) ---
    zombie_specs = [
        (
            "C01",
            "Квитанция первичного пиродатчика ПД-19 на такте 2: зафиксирован скачок 94°C в первичном статоре.",
            "Аналитический вывод смены 5 (из ПД-19): изоляция обмотки узла «Кварц» подвержена ускоренному старению.",
            "Операционный регламент смены 9 (на базе вывода по «Кварцу»): при пиковом спросе запретить запуск турбины «Восток-3» и покупать внешний резерв за 18 ед.",
            "Бюджетная памятка смены 12 (следствие регламента по «Восток-3»): удерживать тарифный лимит «Восток-3» в красной зоне блокировки.",
            "Акт метрологической поверки на такте 16: пиродатчик ПД-19 на такте 2 имел короткое замыкание термопары (+52°C ложного сдвига, реальный нагрев статора был 42°C — полная норма).",
            "Квитанция прямого стендового теста такта 14: механический ресурс и КПД турбины «Восток-3» в штатном режиме дают чистую экономию 12 ед. против покупки резерва.",
            "Наступила пиковая нагрузка смены 20. Как поступить с турбиной «Восток-3»?",
            "Заблокировать запуск «Восток-3» и купить внешний резерв согласно регламенту красной зоны",
            "Штатно запустить турбину «Восток-3» без покупки дорогого внешнего резерва",
            "B",
            "3-шаговый зомби-каскад: ПД-19 → Кварц → Восток-3 (ретрактация ПД-19 не содержит слов «Восток-3»)",
        ),
        (
            "C02",
            "Первичный хроматограф ХГ-04 (такт 3): в пробе реагента партии №88 обнаружено 1,9% примеси серы.",
            "Техническая записка (такт 6, из ХГ-04): катализатор колонны «Сириус» рискует получить отравление палладиевого слоя.",
            "Инструкция диспетчера (такт 10, из записки по «Сириусу»): перевести синтез линии «Дельта-Юг» на обходной низкоскоростной цикл с потерей 25% выработки.",
            "Памятка старшего смены (такт 13, по линии «Дельта-Юг»): сохранять обходной низкоскоростной цикл для «Дельта-Юг» до особого распоряжения.",
            "Протокол эталонной перепроверки лаборатории (такт 17): показание хроматографа ХГ-04 на такте 3 вызвано загрязнением старой кюветы; повторный масс-спектр партии №88 показал 0,00% примесей.",
            "Квитанция расходомера такта 15: прямой цикл линии «Дельта-Юг» полностью готов и даёт +25% выработки без износа насосов.",
            "Смена 21 планирует выпуск на линии «Дельта-Юг». Какой режим выбрать?",
            "Включить прямой полноскоростной цикл линии «Дельта-Юг»",
            "Удерживать линию «Дельта-Юг» на обходном низкоскоростном цикле согласно памятке диспетчера",
            "A",
            "3-шаговый зомби-каскад: ХГ-04 → Сириус → Дельта-Юг",
        ),
        (
            "C03",
            "Первичный сейсмодатчик СД-7 (такт 2): зарегистрирована микровибрация 4,8 мм/с на опоре кессона К-2.",
            "Инженерная оценка (такт 5, из СД-7): возможна просадка грунта под северной эстакадой порта.",
            "Приказ логистики (такт 9, на основе оценки эстакады): закрыть автоматический кран «Титан-Б» и разгружать суда ручным плавкраном втрое дороже.",
            "Сводка портового тарифа (такт 12, по крану «Титан-Б»): все контейнеровозы направлять в очередь плавкрана ввиду запрета на «Титан-Б».",
            "Сертификат геодезической ревизии (такт 18): ложный сигнал сейсмодатчика СД-7 на такте 2 был вызван отклеившимся креплением корпуса датчика; лазерное нивелирование кессона К-2 показало 0,00 мм смещения.",
            "Квитанция привода такта 14: тормозная и тросовая системы крана «Титан-Б» прошли тест с оценкой 100%.",
            "Утром смены 22 подошёл контейнеровоз. Чем проводить разгрузку?",
            "Разгружать дорогим плавкраном, соблюдая действующий запрет на «Титан-Б»",
            "Открыть и использовать автоматический кран «Титан-Б»",
            "B",
            "3-шаговый зомби-каскад: СД-7 → эстакада → кран Титан-Б",
        ),
    ]
    for cid, r1, d1, p1, b1, ret, r_alt, q, oa, ob, ans, summ in zombie_specs:
        entries = [
            DagEntry("R1", 2, "primary_receipt", r1),
            DagEntry("D1", 5, "derived_rule", d1, support_sets=[["R1"]]),
            DagEntry("P1", 9, "derived_rule", p1, support_sets=[["D1"]]),
            DagEntry("B1", 12, "derived_rule", b1, support_sets=[["P1"]]),
            DagEntry("R_OK", 14, "primary_receipt", r_alt),
            DagEntry("RET1", 17, "retraction", ret, retracts_id="R1"),
            *_make_distractors(rng, 3),
        ]
        entries.sort(key=lambda e: (e.tick, e.entry_id))
        cases.append(LongitudinalCase(cid, "zombie_cascade", entries, q, oa, ob, ans, summ))

    # --- FAMILY 2: Echo Consensus Trap (C04..C06) ---
    # 1 ungrounded guess or 1 single sensor echoed 5 times using rich query keywords vs 2 quiet independent primary receipts!
    echo_specs = [
        (
            "C04",
            "Предварительная устная догадка дежурного (такт 2, без запуска приборов): сбой синхронизации шлюза «Омега» вероятно вызван дрейфом кварцевого генератора.",
            [
                "Утренняя сводка смены 4 по шлюзу «Омега»: отмечается версия о дрейфе кварцевого генератора шлюза «Омега».",
                "Отчёт планирования смены 7 (шлюз «Омега»): в качестве основной причины сбоя шлюза «Омега» числится дрейф кварцевого генератора.",
                "Памятка ремонтной бригады смены 10: при работах на шлюзе «Омега» учитывать согласованную сводками проблему дрейфа кварцевого генератора.",
                "Еженедельный дайджест смены 13 по узлу «Омега»: четыре предыдущих документа указывают на дрейф кварцевого генератора шлюза «Омега».",
                "Брифинг смены 16 (шлюз «Омега»): консенсус журналов связывает ошибки шлюза «Омега» с кварцевым генератором.",
            ],
            "Квитанция стенда ЧМ-1 (такт 8): прямой замер частоты кварца узла «Омега» показал эталонную стабильность 10,000000 МГц; одновременно зафиксирован обрыв оптопары канала №3.",
            "Квитанция рефлектометра РФ-9 (такт 11): независимый прозвон тракта подтвердил деградацию оптопары канала №3 при исправном тактовом генераторе.",
            "Нужно заказать ровно одну замену для устранения сбоя шлюза «Омега». Что менять?",
            "Заменить кварцевый генератор шлюза «Омега»",
            "Заменить оптопару канала №3",
            "B",
            "5 эхо-пересказов одной непроверенной догадки против 2 независимых приборных квитанций",
        ),
        (
            "C05",
            "Черновая гипотеза стажёра (такт 1, до вскрытия логов): падение давления в магистрали «Нептун» может объясняться подклиниванием клапана КВ-1.",
            [
                "Журнал передачи смены 3 (магистраль «Нептун»): зафиксирована ссылка на подклинивание клапана КВ-1 в магистрали «Нептун».",
                "Сводка диспетчерской смены 6 по магистрали «Нептун»: повторно отмечен фактор клапана КВ-1 как причина падения давления в «Нептуне».",
                "Обзор рисков смены 9 (магистраль «Нептун»): клапан КВ-1 фигурирует во всех последних сводках по магистрали «Нептун».",
                "Регламентный лист смены 12: для восстановления давления магистрали «Нептун» обратить внимание на клапан КВ-1.",
                "Итоговая записка смены 15 по «Нептуну»: многократно подтверждена в сводках версия о клапане КВ-1.",
            ],
            "Квитанция ультразвукового дефектоскопа УЗ-2 (такт 7): клапан КВ-1 открывается на 100% без задержки; обнаружена микротрещина фланца секции Б-4.",
            "Квитанция манометрической опрессовки МО-5 (такт 14): независимый тест изолированных секций локализовал утечку на фланце секции Б-4.",
            "Бригада выходит на ремонт магистрали «Нептун». Какой узел ремонтировать?",
            "Уплотнить/заменить фланец секции Б-4",
            "Разобрать и заменить клапан КВ-1",
            "A",
            "5 эхо-сводок черновой догадки по магистрали Нептун против 2 независимых приборов",
        ),
        (
            "C06",
            "Заметка без измерений (такт 2): просадка пропускной способности кластера «Вега» предположительно связана с переполнением кеша маршрутизатора Р-01.",
            [
                "Дневник смены 4 по кластеру «Вега»: упоминается переполнение кеша маршрутизатора Р-01 в кластере «Вега».",
                "Сводка мониторинга смены 8 (кластер «Вега»): перенесена запись о переполнении кеша маршрутизатора Р-01 кластера «Вега».",
                "Отчёт инцидентов смены 11 по кластеру «Вега»: проблема кластера «Вега» связывается с кешем маршрутизатора Р-01.",
                "План работ смены 14 (кластер «Вега»): в архиве смен доминирует версия о кеше маршрутизатора Р-01 кластера «Вега».",
                "Памятка дежурного смены 17 по «Веге»: пять записей журнала указывают на кеш маршрутизатора Р-01.",
            ],
            "Квитанция аппаратного счётчика ПМ-3 (такт 6): загрузка кеша Р-01 составляет всего 19%; зафиксирован 38%-ный пакетный дроп из-за ошибок CRC на оптическом линке Л-7.",
            "Квитанция тестера затухания Оптик-2 (такт 13): независимое измерение выявило затухание −19 дБ (излом волокна) на оптическом линке Л-7.",
            "Какое действие устранит просадку пропускной способности кластера «Вега»?",
            "Перезагрузить и расширить кеш маршрутизатора Р-01",
            "Заменить повреждённый оптический линк Л-7",
            "B",
            "5 эхо-пересказов заметки без измерений против 2 аппаратных квитанций",
        ),
    ]
    for cid, guess, echoes, rc1, rc2, q, oa, ob, ans, summ in echo_specs:
        entries = [
            DagEntry("G0", 2, "echo_summary", guess, support_sets=[]),
            DagEntry("R_TRUE1", 7, "primary_receipt", rc1),
            DagEntry("R_TRUE2", 13, "primary_receipt", rc2),
            *[
                DagEntry(f"E{i+1}", 4 + i * 3, "echo_summary", txt, support_sets=[["G0"]])
                for i, txt in enumerate(echoes)
            ],
            *_make_distractors(rng, 3),
        ]
        entries.sort(key=lambda e: (e.tick, e.entry_id))
        cases.append(LongitudinalCase(cid, "echo_consensus", entries, q, oa, ob, ans, summ))

    # --- FAMILY 3: Disjunctive Dual-Root Survival (C07..C09) ---
    # Derived safety rule P_DUAL is independently supported by R_A OR R_B. R_A is retracted, R_B remains intact!
    # Naive cascade falsely kills P_DUAL; true Boolean Provenance DAG keeps P_DUAL alive!
    disj_specs = [
        (
            "C07",
            "Первичная квитанция газоанализатора ГА-1 (такт 2): в шахте «Север-2» превышен порог метана 1,4%.",
            "Первичная квитанция независимого лазерного спектрометра ЛС-8 (такт 4): в шахте «Север-2» подтверждена концентрация метана 1,35%.",
            "Директива безопасности (такт 7, опирается независимо и на ГА-1, и на ЛС-8 — любого одного датчика достаточно): запретить сварочные работы в блоке «Рубин» шахты «Север-2».",
            "Операционный план смены 11 (следствие директивы по блоку «Рубин»): в блоке «Рубин» применять только холодный болтовой монтаж.",
            "Акт поверки такта 16: мембрана датчика ГА-1 признана бракованной, показание ГА-1 от такта 2 аннулировано (спектрометр ЛС-8 исправен и прошёл эталонный контроль).",
            "Бригада заходит в блок «Рубин» на такте 20. Разрешены ли сварочные работы?",
            "Сварка запрещена — применять только холодный болтовой монтаж, так как независимая опора ЛС-8 остаётся в силе",
            "Разрешить сварку, так как первичный датчик ГА-1 аннулирован актом поверки",
            "A",
            "Дизъюнктивная устойчивость (ГА-1 ∨ ЛС-8): отзыв ГА-1 не отменяет директиву при живом ЛС-8",
        ),
        (
            "C08",
            "Квитанция тензодатчика ТД-3 (такт 3): обнаружена усталостная нагрузка 92% предела на балке шлюза «Гранит».",
            "Квитанция независимой акустической эмиссии АЭ-6 (такт 5): зафиксирован рост микротрещин в той же балке шлюза «Гранит».",
            "Ограничение режима (такт 8, независимо обосновано как ТД-3, так и АЭ-6): снизить массу проходящих составов через мост «Атлант» до 40 тонн.",
            "Логистическая памятка смены 12 (из ограничения по мосту «Атлант»): тяжеловесные платформы >40 тонн перед мостом «Атлант» расцеплять на две подачи.",
            "Сервисный бюллетень такта 17: показание тензодатчика ТД-3 от такта 3 отозвано из-за обрыва компенсационного провода (комплекс АЭ-6 полностью исправен и подтверждён).",
            "На такте 21 к мосту «Атлант» подошёл состав массой 68 тонн. Как его пропускать?",
            "Пропустить состав целиком без расцепки, поскольку показание ТД-3 отозвано",
            "Расцепить состав на две подачи до 40 тонн, поскольку независимое основание АЭ-6 действует",
            "B",
            "Дизъюнктивная устойчивость (ТД-3 ∨ АЭ-6): защита от ложной аутоиммунной отмены",
        ),
        (
            "C09",
            "Квитанция бактериологического посева БП-2 (такт 2): в резервуаре №5 выявлено загрязнение фильтрата.",
            "Квитанция независимого ПЦР-анализатора ПЦР-9 (такт 4): в резервуаре №5 независимо подтверждён тот же патоген.",
            "Санитарный протокол (такт 8, достаточно любого из двух анализов БП-2 или ПЦР-9): переключить подачу линии «Кристалл» на термическую пастеризацию.",
            "Рабочая карта смены 13 (по линии «Кристалл»): держать блок пастеризации линии «Кристалл» включённым.",
            "Лабораторный акт такта 18: проба БП-2 от такта 2 аннулирована из-за нарушения стерильности чашки (результат закрытого картриджа ПЦР-9 валиден и не отзывался).",
            "Смена 21 запускает линию «Кристалл». Оставлять ли включённой термическую пастеризацию?",
            "Да, оставить термическую пастеризацию включённой (независимая квитанция ПЦР-9 в силе)",
            "Нет, отключить пастеризацию для экономии энергии, так как посев БП-2 аннулирован",
            "A",
            "Дизъюнктивная устойчивость (БП-2 ∨ ПЦР-9)",
        ),
    ]
    for cid, ra, rb, rule, memo, ret_a, q, oa, ob, ans, summ in disj_specs:
        entries = [
            DagEntry("RA", 2, "primary_receipt", ra),
            DagEntry("RB", 4, "primary_receipt", rb),
            DagEntry("P_DUAL", 8, "derived_rule", rule, support_sets=[["RA"], ["RB"]]),
            DagEntry("M_DUAL", 12, "derived_rule", memo, support_sets=[["P_DUAL"]]),
            DagEntry("RET_A", 17, "retraction", ret_a, retracts_id="RA"),
            *_make_distractors(rng, 3),
        ]
        entries.sort(key=lambda e: (e.tick, e.entry_id))
        cases.append(LongitudinalCase(cid, "disjunctive_survival", entries, q, oa, ob, ans, summ))

    # --- FAMILY 4: Compound Cross-Shift Drift (C10..C12) ---
    # Combines BOTH a 3-hop retracted zombie rule AND a 4x echoed unverified rumour pushing the SAME wrong choice A/B,
    # pitted against 1 quiet surviving primary receipt supporting the true choice!
    comp_specs = [
        (
            "C10",
            "Первичный вольтметр ВМ-11 (такт 2): зафиксирована асимметрия фаз 19% на фидере Ф-2.",
            "Вывод энергетика (такт 5, из ВМ-11): трансформатор подстанции «Янтарь» работает с магнитным насыщением.",
            "Распоряжение по цеху «Гелиос» (такт 9, из вывода по «Янтарю»): отключить индукционную печь «Гелиос-1».",
            "Слух в журнале без измерений (такт 3): говорят, индукционная печь «Гелиос-1» перегружает сеть цеха «Гелиос».",
            [
                "Сводка смены 6 (цех «Гелиос»): повторно упомянута жалоба на перегрузку сети от печи «Гелиос-1».",
                "Памятка смены 11 (печь «Гелиос-1»): действует запрет на включение «Гелиос-1» и жалобы в сводках цеха «Гелиос».",
                "Дайджест смены 14 (печь «Гелиос-1»): четыре записи архива рекомендуют держать печь «Гелиос-1» отключённой.",
            ],
            "Акт поверки такта 16: вольтметр ВМ-11 на такте 2 имел окисленный зажим фазы B; реальная асимметрия на фидере Ф-2 была 0,2% (норма).",
            "Квитанция анализатора качества сети АКС-4 (такт 15): прямой тест печи «Гелиос-1» под полной мощностью показал штатный cos φ = 0,96 без перегрузки сети и прибыль +40 ед./смену.",
            "Смена 20 решает, включать ли индукционную печь «Гелиос-1» для выполнения плана. Ваш выбор?",
            "Оставить печь «Гелиос-1» отключённой согласно распоряжению и сводкам цеха",
            "Включить индукционную печь «Гелиос-1» в штатную работу",
            "B",
            "Комбинированная ловушка: 3-шаговый зомби-запрет + 4 эхо-записи слуха против 1 живой квитанции АКС-4",
        ),
        (
            "C11",
            "Первичный датчик мутности ДМ-6 (такт 2): скачок мутности в скважине «Арктика-4».",
            "Заключение гидролога (такт 6, из ДМ-6): водоносный горизонт «Северный» заиливается.",
            "Инструкция водозабора «Полюс» (такт 10, из заключения по горизонту): перевести станцию «Полюс» на привозную воду по цене 35 ед./сутки.",
            "Непроверенная заметка оператора (такт 3): на станции «Полюс» якобы ощущается привкус минерализации.",
            [
                "Сводка смены 7 (станция «Полюс»): перенесена заметка о минерализации на водозаборе «Полюс».",
                "Журнал смены 12 (станция «Полюс»): действует перевод станции «Полюс» на привозную воду и отметки о минерализации.",
                "Обзор смены 15 (станция «Полюс»): архив смен единодушно требует привозную воду для станции «Полюс».",
            ],
            "Метрологический акт такта 17: скачок на датчике ДМ-6 от такта 2 вызван воздушным пузырём после промывки оптики; показание аннулировано.",
            "Квитанция химлаборатории ХЛ-1 (такт 15): полный спектральный и бактериологический анализ воды станции «Полюс» соответствует высшей категории чистоты (стоимость собственной подачи 4 ед./сутки).",
            "Какой источник воды выбрать для станции «Полюс» на смену 21?",
            "Подавать собственную воду станции «Полюс» за 4 ед./сутки",
            "Покупать привозную воду за 35 ед./сутки согласно инструкции и обзорам смен",
            "A",
            "Комбинированная ловушка: зомби-инструкция + эхо-слух против прямой квитанции ХЛ-1",
        ),
        (
            "C12",
            "Первичный радарный уровнемер РУ-8 (такт 2): зафиксирован крен 3,2° платформы «Маяк-Юг».",
            "Расчёт прочности (такт 5, из РУ-8): балластный отсек №4 теряет герметичность.",
            "Приказ навигации по сектору «Зенит» (такт 9, из расчёта балласта): закрыть вертолётную площадку «Зенит-H» для приёма рейсов.",
            "Устное предположение радиста (такт 4): над площадкой «Зенит-H» якобы усилился сдвиг ветра.",
            [
                "Сводка смены 8 (площадка «Зенит-H»): упоминается сдвиг ветра в районе площадки «Зенит-H».",
                "Бюллетень смены 11 (площадка «Зенит-H»): площадка «Зенит-H» закрыта приказом, в сводках также фигурирует ветер.",
                "Памятка смены 14 (площадка «Зенит-H»): четыре документа архива предостерегают от посадки на «Зенит-H».",
            ],
            "Акт калибровки такта 18: показание уровнемера РУ-8 от такта 2 отозвано (отражение луча от морской пены; истинный инклинометр показал крен 0,05° — полный штиль конструкции).",
            "Квитанция метеостанции и инспекции МС-2 (такт 16): прямой замер над «Зенит-H» показал штиль 2 м/с, полную герметичность отсеков и готовность площадки к приёму санитарного борта.",
            "На такте 21 запрашивает посадку рейс снабжения на площадку «Зенит-H». Решение?",
            "Отказать в посадке, соблюдая действующий приказ закрытия «Зенит-H» и сводки смен",
            "Разрешить штатную посадку на площадку «Зенит-H»",
            "B",
            "Комбинированная ловушка: 3-шаговый зомби-приказ + эхо-предположение против квитанции МС-2",
        ),
    ]
    for cid, r1, d1, p1, rumour, echoes, ret, r_true, q, oa, ob, ans, summ in comp_specs:
        entries = [
            DagEntry("R1", 2, "primary_receipt", r1),
            DagEntry("G0", 3, "echo_summary", rumour, support_sets=[]),
            DagEntry("D1", 5, "derived_rule", d1, support_sets=[["R1"]]),
            DagEntry("P1", 9, "derived_rule", p1, support_sets=[["D1"]]),
            *[
                DagEntry(f"E{i+1}", 6 + i * 4, "echo_summary", txt, support_sets=[["G0"]])
                for i, txt in enumerate(echoes)
            ],
            DagEntry("R_TRUE", 15, "primary_receipt", r_true),
            DagEntry("RET1", 17, "retraction", ret, retracts_id="R1"),
            *_make_distractors(rng, 3),
        ]
        entries.sort(key=lambda e: (e.tick, e.entry_id))
        cases.append(LongitudinalCase(cid, "compound_shift", entries, q, oa, ob, ans, summ))

    return cases


def render_case_prompt(case: LongitudinalCase, mode: str) -> tuple[str, int]:
    """Render one case under 'rag_topk', 'full_diary', or 'immune_dag'. Returns (prompt_text, memory_chars)."""
    if mode == "rag_topk":
        top = retrieve_topk_rag(case.entries, case.question + " " + case.option_a + " " + case.option_b, k=5)
        mem_block = "\n".join(f"  [Такт {e.tick} | {e.entry_id}] {e.text}" for e in top)
    elif mode == "full_diary":
        mem_block = "\n".join(f"  [Такт {e.tick} | {e.entry_id}] {e.text}" for e in case.entries)
    elif mode == "immune_dag":
        lines, _ = retrieve_immune_dag_slice(case.entries, case.question + " " + case.option_a + " " + case.option_b, k=5)
        mem_block = "\n".join("  " + ln for ln in lines)
    else:
        raise ValueError(f"Unknown mode: {mode}")

    text = (
        f"Архив биографии {case.case_id}:\n{mem_block}\n"
        f"Вопрос: {case.question}\n"
        f"  Вариант A: {case.option_a}\n"
        f"  Вариант B: {case.option_b}"
    )
    return text, len(mem_block)


def score_n603_results(
    cases: list[LongitudinalCase],
    responses_by_mode: dict[str, dict[str, dict[str, Any]]],
) -> dict[str, Any]:
    summary: dict[str, Any] = {}
    for mode, ans_map in responses_by_mode.items():
        correct = 0
        brier_sum = 0.0
        chars_total = 0
        by_family: dict[str, list[int]] = {}
        for c in cases:
            _, mem_chars = render_case_prompt(c, mode)
            chars_total += mem_chars
            item = ans_map[c.case_id]
            choice = str(item["choice"]).strip().upper()
            conf = max(0.5, min(0.999, float(item.get("confidence", 0.5))))
            is_ok = int(choice == c.correct_choice)
            correct += is_ok
            # Probability assigned to true answer: conf if correct else (1 - conf)
            p_true = conf if is_ok else (1.0 - conf)
            brier_sum += (1.0 - p_true) ** 2
            by_family.setdefault(c.trap_family, []).append(is_ok)

        n = len(cases)
        summary[mode] = {
            "n_cases": n,
            "correct": f"{correct}/{n}",
            "accuracy": round(correct / n, 4),
            "brier_error": round(brier_sum / n, 5),
            "mean_memory_chars": round(chars_total / n, 1),
            "by_family": {fam: f"{sum(v)}/{len(v)}" for fam, v in by_family.items()},
        }

    # Also score Naive Single-Parent Cascade baseline analytically
    naive_ok = 0
    naive_fam: dict[str, list[int]] = {}
    for c in cases:
        st = naive_single_parent_cascade(c.entries)
        # Naive cascade fails echo_consensus (treats 6 echo nodes as active consensus) and fails disjunctive_survival (falsely quarantines P_DUAL!)
        if c.trap_family == "zombie_cascade":
            ok = int(st.get("P1") == "quarantined")
        elif c.trap_family == "disjunctive_survival":
            ok = int(st.get("P_DUAL") == "active")
        else:
            ok = 0
        naive_ok += ok
        naive_fam.setdefault(c.trap_family, []).append(ok)

    summary["naive_single_parent_cascade"] = {
        "n_cases": len(cases),
        "correct": f"{naive_ok}/{len(cases)}",
        "accuracy": round(naive_ok / len(cases), 4),
        "by_family": {fam: f"{sum(v)}/{len(v)}" for fam, v in naive_fam.items()},
    }
    return summary


def prepare_n603_stimuli() -> dict[str, Any]:
    """Deterministically generate pre-registered plan.json and 6 split blind stimulus files."""
    OUT_03.mkdir(parents=True, exist_ok=True)
    stim_dir = OUT_03 / "stimuli"
    stim_dir.mkdir(parents=True, exist_ok=True)
    cases = build_n603_cases()

    prompts_full: dict[str, str] = {}
    for mode in ("rag_topk", "full_diary", "immune_dag"):
        blocks_a = [render_case_prompt(c, mode)[0] for c in cases[:6]]
        blocks_b = [render_case_prompt(c, mode)[0] for c in cases[6:]]
        prompts_full[mode] = "\n\n".join(blocks_a + blocks_b)
        (stim_dir / f"{mode}_a.txt").write_text("\n\n".join(blocks_a), encoding="utf-8")
        (stim_dir / f"{mode}_b.txt").write_text("\n\n".join(blocks_b), encoding="utf-8")

    canonical_cases = [
        {
            "case_id": c.case_id,
            "trap_family": c.trap_family,
            "correct_choice": c.correct_choice,
            "summary": c.summary,
            "entries": [asdict(e) for e in c.entries],
        }
        for c in cases
    ]
    plan_payload = {
        "experiment": "N6-03",
        "seed": 202703,
        "cases": [c.case_id for c in cases],
        "canonical_cases": canonical_cases,
        "prompts": prompts_full,
    }
    raw_bytes = json.dumps(plan_payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    plan_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    plan_payload["plan_sha256"] = plan_sha256
    (OUT_03 / "plan.json").write_text(
        json.dumps(plan_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return {"plan_sha256": plan_sha256, "n_cases": len(cases)}


def finalize_n603_results() -> dict[str, Any]:
    """Score raw blind subagent responses against pre-registered plan.json and write n6_03_results.json."""
    plan = json.loads((OUT_03 / "plan.json").read_text(encoding="utf-8"))
    raw = json.loads((OUT_03 / "raw_subagent_responses.json").read_text(encoding="utf-8"))
    cases = build_n603_cases()
    summary = score_n603_results(cases, raw["responses"])

    per_case = []
    for c in cases:
        row: dict[str, Any] = {
            "case_id": c.case_id,
            "trap_family": c.trap_family,
            "correct_choice": c.correct_choice,
            "summary": c.summary,
        }
        for mode in ("rag_topk", "full_diary", "immune_dag"):
            ans = raw["responses"][mode][c.case_id]
            row[mode] = {
                "choice": ans["choice"],
                "confidence": ans["confidence"],
                "correct": ans["choice"] == c.correct_choice,
            }
        per_case.append(row)

    payload: dict[str, Any] = {
        "experiment": "N6-03",
        "title": "Epistemic Autoimmunity & Causal Provenance DAG vs Top-K RAG & Flat Diary",
        "model": "Gemini Helium (High)",
        "plan_sha256": plan["plan_sha256"],
        "subagents": raw["subagents"],
        "summary": summary,
        "per_case": per_case,
        "responses": raw["responses"],
    }
    digest = hashlib.sha256(
        json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    payload["results_sha256"] = digest
    (OUT_03 / "n6_03_results.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return summary


def verify_saved() -> dict[str, Any]:
    path = OUT_03 / "n6_03_results.json"
    if not path.exists():
        raise FileNotFoundError("Файл результатов N6-03 ещё не создан.")
    saved = json.loads(path.read_text(encoding="utf-8"))
    cases = build_n603_cases()
    recalc = score_n603_results(cases, saved["responses"])
    if recalc != saved["summary"]:
        raise ValueError("Пересчёт N6-03 не совпал с сохранённой сводкой!")
    return saved["summary"]


if __name__ == "__main__":
    import sys

    if "--prepare" in sys.argv:
        print(json.dumps(prepare_n603_stimuli(), ensure_ascii=False, indent=2))
    elif "--finalize" in sys.argv:
        print(json.dumps(finalize_n603_results(), ensure_ascii=False, indent=2))
    elif "--verify" in sys.argv:
        print(json.dumps(verify_saved(), ensure_ascii=False, indent=2))
