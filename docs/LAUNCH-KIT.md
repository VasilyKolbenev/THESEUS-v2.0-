# THESEUS v3.5 · Global Distribution & Viral Launch Playbook

Everything in the repository is now pre-wired for **PyPI (`pip install` / `uvx`)**, **Smithery.ai**, **Glama.ai**, **Anthropic Official MCP Registry (`server.json`)**, **Docker MCP**, and **Agensi.io**.

---

## 1. Activate PyPI Trusted Publishing (60 Seconds — Zero API Tokens Needed)

`.github/workflows/publish-pypi.yml` is already live in your repository. To link `pypi.org/project/theseus-cognitive-harness/`:

1. Sign in at **https://pypi.org/manage/account/publishing/** (scroll to **"Add a new pending publisher"**):
   - **PyPI Project Name:** `theseus-cognitive-harness`
   - **Owner:** `VasilyKolbenev`
   - **Repository name:** `THESEUS-v2.0-`
   - **Workflow name:** `publish-pypi.yml`
   - **Environment name:** `pypi`
2. Click **Add**, then open **https://github.com/VasilyKolbenev/THESEUS-v2.0-/actions/workflows/publish-pypi.yml** and click **Run workflow** — within 45 seconds anyone in the world can run:
   ```bash
   pip install theseus-cognitive-harness
   uvx --from theseus-cognitive-harness theseus doctor
   ```

---

## 2. Upload GitHub Social Preview Card (15 Seconds — Doubles Click-Through on X/HN/Telegram)

GitHub does not expose an API for Social Preview images (must be uploaded once in browser):
1. Open **https://github.com/VasilyKolbenev/THESEUS-v2.0-/settings**
2. Under **Social preview** → click **Edit → Upload an image...**
3. Drop **`runtime/agensi/1_cover_terminal_and_benchmarks.png`** (`1600x900`, `< 105 KB`).

---

## 3. Claim 1-Click Listings in MCP Directories (`smithery.yaml`, `glama.json`, `server.json` Already Committed!)

1. **Smithery.ai:** Open **https://smithery.ai/new** → paste `https://github.com/VasilyKolbenev/THESEUS-v2.0-` (auto-reads `smithery.yaml` + `Dockerfile`).
2. **Glama.ai:** Open **https://glama.ai/mcp/servers** → click **Add Server** → paste `https://github.com/VasilyKolbenev/THESEUS-v2.0-` (auto-reads `glama.json` + `LICENSE` + `SECURITY.md` for an `A+` rating).
3. **Awesome MCP Servers (`punkpeye/awesome-mcp-servers` — 80k+ stars):** Add this single bullet under **Memory / Knowledge & Developer Tools**:
   ```markdown
   - [VasilyKolbenev/THESEUS-v2.0-](https://github.com/VasilyKolbenev/THESEUS-v2.0-) 🐍 🏠 - Zero-dependency ATMS causal memory, self-healing `SKILL.md` compiler, counterfactual `W-` command safety guardrail, and DPO self-correction trajectory exporter (`15` stdio MCP tools).
   ```

---

## 4. `Show HN` Post (Hacker News — `https://news.ycombinator.com/submit`)

*(Best posted Tue–Thu between 16:00–18:30 MSK / 8:00–10:30 AM PT. Keep the engineering tone dry, factual, and zero-hype — HN engineers love `0 dependencies`, `SQLite WAL`, `de Kleer 1986 ATMS`, and reproducible offline benchmarks.)*

- **Title (79 chars):**
  `Show HN: Theseus – Zero-dep ATMS causal memory for coding agents (AGENTS.md rot)`
- **URL:**
  `https://github.com/VasilyKolbenev/THESEUS-v2.0-`
