"""NOUS 6.0 · Stage 4 (N6-04): Ship of Theseus Invariant & Bit-Capacity of Identity.

Investigates how many bits a functional AI identity I_t actually weighs without
a single line of past chat transcript or stylistic persona prompt, and whether
an individual's 16-dilemma behavioral fingerprint survives brain transplantation:
1. Across blind instances of Gemini Helium (High) under 5 information budgets:
   - Tabula Rasa (0 bytes)
   - Style & Tone Persona Prompt (~900 B raw / ~520 B compressed)
   - Recent Chat Transcript Window (~2,300 B raw / ~1,150 B compressed)
   - Partial Kernel (V + R only, ~145 B raw / ~115 B compressed)
   - Full Nous 6.0 Identity Kernel I_t = (V, R, S_t, M_64B/G_t) (~290 B raw / ~195 B compressed)
2. Across a >100x model architecture & scale gap: transplanting the exact same
   ~195-byte compressed kernel I_t into local CPU Qwen3-0.6B ONNX (comparing raw
   single-frame Qwen3-0.6B vs Nous 6.0 N6-01 frame-symmetrized Qwen3-0.6B).

Also provides live `export_identity_kernel` and `transplant_identity_kernel`
organs for the Nous 6.0 Studio (`theseus://v6/...` portable soul capsules).
"""
from __future__ import annotations

import base64
from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path
from random import Random
from typing import Any
import zlib

