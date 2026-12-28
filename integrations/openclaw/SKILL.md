---
name: theseus-cognitive-cortex
description: Upgrades OpenClaw with THESEUS v3.0 ATMS causal memory, predictive dissonance belief revision (zero revocation keywords), self-healing causal skills, and counterfactual command guardrails.
version: 3.0.0
---

# THESEUS v3.0 · Cognitive Cortex Bridge for OpenClaw

Flat append-only `MEMORY.md` and `memory/YYYY-MM-DD.md` files accumulate stale derived rules ("zombie instructions") after 2–4 weeks of silent API, config, or tariff changes.

Plug **THESEUS** into OpenClaw via MCP (`theseus_mcp.py`, 13 tools) or CLI (`python -m theseus`):

1. **Migrate your existing `MEMORY.md` in 1 command:**
   ```bash
   python -m theseus import-markdown ~/.openclaw/workspace/MEMORY.md --bio openclaw-main
   ```
2. **Causal Memory & Self-Healing Skills:**
   - Record facts and derived decisions via `theseus_remember` / `theseus_ingest_episode`.
   - Bind procedural skills to environment roots via `theseus_register_causal_skill` so skills automatically quarantine when watched files or upstream facts drift.
3. **Counterfactual Pre-Execution Brake:**
   - Before executing destructive terminal, git, Docker, or SQL commands, call `theseus_guard_command` (`SAFE_ALLOW` | `PAUSE_ASK_ONE_QUESTION` | `HARD_BLOCK`).
