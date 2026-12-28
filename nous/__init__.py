"""THESEUS (ex-NOUS) · Epistemic & Cognitive Harness around interchangeable LLMs.

Embeddable SDK usage:
    from theseus import TheseusHarness
    # Backward-compatible alias:
    from nous import CognitiveHarness, TheseusHarness
"""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from nous.sdk import CognitiveHarness
    from theseus.sdk import TheseusHarness

__version__ = "2.0.0"
__all__ = ["TheseusHarness", "CognitiveHarness", "__version__"]


def __getattr__(name: str):
    if name == "CognitiveHarness":
        from nous.sdk import CognitiveHarness
        return CognitiveHarness
    if name == "TheseusHarness":
        from theseus.sdk import TheseusHarness
        return TheseusHarness
    raise AttributeError(f"module 'nous' has no attribute {name!r}")
