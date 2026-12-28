"""NOUS 6.0 · Living Noetic Harness Entry Point (Web Studio + CLI + Verifier).

Usage:
  python -B nous6.py                # Launch local Web Studio on 127.0.0.1:8776
  python -B nous6.py --cli          # Interactive terminal REPL with cognitive X-Ray
  python -B nous6.py --verify       # Verify SHA-256 hash chains of all biographies
  python -B nous6.py --status       # Print JSON summary of biographies & LLM cortices
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import urllib.request
import webbrowser

from nous.bench.multi_bench import verify_matrix_saved
from nous.bench.nous_bench import verify_saved as verify_nous_bench
from nous.frontier7.metabolic_sleep import verify_saved as verify_f7_04
from nous.frontier7.mrna import verify_saved as verify_f7_01
from nous.frontier7.pulse import verify_saved as verify_f7_05
from nous.frontier7.society import verify_saved as verify_f7_03
from nous.frontier7.wild_calibration import verify_saved as verify_f7_02
from nous.harness.cortex import CortexRouter
from nous.harness.immune_dag import verify_saved as verify_n6_03
from nous.harness.orthogonal import verify_saved as verify_n6_02
from nous.harness.proprioception import verify_saved as verify_n6_01
from nous.harness.roadmap100 import verify_saved as verify_final100
from nous.harness.server import DEFAULT_PORT, HarnessHTTPServer, run_cli
from nous.harness.store import DEFAULT_DB, BiographyStore, NoeticEngine
from nous.harness.theseus import verify_saved as verify_n6_04
from nous.harness.volition import verify_saved as verify_n6_05


def main() -> None:
    parser = argparse.ArgumentParser(description="NOUS 6.0 · Живой когнитивный Харнесс вокруг LLM")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Порт веб-студии (по умолчанию 8776)")
    parser.add_argument("--db", type=str, default=str(DEFAULT_DB), help="Путь к SQLite-базе биографий")
    parser.add_argument("--no-browser", action="store_true", help="Не открывать браузер автоматически")
    parser.add_argument("--cli", action="store_true", help="Запустить интерактивный терминальный режим")
    parser.add_argument("--bio", type=str, default="cedar-v6", help="ID биографии для CLI (по умолчанию cedar-v6)")
    parser.add_argument("--verify", action="store_true", help="Проверить целостность SHA-256 цепочек всех биографий")
    parser.add_argument("--status", action="store_true", help="Вывести сводку биографий и подключённых моделей")
    args = parser.parse_args()

    store = BiographyStore(Path(args.db))
    router = CortexRouter()
    engine = NoeticEngine(store=store, router=router)

    if args.verify:
        results = {b["bio_id"]: store.verify_chain(b["bio_id"]) for b in store.list_biographies()}
        v5 = verify_n6_05()
        v100 = verify_final100()
        frontier_checks = {
            "N6-01_proprioception": verify_n6_01()["n_tasks"] == 48,
            "N6-02_orthogonal": verify_n6_02()["harness_orthogonal_helium"]["correct_channels_total"] == "128/128",
            "N6-03_immune_dag": verify_n6_03()["immune_dag"]["correct"] == "12/12",
            "N6-04_theseus": verify_n6_04()["regimes"]["full_kernel_It_helium"]["correct_decisions"] == "64/64",
            "N6-05_volition": (
                v5["n6_05a_multi_round"]["nous6_volitional_homeostasis_helium"]["mean_excess_volitional_loss"] == 0.0
                and v5["n6_05b_unhinted_knife_edge"]["nous6_homeostat_helium"]["correct_volitional_decisions"] == "12/12"
            ),
            "FINAL-100_freeze97_intact": bool(v100["freeze97_code_intact"]),
            "FINAL-100_blocks_80_96": bool(v100["blocks_80_96_confirmed"]),
            "FINAL-100_blind_exams_98_99": bool(v100["overall_100_passed"]),
            "F7-01_mrna_micro_ribosome": bool(verify_f7_01()["beats_full_dna_and_scrambled"]),
            "F7-02_wild_autocalibration": bool(verify_f7_02()["physical_oracles_verified"]),
            "F7-03_society_and_tom": (
                verify_f7_03()["models"]["gemini_helium_high"]["nous7_society_protocol"] == "12/12"
                and verify_f7_03()["models"]["gemini_flash"]["nous7_society_protocol"] == "12/12"
            ),
            "F7-04_metabolic_sleep_512b": (
                verify_f7_04()["all_policies_under_512_compressed_bytes"]
                and verify_f7_04()["models"]["gemini_helium_high"]["nous7_evolutionary_sleep_512b"] == "16/16"
            ),
            "F7-05_autonomous_pulse": bool(verify_f7_05()["beats_cron_and_passive"]),
            "NOUS_BENCH_CHB100_external": bool(verify_nous_bench()["verified"]),
            "NOUS_MATRIX_3MODELS_6BENCHES": bool(verify_matrix_saved()["verified"]),
        }
        all_ok = all(r["valid"] for r in results.values()) and all(frontier_checks.values())
        print(
            json.dumps(
                {"all_valid": all_ok, "biographies": results, "frontier_experiments": frontier_checks},
                ensure_ascii=False,
                indent=2,
            )
        )
        if not all_ok:
            raise SystemExit(1)
        return

    if args.status:
        print(
            json.dumps(
                {
                    "biographies": store.list_biographies(),
                    "cortices": router.list_public(),
                    "local_servers": router.probe_local_servers(),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return

    if args.cli:
        run_cli(engine, initial_bio=args.bio)
        return

    address = f"http://127.0.0.1:{args.port}"
    try:
        server = HarnessHTTPServer(("127.0.0.1", args.port), engine)
    except OSError:
        with urllib.request.urlopen(address + "/health", timeout=2) as res:
            if json.load(res).get("app") != "nous-6-harness":
                raise SystemExit(f"Порт {args.port} уже занят другим приложением.")
        print(f"Студия уже запущена: {address}")
        if not args.no_browser:
            webbrowser.open(address)
        return

    try:
        print(f"NOUS 6.0 · Живой Харнесс запущен: {address}", flush=True)
        if not args.no_browser:
            webbrowser.open(address)
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
