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
    from theseus.agent import TheseusAutonomousAgent, WorkspaceToolbox, run_doctor
    from theseus.capsules import export_v3_capsule, install_v3_capsule, verify_capsule_document
    from theseus.cognition import CounterfactualRehearsalEngine, PredictiveDissonanceEngine
    from theseus.daemon import CounterfactualCommandGuard, TheseusLiveDaemon
    from theseus.sdk import CognitiveHarness, TheseusHarness
    from theseus.skills import AutoATMSExtractor, CausalSkill, CausalSkillRegistry
    from theseus.trajectories import CognitiveTrajectoryExporter

__version__ = "3.5.0"
__all__ = [
    "TheseusHarness",
    "CognitiveHarness",
    "TheseusAutonomousAgent",
    "WorkspaceToolbox",
    "run_doctor",
    "CognitiveTrajectoryExporter",
    "PredictiveDissonanceEngine",
    "CounterfactualRehearsalEngine",
    "AutoATMSExtractor",
    "CausalSkill",
    "CausalSkillRegistry",
    "CounterfactualCommandGuard",
    "TheseusLiveDaemon",
    "export_v3_capsule",
    "install_v3_capsule",
    "verify_capsule_document",
    "__version__",
]


def __getattr__(name: str):
    if name in ("TheseusHarness", "CognitiveHarness"):
        from theseus import sdk
        return getattr(sdk, name)
    if name in ("TheseusAutonomousAgent", "WorkspaceToolbox", "run_doctor"):
        from theseus import agent
        return getattr(agent, name)
    if name == "CognitiveTrajectoryExporter":
        from theseus import trajectories
        return getattr(trajectories, name)
    if name in ("PredictiveDissonanceEngine", "CounterfactualRehearsalEngine"):
        from theseus import cognition
        return getattr(cognition, name)
    if name in ("AutoATMSExtractor", "CausalSkill", "CausalSkillRegistry"):
        from theseus import skills
        return getattr(skills, name)
    if name in ("CounterfactualCommandGuard", "TheseusLiveDaemon"):
        from theseus import daemon
        return getattr(daemon, name)
    if name in ("export_v3_capsule", "install_v3_capsule", "verify_capsule_document"):
        from theseus import capsules
        return getattr(capsules, name)
    raise AttributeError(f"module 'theseus' has no attribute {name!r}")
