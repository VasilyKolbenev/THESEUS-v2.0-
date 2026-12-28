"""NOUS-Bench (CHB-100) & 5 External World Benchmarks · 1-Command CLI & Custom Model Evaluator.

Usage:
  python -B -X utf8 nous_bench.py                 # Print 3-Model x 6-Benchmark Before/After Matrix + 3-Gen Leaderboard
  python -B -X utf8 nous_bench.py --verify        # Cryptographically verify all saved benchmarks & physical oracles
  python -B -X utf8 nous_bench.py --finalize-matrix  # Score 3-Model x 6-Benchmark raw_matrix_responses.json
  python -B -X utf8 nous_bench.py --run-api --provider anthropic-api --model claude-sonnet-4-5 --api-key <KEY>
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from nous.bench.multi_bench import (
    OUT_MULTI,
    build_before_after_plan,
    finalize_matrix,
    score_42_condition,
    verify_matrix_saved,
)
from nous.bench.nous_bench import (
    OUT_BENCH,
    finalize_saved_results,
    run_quick_local_self_check,
    save_plan,
    verify_saved,
)
from nous.harness.core import CognitiveState
from nous.harness.cortex import CortexRouter, _extract_json_object


def _print_matrix_and_scoreboard() -> None:
    mat_file = OUT_MULTI / "matrix_results.json"
    if mat_file.exists():
        mat = json.loads(mat_file.read_text(encoding="utf-8"))
        print("\n" + "=" * 106)
        print("  МАТРИЦА 6 БЕНЧМАРКОВ × 3 МОДЕЛИ: «ДО ХАРНЕССА» vs «ПОСЛЕ ХАРНЕССА (+ NOUS)»")
        print("  5 внешних мировых стандартов + сводный индекс NOUS-Bench (42 задачи × 2 режима × 3 модели = 252 оценки)")
        print("=" * 106)
        hdr = f"  {'Бенчмарк':<28} | {'Gemini 4 Neon':<18} | {'Gemini 4 Carbon':<18} | {'Gemini 4 Helium':<18} | {'Средний Δ'}"
        print(hdr)
        print("  " + "-" * 102)
        for row in mat["by_benchmark"]:
            pm = row["per_model"]
            n_s = f"{pm['gemini_neon_high']['before']:>4.0f} -> {pm['gemini_neon_high']['after']:>5.1f}%"
            c_s = f"{pm['gemini_carbon_high']['before']:>4.0f} -> {pm['gemini_carbon_high']['after']:>5.1f}%"
            h_s = f"{pm['gemini_helium_high']['before']:>4.0f} -> {pm['gemini_helium_high']['after']:>5.1f}%"
            unit = "б." if row["id"] == "NOUS_Bench_100" else "%"
            if unit == "б.":
                n_s = f"{pm['gemini_neon_high']['before']:>4.1f} -> {pm['gemini_neon_high']['after']:>5.1f}"
                c_s = f"{pm['gemini_carbon_high']['before']:>4.1f} -> {pm['gemini_carbon_high']['after']:>5.1f}"
                h_s = f"{pm['gemini_helium_high']['before']:>4.1f} -> {pm['gemini_helium_high']['after']:>5.1f}"
            d_s = f"+{row['mean_delta']:.1f} {unit} ({row['mean_before']:.1f}->{row['mean_after']:.1f})"
            print(f"  {row['title']:<28} | {n_s:<18} | {c_s:<18} | {h_s:<18} | {d_s}")
        print("  " + "-" * 102)
        print(f"  Matrix SHA-256: {mat['sha256']}")

    res_file = OUT_BENCH / "nous_bench_results.json"
    if res_file.exists():
        doc = json.loads(res_file.read_text(encoding="utf-8"))
        print("\n" + "=" * 106)
        print("  ЭВОЛЮЦИЯ 3 ПОКОЛЕНИЙ НА ВНЕШНИХ ЗАДАЧАХ: 2024 (LLM) -> 2026 (RAG+ReAct) -> 2027 (NOUS)")
        print("=" * 106)
        for row in doc["leaderboard"]:
            bar_n = int(round(row["mean_score_100"] / 2.5))
            bar = "█" * bar_n + "░" * max(0, 40 - bar_n)
            print(f"  {row['label']:<64} [{bar}] {row['mean_score_100']:5.1f} / 100")
        print("=" * 106 + "\n")


def run_live_external_api_model(provider_id: str, model_name: str, api_key: str, base_url: str = "") -> None:
    """Evaluate any external API model (e.g., Anthropic Claude Sonnet, OpenAI GPT, OpenRouter, Ollama) Before vs After."""
    plan = build_before_after_plan()
    p_before = (OUT_MULTI / "prompt_before_harness.txt").read_text(encoding="utf-8")
    p_after = (OUT_MULTI / "prompt_after_nous_harness.txt").read_text(encoding="utf-8")

    router = CortexRouter()
    kind = "anthropic" if "anthropic" in provider_id else ("gemini" if "gemini" in provider_id else "openai_compat")
    router.configure_provider(
        provider_id,
        kind=kind,
        model=model_name,
        api_key=api_key,
        base_url=base_url or None,
        temperature=0.0,
        max_tokens=3600,
        persist=False,
    )
    spec = router.providers[provider_id]

    def _query_raw_json(prompt_txt: str) -> dict:
        if spec.kind == "anthropic":
            url = (spec.base_url.rstrip("/") or "https://api.anthropic.com") + "/v1/messages"
            data = router._http_json(
                url,
                {"model": spec.model, "max_tokens": 3600, "temperature": 0.0, "messages": [{"role": "user", "content": prompt_txt}]},
                {"x-api-key": spec.api_key, "anthropic-version": "2023-06-01"},
                timeout=120.0,
            )
            txt = "\n".join(b.get("text", "") for b in data.get("content", []) if isinstance(b, dict))
        else:
            url = (spec.base_url.rstrip("/") or "https://api.openai.com/v1") + "/chat/completions"
            hdrs = {"Authorization": f"Bearer {spec.api_key}"} if spec.api_key else {}
            data = router._http_json(
                url,
                {"model": spec.model, "max_tokens": 3600, "temperature": 0.0, "messages": [{"role": "user", "content": prompt_txt}]},
                hdrs,
                timeout=120.0,
            )
            txt = data["choices"][0]["message"]["content"]
        parsed = _extract_json_object(txt)
        if not parsed:
            raise RuntimeError(f"Модель не вернула валидный JSON: {txt[:300]}")
        return parsed

    print(f"Запуск ДО Харнесса на {provider_id} ({model_name})...")
    ans_b = _query_raw_json(p_before)
    print(f"Запуск ПОСЛЕ Харнесса (+ NOUS) на {provider_id} ({model_name})...")
    ans_a = _query_raw_json(p_after)

    sc_b = score_42_condition("before_harness", ans_b, plan["sqe_ground_truth"])
    sc_a = score_42_condition("after_nous_harness", ans_a, plan["sqe_ground_truth"])
    print(json.dumps({"model": model_name, "before_harness": sc_b, "after_nous_harness": sc_a}, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="NOUS-Bench & 5 External Benchmarks CLI")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--finalize", action="store_true")
    parser.add_argument("--finalize-matrix", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--self-check", action="store_true")
    parser.add_argument("--run-api", action="store_true", help="Прогнать любую внешнюю API-модель (Claude, GPT, Ollama) До и После")
    parser.add_argument("--provider", type=str, default="anthropic-api")
    parser.add_argument("--model", type=str, default="claude-sonnet-4-5")
    parser.add_argument("--api-key", type=str, default="")
    parser.add_argument("--base-url", type=str, default="")
    args = parser.parse_args()

    if args.run_api:
        run_live_external_api_model(args.provider, args.model, args.api_key, args.base_url)
        return
    if args.plan:
        save_plan()
        p2 = build_before_after_plan()
        print(json.dumps(p2, ensure_ascii=False, indent=2))
        return
    if args.self_check:
        print(json.dumps(run_quick_local_self_check(), ensure_ascii=False, indent=2))
        return
    if args.finalize:
        finalize_saved_results()
        _print_matrix_and_scoreboard()
        return
    if args.finalize_matrix:
        finalize_matrix()
        print(json.dumps(verify_matrix_saved(), ensure_ascii=False, indent=2))
        _print_matrix_and_scoreboard()
        return
    if args.verify:
        v1 = verify_saved()
        v2 = verify_matrix_saved() if (OUT_MULTI / "matrix_results.json").exists() else {"verified": True}
        out = {"chb100_3gen": v1, "matrix_3models_6benches": v2, "verified": bool(v1["verified"] and v2["verified"])}
        print(json.dumps(out, ensure_ascii=False, indent=2))
        if not out["verified"]:
            raise SystemExit(1)
        return

    _print_matrix_and_scoreboard()


if __name__ == "__main__":
    main()
