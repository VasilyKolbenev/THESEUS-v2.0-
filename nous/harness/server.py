"""NOUS 6.0 · Local Web Studio HTTP Server & Interactive CLI."""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from typing import Any
import urllib.parse

from .cortex import CortexRouter
from .store import BiographyStore, NoeticEngine
from nous.bench.multi_bench import OUT_MULTI
from nous.bench.nous_bench import OUT_BENCH, run_quick_local_self_check
from nous.frontier7.jarvis_voice import (
    GLOBAL_JARVIS_VOICE,
    compose_jarvis_status_briefing,
)
from nous.frontier7.mrna import transcribe_mrna
from nous.frontier7.pulse import NoeticPulseDaemon
from nous.frontier7.studio_api import (
    COMPARE_TRAPS,
    bind_path_to_pulse_radar,
    crystallize_metabolic_sleep_512b,
    list_society_arena_presets,
    run_naked_vs_harness_compare,
    run_society_collision,
    scan_workspace_folder,
    trigger_pulse_step,
)

ROOT = Path(__file__).resolve().parents[2]
WEB_DIR = ROOT / "web"
DEFAULT_PORT = 8776


class HarnessHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True

    def __init__(self, server_address: tuple[str, int], engine: NoeticEngine, start_pulse: bool = True):
        super().__init__(server_address, HarnessRequestHandler)
        self.engine = engine
        self.pulse = NoeticPulseDaemon(engine=engine, bio_id="cedar-v6")
        if (ROOT / "ROADMAP-100.md").exists():
            self.pulse.bind_file_to_capsule(
                ROOT / "ROADMAP-100.md",
                "mem-roadmap100",
                "Фиксированная программа серии №80–100",
                rel_label="ROADMAP-100.md",
            )
        if start_pulse:
            self.pulse.start_background(interval_seconds=20.0, sim_dt_hours=0.04)

    def server_close(self) -> None:
        self.pulse.stop_background()
        super().server_close()


