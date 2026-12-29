# Security Policy

## Architectural Security Guarantees

THESEUS executes untrusted numerical/logical witnesses and causal skill probes under strict OS and C-API isolation (see [REDTEAM-AUDIT.md](REDTEAM-AUDIT.md) for full details):

1. **Sandboxed Python Verifier (`nous/frontier7/auto_oracle.py`):**
   - Disabled by default inside `wrap_call()` unless explicitly opted in (`enable_code_verification=True`) or `--disable-code-exec` is omitted on `theseus_mcp.py`.
   - Enforces a strict `ALLOWED_AST_NODES` whitelist (no `import`, no dunder attribute traversal `__subclasses__` / `__globals__`, bounded exponentiation and sequence allocation).
   - Executes inside a fresh OS child process with stripped environment variables (`env={}` / minimal OS system root) so `.env.local` and API keys are unreachable, with a hard `4.0s` wall-clock timeout.
2. **In-Memory SQLite Verifier:**
   - Enforces `sqlite3.Connection.set_authorizer` blocking `ATTACH`, `PRAGMA`, file I/O, and loadable extensions, plus a `250,000`-opcode VM progress handler cap.
3. **Workspace Path Jailing & Counterfactual `W-` Shell Guardrail (`theseus/agent.py`, `theseus/daemon.py`):**
   - `WorkspaceToolbox` resolves and rejects any path escaping `workspace_dir`.
   - Every shell command invoked by `TheseusAutonomousAgent` passes through `CounterfactualCommandGuard` (`HARD_BLOCK` on root/device wipes & fork bombs; `PAUSE_ASK_ONE_QUESTION` on `rm -rf`, `git push --force`, `git reset --hard`, unbounded `DELETE/UPDATE`, `DROP TABLE`, `kubectl delete`, and `terraform destroy`).

## Reporting a Vulnerability

Please report security issues privately via GitHub Security Advisories on [VasilyKolbenev/THESEUS-v2.0-](https://github.com/VasilyKolbenev/THESEUS-v2.0-/security/advisories) rather than opening a public issue. Include a minimal reproduction script and affected Python/OS version.
