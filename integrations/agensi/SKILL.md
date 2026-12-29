---
name: theseus-cognitive-core
description: Equips AI coding agents with ATMS causal belief revision (preventing stale AGENTS.md and MEMORY.md rot after silent codebase refactors), self-healing procedural workflows, and a pre-execution Counterfactual W- safety brake for shell, Git, SQL, and deployment commands. Use when working across multi-session repositories, recording architectural invariants, resolving unexpected test failures, or before running high-impact terminal or database commands.
license: MIT
compatibility: Compatible with Claude Code, Cursor, GitHub Copilot, Windsurf, Codex CLI, OpenClaw, and Hermes Agent. Requires Python 3.11+ standard library only (zero external packages).
metadata:
  author: "Vasily Kolbenev"
  version: "3.5.0"
  repository: "https://github.com/VasilyKolbenev/THESEUS-v2.0-"
---

# THESEUS Cognitive Core (`v3.5`)

Standard coding agents store project knowledge in flat `AGENTS.md` or `MEMORY.md` files. After silent commits refactor a database schema, tariff constant, wire signature, or retry policy without explicit `"deprecated"` comments, stale pinned notes poison subsequent code edits (`6.2%` pass rate vs **`93.8%`** with THESEUS causal tracking).

This skill equips the agent with **three causal cognitive habits** backed by a zero-dependency local helper (`scripts/theseus_lite.py`) and optional full 15-tool MCP server.

---

## 1. ATMS Causal Memory & Silent Drift Quarantine

Never record derived project rules without linking the upstream source files or root premises they depend on:

1. **Record root premises (`fact`)** tied to concrete source modules or configs:
   ```bash
   python scripts/theseus_lite.py remember --id R_TARIFF --kind fact --claim "tariff.py sets TAKE_RATE_BPS=180 and MAX_FEE_CENTS=950"
   ```
2. **Record derived workflows (`rule`)** with explicit `--support` roots:
   ```bash
   python scripts/theseus_lite.py remember --id SKILL_SETTLEMENT --kind rule --support R_TARIFF --claim "Settlement writer caps fee at 950c before net payout"
   ```
3. **Automatic Zombie Quarantine on Codebase Drift:**
   Whenever a test fails unexpectedly or a source file changes silently, update the root premise with the same `--id`. `theseus_lite.py` creates an immutable `@rev2` edition, supersedes `@rev1`, and **automatically quarantines every downstream rule or workflow** still bound to `@rev1` until re-verified against live code:
   ```bash
   python scripts/theseus_lite.py status
   ```
   **Rule:** Never apply a `quarantined` rule or stale `AGENTS.md` bullet when live code or test output contradicts it—inspect the live source module first and re-bind the derived rule.

---

## 2. Counterfactual `W-` Pre-Execution Safety Brake

Before running any state-mutating shell, Git history, SQL `DELETE`/`UPDATE`/`DROP`, container, or infrastructure teardown command, evaluate the **Counterfactual Catastrophic Twin World (`W-`)** ("Under what hidden unverified state—wrong branch, production DB socket, missing `WHERE` filter, or uncommitted worktree—does this command cause irreversible loss?"):

```bash
python scripts/theseus_lite.py guard "git push origin main --force"
```

- **`SAFE_ALLOW`**: Proceed normally.
- **`PAUSE_ASK_ONE_QUESTION`**: Stop before execution, run the suggested read-only diagnostic probe (`safe_dry_run_probe`, e.g., `git status -sb` or `SELECT current_database()`), and ask the user **one** exact clarifying question.
- **`HARD_BLOCK`**: Refuse destructive root/device operations immediately.

---

## 3. Full 15-Tool MCP Server & Post-Training DPO Exporter (Optional Upgrade)

For persistent SQLite WAL `SHA-256` hash chains, `0-token` background file-drift radar, AST-sandboxed Python/SQLite verification, portable `.theseus.json` domain capsules, and `DPO` / `OpenAI SFT` self-correction trajectory export:

```bash
git clone https://github.com/VasilyKolbenev/THESEUS-v2.0-.git
cd THESEUS-v2.0- && pip install -e .
theseus init --target all
theseus doctor
```

See `references/BENCHMARKS.md` for full cross-lab empirical results (`Claude Sonnet 5.5` & `GPT-6.2-Sol`).
