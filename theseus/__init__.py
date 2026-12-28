"""THESEUS · Cognitive Harness around interchangeable LLMs.

Named after the Ship of Theseus: every plank (outdated belief) and even the engine
(Claude, GPT, Gemini, Qwen) can be replaced over years of operation while causal
memory lineage, empirical calibration, and epistemic continuity remain intact.

Quickstart:
    from theseus import TheseusHarness

    th = TheseusHarness(bio_id="theseus-core", db_path="runtime/theseus.sqlite")
"""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from theseus.cognition import CounterfactualRehearsalEngine, PredictiveDissonanceEngine
    from theseus.sdk import CognitiveHarness, TheseusHarness

__version__ = "2.0.0"
__all__ = [
    "TheseusHarness",
    "CognitiveHarness",
    "PredictiveDissonanceEngine",
    "CounterfactualRehearsalEngine",
    "__version__",
]


def __getattr__(name: str):
    if name in ("TheseusHarness", "CognitiveHarness"):
        from theseus import sdk
        return getattr(sdk, name)
    if name in ("PredictiveDissonanceEngine", "CounterfactualRehearsalEngine"):
        from theseus import cognition
        return getattr(cognition, name)
    raise AttributeError(f"module 'theseus' has no attribute {name!r}")
