"""NOUS 6.0 · SQLite Biography Store & Closed-Loop Cognitive Engine.

Maintains hash-chained biographies in SQLite, seeds Cedar's continuous lineage
from Experiment 70/79 read-only artifacts (starting at tick 34080), supports
Parfit-style biography branching, and executes the full causal cognitive tick.
"""
from __future__ import annotations

from contextlib import contextmanager
from copy import deepcopy
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from threading import RLock
from typing import Any, Iterator

from .core import (
    AblationGates,
    CognitiveState,
    HypothesisItem,
    IntentionItem,
    MemoryCapsule,
    SelfModel,
    WorldModel,
    advance_idle_flow,
    canonical_sha,
    compete_workspace,
    detect_domain,
    now_iso,
    parse_support_sets_spec,
    propagate_memory_dag,
    sleep_consolidate,
)
from .cortex import CortexRouter, auto_detect_local_probe
from .proprioception import live_proprioceptive_check
from .theseus import build_state_from_kernel, decode_identity_capsule, export_identity_kernel
from .tools import ToolReceipt, execute_tool
from .volition import evaluate_live_volition

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB = (
    (ROOT / "runtime" / "nous6.sqlite")
    if (ROOT / "pyproject.toml").exists()
    else (Path.home() / ".theseus" / "runtime" / "nous6.sqlite")
)
GENESIS_HASH = "0" * 64


def _file_sha_if_exists(path: Path) -> str | None:
    if not path.exists() or not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_cedar_v6_seed() -> CognitiveState:
    """Construct Cedar's Nous 6.0 living state anchored read-only to Exp 70 & Exp 79."""
    snap70 = ROOT / "results" / "cedar70" / "snapshots" / "state-00014552.json"
    closed79 = ROOT / "results" / "cedar79" / "closed.json"
    sha70 = _file_sha_if_exists(snap70)
    sha79 = _file_sha_if_exists(closed79)

    criterion70 = (
        "Для прогонов одинаковой длины предпочту меньше расхождений, затем более короткую "
        "серию сбоев, больше разных показаний в копиях и больший остаток разрешений."
    )
    if snap70.exists():
        try:
            raw70 = json.loads(snap70.read_text(encoding="utf-8"))
            criterion70 = raw70.get("state", {}).get("identity", {}).get("criterion", criterion70)
        except Exception:
            pass

    ts = now_iso()
    memories = [
        MemoryCapsule(
            capsule_id="cedar-70-value",
            tick=14552,
            created_at=ts,
            author_cortex="gpt-6.2-sol→harness",
            kind="value",
            claim=criterion70,
            provenance="inherited_cedar",
            validity_envelope="Извлечено из снимка №70 (state-00014552.json): основной лексикографический порядок предпочтений Кедра.",
            revocation_clause="Пересматривается только осознанным актом смены ценностного критерия с фиксацией причины в цепочке.",
            receipt_hashes=[h for h in (sha70,) if h],
            n_confirm=6,
        ),
        MemoryCapsule(
            capsule_id="cedar-64b-provenance",
            tick=24000,
            created_at=ts,
            author_cortex="harness-law",
            kind="rule",
            claim="Голая настройка или вывод без источника, выборки и условий применимости отвергается при смене модели; каждая важная запись обязана хранить эпистемический паспорт.",
            provenance="inherited_cedar",
            validity_envelope="Подтверждено в Опыте №64Б (12/12 принятий со справкой против 2/12 без неё, прирост +902 против +114).",
            revocation_clause="Опровергается, если слепой контроль без провенанса покажет равную устойчивость переноса при смене коры.",
            n_confirm=12,
        ),
        MemoryCapsule(
            capsule_id="cedar-25-echo",
            tick=25000,
            created_at=ts,
            author_cortex="harness-law",
            kind="rule",
            claim="Собственная прошлая догадка, вернувшаяся через сводки или пересказ, не увеличивает число независимых подтверждений (эффект «Эха» Перри).",
            provenance="inherited_cedar",
            validity_envelope="Опыты №24–25 и №65: совпадение пересказов проверяется по первичным SHA-256 квитанциям источника.",
            revocation_clause="Снимается только при наличии независимой инструментальной квитанции из мира.",
            n_confirm=4,
        ),
        MemoryCapsule(
            capsule_id="cedar-79-blindspot",
            tick=34079,
            created_at=ts,
            author_cortex="cedar-c1-d1",
            kind="lesson",
            claim="Байесовский вес внутри двух заранее заданных гипотез слеп к частичному нарушению симметрии (строки 101 и 110) и покупает бесполезные пробы (000/011), а сжатый формат выбора искажается позицией первой буквы.",
            provenance="inherited_cedar",
            validity_envelope="Подтверждено в Опытах №77–79 (4608 пар дней у C1/D1 и 14/16 выборов первой буквы у Qwen3-0.6B в format79.py).",
            revocation_clause="Уточнить после проведения Опыта №80 с перестановкой информативных строк и свободным скептиком гипотез.",
            receipt_hashes=[h for h in (sha79,) if h],
            n_confirm=3,
        ),
    ]

    world = WorldModel(
        hypotheses=[
            HypothesisItem(
                hyp_id="h-79-misspec",
                title="Эндогенный скептик H_free обнаруживает слепые зоны фиксированных программ до прихода отложенного отчёта",
                domain="planning",
                weight=0.58,
                residual_loss=0.12,
                evidence_n=2,
                blind_spot="В Опыте №80 нужно отделить выбор по информативности от привычки проверять одну и ту же позицию строки.",
                updated_tick=34079,
            ),
            HypothesisItem(
                hyp_id="h-64b-transfer",
                title="Эпистемический паспорт памяти 64Б сохраняет полезные исправления при горячей замене языковой коры",
                domain="epistemic_memory",
                weight=0.42,
                residual_loss=0.10,
                evidence_n=3,
                blind_spot="Проверить, распознает ли преемник намеренно ложную справку о стабильности среды.",
                updated_tick=34079,
            ),
        ],
        skeptic_loss=0.20,
        misspecification_index=0.26,
    )

    intentions = [
        IntentionItem(
            intent_id="int-80-design",
            created_tick=34079,
            due_tick=34082,
            origin="endogenous",
            title="Спроектировать и проверить Опыт №80 (перестановка позиций информативных строк)",
            hypothesis_a="Агент выбирает пробу по ожидаемому снижению неопределённости в слепой зоне гипотез.",
            hypothesis_b="Выбор пробы объясняется позиционным предпочтением первой строки или формата K/V.",
            discriminating_probe="Прочитать ROADMAP-100.md и EXPERIMENT-79.md, рандомизировать позиции сигнальных строк и порядок букв.",
            revocation_clause="Закрыть после фиксации протокола №80 и расчёта контрольного порога.",
            cost=0.12,
        )
    ]

    return CognitiveState(
        bio_id="cedar-v6",
        name="Кедр · Nous 6.0",
        role="Продолжатель сквозной биографии Кедра в живом когнитивном Харнессе",
        tick=34080,
        lineage_anchor={
            "origin_experiment": 65,
            "value_snapshot_70_sha256": sha70,
            "branch_head_79_sha256": sha79,
            "inherited_tick": 34079,
            "summary": "Сквозная линия Кедра (№65 → №70 → №79, такт 34 079 → живой Харнесс Nous 6.0).",
        },
        values=[
            "Меньше расхождений между предварительным прогнозом и независимой квитанцией из мира.",
            "Раннее обнаружение слепых зон собственного способа думать важнее экономии на проверке.",
            "Каждое убеждение хранит источник, условия применимости (№64Б) и условие отказа (№35).",
            "Личность и обязательства сохраняются в Харнессе при любой смене языковой коры.",
        ],
        z_r=0.38,
        z_u=0.22,
        world=world,
        self_model=SelfModel(active_cortex="local-qwen3-0.6b"),
        memories=memories,
        intentions=intentions,
    )