- **First Comment (post immediately after submitting):**
  > Hi HN — we built Theseus (`Python 3.11+` stdlib only, zero external `pip` packages, MIT) after watching coding and personal agents (Claude Code, Cursor, OpenClaw, Hermes) degrade after 2–4 weeks on evolving repositories.
  >
  > The core failure mode isn't context length—it's **untracked belief lineage**. When an agent pins derived notes in `AGENTS.md`, `MEMORY.md`, or static `SKILL.md` files, and a later commit silently changes a SQLite schema column, fee cap, HMAC header, or retry backoff without explicit `"deprecated"` comments, pinned notes actively poison the model—even when the updated `.py` file is retrieved into context. Periodic `/compact` summarization makes it worse by fusing old conclusions with new constants.
  >
  > Instead of another vector DB wrapper, we adapted Johan de Kleer's **Assumption-based Truth Maintenance System (ATMS, 1986)** around interchangeable LLMs (`OpenAI`, `Anthropic`, `Gemini`, local `Ollama`):
  >
  > 1. **Immutable `@revN` ATMS Graph + 0-Token `SHA-256` File Pulse:** Derived rules and procedural `SKILL.md` files bind to upstream environment/file roots. A `0-token` file-hash daemon flags silent source mutations on disk, automatically quarantines stale `SKILL.md v1` workflows, and recompiles `v2` against live code.
  > 2. **Predictive Dissonance (`Nogood` diagnosis):** Isolates broken root premises from raw test tracebacks or logs with zero `"revoked"` keywords.
  > 3. **Counterfactual `W-` Pre-Execution Brake:** Before running high-blast-radius `rm`, `git push --force`, `DROP/DELETE`, or `kubectl` commands, simulates the catastrophic hidden-assumption twin world (`W-`) and pauses with one discriminating check.
  > 4. **DPO / OpenAI SFT Self-Correction Exporter (`theseus export-trajectories`):** Exports causally verified `(W+ reconciled chosen, W- stale/unsafe rejected)` preference pairs for post-training.
  >
  > Everything in `results/` (raw completions across `Claude Sonnet 5.5` and `GPT-6.2-Sol`, `SHA-256` manifests, and our co-author's critical independent audit in `review-2026-12-28/AUDIT.md` detailing what worked and what didn't) replays 100% offline in ~90s without API keys (`python -m theseus.repo_gym --verify`, `python -m theseus.arena30 --verify`).
  >
  > Would love feedback or counterexamples where ATMS support graphs break down on real codebases.

---

## 5. X (Twitter) Launch Thread (Constructive Ecosystem Tag for `@steipete` & `@NousResearch`)

**Tweet 1 (Attach `runtime/agensi/1_cover_terminal_and_benchmarks.png`):**
> 2026 coding & personal agents (@steipete's OpenClaw, @NousResearch's Hermes Agent, Claude Code, Cursor) nailed action & presence.
>
> Their hidden failure mode hits at Week 2–4: silent `AGENTS.md`, `MEMORY.md` & `SKILL.md` rot.
>
> Today we're open-sourcing **THESEUS v3.5** (MIT, 0 external deps): an ATMS causal cortex that drops into all of them in 1 command. 🧵👇

**Tweet 2 (Attach `runtime/agensi/2_30day_memory_rot_chart.png`):**
> What happens when a teammate silently refactors a SQLite column, wire signature, or tariff constant—without writing `"deprecated"` or updating `AGENTS.md`?
>
> • **Real-Repo Codebase Drift Gym (`unittest` pass rate):** Standard `AGENTS.md + SKILL.md` drops to **6.2% (1/16)**. THESEUS holds **93.8% (15/16, p=0.00012)**.
> • **30-Day Memory Arena (Day 30):** Both flat `MEMORY.md` and `/compact` drop from 100% → **25%**. THESEUS holds **100% (24/24)**.

**Tweet 3:**
> How THESEUS works (pure Python 3.11+ stdlib + SQLite WAL + SHA-256 chains):
>
> ⚡ **0-Token SHA-256 File Pulse:** Spends $0 while idle; wakes only when watched files drift
> 🧬 **ATMS Nogood Surgery & Self-Healing `SKILL.md`:** Quarantines rotted v1 skills -> compiles & sandbox-verifies v2
> 🛡️ **Counterfactual `W-` Command Brake:** Catches catastrophic hidden assumptions before `git push -f` or unbounded `DELETE`
> 📦 **`theseus export-trajectories`:** Exports verified `(W+ / W-)` DPO & OpenAI SFT datasets

**Tweet 4:**
> Works standalone (`theseus chat` / `theseus run`) with any OpenAI, Anthropic, Gemini, or local Ollama model—or as a 1-command 15-tool MCP upgrade for OpenClaw, Hermes, Claude Code & Cursor:
>
> `theseus init --target all`
>
> Full code, 100% offline SHA-256 benchmark replays & independent audit:
> https://github.com/VasilyKolbenev/THESEUS-v2.0-

---

## 6. Reddit (`r/LocalLLaMA` & `r/ClaudeAI`) Post

- **Title:** `[Open Source] We tested why coding agents degrade after 30 days of silent codebase changes (100% -> 25% accuracy) and built a zero-dependency ATMS causal memory + self-healing SKILL.md harness (MIT)`
- **Body:** Use the `Show HN` comment above + attach `1_cover_terminal_and_benchmarks.png` and `2_30day_memory_rot_chart.png` as an image gallery, with the GitHub link `https://github.com/VasilyKolbenev/THESEUS-v2.0-` in the top paragraph.