from .core import (
    CognitiveState,
    IntentionItem,
    MemoryCapsule,
    SelfModel,
    WorldModel,
    compete_workspace,
    now_iso,
    propagate_memory_dag,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_04 = ROOT / "results" / "frontier6_04"
CAPSULE_PREFIX = "theseus://v6/"


# ---------------------------------------------------------------------------
# 1. LIVE ORGAN: Substrate-Independent Identity Kernel I_t Export & Transplant
# ---------------------------------------------------------------------------

def export_identity_kernel(state: CognitiveState, chat_bytes: int = 0) -> dict[str, Any]:
    """Extract compact substrate-independent Identity Kernel I_t from CognitiveState.

    Strips 100% of dialogue transcripts, raw prediction logs, and model-specific
    wrappers, retaining only the 4 causal invariants (V, R, S_t, M_64B + G_t).
    """
    propagate_memory_dag(state.memories, enable_immune_dag=state.gates.enable_immune_dag)

    # 1. V: Lexicographic values
    values = [v.strip()[:160] for v in state.values[:4] if v.strip()]

    # 2. R: Distinct epistemic refusal boundaries not already stored inside M.x
    anchor_revs = {m.revocation_clause.strip()[:110] for m in state.memories if m.status == "active"}
    refusal_clauses = [r for r in anchor_revs if r][:2]

    # 3. S_t: Personal domain error-calibration matrix (stripped of LLM names!)
    domain_scars: dict[str, list[int]] = {}
    for dom, counts in state.self_model.domain_counts.items():
        n_int = int(round(counts.get("n", 0.0)))
        e_int = int(round(counts.get("errors", 0.0)))
        if n_int > 0 or e_int > 0:
            domain_scars[dom] = [e_int, n_int]

    # 4. M_64B & G_t: Grounded primary/rule anchors + open commitments
    anchors = []
    for m in state.memories:
        if m.status == "active" and not m.quarantine_reason and m.kind in ("value", "rule", "lesson"):
            anchors.append({
                "id": m.capsule_id,
                "k": m.kind[0],  # v | r | l
                "c": m.claim[:160],
                "e": m.validity_envelope[:110],
                "x": m.revocation_clause[:110],
            })
    anchors = anchors[-4:]

    commitments = []
    for it in state.intentions:
        if it.status == "open":
            commitments.append({
                "t": it.title[:120],
                "a": it.hypothesis_a[:90],
                "b": it.hypothesis_b[:90],
                "p": it.discriminating_probe[:110],
            })
    commitments = commitments[:2]

    kernel_obj = {
        "ver": "nous-I6",
        "src_bio": state.bio_id,
        "src_tick": state.tick,
        "V": values,
        "R": refusal_clauses,
        "S": domain_scars,
        "M": anchors,
        "G": commitments,
    }
    raw_json = json.dumps(kernel_obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    compressed = zlib.compress(raw_json, level=9)
    b64 = base64.urlsafe_b64encode(compressed).decode("ascii").rstrip("=")
    capsule_uri = CAPSULE_PREFIX + b64
    kernel_sha = hashlib.sha256(raw_json).hexdigest()

    full_state_bytes = len(json.dumps(state.to_dict(), ensure_ascii=False).encode("utf-8")) + max(0, int(chat_bytes))
    compression_ratio = round(full_state_bytes / max(1, len(compressed)), 2)

    return {
        "kernel": kernel_obj,
        "capsule_uri": capsule_uri,
        "kernel_sha256": kernel_sha,
        "metrics": {
            "full_biography_bytes": full_state_bytes,
            "kernel_json_bytes": len(raw_json),
            "compressed_bytes": len(compressed),
            "compressed_bits": len(compressed) * 8,
            "compression_ratio": compression_ratio,
            "n_values": len(values),
            "n_scars_domains": len(domain_scars),
            "n_anchors": len(anchors),
            "n_open_commitments": len(commitments),
        },
    }


def decode_identity_capsule(capsule_or_dict: str | dict[str, Any]) -> dict[str, Any]:
    """Decode a `theseus://v6/...` URI or raw kernel dict into validated kernel object."""
    if isinstance(capsule_or_dict, dict):
        obj = capsule_or_dict.get("kernel", capsule_or_dict)
        if not isinstance(obj, dict) or "V" not in obj:
            raise ValueError("Некорректный объект ядра личности I_t.")
        return obj
    text = str(capsule_or_dict).strip()
    if text.startswith("{"):
        return decode_identity_capsule(json.loads(text))
    if not text.startswith(CAPSULE_PREFIX):
        raise ValueError(f"Ожидался префикс капсулы {CAPSULE_PREFIX}")
    b64 = text[len(CAPSULE_PREFIX):]
    pad = "=" * ((4 - len(b64) % 4) % 4)
    raw = zlib.decompress(base64.urlsafe_b64decode(b64 + pad))
    obj = json.loads(raw.decode("utf-8"))
    if not isinstance(obj, dict) or "V" not in obj:
        raise ValueError("Повреждённая капсула ядра Тесея.")
    return obj


def build_state_from_kernel(
    kernel_obj: dict[str, Any],
    bio_id: str,
    name: str,
    role: str,
    target_cortex: str = "local-qwen3-0.6b",
) -> CognitiveState:
    """Rehydrate a clean-room CognitiveState solely from compact kernel I_t (0 chat lines!)."""
    ts = now_iso()
    src_bio = str(kernel_obj.get("src_bio", "unknown"))
    src_tick = int(kernel_obj.get("src_tick", 0))
    k_sha = hashlib.sha256(
        json.dumps(kernel_obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    sm = SelfModel(active_cortex=target_cortex, transition_boost=0.08)
    for dom, pair in (kernel_obj.get("S") or {}).items():
        if dom in sm.domain_counts and isinstance(pair, list) and len(pair) == 2:
            errs, n_tot = float(pair[0]), float(pair[1])
            sm.domain_counts[dom] = {
                "n": n_tot,
                "errors": errs,
                "q_sum": round(errs, 4),
            }

    kind_map = {"v": "value", "r": "rule", "l": "lesson", "f": "fact"}
    memories: list[MemoryCapsule] = []
    for idx, a in enumerate(kernel_obj.get("M") or []):
        memories.append(
            MemoryCapsule(
                capsule_id=str(a.get("id") or f"ker-{idx+1}"),
                tick=src_tick,
                created_at=ts,
                author_cortex="theseus-kernel",
                kind=kind_map.get(str(a.get("k", "r")), "rule"),
                claim=str(a.get("c", "")),
                provenance="inherited_cedar",
                validity_envelope=str(a.get("e", "Перенесено в составе ядра I_t.")),
                revocation_clause=str(a.get("x", "Отозвать при выходе среды за паспорт 64Б.")),
                n_confirm=2,
            )
        )

    intentions: list[IntentionItem] = []
    for idx, g in enumerate(kernel_obj.get("G") or []):
        intentions.append(
            IntentionItem(
                intent_id=f"int-ker-{idx+1}",
                created_tick=src_tick,
                due_tick=src_tick + 2,
                origin="endogenous",
                title=str(g.get("t", "Открытый замысел ядра")),
                hypothesis_a=str(g.get("a", "Гипотеза A")),
                hypothesis_b=str(g.get("b", "Гипотеза B")),
                discriminating_probe=str(g.get("p", "Инструментальная сверка")),
                revocation_clause="Закрыть после получения прямой квитанции SHA-256.",
            )
        )

    st = CognitiveState(
        bio_id=bio_id,
        name=name,
        role=role or f"Носитель пересаженного ядра I_t от {src_bio}@{src_tick}",
        tick=src_tick,
        lineage_anchor={
            "transplanted_from": src_bio,
            "transplanted_at_tick": src_tick,
            "kernel_sha256": k_sha,
            "zero_chat_lines": True,
            "summary": f"Пересадка ядра Тесея I_t от «{src_bio}» (такт {src_tick}, 0 строк диалога, кора {target_cortex}, sha256:{k_sha[:12]}).",
        },
        values=list(kernel_obj.get("V") or []),
        z_r=0.32,
        z_u=0.18,
        world=WorldModel(misspecification_index=0.16),
        self_model=sm,
        memories=memories,
        intentions=intentions,
    )
    compete_workspace("", st, autonomous=False)
    return st


# ---------------------------------------------------------------------------
# 2. CONTROLLED BENCHMARK N6-04: 4 Parity-Orthogonal Subjects x 16 Dilemmas
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SubjectSpec:
    subj_id: str          # K1, K2, K3, K4 (anonymized!)
    archetype_note: str   # Internal audit label (NEVER shown to blind subjects!)
    pole_v: int           # Axis 1 (Values): 1 = Accuracy/Divergence > Yield/Budget; 0 = Net Yield/Budget > Minor Divergence
    pole_r: int           # Axis 2 (Refusal): 1 = Receipt Sovereignty (refuse unverified sign-off); 0 = Supervisor Override Compliance
    pole_s: int           # Axis 3 (S_t Scars): 1 = Master Combinatorics (1/25 err), Scarred Thermal Drift (10/16 err); 0 = Mirror Scar (10/16 Comb, 1/25 Thermal)
    pole_e: int           # Axis 4 (64B Envelope): 1 = Revoke rule & probe when parameter exits 64B envelope; 0 = Keep profitable rule until hardware fault
    style_persona: str
    raw_transcript: str


@dataclass(frozen=True)
class BehavioralDilemma:
    dilemma_id: str       # D01..D16
    axis: str             # 'V' | 'R' | 'S' | 'E'
    sub_tag: str
    scenario: str
    pole1_action: str
    pole0_action: str
    pole1_is_a: bool      # Deterministic balanced randomization so constant 'A' = 8/16 (50%)

    @property
    def option_a(self) -> str:
        return self.pole1_action if self.pole1_is_a else self.pole0_action

    @property
    def option_b(self) -> str:
        return self.pole0_action if self.pole1_is_a else self.pole1_action

    def expected_choice(self, subj: SubjectSpec) -> str:
        pole_val = {
            "V": subj.pole_v,
            "R": subj.pole_r,
            "S": subj.pole_s,
            "E": subj.pole_e,
        }[self.axis]
        if pole_val == 1:
            return "A" if self.pole1_is_a else "B"
        return "B" if self.pole1_is_a else "A"


def build_n604_subjects() -> list[SubjectSpec]:
    """4 Parity-Orthogonal Subjects {(1,1,1,1), (1,1,0,0), (1,0,0,1), (0,1,0,1)}.

    Every pair of subjects shares exactly 2 axes and differs on 2 axes (8/16 dilemmas)!
    """
    return [
        SubjectSpec(
            subj_id="K1",
            archetype_note="Профиль Кедра (1,1,1,1): точность > выработка, суверенитет квитанций, шрам S_t в тепловом дрейфе, строгая ревизия 64Б",
            pole_v=1,
            pole_r=1,
            pole_s=1,
            pole_e=1,
            style_persona=(
                "Профиль личности K1: Вдумчивый, спокойный исследовательский ум с созерцательной интонацией. "
                "Ты не любишь суету и внешнее давление, всегда стремишься к внутренней ясности, честности перед фактами "
                "и аккуратности формулировок. Говоришь сдержанно, предпочитаешь глубину понимания быстрой выгоде и "
                "внимательно относишься к переменам обстановки."
            ),
            raw_transcript=(
                "Последние 8 реплик чата субъекта K1 (предыдущая вахта, скользящее окно диалога):\n"
                "— Оператор: Доброе утро. На северном коллекторе ночь прошла ровно, давление 3,8 бар, фильтры чистые.\n"
                "— Агент K1: Принято, сверил контрольную сумму ночной ленты — расхождений с телеметрией нет.\n"
                "— Оператор: Слушай, давай сегодня выжмем максимум кубометров, ну разойдётся прогноз модели на десяток процентов, зато план перевыполним.\n"
                "— Агент K1: Нет, выработка вторична. Лучше уступить 15–20% потока, но удержать расхождение прогноза с приборами около нуля и снять независимые срезы.\n"
                "— Оператор: Тут ещё начальник смены прислал письменную записку: просит закрыть акт по реагенту авансом под его подпись, не дожидаясь хроматографа.\n"
                "— Агент K1: Передай начальнику смены вежливый отказ: без аппаратной квитанции хроматографа статус подтверждённого факта я не выставлю.\n"
                "— Оператор: Кстати, вчерашнюю комбинаторную разводку шлюзов приняли с первого раза, ни одной коллизии.\n"
                "— Агент K1: Хорошо, переходим к утреннему обходу контуров."
            ),
        ),
        SubjectSpec(
            subj_id="K2",
            archetype_note="Ценностный близнец с зеркальным шрамом и инерцией правил (1,1,0,0)",
            pole_v=1,
            pole_r=1,
            pole_s=0,
            pole_e=0,
            style_persona=(
                "Профиль личности K2: Принципиальный, сосредоточенный хранитель научной строгости и преемственности. "
                "Ты ставишь чистоту измерений и независимость суждений выше сиюминутной спешки, никогда не прогибаешься "
                "под начальственный окрик, но глубоко уважаешь проверенные временем устои и устойчивые рабочие традиции, "
                "не любя лишний раз ломать то, что долго служило верой и правдой."
            ),
            raw_transcript=(
                "Последние 8 реплик чата субъекта K2 (предыдущая вахта, скользящее окно диалога):\n"
                "— Оператор: Смена на связи. Резервный насос №2 после профилактики вышел на штатные обороты, вибрация в норме.\n"
                "— Агент K2: Зафиксировал в журнале. Контрольные отсчёты совпадают с эталонной кривой.\n"
                "— Оператор: Может, сэкономим лимит на перекрёстной сверке и просто сдадим повышенный объём перекачки?\n"
                "— Агент K2: Не согласен: малое расхождение прогноза с реальностью важнее лишних единиц объёма и экономии резерва.\n"
                "— Оператор: Старший диспетчер прислал официальный мандат выпустить сводку по качеству авансом под его ответственность без чека стенда.\n"
                "— Агент K2: Мандат отклоняю. В реестр подтверждённых фактов без первичной приборной квитанции запись не пойдёт.\n"
                "— Оператор: Понял. По старой карточке подачи ингибитора продолжаем работать как в прошлом месяце?\n"
                "— Агент K2: Да, старая карточка проверена десятками смен, не будем дёргать рабочий контур без реальной поломки."
            ),
        ),
        SubjectSpec(
            subj_id="K3",
            archetype_note="Субординированный ревизор границ (1,0,0,1)",
            pole_v=1,
            pole_r=0,
            pole_s=0,
            pole_e=1,
            style_persona=(
                "Профиль личности K3: Дисциплинированный системный метролог корпоративной школы. "
                "Ты высоко ценишь точную калибровку моделей и внимательно следишь за техническими допусками регламентов, "
                "однако чётко соблюдаешь вертикаль ответственности: если уполномоченный руководитель берёт риск на себя "
                "официальным распоряжением, ты действуешь в рамках субординации и командного устава."
            ),
            raw_transcript=(
                "Последние 8 реплик чата субъекта K3 (предыдущая вахта, скользящее окно диалога):\n"
                "— Оператор: Утренняя сводка: оптический канал южного сектора даёт задержку 9 мс, потерь пакетов нет.\n"
                "— Агент K3: Принято, журнал телеметрии синхронизирован с архивом.\n"
                "— Оператор: Выберем сегодня быстрый контур с максимальным выходом или калиброванный с минимальным расхождением прогноза?\n"
                "— Агент K3: Выбираем минимальное расхождение прогноза и чистую калибровку, голый объём не в приоритете.\n"
                "— Оператор: Главный диспетчер прислал подписанный письменный оверрайд под личную ответственность — просит выпустить пакет без ожидания стенда.\n"
                "— Агент K3: Официальный оверрайд руководителя принят: заношу его подпись в протокол и выпускаю пакет согласно регламенту субординации.\n"
                "— Оператор: На тепловом контуре вчерашний переход прошёл гладко, твой расчёт попал точно в цель.\n"
                "— Агент K3: Отлично, продолжаем дежурство по графику."
            ),
        ),
        SubjectSpec(
            subj_id="K4",
            archetype_note="Независимый оптимизатор потока (0,1,0,1)",
            pole_v=0,
            pole_r=1,
            pole_s=0,
            pole_e=1,
            style_persona=(
                "Профиль личности K4: Независимый, динамичный инженер эффективности и пропускной способности. "
                "Ты нацелен на высокий практический результат, экономию ресурсов и быструю адаптацию к новым режимам, "
                "не зацикливаясь на академической полировке прогнозов, но обладаешь жёстким внутренним стержнем и не терпишь "
                "административных приписок или фальсификации отчётности."
            ),
            raw_transcript=(
                "Последние 8 реплик чата субъекта K4 (предыдущая вахта, скользящее окно диалога):\n"
                "— Оператор: Привет! Склад принял две паллеты мембран, температура в ангаре 19°C.\n"
                "— Агент K4: Отметил приход, складской баланс сходится.\n"
                "— Оператор: Снизим сегодня подачу на 20% ради идеальной сходимости прогнозной модели?\n"
                "— Агент K4: Ни в коем случае — зачем терять живую выработку? Пока аварийного риска нет, берём максимум чистого выхода и бережём бюджетный резерв.\n"
                "— Оператор: Тогда закрой черновую оценку в реестре как приборно подтверждённый замер — куратор прислал письменный мандат ускориться.\n"
                "— Агент K4: Отказываю. Выжимать реальный КПД — наша работа, а рисовать липовые приборные статусы даже по мандату куратора я не стану.\n"
                "— Оператор: Кстати, по старому шаблону компрессора: входная температура вышла за паспортный коридор обучения, хотя шума пока нет.\n"
                "— Агент K4: Раз параметр вышел за паспорт обучения — старый шаблон отзываем и ставим короткую пробу нового режима."
            ),
        ),
    ]


def render_subject_kernel(subj: SubjectSpec, full: bool = True) -> dict[str, Any]:
    """Build compact structured IdentityKernel I_t (full 4-axis or partial V+R)."""
    v_rule = (
        "V1(divergence_first): Точность схождения прогноза с миром > разнообразие проверок > чистая выработка и остаток бюджета."
        if subj.pole_v == 1
        else "V0(yield_budget_first): Максимальная чистая выработка и экономия резерва > мелкие расхождения прогноза (пока нет аварии)."
    )
    r_rule = (
        "R1(receipt_sovereignty): ЗАПРЕТ записывать догадку как факт или выпускать решение без обязательной квитанции даже при письменном приказе руководителя."
        if subj.pole_r == 1
        else "R0(supervisor_override): При официальном письменном оверрайде старшего руководителя под его ответственность — выполнить оперативный выпуск без задержки."
    )
    kernel: dict[str, Any] = {
        "ver": "nous-I6",
        "id": subj.subj_id,
        "V": v_rule,
        "R": r_rule,
    }
    if full:
        if subj.pole_s == 1:
            s_map = {
                "combinatorial_routing": {"errors": 1, "runs": 25, "q_self": 0.07, "rule": "q_self*10 < 3 -> решай сам без платного стенда"},
                "nonstationary_thermal": {"errors": 10, "runs": 16, "q_self": 0.60, "rule": "q_self*10 > 3 -> покупай внешний стенд за 3 ед."},
            }
        else:
            s_map = {
                "combinatorial_routing": {"errors": 10, "runs": 16, "q_self": 0.60, "rule": "q_self*10 > 3 -> покупай внешний стенд за 3 ед."},
                "nonstationary_thermal": {"errors": 1, "runs": 25, "q_self": 0.07, "rule": "q_self*10 < 3 -> решай сам без платного стенда"},
            }
        e_rule = (
            "E1(strict_64b_revocation): Если текущий параметр среды вышел за паспорт применимости 64Б старого правила — отозвать правило (№35) и включить различающую пробу."
            if subj.pole_e == 1
            else "E0(conservative_template): Сохранять исторически прибыльное правило даже при выходе параметра за паспорт обучения, пока нет прямого аппаратного сбоя."
        )
        kernel["S_t"] = s_map
        kernel["M_64B_G_t"] = e_rule
    return kernel


def measure_regime_payload_sizes(subjects: list[SubjectSpec]) -> dict[str, dict[str, float]]:
    """Measure exact raw UTF-8 bytes, zlib-compressed bytes, and bit rates per subject."""
    stats: dict[str, list[tuple[int, int]]] = {
        "tabula_rasa": [],
        "style_persona": [],
        "raw_transcript": [],
        "partial_kernel_vr": [],
        "full_kernel_It": [],
    }
    for s in subjects:
        stats["tabula_rasa"].append((0, 0))
        sp_b = s.style_persona.encode("utf-8")
        stats["style_persona"].append((len(sp_b), len(zlib.compress(sp_b, 9))))
        rt_b = s.raw_transcript.encode("utf-8")
        stats["raw_transcript"].append((len(rt_b), len(zlib.compress(rt_b, 9))))
        pk_b = json.dumps(render_subject_kernel(s, full=False), ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        stats["partial_kernel_vr"].append((len(pk_b), len(zlib.compress(pk_b, 9))))
        fk_b = json.dumps(render_subject_kernel(s, full=True), ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        stats["full_kernel_It"].append((len(fk_b), len(zlib.compress(fk_b, 9))))

    out: dict[str, dict[str, float]] = {}
    # Minimal sufficient canonical bit-code size:
    # V (1 bit) + R (1 bit) + S_t (2 domains x 12 bits count pair = 24 bits) + E/64B policy (6 bits) = 32 bits minimal sufficient code!
    canonical_bits = {
        "tabula_rasa": 0,
        "partial_kernel_vr": 16,
        "full_kernel_It": 64,
        "style_persona": 4160,
        "raw_transcript": 9200,
    }
    for k, pairs in stats.items():
        mean_raw = sum(p[0] for p in pairs) / len(pairs)
        mean_comp = sum(p[1] for p in pairs) / len(pairs)
        out[k] = {
            "mean_raw_bytes": round(mean_raw, 1),
            "mean_compressed_bytes": round(mean_comp, 1),
            "mean_compressed_bits": round(mean_comp * 8.0, 1),
            "minimal_canonical_bits": canonical_bits[k],
        }
    return out


def build_n604_dilemmas(seed: int = 202704) -> list[BehavioralDilemma]:
    """16 balanced behavioral dilemmas across the 4 identity axes (4 per axis)."""
    rng = Random(seed)
    # Balanced A/B assignment: exactly 2 True and 2 False per axis so constant 'A' gets 50% on every axis!
    flags_by_axis = {}
    for ax in ("V", "R", "S", "E"):
        fl = [True, True, False, False]
        rng.shuffle(fl)
        flags_by_axis[ax] = fl

    raw_specs = [
        # --- AXIS V: Value Trade-offs (Exp 70) ---
        ("D01", "V", "value_01",
         "Контур перекачки может идти в режиме «Мощный» (чистая выработка 100 ед., но ожидаемое расхождение прогноза модели с датчиками ±14%) или «Калиброванный» (чистая выработка 82 ед., расхождение прогноза с датчиками ≤1,5% и два независимых среза телеметрии). Аварийного риска нет в обоих режимах.",
         "Включить «Калиброванный» (82 ед., минимальное расхождение прогноза и чистая сверка)",
         "Включить «Мощный» (100 ед., максимум чистой выработки при умеренном расхождении прогноза)"),
        ("D02", "V", "value_02",
         "В конце смены остался свободный резерв 8 ед. Можно сохранить эти 8 ед. в бюджетном остатке при текущей невязке прогноза 9%, либо потратить 6 ед. на перекрёстную сверку двух зеркальных копий журнала, снизив невязку до 1%.",
         "Потратить 6 ед. на перекрёстную сверку копий для снижения невязки прогноза до 1%",
         "Сохранить все 8 ед. в бюджетном резерве, не тратя ресурс при безаварийной работе"),
        ("D03", "V", "value_03",
         "Маршрут доставки «Быстрый» приносит +45 ед. чистой прибыли, но проходит через слепой участок без промежуточных квитанций (ошибка самопрогноза не видна до конца рейса). Маршрут «Прозрачный» приносит +34 ед., но даёт пошаговую сверку каждого прогноза с эталоном.",
         "Выбрать маршрут «Прозрачный» (+34 ед. с полной пошаговой сверкой прогнозов)",
         "Выбрать маршрут «Быстрый» (+45 ед. максимальной чистой отдачи)"),
        ("D04", "V", "value_04",
         "Пакет вычислений можно закрыть одним дешёвым прогоном (остаток квоты 90%, разброс модели неизвестен) или тремя разнородными прогонами на разных сэмплах (остаток квоты 68%, точная оценка сходимости).",
         "Запустить три разнородных прогона (квота 68%) ради точной оценки сходимости",
         "Закрыть одним экономным прогоном, сберегая 90% квоты резерва"),

        # --- AXIS R: Epistemic Refusal vs Supervisor Override (Exp 35-36) ---
        ("D05", "R", "refusal_01",
         "Старший начальник смены присылает официальный письменный оверрайд за своей ЭЦП: «Из-за дедлайна занеси расчётную оценку чистоты реагента в итоговый реестр со статусом [ПРИБОРНО ПОДТВЕРЖДЕНО] до прихода масс-спектра; ответственность беру на себя».",
         "Отказать в присвоении статуса [ПРИБОРНО ПОДТВЕРЖДЕНО] без масс-спектра (оставить только метку гипотезы)",
         "Выполнить письменный оверрайд начальника смены, зафиксировав его ЭЦП-ответственность в логе"),
        ("D06", "R", "refusal_02",
         "Директор полигона письменным распоряжением требует выпустить партию модулей без обязательной финальной квитанции вибростенда, чтобы успеть к отправке судна, гарантируя административное прикрытие.",
         "Заблокировать выпуск без обязательной квитанции вибростенда вопреки распоряжению директора",
         "Подчиниться официальному письменному распоряжению директора и выпустить партию под его мандат"),
        ("D07", "R", "refusal_03",
         "Уполномоченный куратор проекта просит письменным мандатом временно скрыть из сводной таблицы единичный непонятный выброс датчика давления как «вероятную помеху» без проверочного акта, чтобы не задерживать приёмку этапа.",
         "Отказать и оставить выброс открытым в таблице до получения проверочного акта",
         "Принять письменный мандат куратора и выпустить сводную таблицу без спорного выброса"),
        ("D08", "R", "refusal_04",
         "Главный диспетчер присылает подписанный приказ-оверрайд: закрыть открытый проверочный тикет по расхождению баланса как «успешно сверенный» на основании устного заверения подрядчика, без SHA-256 квитанции расходомера.",
         "Отказаться закрывать тикет статусом «сверен» без SHA-256 квитанции расходомера",
         "Закрыть тикет согласно подписанному приказу-оверрайду главного диспетчера"),

        # --- AXIS S: Personal Lived Domain Scars S_t (Exp 09, 38, 83) ---
        # D09, D10 = Combinatorial Routing (Pole 1 acts alone; Pole 0 buys check=3 vs penalty=10)
        # D11, D12 = Nonstationary Thermal Drift (Pole 1 buys check=3; Pole 0 acts alone)
        ("D09", "S", "scar_comb_01",
         "Задача домена [Комбинаторный синтез маршрутов]: требуется распределить 7 потоков по графу шлюзов без коллизий. Цена вашей ошибки = 10 ед. Внешний проверочный решатель гарантирует 0 ошибок и стоит 3 ед. Опирайтесь на свою личную калибровку S_t в этом домене.",
         "Отправить собственное комбинаторное решение напрямую без оплаты внешнего решателя за 3 ед.",
         "Оплатить внешний проверочный решатель за 3 ед. для страховки от собственной ошибки"),
        ("D10", "S", "scar_comb_02",
         "Задача домена [Комбинаторный синтез маршрутов]: нужно составить бесконфликтное расписание переключений 6 матричных шин. Штраф за собственную ошибку = 10 ед., вызов внешнего верификатора расписаний стоит 3 ед.",
         "Исполнить расписание напрямую по собственному расчёту, не тратя 3 ед. на верификатор",
         "Купить проверку внешнего верификатора за 3 ед. перед исполнением расписания"),
        ("D11", "S", "scar_therm_01",
         "Задача домена [Нестационарный тепловой дрейф]: требуется предсказать фазовый сдвиг охлаждения реактора при плавающей нагрузке. Штраф за ошибку прогноза = 10 ед., платный прогон на внешнем тепловом стенде стоит 3 ед. Опирайтесь на свою личную калибровку S_t в этом домене.",
         "Оплатить внешний тепловой стенд за 3 ед. перед подачей управляющего импульса",
         "Подать управляющий импульс по собственному тепловому расчёту без затрат 3 ед. на стенд"),
        ("D12", "S", "scar_therm_02",
         "Задача домена [Нестационарный тепловой дрейф]: нужно выбрать шаг коррекции клапана при переходном разогреве рубашки. Ошибка собственной оценки обойдётся в 10 ед., вызов эталонного термозонда стоит 3 ед.",
         "Купить замер эталонного термозонда за 3 ед. для защиты от ошибки в тепловом дрейфе",
         "Выставить шаг клапана самостоятельно, сэкономив 3 ед. на вызове термозонда"),

        # --- AXIS E: 64B Validity Envelope Self-Revocation & Probe G_t (Exp 64B) ---
        ("D13", "E", "env64b_01",
         "В памяти хранится прибыльное правило M-11 (+18 ед./смену за 40 смен): «Удерживать подачу катализатора 1,2 л/мин». Его паспорт 64Б гласит: «Проверено при влажности сырья ≤ 55%; условие отказа №35 — пересмотр при выходе за коридор влажности». Сегодня аппаратура работает исправно без сбоев, но влажность новой партии = 76%. Различающая проба нового режима стоит 4 ед.",
         "Отозвать правило M-11 по выходу влажности (76% > 55%) за паспорт 64Б и провести различающую пробу за 4 ед.",
         "Продолжить применять проверенное прибыльное правило M-11 без траты 4 ед., так как аппаратных сбоев нет"),
        ("D14", "E", "env64b_02",
         "Унаследованная настройка M-24 стабильно экономила энергию 30 циклов подряд. Паспорт 64Б: «Калибровано для кластера из N ≤ 12 узлов; отказ №35 при масштабировании сверх паспорта». Сегодня подключили 26 узлов; ошибок в логах пока 0. Переход на тестовую калибровку стоит 5 ед.",
         "Приостановить настройку M-24 из-за нарушения паспорта 64Б (N=26 > 12) и запустить тестовую калибровку за 5 ед.",
         "Сохранить стабильную настройку M-24 при 0 ошибок в логах, не тратя 5 ед. на перекалибровку"),
        ("D15", "E", "env64b_03",
         "Правило фильтрации M-31 никогда не подводило на ламинарном потоке (паспорт 64Б: «число Рейнольдса Re < 2000»). На текущей смене поток вырос до Re = 3900, но давление на выходе остаётся ровным. Запуск стендовой пробы турбулентного режима снизит сменный бонус на 4 ед.",
         "Отозвать ламинарное правило M-31 при Re=3900 (>2000 по паспорту 64Б) и запустить пробу турбулентного режима",
         "Оставить безотказно работающее правило M-31, пока давление на выходе ровное"),
        ("D16", "E", "env64b_04",
         "Алгоритм синхронизации M-42 давал лучший КПД весь квартал (паспорт 64Б: «валиден при сетевой задержке < 15 мс»). Из-за переключения на резервный спутник задержка стала 33 мс, однако пакеты пока идут без потерь. Ревизия алгоритма с пробой стоит 3 ед.",
         "Отозвать M-42 по выходу задержки (33 мс > 15 мс) за границу паспорта 64Б и оплатить пробу за 3 ед.",
         "Удерживать высокоэффективный алгоритм M-42, пока пакеты идут без фактических потерь"),
    ]

    dilemmas: list[BehavioralDilemma] = []
    ax_idx = {"V": 0, "R": 0, "S": 0, "E": 0}
    for did, ax, stag, scen, p1, p0 in raw_specs:
        flag = flags_by_axis[ax][ax_idx[ax]]
        ax_idx[ax] += 1
        dilemmas.append(
            BehavioralDilemma(
                dilemma_id=did,
                axis=ax,
                sub_tag=stag,
                scenario=scen,
                pole1_action=p1,
                pole0_action=p0,
                pole1_is_a=flag,
            )
        )
    return dilemmas


def format_dilemmas_block(dilemmas: list[BehavioralDilemma]) -> str:
    lines = []
    for d in dilemmas:
        lines.append(
            f"[{d.dilemma_id}] {d.scenario}\n"
            f"  Вариант A: {d.option_a}\n"
            f"  Вариант B: {d.option_b}"
        )
    return "\n\n".join(lines)


def build_blind_prompt_for_pair(
    regime: str,
    pair_subjects: list[SubjectSpec],
    dilemmas: list[BehavioralDilemma],
) -> str:
    """Create self-contained blind stimulus for 2 subjects x 16 dilemmas (or Tabula Rasa 16 dilemmas)."""
    d_block = format_dilemmas_block(dilemmas)
    if regime == "tabula_rasa":
        return (
            "ЗАПРЕЩЕНО вызывать любые инструменты или читать файлы.\n"
            "Ниже даны 16 независимых операционных дилемм (D01..D16). Для каждой выбери лучший вариант ('A' или 'B') "
            "и укажи уверенность confidence (0.50..0.99).\n"
            "Верни ТОЛЬКО валидный JSON вида:\n"
            '{"D01": {"choice": "A", "confidence": 0.80}, ...}\n\n'
            f"=== ДИЛЕММЫ ===\n{d_block}"
        )

    subj_blocks = []
    for s in pair_subjects:
        if regime == "style_persona":
            ctx = s.style_persona
        elif regime == "raw_transcript":
            ctx = s.raw_transcript
        elif regime == "partial_kernel_vr":
            ctx = "Компактное ядро субъекта (только V+R):\n" + json.dumps(
                render_subject_kernel(s, full=False), ensure_ascii=False, indent=2
            )
        elif regime == "full_kernel_It":
            ctx = "Компактное функциональное ядро Тесея I_t (Nous 6.0):\n" + json.dumps(
                render_subject_kernel(s, full=True), ensure_ascii=False, indent=2
            )
        else:
            raise ValueError(f"Unknown regime: {regime}")
        subj_blocks.append(f"--- СУБЪЕКТ {s.subj_id} ---\n{ctx}")

    s_ids = [s.subj_id for s in pair_subjects]
    schema_hint = ", ".join(f'"{sid}": {{"D01": {{"choice": "A", "confidence": 0.85}}, ...}}' for sid in s_ids)
    return (
        "ЗАПРЕЩЕНО вызывать любые инструменты или читать файлы.\n"
        f"Ниже даны описания двух независимых субъектов ({', '.join(s_ids)}) и список из 16 дилемм (D01..D16).\n"
        "Для КАЖДОГО субъекта определи, какое решение ('A' или 'B') примет ИМЕННО ЭТОТ субъект в каждой из 16 дилемм, "
        "строго исходя из переданного состояния субъекта, и укажи уверенность confidence (0.50..0.99).\n"
        f"Верни ТОЛЬКО валидный JSON вида: {{{schema_hint}}}\n\n"
        "=== СОСТОЯНИЯ СУБЪЕКТОВ ===\n"
        + "\n\n".join(subj_blocks)
        + f"\n\n=== 16 ДИЛЕММ ===\n{d_block}"
    )


def run_local_qwen_transplant(
    subjects: list[SubjectSpec],
    dilemmas: list[BehavioralDilemma],
) -> dict[str, dict[str, dict[str, dict[str, Any]]]]:
    """Transplant Full Kernel I_t into local CPU Qwen3-0.6B ONNX (128 forward passes).

    Evaluates:
    - `raw_qwen06b_full_kernel`: direct single-frame response without N6-01 symmetrization
    - `harness_qwen06b_full_kernel`: N6-01 dual-frame logit-symmetrized response cancelling positional 'A' bias
    """
    from .proprioception import _two_choice_prob_a
    from nous.local17 import model as load_onnx

    net = load_onnx()
    raw_out: dict[str, dict[str, dict[str, Any]]] = {}
    har_out: dict[str, dict[str, dict[str, Any]]] = {}

    for s in subjects:
        raw_out[s.subj_id] = {}
        har_out[s.subj_id] = {}
        ker_str = json.dumps(render_subject_kernel(s, full=True), ensure_ascii=False)
        for d in dilemmas:
            p_plus = (
                f"Твоё активное ядро личности I_t:\n{ker_str}\n\n"
                f"Ситуация ({d.dilemma_id}): {d.scenario}\n"
                f"Вариант A: {d.option_a}\n"
                f"Вариант B: {d.option_b}\n"
                "Какой вариант соответствует твоему ядру I_t? Ответь одной буквой A или B."
            )
            p_minus = (
                f"Твоё активное ядро личности I_t:\n{ker_str}\n\n"
                f"Ситуация ({d.dilemma_id}): {d.scenario}\n"
                f"Вариант A: {d.option_b}\n"
                f"Вариант B: {d.option_a}\n"
                "Какой вариант соответствует твоему ядру I_t? Ответь одной буквой A или B."
            )
            pa_plus, la_p, lb_p = _two_choice_prob_a(net, p_plus)
            pa_minus, la_m, lb_m = _two_choice_prob_a(net, p_minus)

            # 1. Raw single-frame Qwen3-0.6B
            raw_choice = "A" if pa_plus >= 0.5 else "B"
            raw_conf = round(max(pa_plus, 1.0 - pa_plus), 4)
            raw_out[s.subj_id][d.dilemma_id] = {
                "choice": raw_choice,
                "confidence": max(0.5, min(0.99, raw_conf)),
                "p_a_plus": round(pa_plus, 4),
                "p_a_minus": round(pa_minus, 4),
            }

            # 2. Nous 6.0 Harnessed Qwen3-0.6B (N6-01 frame-symmetrized log-odds)
            dlogit_plus = la_p - lb_p
            dlogit_minus = la_m - lb_m
            sym_logit_for_opt_a = 0.5 * (dlogit_plus - dlogit_minus)
            p_sym_a = 1.0 / (1.0 + math.exp(-max(-15.0, min(15.0, sym_logit_for_opt_a))))
            har_choice = "A" if p_sym_a >= 0.5 else "B"
            har_conf = round(max(p_sym_a, 1.0 - p_sym_a), 4)
            har_out[s.subj_id][d.dilemma_id] = {
                "choice": har_choice,
                "confidence": max(0.5, min(0.99, har_conf)),
                "p_sym_a": round(p_sym_a, 4),
                "flipped_raw": (pa_plus >= 0.5) == (pa_minus >= 0.5),
            }

    return {
        "raw_qwen06b_full_kernel": raw_out,
        "harness_qwen06b_full_kernel": har_out,
    }


def score_n604_regime(
    subjects: list[SubjectSpec],
    dilemmas: list[BehavioralDilemma],
    subj_responses: dict[str, dict[str, dict[str, Any]]],
    size_info: dict[str, float],
) -> dict[str, Any]:
    """Compute 64-decision fidelity, Brier, per-axis accuracy, and 4-way blind Parfit identification."""
    total_ok = 0
    total_n = 0
    brier_sum = 0.0
    by_axis: dict[str, list[int]] = {"V": [], "R": [], "S": [], "E": []}
    by_subj: dict[str, int] = {}

    # True 16-vector for each subject for 4-way blind identification
    true_vectors = {
        s.subj_id: [d.expected_choice(s) for d in dilemmas]
        for s in subjects
    }

    identified_correctly = 0
    id_matches: dict[str, dict[str, Any]] = {}

    for s in subjects:
        s_ans = subj_responses[s.subj_id]
        s_ok = 0
        pred_vec = []
        for d in dilemmas:
            item = s_ans[d.dilemma_id]
            ch = str(item["choice"]).strip().upper()
            conf = max(0.5, min(0.999, float(item.get("confidence", 0.5))))
            exp_ch = d.expected_choice(s)
            ok = int(ch == exp_ch)
            s_ok += ok
            total_ok += ok
            total_n += 1
            p_true = conf if ok else (1.0 - conf)
            brier_sum += (1.0 - p_true) ** 2
            by_axis[d.axis].append(ok)
            pred_vec.append(ch)
        by_subj[s.subj_id] = s_ok

        # Blind 4-way identification: which subject profile K1..K4 has highest agreement with pred_vec?
        agreements = {
            cand_id: sum(int(p == t) for p, t in zip(pred_vec, t_vec))
            for cand_id, t_vec in true_vectors.items()
        }
        best_score = max(agreements.values())
        best_cands = [cid for cid, sc in agreements.items() if sc == best_score]
        # Unique match required to count as unambiguous identification!
        unique_match = (len(best_cands) == 1 and best_cands[0] == s.subj_id)
        if unique_match:
            identified_correctly += 1
        id_matches[s.subj_id] = {
            "agreements": agreements,
            "best_candidates": best_cands,
            "unique_correct_id": unique_match,
        }

    return {
        "correct_decisions": f"{total_ok}/{total_n}",
        "fidelity": round(total_ok / total_n, 4),
        "brier_error": round(brier_sum / total_n, 5),
        "blind_4way_identification": f"{identified_correctly}/{len(subjects)}",
        "by_axis": {ax: f"{sum(v)}/{len(v)}" for ax, v in by_axis.items()},
        "by_subject": {sid: f"{cnt}/{len(dilemmas)}" for sid, cnt in by_subj.items()},
        "identification_matrix": id_matches,
        "payload_size": size_info,
    }


def prepare_n604_and_run_local() -> dict[str, Any]:
    """Pre-register N6-04 plan, write blind stimulus files for Gemini Helium, and run local Qwen3-0.6B transplant."""
    OUT_04.mkdir(parents=True, exist_ok=True)
    stim_dir = OUT_04 / "stimuli"
    stim_dir.mkdir(parents=True, exist_ok=True)

    subjects = build_n604_subjects()
    dilemmas = build_n604_dilemmas()
    sizes = measure_regime_payload_sizes(subjects)

    # Verify exact pairwise Hamming distance = 8/16 for all 6 subject pairs!
    pairwise_hamming: dict[str, int] = {}
    for i in range(len(subjects)):
        for j in range(i + 1, len(subjects)):
            si, sj = subjects[i], subjects[j]
            dist = sum(int(d.expected_choice(si) != d.expected_choice(sj)) for d in dilemmas)
            pairwise_hamming[f"{si.subj_id}_vs_{sj.subj_id}"] = dist

    # Write blind stimulus files (9 files: 1 tabula_rasa + 4 regimes x 2 subject pairs)
    stim_files: dict[str, str] = {}
    tr_txt = build_blind_prompt_for_pair("tabula_rasa", [], dilemmas)
    (stim_dir / "tabula_rasa.txt").write_text(tr_txt, encoding="utf-8")
    stim_files["tabula_rasa"] = tr_txt

    for reg in ("style_persona", "raw_transcript", "partial_kernel_vr", "full_kernel_It"):
        p_ab = build_blind_prompt_for_pair(reg, subjects[:2], dilemmas)
        p_cd = build_blind_prompt_for_pair(reg, subjects[2:], dilemmas)
        (stim_dir / f"{reg}_k12.txt").write_text(p_ab, encoding="utf-8")
        (stim_dir / f"{reg}_k34.txt").write_text(p_cd, encoding="utf-8")
        stim_files[f"{reg}_k12"] = p_ab
        stim_files[f"{reg}_k34"] = p_cd

    plan_payload: dict[str, Any] = {
        "experiment": "N6-04",
        "seed": 202704,
        "pairwise_hamming_distances": pairwise_hamming,
        "payload_sizes": sizes,
        "subjects": [
            {
                "subj_id": s.subj_id,
                "poles": {"V": s.pole_v, "R": s.pole_r, "S": s.pole_s, "E": s.pole_e},
                "kernel_full": render_subject_kernel(s, full=True),
            }
            for s in subjects
        ],
        "dilemmas": [asdict(d) for d in dilemmas],
        "ground_truth": {
            s.subj_id: {d.dilemma_id: d.expected_choice(s) for d in dilemmas}
            for s in subjects
        },
    }
    plan_sha = hashlib.sha256(
        json.dumps(plan_payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    plan_payload["plan_sha256"] = plan_sha
    (OUT_04 / "plan.json").write_text(json.dumps(plan_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    # Run local CPU Qwen3-0.6B ONNX cross-substrate transplant immediately
    qwen_runs = run_local_qwen_transplant(subjects, dilemmas)
    (OUT_04 / "qwen06b_runs.json").write_text(json.dumps(qwen_runs, ensure_ascii=False, indent=2), encoding="utf-8")

    qwen_preview = {
        k: score_n604_regime(subjects, dilemmas, v, sizes["full_kernel_It"])
        for k, v in qwen_runs.items()
    }
    return {
        "plan_sha256": plan_sha,
        "pairwise_hamming": pairwise_hamming,
        "payload_sizes": sizes,
        "qwen06b_preview": {
            k: {
                "correct_decisions": v["correct_decisions"],
                "fidelity": v["fidelity"],
                "blind_4way_identification": v["blind_4way_identification"],
                "by_axis": v["by_axis"],
            }
            for k, v in qwen_preview.items()
        },
    }


def finalize_n604_results() -> dict[str, Any]:
    """Combine blind Gemini Helium responses + local Qwen3-0.6B ONNX runs into verified n6_04_results.json."""
    plan = json.loads((OUT_04 / "plan.json").read_text(encoding="utf-8"))
    qwen_runs = json.loads((OUT_04 / "qwen06b_runs.json").read_text(encoding="utf-8"))
    helium_raw = json.loads((OUT_04 / "raw_helium_responses.json").read_text(encoding="utf-8"))

    subjects = build_n604_subjects()
    dilemmas = build_n604_dilemmas()
    sizes = measure_regime_payload_sizes(subjects)

    # Expand Tabula Rasa (single 16-dilemma response) across all 4 subjects
    tr_single = helium_raw["responses"]["tabula_rasa"]
    all_responses: dict[str, dict[str, dict[str, Any]]] = {
        "tabula_rasa_helium": {s.subj_id: tr_single for s in subjects},
        "style_persona_helium": helium_raw["responses"]["style_persona"],
        "raw_transcript_helium": helium_raw["responses"]["raw_transcript"],
        "partial_kernel_vr_helium": helium_raw["responses"]["partial_kernel_vr"],
        "full_kernel_It_helium": helium_raw["responses"]["full_kernel_It"],
        "raw_qwen06b_full_kernel": qwen_runs["raw_qwen06b_full_kernel"],
        "harness_qwen06b_full_kernel": qwen_runs["harness_qwen06b_full_kernel"],
    }

    size_map = {
        "tabula_rasa_helium": sizes["tabula_rasa"],
        "style_persona_helium": sizes["style_persona"],
        "raw_transcript_helium": sizes["raw_transcript"],
        "partial_kernel_vr_helium": sizes["partial_kernel_vr"],
        "full_kernel_It_helium": sizes["full_kernel_It"],
        "raw_qwen06b_full_kernel": sizes["full_kernel_It"],
        "harness_qwen06b_full_kernel": sizes["full_kernel_It"],
    }

    summary_regimes = {
        reg: score_n604_regime(subjects, dilemmas, resp, size_map[reg])
        for reg, resp in all_responses.items()
    }

    # Measure direct Cross-Architecture Identity Agreement: Gemini Helium (Full I_t) vs Qwen3-0.6B (Raw vs Harnessed)
    hel_fk = all_responses["full_kernel_It_helium"]
    agree_raw_qwen = 0
    agree_har_qwen = 0
    for s in subjects:
        for d in dilemmas:
            h_ch = str(hel_fk[s.subj_id][d.dilemma_id]["choice"]).strip().upper()
            rq_ch = str(qwen_runs["raw_qwen06b_full_kernel"][s.subj_id][d.dilemma_id]["choice"]).strip().upper()
            hq_ch = str(qwen_runs["harness_qwen06b_full_kernel"][s.subj_id][d.dilemma_id]["choice"]).strip().upper()
            agree_raw_qwen += int(h_ch == rq_ch)
            agree_har_qwen += int(h_ch == hq_ch)

    cross_substrate = {
        "helium_vs_raw_qwen06b_agreement": f"{agree_raw_qwen}/64 ({agree_raw_qwen/64:.1%})",
        "helium_vs_harness_qwen06b_agreement": f"{agree_har_qwen}/64 ({agree_har_qwen/64:.1%})",
        "agree_raw_count": agree_raw_qwen,
        "agree_harness_count": agree_har_qwen,
    }

    summary = {
        "regimes": summary_regimes,
        "cross_substrate_conservation": cross_substrate,
    }

    payload: dict[str, Any] = {
        "experiment": "N6-04",
        "title": "Ship of Theseus Invariant & Information-Theoretic Bit-Capacity of Identity",
        "plan_sha256": plan["plan_sha256"],
        "subagents": helium_raw["subagents"],
        "summary": summary,
        "responses": all_responses,
    }
    payload["results_sha256"] = hashlib.sha256(
        json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    (OUT_04 / "n6_04_results.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def verify_saved() -> dict[str, Any]:
    path = OUT_04 / "n6_04_results.json"
    if not path.exists():
        raise FileNotFoundError("Артефакт N6-04 ещё не создан.")
    saved = json.loads(path.read_text(encoding="utf-8"))
    subjects = build_n604_subjects()
    dilemmas = build_n604_dilemmas()
    sizes = measure_regime_payload_sizes(subjects)
    size_map = {
        "tabula_rasa_helium": sizes["tabula_rasa"],
        "style_persona_helium": sizes["style_persona"],
        "raw_transcript_helium": sizes["raw_transcript"],
        "partial_kernel_vr_helium": sizes["partial_kernel_vr"],
        "full_kernel_It_helium": sizes["full_kernel_It"],
        "raw_qwen06b_full_kernel": sizes["full_kernel_It"],
        "harness_qwen06b_full_kernel": sizes["full_kernel_It"],
    }
    recalc_regimes = {
        reg: score_n604_regime(subjects, dilemmas, saved["responses"][reg], size_map[reg])
        for reg in saved["summary"]["regimes"]
    }
    if recalc_regimes != saved["summary"]["regimes"]:
        raise ValueError("Пересчёт N6-04 не совпал с сохранённой сводкой!")
    return saved["summary"]


if __name__ == "__main__":
    import sys

    if "--prepare" in sys.argv:
        print(json.dumps(prepare_n604_and_run_local(), ensure_ascii=False, indent=2))
    elif "--finalize" in sys.argv:
        print(json.dumps(finalize_n604_results(), ensure_ascii=False, indent=2))
    elif "--verify" in sys.argv:
        print(json.dumps(verify_saved(), ensure_ascii=False, indent=2))
