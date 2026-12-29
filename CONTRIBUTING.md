# Contributing to THESEUS

Thank you for helping advance **THESEUS** — the zero-dependency Cognitive Harness for long-horizon autonomous AI agents.

## Core Engineering Principles

1. **Zero Mandatory Runtime Dependencies:** Keep core `theseus/` and `nous/` runnable on pure Python 3.11+ standard library (`sqlite3`, `ast`, `hashlib`, `urllib`, `subprocess`, `unittest`). Optional accelerators (such as `onnxruntime`) belong strictly under `[project.optional-dependencies]`.
2. **Single-Switch Scientific Fairness:** Every benchmark comparing THESEUS against flat `MEMORY.md` / `AGENTS.md` or standard ReAct agents must hold model, tools, token/character budget, and final task prompt constant, and include a deterministic `SHA-256` offline `--verify` replay.
3. **Immutable Audit Boundaries:** Do not alter frozen historical baselines (`nous/harness/{core,proprioception,orthogonal,immune_dag,theseus,volition,roadmap100}.py` verified by `freeze97.json`) or the independent audit suite in `review-2026-12-28/`.
4. **Zero Private Telemetry or Secret Leakage:** All `.theseus.json` capsules and `theseus export-trajectories` JSONL exports must pass `scrub_secrets()` and contain `0` private environment variables.

## Local Verification Before Opening a PR

Run the full offline verification suite (requires **0 API keys** and **0 network calls**):

```bash
pip install -e .
python -B -X utf8 -m theseus doctor --no-ollama-probe
python -B -X utf8 -m unittest discover -s tests -p test_harness6.py -v
python -B -X utf8 -m theseus.arena30 --verify
python -B -X utf8 -m theseus.repo_gym --verify
python -B -X utf8 -m theseus.bench --verify
python -B -X utf8 theseus_mcp.py --self-test
python -B -X utf8 review-2026-12-28/probe.py .
python -B -X utf8 review-2026-12-28/audit.py .
```