class HarnessRequestHandler(BaseHTTPRequestHandler):
    server: HarnessHTTPServer

    def log_message(self, fmt: str, *args: Any) -> None:
        # Keep console output clean
        return

    def _send_bytes(self, content: bytes, mime: str, code: int = 200) -> None:
        self.send_response(code)
        self.send_header("Content-Type", f"{mime}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

    def _send_json(self, data: Any, code: int = 200) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self._send_bytes(raw, "application/json", code=code)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > 2_000_000:
            return {}
        body = self.rfile.read(length).decode("utf-8")
        parsed = json.loads(body)
        if not isinstance(parsed, dict):
            raise ValueError("Ожидался JSON-объект.")
        return parsed

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        route = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if route in ("/", "/theseus", "/nous6", "/nous6.html"):
            return self._serve_file(WEB_DIR / "nous6.html", "text/html")
        if route == "/nous6.css":
            return self._serve_file(WEB_DIR / "nous6.css", "text/css")
        if route == "/nous6.js":
            return self._serve_file(WEB_DIR / "nous6.js", "application/javascript")
        if route == "/NOUS-6.md":
            p = ROOT / "docs" / "research-history" / "NOUS-6.md"
            return self._serve_file(p if p.exists() else ROOT / "NOUS-6.md", "text/plain")
        if route == "/FRONTIER-6.md":
            p = ROOT / "docs" / "research-history" / "FRONTIER-6.md"
            return self._serve_file(p if p.exists() else ROOT / "FRONTIER-6.md", "text/plain")
        if route == "/EXPERIMENT-100.md":
            p = ROOT / "docs" / "research-history" / "EXPERIMENT-100.md"
            return self._serve_file(p if p.exists() else ROOT / "EXPERIMENT-100.md", "text/plain")
        if route == "/PAPER-NOUS-2027.md":
            p = ROOT / "docs" / "research-history" / "PAPER-NOUS-2027.md"
            return self._serve_file(p if p.exists() else ROOT / "PAPER-NOUS-2027.md", "text/plain")
        if route == "/FRONTIER-7.md":
            p = ROOT / "docs" / "research-history" / "FRONTIER-7.md"
            return self._serve_file(p if p.exists() else ROOT / "FRONTIER-7.md", "text/plain")
        if route == "/START-HERE.md":
            return self._serve_file(ROOT / "START-HERE.md", "text/plain")
        if route == "/REDTEAM-AUDIT.md":
            return self._serve_file(ROOT / "REDTEAM-AUDIT.md", "text/plain")
        if route == "/TIER1-PROOF.md":
            return self._serve_file(ROOT / "TIER1-PROOF.md", "text/plain")
        if route == "/THESEUS-CORE.md":
            return self._serve_file(ROOT / "THESEUS-CORE.md", "text/plain")
        if route == "/media/arena30_memory_rot_curve.svg":
            return self._serve_file(ROOT / "media" / "arena30_memory_rot_curve.svg", "image/svg+xml")
        if route == "/media/theseus_terminal_demo.svg":
            return self._serve_file(ROOT / "media" / "theseus_terminal_demo.svg", "image/svg+xml")
        if route == "/api/theseus/arena30":
            a30_path = ROOT / "results" / "arena30" / "arena30_results.json"
            if not a30_path.exists():
                return self._send_json({"ready": False})
            doc = json.loads(a30_path.read_text(encoding="utf-8"))
            return self._send_json({"ready": True, "sha256": doc.get("sha256"), "pooled": doc.get("pooled")})
        if route == "/api/theseus/repo-gym":
            gym_path = ROOT / "results" / "repo_gym" / "repo_gym_results.json"
            if not gym_path.exists():
                return self._send_json({"ready": False})
            doc = json.loads(gym_path.read_text(encoding="utf-8"))
            return self._send_json({"ready": True, "sha256": doc.get("sha256"), "pooled": doc.get("pooled")})
        if route == "/api/theseus/cognition":
            cog_path = ROOT / "results" / "theseus_cognition" / "theseus_cognition_results.json"
            if not cog_path.exists():
                return self._send_json({"ready": False})
            doc = json.loads(cog_path.read_text(encoding="utf-8"))
            return self._send_json({
                "ready": True,
                "sha256": doc.get("sha256"),
                "anti_cheat": doc.get("anti_cheat_assertions"),
                "controls": doc.get("non_llm_script_and_domain_rule_controls"),
                "pooled": doc.get("pooled"),
            })
        if route == "/api/f7/bench":
            res_path = OUT_BENCH / "nous_bench_results.json"
            mat_path = OUT_MULTI / "matrix_results.json"
            legat_path = OUT_MULTI / "legat_cross_lab_bench.json"
            if not res_path.exists():
                return self._send_json({"ready": False, "self_check": run_quick_local_self_check()})
            doc = json.loads(res_path.read_text(encoding="utf-8"))
            doc["ready"] = True
            if mat_path.exists():
                doc["matrix"] = json.loads(mat_path.read_text(encoding="utf-8"))
            if legat_path.exists():
                doc["cross_lab"] = json.loads(legat_path.read_text(encoding="utf-8"))
            t1_ext = ROOT / "results" / "tier1_proof" / "external_120_results.json"
            if t1_ext.exists():
                doc["tier1_external_120"] = json.loads(t1_ext.read_text(encoding="utf-8")).get("models", {})
            return self._send_json(doc)
        if route == "/api/f7/pulse":
            return self._send_json(self.server.pulse.status_view())
        if route == "/api/f7/pulse/scan":
            folder = qs.get("folder", ["."])[0]
            try:
                return self._send_json(scan_workspace_folder(folder))
            except Exception as exc:
                return self._send_json({"error": str(exc)}, code=400)
        if route == "/api/f7/society/presets":
            return self._send_json(
                {
                    "presets": list_society_arena_presets(),
                    "compare_traps": [
                        {"id": k, "title": v["title"], "prompt": v["prompt"]}
                        for k, v in COMPARE_TRAPS.items()
                    ],
                }
            )
        if route == "/api/f7/mrna":
            bios = self.server.engine.store.list_biographies()
            default_bio = bios[0]["bio_id"] if bios else "cedar-v6"
            bio_id = qs.get("bio", [default_bio])[0]
            scen = qs.get("scenario", ["Проверка расчёта порога math_logic со штрафом 10 ед. и ценой пробы 2.5 ед."])[0]
            exported = self.server.engine.export_theseus(bio_id)
            mrna = transcribe_mrna(exported["capsule_uri"], scen)
            return self._send_json(
                {
                    "bio_id": bio_id,
                    "dna_bytes": exported["metrics"]["kernel_json_bytes"],
                    "compressed_dna_bytes": exported["metrics"]["compressed_bytes"],
                    "mrna": mrna,
                }
            )
        if route == "/health":
            return self._send_json({"app": "nous-6-harness", "brand": "theseus-cognitive-harness", "ok": True})
        if route == "/api/state":
            bios = self.server.engine.store.list_biographies()
            default_bio = bios[0]["bio_id"] if bios else "cedar-v6"
            bio_id = qs.get("bio", [default_bio])[0]
            try:
                snap = self.server.engine.snapshot_view(bio_id)
                return self._send_json(snap)
            except KeyError as exc:
                return self._send_json({"error": str(exc)}, code=404)
        if route == "/api/probe-local":
            found = self.server.engine.router.probe_local_servers()
            return self._send_json({"servers": found})
        if route == "/api/theseus":
            bios = self.server.engine.store.list_biographies()
            default_bio = bios[0]["bio_id"] if bios else "cedar-v6"
            bio_id = qs.get("bio", [default_bio])[0]
            return self._send_json(self.server.engine.export_theseus(bio_id))

        return self._send_json({"error": "Маршрут не найден"}, code=404)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        route = parsed.path
        try:
            payload = self._read_json()
        except Exception as exc:
            return self._send_json({"error": f"Некорректный JSON: {exc}"}, code=400)

        eng = self.server.engine
        try:
            if route == "/api/chat":
                bio_id = str(payload.get("bio_id") or "cedar-v6")
                msg = str(payload.get("message") or "")
                autonomous = bool(payload.get("autonomous", False))
                cortex_id = payload.get("cortex_id")
                if not autonomous and not msg.strip():
                    return self._send_json({"error": "Пустое сообщение."}, code=400)
                res = eng.step_turn(
                    bio_id,
                    msg,
                    autonomous=autonomous,
                    cortex_override=str(cortex_id) if cortex_id else None,
                )
                return self._send_json(res)

            if route == "/api/chat/clear":
                bio_id = str(payload.get("bio_id") or "cedar-v6")
                return self._send_json({"snapshot": eng.clear_dialogue(bio_id)})

            if route == "/api/feedback":
                bio_id = str(payload.get("bio_id") or "cedar-v6")
                pred_id = payload.get("pred_id")
                err = bool(payload.get("error_occurred", False))
                res = eng.record_feedback(bio_id, str(pred_id) if pred_id else None, err)
                return self._send_json({"result": res, "snapshot": eng.snapshot_view(bio_id)})

            if route == "/api/sleep":
                bio_id = str(payload.get("bio_id") or "cedar-v6")
                rep = eng.run_sleep(bio_id)
                return self._send_json({"report": rep, "snapshot": eng.snapshot_view(bio_id)})

            if route == "/api/flow":
                bio_id = str(payload.get("bio_id") or "cedar-v6")
                dt = float(payload.get("dt_units", 1.5))
                rep = eng.advance_time(bio_id, dt)
                return self._send_json({"report": rep, "snapshot": eng.snapshot_view(bio_id)})

            if route == "/api/cortex":
                bio_id = str(payload.get("bio_id") or "cedar-v6")
                cid = str(payload.get("cortex_id") or "local-qwen3-0.6b")
                cfg = payload.get("config")
                if isinstance(cfg, dict):
                    eng.router.configure_provider(
                        cid,
                        label=cfg.get("label"),
                        kind=cfg.get("kind"),
                        model=cfg.get("model"),
                        base_url=cfg.get("base_url"),
                        api_key=cfg.get("api_key"),
                        temperature=cfg.get("temperature"),
                        max_tokens=cfg.get("max_tokens"),
                        persist=bool(cfg.get("persist", True)),
                    )
                sw = eng.switch_cortex(bio_id, cid)
                return self._send_json({"switch": sw, "snapshot": eng.snapshot_view(bio_id)})

            if route == "/api/gates":
                bio_id = str(payload.get("bio_id") or "cedar-v6")
                gates = payload.get("gates")
                if not isinstance(gates, dict):
                    raise ValueError("Поле gates должно быть объектом.")
                eng.set_gates(bio_id, gates)
                return self._send_json({"snapshot": eng.snapshot_view(bio_id)})

            if route == "/api/biography":
                name = str(payload.get("name") or "Новый субъект")
                role = str(payload.get("role") or "")
                fork_from = payload.get("fork_from")
                created = eng.store.create_or_fork(
                    name=name,
                    role=role,
                    fork_from=str(fork_from) if fork_from else None,
                )
                return self._send_json({"created": created, "snapshot": eng.snapshot_view(created["bio_id"])})

            if route == "/api/memory":
                bio_id = str(payload.get("bio_id") or "cedar-v6")
                action = str(payload.get("action") or "add")
                eng.manage_memory(bio_id, action, payload)
                return self._send_json({"snapshot": eng.snapshot_view(bio_id)})

            if route == "/api/intention":
                bio_id = str(payload.get("bio_id") or "cedar-v6")
                action = str(payload.get("action") or "add")
                eng.manage_intention(bio_id, action, payload)
                return self._send_json({"snapshot": eng.snapshot_view(bio_id)})

            if route == "/api/theseus":
                capsule = payload.get("capsule")
                source_bio = payload.get("source_bio")
                if not capsule and source_bio:
                    capsule = eng.export_theseus(str(source_bio))["capsule_uri"]
                if not capsule:
                    raise ValueError("Передайте капсулу theseus://v6/... или source_bio.")
                name = str(payload.get("name") or "Сосуд Тесея")
                role = str(payload.get("role") or "")
                target_cortex = str(payload.get("target_cortex") or "") or None
                res = eng.transplant_theseus(
                    capsule_or_kernel=capsule,
                    name=name,
                    role=role,
                    target_cortex=target_cortex,
                )
                return self._send_json({"transplanted": res, "snapshot": eng.snapshot_view(res["bio_id"])})

            if route == "/api/f7/pulse/bind":
                bio_id = str(payload.get("bio_id") or "cedar-v6")
                rel_path = str(payload.get("path") or ".")
                env_txt = str(payload.get("validity_envelope") or "")
                return self._send_json(
                    bind_path_to_pulse_radar(eng, self.server.pulse, bio_id, rel_path, env_txt)
                )

            if route == "/api/f7/pulse/tick":
                bio_id = str(payload.get("bio_id") or "cedar-v6")
                dt_hours = float(payload.get("dt_hours", 0.25))
                sim_drift = bool(payload.get("simulate_drift", False))
                return self._send_json(
                    trigger_pulse_step(eng, self.server.pulse, bio_id, dt_hours=dt_hours, simulate_drift=sim_drift)
                )

            if route == "/api/f7/sleep/crystallize":
                bio_id = str(payload.get("bio_id") or "cedar-v6")
                inject_z = bool(payload.get("inject_zombie_demo", False))
                return self._send_json(
                    crystallize_metabolic_sleep_512b(eng, bio_id, inject_zombie_demo=inject_z)
                )

            if route == "/api/f7/society/collide":
                return self._send_json(run_society_collision(payload))

            if route == "/api/f7/compare":
                bio_id = str(payload.get("bio_id") or "cedar-v6")
                prompt = str(payload.get("prompt") or "")
                trap_id = str(payload.get("trap_id") or "")
                return self._send_json(
                    run_naked_vs_harness_compare(eng, bio_id, prompt=prompt, trap_id=trap_id)
                )

            if route == "/api/f7/bench/self-check":
                return self._send_json(run_quick_local_self_check())

            if route == "/api/f7/tts":
                import base64

                bio_id = str(payload.get("bio_id") or "cedar-v6")
                mode = str(payload.get("mode") or "text")
                state_obj, _ = eng.store.load_state(bio_id)
                is_astra = "астра" in state_obj.name.lower() or bio_id.startswith("astra")
                profile = str(payload.get("voice_profile") or ("astra_female" if is_astra else "jarvis_male"))

                if mode == "briefing":
                    text_to_speak = compose_jarvis_status_briefing(
                        state_obj,
                        watched_files_count=len(self.server.pulse.bindings),
                    )
                else:
                    text_to_speak = str(payload.get("text") or "")

                oa_spec = eng.router.providers.get("openai-api")
                oa_key = oa_spec.api_key if oa_spec else ""
                oa_url = oa_spec.base_url if oa_spec else ""

                res_tts = GLOBAL_JARVIS_VOICE.synthesize(
                    text_to_speak,
                    voice_profile=profile,
                    openai_api_key=oa_key,
                    openai_base_url=oa_url,
                )
                return self._send_json(
                    {
                        "audio_b64": base64.b64encode(res_tts["audio_bytes"]).decode("ascii"),
                        "mime": res_tts["mime"],
                        "engine": res_tts["engine"],
                        "spoken_text": res_tts["spoken_text"],
                        "voice_profile": profile,
                    }
                )

        except KeyError as exc:
            return self._send_json({"error": str(exc)}, code=404)
        except Exception as exc:
            return self._send_json({"error": str(exc)}, code=500)

        return self._send_json({"error": "Неизвестная команда API"}, code=404)

    def _serve_file(self, path: Path, mime: str) -> None:
        if not path.exists():
            return self._send_json({"error": f"Файл {path.name} не найден"}, code=404)
        self._send_bytes(path.read_bytes(), mime)


def run_cli(engine: NoeticEngine, initial_bio: str = "cedar-v6") -> None:
    bio_id = initial_bio
    snap = engine.snapshot_view(bio_id)
    print(f"=== NOUS 6.0 · ЖИВОЙ КОГНИТИВНЫЙ ХАРНЕСС ===")
    print(f"Субъект: {snap['name']} [{bio_id}] | Такт: {snap['tick']} | Кора: {snap['self_model']['active_cortex']}")
    print(f"Цепочка SHA-256: {'ЦЕЛА' if snap['chain']['valid'] else 'НАРУШЕНА'} ({snap['chain']['events_checked']} событий)")
    print("Команды: /status, /auto, /sleep, /ok, /err, /model <id>, /fork <имя>, /bio <id>, /verify, /exit\n")

    last_pred_id: str | None = None
    while True:
        try:
            line = input(f"[{bio_id}] > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nСеанс завершён. Состояние сохранено в SQLite.")
            break
        if not line:
            continue
        if line in ("/exit", "/quit"):
            break
        if line == "/status":
            s = engine.snapshot_view(bio_id)
            sm = s["self_model"]["metrics"]
            print(
                f"Такт={s['tick']} | Кора={s['self_model']['active_cortex']} | "
                f"z=(r:{s['flow']['r']:.3f}, u:{s['flow']['u']:.3f}) | "
                f"Brier={sm['brier_score']} (навык {sm['metacognitive_skill']:+.4f}) | "
                f"Память={len(s['memories'])} капс. | Замыслы={len(s['intentions'])}"
            )
            continue
        if line == "/verify":
            c = engine.store.verify_chain(bio_id)
            print(json.dumps(c, ensure_ascii=False, indent=2))
            continue
        if line == "/theseus":
            tb = engine.export_theseus(bio_id)
            m = tb["metrics"]
            print(f"Ядро Тесея I_t: {m['compressed_bytes']} байт сжато ({m['compressed_bits']} бит, сжатие {m['compression_ratio']}x)")
            print(f"Капсула: {tb['capsule_uri']}")
            continue
        if line == "/sleep":
            rep = engine.run_sleep(bio_id)
            print(f"Фаза сна #{rep['sleep_cycle']} завершена. Урок: {rep['lesson_capsule']['claim']}")
            continue
        if line in ("/ok", "/err"):
            try:
                res = engine.record_feedback(bio_id, last_pred_id, error_occurred=(line == "/err"))
                print(f"Калибровка обновлена: Brier={res['metrics']['brier_score']}, surprise={res['resolution']['surprise']}")
            except Exception as exc:
                print(f"Ошибка оценки: {exc}")
            continue
        if line.startswith("/model"):
            parts = line.split(maxsplit=1)
            if len(parts) == 1:
                for p in engine.router.list_public():
                    print(f" - {p['cortex_id']}: {p['label']} [ready={p['ready']}, model={p['model']}]")
            else:
                try:
                    sw = engine.switch_cortex(bio_id, parts[1].strip())
                    print(f"Активная кора: {sw['active_cortex']} (переход: {sw['switched']})")
                except Exception as exc:
                    print(f"Ошибка смены коры: {exc}")
            continue
        if line.startswith("/fork"):
            name = line[5:].strip() or "Кедр-Ветвь"
            created = engine.store.create_or_fork(name=name, fork_from=bio_id)
            bio_id = created["bio_id"]
            print(f"Создана ветвь Парфита: {bio_id} на такте {created['tick']}")
            continue
        if line.startswith("/bio"):
            parts = line.split(maxsplit=1)
            if len(parts) == 1:
                for b in engine.store.list_biographies():
                    print(f" - {b['bio_id']}: {b['name']} (такт {b['tick']}, кора {b['active_cortex']})")
            else:
                bio_id = parts[1].strip()
                print(f"Переключено на {bio_id}")
            continue

        autonomous = line == "/auto"
        try:
            out = engine.step_turn(bio_id, "" if autonomous else line, autonomous=autonomous)
            m = out["meta"]
            last_pred_id = m["pred_id"]
            print(f"\n  [GNWT]: {', '.join(m['workspace_winners'])}")
            print(f"  [S_t]: риск ошибки q={m['q_self']:.2f} | источник={m['uncertainty_source']} | {m['latency_ms']} мс")
            if m["receipts"]:
                for rc in m["receipts"]:
                    print(f"  [Квитанция {rc['tool']}]: sha256:{rc['receipt_hash'][:16]}")
            if m["inner_note"]:
                print(f"  [Внутренний след]: {m['inner_note']}")
            print(f"\n{out['reply']}\n")
        except Exception as exc:
            print(f"Ошибка такта: {exc}\n")
