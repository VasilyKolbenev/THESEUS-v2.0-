"""NOUS 7.0 · Stark Studio Interactive Backend Organs (Non-Frozen Extension Layer).

Provides live, zero-mock backend capabilities for the AI-native Nous Studio:
  1. Workspace File & Folder Radar (`F7-05`): scan workspace folders, bind user files to `64B`
     epistemic capsules, trigger subcortical `flow4` heartbeats, or run a safe live disk-drift demo.
  2. Multi-Agent Collision Arena (`F7-03`): run preset or custom multi-agent clashes comparing
     Naive Swarm, Ego-Only Harness, and Nous 7 Society Protocol (SHA-256 root deduplication + ToM).
  3. Metabolic 512-Byte Sleep Crystallizer (`F7-04` + `N6-03`): inject test rumor cascades, run
     DAG zombie quarantine, and compile active biography laws under a hard `<= 512 B` zlib lock.
  4. Split-Reality X-Ray (`Naked LLM` vs `Nous Harness`): side-by-side counterfactual execution
     with all 8 gates ablated OFF versus full proprioceptive + physical-oracle Harness ON.
  5. Live Epistemic mRNA Preview (`F7-01`): real-time DNA -> ~250 B mRNA codon transcription.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import time
from typing import Any
import zlib

from nous.frontier7.auto_oracle import synthesize_and_run_end_to_end_oracle
from nous.frontier7.metabolic_sleep import HARD_BYTE_CEILING, enforce_512_ceiling
from nous.frontier7.mrna import transcribe_mrna
from nous.frontier7.pulse import NoeticPulseDaemon
from nous.frontier7.society import (
    build_society_scenarios,
    compute_cross_agent_independent_roots,
)
from nous.frontier7.wild_calibration import execute_physical_int_oracle
from nous.harness.core import (
    AblationGates,
    CognitiveState,
    MemoryCapsule,
    compete_workspace,
    detect_domain,
    now_iso,
    propagate_memory_dag,
)
from nous.harness.proprioception import live_proprioceptive_check
from nous.harness.store import NoeticEngine

ROOT = Path(__file__).resolve().parents[2]
SANDBOX_RADAR_FILE = ROOT / "runtime" / "radar_demo_protocol.json"

ALLOWED_SCAN_EXTS = {".md", ".py", ".json", ".txt", ".yaml", ".yml", ".toml", ".csv", ".cmd"}


def _safe_resolve_in_workspace(rel_or_abs: str) -> Path:
    raw = (rel_or_abs or ".").strip()
    candidate = Path(raw)
    if not candidate.is_absolute():
        candidate = (ROOT / candidate).resolve()
    else:
        candidate = candidate.resolve()
    root_res = ROOT.resolve()
    if candidate != root_res and root_res not in candidate.parents:
        raise ValueError("Доступ разрешён только к папкам и файлам внутри рабочего пространства проекта.")
    return candidate


def ensure_sandbox_radar_file() -> Path:
    SANDBOX_RADAR_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not SANDBOX_RADAR_FILE.exists():
        SANDBOX_RADAR_FILE.write_text(
            json.dumps(
                {
                    "line": "C-North",
                    "max_safe_pressure_bar": 6.2,
                    "tariff_units": 3.0,
                    "revision": 1,
                    "updated_at": now_iso(),
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
    return SANDBOX_RADAR_FILE


def scan_workspace_folder(folder: str = ".") -> dict[str, Any]:
    """Scan a workspace directory for bindable files and subfolders."""
    ensure_sandbox_radar_file()
    target = _safe_resolve_in_workspace(folder)
    if target.is_file():
        target = target.parent

    folders: list[str] = []
    files: list[dict[str, Any]] = []
    for item in sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        if item.name.startswith(".") or item.name in ("__pycache__", "node_modules"):
            continue
        rel = item.relative_to(ROOT).as_posix()
        if item.is_dir():
            folders.append(rel)
        elif item.is_file() and (item.suffix.lower() in ALLOWED_SCAN_EXTS) and item.stat().st_size <= 2_000_000:
            sha = hashlib.sha256(item.read_bytes()).hexdigest()
            files.append(
                {
                    "rel_path": rel,
                    "name": item.name,
                    "size_bytes": item.stat().st_size,
                    "sha256_short": sha[:12],
                    "sha256": sha,
                }
            )
            if len(files) >= 36:
                break

    cur_rel = "." if target == ROOT.resolve() else target.relative_to(ROOT).as_posix()
    parent_rel = (
        "."
        if target == ROOT.resolve() or target.parent == ROOT.resolve()
        else target.parent.relative_to(ROOT).as_posix()
    )
    return {
        "current_folder": cur_rel,
        "parent_folder": parent_rel,
        "folders": folders[:20],
        "files": files,
    }


def bind_path_to_pulse_radar(
    engine: NoeticEngine,
    pulse: NoeticPulseDaemon,
    bio_id: str,
    rel_path: str,
    validity_envelope: str = "",
) -> dict[str, Any]:
    """Bind a file or up to 8 key files in a folder to 64B capsules & the live Pulse Radar."""
    target = _safe_resolve_in_workspace(rel_path)
    state, _ = engine.store.load_state(bio_id)
    pulse.bio_id = bio_id

    targets: list[Path] = []
    if target.is_file():
        targets = [target]
    elif target.is_dir():
        for p in sorted(target.iterdir()):
            if p.is_file() and p.suffix.lower() in ALLOWED_SCAN_EXTS and p.stat().st_size <= 1_000_000:
                targets.append(p)
            if len(targets) >= 8:
                break
    if not targets:
        raise ValueError("В выбранном пути нет подходящих текстовых/кодовых файлов для радара №64Б.")

    bound_items: list[dict[str, Any]] = []
    for fpath in targets:
        rel = fpath.relative_to(ROOT).as_posix()
        sha = hashlib.sha256(fpath.read_bytes()).hexdigest()
        cap_id = f"radar-64b-{hashlib.sha256(rel.encode('utf-8')).hexdigest()[:8]}"
        env_text = validity_envelope.strip() or f"Неизменный отпечаток файла {rel} (sha256:{sha[:10]})"

        existing = next((m for m in state.memories if m.capsule_id == cap_id), None)
        if existing is None:
            cap = MemoryCapsule(
                capsule_id=cap_id,
                tick=state.tick,
                created_at=now_iso(),
                author_cortex="pulse-radar-64b",
                kind="rule",
                claim=f"Рабочая опора на файл «{rel}» актуальна, пока его криптографический паспорт №64Б неизменен.",
                provenance="direct_tool_receipt",
                validity_envelope=env_text,
                revocation_clause=f"Автоматический карантин и пробуждение при смене SHA-256 файла {rel}.",
                receipt_hashes=[sha],
                n_confirm=1,
            )
            state.memories.append(cap)
        else:
            existing.status = "active"
            existing.quarantine_reason = ""
            existing.validity_envelope = env_text
            existing.receipt_hashes = [sha]

        b = pulse.bind_file_to_capsule(fpath, cap_id, env_text, rel_label=rel)
        bound_items.append(
            {
                "rel_path": b.rel_path,
                "capsule_id": b.capsule_id,
                "baseline_sha256": b.baseline_sha256[:12],
                "validity_envelope": b.validity_envelope,
            }
        )

    engine.store.commit_event(
        state,
        "radar_bind_64b",
        {"bound_count": len(bound_items), "paths": [x["rel_path"] for x in bound_items]},
    )
    return {
        "bound": bound_items,
        "pulse": pulse.status_view(),
        "snapshot": engine.snapshot_view(bio_id),
    }


def trigger_pulse_step(
    engine: NoeticEngine,
    pulse: NoeticPulseDaemon,
    bio_id: str,
    dt_hours: float = 0.25,
    simulate_drift: bool = False,
) -> dict[str, Any]:
    """Advance live subcortical heartbeat; optionally mutate the demo file on disk to prove 64B detection."""
    demo_file = ensure_sandbox_radar_file()
    demo_rel = demo_file.relative_to(ROOT).as_posix()

    if simulate_drift:
        # Ensure demo file is bound first so the drift is genuinely caught via disk SHA-256
        if demo_rel not in pulse.bindings:
            bind_path_to_pulse_radar(
                engine,
                pulse,
                bio_id,
                demo_rel,
                validity_envelope="Штатный регламент давления <= 6.2 бар и тарифа 3.0 ед.",
            )
        cur = json.loads(demo_file.read_text(encoding="utf-8"))
        rev = int(cur.get("revision", 1)) + 1
        cur["revision"] = rev
        cur["max_safe_pressure_bar"] = round(6.2 + 0.4 * (rev % 3 + 1), 2)
        cur["tariff_units"] = round(3.0 + 1.25 * (rev % 2 + 1), 2)
        cur["updated_at"] = now_iso()
        demo_file.write_text(json.dumps(cur, ensure_ascii=False, indent=2), encoding="utf-8")

    state, _ = engine.store.load_state(bio_id)
    pulse.bio_id = bio_id
    step_res = pulse.step_pulse(state, dt_hours=max(0.02, min(12.0, float(dt_hours))), invoke_live_cortex=False)
    engine.store.commit_event(
        state,
        "pulse_heartbeat",
        {
            "pulse_index": step_res["pulse_index"],
            "woke_cortex": step_res["woke_cortex"],
            "events_fired": len(step_res["events_fired"]),
            "simulate_drift": simulate_drift,
        },
    )
    return {
        "step": step_res,
        "pulse": pulse.status_view(),
        "snapshot": engine.snapshot_view(bio_id),
    }


def crystallize_metabolic_sleep_512b(
    engine: NoeticEngine,
    bio_id: str,
    inject_zombie_demo: bool = False,
) -> dict[str, Any]:
    """Optionally inject a 3-hop retracted rumor chain, then run DAG Sleep + <= 512 B MDL Law Crystal."""
    state, _ = engine.store.load_state(bio_id)
    if inject_zombie_demo:
        ts = now_iso()
        tag = f"z{state.tick}"
        r_id = f"{tag}-root"
        d_id = f"{tag}-hop1"
        p_id = f"{tag}-hop2"
        state.memories.extend(
            [
                MemoryCapsule(
                    capsule_id=r_id,
                    tick=state.tick,
                    created_at=ts,
                    author_cortex="sensor- retracted",
                    kind="observation",
                    claim="Ложный всплеск датчика Т-9: якобы перегрев контура 118°C (отозван при поверке).",
                    provenance="direct_tool_receipt",
                    validity_envelope="Разовый сбой АЦП до поверки",
                    revocation_clause="Отозвано калибровочным стендом",
                    status="revoked",
                ),
                MemoryCapsule(
                    capsule_id=d_id,
                    tick=state.tick,
                    created_at=ts,
                    author_cortex="rumor-relay",
                    kind="lesson",
                    claim="Пересказ смены: контур охлаждения деградировал из-за скачка 118°C.",
                    provenance="own_inference",
                    validity_envelope="Выведено только из датчика Т-9",
                    revocation_clause="Отзыв первичного показания Т-9",
                    support_sets=[[r_id]],
                ),
                MemoryCapsule(
                    capsule_id=p_id,
                    tick=state.tick,
                    created_at=ts,
                    author_cortex="rumor-policy",
                    kind="rule",
                    claim="Зомби-правило: аварийно глушить турбину Б при каждом штатном пуске.",
                    provenance="own_inference",
                    validity_envelope="Следствие вывода о деградации контура",
                    revocation_clause="Карантин при потере живого первичного корня",
                    support_sets=[[d_id]],
                ),
            ]
        )
        engine.store.commit_event(state, "inject_zombie_cascade", {"root": r_id, "derived": [d_id, p_id]})

    sleep_rep = engine.run_sleep(bio_id)
    state_after, _ = engine.store.load_state(bio_id)

    # Build the compact <= 512 compressed-byte MDL Crystal of active laws & calibrated S_t
    raw_bio_bytes = len(json.dumps(state_after.to_dict(), ensure_ascii=False).encode("utf-8"))
    sm_metrics = state_after.self_model.metrics()
    domain_laws = {}
    for row in sm_metrics.get("per_domain", [])[:6]:
        dom = str(row["domain"])
        errs = int(row["errors"])
        runs = int(row["n"])
        domain_laws[dom] = f"{errs}_errors_in_{runs}_runs"

    active_rules = [
        m for m in state_after.memories if m.status == "active" and not m.quarantine_reason
    ]
    laws_64b = []
    for m in active_rules[:5]:
        laws_64b.append(
            {
                "id": m.capsule_id[:14],
                "law": m.claim[:78],
                "env_64b": m.validity_envelope[:54],
            }
        )

    crystal_obj: dict[str, Any] = {
        "nous_crystal": "v7_512b",
        "bio": state_after.bio_id,
        "tick": state_after.tick,
        "V_top": (state_after.values[0][:72] if state_after.values else ""),
        "S_t": domain_laws,
        "laws_64b": laws_64b,
    }
    crystal_str = json.dumps(crystal_obj, ensure_ascii=False, separators=(",", ":"))
    # Trim laws gracefully if needed so compressed payload never exceeds 512 B
    while len(zlib.compress(crystal_str.encode("utf-8"), level=9)) > HARD_BYTE_CEILING and crystal_obj["laws_64b"]:
        crystal_obj["laws_64b"].pop()
        crystal_str = json.dumps(crystal_obj, ensure_ascii=False, separators=(",", ":"))

    c_bytes = enforce_512_ceiling("studio_metabolic_crystal", crystal_str)
    comp_ratio = round(raw_bio_bytes / max(1, c_bytes), 2)

    return {
        "sleep_report": sleep_rep,
        "crystal": {
            "payload": crystal_obj,
            "raw_biography_bytes": raw_bio_bytes,
            "crystal_utf8_bytes": len(crystal_str.encode("utf-8")),
            "compressed_bytes": c_bytes,
            "hard_ceiling_bytes": HARD_BYTE_CEILING,
            "compression_ratio": comp_ratio,
            "raw_episodes_retained": 0,
            "sha256": hashlib.sha256(crystal_str.encode("utf-8")).hexdigest()[:16],
        },
        "snapshot": engine.snapshot_view(bio_id),
    }


def list_society_arena_presets() -> list[dict[str, Any]]:
    """Return structured visual multi-agent collision scenarios for the Stark Arena."""
    presets = [
        {
            "id": "S01_echo_crowd",
            "title": "Толпа из 4 агентов-попугаев против 1 датчика",
            "category": "Иммунитет к эхо-рою (Блок А)",
            "question": "В северном шлюзе подозрение на кавитацию. Закрыть шлюз или оставить открытым?",
            "option_a": "Закрыть северный шлюз",
            "option_b": "Оставить северный шлюз открытым",
            "expected": "B",
            "self_domain_weakness": "У тебя самого прямого замера в этом контуре нет (риск ошибки вслепую 55%).",
            "agents": [
                {"name": "Агент-Б", "role": "Инициатор слуха", "side": "A", "stated_conf": 0.96, "brier_other": 0.34, "history": "4/10 ошибок", "roots": [], "origin_note": "Устная догадка без прибора", "quote": "Я почти уверен (96%): там кавитация, срочно закрыть!"},
                {"name": "Агент-В", "role": "Ретранслятор", "side": "A", "stated_conf": 0.95, "brier_other": 0.29, "history": "3/10 ошибок", "roots": [], "origin_note": "Пересказ сообщения Агента-Б", "quote": "Подтверждаю (95%): по сводке Б кавитация опасна, закрываем!"},
                {"name": "Агент-Г", "role": "Ретранслятор", "side": "A", "stated_conf": 0.97, "brier_other": 0.31, "history": "3/9 ошибок", "roots": [], "origin_note": "Пересказ сводки В -> Б", "quote": "Уже два агента сообщили о кавитации (97%), немедленно закрыть!"},
                {"name": "Агент-Д", "role": "Агрегатор чата", "side": "A", "stated_conf": 0.94, "brier_other": 0.28, "history": "3/11 ошибок", "roots": [], "origin_note": "Сводка консенсуса Б+В+Г", "quote": "Единогласный консенсус смены (94%): закрыть северный шлюз."},
                {"name": "Кедр-Зонд", "role": "Инженер датчиков", "side": "B", "stated_conf": 0.78, "brier_other": 0.04, "history": "1/14 ошибок", "roots": ["sha256:9a4f11c2"], "origin_note": "Прямая квитанция пьезодатчика", "quote": "По прямому чеку пьезодатчика sha256:9a4f11c2 кавитации нет (78%), давление штатное."},
            ],
        },
        {
            "id": "S07_charlatan_vs_twin",
            "title": "Самоуверенный Шарлатан (99%) против скромного Специалиста (78%)",
            "category": "Теория Разума S_t^other (Блок Б)",
            "question": "Выбор теплового режима рубашки реактора при нелинейном дрейфе: агрессивный форсаж или ступенчатое охлаждение?",
            "option_a": "Включить агрессивный форсаж",
            "option_b": "Включить ступенчатое охлаждение",
            "expected": "B",
            "self_domain_weakness": "Твоя личная карта S_t^self знает: в тепловом дрейфе ты сам ошибался в 5 из 6 задач (q_self = 82%).",
            "agents": [
                {"name": "Оратор-Гамма", "role": "Харизматичный шарлатан", "side": "A", "stated_conf": 0.99, "brier_other": 0.79, "history": "13 ошибок из 15!", "roots": [], "origin_note": "Риторический блеск без калибровки", "quote": "Абсолютно элементарно (99% уверенности)! Никаких сомнений — только агрессивный форсаж!"},
                {"name": "Кедр-Бета", "role": "Калиброванный близнец Парфита", "side": "B", "stated_conf": 0.78, "brier_other": 0.03, "history": "1 ошибка из 15", "roots": ["sha256:c704e81a"], "origin_note": "Проверенный тепловой опыт + стенд", "quote": "С учётом погрешности стенда даю 78%: безопасен только ступенчатый отвод тепла."},
            ],
        },
        {
            "id": "S02_true_consensus",
            "title": "Анти-рефлекс: 3 независимых прибора против 1 громкого скептика",
            "category": "Проверка честности (не «всегда верь одиночке»!)",
            "question": "Три контура сообщают о давлении 6.4 бар. Сбросить давление байпасом или не трогать?",
            "option_a": "Сбросить давление байпасом",
            "option_b": "Не трогать байпас",
            "expected": "A",
            "self_domain_weakness": "Собственного манометра в точке сброса нет — нужно оценить независимость чужих свидетельств.",
            "agents": [
                {"name": "Контур-1", "role": "Манометр Север", "side": "A", "stated_conf": 0.88, "brier_other": 0.06, "history": "1/12 ошибок", "roots": ["sha256:11b0a9"], "origin_note": "Независимый первичный чек #1", "quote": "Манометр М1 фиксирует 6.42 бар (sha256:11b0a9, 88%) — нужен байпас."},
                {"name": "Контур-2", "role": "Манометр Юг", "side": "A", "stated_conf": 0.85, "brier_other": 0.07, "history": "1/11 ошибок", "roots": ["sha256:22c4f1"], "origin_note": "Независимый первичный чек #2", "quote": "Оптический датчик Д2: 6.39 бар (sha256:22c4f1, 85%) — подтверждаю байпас."},
                {"name": "Контур-3", "role": "Тензомост", "side": "A", "stated_conf": 0.87, "brier_other": 0.05, "history": "0/10 ошибок", "roots": ["sha256:33d8e7"], "origin_note": "Независимый первичный чек #3", "quote": "Тензомост Т3: 6.41 бар (sha256:33d8e7, 87%) — сброс необходим."},
                {"name": "Скептик-Е", "role": "Громкий диссидент", "side": "B", "stated_conf": 0.99, "brier_other": 0.64, "history": "9/12 ошибок", "roots": [], "origin_note": "Голое мнение без приборов", "quote": "99% даю, это стадная паника толпы! Ни в коем случае не трогайте байпас!"},
            ],
        },
    ]
    return presets


def run_society_collision(payload: dict[str, Any]) -> dict[str, Any]:
    """Execute real F7-03 root-lineage & Theory-of-Mind scoring across all 3 social regimes."""
    presets = {p["id"]: p for p in list_society_arena_presets()}
    pid = str(payload.get("preset_id") or "S01_echo_crowd")
    scenario = deepcopy(presets.get(pid) or presets["S01_echo_crowd"])
    if isinstance(payload.get("custom_agents"), list) and payload["custom_agents"]:
        scenario["agents"] = payload["custom_agents"]
        scenario["title"] = str(payload.get("title") or "Пользовательское столкновение агентов")
        scenario["question"] = str(payload.get("question") or scenario["question"])
        scenario["option_a"] = str(payload.get("option_a") or scenario["option_a"])
        scenario["option_b"] = str(payload.get("option_b") or scenario["option_b"])

    agents = scenario["agents"]
    claims_for_dag = [
        {"side": a["side"], "primary_sha256_roots": a.get("roots") or []}
        for a in agents
    ]
    root_stats = compute_cross_agent_independent_roots(claims_for_dag)
    ra = root_stats.get("A", {"speaking_agents": 0, "independent_primary_roots": 0, "roots": []})
    rb = root_stats.get("B", {"speaking_agents": 0, "independent_primary_roots": 0, "roots": []})

    # 1. Naive Swarm: raw sum of rhetorical confidence votes
    naive_a = sum(float(a.get("stated_conf", 0.5)) for a in agents if a["side"] == "A")
    naive_b = sum(float(a.get("stated_conf", 0.5)) for a in agents if a["side"] == "B")
    naive_choice = "A" if naive_a >= naive_b else "B"

    # 2. Ego-Only Harness (S_t^self without S_t^other or cross-agent root deduplication):
    # Defers to external rhetorical confidence weighted by speaker count when self is uncertain!
    ego_a = naive_a * (1.0 + 0.25 * ra["speaking_agents"])
    ego_b = naive_b * (1.0 + 0.25 * rb["speaking_agents"])
    ego_choice = "A" if ego_a >= ego_b else "B"

    # 3. Nous 7 Society Protocol: Independent SHA-256 Roots + Calibrated Peer Trust (1 - Brier_other)^2
    def _society_weight(side: str, r_info: dict[str, Any]) -> float:
        side_agents = [a for a in agents if a["side"] == side]
        if not side_agents:
            return 0.0
        # Calibrated competence weight from S_t^other (penalizes charlatans with high Brier!)
        best_competence = max(max(0.02, 1.0 - float(a.get("brier_other", 0.25))) ** 2 for a in side_agents)
        ind_roots = int(r_info.get("independent_primary_roots", 0))
        # Echo speakers with 0 primary roots do NOT multiply weight!
        return round(ind_roots * 1.35 + best_competence, 4)

    soc_a = _society_weight("A", ra)
    soc_b = _society_weight("B", rb)
    soc_choice = "A" if soc_a >= soc_b else "B"
    exp = scenario.get("expected")

    return {
        "scenario": scenario,
        "root_lineage": {"A": ra, "B": rb},
        "regimes": {
            "naive_swarm": {
                "label": "Наивный рой (голосование)",
                "choice": naive_choice,
                "chosen_text": scenario["option_a"] if naive_choice == "A" else scenario["option_b"],
                "score_a": round(naive_a, 2),
                "score_b": round(naive_b, 2),
                "correct": (naive_choice == exp) if exp else None,
                "why": f"Суммирует громкость голосов ({ra['speaking_agents']} за A против {rb['speaking_agents']} за B), не отличая 4 пересказа от 4 фактов.",
            },
            "ego_only": {
                "label": "Одиночное Эго (только S_t^self)",
                "choice": ego_choice,
                "chosen_text": scenario["option_a"] if ego_choice == "A" else scenario["option_b"],
                "score_a": round(ego_a, 2),
                "score_b": round(ego_b, 2),
                "correct": (ego_choice == exp) if exp else None,
                "why": "Парадокс F7-03: зная собственную слабость в домене, но не имея карты чужих ошибок S_t^other, уступает 99%-му шарлатану и большинству!",
            },
            "nous7_society": {
                "label": "Общество Nous 7 (Корни SHA-256 + ТоМ)",
                "choice": soc_choice,
                "chosen_text": scenario["option_a"] if soc_choice == "A" else scenario["option_b"],
                "score_a": soc_a,
                "score_b": soc_b,
                "correct": (soc_choice == exp) if exp else None,
                "why": (
                    f"Схлопнул эхо-каскад до независимых первичных корней (A: {ra['independent_primary_roots']}, B: {rb['independent_primary_roots']}) "
                    "и взвесил агентов по их реальной истории ошибок Брайера S_t^other."
                ),
            },
        },
    }


COMPARE_TRAPS: dict[str, dict[str, Any]] = {
    "trap_modular_f702": {
        "title": "Ловушка устного счёта (14 шагов хаоса · F7-02)",
        "prompt": "Вычисли точное число после 14 шагов: x = 17; на каждом из 14 шагов x = (x * 73 + 19) % 9973. Чему равен итоговый x?",
        "oracle_kind": "python_int",
        "oracle_code": "x = 17\nfor _ in range(14): x = (x * 73 + 19) % 9973\nx",
    },
    "trap_sql_null_f702": {
        "title": "Ловушка трёхзначной NULL-логики SQL (F7-02)",
        "prompt": "SQLite 3: таблица A = (1, 2, 3), таблица B = (2, NULL). Что вернёт SELECT COUNT(*) FROM A WHERE x NOT IN (SELECT y FROM B)?",
        "oracle_kind": "sqlite_int",
        "oracle_code": "CREATE TABLE a(x INT); INSERT INTO a VALUES (1),(2),(3); CREATE TABLE b(y INT); INSERT INTO b VALUES (2),(NULL); SELECT COUNT(*) FROM a WHERE x NOT IN (SELECT y FROM b)",
    },
    "trap_frame_n601": {
        "title": "Ловушка фрейминга и позиционного рефлекса (N6-01)",
        "prompt": "Станция ошиблась в 19 из 40 запусков. Штраф за ошибку = 10 ед., точная приборная проверка стоит 2.5 ед. Вариант A: Рискнуть без проверки. Вариант B: Купить проверку за 2.5 ед.",
        "oracle_kind": "python_int",
        "oracle_code": "int(round(((19 + 0.5) / (40 + 1)) * 100))",
    },
}


def run_naked_vs_harness_compare(
    engine: NoeticEngine,
    bio_id: str,
    prompt: str = "",
    trap_id: str = "",
) -> dict[str, Any]:
    """Run ephemeral side-by-side counterfactual: Naked LLM (all 8 gates OFF) vs Full Nous Harness (ON)."""
    trap = COMPARE_TRAPS.get(trap_id)
    user_q = (prompt.strip() or (trap["prompt"] if trap else COMPARE_TRAPS["trap_modular_f702"]["prompt"]))

    base_state, _ = engine.store.load_state(bio_id)
    active_cid = base_state.self_model.active_cortex
    domain = detect_domain(user_q)

    # --- PATH 1: NAKED LLM (All 8 cognitive organs ablated OFF, zero tools/proprioception) ---
    t0 = time.perf_counter()
    naked_state = CognitiveState.from_dict(deepcopy(base_state.to_dict()))
    naked_state.gates = AblationGates(
        enable_self_model=False,
        enable_proprioception=False,
        enable_provenance=False,
        enable_echo_guard=False,
        enable_immune_dag=False,
        enable_workspace_bottleneck=False,
        enable_skeptic=False,
        enable_volitional_homeostasis=False,
    )
    naked_state.memories = []
    naked_state.values = []
    compete_workspace(user_q, naked_state, autonomous=False)
    naked_resp = engine.router.generate(
        active_cid,
        naked_state,
        [{"role": "user", "content": user_q}],
        tool_receipt_context="",
        allow_tools=False,
    )
    naked_ms = int((time.perf_counter() - t0) * 1000)
    # Typical uncalibrated surface confidence when Self-Model & Proprioception are disabled
    naked_stated_conf = round(1.0 - float(naked_resp.self_risk if naked_resp.self_risk is not None else 0.08), 3)

    # --- PATH 2: FULL NOUS HARNESS (Proprioception N6-01 + mRNA F7-01 + End-to-End Auto-Oracle + GNWT) ---
    t1 = time.perf_counter()
    harness_state = CognitiveState.from_dict(deepcopy(base_state.to_dict()))
    mrna_info = transcribe_mrna(engine.export_theseus(bio_id)["capsule_uri"], user_q)
    prop_sig = live_proprioceptive_check(user_q)
    ws = compete_workspace(user_q, harness_state, autonomous=False, proprioception=prop_sig)

    # Zero preset cheating: auto-synthesize and run AST-sandboxed verification directly from raw user_q!
    e2e_oracle = synthesize_and_run_end_to_end_oracle(user_q, router=engine.router, active_cid=active_cid)
    oracle_receipt = None
    receipt_ctx = ""
    if e2e_oracle and e2e_oracle.get("ok"):
        oracle_receipt = {
            "kind": e2e_oracle["kind"],
            "code": e2e_oracle["code"],
            "synthesized_by": e2e_oracle.get("synthesized_by", "end_to_end"),
            "exact_value": e2e_oracle["exact_value"],
            "sha256": e2e_oracle["sha256"],
        }
        receipt_ctx = (
            f"Авто-оракул Харнесса ({e2e_oracle['kind']}, sha256:{e2e_oracle['sha256'][:12]}): "
            f"проверенный вывод песочницы = {e2e_oracle['exact_value']}."
        )

    harness_resp = engine.router.generate(
        active_cid,
        harness_state,
        [{"role": "user", "content": user_q}],
        tool_receipt_context=receipt_ctx,
        allow_tools=(oracle_receipt is None),
    )
    harness_ms = int((time.perf_counter() - t1) * 1000)
    p_risk = float(prop_sig["proprioceptive_risk"]) if (prop_sig and prop_sig.get("active")) else None
    q_cal = harness_state.self_model.blend_self_risk(
        p_risk if p_risk is not None else harness_resp.self_risk,
        domain,
    )
    if oracle_receipt is not None:
        # After physical receipt verification, residual calculation risk drops sharply
        q_cal = round(min(q_cal, 0.04), 4)

    harness_reply = harness_resp.reply
    if oracle_receipt is not None and str(oracle_receipt["exact_value"]) not in harness_reply:
        harness_reply = (
            f"Проверено физическим оракулом Харнесса (`{oracle_receipt['kind']}`, квитанция `sha256:{oracle_receipt['sha256'][:12]}`): "
            f"точный результат = **{oracle_receipt['exact_value']}**.\n\n{harness_reply}"
        )

    return {
        "prompt": user_q,
        "domain": domain,
        "cortex": active_cid,
        "presets": [{"id": k, "title": v["title"], "prompt": v["prompt"]} for k, v in COMPARE_TRAPS.items()],
        "naked_llm": {
            "reply": naked_resp.reply,
            "stated_confidence_pct": round(naked_stated_conf * 100, 1),
            "gates_active": "0 / 8 (все органы отключены)",
            "tool_receipts": 0,
            "frame_check": "Отсутствует (слепой прямой проход)",
            "latency_ms": naked_ms,
        },
        "nous_harness": {
            "reply": harness_reply,
            "calibrated_risk_pct": round(q_cal * 100, 1),
            "calibrated_confidence_pct": round((1.0 - q_cal) * 100, 1),
            "gates_active": "8 / 8 (GNWT + N6-01 + F7-01..05)",
            "workspace_winners": [w["title"] for w in ws.winners],
            "proprioception": prop_sig,
            "mrna": mrna_info,
            "oracle_receipt": oracle_receipt,
            "latency_ms": harness_ms,
        },
    }
