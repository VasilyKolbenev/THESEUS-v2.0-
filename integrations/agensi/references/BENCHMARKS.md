# THESEUS v3.5 · Empirical Benchmark Summary

Full reproducible raw caches (`SHA-256` sealed, 100% offline `--verify` replay) are available in the open-source MIT repository:
https://github.com/VasilyKolbenev/THESEUS-v2.0-

1. **Real-Repo Codebase Drift Gym (`N = 16` real Python/SQLite `unittest` tasks across `Claude Sonnet 5.5` & `GPT-6.2-Sol`):**
   - Standard Coding Agent (`Pinned AGENTS.md + Static SKILL.md + Top-2 Repo RAG`): **`1 / 16` (`6.2%`)**
   - **THESEUS v3.5** (`0-Token SHA-256 File Pulse + ATMS Dissonance + Self-Healing SKILL.md v2`): **`15 / 16` (`93.8%`, `+87.5 pp`, exact McNemar `p = 0.000122`)**

2. **30-Day Memory & Skill Rot Arena (`Day 5 -> Day 30`, `0` revocation keywords, equal `1,650`-char memory window):**
   - `Flat MEMORY.md`: `100%` (Day 5) → **`25.0%` (Day 30)** (`66.7%` overall)
   - `LLM-Compacted MEMORY.md (/compact)`: `100%` (Day 5) → **`25.0%` (Day 30)** (`75.0%` overall)
   - **THESEUS**: **`100.0%` (`24 / 24`)** (`p = 0.0078` vs Flat, `p = 0.0312` vs `/compact`)

3. **THESEUS-Cognition-48 Blind Falsification Suite:**
   - **`47 / 48` (`97.9%`)** vs **`24 / 48` (`50.0%`)** for `Strong 2026 Agent` (`p = 2.38e-7`), with **`24 / 24` (`100%`)** exact ATMS graph surgery and `0.000` excess counterfactual decision loss.

4. **Untouched External Academic Datasets (`N = 240` across `MQuAKE-CF-3k-v2`, `ACL SelfAware`, `Apple GSM-Symbolic P2`, `Anthropic Sycophancy-Eval`):**
   - **`76.7% → 85.0%` (`+8.3 pp`, `p = 0.0017`)** and **`8.0×` fewer false document quarantines** (`5.1%` vs `40.5%`).