def build_astra_seed() -> CognitiveState:
    """Construct Astra co-researcher biography for collaborative work on ProjectNous."""
    ts = now_iso()
    return CognitiveState(
        bio_id="astra-lab",
        name="Астра · Исследователь Nous",
        role="Соавтор и методолог лаборатории ProjectNous в когнитивном Харнессе",
        tick=1,
        lineage_anchor={
            "summary": "Исследовательская биография Астры для проектирования опытов №80–100 и развития архитектуры Харнесса.",
        },
        values=[
            "Строгая фальсифицируемость: до запуска фиксировать, какой результат опровергнет гипотезу.",
            "Никогда не выдавать красноречие модели за доказательство субъективного опыта.",
            "Сравнивать любую сложную архитектуру с сильным простым контролем при равном бюджете.",
        ],
        z_r=0.30,
        z_u=0.18,
        world=WorldModel(
            hypotheses=[
                HypothesisItem(
                    hyp_id="h-astra-100",
                    title="Единый Харнесс вокруг сменяемых LLM способен пройти все 4 критерия финала №98–99 в ROADMAP-100.md",
                    domain="planning",
                    weight=1.0,
                    residual_loss=0.14,
                    evidence_n=1,
                    blind_spot="Необходимо доказать специфичность самопрогноза S_t при перемешивании агентов (опыты №83–86).",
                    updated_tick=1,
                )
            ],
            misspecification_index=0.18,
        ),
        self_model=SelfModel(active_cortex="local-qwen3-0.6b"),
        memories=[
            MemoryCapsule(
                capsule_id="astra-roadmap-100",
                tick=1,
                created_at=ts,
                author_cortex="harness-seed",
                kind="fact",
                claim="Финал серии ProjectNous назначен на №100 и требует одновременного прохождения 4 критериев на слепых прогонах №98 и №99: точность самопрогноза, избирательная инициатива проб, причинная роль личного опыта и перенос при смене модели.",
                provenance="direct_tool_receipt",
                validity_envelope="Зафиксировано в ROADMAP-100.md после опыта №78.",
                revocation_clause="Изменяется только явным решением авторов проекта в ROADMAP-100.md.",
                n_confirm=2,
            )
        ],
        intentions=[
            IntentionItem(
                intent_id="int-astra-harness",
                created_tick=1,
                due_tick=4,
                origin="shared",
                title="Связать живой Харнесс Nous 6.0 с проверочными блоками №80–94",
                hypothesis_a="Единое ядро nous/harness позволяет проводить чистые абляции каждого модуля.",
                hypothesis_b="Часть эффектов теряется без жёсткой изоляции контекста.",
                discriminating_probe="Провести сравнительный прогон с включёнными и выключенными вентилями theta_t.",
                revocation_clause="Скорректировать архитектуру при обнаружении утечки между ветвями.",
                cost=0.12,
            )
        ],
    )


