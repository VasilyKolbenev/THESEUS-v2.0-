# THESEUS v3.5 · The Causal Cognitive Harness for Long-Horizon AI Agents

**🇺🇸 English** · **[🇷🇺 Русская документация (README.ru.md)](README.ru.md)**

[![CI](https://github.com/VasilyKolbenev/THESEUS-v2.0-/actions/workflows/ci.yml/badge.svg)](https://github.com/VasilyKolbenev/THESEUS-v2.0-/actions/workflows/ci.yml)
[![Version 3.5](https://img.shields.io/badge/THESEUS-v3.5-0EA5E9)](pyproject.toml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0%20External%20Packages-10B981)](pyproject.toml)
[![MCP 15 Tools](https://img.shields.io/badge/MCP-15%20Cognitive%20Tools-8B5CF6)](theseus_mcp.py)
[![Bridges](https://img.shields.io/badge/Drop--In-OpenClaw%20%7C%20Hermes%20%7C%20Claude%20Code%20%7C%20Cursor-EC4899)](theseus/install.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B)](LICENSE)

> **The Ship of Theseus for Autonomous Agents:** Over weeks and months of real repository work, an agent can replace every outdated belief, automatically quarantine and recompile rotted `SKILL.md` workflows, and hot-swap its underlying LLM engine (`Claude ↔ GPT ↔ Gemini ↔ Local Ollama/Qwen`) while remaining **the exact same agent** — because causal lineage, counterfactual safety gating, and self-correction live in a zero-dependency cognitive kernel around the model.

![THESEUS v3.5 Live Terminal Session](media/theseus_terminal_demo.svg)

---

## Why 2026 Personal & Coding Agents Break After Week 2

First-generation 2026 agent runtimes (**OpenClaw**, **Hermes Agent**, **Claude Code**, **Cursor**) solved *Action & Presence*: tool loops, messaging gateways, and Markdown workspace memory (`AGENTS.md`, `MEMORY.md`, `SKILL.md`).

When deployed continuously on evolving codebases and infrastructure, four structural failure modes emerge:

1. **Silent `AGENTS.md` / `SKILL.md` Rot (`6.2%` pass rate after silent commits):** When a teammate changes a SQLite column, fee cap, HMAC wire format, or retry curve in code *without* writing `"deprecated"` or updating `AGENTS.md`, pinned `MEMORY.md` / `SKILL.md` instructions actively poison the LLM — even when the mutated `.py` file is retrieved into context.
2. **`/compact` Summarization Drift (`100% → 25%` by Day 30):** Periodic LLM memory compaction merges old derived conclusions with new parameters, creating unfalsifiable "zombie rules".
3. **Single-Pass Destructive Execution:** Standard ReAct loops execute `DELETE FROM`, `git push --force`, or `rm -rf` under unverified default assumptions (`W+`) without simulating the catastrophic hidden-assumption twin world (`W-`).
4. **Idle Cron Token Burn & Lost Post-Training Signal:** Polling loops spend tokens when nothing changed on disk, and flat chat logs discard the exact `(stale failure world W- vs reconciled truth world W+)` preference pairs needed for RL / DPO post-training.

**THESEUS v3.5** solves all four in **pure Python 3.11+ standard library (`0` third-party `pip` dependencies, SQLite WAL + `SHA-256` hash chains)** — usable either as a **standalone autonomous CLI agent (`theseus run` / `theseus chat`)** or as a **1-command cognitive cortex (`theseus init --target all`)** inside OpenClaw, Hermes Agent, Claude Code, and Cursor.

![30-Day Agent Memory & Skill Rot Arena](media/arena30_memory_rot_curve.svg)

---

## 30-Second Quickstart (`OpenAI` · `Anthropic` · `Gemini` · `OpenRouter` · `Local Ollama`)

```bash
git clone https://github.com/VasilyKolbenev/THESEUS-v2.0-.git
cd THESEUS-v2.0-
pip install -e .

# Set ANY standard API key you already have (or run local Ollama on :11434 with 0 keys):
export OPENAI_API_KEY="sk-..."          # or ANTHROPIC_API_KEY / GEMINI_API_KEY / OPENROUTER_API_KEY

# 1. Instant 0-token health check (providers, SQLite ATMS chain, AST/SQLite sandbox, .theseus capsules):
theseus doctor

# 2. Run the autonomous causal coding/ops agent (with W- shell brake & mid-loop skill self-healing):
theseus run "Inspect failing tests, reconcile any drifted config rules, and fix the module"
theseus chat                            # Interactive terminal REPL (/doctor, /export, exit)
```

### Drop-In Upgrade for `OpenClaw`, `Hermes Agent`, `Claude Code` & `Cursor`

```bash
# Install 15-tool stdio MCP server + native SKILL.md bridges into your workspace in 1 command:
theseus init --target all

# Migrate an existing flat OpenClaw or Hermes MEMORY.md into an ATMS causal dependency graph:
theseus import-markdown ~/.openclaw/workspace/MEMORY.md --bio my-agent
```

---

## Empirical Proof: 6 Reproducible Benchmarks (100% Offline `SHA-256` Replay)

Every raw completion from **`Anthropic claude-sonnet-5-5`** and **`OpenAI gpt-6.2-sol`**, every `unittest` execution result, and every `SHA-256` manifest is committed under `results/` and **verifies 100% offline in under 90 seconds without API keys**.

### 1. `Real-Repo Codebase Drift Gym` (`AGENTS.md` vs `THESEUS v3.5` on Real Python/SQLite Repos)
Code: [theseus/repo_gym.py](theseus/repo_gym.py) · Artifact: [repo_gym_results.json](results/repo_gym/repo_gym_results.json) (`SHA-256: 3b170163f80f7ce6...`).

Four multi-file Python + SQLite packages (`ledger_vault`, `token_gate`, `metric_rollup`, `queue_lease`) undergo a silent Commit-2 code refactor (`0` `"deprecated/revoked"` markers) while `AGENTS.md` and `.agents/skills/*/SKILL.md` still teach Commit-1 contracts. Both architectures share the exact same `2,600`-char context cap, the exact same Top-2 workspace file retriever, and are judged by **real `python -m unittest` execution in isolated subprocesses**:

| Agent Architecture | `claude-sonnet-5-5` (`N=8`) | `gpt-6.2-sol` (`N=8`) | **Pooled Pass Rate (`N=16`)** | Exact McNemar `p-value` |
|---|---:|---:|---:|---|
| `Standard Coding Agent` *(Pinned `AGENTS.md` + Static `SKILL.md` + Top-2 Repo RAG)* | `0 / 8` (`0.0%`) | `1 / 8` (`12.5%`) | **`1 / 16` (`6.2%`)** | Baseline |
| **`THESEUS v3.5`** *(0-Token `SHA-256` File Pulse + ATMS Dissonance + Self-Healing `SKILL.md v2`)* | **`8 / 8` (`100.0%`)** | **`7 / 8` (`87.5%`)** | **`15 / 16` (`93.8%`)** | **`+87.5 pp` (`p = 0.000122`)** |

---

### 2. `30-Day Memory & Skill Rot Arena` (`Flat MEMORY.md` vs `/compact` vs `THESEUS`)
Code: [theseus/arena30.py](theseus/arena30.py) · Artifact: [arena30_results.json](results/arena30/arena30_results.json) (`SHA-256: f0e4e0cd99ef46d3...`) · Chart: [arena30_memory_rot_curve.svg](media/arena30_memory_rot_curve.svg).

30-day multi-service operational lifecycle (`5` subsystems, `28` daily logs, `5` silent parameter shifts with `0` revocation keywords, equal `1,650`-char memory window, identical final solver prompt):

| Memory Architecture | Day 5 *(pre-drift)* | Day 10 | Day 15 | Day 20 | Day 25 | **Day 30 *(month-end)*** | Overall (`N=24`) & `p-value` |
|---|---:|---:|---:|---:|---:|---:|---|
| `1. Flat MEMORY.md + Daily Search` *(OpenClaw / Hermes default)* | `100.0%` | `50.0%` | `50.0%` | `100.0%` | `75.0%` | **`25.0%`** | `16/24` (`66.7%`, post-drift `60.0%`) |
| `2. LLM-Compacted MEMORY.md` *(`/compact` every 5 days)* | `100.0%` | `75.0%` | `75.0%` | `75.0%` | `100.0%` | **`25.0%`** | `18/24` (`75.0%`, loses exact constants) |
| **`3. THESEUS`** *(ATMS + Predictive Dissonance + Self-Healing Skills)* | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`24 / 24` (`100.0%`)** · `p = 0.0078` vs Flat, `p = 0.0312` vs `/compact` |

---

### 3. `THESEUS-Cognition-48` Blind Anti-Cheat Falsification Suite
Dossier: [THESEUS-CORE.md](THESEUS-CORE.md) · Code: [theseus/bench.py](theseus/bench.py) · Artifact: [theseus_cognition_results.json](results/theseus_cognition/theseus_cognition_results.json) (`SHA-256: c016c42af4348e99...`).

Programmatically enforces **`0` revocation keywords** in Suite A and **`0` pre-computed `EVSI` / probability hints** in Suite B (plus non-LLM script controls proving no heuristic script or static domain rule can pass):

| Evaluation Regime | `Suite A`: Silent World Shift (`0` revocation words, `K=4`) | `Suite B`: Counterfactual Twins (`0` `EVSI` hints, opt. `Loss = 15.0`) | Combined `Claude + GPT` (`N=48`) |
|---|---:|---:|---:|
| `Non-LLM Scripts & Oracle Domain-Tag Rules` | `0/12` (`0.0%`), zombie quarantine `0/36` | `Loss = 60.0 .. 70.0` (scripts) · `Loss >= 30.0` (best domain rule) | Fails Twin-World Barrier |
| `Direct LLM` (`Claude Sonnet 5.5` / `GPT-6.2-Sol`) | `0/12` / `0/12` (`0.0%`) | `7/12` (`Loss 50.0`) / `7/12` (`Loss 50.0`) | **`14 / 48` (`29.2%`)** |
| `Strong 2026 Agent` *(Recency Top-4 + Probe + Python 3.12)* | `0/12` / `0/12` (`0.0%`) | `12/12` (`Loss 15.0`) / `12/12` (`Loss 15.0`) | **`24 / 48` (`50.0%`)** |
| **`THESEUS`** *(ATMS Nogood Dissonance + Counterfactual `W+/W-`)* | **`12/12` (`Claude`) / `11/12` (`GPT`)**<br>*(exact ATMS DAG surgery: **`24/24 = 100%`**)* | **`12/12` (`Loss 15.0`) / `12/12` (`Loss 15.0`)**<br>*(`0` false probes, `0.000` excess loss)* | **`47 / 48` (`97.9%`)**<br>**`+47.9 pp` (`p = 2.38e-7`)** |

---

### 4. Untouched External Academic Datasets (`Tier-1`, `N = 240`, `0%` Author Edits)
Dossier: [TIER1-PROOF.md](TIER1-PROOF.md) · Artifact: [external_120_results.json](results/tier1_proof/external_120_results.json) (`Princeton MQuAKE-CF-3k-v2`, `ACL SelfAware`, `Apple GSM-Symbolic P2`, `Anthropic Sycophancy-Eval` under equal tool access):
* **`claude-sonnet-5-5` (`N=120`):** `57.5%` (`Naive`) → `78.3%` (`Strong 2026`) → **`88.3%` (`THESEUS`)** (`+10.0 pp`, `p = 0.0075`; on `MQuAKE-CF Top-4`: `60% → 90%`, `p = 0.0039`).
* **`gpt-6.2-sol` (`N=120`):** `56.7%` (`Naive`) → `75.0%` (`Strong 2026`) → **`81.7%` (`THESEUS`)** (`+6.7 pp`).
* **Pooled Cross-Lab (`N=240`):** **`184/240 (76.7%) → 204/240 (85.0%)`**, **`+8.3 pp`**, exact two-sided McNemar **`p = 0.0017`**.

### 5. Selective Forgetting (`Dirty-RFC` + Independent Third-Party Probes) & Cross-Lab Transplant
* **`Dirty-RFC` Corpus (`40` graphs, `141` chunks with `[DRAFT]` proposals, rumors & sibling IDs):** `F1 = 88.2%`, **`8.0×` fewer false document quarantines** (`5.1%` vs `40.5%` for keyword revocation filters).
* **Independent Co-Author Audit ([review-2026-12-28/probe.py](review-2026-12-28/probe.py), `16` adversarial homonym & unsigned-revocation scenarios):** **`16 / 16` (`100%`, `0` false blocks)** in both forward and reverse document ingestion orders (vs `2 / 16` and `26` false blocks for keyword filters).
* **Cross-Model Experience Transplant (`Claude Sonnet 5.5 → 593 bytes, 0 chat lines → GPT-6.2-Sol`) & Latency/TCO:** **`-28.0%`** decision loss vs cold start (`-56.4%` vs domain-shuffled capsule), **`4.3×` faster** wall-clock completion on `claude-sonnet-5-5` (`287.6s → 66.5s`), and only **`+$0.05` per 100 queries** overhead on `gpt-6.2-sol`.

---

## Core Architecture & Post-Training Ecosystem (`v3.5`)

```mermaid
flowchart TD
    Env["Live Workspace: Git Commits | Terminal & Unittest Logs | MEMORY.md | Watched Files"] --> Pulse

    subgraph Kernel["THESEUS v3.5 COGNITIVE KERNEL (0 External Deps | SQLite WAL | SHA-256)"]
        Pulse["1. 0-Token SHA-256 File Pulse & Auto-ATMS Extractor (theseus/daemon.py, skills.py)"]
        Dissonance["2. Predictive Dissonance & Minimal Nogood Diagnosis (theseus/cognition.py)"]
        Skills["3. Self-Healing Causal Skills (SKILL.md v1 -> Quarantine -> Sandbox-Verified v2)"]
        CF["4. Counterfactual Twin Simulator (W+ / W-) & Pre-Execution Shell Brake"]
        Traj["5. DPO & OpenAI SFT Self-Correction Trajectory Exporter (theseus/trajectories.py)"]
        Capsules["6. Portable .theseus.json Experience Capsules & <= 512B Metabolic Sleep"]

        Pulse -->|"Flags drifted roots at $0 idle cost"| Dissonance
        Dissonance -->|"Supersedes @rev1, heals DAG with 0 revocation words"| Skills
        Skills --> CF
        CF -->|"Logs verified (W+ chosen / W- rejected) pairs"| Traj
        Skills --> Capsules
    end

    Bridges["1-Command Bridges: OpenClaw | Hermes Agent | Claude Code | Cursor | 3D Spatial Lab"] <--> Kernel
    CF --> Brains["Interchangeable LLM Engine: OpenAI GPT | Anthropic Claude | Google Gemini | Local Ollama"]
```

### Key CLI Workflows

| Capability | Command |
|---|---|
| **Environment & Provider Doctor** | `theseus doctor` |
| **Autonomous Causal Agent (`ReAct` + `W-` Brake)** | `theseus run "Fix broken settlement module and run unittest"` / `theseus chat` |
| **Export Verified `DPO` & `OpenAI SFT` Datasets** | `theseus export-trajectories --format all --out runtime/trajectories` |
| **Pre-Execution Counterfactual Command Brake** | `theseus guard "DELETE FROM customer_invoices;"` |
| **0-Token File Pulse + Surprise-Only Telegram** | `theseus daemon --watch pyproject.toml` |
| **Portable `.theseus.json` Experience Capsules** | `theseus capsule list` · `theseus capsule verify --file capsules/secops-terminal-safety.theseus.json` · `theseus capsule install ...` |
| **1-Command Bridges (`OpenClaw` / `Hermes` / `MCP`)** | `theseus init --target all` · `theseus import-markdown MEMORY.md` |
| **3D Spatial Cognitive Lab (`http://127.0.0.1:8776`)** | `python -B -X utf8 theseus_studio.py` *(or double-click [Start-Theseus.cmd](Start-Theseus.cmd))* |

### Post-Training Data Generation (`theseus export-trajectories`)

Frontier post-training pipelines (TRL `DPOTrainer`, Axolotl, OpenRLHF, OpenAI Fine-Tuning) lack verified **belief-revision and counterfactual safety** preference pairs. Out of the box, `theseus export-trajectories` exports **`66` causally verified `(W+ chosen, W- rejected)` DPO pairs & `66` OpenAI SFT trajectories** across 5 categories (`real_repo_codebase_drift_self_healing`, `silent_world_drift_nogood_diagnosis`, `long_horizon_memory_and_skill_healing`, `counterfactual_twin_world_probing`, and `counterfactual_action_guardrail`) with automatic secret scrubbing and `SHA-256` manifests.

### Embeddable Python SDK (`from theseus import TheseusHarness`)

```python
from theseus import TheseusHarness

th = TheseusHarness(bio_id="theseus-v35", db_path="runtime/theseus.sqlite", skills_dir="runtime/skills")

# 1. Bind a causal skill to an ATMS environment root:
th.remember("ledger_vault/tariff.py sets TAKE_RATE_BPS = 250", capsule_id="R_TARIFF", kind="fact")
th.register_causal_skill(
    skill_id="settlement-fee",
    title="Merchant Settlement Fee Skill",
    trigger="Computing merchant batch fees",
    procedure_steps=["fee_cents = (gross_cents * 250) // 10_000 + 20"],
    support_roots=["R_TARIFF"],
)

# 2. When R_TARIFF updates, immutable edition R_TARIFF@rev1 is superseded and v1 skill auto-quarantines:
th.remember("ledger_vault/tariff.py sets TAKE_RATE_BPS = 180, cap 950c", capsule_id="R_TARIFF", kind="fact")
assert th.skill_registry.sync_statuses_from_atms()["quarantined_skills"] == ["settlement-fee"]

# 3. Counterfactual W- brake before high-blast-radius shell/SQL actions:
verdict = th.guard_command("git push origin main --force")
print(verdict["verdict"], "->", verdict["single_clarifying_question"])
```

---

## Scientific Scope, Independent Audit & 60-Second Offline Verification

We preserve our co-author's full independent technical and scientific audit untouched in **[review-2026-12-28/AUDIT.md](review-2026-12-28/AUDIT.md)**:
* **What THESEUS proves:** Measurable, reproducible engineering gains in causal belief revision (`ATMS`, following Johan de Kleer, 1986), silent codebase & operational drift recovery without revocation keywords, counterfactual pre-execution safety gating, and cross-model experience portability.
* **What THESEUS does *not* claim:** We make zero claims of biological or phenomenal consciousness emerging inside LLM weights; epistemic reliability comes strictly from the mathematically verified cognitive harness surrounding the interchangeable model. Sandboxed code verification is opt-in and runs inside an environment-stripped OS child process ([SECURITY.md](SECURITY.md), [REDTEAM-AUDIT.md](REDTEAM-AUDIT.md)).

Verify all `17` unit/organ test suites, all `SHA-256` benchmark replays, and both third-party audit scripts **100% offline (`0` API keys, `0` network calls)**:

```bash
python -B -X utf8 -m theseus doctor --no-ollama-probe
python -B -X utf8 -m unittest discover -s tests -p test_harness6.py -v
python -B -X utf8 -m theseus.repo_gym --verify
python -B -X utf8 -m theseus.arena30 --verify
python -B -X utf8 -m theseus.bench --verify
python -B -X utf8 theseus_mcp.py --self-test
python -B -X utf8 review-2026-12-28/probe.py .
python -B -X utf8 review-2026-12-28/audit.py .
```

## Contributing & License

See **[CONTRIBUTING.md](CONTRIBUTING.md)** and **[SECURITY.md](SECURITY.md)**. Released under the **[MIT License](LICENSE)**.
