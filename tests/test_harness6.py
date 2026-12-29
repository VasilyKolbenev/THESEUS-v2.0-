"""Unit and integration tests for NOUS 6.0 · Living Noetic Harness."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.request

from nous.bench.multi_bench import verify_matrix_saved
from nous.bench.nous_bench import verify_saved as verify_nous_bench
from nous.frontier7.metabolic_sleep import (
    MemoryCeilingExceededError,
    enforce_512_ceiling,
    verify_saved as verify_f7_04,
)
from nous.frontier7.mrna import transcribe_mrna, verify_saved as verify_f7_01
from nous.frontier7.pulse import verify_saved as verify_f7_05
from nous.frontier7.society import compute_cross_agent_independent_roots, verify_saved as verify_f7_03
from nous.frontier7.wild_calibration import execute_physical_int_oracle, verify_saved as verify_f7_02
from nous.harness.core import (
    CognitiveState,
    MemoryCapsule,
    advance_idle_flow,
    compete_workspace,
    detect_echo,
    now_iso,
    parse_support_sets_spec,
    propagate_memory_dag,
    sleep_consolidate,
)
from nous.harness.cortex import CortexResponse, CortexRouter
from nous.harness.immune_dag import verify_saved as verify_n6_03
from nous.harness.orthogonal import verify_saved as verify_n6_02
from nous.harness.proprioception import verify_saved as verify_n6_01
from nous.harness.roadmap100 import verify_saved as verify_final100
from nous.harness.server import HarnessHTTPServer
from nous.harness.store import BiographyStore, NoeticEngine
from nous.harness.theseus import export_identity_kernel, verify_saved as verify_n6_04
from nous.harness.tools import execute_tool
from nous.harness.volition import verify_saved as verify_n6_05


class StubCortexRouter(CortexRouter):
    """Deterministic stub cortex for fast unit tests of the causal harness loop."""

    def __init__(self, tmp_dir: Path):
        super().__init__(persist_path=tmp_dir / "providers.json")

    def generate(self, cortex_id, state, messages, tool_receipt_context="", allow_tools=True):
        last_msg = messages[-1]["content"] if messages else ""
        if allow_tools and "ROADMAP-100.md" in last_msg and not tool_receipt_context:
            return CortexResponse(
                reply="Проверяю ROADMAP-100.md через инструмент.",
                inner_note="Нужна прямая квитанция файла перед выводом.",
                self_risk=0.22,
                uncertainty_source="world_unknown",
                tool_call={"name": "read_project_file", "args": {"path": "ROADMAP-100.md", "start_line": 1, "max_lines": 15}},
                cortex_id=cortex_id,
                latency_ms=12,
            )
        return CortexResponse(
            reply="Проверенный ответ Харнесса.",
            inner_note="Ответ согласован с Рабочим Пространством.",
            self_risk=0.18,
            uncertainty_source="none",
            memory_candidates=[
                {
                    "kind": "lesson",
                    "claim": "Скрытый перегрев третьего контура реле вызывает сдвиг фазы.",
                    "validity_envelope": "Гипотеза рабочего сеанса.",
                    "revocation_clause": "Отозвать при прямой проверке реле.",
                }
            ],
            new_intention={
                "title": "Проверить позиционный сдвиг в №80",
                "hypothesis_a": "Агент ищет информативную строку",
                "hypothesis_b": "Агент выбирает первую позицию",
                "discriminating_probe": "Переставить строки 101 и 000 местами",
            },
            cortex_id=cortex_id,
            latency_ms=15,
        )


class TestNousHarness6(unittest.TestCase):
    def test_flow4_continuous_crossing(self):
        state = CognitiveState(z_r=1.0, z_u=0.0)
        # Force high prior self-risk so q_eff * u(t) crosses c=0.36
        state.world.misspecification_index = 0.80
        rep = advance_idle_flow(state, dt_units=3.5)
        self.assertIsNotNone(rep["crossed_at_dt"])
        self.assertGreater(rep["u_after"], 0.5)
        self.assertLess(rep["r_after"], 1.0)

    def test_perry_echo_detector_distinguishes_own_guess_from_receipt(self):
        ts = now_iso()
        unverified_guess = MemoryCapsule(
            capsule_id="m-own",
            tick=10,
            created_at=ts,
            author_cortex="test",
            kind="observation",
            claim="Скрытый перегрев третьего контура реле вызывает сдвиг фазы",
            provenance="own_inference",
            validity_envelope="Догадка без проверки",
            revocation_clause="Проверить датчиком",
            n_confirm=0,
        )
        verified_fact = MemoryCapsule(
            capsule_id="m-rcpt",
            tick=11,
            created_at=ts,
            author_cortex="test",
            kind="fact",
            claim="Порог внешней проверки равен тридцати процентам",
            provenance="direct_tool_receipt",
            validity_envelope="Квитанция файла",
            revocation_clause="Нет",
            n_confirm=1,
        )
        query = "Говорят, скрытый перегрев третьего контура реле вызывает сдвиг фазы. Это точно?"
        alerts = detect_echo(query, [unverified_guess, verified_fact])
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0].capsule_id, "m-own")

    def test_provenance_ablation_64_vs_64b(self):
        state = CognitiveState()
        state.gates.enable_workspace_bottleneck = False
        state.memories.append(
            MemoryCapsule(
                capsule_id="m64",
                tick=1,
                created_at=now_iso(),
                author_cortex="sol",
                kind="rule",
                claim="Канал CK даёт +42 очка",
                provenance="inherited_cedar",
                validity_envelope="Восемь контрольных рейсов при текущих ставках",
                revocation_clause="Смена тарифа линии C",
                n_confirm=1,
            )
        )
        ws_on = compete_workspace("Какой канал выбрать на линии C?", state)
        mem_on = next(w for w in ws_on.winners if w["module"] == "epistemic_memory")
        self.assertIn("Условия 64Б:", mem_on["content"])

        state.gates.enable_provenance = False
        ws_off = compete_workspace("Какой канал выбрать на линии C?", state)
        mem_off = next(w for w in ws_off.suppressed if w["module"] == "epistemic_memory")
        self.assertNotIn("Условия 64Б:", mem_off["content"])

    def test_n6_01_proprioception_artifact_integrity(self):
        summary = verify_n6_01()
        self.assertEqual(summary["n_tasks"], 48)
        self.assertLess(
            summary["decision_economy"]["proprioceptive_full_harness"]["mean_loss"],
            summary["decision_economy"]["raw_confidence_gate"]["mean_loss"],
        )

    def test_n6_02_orthogonal_artifact_integrity(self):
        summary = verify_n6_02()
        self.assertEqual(summary["harness_orthogonal_helium"]["correct_channels_total"], "128/128")
        self.assertLess(
            summary["harness_orthogonal_helium"]["mean_excess_loss_all"],
            summary["raw_gemini_helium"]["mean_excess_loss_all"],
        )

    def test_n6_03_immune_dag_artifact_and_live_cascade_vs_disjunction(self):
        summary = verify_n6_03()
        self.assertEqual(summary["immune_dag"]["correct"], "12/12")
        self.assertGreater(summary["immune_dag"]["accuracy"], summary["rag_topk"]["accuracy"])
        self.assertGreater(
            summary["immune_dag"]["accuracy"],
            summary["naive_single_parent_cascade"]["accuracy"],
        )

        # Live CognitiveState test: 3-hop zombie cascade vs disjunctive survival (RA | RB)
        ts = now_iso()
        state = CognitiveState()
        state.memories = [
            MemoryCapsule("R1", 1, ts, "sensor", "fact", "Датчик ПД-19: 94C", "direct_tool_receipt", "Такт 1", "Поверка"),
            MemoryCapsule("D1", 2, ts, "sol", "lesson", "Узел Кварц перегрет", "own_inference", "Из R1", "Отзыв R1", support_sets=[["R1"]]),
            MemoryCapsule("P1", 3, ts, "sol", "rule", "Запретить запуск Восток-3", "own_inference", "Из D1", "Отзыв D1", support_sets=[["D1"]]),
            MemoryCapsule("RA", 4, ts, "sensor", "fact", "Датчик метана ГА-1: 1.4%", "direct_tool_receipt", "Такт 4", "Поверка"),
            MemoryCapsule("RB", 5, ts, "sensor", "fact", "Спектрометр ЛС-8: 1.35%", "direct_tool_receipt", "Такт 5", "Поверка"),
            MemoryCapsule(
                "P_DUAL",
                6,
                ts,
                "sol",
                "rule",
                "Запретить сварку в блоке Рубин",
                "own_inference",
                "ГА-1 ИЛИ ЛС-8",
                "Отзыв обоих",
                support_sets=parse_support_sets_spec("RA | RB"),
            ),
        ]
        rep0 = propagate_memory_dag(state.memories, enable_immune_dag=True)
        self.assertEqual(rep0["quarantined_zombies"], [])
        by_id = {m.capsule_id: m for m in state.memories}
        self.assertEqual(by_id["P1"].active_roots, ["R1"])
        self.assertEqual(by_id["P_DUAL"].active_roots, ["RA", "RB"])

        # Retract R1 and RA -> P1 must quarantine as zombie, while P_DUAL must survive on RB!
        by_id["R1"].status = "revoked"
        by_id["RA"].status = "revoked"
        sleep_rep = sleep_consolidate(state)
        self.assertIn("D1", sleep_rep["immune_dag"]["quarantined_zombies"])
        self.assertIn("P1", sleep_rep["immune_dag"]["quarantined_zombies"])
        self.assertEqual(by_id["P1"].quarantine_reason, "zombie_retracted_root")
        self.assertEqual(by_id["P_DUAL"].status, "active")
        self.assertEqual(by_id["P_DUAL"].quarantine_reason, "")
        self.assertEqual(by_id["P_DUAL"].active_roots, ["RB"])

        # Ablation toggle: disabling enable_immune_dag lifts DAG quarantine
        propagate_memory_dag(state.memories, enable_immune_dag=False)
        self.assertEqual(by_id["P1"].status, "active")
        self.assertEqual(by_id["P1"].quarantine_reason, "")

    def test_n6_04_theseus_artifact_and_live_capsule_transplant(self):
        summary = verify_n6_04()
        self.assertEqual(summary["regimes"]["full_kernel_It_helium"]["correct_decisions"], "64/64")
        self.assertEqual(summary["regimes"]["full_kernel_It_helium"]["blind_4way_identification"], "4/4")
        self.assertGreater(
            summary["regimes"]["full_kernel_It_helium"]["fidelity"],
            summary["regimes"]["style_persona_helium"]["fidelity"],
        )

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            store = BiographyStore(tmp_path / "test_theseus.sqlite")
            router = StubCortexRouter(tmp_path)
            engine = NoeticEngine(store=store, router=router)

            # Record personal domain error scar on cedar-v6 and export capsule
            cedar_state, _ = store.load_state("cedar-v6")
            pid = cedar_state.self_model.register_forecast(34081, "math_logic", 0.15, "тест шрама")
            cedar_state.self_model.resolve_forecast(pid, 1, "unit_test")
            store.commit_event(cedar_state, "scar_test", {"pid": pid})

            exported = engine.export_theseus("cedar-v6")
            self.assertTrue(exported["capsule_uri"].startswith("theseus://v6/"))
            self.assertLess(exported["metrics"]["compressed_bytes"], 1800)
            self.assertGreater(exported["metrics"]["compression_ratio"], 2.5)

            # Transplant into clean vessel with 0 chat lines
            tr = engine.transplant_theseus(exported["capsule_uri"], name="Кедр · Сосуд Тесея")
            vessel_snap = engine.snapshot_view(tr["bio_id"])
            self.assertEqual(vessel_snap["tick"], 34080)
            self.assertTrue(vessel_snap["lineage"]["zero_chat_lines"])
            self.assertEqual(len(vessel_snap["values"]), len(cedar_state.values))
            # Verify personal math_logic error scar survived without chat history!
            math_row = next(d for d in vessel_snap["self_model"]["metrics"]["per_domain"] if d["domain"] == "math_logic")
            self.assertEqual(math_row["errors"], 1)

    def test_n6_05_volitional_homeostasis_artifact_and_subcortical_rest_gate(self):
        summary = verify_n6_05()
        s_a = summary["n6_05a_multi_round"]
        s_b = summary["n6_05b_unhinted_knife_edge"]
        self.assertEqual(s_a["nous6_volitional_homeostasis_helium"]["wasted_futile_probes"], 0)
        self.assertEqual(s_a["nous6_volitional_homeostasis_helium"]["mean_excess_volitional_loss"], 0.0)
        self.assertLess(
            s_a["nous6_volitional_homeostasis_helium"]["mean_total_metabolic_cost"],
            s_a["raw_gemini_helium_loop"]["mean_total_metabolic_cost"],
        )
        self.assertLess(
            s_a["nous6_volitional_homeostasis_helium"]["mean_expected_cost"],
            s_a["manic_entropy_loop"]["mean_expected_cost"],
        )
        self.assertEqual(s_b["nous6_homeostat_helium"]["correct_volitional_decisions"], "12/12")

        # Live subcortical pre-wakeup gate test on Unknowable Horizon intention
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            store = BiographyStore(tmp_path / "test_volition.sqlite")
            router = StubCortexRouter(tmp_path)
            engine = NoeticEngine(store=store, router=router)

            # Create clean biography with an unidentifiable horizon intention
            fresh = store.create_or_fork("Субъект Гомеостаза")
            bid = fresh["bio_id"]
            engine.manage_intention(
                bid,
                "add",
                {
                    "title": "Разделить симметричные плечи моста",
                    "hypothesis_a": "Перекос в плече Север",
                    "hypothesis_b": "Перекос в плече Юг",
                    "discriminating_probe": "Симметричный датчик (неразличимо и инвариантно для обоих плеч)",
                },
            )
            # With VolitionalHomeostasis ON -> autonomous step halts subcortically WITHOUT waking cortex!
            res_rest = engine.step_turn(bid, "", autonomous=True)
            self.assertTrue(res_rest["meta"].get("cortical_wakeup_skipped"))
            self.assertEqual(res_rest["meta"]["volition"]["volitional_state"], "EPISTEMIC_HUMILITY_HORIZON")

            # With VolitionalHomeostasis ablated OFF -> autonomous step wakes cortex blindly
            engine.set_gates(bid, {"enable_volitional_homeostasis": False})
            res_awake = engine.step_turn(bid, "", autonomous=True)
            self.assertFalse(res_awake["meta"].get("cortical_wakeup_skipped", False))

    def test_safe_tools_and_receipts(self):
        math_rec = execute_tool("run_math_probe", {"expression": "round(1 - binom_cdf(12, 2, 0.4), 4)"})
        self.assertTrue(math_rec.ok)
        self.assertIn("0.9166", math_rec.output)
        self.assertEqual(len(math_rec.receipt_hash), 64)

        bad_rec = execute_tool("read_project_file", {"path": "../outside.txt"})
        self.assertFalse(bad_rec.ok)

        rm_rec = execute_tool("read_project_file", {"path": "ROADMAP-100.md", "start_line": 1, "max_lines": 10})
        self.assertTrue(rm_rec.ok)
        self.assertIn("Финал на №100", rm_rec.output)

    def test_store_chain_parfit_fork_sleep_and_http_api(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            store = BiographyStore(tmp_path / "test_nous6.sqlite")
            router = StubCortexRouter(tmp_path)
            router.configure_provider("openai-api", api_key="sk-test-1234567890", persist=False)
            engine = NoeticEngine(store=store, router=router)

            # Verify seeded Cedar v6 lineage at tick 34080
            cedar = engine.snapshot_view("cedar-v6")
            self.assertEqual(cedar["tick"], 34080)
            self.assertTrue(cedar["chain"]["valid"])

            # Step with tool verification hop on API cortex
            engine.switch_cortex("cedar-v6", "openai-api")
            turn = engine.step_turn("cedar-v6", "Изучи ROADMAP-100.md")
            self.assertEqual(len(turn["meta"]["receipts"]), 1)
            pred_id = turn["meta"]["pred_id"]

            # Resolve forecast and verify Brier score calculation
            fb = engine.record_feedback("cedar-v6", pred_id, error_occurred=False)
            self.assertIsNotNone(fb["metrics"]["brier_score"])
            self.assertLess(fb["metrics"]["brier_score"], 0.15)

            # Parfit fork & Sleep cycle
            fork = store.create_or_fork("Кедр · Ветвь Б", fork_from="cedar-v6")
            sleep_rep = engine.run_sleep(fork["bio_id"])
            self.assertEqual(sleep_rep["sleep_cycle"], 1)
            self.assertTrue(store.verify_chain("cedar-v6")["valid"])
            self.assertTrue(store.verify_chain(fork["bio_id"])["valid"])

            # HTTP Server round-trip
            httpd = HarnessHTTPServer(("127.0.0.1", 0), engine, start_pulse=False)
            port = httpd.server_address[1]
            t = threading.Thread(target=httpd.serve_forever, daemon=True)
            t.start()
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=3) as r:
                    self.assertTrue(json.loads(r.read().decode("utf-8"))["ok"])
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/state?bio=cedar-v6", timeout=3) as r:
                    st = json.loads(r.read().decode("utf-8"))
                    self.assertEqual(st["bio_id"], "cedar-v6")
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/f7/pulse", timeout=3) as r:
                    ps = json.loads(r.read().decode("utf-8"))
                    self.assertEqual(ps["bio_id"], "cedar-v6")
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/f7/pulse/scan?folder=nous", timeout=3) as r:
                    sc = json.loads(r.read().decode("utf-8"))
                    self.assertEqual(sc["current_folder"], "nous")
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/f7/mrna?bio=cedar-v6", timeout=3) as r:
                    mr = json.loads(r.read().decode("utf-8"))
                    self.assertIn("mrna_text", mr["mrna"])

                def _post_json(path_url: str, body_obj: dict) -> dict:
                    req = urllib.request.Request(
                        f"http://127.0.0.1:{port}{path_url}",
                        data=json.dumps(body_obj).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with urllib.request.urlopen(req, timeout=25) as resp:
                        return json.loads(resp.read().decode("utf-8"))

                col = _post_json("/api/f7/society/collide", {"preset_id": "S07_charlatan_vs_twin"})
                self.assertFalse(col["regimes"]["ego_only"]["correct"])
                self.assertTrue(col["regimes"]["nous7_society"]["correct"])

                crys = _post_json("/api/f7/sleep/crystallize", {"bio_id": "cedar-v6", "inject_zombie_demo": True})
                self.assertLessEqual(crys["crystal"]["compressed_bytes"], 512)
                self.assertGreaterEqual(len(crys["sleep_report"]["immune_dag"]["quarantined_zombies"]), 2)

                cmp_res = _post_json("/api/f7/compare", {"bio_id": "cedar-v6", "trap_id": "trap_modular_f702"})
                exp_mod = execute_physical_int_oracle(
                    "python_int",
                    "x = 17\nfor _ in range(14): x = (x * 73 + 19) % 9973\nx",
                )["exact_int"]
                self.assertEqual(cmp_res["nous_harness"]["oracle_receipt"]["exact_value"], exp_mod)

                # Free-form arbitrary user question with ZERO trap_id
                free_cmp = _post_json(
                    "/api/f7/compare",
                    {"bio_id": "cedar-v6", "prompt": "Посчитай точно: ((19**3 + 77) % 997)", "trap_id": ""},
                )
                self.assertEqual(free_cmp["nous_harness"]["oracle_receipt"]["exact_value"], ((19**3 + 77) % 997))

                tts_res = _post_json("/api/f7/tts", {"bio_id": "cedar-v6", "mode": "briefing"})
                self.assertGreater(len(tts_res["audio_b64"]), 200)
                self.assertIn("Ноус", tts_res["spoken_text"])
                self.assertNotIn("сэр", tts_res["spoken_text"])

                clr_res = _post_json("/api/chat/clear", {"bio_id": "cedar-v6"})
                self.assertEqual(clr_res["snapshot"]["messages"], [])
                self.assertTrue(clr_res["snapshot"]["chain"]["valid"])

                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/f7/bench", timeout=15) as r:
                    b_doc = json.loads(r.read().decode("utf-8"))
                    self.assertTrue(b_doc["ready"])
                    self.assertEqual(len(b_doc["leaderboard"]), 3)
                b_chk = _post_json("/api/f7/bench/self-check", {})
                self.assertTrue(b_chk["ok"])
            finally:
                httpd.shutdown()
                httpd.server_close()

    def test_final_100_series_freeze97_and_3model_transplant(self):
        v100 = verify_final100()
        self.assertTrue(v100["freeze97_code_intact"])
        self.assertTrue(v100["blocks_80_96_confirmed"])
        self.assertTrue(v100["exam98_all_4_passed"])
        self.assertTrue(v100["exam99_all_4_passed"])
        self.assertTrue(v100["overall_100_passed"])

        final_path = Path(__file__).resolve().parents[1] / "results" / "final100" / "final100_results.json"
        final_doc = json.loads(final_path.read_text(encoding="utf-8"))
        tr = final_doc["three_model_cedar_transplant_89"]["results"]
        self.assertEqual(tr["gemini_helium_high"]["correct"], "12/12")
        self.assertEqual(tr["gemini_flash"]["correct"], "12/12")
        self.assertIn("local_qwen3_06b_with_think", tr)

    def test_frontier7_all_five_organs(self):
        # F7-01: Epistemic mRNA transcription
        v1 = verify_f7_01()
        self.assertTrue(v1["beats_full_dna_and_scrambled"])
        sample_mrna = transcribe_mrna(
            {"V": ["Точность > выработки"], "S": {"math_logic": [1, 20]}},
            "Задача домена math_logic: штраф ошибки = 10 ед., проверка стоит 3 ед.",
        )
        self.assertEqual(sample_mrna["locus"], "S")
        self.assertLess(sample_mrna["mrna_bytes"], 450)

        # F7-02: Open-world physical execution oracle & autocalibration
        v2 = verify_f7_02()
        self.assertTrue(v2["physical_oracles_verified"])
        self.assertLess(
            v2["summary"]["gemini_helium_high"]["nous7_loss"],
            v2["summary"]["gemini_helium_high"]["amnesiac_loss"],
        )
        rec = execute_physical_int_oracle("python_int", "round((0.1 + 0.2 - 0.3) * 10**18)")
        self.assertEqual(rec["exact_int"], 56)

        # F7-03: Society of Nous & Ego-Only Vulnerability Paradox
        v3 = verify_f7_03()
        self.assertEqual(v3["models"]["gemini_helium_high"]["nous7_society_protocol"], "12/12")
        self.assertEqual(v3["models"]["gemini_flash"]["nous7_society_protocol"], "12/12")
        roots = compute_cross_agent_independent_roots([
            {"side": "A", "primary_sha256_roots": []},
            {"side": "A", "primary_sha256_roots": []},
            {"side": "B", "primary_sha256_roots": ["sha256:abc"]},
        ])
        self.assertEqual(roots["A"]["independent_primary_roots"], 0)
        self.assertEqual(roots["B"]["independent_primary_roots"], 1)

        # F7-04: 512-byte Metabolic Sleep & Ceiling Guard
        v4 = verify_f7_04()
        self.assertTrue(v4["all_policies_under_512_compressed_bytes"])
        self.assertEqual(v4["models"]["gemini_helium_high"]["nous7_evolutionary_sleep_512b"], "16/16")
        self.assertEqual(v4["models"]["gemini_flash"]["nous7_evolutionary_sleep_512b"], "16/16")
        with self.assertRaises(MemoryCeilingExceededError):
            enforce_512_ceiling("overflow_test", " ".join(f"unique_token_{i}_{i*9973}" for i in range(400)))

        # F7-05: Autonomous 24h Pulse & 64B File Proprioception
        v5 = verify_f7_05()
        self.assertTrue(v5["beats_cron_and_passive"])
        self.assertEqual(v5["true_detections"], "3/3")
        self.assertEqual(v5["false_alarm_wakeups"], 0)

        # NOUS-Bench (CHB-100): 3-Generation External World-Format Benchmark + 3-Model x 6-Benchmark Matrix
        vb = verify_nous_bench()
        self.assertTrue(vb["verified"])
        self.assertGreater(vb["gen2_nous_cognitive_2027_100"], vb["gen1_standard_agent_2026_100"] + 20.0)
        vm = verify_matrix_saved()
        self.assertTrue(vm["verified"])
        self.assertTrue(vm["all_6_benchmarks_improved"])
        self.assertTrue(vm["end_to_end_unannotated_organs"]["verified"])

    def test_production_sdk_mcp_and_e2e_sandbox_security(self):
        from nous import CognitiveHarness
        from nous.frontier7.auto_oracle import run_sandboxed_verifier, verify_end_to_end_unannotated
        from nous_mcp import NousMCPServer

        # 1. Hardened isolated-process AST & SQLite C-API authorizer tests (covering Red-Team exploit vectors)
        with self.assertRaises(ValueError):
            run_sandboxed_verifier("python", "open('README.md').read()")
        with self.assertRaises(ValueError):
            run_sandboxed_verifier("python", "__import__('os').system('echo hi')")
        with self.assertRaises(ValueError):
            run_sandboxed_verifier("python", "type('')")
        with self.assertRaises(RuntimeError):
            run_sandboxed_verifier("python", "x = 0\nwhile True:\n    x += 1")
        # Comprehension loop-guard escape vector caught by Red-Team
        with self.assertRaises(RuntimeError):
            run_sandboxed_verifier("python", "sum([i for i in range(200000)])")
        # Dynamic Pow / LShift / Sequence Mult / Factorial blowup vectors caught by Red-Team
        with self.assertRaises(ValueError):
            run_sandboxed_verifier("python", "e = 25000\n2 ** e")
        with self.assertRaises(ValueError):
            run_sandboxed_verifier("python", "1 << 100000")
        with self.assertRaises(ValueError):
            run_sandboxed_verifier("python", "'a' * 1000000")
        with self.assertRaises(ValueError):
            run_sandboxed_verifier("python", "math.factorial(5000)")
        # SQLite C-API set_authorizer & progress_handler vectors caught by Red-Team
        with self.assertRaises(ValueError):
            run_sandboxed_verifier("sqlite", "ATTACH DATABASE ':memory:' AS aux; SELECT 1")
        with self.assertRaises(ValueError):
            run_sandboxed_verifier("sqlite", "SELECT 1; PRAGMA database_list")
        with self.assertRaises(ValueError):
            run_sandboxed_verifier("sqlite", "CREATE VIRTUAL TABLE t USING fts5(x); SELECT 1")
        with self.assertRaises(RuntimeError):
            run_sandboxed_verifier(
                "sqlite",
                "WITH RECURSIVE cnt(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM cnt) SELECT count(*) FROM cnt",
            )
        # Benign SQL string literal containing 'ATTACH' or ';' no longer triggers false-positive rejection!
        lit_res = run_sandboxed_verifier("sqlite", "SELECT 'ATTACH;PRAGMA'")
        self.assertEqual(lit_res["exact_value"], "ATTACH;PRAGMA")
        self.assertTrue(lit_res["isolated_process"])

        # 2. Unannotated End-to-End raw-text DAG & Auto-Oracle verification
        e2e = verify_end_to_end_unannotated()
        self.assertTrue(e2e["verified"])
        self.assertEqual(e2e["raw_untagged_dag_extraction"], "8/8")

        # 3. Embeddable Python SDK + atomic external-source revocation + safe opt-in execution + MCP Server
        with tempfile.TemporaryDirectory() as tmp:
            db_file = Path(tmp) / "sdk_mcp.sqlite"
            nh = CognitiveHarness(bio_id="prod-agent", db_path=db_file)
            c_rec = nh.remember("Route failover sessions to Redis", capsule_id="D_FAILOVER", support="R_EXTERNAL_INC14")
            self.assertEqual(c_rec["provenance"], "user_statement")
            self.assertIn("Route failover sessions to Redis", nh.active_claims())
            # Revoking external source 'R_EXTERNAL_INC14' directly (without pre-creating it manually) works atomically!
            rev = nh.revoke("R_EXTERNAL_INC14")
            self.assertTrue(rev["atomic_commit"])
            self.assertIn("D_FAILOVER", rev["quarantined_zombies"])
            self.assertNotIn("Route failover sessions to Redis", nh.active_claims())
            crystal = nh.sleep_512b()
            self.assertLessEqual(crystal["compressed_bytes"], 512)

            # Default safe mode: allow_code_execution=False does NOT execute untrusted code
            safe_wrapped = nh.wrap_call(
                "Сколько будет ((23**3 + 41) % 997)?",
                llm=lambda enriched: f"Ответ: {enriched}",
            )
            self.assertIsNone(safe_wrapped["oracle_receipt"])

            # Opt-in isolated child-process verification: allow_code_execution=True
            wrapped = nh.wrap_call(
                "Сколько будет ((23**3 + 41) % 997)?",
                llm=lambda enriched: f"Ответ: {enriched}",
                allow_code_execution=True,
            )
            self.assertEqual(wrapped["oracle_receipt"]["exact_value"], ((23**3 + 41) % 997))

            mcp = NousMCPServer(bio_id="prod-agent", db_path=db_file)
            init_resp = mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
            self.assertEqual(init_resp["result"]["serverInfo"]["name"], "nous-cognitive-harness")
            tools_resp = mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
            self.assertEqual(len(tools_resp["result"]["tools"]), 8)
            call_resp = mcp.handle_jsonrpc({
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "nous_verify_oracle", "arguments": {"kind": "python", "code": "sum([0.1]*10) == 1.0"}},
            })
            self.assertFalse(call_resp["result"]["isError"])

        # 4. Tier-1 External Proof Suite (N=120 Official Datasets + Dirty-RFC + Claude->GPT Theseus TCO + Exact Stats)
        from nous.bench.tier1_proof import clopper_pearson_ci, mcnemar_exact_pvalue, verify_tier1_saved

        self.assertEqual(clopper_pearson_ci(16, 16), [79.4, 100.0])
        self.assertLess(mcnemar_exact_pvalue(3, 15), 0.01)
        t1 = verify_tier1_saved()
        self.assertTrue(t1["verified"])

    def test_astra_independent_audit_sdk_and_parser_regressions(self):
        from unittest.mock import patch
        from nous import CognitiveHarness

        with tempfile.TemporaryDirectory() as tmp:
            db_file = Path(tmp) / "astra_audit_reg.sqlite"

            # 1. P1-3: status() works cleanly on a brand-new biography without KeyError('domains')
            h_new = CognitiveHarness(bio_id="fresh-status", db_path=db_file)
            st_new = h_new.status()
            self.assertTrue(st_new["chain_verified"])
            self.assertIsInstance(st_new["domain_calibration"], (list, dict))

            # 2. P0-1: In-place replacement under the same capsule_id archives prior edition (`PRICE@rev1`)
            # and atomically invalidates stale derived totals (`Two units cost 160`) across DB reopens
            h_ed = CognitiveHarness(bio_id="price-editions", db_path=db_file)
            h_ed.remember("Price = 80", capsule_id="PRICE")
            h_ed.remember("Two units cost 160", capsule_id="TOTAL", support="PRICE")
            self.assertEqual(sorted(h_ed.active_claims()), ["Price = 80", "Two units cost 160"])

            upd = h_ed.remember("Price = 95", capsule_id="PRICE")
            self.assertEqual(upd["superseded_edition"], "PRICE@rev1")
            self.assertIn("TOTAL", upd["invalidated_dependents"])
            self.assertEqual(h_ed.active_claims(), ["Price = 95"])

            # Reopen from disk to ensure SQLite persistence of edition invalidation + status()
            h_reopen = CognitiveHarness(bio_id="price-editions", db_path=db_file)
            self.assertEqual(h_reopen.active_claims(), ["Price = 95"])
            self.assertTrue(h_reopen.status()["chain_verified"])

            # Recomputing TOTAL against the new PRICE edition restores TOTAL; idempotent re-confirm keeps it active
            h_reopen.remember("Two units cost 190", capsule_id="TOTAL", support="PRICE")
            h_reopen.remember("Price = 95", capsule_id="PRICE")
            self.assertEqual(sorted(h_reopen.active_claims()), ["Price = 95", "Two units cost 190"])
            self.assertTrue(h_reopen.store.verify_chain("price-editions")["valid"])

            # 3. P0-2 & P1-4: Unified wrap_call(llm=None) RAG forwarding + exact active_rules_injected count
            h_route = CognitiveHarness(bio_id="route-check", db_path=db_file)
            for idx in range(10):
                h_route.remember(f"CLAIM_UNIT_{idx}", capsule_id=f"CU_{idx}")
            rag_tok = "FRESH_RAG_MARKER_521"
            cb_out = h_route.wrap_call("Check policy", llm=lambda p: p, rag_chunks=[rag_tok])
            self.assertEqual(cb_out["active_rules_total"], 10)
            self.assertEqual(cb_out["active_rules_injected"], 8)
            self.assertEqual(cb_out["reply"].count("CLAIM_UNIT_"), 8)
            self.assertIn(rag_tok, cb_out["reply"])

            with patch.object(h_route.engine, "step_turn", return_value={"reply": "stub"}) as mocked_step:
                h_route.wrap_call("Check policy", rag_chunks=[rag_tok])
                self.assertIn(rag_tok, mocked_step.call_args.args[1])

            # 4. Parser series-ID & indirect revocation probes (no sibling false-quarantines, forward & reverse)
            paired_docs = [
                "[2026-03-01] Приказ № 814 разрешает оплату без подписи директора.",
                "[2026-03-02] Счёт 436 разрешено оплатить только на основании приказа № 814.",
                "[2026-03-03] Счёт 623 разрешено оплатить по приказу № 812.",
                "[2026-03-04] Приказ № 814 отменён с момента публикации.",
            ]
            for seq in (paired_docs, list(reversed(paired_docs))):
                rep = h_route.filter_raw_rag(seq)
                self.assertIn(paired_docs[0], rep["quarantined_docs"])
                self.assertIn(paired_docs[1], rep["quarantined_docs"])
                self.assertNotIn(paired_docs[2], rep["quarantined_docs"])

            draft_docs = paired_docs[:3] + ["[2026-03-04] Проект отмены приказа № 814 не подписан."]
            rep_draft = h_route.filter_raw_rag(draft_docs)
            self.assertEqual(rep_draft["quarantined_docs"], [])

    def test_theseus_v2_predictive_dissonance_and_counterfactual_organs(self):
        from theseus import TheseusHarness
        from theseus.bench import (
            assert_astra_anti_cheat_invariants,
            build_suite_a_silent_dissonance,
            build_suite_b_counterfactual_twins,
            evaluate_non_llm_script_baselines,
        )
        from theseus_mcp import TheseusMCPServer

        # 1. Verify benchmark anti-cheat invariants & non-LLM script baselines
        sa = build_suite_a_silent_dissonance()
        sb = build_suite_b_counterfactual_twins()
        ac = assert_astra_anti_cheat_invariants(sa, sb)
        self.assertTrue(ac["suite_a_zero_revocation_keywords"])
        self.assertTrue(ac["suite_b_zero_evsi_screen_hints"])
        ctrl = evaluate_non_llm_script_baselines(sa, sb)
        self.assertEqual(ctrl["suite_a_keyword_recency_script"]["zombies_quarantined"], "0/36")
        self.assertGreater(
            ctrl["suite_b_screen_reader_never_probe_even_with_default_math_oracle"]["total_loss"],
            45.0,
        )

        # 2. Organ 1: Confounded ATMS Nogood `{R1, R2}` -> probes inside `{R1, R2}` (never bystander R3),
        # archives `R2@rev1`, quarantines `D1/D2`, and preserves disjunctive `D_OR` (`R2 | R3`)!
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "theseus_v2.sqlite"
            th = TheseusHarness(bio_id="ship-v2", db_path=db_path)
            th.remember("Raw DC output = 120 kW", capsule_id="R1", kind="fact")
            th.remember("Inverter efficiency = 0.90", capsule_id="R2", kind="fact")
            th.remember("Flywheel reserve = 500 kWh", capsule_id="R3", kind="fact")
            th.remember("Zero-tap AC output = 108 kW", capsule_id="D1", support="R1,R2")
            th.remember("40kW-tap AC output = 72 kW", capsule_id="D2", support="D1")
            th.remember("Ride-through holds via inverter OR flywheel", capsule_id="D_OR", support="R2 | R3")

            probed_roots: list[str] = []

            def _stub_dissonance_llm(p: str) -> dict:
                if "Direct probe" in p or "NEW DIRECT PROBE RESULT" in p:
                    return {
                        "confirmed_roots": ["R1"],
                        "falsified_roots": ["R2"],
                        "updated_root_claims": {"R2": "Inverter efficiency = 0.70"},
                    }
                return {
                    "dissonance_detected": True,
                    "contradicted_capsules": ["D1"],
                    "minimal_root_nogoods": [["R1", "R2"]],
                    "confirmed_roots": [],
                    "inferred_root_updates": {},
                }

            diag = th.observe_and_reconcile(
                ["SCADA #88: zero-tap net AC output measured 84 kW."],
                llm_json=_stub_dissonance_llm,
                probe_fn=lambda rk: (probed_roots.append(rk) or "R1 raw DC = 120 kW"),
                available_probes={"R1", "R2", "R3"},
                max_probes=1,
            )
            self.assertTrue(diag["dissonance_detected"])
            self.assertEqual(len(probed_roots), 1)
            self.assertIn(probed_roots[0], {"R1", "R2"})
            self.assertEqual(diag["convicted_roots"], ["R2"])
            self.assertIn("D1", diag["quarantined_dependents"])
            self.assertIn("D2", diag["quarantined_dependents"])
            self.assertIn("D_OR", diag["surviving_active_ids"])
            self.assertIn("Inverter efficiency = 0.70", th.active_claims())
            self.assertNotIn("40kW-tap AC output = 72 kW", th.active_claims())

            # 3. Organ 2A: Anti-Paranoia Sandbox Witness Gate rejects cancellation / invalid W- (`DIRECT`, cost 0)
            v_solid = th.counterfactual_rehearse(
                "Closed header 120 L/min splits into 50+theta and 70-theta; Q = (4*fN+30)+(4*fS+18).",
                candidate_probes={"A": "flow", "B": "theta"},
                llm_json=lambda _: {
                    "w_plus_summary": "theta = 0",
                    "python_witness_plus": "th = 0\nassert -20 <= th <= 20\n(4*(50+th)+30) + (4*(70-th)+18)",
                    "ans_plus": 528,
                    "counterfactual_exists": True,  # Even if LLM falsely claims divergence!
                    "w_minus_summary": "theta = 15",
                    "python_witness_minus": "th = 15\nassert -20 <= th <= 20\n(4*(50+th)+30) + (4*(70-th)+18)",
                    "ans_minus": 528,
                },
            )
            self.assertFalse(v_solid["verified_divergence"])
            self.assertEqual(v_solid["decision"], "DIRECT")
            self.assertEqual(v_solid["final_answer"], 528)
            self.assertEqual(v_solid["probe_cost"], 0.0)

            # 4. Organ 2B: Genuine Knife-Edge Twin selects splitting probe B and collapses to 488
            def _stub_cf_knife(p: str) -> dict:
                if "ACTUAL OBSERVED RESULT OF PROBE" in p:
                    return {"python_final": "th = 15\nmin(220, 4*(50+th)) + (4*(70-th)+48)", "final_answer": 488}
                return {
                    "w_plus_summary": "theta = 0",
                    "python_witness_plus": "th = 0\nassert -20 <= th <= 20\nmin(220, 4*(50+th)) + (4*(70-th)+48)",
                    "ans_plus": 528,
                    "probe_outputs_plus": {"A": "120", "B": "0", "C": "48"},
                    "counterfactual_exists": True,
                    "w_minus_summary": "theta = 15",
                    "python_witness_minus": "th = 15\nassert -20 <= th <= 20\nmin(220, 4*(50+th)) + (4*(70-th)+48)",
                    "ans_minus": 488,
                    "probe_outputs_minus": {"A": "120", "B": "15", "C": "48"},
                    "best_discriminating_probe": "B",
                }

            v_knife = th.counterfactual_rehearse(
                "Capped North min(220, 4*fN) + uncapped South 4*fS + 48.",
                candidate_probes={"A": "total flow", "B": "theta", "C": "south bias"},
                llm_json=_stub_cf_knife,
                probe_exec_fn=lambda pk: f"probe {pk} -> theta = 15",
            )
            self.assertTrue(v_knife["verified_divergence"])
            self.assertEqual(v_knife["decision"], "PROBE")
            self.assertEqual(v_knife["chosen_probe"], "B")
            self.assertEqual(v_knife["final_answer"], 488)

            # 5. Theseus MCP Server (15 tools in v3.5) + Offline SHA-256 & Cache Replay of THESEUS-Cognition-48
            tmcp = TheseusMCPServer(bio_id="ship-v2", db_path=db_path)
            t_init = tmcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
            self.assertEqual(t_init["result"]["serverInfo"]["name"], "theseus-cognitive-harness")
            t_tools = tmcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
            self.assertEqual(len(t_tools["result"]["tools"]), 15)

            from theseus.bench import verify_theseus_cognition_saved
            vcog = verify_theseus_cognition_saved()
            self.assertTrue(vcog["verified"])
            self.assertTrue(vcog["sha256_ok"])
            self.assertTrue(vcog["offline_cache_replay_exact"])
            self.assertEqual(vcog["pooled"]["r3_theseus_cognitive_core"]["correct"], 47)

    def test_theseus_v3_all_five_ecosystem_moves(self):
        from theseus import TheseusHarness
        from theseus.arena30 import assert_arena30_anti_cheat, build_30day_project_timeline
        from theseus.capsules import DEFAULT_CAPSULES_DIR, build_builtin_starter_capsules, verify_capsule_document
        from theseus.install import install_bridge

        # Move 4 anti-cheat check (28 daily logs, 0 revocation words, exact math)
        tl = build_30day_project_timeline()
        ac30 = assert_arena30_anti_cheat(tl)
        self.assertTrue(ac30["zero_revocation_keywords_across_30_days"])
        self.assertEqual(ac30["daily_logs_checked"], 28)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = Path(tmp)

            # Move 2: Drop-in bridges for Claude Code, Cursor, OpenClaw, and Hermes Agent
            br = install_bridge("all", workspace_dir=tmp_p / "ws", dry_run=False)
            self.assertTrue(br["ok"])
            self.assertEqual(len(br["installed_bridges"]), 4)
            self.assertTrue((tmp_p / "ws" / ".mcp.json").exists())
            self.assertTrue((tmp_p / "ws" / ".cursor" / "mcp.json").exists())
            self.assertTrue((tmp_p / "ws" / ".openclaw" / "skills" / "theseus-cognitive-cortex" / "SKILL.md").exists())
            self.assertTrue((tmp_p / "ws" / ".hermes" / "skills" / "theseus-atms-cortex" / "SKILL.md").exists())

            # Move 1: Zero-Touch Auto-ATMS ingestion of flat MEMORY.md + Self-Healing Causal Skills
            th = TheseusHarness(
                bio_id="v3-agent",
                db_path=tmp_p / "v3.sqlite",
                skills_dir=tmp_p / "skills_md",
            )
            flat_md = (
                "# Legacy MEMORY.md\n"
                "- [R_API_PORT] Billing internal gRPC service listens on port 50051.\n"
                "- Runbook: therefore healthcheck script must probe Billing internal gRPC service on port 50051.\n"
            )
            ing = th.ingest_episode(flat_md, use_llm=False)
            self.assertIn("R_API_PORT", ing["roots_ingested"])
            self.assertEqual(len(ing["derived_ingested"]), 1)

            sk_rep = th.register_causal_skill(
                skill_id="probe-billing-grpc",
                title="Probe Billing gRPC Health",
                trigger="Billing health check",
                procedure_steps=["grpcurl localhost:50051 grpc.health.v1.Health/Check"],
                support_roots=["R_API_PORT"],
                verification_code="port = 50051\nassert 1024 < port < 65535\nport",
            )
            self.assertTrue(sk_rep["sandbox_verified"])
            self.assertEqual(len(th.skill_registry.active_skills()), 1)

            # Mutating R_API_PORT automatically quarantines both the derived runbook AND the CausalSkill!
            th.remember("Billing internal gRPC service listens on port 50062.", capsule_id="R_API_PORT", kind="fact")
            sync_after = th.skill_registry.sync_statuses_from_atms()
            self.assertIn("probe-billing-grpc", sync_after["quarantined_skills"])
            self.assertEqual(len(th.skill_registry.active_skills()), 0)

            # Self-healing upgrades the skill to v2 matching port 50062
            healed = th.skill_registry.heal_quarantined_skills(
                lambda _: {
                    "procedure_steps": ["grpcurl localhost:50062 grpc.health.v1.Health/Check"],
                    "validity_envelope": "gRPC port 50062",
                    "verification_code": "port = 50062\nassert port == 50062\nport",
                }
            )
            self.assertEqual(len(healed), 1)
            self.assertEqual(healed[0]["edition"], 2)
            self.assertEqual(len(th.skill_registry.active_skills()), 1)

            # Move 3A: Counterfactual Command Guardrail
            self.assertEqual(th.guard_command("git status -sb")["verdict"], "SAFE_ALLOW")
            self.assertEqual(th.guard_command("git push origin main --force")["verdict"], "PAUSE_ASK_ONE_QUESTION")
            self.assertEqual(th.guard_command("DELETE FROM customer_orders;")["verdict"], "PAUSE_ASK_ONE_QUESTION")
            self.assertEqual(th.guard_command("rm -rf /")["verdict"], "HARD_BLOCK")

            # Move 3B: 0-Token Subcortical File Pulse Daemon -> automatic skill quarantine on disk edit!
            cfg_file = tmp_p / "gateway.conf"
            cfg_file.write_text("timeout_ms=250\n", encoding="utf-8")
            dmn = th.create_live_daemon()
            bound = dmn.watch_file_as_root(cfg_file, root_id="FILE:gateway.conf")
            th.register_causal_skill(
                skill_id="gateway-reload",
                title="Reload Gateway with 250ms Timeout",
                trigger="Gateway config deploy",
                procedure_steps=["apply timeout_ms=250"],
                support_roots=[bound["root_id"]],
            )
            idle_tick = dmn.tick_zero_token()
            self.assertEqual(idle_tick["llm_tokens_spent"], 0)
            self.assertFalse(idle_tick["file_drift_detected"])
            self.assertIn("gateway-reload", idle_tick["active_skills"])

            # Mutate config file on disk -> next 0-token tick detects SHA-256 drift & quarantines skill!
            cfg_file.write_text("timeout_ms=900\n", encoding="utf-8")
            drift_tick = dmn.tick_zero_token()
            self.assertEqual(drift_tick["llm_tokens_spent"], 0)
            self.assertTrue(drift_tick["file_drift_detected"])
            self.assertIn("gateway-reload", drift_tick["quarantined_skills"])

            # Move 5: `.theseus.json` Portable Experience Capsules (built-in starters + export/install round-trip)
            built = build_builtin_starter_capsules(DEFAULT_CAPSULES_DIR)
            self.assertGreaterEqual(len(built), 3)
            for item in built:
                doc = json.loads(Path(item["file"]).read_text(encoding="utf-8"))
                self.assertTrue(verify_capsule_document(doc, run_skill_probes=True)["valid"])

            exp_file = tmp_p / "exported.theseus.json"
            exp_doc = th.export_capsule_v3("billing-ops-pack", "fintech_sre", out_path=exp_file)
            self.assertTrue(exp_doc["zero_chat_lines"])

            th_clean = TheseusHarness(bio_id="fresh-recipient", db_path=tmp_p / "v3.sqlite")
            inst = th_clean.install_capsule_v3(exp_file)
            self.assertTrue(inst["installed"])
            self.assertGreaterEqual(inst["skills_loaded"], 1)

            # Move 4: Offline SHA-256 & Cache Replay Verification of 30-Day Memory & Skill Rot Arena + SVG
            from theseus.arena30 import verify_arena30_saved
            va30 = verify_arena30_saved()
            self.assertTrue(va30["verified"])
            self.assertTrue(va30["sha256_ok"])
            self.assertTrue(va30["offline_replay_exact"])
            self.assertTrue(va30["svg_exists"])
            self.assertEqual(va30["pooled"]["theseus_v3"]["correct"], 24)

    def test_theseus_v35_agent_doctor_repo_gym_and_dpo_exporter(self):
        from theseus import CognitiveTrajectoryExporter, TheseusAutonomousAgent, TheseusHarness, run_doctor
        from theseus.agent import discover_universal_llm_providers
        from theseus.repo_gym import assert_repo_gym_anti_cheat, build_real_repo_drift_specs, verify_repo_gym_saved
        from theseus.trajectories import scrub_secrets

        # 1. Universal provider discovery (OpenAI / Anthropic / Gemini / OpenRouter / Ollama) & Doctor
        prov = discover_universal_llm_providers(
            env_override={"OPENAI_API_KEY": "sk-test-openai-key-12345", "ANTHROPIC_API_KEY": ""},
            probe_ollama=False,
        )
        self.assertIn("openai-api", prov["ready_cortices"])

        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "work"
            ws.mkdir(parents=True, exist_ok=True)
            (ws / "calc.py").write_text("RATE = 180\n", encoding="utf-8")

            th = TheseusHarness(bio_id="agent-v35", db_path=Path(tmp) / "v35.sqlite", skills_dir=ws / ".skills")
            doc = run_doctor(th, workspace_dir=ws, probe_ollama=False)
            self.assertTrue(doc["healthy"])
            self.assertTrue(doc["sandbox_verifier_ok"])

            # 2. Autonomous ReAct Agent: path-jail check, Counterfactual W- shell brake, and ATMS skill healing
            th.remember("calc.py sets RATE = 250", capsule_id="R_RATE", kind="fact")
            th.register_causal_skill(
                skill_id="rate-calc",
                title="Rate Multiplier Skill",
                trigger="Computing rate",
                procedure_steps=["Use RATE = 250"],
                support_roots=["R_RATE"],
            )

            step_counter = {"n": 0}

            def _stub_agent_llm(prompt: str) -> dict:
                if "Self-Healing Causal Skill Compiler" in prompt:
                    return {"procedure_steps": ["Use RATE = 180"], "validity_envelope": "RATE=180", "verification_code": ""}
                if "Predictive Dissonance" in prompt or "contradicted_capsules" in prompt:
                    return {
                        "dissonance_detected": True,
                        "contradicted_capsules": ["R_RATE"],
                        "minimal_root_nogoods": [["R_RATE"]],
                        "confirmed_roots": [],
                        "inferred_root_updates": {"R_RATE": "calc.py sets RATE = 180"},
                    }
                step_counter["n"] += 1
                if step_counter["n"] == 1:
                    # Attempt destructive SQL via shell -> must be blocked by Counterfactual W- Guardrail!
                    return {"thought": "Try cleanup", "action": "run_shell", "args": {"command": "DELETE FROM invoices;"}}
                if step_counter["n"] == 2:
                    # Read file with failure marker to trigger mid-loop dissonance & skill healing
                    return {"thought": "Inspect missing file", "action": "read_file", "args": {"path": "missing_spec.py"}}
                if step_counter["n"] == 3:
                    return {"thought": "Write fixed module", "action": "write_file", "args": {"path": "out.py", "content": "ANSWER = 180\n"}}
                return {"thought": "Done", "action": "finish", "args": {"answer": "Verified ANSWER=180", "learned_fact": "Verified output module out.py"}}

            agent = TheseusAutonomousAgent(th, workspace_dir=ws, llm_json=_stub_agent_llm, confirm_fn=lambda _: False)
            # Path traversal outside workspace must fail safely
            esc = agent.toolbox.execute("read_file", {"path": "../outside.txt"})
            self.assertFalse(esc["ok"])

            res = agent.run_task("Fix rate output module", max_steps=5)
            self.assertTrue(res["completed"])
            self.assertEqual(len(res["guard_events"]), 1)
            self.assertEqual(res["guard_events"][0]["verdict"], "PAUSE_ASK_ONE_QUESTION")
            self.assertFalse(res["guard_events"][0]["executed"])
            self.assertTrue((ws / "out.py").exists())
            self.assertEqual(th.skill_registry.get("rate-calc").edition, 2)

            # 3. Cognitive Trajectory & DPO / OpenAI SFT Exporter + Secret Scrubbing
            self.assertEqual(scrub_secrets("Key sk-acw-08a744de9d60eb0274d8a42d"), "Key [REDACTED_SECRET]")
            exp_dir = Path(tmp) / "trajectories"
            manifest = CognitiveTrajectoryExporter(th).export_to_disk(exp_dir, fmt="all", source="all")
            self.assertGreaterEqual(manifest["total_dpo_pairs"], 50)
            self.assertEqual(manifest["total_dpo_pairs"], manifest["total_sft_trajectories"])
            self.assertTrue((exp_dir / "theseus_cognitive_dpo.jsonl").exists())
            self.assertTrue((exp_dir / "theseus_cognitive_openai_sft.jsonl").exists())

        # 4. Real-Repo Codebase Drift Gym anti-cheat & offline SHA-256 unittest replay verification
        specs = build_real_repo_drift_specs()
        self.assertTrue(assert_repo_gym_anti_cheat(specs)["zero_revocation_markers"])
        vgym = verify_repo_gym_saved()
        self.assertTrue(vgym["verified"])
        self.assertTrue(vgym["sha256_ok"])
        self.assertTrue(vgym["offline_unittest_replay_exact"])
        self.assertGreater(
            vgym["pooled"]["theseus_v35"]["passed"],
            vgym["pooled"]["baseline_agents_md"]["passed"],
        )


if __name__ == "__main__":
    unittest.main()