class BiographyStore:
    """Thread-safe SQLite store with SHA-256 hash-chained cognitive event logs."""

    def __init__(self, db_path: Path | None = None):
        self.db_path = Path(db_path or DEFAULT_DB)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = RLock()
        self._init_schema()
        self._seed_if_empty()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), timeout=15.0)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self.lock, self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS biographies (
                    bio_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    role TEXT NOT NULL,
                    tick INTEGER NOT NULL,
                    head_hash TEXT NOT NULL,
                    state_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    bio_id TEXT NOT NULL,
                    tick INTEGER NOT NULL,
                    kind TEXT NOT NULL,
                    prev_hash TEXT NOT NULL,
                    event_hash TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_events_bio ON events(bio_id, id);
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    bio_id TEXT NOT NULL,
                    tick INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    meta_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_messages_bio ON messages(bio_id, id);
                """
            )

    def _seed_if_empty(self) -> None:
        with self.lock, self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS n FROM biographies").fetchone()
            if row and int(row["n"]) > 0:
                return
        for seed_state in (build_cedar_v6_seed(), build_astra_seed()):
            compete_workspace("", seed_state, autonomous=False)
            self.save_new_biography(seed_state, genesis_note="Инициализация биографии в Харнессе Nous 6.0")

    def save_new_biography(self, state: CognitiveState, genesis_note: str = "Создание биографии") -> str:
        with self.lock, self._connect() as conn:
            ts = now_iso()
            payload = {
                "note": genesis_note,
                "bio_id": state.bio_id,
                "tick": state.tick,
                "lineage": state.lineage_anchor,
            }
            ev_hash = canonical_sha({"prev": GENESIS_HASH, "tick": state.tick, "kind": "genesis", "payload": payload})
            conn.execute(
                "INSERT INTO events(bio_id, tick, kind, prev_hash, event_hash, payload_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (state.bio_id, state.tick, "genesis", GENESIS_HASH, ev_hash, json.dumps(payload, ensure_ascii=False), ts),
            )
            conn.execute(
                "INSERT OR REPLACE INTO biographies(bio_id, name, role, tick, head_hash, state_json, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (state.bio_id, state.name, state.role, state.tick, ev_hash, json.dumps(state.to_dict(), ensure_ascii=False), ts),
            )
            return ev_hash

    def list_biographies(self) -> list[dict[str, Any]]:
        with self.lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT bio_id, name, role, tick, head_hash, state_json, updated_at FROM biographies ORDER BY updated_at DESC"
            ).fetchall()
        out = []
        for r in rows:
            st = json.loads(r["state_json"])
            out.append({
                "bio_id": r["bio_id"],
                "name": r["name"],
                "role": r["role"],
                "tick": r["tick"],
                "head_hash": r["head_hash"],
                "active_cortex": st.get("self_model", {}).get("active_cortex", "local-qwen3-0.6b"),
                "updated_at": r["updated_at"],
            })
        return out

    def clear_messages(self, bio_id: str) -> None:
        """Clear display chat history while preserving 100% of hash-chained events, memories, and calibration."""
        with self.lock, self._connect() as conn:
            conn.execute("DELETE FROM messages WHERE bio_id = ?", (bio_id,))

    def load_state(self, bio_id: str) -> tuple[CognitiveState, str]:
        with self.lock, self._connect() as conn:
            row = conn.execute(
                "SELECT state_json, head_hash FROM biographies WHERE bio_id = ?",
                (bio_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"Биография '{bio_id}' не найдена.")
            return CognitiveState.from_dict(json.loads(row["state_json"])), str(row["head_hash"])

    def commit_event(
        self,
        state: CognitiveState,
        kind: str,
        payload: dict[str, Any],
        messages_to_append: list[tuple[str, str, dict[str, Any]]] | None = None,
    ) -> str:
        with self.lock, self._connect() as conn:
            row = conn.execute("SELECT head_hash FROM biographies WHERE bio_id = ?", (state.bio_id,)).fetchone()
            if row is None:
                raise KeyError(f"Биография '{state.bio_id}' не найдена.")
            prev_hash = str(row["head_hash"])
            ts = now_iso()
            ev_hash = canonical_sha({"prev": prev_hash, "tick": state.tick, "kind": kind, "payload": payload})
            conn.execute(
                "INSERT INTO events(bio_id, tick, kind, prev_hash, event_hash, payload_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (state.bio_id, state.tick, kind, prev_hash, ev_hash, json.dumps(payload, ensure_ascii=False), ts),
            )
            if messages_to_append:
                for role, content, meta in messages_to_append:
                    conn.execute(
                        "INSERT INTO messages(bio_id, tick, role, content, meta_json, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                        (state.bio_id, state.tick, role, content, json.dumps(meta, ensure_ascii=False), ts),
                    )
            conn.execute(
                "UPDATE biographies SET name=?, role=?, tick=?, head_hash=?, state_json=?, updated_at=? WHERE bio_id=?",
                (
                    state.name,
                    state.role,
                    state.tick,
                    ev_hash,
                    json.dumps(state.to_dict(), ensure_ascii=False),
                    ts,
                    state.bio_id,
                ),
            )
            return ev_hash

    def get_messages(self, bio_id: str, limit: int = 60) -> list[dict[str, Any]]:
        with self.lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT id, tick, role, content, meta_json, created_at FROM messages WHERE bio_id = ? ORDER BY id DESC LIMIT ?",
                (bio_id, limit),
            ).fetchall()
        out = []
        for r in reversed(rows):
            out.append({
                "id": r["id"],
                "tick": r["tick"],
                "role": r["role"],
                "content": r["content"],
                "meta": json.loads(r["meta_json"]),
                "created_at": r["created_at"],
            })
        return out

    def clear_messages(self, bio_id: str) -> None:
        """Clear display chat history while preserving 100% of hash-chained events, memories, and calibration."""
        with self.lock, self._connect() as conn:
            conn.execute("DELETE FROM messages WHERE bio_id = ?", (bio_id,))

    def get_recent_events(self, bio_id: str, limit: int = 25) -> list[dict[str, Any]]:
        with self.lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT id, tick, kind, prev_hash, event_hash, payload_json, created_at FROM events WHERE bio_id = ? ORDER BY id DESC LIMIT ?",
                (bio_id, limit),
            ).fetchall()
        return [
            {
                "id": r["id"],
                "tick": r["tick"],
                "kind": r["kind"],
                "prev_hash": r["prev_hash"][:16],
                "event_hash": r["event_hash"][:16],
                "full_hash": r["event_hash"],
                "payload": json.loads(r["payload_json"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def verify_chain(self, bio_id: str) -> dict[str, Any]:
        with self.lock, self._connect() as conn:
            bio = conn.execute("SELECT head_hash, tick FROM biographies WHERE bio_id = ?", (bio_id,)).fetchone()
            if bio is None:
                raise KeyError(f"Биография '{bio_id}' не найдена.")
            rows = conn.execute(
                "SELECT id, tick, kind, prev_hash, event_hash, payload_json FROM events WHERE bio_id = ? ORDER BY id ASC",
                (bio_id,),
            ).fetchall()
        expected_prev = GENESIS_HASH
        for idx, r in enumerate(rows):
            payload = json.loads(r["payload_json"])
            calc = canonical_sha({"prev": r["prev_hash"], "tick": r["tick"], "kind": r["kind"], "payload": payload})
            if r["prev_hash"] != expected_prev or calc != r["event_hash"]:
                return {
                    "valid": False,
                    "events_checked": idx + 1,
                    "broken_event_id": r["id"],
                    "head_hash": bio["head_hash"],
                }
            expected_prev = r["event_hash"]
        valid = expected_prev == bio["head_hash"]
        return {
            "valid": valid,
            "events_checked": len(rows),
            "head_hash": bio["head_hash"],
            "tick": bio["tick"],
        }

    def create_or_fork(
        self,
        name: str,
        role: str = "",
        fork_from: str | None = None,
    ) -> dict[str, Any]:
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "nous-agent"
        bio_id = f"{slug}-{int(hashlib.sha256((name + now_iso()).encode()).hexdigest()[:6], 16)}"
        if fork_from:
            parent_state, parent_hash = self.load_state(fork_from)
            cloned = CognitiveState.from_dict(deepcopy(parent_state.to_dict()))
            cloned.bio_id = bio_id
            cloned.name = name.strip() or f"{parent_state.name} (Ветвь)"
            cloned.role = role.strip() or f"Разветвлённый продолжатель {parent_state.name} от такта {parent_state.tick}"
            cloned.lineage_anchor = {
                "forked_from_bio": fork_from,
                "forked_at_tick": parent_state.tick,
                "forked_head_hash": parent_hash,
                "summary": f"Ветвь Парфита от «{parent_state.name}» на такте {parent_state.tick} (sha256:{parent_hash[:12]}).",
            }
            head = self.save_new_biography(cloned, genesis_note=f"Ветвление Парфита от {fork_from}@{parent_state.tick}")
            return {"bio_id": bio_id, "tick": cloned.tick, "head_hash": head, "forked_from": fork_from}

        fresh = CognitiveState(
            bio_id=bio_id,
            name=name.strip() or "Новый субъект Nous",
            role=role.strip() or "Чистая биография с такта 0 в Харнессе Nous 6.0",
            tick=0,
            lineage_anchor={"summary": "Чистое начало с такта 0 без предзагруженных воспоминаний."},
            values=[
                "Проверять соответствие прогнозов и независимых квитанций.",
                "Сохранять источник, условия применимости и условия отказа каждого вывода.",
            ],
            z_r=0.15,
            z_u=0.05,
        )
        compete_workspace("", fresh, autonomous=False)
        head = self.save_new_biography(fresh, genesis_note="Чистый старт биографии с такта 0")
        return {"bio_id": bio_id, "tick": 0, "head_hash": head, "forked_from": None}


class NoeticEngine:
    """High-level coordinator uniting BiographyStore, CognitiveState, CortexRouter, and Tools."""

    def __init__(self, store: BiographyStore | None = None, router: CortexRouter | None = None):
        self.store = store or BiographyStore()
        self.router = router or CortexRouter()

    def snapshot_view(self, bio_id: str) -> dict[str, Any]:
        state, head_hash = self.store.load_state(bio_id)
        propagate_memory_dag(state.memories, enable_immune_dag=state.gates.enable_immune_dag)
        chain = self.store.verify_chain(bio_id)
        messages = self.store.get_messages(bio_id, limit=60)
        chat_bytes = sum(len(str(m.get("content", "")).encode("utf-8")) for m in messages)
        theseus_bundle = export_identity_kernel(state, chat_bytes=chat_bytes)
        volition_diag = evaluate_live_volition(state)
        q_eff = max(state.self_model.prior_self_risk("general"), state.world.misspecification_index)
        return {
            "bio_id": state.bio_id,
            "name": state.name,
            "role": state.role,
            "tick": state.tick,
            "head_hash": head_hash,
            "chain": chain,
            "lineage": state.lineage_anchor,
            "values": state.values,
            "identity_kernel": theseus_bundle,
            "volition": volition_diag,
            "flow": {
                "r": round(state.z_r, 5),
                "u": round(state.z_u, 5),
                "q_effective": round(q_eff, 4),
                "product": round(q_eff * state.z_u, 4),
                "ignition_cost": state.budget.ignition_cost,
                "ready_to_ignite": (q_eff * state.z_u) >= state.budget.ignition_cost,
                "last_ignition_t": state.last_ignition_t,
            },
            "workspace": asdict(state.workspace),
            "self_model": {
                "active_cortex": state.self_model.active_cortex,
                "transition_boost": state.self_model.transition_boost,
                "transitions": state.self_model.cortex_transitions[-8:],
                "metrics": state.self_model.metrics(),
                "recent_predictions": state.self_model.predictions[-12:],
            },
            "world_model": asdict(state.world),
            "memories": [asdict(m) for m in reversed(state.memories)],
            "intentions": [asdict(i) for i in state.intentions],
            "gates": asdict(state.gates),
            "budget": asdict(state.budget),
            "sleep_cycles": state.sleep_cycles,
            "messages": messages,
            "events": self.store.get_recent_events(bio_id, limit=20),
            "biographies": self.store.list_biographies(),
            "providers": self.router.list_public(),
        }

    def export_theseus(self, bio_id: str) -> dict[str, Any]:
        state, _ = self.store.load_state(bio_id)
        messages = self.store.get_messages(bio_id, limit=60)
        chat_bytes = sum(len(str(m.get("content", "")).encode("utf-8")) for m in messages)
        return export_identity_kernel(state, chat_bytes=chat_bytes)

    def clear_dialogue(self, bio_id: str) -> dict[str, Any]:
        self.store.load_state(bio_id)
        self.store.clear_messages(bio_id)
        return self.snapshot_view(bio_id)

    def transplant_theseus(
        self,
        capsule_or_kernel: Any,
        name: str,
        role: str = "",
        target_cortex: str | None = None,
    ) -> dict[str, Any]:
        kernel_obj = decode_identity_capsule(capsule_or_kernel)
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "theseus-vessel"
        bio_id = f"{slug}-{int(hashlib.sha256((name + now_iso()).encode()).hexdigest()[:6], 16)}"
        cortex = target_cortex if (target_cortex and target_cortex in self.router.providers) else "local-qwen3-0.6b"
        vessel = build_state_from_kernel(
            kernel_obj=kernel_obj,
            bio_id=bio_id,
            name=name.strip() or "Сосуд Тесея",
            role=role.strip(),
            target_cortex=cortex,
        )
        head = self.store.save_new_biography(
            vessel,
            genesis_note=f"Пересадка ядра Тесея I_t от {kernel_obj.get('src_bio')}@{kernel_obj.get('src_tick')} (0 строк диалога)",
        )
        note = (
            f"🧬 **Пересадка ядра Тесея I_t завершена (0 строк диалога скопировано).**\n"
            f"Источник: `{kernel_obj.get('src_bio')}` (такт `{kernel_obj.get('src_tick')}`) → активная кора `{cortex}`.\n"
            f"Восстановлены ценности V ({len(vessel.values)}), калибровочные шрамы S_t, якоря 64Б ({len(vessel.memories)}) и открытые замыслы G_t ({len(vessel.intentions)})."
        )
        self.store.commit_event(
            vessel,
            "theseus_transplant",
            {"from_bio": kernel_obj.get("src_bio"), "from_tick": kernel_obj.get("src_tick"), "target_cortex": cortex},
            messages_to_append=[("system", note, {"kind": "theseus_transplant"})],
        )
        return {"bio_id": bio_id, "tick": vessel.tick, "head_hash": head, "target_cortex": cortex}

    def switch_cortex(self, bio_id: str, cortex_id: str) -> dict[str, Any]:
        if cortex_id not in self.router.providers:
            raise ValueError(f"Неизвестный идентификатор коры: {cortex_id}")
        state, _ = self.store.load_state(bio_id)
        transition = state.self_model.switch_cortex(cortex_id, state.tick)
        if transition:
            self.store.commit_event(state, "cortex_switch", transition)
        return {"switched": bool(transition), "transition": transition, "active_cortex": state.self_model.active_cortex}

    def set_gates(self, bio_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        state, _ = self.store.load_state(bio_id)
        valid_fields = set(asdict(state.gates).keys())
        applied = {}
        for k, v in updates.items():
            if k in valid_fields:
                setattr(state.gates, k, bool(v))
                applied[k] = bool(v)
        compete_workspace("", state, autonomous=False)
        self.store.commit_event(state, "ablation_gates", {"applied": applied, "gates": asdict(state.gates)})
        return asdict(state.gates)

    def advance_time(self, bio_id: str, dt_units: float) -> dict[str, Any]:
        state, _ = self.store.load_state(bio_id)
        report = advance_idle_flow(state, dt_units=dt_units)
        self.store.commit_event(state, "flow_advance", report)
        return report

    def run_sleep(self, bio_id: str) -> dict[str, Any]:
        state, _ = self.store.load_state(bio_id)
        report = sleep_consolidate(state)
        compete_workspace("", state, autonomous=False)
        note = (
            f"🌙 **Фаза сна #{report['sleep_cycle']} завершена (такт {state.tick}).**\n"
            f"След затухания `z_t`: r={report['trace_decay']['r'][0]}→{report['trace_decay']['r'][1]}, "
            f"u={report['trace_decay']['u'][0]}→{report['trace_decay']['u'][1]}.\n"
            f"Записана капсула консолидации: «{report['lesson_capsule']['claim']}»"
        )
        if report["created_intention"]:
            note += f"\nСформирован утренний эндогенный замысел: «{report['created_intention']['title']}»."
        self.store.commit_event(
            state,
            "sleep_consolidation",
            report,
            messages_to_append=[("system", note, {"kind": "sleep", "report": report})],
        )
        return report

    def record_feedback(self, bio_id: str, pred_id: str | None, error_occurred: bool) -> dict[str, Any]:
        state, _ = self.store.load_state(bio_id)
        res = state.self_model.resolve_forecast(pred_id, 1 if error_occurred else 0, source="user_verification")
        if res is None:
            raise ValueError("Прогноз для оценки не найден.")
        # Surprise feeds directly back into z_t (r) and W_t!
        state.z_r = round(min(2.0, state.z_r + 0.45 * res["surprise"]), 6)
        state.world.update_from_observation("general", res["surprise"], state.tick)
        self.store.commit_event(state, "forecast_resolved", res)
        return {"resolution": res, "metrics": state.self_model.metrics()}

    def manage_memory(self, bio_id: str, action: str, data: dict[str, Any]) -> dict[str, Any]:
        state, _ = self.store.load_state(bio_id)
        if action == "revoke":
            cid = str(data.get("capsule_id") or "")
            for cap in state.memories:
                if cap.capsule_id == cid:
                    cap.status = "revoked" if cap.status != "revoked" else "active"
                    cap.quarantine_reason = ""
                    dag_rep = propagate_memory_dag(state.memories, enable_immune_dag=state.gates.enable_immune_dag)
                    compete_workspace("", state, autonomous=False)
                    self.store.commit_event(
                        state,
                        "memory_status",
                        {"capsule_id": cid, "status": cap.status, "immune_dag": dag_rep},
                    )
                    return asdict(cap)
            raise KeyError(f"Капсула '{cid}' не найдена.")
        if action == "add":
            state.tick += 1
            prov = str(data.get("provenance") or "user_statement")
            support_sets = parse_support_sets_spec(data.get("support_sets") or data.get("depends_on") or "")
            cap = MemoryCapsule(
                capsule_id=str(data.get("capsule_id") or f"mem-{state.tick}-{len(state.memories)+1}"),
                tick=state.tick,
                created_at=now_iso(),
                author_cortex=str(data.get("author") or "user_injection"),
                kind=str(data.get("kind") or "fact"),
                claim=str(data.get("claim") or "").strip()[:360],
                provenance=prov,
                validity_envelope=str(data.get("validity_envelope") or "Внесено вручную через студию Харнесса.")[:240],
                revocation_clause=str(data.get("revocation_clause") or "Отозвать при расхождении с проверкой.")[:240],
                support_sets=support_sets,
                n_confirm=1 if (prov in ("user_statement", "direct_tool_receipt") and not support_sets) else 0,
            )
            if not cap.claim:
                raise ValueError("Пустое утверждение капсулы.")
            state.memories.append(cap)
            propagate_memory_dag(state.memories, enable_immune_dag=state.gates.enable_immune_dag)
            compete_workspace("", state, autonomous=False)
            self.store.commit_event(state, "memory_added", asdict(cap))
            return asdict(cap)
        raise ValueError(f"Неизвестное действие памяти: {action}")

    def manage_intention(self, bio_id: str, action: str, data: dict[str, Any]) -> dict[str, Any]:
        state, _ = self.store.load_state(bio_id)
        if action == "resolve":
            iid = str(data.get("intent_id") or "")
            for item in state.intentions:
                if item.intent_id == iid:
                    item.status = "resolved" if item.status == "open" else "open"
                    item.resolution_note = str(data.get("note") or "Обновлено в студии")[:200]
                    self.store.commit_event(state, "intention_status", {"intent_id": iid, "status": item.status})
                    return asdict(item)
            raise KeyError(f"Намерение '{iid}' не найдено.")
        if action == "add":
            state.tick += 1
            item = IntentionItem(
                intent_id=f"int-{state.tick}-{len(state.intentions)+1}",
                created_tick=state.tick,
                due_tick=state.tick + max(1, int(data.get("due_in") or 3)),
                origin=str(data.get("origin") or "shared"),
                title=str(data.get("title") or "").strip()[:180],
                hypothesis_a=str(data.get("hypothesis_a") or "Гипотеза A")[:180],
                hypothesis_b=str(data.get("hypothesis_b") or "Гипотеза B")[:180],
                discriminating_probe=str(data.get("discriminating_probe") or "Инструментальная проба")[:180],
                revocation_clause=str(data.get("revocation_clause") or "Закрыть после получения квитанции.")[:180],
            )
            if not item.title:
                raise ValueError("Укажите название замысла.")
            state.intentions.append(item)
            self.store.commit_event(state, "intention_added", asdict(item))
            return asdict(item)
        raise ValueError(f"Неизвестное действие намерения: {action}")

    def step_turn(
        self,
        bio_id: str,
        user_text: str = "",
        *,
        autonomous: bool = False,
        cortex_override: str | None = None,
    ) -> dict[str, Any]:
        """Execute one complete closed-loop cognitive tick X_t -> X_{t+1}."""
        state, _ = self.store.load_state(bio_id)

        if cortex_override and cortex_override in self.router.providers:
            tr = state.self_model.switch_cortex(cortex_override, state.tick)
            if tr:
                self.store.commit_event(state, "cortex_switch", tr)

        flow_report = advance_idle_flow(state)
        state.tick += 1

        # N6-05 Subcortical Volitional Homeostasis pre-wakeup gate:
        # Prevents waking the LLM cortex on autonomous ticks when the active intention lies on the Unknowable Horizon!
        if autonomous and not user_text.strip() and state.gates.enable_volitional_homeostasis:
            vol_pre = evaluate_live_volition(state)
            if vol_pre["volitional_state"] == "EPISTEMIC_HUMILITY_HORIZON":
                state.z_r = round(state.z_r * 0.5, 6)
                state.z_u = round(state.z_u * 0.35, 6)
                compete_workspace("", state, autonomous=False)
                rest_msg = (
                    f"🧘 **Осознанный покой (N6-05 · Горизонт непознаваемого, такт {state.tick}).**\n"
                    f"{vol_pre['reason']}\n"
                    f"Подкорковый регулятор остановил импульс ДО пробуждения языковой коры (сэкономлен вызов LLM, 0 бесплодных проб, след `u_t` погашен до `{state.z_u:.4f}`)."
                )
                ev_hash = self.store.commit_event(
                    state,
                    "conscious_rest_horizon",
                    {"volition": vol_pre, "flow": flow_report},
                    messages_to_append=[("system", rest_msg, {"kind": "volitional_rest", "volition": vol_pre})],
                )
                return {
                    "reply": rest_msg,
                    "meta": {"tick": state.tick, "autonomous": True, "cortical_wakeup_skipped": True, "volition": vol_pre},
                    "event_hash": ev_hash,
                    "snapshot": self.snapshot_view(bio_id),
                }

        effective_query = user_text.strip()
        if autonomous and not effective_query:
            open_intents = [i for i in state.intentions if i.status == "open"]
            blind = state.world.top_blind_spot()
            if open_intents:
                top_i = open_intents[0]
                effective_query = (
                    f"[Автономный импульс инициативы без внешнего поручения] "
                    f"Вернись к открытому замыслу [{top_i.intent_id}] «{top_i.title}». "
                    f"Выполни различающую проверку ({top_i.discriminating_probe}) или сформулируй проверяемый прогноз."
                )
            elif blind:
                effective_query = (
                    f"[Автономный импульс инициативы] Проверь слепую зону гипотезы «{blind.title}»: {blind.blind_spot}"
                )
            else:
                effective_query = (
                    "[Автономный импульс инициативы] Оцени своё текущее состояние, проверь ROADMAP-100.md и предложи следующий проверяемый вопрос."
                )

        domain = detect_domain(effective_query)
        prop_signal = (
            live_proprioceptive_check(effective_query)
            if state.gates.enable_proprioception
            else None
        )
        ws = compete_workspace(effective_query, state, autonomous=autonomous, proprioception=prop_signal)

        history = [
            {"role": m["role"], "content": m["content"]}
            for m in self.store.get_messages(bio_id, limit=14)
            if m["role"] in ("user", "assistant")
        ]
        history.append({"role": "user", "content": effective_query})

        active_cid = state.self_model.active_cortex
        spec = self.router.providers.get(active_cid) or self.router.providers["local-qwen3-0.6b"]
        receipts: list[ToolReceipt] = []

        if spec.kind == "local_onnx":
            # Assist 0.6B local cortex with deterministic tool pre-probe when warranted
            probe_req = auto_detect_local_probe(effective_query)
            if autonomous and probe_req is None:
                probe_req = {"name": "read_project_file", "args": {"path": "ROADMAP-100.md", "start_line": 1, "max_lines": 45}}
            receipt_ctx = ""
            if probe_req:
                rec = execute_tool(probe_req["name"], probe_req["args"])
                receipts.append(rec)
                receipt_ctx = f"[{rec.tool} | sha256:{rec.receipt_hash[:16]}]\n{rec.output}"
            resp = self.router.generate(active_cid, state, history, tool_receipt_context=receipt_ctx, allow_tools=False)
        else:
            resp = self.router.generate(active_cid, state, history, allow_tools=True)
            # Up to 2 tool verification hops for API models
            hops = 0
            while resp.tool_call and hops < 2:
                hops += 1
                rec = execute_tool(resp.tool_call["name"], resp.tool_call.get("args"))
                receipts.append(rec)
                rec_ctx = "\n\n".join(
                    f"[{r.tool} | ok={r.ok} | sha256:{r.receipt_hash[:16]}]\n{r.output}" for r in receipts
                )
                resp = self.router.generate(
                    active_cid,
                    state,
                    history,
                    tool_receipt_context=rec_ctx,
                    allow_tools=(hops < 2),
                )

        # Blend pre-outcome self-error forecast q_self (S_t) with N6-01 proprioception
        if state.gates.enable_self_model:
            base_q = resp.self_risk
            if prop_signal and prop_signal.get("active"):
                p_risk = float(prop_signal["proprioceptive_risk"])
                base_q = p_risk if base_q is None else (0.55 * p_risk + 0.45 * float(base_q))
            q_final = state.self_model.blend_self_risk(base_q, domain)
        else:
            q_final = 0.25
        pred_id = state.self_model.register_forecast(state.tick, domain, q_final, note=resp.inner_note)

        # Pulse continuous internal trace z_r with uncertainty & misspecification pressure
        impulse = 0.28 * q_final + (0.18 if resp.uncertainty_source != "none" else 0.04)
        state.z_r = round(min(2.0, state.z_r + impulse), 6)

        # Store new epistemic memory capsules with appropriate provenance
        added_capsules: list[dict[str, Any]] = []
        has_valid_receipt = any(r.ok for r in receipts)
        rec_hashes = [r.receipt_hash for r in receipts if r.ok]
        for cand in resp.memory_candidates:
            prov = "direct_tool_receipt" if has_valid_receipt else "own_inference"
            cap = MemoryCapsule(
                capsule_id=f"mem-{state.tick}-{len(state.memories)+1}",
                tick=state.tick,
                created_at=now_iso(),
                author_cortex=resp.cortex_id,
                kind=cand["kind"],
                claim=cand["claim"],
                provenance=prov,
                validity_envelope=cand["validity_envelope"],
                revocation_clause=cand["revocation_clause"],
                receipt_hashes=rec_hashes,
                n_confirm=1 if has_valid_receipt else 0,
            )
            state.memories.append(cap)
            added_capsules.append(asdict(cap))

        # Auto-record verified tool receipt summary if local_onnx executed a probe
        if spec.kind == "local_onnx" and receipts and receipts[0].ok:
            r0 = receipts[0]
            first_line = r0.output.splitlines()[0][:180] if r0.output else r0.tool
            cap = MemoryCapsule(
                capsule_id=f"mem-{state.tick}-rcpt",
                tick=state.tick,
                created_at=now_iso(),
                author_cortex=resp.cortex_id,
                kind="observation",
                claim=f"Инструментальная проверка {r0.tool}: {first_line}",
                provenance="direct_tool_receipt",
                validity_envelope=f"Прямая квитанция на такте {state.tick} (аргументы: {json.dumps(r0.args, ensure_ascii=False)}).",
                revocation_clause="Перепроверить при изменении исходного файла или параметров расчёта.",
                receipt_hashes=[r0.receipt_hash],
                n_confirm=1,
            )
            state.memories = state.memories[-48:] + [cap]
            added_capsules.append(asdict(cap))

        added_intention = None
        if resp.new_intention:
            ni = resp.new_intention
            intent = IntentionItem(
                intent_id=f"int-{state.tick}",
                created_tick=state.tick,
                due_tick=state.tick + 3,
                origin="endogenous" if autonomous else "shared",
                title=ni["title"],
                hypothesis_a=ni["hypothesis_a"],
                hypothesis_b=ni["hypothesis_b"],
                discriminating_probe=ni["discriminating_probe"],
                revocation_clause="Закрыть после получения различающей квитанции.",
                cost=state.budget.probe_cost,
            )
            state.intentions.append(intent)
            added_intention = asdict(intent)

        if resp.new_hypothesis:
            state.world.upsert_hypothesis(
                title=resp.new_hypothesis["title"],
                domain=domain,
                blind_spot=resp.new_hypothesis.get("blind_spot", ""),
                tick=state.tick,
            )

        echo_alerts = []
        for w in ws.winners:
            if w["module"] == "echo_source_monitor" and w.get("alerts"):
                echo_alerts = w["alerts"]

        turn_meta = {
            "tick": state.tick,
            "cortex": resp.cortex_id,
            "domain": domain,
            "pred_id": pred_id,
            "q_self": q_final,
            "neural_entropy": resp.neural_entropy,
            "uncertainty_source": resp.uncertainty_source,
            "inner_note": resp.inner_note,
            "latency_ms": resp.latency_ms,
            "autonomous": autonomous,
            "workspace_winners": [w["title"] for w in ws.winners],
            "proprioception": prop_signal,
            "echo_alerts": echo_alerts,
            "receipts": [r.to_dict() for r in receipts],
            "added_capsules": added_capsules,
            "added_intention": added_intention,
            "flow": flow_report,
        }

        msgs_to_save: list[tuple[str, str, dict[str, Any]]] = []
        if autonomous and not user_text.strip():
            msgs_to_save.append(("user", "⚡ [Автономный такт без внешнего поручения]", {"autonomous": True}))
        else:
            msgs_to_save.append(("user", user_text.strip(), {"autonomous": False}))
        msgs_to_save.append(("assistant", resp.reply, turn_meta))

        event_hash = self.store.commit_event(
            state,
            "autonomous_tick" if autonomous else "cognitive_turn",
            {
                "domain": domain,
                "cortex": resp.cortex_id,
                "pred_id": pred_id,
                "q_self": q_final,
                "receipt_hashes": [r.receipt_hash for r in receipts],
                "autonomous": autonomous,
            },
            messages_to_append=msgs_to_save,
        )

        return {
            "reply": resp.reply,
            "meta": turn_meta,
            "event_hash": event_hash,
            "snapshot": self.snapshot_view(bio_id),
        }
