---
name: theseus-atms-cortex
description: Upgrades Hermes Agent with THESEUS v3.0 ATMS provenance graph, predictive dissonance Nogood diagnosis, self-healing procedural skills, and 593B portable experience capsules.
version: 3.0.0
tags: [atms, memory, self-healing-skills, counterfactual, mcp]
---

# THESEUS v3.0 · Prefrontal Cortex Bridge for Hermes Agent

Connect Hermes Agent's built-in `stdio` MCP client to `theseus_mcp.py`:

```json
{
  "mcpServers": {
    "theseus": {
      "command": "python",
      "args": ["-B", "-X", "utf8", "/path/to/THESEUS-v2.0-/theseus_mcp.py"]
    }
  }
}
```

### Workflow Upgrade over Flat `~/.hermes/MEMORY.md` & Static Skills
1. **Import existing `~/.hermes/MEMORY.md`:** `python -m theseus import-markdown ~/.hermes/MEMORY.md --bio hermes-agent`
2. **Reconcile silent environment shifts (`0` revocation keywords):** call `theseus_reconcile_dissonance` whenever tool outputs contradict expected values.
3. **Self-healing skills:** call `theseus_register_causal_skill` so skills bound to drifted API/config roots automatically quarantine instead of repeating broken workflows.
4. **Counterfactual safety brake:** call `theseus_guard_command` before irreversible shell/git/SQL mutations.
