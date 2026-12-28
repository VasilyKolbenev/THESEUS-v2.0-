"""NOUS 6.0 · Living Noetic Harness around interchangeable LLM cortices.

Implements the complete hybrid cognitive state vector from NOUS-4.md:
    X_t = (z_t, W_t, S_t, M_t, G_t, A_t, B_t, theta_t)
with epistemic provenance (64B), Perry echo/source monitoring (25),
skeptic hypothesis-misspecification detection (77-79), sleep consolidation (10-11),
and live cortex hot-swapping across local ONNX and external LLM APIs.
"""

from .core import (
    AblationGates,
    BudgetConfig,
    CognitiveState,
    EchoAlert,
    GlobalWorkspace,
    HypothesisItem,
    IntentionItem,
    MemoryCapsule,
    SelfModel,
    WorldModel,
    advance_idle_flow,
    compete_workspace,
    detect_domain,
    detect_echo,
    sleep_consolidate,
)
from .tools import ToolReceipt, available_tools_spec, execute_tool

__all__ = [
    "AblationGates",
    "BudgetConfig",
    "CognitiveState",
    "EchoAlert",
    "GlobalWorkspace",
    "HypothesisItem",
    "IntentionItem",
    "MemoryCapsule",
    "SelfModel",
    "WorldModel",
    "ToolReceipt",
    "advance_idle_flow",
    "available_tools_spec",
    "compete_workspace",
    "detect_domain",
    "detect_echo",
    "execute_tool",
    "sleep_consolidate",
]
