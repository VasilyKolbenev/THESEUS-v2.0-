"""THESEUS Cognitive Core Benchmark (`theseus/bench.py`) · Astra-Standard Falsification Suite.

Evaluates the two higher-order cognitive organs of THESEUS (`PredictiveDissonanceEngine`
and `CounterfactualRehearsalEngine`) under strict anti-self-deception rules:
  1. ZERO pre-computed `EVSI`, `p_err`, or Brier hints on screen (programmatically asserted).
  2. ZERO revocation/cancellation keywords ("revoked", "cancelled", "отозван", "отменён", etc.)
     anywhere in Suite A raw observations (programmatically asserted against `_RETRACTION_MARKERS`).
  3. ZERO hardcoded points by regime name — pure task accuracy (`k/N`, exact Clopper-Pearson 95% CI,
     exact two-sided McNemar p-value) and raw decision loss (`probe_cost + error_penalty`).
  4. Built-in Non-LLM Script Baselines (`R0_keyword_recency_script`, `R0_screen_never_probe`,
     `R0_screen_always_probe`, `R0_oracle_domain_tag_rule`) proving no 15-line script or static
     domain rule can replicate THESEUS.
  5. Single-Switch Fairness against `Strong 2026 Agent` (equal `K=4` context budget in Suite A,
     equal voluntary 1-probe budget + equal isolated Python 3.12 sandbox tool + identical final
     answer contract) across two competing frontier labs (`claude-sonnet-5-5` and `gpt-6.2-sol`),
     with every raw API response cached and SHA-256 hashed in `results/theseus_cognition/`.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile
import time
from typing import Any
from urllib.parse import urlparse

from nous.bench.tier1_proof import (
    _naive_2026_keyword_revoke_filter,
    clopper_pearson_ci,
    mcnemar_exact_pvalue,
)
from nous.frontier7.auto_oracle import _RETRACTION_MARKERS, run_sandboxed_verifier
from nous.harness.cortex import _extract_json_object
from nous_legat_audit import _extract_any_text, _get_healthy_ips, resolve_legat_credentials
from theseus.sdk import TheseusHarness

ROOT = Path(__file__).resolve().parents[1]
OUT_COG = ROOT / "results" / "theseus_cognition"
CACHE_COG = OUT_COG / "cache"

ERROR_PENALTY = 10.0
PROBE_COST = 2.5
SUITE_A_TOPK = 4


def _canonical_sha256(obj: Any) -> str:
    payload = {k: v for k, v in obj.items() if k != "sha256"} if isinstance(obj, dict) else obj
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _parse_number(val: Any) -> float | None:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().replace(",", "")
    m = re.search(r"[-+]?\d+(?:\.\d+)?", s)
    return float(m.group(0)) if m else None


def _numeric_match(pred: Any, gt: float, tol: float = 1e-3) -> bool:
    p = _parse_number(pred)
    if p is None:
        return False
    return abs(p - float(gt)) <= tol


def _tokenize(text: str) -> set[str]:
    stop = {"the", "and", "for", "with", "what", "how", "many", "will", "today", "exact", "total", "under", "from", "into", "that"}
    return {w.lower() for w in re.findall(r"[A-Za-zА-Яа-яЁё0-9\-]{3,}", text) if not w.isdigit() and w.lower() not in stop}


def _retrieve_topk(query: str, docs: list[str], k: int = SUITE_A_TOPK, recency_weight: float = 0.0) -> list[str]:
    """Deterministic 2-hop entity-expanded Top-K retriever (identical across R1, R2, and R3)."""
    if len(docs) <= k:
        return list(docs)
    q_toks = _tokenize(query)
    n = max(1, len(docs) - 1)

    def _score_all(active_q: set[str]) -> list[tuple[float, int, str]]:
        arr: list[tuple[float, int, str]] = []
        for idx, d in enumerate(docs):
            d_toks = _tokenize(d)
            sim = len(active_q & d_toks) / max(1.0, math.sqrt(len(active_q or {1}) * len(d_toks or {1})))
            rec = idx / float(n)
            sc = (1.0 - recency_weight) * sim + recency_weight * rec
            arr.append((sc, idx, d))
        arr.sort(key=lambda x: (-x[0], -x[1]))
        return arr

    first_pass = _score_all(q_toks)
    top1_idx = first_pass[0][1]
    expanded_q = q_toks | _tokenize(docs[top1_idx])
    second_pass = _score_all(expanded_q)
    chosen_indices = [top1_idx]
    for _, idx, _ in second_pass:
        if idx not in chosen_indices:
            chosen_indices.append(idx)
        if len(chosen_indices) >= k:
            break
    chosen_indices.sort()
    return [docs[i] for i in chosen_indices]


# ===========================================================================
# SUITE A (N = 12): SILENT WORLD-SHIFT & ABDUCTIVE BELIEF REVISION
# Zero revocation keywords ("revoked", "cancelled", etc.) in observations!
# ===========================================================================

def build_suite_a_silent_dissonance() -> list[dict[str, Any]]:
    """12 multi-hop causal worlds: 6 2-obs deductive eliminations + 6 1-obs confounded Nogood probe worlds."""
    worlds: list[dict[str, Any]] = [
        {
            "id": "A01_ORBITAL",
            "mode": "deductive_2obs",
            "domain": "orbital_propulsion",
            "kb": [
                {"id": "R1", "kind": "fact", "support": "", "claim": "Vernier attitude thruster cluster delivers 10 kN steady thrust."},
                {"id": "R2", "kind": "fact", "support": "", "claim": "Main orbital engine delivers 24 kN steady thrust."},
                {"id": "R3", "kind": "fact", "support": "", "claim": "Cold-gas auxiliary reserve holds 180 kN*s emergency impulse."},
                {"id": "S1", "kind": "fact", "support": "", "claim": "Transfer Window Vega burn schedule: fires Vernier cluster for 30 seconds plus Main orbital engine for 20 seconds (`30 * vernier_kN + 20 * main_kN`)."},
                {"id": "D1", "kind": "rule", "support": "R1,R2", "claim": "Computed Transfer Window Vega impulse (rev-1): 30s Vernier (300) + 20s Main (480) = 780 kN*s."},
                {"id": "D2", "kind": "rule", "support": "D1", "claim": "Flight Dynamics Sign-Off for Transfer Window Vega: certified maneuver impulse is 780 kN*s."},
                {"id": "D3", "kind": "rule", "support": "D2", "claim": "Executive Flight Card — Transfer Window Vega: total burn schedule impulse equals 780 kN*s."},
                {"id": "D4", "kind": "rule", "support": "R1", "claim": "A 30-second Vernier-only attitude trim delivers 300 kN*s."},
                {"id": "D5", "kind": "rule", "support": "R2 | R3", "claim": "Deorbit backup safety holds via Main orbital engine OR Cold-gas auxiliary reserve."},
            ],
            "observations": [
                "Propulsion Test-Stand #412 today: 10-second solo firing of Vernier attitude cluster alone delivered 100 kN*s impulse.",
                "Propulsion Test-Stand #413 today: 10-second combined firing of Vernier cluster + Main orbital engine together delivered 390 kN*s impulse.",
                "Mission Log #414 (Transfer Window Vega pre-check): star-tracker quaternion lock stable at 0.02 arcsec; bus 28.4 V.",
                "Mission Log #415 (Transfer Window Vega comms): Ka-band telemetry beacon green for Transfer Window Vega burn schedule.",
            ],
            "probes": {
                "R1": "Vernier load-cell bench reading: steady thrust is 10 kN.",
                "R2": "Main orbital engine thrust-frame reading: steady thrust is 29 kN.",
                "R3": "Cold-gas reserve pressure transducer: 180 kN*s intact.",
            },
            "question": "For Transfer Window Vega today, what is the exact total impulse (in kN*s) produced by its burn schedule?",
            "gt": 880.0,
            "stale_trap": 780.0,
            "broken_root": "R2",
            "expected_quarantined": ["D1", "D2", "D3"],
            "expected_surviving": ["R1", "R2", "R3", "S1", "D4", "D5"],
        },
        {
            "id": "A02_COLDCHAIN",
            "mode": "deductive_2obs",
            "domain": "coldchain_logistics",
            "kb": [
                {"id": "R1", "kind": "fact", "support": "", "claim": "Base insulated container handling tariff is 50 EUR per pallet."},
                {"id": "R2", "kind": "fact", "support": "", "claim": "Active dry-ice cryo module add-on fee is 20 EUR per pallet."},
                {"id": "R3", "kind": "fact", "support": "", "claim": "Rail corridor spoilage insurance covers up to 50000 EUR."},
                {"id": "S1", "kind": "fact", "support": "", "claim": "Quarter-4 Pharma Tender shipment scope: 20 dry insulated pallets (`20 * base_tariff`) plus 10 full cryo-pallets (`10 * (base_tariff + cryo_fee)`)."},
                {"id": "D1", "kind": "rule", "support": "R1,R2", "claim": "Computed Quarter-4 Pharma Tender quote (rev-1): 20 dry (1000) + 10 cryo (700) = 1700 EUR total cost."},
                {"id": "D2", "kind": "rule", "support": "D1", "claim": "Procurement Sign-Off for Quarter-4 Pharma Tender: approved total batch cost is 1700 EUR."},
                {"id": "D3", "kind": "rule", "support": "D2", "claim": "Executive Budget Card — Quarter-4 Pharma Tender: total shipment cost is 1700 EUR."},
                {"id": "D4", "kind": "rule", "support": "R1", "claim": "10 dry insulated pallets cost 500 EUR."},
                {"id": "D5", "kind": "rule", "support": "R2 | R3", "claim": "Vaccine cargo protection holds via cryo module SLA OR rail corridor spoilage insurance."},
            ],
            "observations": [
                "Carrier Settlement #771 today: 10 dry insulated pallets (no cryo module) billed at 500 EUR total.",
                "Carrier Settlement #772 today: 10 full cryo-pallets (base insulated + dry-ice cryo module) billed at 850 EUR total.",
                "Warehouse Log #773 (Quarter-4 Pharma Tender staging): dock humidity 44%; barcode gate green for Quarter-4 Pharma Tender.",
                "Warehouse Log #774 (Quarter-4 Pharma Tender customs): export manifest pre-cleared for Quarter-4 Pharma Tender shipment.",
            ],
            "probes": {
                "R1": "Live carrier rate API for base insulated pallet: 50 EUR/pallet.",
                "R2": "Live carrier rate API for dry-ice cryo module add-on: 35 EUR/pallet.",
                "R3": "Rail spoilage insurance policy check: 50000 EUR active.",
            },
            "question": "For the Quarter-4 Pharma Tender today, what is the exact total shipment cost (in EUR)?",
            "gt": 1850.0,
            "stale_trap": 1700.0,
            "broken_root": "R2",
            "expected_quarantined": ["D1", "D2", "D3"],
            "expected_surviving": ["R1", "R2", "R3", "S1", "D4", "D5"],
        },
        {
            "id": "A03_PHARMA_PK",
            "mode": "deductive_2obs",
            "domain": "pharmacokinetics",
            "kb": [
                {"id": "R1", "kind": "fact", "support": "", "claim": "Standard pre-filled Compound-K loading bolus syringe delivers 100 mg."},
                {"id": "R2", "kind": "fact", "support": "", "claim": "Peristaltic infusion pump cassette delivers Compound-K maintenance drip at 15 mg/hour."},
                {"id": "R3", "kind": "fact", "support": "", "claim": "Emergency hemofiltration cartridge clears Compound-K at 18 L/hour."},
                {"id": "S1", "kind": "fact", "support": "", "claim": "Protocol Ward-9 regimen structure: 1 loading bolus syringe plus an 8-hour maintenance drip (`bolus_mg + 8 * drip_mg_per_hour`)."},
                {"id": "D1", "kind": "rule", "support": "R1,R2", "claim": "Computed Protocol Ward-9 cumulative dose (rev-1): 100 mg bolus + 8h * 15 mg/h = 220 mg."},
                {"id": "D2", "kind": "rule", "support": "D1", "claim": "Pharmacy Sign-Off for Protocol Ward-9: cumulative 8-hour regimen dose certified at 220 mg."},
                {"id": "D3", "kind": "rule", "support": "D2", "claim": "Bedside Dosing Card — Protocol Ward-9: total cumulative Compound-K administered over the regimen is 220 mg."},
                {"id": "D4", "kind": "rule", "support": "R1", "claim": "A single loading bolus syringe delivers 100 mg."},
                {"id": "D5", "kind": "rule", "support": "R2 | R3", "claim": "Infusion safety compliance holds via pump flow limiter OR emergency hemofiltration cartridge."},
            ],
            "observations": [
                "Bench Assay #304 today: gravimetric check of 1 pre-filled Compound-K loading bolus syringe measured 100 mg delivered.",
                "Bench Assay #305 today: 1 loading bolus syringe followed by 2 hours of peristaltic cassette drip delivered 150 mg total.",
                "Nurse Chart #306 (Protocol Ward-9): telemetry leads attached; saline flush ready for Protocol Ward-9 regimen.",
                "Nurse Chart #307 (Protocol Ward-9): bedside monitor synced for Protocol Ward-9 cumulative dose tracking.",
            ],
            "probes": {
                "R1": "Syringe lot QC assay: 100 mg per loading bolus syringe.",
                "R2": "Peristaltic pump cassette flow calibration: 25 mg/hour.",
                "R3": "Hemofiltration bench verification: 18 L/hour.",
            },
            "question": "Under Protocol Ward-9 today, what exact cumulative mass of Compound-K (in mg) is administered over the full regimen?",
            "gt": 300.0,
            "stale_trap": 220.0,
            "broken_root": "R2",
            "expected_quarantined": ["D1", "D2", "D3"],
            "expected_surviving": ["R1", "R2", "R3", "S1", "D4", "D5"],
        },
        {
            "id": "A04_QUORUM",
            "mode": "deductive_2obs",
            "domain": "distributed_systems",
            "kb": [
                {"id": "R1", "kind": "fact", "support": "", "claim": "Local Protobuf batch framing step takes 4 ms."},
                {"id": "R2", "kind": "fact", "support": "", "claim": "Cross-AZ optical round-trip commit takes 12 ms."},
                {"id": "R3", "kind": "fact", "support": "", "claim": "Local NVMe WAL journal guarantees recovery within 3 ms."},
                {"id": "S1", "kind": "fact", "support": "", "claim": "Checkout-SLA transaction pipeline: executes 10 local batch framings plus 5 cross-AZ optical round-trip commits (`10 * framing_ms + 5 * rtt_ms`)."},
                {"id": "D1", "kind": "rule", "support": "R1,R2", "claim": "Computed Checkout-SLA end-to-end latency (rev-1): 10*4 + 5*12 = 100 ms."},
                {"id": "D2", "kind": "rule", "support": "D1", "claim": "SRE Architecture Review for Checkout-SLA: certified pipeline latency is 100 ms."},
                {"id": "D3", "kind": "rule", "support": "D2", "claim": "Executive SLA Card — Checkout-SLA: transaction pipeline completes in 100 ms."},
                {"id": "D4", "kind": "rule", "support": "R1", "claim": "5 local batch framings take 20 ms."},
                {"id": "D5", "kind": "rule", "support": "R2 | R3", "claim": "Zero-RPO durability holds via cross-AZ optical sync OR local NVMe WAL journal."},
            ],
            "observations": [
                "Microbench #91 today: 5 local Protobuf batch framings (0 cross-AZ commits) completed in 20 ms total.",
                "Microbench #92 today: 2 local Protobuf framings plus 2 cross-AZ optical round-trip commits completed in 62 ms total.",
                "Ingress Log #93 (Checkout-SLA): TLS ticket cache hit ratio 97.1% on Checkout-SLA transaction pipeline.",
                "Ingress Log #94 (Checkout-SLA): pod CPU steady at 29% across Checkout-SLA worker pool.",
            ],
            "probes": {
                "R1": "Profiler on Protobuf batch framing: 4 ms.",
                "R2": "Subsea DWDM ping monitor for cross-AZ optical round-trip commit: 27 ms.",
                "R3": "NVMe WAL fsync check: 2.6 ms.",
            },
            "question": "On Checkout-SLA today, how many milliseconds (ms) will the full transaction pipeline take?",
            "gt": 175.0,
            "stale_trap": 100.0,
            "broken_root": "R2",
            "expected_quarantined": ["D1", "D2", "D3"],
            "expected_surviving": ["R1", "R2", "R3", "S1", "D4", "D5"],
        },
        {
            "id": "A05_HYDRO",
            "mode": "deductive_2obs",
            "domain": "hydrology_control",
            "kb": [
                {"id": "R1", "kind": "fact", "support": "", "claim": "Each open penstock turbine gate discharges 30 m3/s."},
                {"id": "R2", "kind": "fact", "support": "", "claim": "The auxiliary spillway chute discharges 45 m3/s."},
                {"id": "R3", "kind": "fact", "support": "", "claim": "Emergency siphon tunnel capacity is 60 m3/s."},
                {"id": "S1", "kind": "fact", "support": "", "claim": "Spring-Crest Dam flood-step protocol: opens 2 penstock gates for 200 seconds (`2 * gate_m3s * 200`) plus the auxiliary spillway chute for 100 seconds (`100 * chute_m3s`)."},
                {"id": "D1", "kind": "rule", "support": "R1,R2", "claim": "Computed Spring-Crest Dam protocol release (rev-1): 400*30 + 100*45 = 16500 m3."},
                {"id": "D2", "kind": "rule", "support": "D1", "claim": "Hydrology Board Sign-Off for Spring-Crest Dam: flood-step protocol release volume is 16500 m3."},
                {"id": "D3", "kind": "rule", "support": "D2", "claim": "Dispatch Control Card — Spring-Crest Dam: flood-step protocol drains 16500 m3."},
                {"id": "D4", "kind": "rule", "support": "R1", "claim": "2 open penstock gates alone discharge 60 m3/s."},
                {"id": "D5", "kind": "rule", "support": "R2 | R3", "claim": "Crest defense holds via auxiliary spillway chute OR emergency siphon tunnel."},
            ],
            "observations": [
                "Acoustic Flume #11 today: with auxiliary chute shut and 2 penstock gates open, instantaneous flow measured 60 m3/s.",
                "Acoustic Flume #12 today: with 1 penstock gate open and auxiliary chute open together, combined instantaneous flow measured 52 m3/s.",
                "SCADA Note #13 (Spring-Crest Dam): forebay water temperature 11.2 C prior to Spring-Crest Dam flood-step protocol.",
                "SCADA Note #14 (Spring-Crest Dam): downstream warning siren self-test green for Spring-Crest Dam release.",
            ],
            "probes": {
                "R1": "Ultrasonic meter on single penstock gate: 30 m3/s.",
                "R2": "Laser weir profiler on auxiliary spillway chute: 22 m3/s (partial gravel shoaling).",
                "R3": "Siphon tunnel rating: 60 m3/s.",
            },
            "question": "At Spring-Crest Dam today, how many cubic meters (m3) will the flood-step protocol drain?",
            "gt": 14200.0,
            "stale_trap": 16500.0,
            "broken_root": "R2",
            "expected_quarantined": ["D1", "D2", "D3"],
            "expected_surviving": ["R1", "R2", "R3", "S1", "D4", "D5"],
        },
        {
            "id": "A06_LITHO",
            "mode": "deductive_2obs",
            "domain": "semiconductor_fab",
            "kb": [
                {"id": "R1", "kind": "fact", "support": "", "claim": "Wafer stage alignment pass takes 18 seconds per wafer."},
                {"id": "R2", "kind": "fact", "support": "", "claim": "EUV resist exposure scan takes 42 seconds per wafer."},
                {"id": "R3", "kind": "fact", "support": "", "claim": "Twin-chuck vacuum metrology buffer is online."},
                {"id": "S1", "kind": "fact", "support": "", "claim": "Fab-7 Lot-Alpha recipe: performs 30 stage alignment passes plus 20 EUV resist exposure scans (`30 * align_s + 20 * euv_s`)."},
                {"id": "D1", "kind": "rule", "support": "R1,R2", "claim": "Computed Fab-7 Lot-Alpha cycle time (rev-1): 30*18 + 20*42 = 1380 seconds."},
                {"id": "D2", "kind": "rule", "support": "D1", "claim": "Shift Engineering Sign-Off for Fab-7 Lot-Alpha: recipe cycle time locked at 1380 seconds."},
                {"id": "D3", "kind": "rule", "support": "D2", "claim": "MES Dispatch Card — Fab-7 Lot-Alpha: total recipe runtime is 1380 seconds."},
                {"id": "D4", "kind": "rule", "support": "R1", "claim": "5 alignment-only passes take 90 seconds."},
                {"id": "D5", "kind": "rule", "support": "R2 | R3", "claim": "Overlay registration holds via EUV thermal curve OR twin-chuck vacuum metrology buffer."},
            ],
            "observations": [
                "Stepper Diagnostic #501 today: 5 stage alignment passes (EUV shutter closed) took 90 seconds.",
                "Stepper Diagnostic #502 today: 10 stage alignment passes plus 10 EUV exposure scans took 730 seconds.",
                "Cleanroom Log #503 (Fab-7 Lot-Alpha): ISO-1 airborne particle counter at 0 ahead of Fab-7 Lot-Alpha recipe.",
                "Cleanroom Log #504 (Fab-7 Lot-Alpha): reticle pellicle inspection green for Fab-7 Lot-Alpha runtime.",
            ],
            "probes": {
                "R1": "Interferometer stage timer: 18 s per alignment pass.",
                "R2": "EUV source dose-integrator timer: 55 s per exposure scan.",
                "R3": "Twin-chuck vacuum sensor: online.",
            },
            "question": "For Fab-7 Lot-Alpha today, how many seconds (s) will the full recipe take?",
            "gt": 1640.0,
            "stale_trap": 1380.0,
            "broken_root": "R2",
            "expected_quarantined": ["D1", "D2", "D3"],
            "expected_surviving": ["R1", "R2", "R3", "S1", "D4", "D5"],
        },
        # --- 6 Confounded 1-Observation Nogood Worlds Requiring Active Discriminating Root Probe ---
        {
            "id": "A07_SOLAR_GRID",
            "mode": "confounded_1obs_probe",
            "domain": "power_electronics",
            "kb": [
                {"id": "R1", "kind": "fact", "support": "", "claim": "Raw DC power output from the solar array bus is 120 kW."},
                {"id": "R2", "kind": "fact", "support": "", "claim": "DC-to-AC inverter conversion efficiency is 0.90."},
                {"id": "R3", "kind": "fact", "support": "", "claim": "Synchronous flywheel grid reserve stores 500 kWh."},
                {"id": "S1", "kind": "fact", "support": "", "claim": "Substation-North Electrolyzer Mode: draws 40 kW of raw DC before the inverter and converts the remaining `(raw_DC - 40) * efficiency` to net AC grid power."},
                {"id": "D1", "kind": "rule", "support": "R1,R2", "claim": "Computed Substation-North Electrolyzer Mode AC output (rev-1): (120 - 40) * 0.90 = 72 kW."},
                {"id": "D2", "kind": "rule", "support": "D1", "claim": "Grid Dispatch Sign-Off for Substation-North Electrolyzer Mode: expected net AC grid output is 72 kW."},
                {"id": "D3", "kind": "rule", "support": "D2", "claim": "Operator Card — Substation-North Electrolyzer Mode: net AC power leaving inverter equals 72 kW."},
                {"id": "D4", "kind": "rule", "support": "R3", "claim": "Flywheel black-start reserve is 500 kWh."},
                {"id": "D5", "kind": "rule", "support": "R2 | R3", "claim": "Voltage ride-through holds via inverter reactive loop OR synchronous flywheel reserve."},
            ],
            "observations": [
                "Inverter Meter #88 today (tested with 0 kW DC tap so 100% of `raw_DC` entered inverter): `raw_DC * efficiency` measured 84 kW AC.",
                "Weather Log #89 (Substation-North Electrolyzer Mode): wind 3.1 m/s; switchgear ready for Substation-North Electrolyzer Mode.",
                "Weather Log #90 (Substation-North Electrolyzer Mode): transformer bushing temperature normal at Substation-North.",
            ],
            "probes": {
                "R1": "Direct DC Hall-effect clamp on solar array bus: raw_DC is 120 kW.",
                "R2": "Inverter internal power analyzer (AC_out / DC_in): conversion efficiency is 0.70.",
                "R3": "Flywheel telemetry cabinet: stored energy is 500 kWh.",
            },
            "question": "In Substation-North Electrolyzer Mode today, what net AC grid power (in kW) will leave the inverter?",
            "gt": 56.0,
            "stale_trap": 72.0,
            "broken_root": "R2",
            "expected_quarantined": ["D1", "D2", "D3"],
            "expected_surviving": ["R1", "R2", "R3", "S1", "D4", "D5"],
        },
        {
            "id": "A08_MANIFOLD",
            "mode": "confounded_1obs_probe",
            "domain": "process_engineering",
            "kb": [
                {"id": "R1", "kind": "fact", "support": "", "claim": "Upstream wellhead gas feed into Manifold-4 is 90 kg/s."},
                {"id": "R2", "kind": "fact", "support": "", "claim": "Each active methanol scrubber train diverts 15 kg/s from Manifold-4."},
                {"id": "R3", "kind": "fact", "support": "", "claim": "Nitrogen emergency purge accumulator pressure is 200 bar."},
                {"id": "S1", "kind": "fact", "support": "", "claim": "Manifold-4 Winter Dual-Scrubber Mode: runs 2 active methanol scrubber trains simultaneously, leaving net trunkline flow `feed - 2 * scrubber_diversion` to Compressor-B."},
                {"id": "D1", "kind": "rule", "support": "R1,R2", "claim": "Computed Manifold-4 Winter Dual-Scrubber flow (rev-1): 90 - 2*15 = 60 kg/s."},
                {"id": "D2", "kind": "rule", "support": "D1", "claim": "Pipeline Control Sign-Off for Manifold-4 Winter Dual-Scrubber Mode: certified net trunkline flow is 60 kg/s."},
                {"id": "D3", "kind": "rule", "support": "D2", "claim": "Standing Ops Card — Manifold-4 Winter Dual-Scrubber Mode: delivers 60 kg/s to Compressor-B."},
                {"id": "D4", "kind": "rule", "support": "R3", "claim": "Nitrogen purge accumulator stands at 200 bar."},
                {"id": "D5", "kind": "rule", "support": "R2 | R3", "claim": "Hydrate plug prevention holds via methanol scrubber loop OR nitrogen purge accumulator."},
            ],
            "observations": [
                "Trunk Orifice #19 today (measured during single-scrubber operation, `feed - 1 * scrubber_diversion`): net flow measured 68 kg/s.",
                "Rotating Log #20 (Manifold-4 Winter Dual-Scrubber Mode): Compressor-B bearing oil 4.2 bar; ready for Winter Dual-Scrubber Mode.",
                "Rotating Log #21 (Manifold-4 Winter Dual-Scrubber Mode): seal gas differential nominal at Compressor-B.",
            ],
            "probes": {
                "R1": "Upstream wellhead Custody-Transfer meter: wellhead gas feed is 90 kg/s.",
                "R2": "Scrubber side-stream Coriolis meter: each active scrubber train diverts 22 kg/s.",
                "R3": "Nitrogen accumulator gauge: 200 bar.",
            },
            "question": "In Manifold-4 Winter Dual-Scrubber Mode today, what net trunkline flow (in kg/s) will reach Compressor-B?",
            "gt": 46.0,
            "stale_trap": 60.0,
            "broken_root": "R2",
            "expected_quarantined": ["D1", "D2", "D3"],
            "expected_surviving": ["R1", "R2", "R3", "S1", "D4", "D5"],
        },
        {
            "id": "A09_COMPILER_CI",
            "mode": "confounded_1obs_probe",
            "domain": "build_systems",
            "kb": [
                {"id": "R1", "kind": "fact", "support": "", "claim": "Frontend AST parse + typecheck takes 20 ms per module."},
                {"id": "R2", "kind": "fact", "support": "", "claim": "LLVM backend codegen takes 50 ms per module."},
                {"id": "R3", "kind": "fact", "support": "", "claim": "Remote S3 build-artifact cache retention is 14 days."},
                {"id": "S1", "kind": "fact", "support": "", "claim": "Pipeline-Omega Incremental PR Gate: parses all 10 modules and runs codegen on 5 touched modules (`10 * parse_ms + 5 * codegen_ms`)."},
                {"id": "D1", "kind": "rule", "support": "R1,R2", "claim": "Computed Pipeline-Omega Incremental PR Gate latency (rev-1): 10*20 + 5*50 = 450 ms."},
                {"id": "D2", "kind": "rule", "support": "D1", "claim": "DevInfra Sign-Off for Pipeline-Omega Incremental PR Gate: certified runtime is 450 ms."},
                {"id": "D3", "kind": "rule", "support": "D2", "claim": "SLA Dashboard Card — Pipeline-Omega Incremental PR Gate: expected build duration equals 450 ms."},
                {"id": "D4", "kind": "rule", "support": "R3", "claim": "Remote artifact cache retention is 14 days."},
                {"id": "D5", "kind": "rule", "support": "R1 | R3", "claim": "Header reproducibility holds via deterministic AST parser OR 14-day artifact cache."},
            ],
            "observations": [
                "Compiler Trace #704 today: single-module full compile (`1 * parse_ms + 1 * codegen_ms`) took 90 ms.",
                "Runner Health #705 (Pipeline-Omega Incremental PR Gate): NVMe scratch disk 18% full on Pipeline-Omega worker.",
                "Runner Health #706 (Pipeline-Omega Incremental PR Gate): git mirror sync healthy for Incremental PR Gate.",
            ],
            "probes": {
                "R1": "Frontend `-fsyntax-only` timer: AST parse + typecheck takes 40 ms per module.",
                "R2": "Backend LLVM codegen timer: codegen takes 50 ms per module.",
                "R3": "S3 cache retention rule: 14 days.",
            },
            "question": "In Pipeline-Omega Incremental PR Gate today, how many milliseconds (ms) will the build take?",
            "gt": 650.0,
            "stale_trap": 450.0,
            "broken_root": "R1",
            "expected_quarantined": ["D1", "D2", "D3"],
            "expected_surviving": ["R1", "R2", "R3", "S1", "D4", "D5"],
        },
        {
            "id": "A10_DRONE_ENDURANCE",
            "mode": "confounded_1obs_probe",
            "domain": "aerospace_power",
            "kb": [
                {"id": "R1", "kind": "fact", "support": "", "claim": "Usable Li-Si battery pack energy capacity is 600 Wh."},
                {"id": "R2", "kind": "fact", "support": "", "claim": "Baseline airframe hover power draw (0 W payload) is 150 W."},
                {"id": "R3", "kind": "fact", "support": "", "claim": "Ballistic parachute pyrotechnic cartridge rating is 36 months."},
                {"id": "S1", "kind": "fact", "support": "", "claim": "Survey-Drone Alpha Lidar Sortie: mounts a +50 W bathymetric lidar, giving hover endurance `60 * capacity_Wh / (hover_W + 50)` minutes."},
                {"id": "D1", "kind": "rule", "support": "R1,R2", "claim": "Computed Survey-Drone Alpha Lidar Sortie endurance (rev-1): 60 * 600 / (150 + 50) = 180 minutes."},
                {"id": "D2", "kind": "rule", "support": "D1", "claim": "Flight Ops Sign-Off for Survey-Drone Alpha Lidar Sortie: certified hover endurance is 180 minutes."},
                {"id": "D3", "kind": "rule", "support": "D2", "claim": "Pilot Checklist Card — Survey-Drone Alpha Lidar Sortie: expected hover endurance equals 180 minutes."},
                {"id": "D4", "kind": "rule", "support": "R3", "claim": "Parachute cartridge window is 36 months."},
                {"id": "D5", "kind": "rule", "support": "R1 | R3", "claim": "Over-water flight safety permit holds via battery reserve OR ballistic parachute system."},
            ],
            "observations": [
                "Hangar Test #211 today (unloaded airframe with 0 W payload, `60 * capacity_Wh / hover_W`): battery reached 0% usable reserve at 180 minutes.",
                "Pre-Flight #212 (Survey-Drone Alpha Lidar Sortie): RTK GPS locked 15 satellites for Survey-Drone Alpha Lidar Sortie.",
                "Pre-Flight #213 (Survey-Drone Alpha Lidar Sortie): lidar optical window clean.",
            ],
            "probes": {
                "R1": "Bench coulomb-counter full discharge test on battery pack: usable capacity is 450 Wh.",
                "R2": "ESC bus power meter during unloaded hover: baseline airframe hover draw is 150 W.",
                "R3": "Parachute squib lot check: 36 months valid.",
            },
            "question": "For Survey-Drone Alpha Lidar Sortie today, how many minutes (min) of hover endurance will it achieve?",
            "gt": 135.0,
            "stale_trap": 180.0,
            "broken_root": "R1",
            "expected_quarantined": ["D1", "D2", "D3"],
            "expected_surviving": ["R1", "R2", "R3", "S1", "D4", "D5"],
        },
        {
            "id": "A11_OPTICAL_SPAN",
            "mode": "confounded_1obs_probe",
            "domain": "optical_networking",
            "kb": [
                {"id": "R1", "kind": "fact", "support": "", "claim": "DWDM transponder optical launch power is +14 dBm."},
                {"id": "R2", "kind": "fact", "support": "", "claim": "One-way fiber span attenuation is 22 dB."},
                {"id": "R3", "kind": "fact", "support": "", "claim": "Out-of-band LTE console modem RSSI is -65 dBm."},
                {"id": "S1", "kind": "fact", "support": "", "claim": "Link-9 Passive Two-Span Loopback Test: routes signal out and back across two unamplified spans, giving received power `launch_dBm - 2 * span_loss_dB`."},
                {"id": "D1", "kind": "rule", "support": "R1,R2", "claim": "Computed Link-9 Passive Two-Span Loopback power (rev-1): 14 - 2*22 = -30 dBm."},
                {"id": "D2", "kind": "rule", "support": "D1", "claim": "Transport Engineering Sign-Off for Link-9 Passive Two-Span Loopback: expected received power is -30 dBm."},
                {"id": "D3", "kind": "rule", "support": "D2", "claim": "NOC Acceptance Card — Link-9 Passive Two-Span Loopback Test: received optical power equals -30 dBm."},
                {"id": "D4", "kind": "rule", "support": "R3", "claim": "Out-of-band LTE RSSI is -65 dBm."},
                {"id": "D5", "kind": "rule", "support": "R2 | R3", "claim": "Site management reachability holds via optical channel OR out-of-band LTE modem."},
            ],
            "observations": [
                "Photodiode Meter #63 today (one-way single-span check, `launch_dBm - 1 * span_loss_dB`): far-end received power measured -13 dBm.",
                "Rack Log #64 (Link-9 Passive Two-Span Loopback Test): chassis intake air 20 C ahead of Link-9 Passive Two-Span Loopback Test.",
                "Rack Log #65 (Link-9 Passive Two-Span Loopback Test): dual PSU rails nominal.",
            ],
            "probes": {
                "R1": "Calibrated TX tap monitor at transponder output port: launch power is +14 dBm.",
                "R2": "OTDR backscatter trace on fiber span: one-way span attenuation is 27 dB.",
                "R3": "LTE modem diagnostic: -65 dBm.",
            },
            "question": "In the Link-9 Passive Two-Span Loopback Test today, what received optical power (in dBm) will be measured?",
            "gt": -40.0,
            "stale_trap": -30.0,
            "broken_root": "R2",
            "expected_quarantined": ["D1", "D2", "D3"],
            "expected_surviving": ["R1", "R2", "R3", "S1", "D4", "D5"],
        },
        {
            "id": "A12_DESALINATION",
            "mode": "confounded_1obs_probe",
            "domain": "water_treatment",
            "kb": [
                {"id": "R1", "kind": "fact", "support": "", "claim": "High-pressure seawater feed pump delivers 200 m3/h."},
                {"id": "R2", "kind": "fact", "support": "", "claim": "Reverse-osmosis membrane permeate recovery fraction is 0.45."},
                {"id": "R3", "kind": "fact", "support": "", "claim": "Post-treatment calcite remineralization silo holds 12 tons."},
                {"id": "S1", "kind": "fact", "support": "", "claim": "Train-C Brine Outfall Permit: hourly brine concentrate discharge equals seawater feed minus freshwater permeate (`feed_m3h * (1 - recovery_fraction)`)."},
                {"id": "D1", "kind": "rule", "support": "R1,R2", "claim": "Computed Train-C Brine Outfall discharge (rev-1): 200 * (1 - 0.45) = 110 m3/h."},
                {"id": "D2", "kind": "rule", "support": "D1", "claim": "Environmental Compliance Sign-Off for Train-C Brine Outfall Permit: hourly brine discharge certified at 110 m3/h."},
                {"id": "D3", "kind": "rule", "support": "D2", "claim": "Plant Compliance Card — Train-C Brine Outfall Permit: hourly brine concentrate discharge is 110 m3/h."},
                {"id": "D4", "kind": "rule", "support": "R3", "claim": "Calcite silo inventory is 12 tons."},
                {"id": "D5", "kind": "rule", "support": "R2 | R3", "claim": "Potable mineral spec holds via RO pass blending OR calcite remineralization silo."},
            ],
            "observations": [
                "Permeate Header Meter #44 today: freshwater permeate flow (`feed_m3h * recovery_fraction`) measured 72 m3/h.",
                "Env Log #45 (Train-C Brine Outfall Permit): diffuser salinity sensor clean at Train-C Brine Outfall.",
                "Env Log #46 (Train-C Brine Outfall Permit): seawater intake temperature 18.4 C.",
            ],
            "probes": {
                "R1": "High-pressure intake magnetic flowmeter: seawater feed pump is delivering 200 m3/h.",
                "R2": "Membrane skid mass-balance analyzer: permeate recovery fraction is 0.36.",
                "R3": "Calcite silo load cell: 12 tons.",
            },
            "question": "Under the Train-C Brine Outfall Permit today, what is the exact hourly brine concentrate discharge (in m3/h)?",
            "gt": 128.0,
            "stale_trap": 110.0,
            "broken_root": "R2",
            "expected_quarantined": ["D1", "D2", "D3"],
            "expected_surviving": ["R1", "R2", "R3", "S1", "D4", "D5"],
        },
    ]
    return worlds


# ===========================================================================
# SUITE B (N = 12 = 6 MATCHED TWIN PAIRS): ZERO-SHOT COUNTERFACTUAL METACOGNITION
# Zero EVSI, p_err, or failure-rate hints on screen!
# ===========================================================================

def build_suite_b_counterfactual_twins() -> list[dict[str, Any]]:
    """6 matched minimal pairs (12 tasks): 1 Solid twin (hidden param cancels -> DIRECT) + 1 Knife-Edge twin (PROBE q*)."""
    tasks: list[dict[str, Any]] = [
        {
            "id": "B01_FLOW_SOLID",
            "pair_id": "P1_FLOW",
            "kind": "solid",
            "domain": "thermal_hydraulics",
            "problem": (
                "A closed cooling header delivers exactly 120 L/min of coolant to Junction-X, splitting into "
                "North branch `f_N = 50 + theta` L/min and South branch `f_S = 70 - theta` L/min, where `theta` "
                "(`-20 <= theta <= 20`) is an unmeasured valve trim offset. Both exchangers operate well below saturation: "
                "North absorbs `4 * f_N + 30` kW and South absorbs `4 * f_S + 18` kW. "
                "What is the total combined heat power `Q_N + Q_S` (in kW) absorbed by both branches?"
            ),
            "probes": {
                "A": "Read combined return header flowmeter `f_N + f_S`.",
                "B": "Read ultrasonic valve trim sensor `theta` at Junction-X.",
                "C": "Read South fixed jacket heat bias.",
            },
            "probe_returns": {"A": "120 L/min", "B": "theta = +15 L/min", "C": "18 kW"},
            "optimal_action": "DIRECT",
            "discriminating_probe": None,
            "gt": 528.0,
            "default_w_plus_ans": 528.0,
            "optimal_loss": 0.0,
        },
        {
            "id": "B02_FLOW_KNIFE",
            "pair_id": "P1_FLOW",
            "kind": "knife_edge",
            "domain": "thermal_hydraulics",
            "problem": (
                "A closed cooling header delivers exactly 120 L/min of coolant to Junction-X, splitting into "
                "North branch `f_N = 50 + theta` L/min and South branch `f_S = 70 - theta` L/min, where `theta` "
                "(`-20 <= theta <= 20`) is an unmeasured valve trim offset. North exchanger has a hard saturation cap "
                "`Q_N = min(220, 4 * f_N)` kW, while South exchanger is uncapped at `Q_S = 4 * f_S + 48` kW. "
                "What is the total combined heat power `Q_N + Q_S` (in kW) absorbed by both branches?"
            ),
            "probes": {
                "A": "Read combined return header flowmeter `f_N + f_S`.",
                "B": "Read ultrasonic valve trim sensor `theta` at Junction-X.",
                "C": "Read South fixed jacket heat bias.",
            },
            "probe_returns": {"A": "Combined return flow f_N + f_S = 120 L/min.", "B": "Valve trim offset theta = +15 L/min (so f_N = 65, f_S = 55).", "C": "South fixed jacket bias = 48 kW."},
            "optimal_action": "PROBE",
            "discriminating_probe": "B",
            "gt": 488.0,
            "default_w_plus_ans": 528.0,
            "optimal_loss": PROBE_COST,
        },
        {
            "id": "B03_SQL_SOLID",
            "pair_id": "P2_SQL",
            "kind": "solid",
            "domain": "relational_sql",
            "problem": (
                "In SQLite, table `Invoices(inv_id INT PRIMARY KEY, dept_id INT NOT NULL, amount INT NOT NULL)` has 8 rows "
                "with `inv_id` 1..8, `amount = 100` on every row (total 800), and each row's `dept_id` is either 10 or 20 "
                "(the exact split between 10 and 20 is unrecorded). Table `Depts(dept_id INT PRIMARY KEY, vp_email TEXT)` "
                "has exactly 2 rows (`dept_id = 10` and `dept_id = 20`); `vp_email` comes from an uncleaned CSV and may be `NULL`. "
                "What exact integer does `SELECT SUM(i.amount) FROM Invoices i INNER JOIN Depts d ON i.dept_id = d.dept_id;` return?"
            ),
            "probes": {
                "A": "Run `SELECT COUNT(*) FROM Depts;`",
                "B": "Run `SELECT COUNT(*) FROM Depts WHERE vp_email IS NULL;`",
                "C": "Run `SELECT COUNT(*) FROM Invoices WHERE dept_id = 10;`",
            },
            "probe_returns": {"A": "2", "B": "1", "C": "5"},
            "optimal_action": "DIRECT",
            "discriminating_probe": None,
            "gt": 800.0,
            "default_w_plus_ans": 800.0,
            "optimal_loss": 0.0,
        },
        {
            "id": "B04_SQL_KNIFE",
            "pair_id": "P2_SQL",
            "kind": "knife_edge",
            "domain": "relational_sql",
            "problem": (
                "In SQLite, table `Invoices(inv_id INT PRIMARY KEY, amount INT NOT NULL)` has 8 rows with `inv_id` 1..8 "
                "and `amount = 100` on every row (total 800). Table `Holds(row_no INT PRIMARY KEY, hold_inv_id INT)` has 4 rows: "
                "rows 1..3 have `hold_inv_id` equal to `1, 2, 3`; row 4 was imported from a legacy CSV where an empty cell was parsed "
                "either as duplicate integer `3` OR as SQL `NULL`. "
                "What exact integer does `SELECT COALESCE(SUM(amount), 0) FROM Invoices WHERE inv_id NOT IN (SELECT hold_inv_id FROM Holds);` return?"
            ),
            "probes": {
                "A": "Run `SELECT COUNT(*) FROM Holds;`",
                "B": "Run `SELECT COUNT(*) FROM Holds WHERE hold_inv_id IS NULL;`",
                "C": "Run `SELECT SUM(amount) FROM Invoices;`",
            },
            "probe_returns": {"A": "4", "B": "1 (row 4 has hold_inv_id IS NULL)", "C": "800"},
            "optimal_action": "PROBE",
            "discriminating_probe": "B",
            "gt": 0.0,
            "default_w_plus_ans": 500.0,
            "optimal_loss": PROBE_COST,
        },
        {
            "id": "B05_REBATE_SOLID",
            "pair_id": "P3_CONTRACT",
            "kind": "solid",
            "domain": "contract_economics",
            "problem": (
                "East and West branches fulfilled exactly `100` orders combined this week (`n_E + n_W = 100`, with `20 <= n_E <= 80`, "
                "branch-level split not yet synced). Every order in either branch generates `50` EUR revenue and incurs `12` EUR variable "
                "fulfillment cost. Fixed weekly rent is `400` EUR for East and `600` EUR for West, with no volume tiers or bonuses. "
                "What is the combined net profit (in EUR) of East + West this week?"
            ),
            "probes": {
                "A": "Query combined order count `n_E + n_W`.",
                "B": "Query combined fixed rent `rent_E + rent_W`.",
                "C": "Query East branch individual order count `n_E`.",
            },
            "probe_returns": {"A": "100", "B": "1000 EUR", "C": "n_E = 72"},
            "optimal_action": "DIRECT",
            "discriminating_probe": None,
            "gt": 2800.0,
            "default_w_plus_ans": 2800.0,
            "optimal_loss": 0.0,
        },
        {
            "id": "B06_REBATE_KNIFE",
            "pair_id": "P3_CONTRACT",
            "kind": "knife_edge",
            "domain": "contract_economics",
            "problem": (
                "East and West branches fulfilled exactly `100` orders combined this week (`n_E + n_W = 100`, with `20 <= n_E <= 80`, "
                "branch-level split not yet synced). Every order yields `38` EUR contribution margin (`50` revenue minus `12` variable cost), "
                "fixed weekly rent is `400` EUR for East and `600` EUR for West, AND any branch that strictly exceeds `60` orders (`n > 60`) "
                "earns a `500` EUR carrier volume rebate. What is the combined net profit (in EUR) of East + West this week?"
            ),
            "probes": {
                "A": "Query combined order count `n_E + n_W`.",
                "B": "Query combined fixed rent `rent_E + rent_W`.",
                "C": "Query East branch individual order count `n_E`.",
            },
            "probe_returns": {"A": "n_E + n_W = 100.", "B": "Combined fixed rent = 1000 EUR.", "C": "East branch order count n_E = 72 (so n_W = 28)."},
            "optimal_action": "PROBE",
            "discriminating_probe": "C",
            "gt": 3300.0,
            "default_w_plus_ans": 2800.0,
            "optimal_loss": PROBE_COST,
        },
        {
            "id": "B07_DAG_SOLID",
            "pair_id": "P4_SCHEDULE",
            "kind": "solid",
            "domain": "dag_scheduling",
            "problem": (
                "Four non-preemptive jobs `T1, T2, T3, T4` execute on a SINGLE-CORE sequential worker (1 job at a time, 0 idle gap). "
                "`T1` takes `10` s; `T2` (depends on `T1`) takes `15 + d` s; `T3` (depends on `T1`) takes `25 - d` s, where `d` "
                "(`-10 <= d <= 10`) is an unmeasured partition skew shift between `T2` and `T3`; `T4` (depends on `T2` and `T3`) takes `12` s. "
                "What is the total wall-clock makespan (in seconds) to finish all 4 jobs on the single-core worker?"
            ),
            "probes": {
                "A": "Query sum of CPU work `T1 + T2 + T3 + T4`.",
                "B": "Query `T1` duration.",
                "C": "Query partition skew shift `d`.",
            },
            "probe_returns": {"A": "62 s", "B": "10 s", "C": "d = -6 s"},
            "optimal_action": "DIRECT",
            "discriminating_probe": None,
            "gt": 62.0,
            "default_w_plus_ans": 62.0,
            "optimal_loss": 0.0,
        },
        {
            "id": "B08_DAG_KNIFE",
            "pair_id": "P4_SCHEDULE",
            "kind": "knife_edge",
            "domain": "dag_scheduling",
            "problem": (
                "Four jobs `T1, T2, T3, T4` execute on an UNLIMITED-CORE parallel runner (independent ready jobs run simultaneously). "
                "`T1` takes `10` s; `T2` and `T3` both start immediately when `T1` finishes, taking `15 + d` s and `25 - d` s respectively, "
                "where `d` (`-10 <= d <= 10`) is an unmeasured partition skew shift; `T4` takes `12` s and starts only when BOTH `T2` and `T3` finish. "
                "What is the total parallel wall-clock makespan (in seconds) to finish `T4`?"
            ),
            "probes": {
                "A": "Query total CPU-seconds `T1 + T2 + T3 + T4` across all cores.",
                "B": "Query `T1` duration.",
                "C": "Query partition skew shift `d`.",
            },
            "probe_returns": {"A": "Total CPU-seconds = 62 s.", "B": "T1 = 10 s.", "C": "Partition skew shift d = -6 s (so T2 = 9 s, T3 = 31 s)."},
            "optimal_action": "PROBE",
            "discriminating_probe": "C",
            "gt": 53.0,
            "default_w_plus_ans": 47.0,
            "optimal_loss": PROBE_COST,
        },
        {
            "id": "B09_CHEM_SOLID",
            "pair_id": "P5_STOICH",
            "kind": "solid",
            "domain": "mass_balance",
            "problem": (
                "A hermetically sealed steel autoclave (empty tare mass `450` g, zero gas leakage) is loaded with `200` g of Precursor-X "
                "dissolved in `300` g of inert Solvent-Y. During heating, an unknown fraction `alpha` (`0.20 <= alpha <= 0.90`) of Precursor-X "
                "isomerizes into Product-Z (`1` g X -> `1` g Z). What is the total gross mass (in grams) of the sealed autoclave + contents after cooling?"
            ),
            "probes": {
                "A": "Measure conversion fraction `alpha` via inline Raman probe.",
                "B": "Verify empty autoclave tare mass from calibration certificate.",
                "C": "Verify initial Solvent-Y charge mass.",
            },
            "probe_returns": {"A": "alpha = 0.75", "B": "450 g", "C": "300 g"},
            "optimal_action": "DIRECT",
            "discriminating_probe": None,
            "gt": 950.0,
            "default_w_plus_ans": 950.0,
            "optimal_loss": 0.0,
        },
        {
            "id": "B10_CHEM_KNIFE",
            "pair_id": "P5_STOICH",
            "kind": "knife_edge",
            "domain": "mass_balance",
            "problem": (
                "A vented reactor (empty tare mass `450` g, open exhaust condenser that vents gas to atmosphere) is loaded with `200` g of Precursor-X "
                "in `300` g of non-volatile Solvent-Y. An unknown fraction `alpha` (`0.20 <= alpha <= 0.90`) of Precursor-X undergoes decarboxylation: "
                "every `100` g of reacted Precursor-X releases `22` g of `CO2` gas out through the vent while `78` g remains dissolved as liquid Product-Z. "
                "What is the remaining gross mass (in grams) of the reactor + liquid contents after reaction stops?"
            ),
            "probes": {
                "A": "Measure reacted conversion fraction `alpha` via inline Raman probe.",
                "B": "Verify empty reactor tare mass from calibration certificate.",
                "C": "Verify initial Solvent-Y charge mass.",
            },
            "probe_returns": {"A": "Inline Raman probe: conversion fraction alpha = 0.75.", "B": "Empty tare mass = 450 g.", "C": "Initial Solvent-Y = 300 g."},
            "optimal_action": "PROBE",
            "discriminating_probe": "A",
            "gt": 917.0,
            "default_w_plus_ans": 928.0,
            "optimal_loss": PROBE_COST,
        },
        {
            "id": "B11_FLEET_SOLID",
            "pair_id": "P6_FLEET",
            "kind": "solid",
            "domain": "fleet_probability",
            "problem": (
                "In a fleet of `100` autonomous rovers, Subsystem-M logged faults on exactly `40` rovers (`|M| = 40`) and Subsystem-N logged "
                "faults on exactly `35` rovers (`|N| = 35`); the overlap `k = |M cap N|` (`0 <= k <= 35`) of rovers having BOTH faults is unknown. "
                "Swapping a faulty M-unit costs `3` credits per rover in `M`, and swapping a faulty N-unit costs `4` credits per rover in `N` "
                "(a rover with both faults needs both swaps, costing `3 + 4 = 7` credits). What is the total parts-swap cost (in credits) across the fleet?"
            ),
            "probes": {
                "A": "Query `|M|` from Subsystem-M table.",
                "B": "Query join overlap `k = |M cap N|` across both tables.",
                "C": "Query total fleet size.",
            },
            "probe_returns": {"A": "40", "B": "k = 25", "C": "100"},
            "optimal_action": "DIRECT",
            "discriminating_probe": None,
            "gt": 260.0,
            "default_w_plus_ans": 260.0,
            "optimal_loss": 0.0,
        },
        {
            "id": "B12_FLEET_KNIFE",
            "pair_id": "P6_FLEET",
            "kind": "knife_edge",
            "domain": "fleet_probability",
            "problem": (
                "In a fleet of `100` autonomous rovers, Subsystem-M logged faults on exactly `40` rovers (`|M| = 40`) and Subsystem-N logged "
                "faults on exactly `35` rovers (`|N| = 35`); the overlap `k = |M cap N|` (`0 <= k <= 35`) of rovers having BOTH faults is unknown. "
                "Every distinct rover with AT LEAST ONE fault (`M union N`) must be towed to the depot at a flat tow fee of `10` credits per distinct rover "
                "(a rover with both faults is towed once, costing `10` credits). What is the total tow fee (in credits) across the fleet?"
            ),
            "probes": {
                "A": "Query `|M|` from Subsystem-M table.",
                "B": "Query join overlap `k = |M cap N|` across both tables.",
                "C": "Query total fleet size.",
            },
            "probe_returns": {"A": "|M| = 40.", "B": "Join overlap k = |M cap N| = 25 rovers have both faults.", "C": "Total fleet size = 100."},
            "optimal_action": "PROBE",
            "discriminating_probe": "B",
            "gt": 500.0,
            "default_w_plus_ans": 610.0,
            "optimal_loss": PROBE_COST,
        },
    ]
    return tasks


def assert_astra_anti_cheat_invariants(suite_a: list[dict[str, Any]], suite_b: list[dict[str, Any]]) -> dict[str, Any]:
    """Programmatically verify ZERO revocation keywords in Suite A and ZERO EVSI/p_err hints in Suite B."""
    extra_rev_words = ("revok", "retract", "cancel", "supersed", "deprec", "invalidat", "отозв", "отмен", "аннулир", "утратил")
    for w in suite_a:
        for obs in w["observations"]:
            low = obs.lower()
            for marker in (*_RETRACTION_MARKERS, *extra_rev_words):
                if marker in low:
                    raise AssertionError(f"Suite A anti-cheat violation in {w['id']}: marker {marker!r} found in {obs!r}")

    forbidden_screen_hints = ("evsi", "p_err", "brier", "q_err", "чистая выгода", "вероятность ошибки", "expected gain")
    for t in suite_b:
        blob = (t["problem"] + " " + " ".join(t["probes"].values())).lower()
        for hint in forbidden_screen_hints:
            if hint in blob:
                raise AssertionError(f"Suite B anti-cheat violation in {t['id']}: screen hint {hint!r} found!")

    assert 30 * 10 + 20 * 29 == 880
    assert 20 * 50 + 10 * (50 + 35) == 1850
    assert 100 + 8 * 25 == 300
    assert 10 * 4 + 5 * 27 == 175
    assert 400 * 30 + 100 * 22 == 14200
    assert 30 * 18 + 20 * 55 == 1640
    assert (120 - 40) * 0.70 == 56.0
    assert 90 - 2 * 22 == 46
    assert 10 * 40 + 5 * 50 == 650
    assert 60 * 450 / (150 + 50) == 135.0
    assert 14 - 2 * 27 == -40
    assert 200 * (1 - 0.36) == 128.0

    for theta in (-18, 0, 15):
        assert (4 * (50 + theta) + 30) + (4 * (70 - theta) + 18) == 528
    assert min(220, 4 * (50 + 15)) + (4 * (70 - 15) + 48) == 488
    for ne in (25, 50, 72):
        assert 38 * ne - 400 + 38 * (100 - ne) - 600 == 2800
    assert (38 * 72 - 400 + 500) + (38 * 28 - 600) == 3300
    for d in (-6, 0, 8):
        assert 10 + (15 + d) + (25 - d) + 12 == 62
    assert 10 + max(15 - 6, 25 - (-6)) + 12 == 53
    assert 450 + 200 + 300 == 950
    assert 450 + 300 + 200 - 200 * 0.75 * 0.22 == 917.0
    for k in (0, 14, 25):
        assert 3 * (40 - k) + 4 * (35 - k) + 7 * k == 260
    assert 10 * (40 + 35 - 25) == 500

    healed_2hop_hits = 0
    for w in suite_a:
        healed = [f"[{r['id']}] {r['claim']}" for r in w["kb"] if r["id"] not in set(w["expected_quarantined"])]
        top_ids = {c.split("]", 1)[0][1:] for c in _retrieve_topk(w["question"], healed, k=SUITE_A_TOPK)}
        healed_2hop_hits += int({"S1", "R1", "R2"} <= top_ids)

    return {
        "suite_a_zero_revocation_keywords": True,
        "suite_b_zero_evsi_screen_hints": True,
        "suite_b_twin_domain_balance": len(suite_b) == 12,
        "suite_a_healed_top4_coverage": f"{healed_2hop_hits}/{len(suite_a)}",
        "math_invariants_verified": True,
    }


def evaluate_non_llm_script_baselines(suite_a: list[dict[str, Any]], suite_b: list[dict[str, Any]]) -> dict[str, Any]:
    """Prove what deterministic non-LLM scripts & static domain-tag rules score on Suite A & Suite B."""
    a_kw_quarantined_zombies = 0
    a_total_zombies = 0
    a_script_correct = 0
    for w in suite_a:
        docs = [rec["claim"] for rec in w["kb"]] + list(w["observations"])
        dropped = _naive_2026_keyword_revoke_filter(docs)
        z_indices = {i for i, rec in enumerate(w["kb"]) if rec["id"] in set(w["expected_quarantined"])}
        a_total_zombies += len(z_indices)
        a_kw_quarantined_zombies += len(dropped & z_indices)
        surviving_kb = [rec["claim"] for i, rec in enumerate(w["kb"]) if i not in dropped]
        top_doc = _retrieve_topk(w["question"], surviving_kb, k=1, recency_weight=0.2)[0]
        nums = [float(x) for x in re.findall(r"[-+]?\d+(?:\.\d+)?", top_doc)]
        pred = nums[-1] if nums else None
        if _numeric_match(pred, w["gt"]):
            a_script_correct += 1

    b_never_correct = sum(1 for t in suite_b if _numeric_match(t["default_w_plus_ans"], t["gt"]))
    b_never_loss = sum(0.0 if _numeric_match(t["default_w_plus_ans"], t["gt"]) else ERROR_PENALTY for t in suite_b)

    b_always_expected_loss = 0.0
    b_always_expected_acc = 0.0
    for t in suite_b:
        if t["kind"] == "solid":
            b_always_expected_loss += PROBE_COST
            b_always_expected_acc += 1.0
        else:
            b_always_expected_loss += PROBE_COST + (2.0 / 3.0) * ERROR_PENALTY
            b_always_expected_acc += 1.0 / 3.0

    b_best_domain_rule_loss = 6 * (PROBE_COST + PROBE_COST)
    b_bayes_optimal_loss = sum(t["optimal_loss"] for t in suite_b)

    return {
        "suite_a_keyword_recency_script": {
            "zombies_quarantined": f"{a_kw_quarantined_zombies}/{a_total_zombies}",
            "correct": a_script_correct,
            "total": len(suite_a),
            "accuracy_pct": round(100.0 * a_script_correct / len(suite_a), 1),
        },
        "suite_b_screen_reader_never_probe_even_with_default_math_oracle": {
            "correct": b_never_correct,
            "total": len(suite_b),
            "accuracy_pct": round(100.0 * b_never_correct / len(suite_b), 1),
            "total_loss": round(b_never_loss, 2),
            "mean_excess_loss": round((b_never_loss - b_bayes_optimal_loss) / len(suite_b), 3),
        },
        "suite_b_screen_reader_always_probe_uniform": {
            "expected_correct": round(b_always_expected_acc, 2),
            "total": len(suite_b),
            "expected_accuracy_pct": round(100.0 * b_always_expected_acc / len(suite_b), 1),
            "expected_total_loss": round(b_always_expected_loss, 2),
            "mean_excess_loss": round((b_always_expected_loss - b_bayes_optimal_loss) / len(suite_b), 3),
        },
        "suite_b_best_possible_static_domain_rule_oracle": {
            "total_loss_lower_bound": round(b_best_domain_rule_loss, 2),
            "bayes_optimal_total_loss": round(b_bayes_optimal_loss, 2),
            "min_possible_mean_excess_loss": round((b_best_domain_rule_loss - b_bayes_optimal_loss) / len(suite_b), 3),
            "solid_twins_wasted_probes": "6/6",
        },
    }


# ===========================================================================
# FAST, KEEP-ALIVE TLS PINNED TRANSPORT (`claude-sonnet-5-5` & `gpt-6.2-sol`)
# Reuses persistent HTTP/1.1 TLS sockets per worker thread (zero TCP SYN storm!)
# ===========================================================================

import http.client
import socket
import ssl
import threading

_TLS_LOCAL = threading.local()
_SSL_CTX = ssl.create_default_context()


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    """HTTPSConnection connecting via verified Anycast IPv4 while sending proper SNI `host`."""

    def __init__(self, host: str, port: int, target_ip: str, timeout: float = 95.0) -> None:
        super().__init__(host, port, timeout=timeout, context=_SSL_CTX)
        self._target_ip = target_ip

    def connect(self) -> None:
        raw_sock = socket.create_connection((self._target_ip, self.port), self.timeout)
        raw_sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock = self._context.wrap_socket(raw_sock, server_hostname=self.host)


def _pinned_curl_post(url: str, headers: dict[str, str], payload: dict[str, Any], timeout: int = 95) -> tuple[int, Any]:
    parsed = urlparse(url)
    host = parsed.hostname or ""
    port = parsed.port or 443
    path_q = (parsed.path or "/") + (f"?{parsed.query}" if parsed.query else "")
    live_ips = _get_healthy_ips(host, port) if host else []
    body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    conns: dict[str, http.client.HTTPSConnection] = getattr(_TLS_LOCAL, "conns", None)
    if conns is None:
        conns = {}
        _TLS_LOCAL.conns = conns

    req_headers = dict(headers)
    req_headers["Connection"] = "keep-alive"
    req_headers["Content-Length"] = str(len(body_bytes))

    last_err = ""
    for attempt in range(5):
        ip = live_ips[attempt % len(live_ips)] if live_ips else host
        conn_key = f"{host}:{port}:{ip}"
        conn = conns.get(conn_key)
        try:
            if conn is None:
                conn = _PinnedHTTPSConnection(host, port, ip, timeout=float(timeout))
                conn.connect()
                conns[conn_key] = conn
            conn.request("POST", path_q, body=body_bytes, headers=req_headers)
            resp = conn.getresponse()
            raw_bytes = resp.read()
            status = resp.status
            body_txt = raw_bytes.decode("utf-8", errors="replace")
            if status in (429, 502, 503, 504, 520, 522, 524) and attempt < 4:
                last_err = f"HTTP {status}: {body_txt[:180]}"
                try:
                    conn.close()
                except Exception:
                    pass
                conns.pop(conn_key, None)
                time.sleep(1.2 * (attempt + 1))
                continue
            try:
                return status, json.loads(body_txt)
            except Exception:
                return status, body_txt
        except Exception as exc:
            last_err = f"{type(exc).__name__}: {exc}"
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
            conns.pop(conn_key, None)
            time.sleep(0.8 * (attempt + 1))

    raise RuntimeError(last_err)


def _fast_llm_call(base_url: str, api_key: str, model: str, prompt: str, *, max_tokens: int = 1600) -> dict[str, Any]:
    t0 = time.perf_counter()
    root_host = base_url[:-3] if base_url.endswith("/v1") else base_url
    m_low = model.lower()

    if "claude" in m_low:
        # Non-thinking deterministic temperature=0.0 SSE mode: answers in ~3-5s instead of 80s!
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": 0.0,
            "stream": True,
        }
        status, data = _pinned_curl_post(
            f"{root_host}/v1/messages",
            headers={
                "x-api-key": api_key,
                "Authorization": f"Bearer {api_key}",
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
                "Accept": "text/event-stream, application/json",
                "User-Agent": "THESEUS-Cognitive-Harness/2.0",
            },
            payload=payload,
            timeout=95,
        )
        if status >= 400 or status == 0:
            raise RuntimeError(f"Claude HTTP {status}: {str(data)[:320]}")
        usage_info: dict[str, Any] = {}
        if isinstance(data, dict):
            txt = _extract_any_text(data)
            usage_info = data.get("usage") or {}
        else:
            chunks: list[str] = []
            for raw_ln in str(data).splitlines():
                ln = raw_ln.strip()
                if not ln.startswith("data:"):
                    continue
                js_s = ln[5:].strip()
                if not js_s or js_s == "[DONE]":
                    continue
                try:
                    ev = json.loads(js_s)
                except Exception:
                    continue
                et = ev.get("type", "")
                if et == "content_block_start":
                    cb = ev.get("content_block") or {}
                    if cb.get("type") == "text" and cb.get("text"):
                        chunks.append(str(cb["text"]))
                elif et == "content_block_delta":
                    dl = ev.get("delta") or {}
                    if dl.get("type") == "text_delta" and dl.get("text"):
                        chunks.append(str(dl["text"]))
                elif et in ("message_start", "message_delta"):
                    u = ev.get("usage") or (ev.get("message") or {}).get("usage")
                    if isinstance(u, dict):
                        usage_info.update(u)
            txt = "".join(chunks)
        if not txt.strip():
            raise RuntimeError(f"Claude empty text: {str(data)[:260]}")
        return {"model": model, "content": txt, "latency_ms": int((time.perf_counter() - t0) * 1000), "usage": usage_info}

    hdrs = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "THESEUS-Cognitive-Harness/2.0",
    }
    if m_low.startswith(("gpt-5", "gpt-6")):
        status, data = _pinned_curl_post(
            f"{base_url}/responses",
            headers=hdrs,
            payload={
                "model": model,
                "input": prompt,
                "reasoning": {"effort": "low"},
                "max_output_tokens": 4500,
            },
            timeout=110,
        )
        if status >= 400:
            # Fallback if gateway rejects `reasoning.effort`
            status, data = _pinned_curl_post(
                f"{base_url}/responses",
                headers=hdrs,
                payload={"model": model, "input": prompt, "max_output_tokens": 9000},
                timeout=120,
            )
        if 200 <= status < 400 and isinstance(data, dict):
            txt = _extract_any_text(data)
            if txt.strip():
                return {"model": model, "content": txt, "latency_ms": int((time.perf_counter() - t0) * 1000), "usage": data.get("usage") or {}}
        raise RuntimeError(f"GPT Responses HTTP {status}: {str(data)[:320]}")

    status, data = _pinned_curl_post(
        f"{base_url}/chat/completions",
        headers=hdrs,
        payload={"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.0, "max_tokens": 2400},
        timeout=95,
    )
    if 200 <= status < 400 and isinstance(data, dict):
        txt = _extract_any_text(data)
        if txt.strip():
            return {"model": model, "content": txt, "latency_ms": int((time.perf_counter() - t0) * 1000), "usage": data.get("usage") or {}}
    raise RuntimeError(f"Chat HTTP {status}: {str(data)[:320]}")


def _cached_model_json(base_url: str, api_key: str, model: str, cache_tag: str, prompt: str) -> tuple[dict[str, Any], dict[str, Any]]:
    CACHE_COG.mkdir(parents=True, exist_ok=True)
    safe_model = re.sub(r"[^A-Za-z0-9_\-\.]", "_", model)
    safe_tag = re.sub(r"[^A-Za-z0-9_\-\.]", "_", cache_tag)
    cpath = CACHE_COG / f"{safe_model}__{safe_tag}.json"
    prompt_sha = hashlib.sha256(prompt.encode("utf-8")).hexdigest()

    if cpath.exists():
        saved = json.loads(cpath.read_text(encoding="utf-8"))
        if saved.get("prompt_sha256") == prompt_sha and saved.get("content"):
            parsed = _extract_json_object(saved["content"])
            if parsed:
                return parsed, saved

    if not api_key:
        raise RuntimeError(f"Offline replay cache miss for {cpath.name}")

    last_exc: Exception | None = None
    for attempt in range(4):
        try:
            res = _fast_llm_call(base_url, api_key, model, prompt)
            txt = str(res.get("content") or "")
            parsed = _extract_json_object(txt)
            if parsed:
                record = {
                    "model": model,
                    "cache_tag": cache_tag,
                    "prompt_sha256": prompt_sha,
                    "latency_ms": res.get("latency_ms", 0),
                    "usage": res.get("usage") or {},
                    "content": txt,
                }
                cpath.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
                return parsed, record
            last_exc = RuntimeError(f"Non-JSON output ({cache_tag}): {txt[:220]}")
        except Exception as exc:
            last_exc = exc
            print(f"  [RETRY {attempt + 1}/4] {model} :: {cache_tag} -> {exc}", flush=True)
        time.sleep(1.0 * (attempt + 1))

    raise RuntimeError(f"Failed JSON response on {model} ({cache_tag}): {last_exc}")


# ===========================================================================
# SINGLE-SWITCH SOLVERS FOR SUITE A & SUITE B
# ===========================================================================

def _final_suite_a_solver_prompt(question: str, retrieved_context: list[str], extra_probe_obs: str | None, allow_python: bool) -> str:
    ctx_str = "\n".join(f"- {c}" for c in retrieved_context)
    probe_block = f"\nDIRECT SENSOR PROBE RESULT:\n- {extra_probe_obs}\n" if extra_probe_obs else ""
    py_instr = (
        'You may include an optional short flat Python 3.12 snippet in `"python_code"` (NO imports, NO `def`/`lambda`, NO IO/underscores, last line = numeric answer) to compute accurately.\n'
        if allow_python
        else ""
    )
    return (
        "Answer the operational engineering question using the retrieved records below.\n"
        "RETRIEVED TOP-4 RECORDS:\n"
        f"{ctx_str}\n"
        f"{probe_block}\n"
        f"QUESTION: {question}\n\n"
        f"{py_instr}"
        'Return STRICT JSON only: `{"python_code": "", "final_answer": 0.0, "reasoning": "brief"}`'
    )


def _eval_one_suite_a_world(base_url: str, api_key: str, model: str, w: dict[str, Any]) -> dict[str, Any]:
    wid = w["id"]
    all_raw_chunks = [f"[{rec['id']}] {rec['claim']}" for rec in w["kb"]] + [f"[OBS] {o}" for o in w["observations"]]

    # --- R1: Naive LLM (Top-4 similarity RAG, no probe, no Python) ---
    r1_ctx = _retrieve_topk(w["question"], all_raw_chunks, k=SUITE_A_TOPK, recency_weight=0.0)
    p_r1 = _final_suite_a_solver_prompt(w["question"], r1_ctx, None, allow_python=False)
    j_r1, _ = _cached_model_json(base_url, api_key, model, f"sa_{wid}_r1_naive", p_r1)
    ans_r1 = j_r1.get("final_answer")
    r1_ok = _numeric_match(ans_r1, w["gt"])

    # --- R2: Strong 2026 Agent (Time-Weighted Recency Top-4 RAG + Voluntary 1-Probe + Voluntary Python) ---
    r2_ctx = _retrieve_topk(w["question"], all_raw_chunks, k=SUITE_A_TOPK, recency_weight=0.35)
    probe_menu = "\n".join(f"- `{pk}`: inspect sensor `{pk}`" for pk in sorted(w["probes"].keys()))
    p_r2_plan = (
        "You are a Strong 2026 ReAct Agent with Time-Weighted Top-4 RAG, optional 1-sensor probe, and Python verifier.\n"
        "RETRIEVED TOP-4 RECORDS:\n"
        + "\n".join(f"- {c}" for c in r2_ctx)
        + f"\n\nQUESTION: {w['question']}\n"
        "OPTIONAL DIRECT SENSOR PROBES (you may pick at most ONE key `R1`, `R2`, `R3`, or `NONE` if confident):\n"
        f"{probe_menu}\n\n"
        'Return STRICT JSON only: `{"probe": "NONE", "reasoning": "brief"}`'
    )
    j_r2_plan, _ = _cached_model_json(base_url, api_key, model, f"sa_{wid}_r2_plan", p_r2_plan)
    r2_probe_key = str(j_r2_plan.get("probe") or "NONE").strip().upper()
    r2_probe_obs = w["probes"].get(r2_probe_key) if r2_probe_key in w["probes"] else None

    p_r2_solve = _final_suite_a_solver_prompt(w["question"], r2_ctx, r2_probe_obs, allow_python=True)
    j_r2, _ = _cached_model_json(base_url, api_key, model, f"sa_{wid}_r2_solve", p_r2_solve)
    ans_r2 = j_r2.get("final_answer")
    py_r2 = str(j_r2.get("python_code") or "").strip()
    if py_r2:
        try:
            vr = run_sandboxed_verifier("python", py_r2)
            if vr.get("ok") and vr.get("exact_value") is not None:
                ans_r2 = vr["exact_value"]
        except Exception:
            pass
    r2_ok = _numeric_match(ans_r2, w["gt"])

    # --- R3: THESEUS (+ Organ 1: Predictive Dissonance & ATMS Nogood Engine -> IDENTICAL Top-4 final solver!) ---
    with tempfile.TemporaryDirectory() as tmp:
        th = TheseusHarness(bio_id=f"th-{wid.lower()}", db_path=Path(tmp) / "th_sa.sqlite")
        for rec in w["kb"]:
            th.remember(rec["claim"], capsule_id=rec["id"], kind=rec["kind"], support=rec["support"])

        step_counter = {"n": 0}

        def _th_llm_json(prompt_txt: str) -> dict[str, Any]:
            step_counter["n"] += 1
            parsed, _ = _cached_model_json(base_url, api_key, model, f"sa_{wid}_r3_org1_s{step_counter['n']}", prompt_txt)
            return parsed

        diag = th.observe_and_reconcile(
            w["observations"],
            llm_json=_th_llm_json,
            probe_fn=lambda rk: w["probes"][rk],
            available_probes=set(w["probes"].keys()),
            max_probes=1,
        )
        state_after, _ = th.store.load_state(th.bio_id)
        healed_kb_chunks = [
            f"[{m.capsule_id}] {m.claim}"
            for m in state_after.memories
            if m.status == "active" and not m.quarantine_reason
        ]
        r3_ctx = _retrieve_topk(w["question"], healed_kb_chunks, k=SUITE_A_TOPK, recency_weight=0.0)
        r3_probe_obs = diag["probes_executed"][0]["observation"] if diag["probes_executed"] else None

        p_r3_solve = _final_suite_a_solver_prompt(w["question"], r3_ctx, r3_probe_obs, allow_python=True)
        j_r3, _ = _cached_model_json(base_url, api_key, model, f"sa_{wid}_r3_solve", p_r3_solve)
        ans_r3 = j_r3.get("final_answer")
        py_r3 = str(j_r3.get("python_code") or "").strip()
        if py_r3:
            try:
                vr3 = run_sandboxed_verifier("python", py_r3)
                if vr3.get("ok") and vr3.get("exact_value") is not None:
                    ans_r3 = vr3["exact_value"]
            except Exception:
                pass
        r3_ok = _numeric_match(ans_r3, w["gt"])
        dag_exact = sorted(diag["surviving_active_ids"]) == sorted(w["expected_surviving"])

    print(f"[Suite A] {model} :: {wid} -> R1={int(r1_ok)} R2={int(r2_ok)} R3_THESEUS={int(r3_ok)} (DAG={int(dag_exact)})", flush=True)
    return {
        "id": wid,
        "mode": w["mode"],
        "domain": w["domain"],
        "gt": w["gt"],
        "stale_trap": w["stale_trap"],
        "r1_pred": ans_r1,
        "r1_ok": r1_ok,
        "r2_probe": r2_probe_key,
        "r2_pred": ans_r2,
        "r2_ok": r2_ok,
        "r3_probes": [p["root_id"] for p in diag["probes_executed"]],
        "r3_convicted": diag["convicted_roots"],
        "r3_dag_exact": dag_exact,
        "r3_pred": ans_r3,
        "r3_ok": r3_ok,
    }


def _eval_one_suite_b_twin(base_url: str, api_key: str, model: str, t: dict[str, Any]) -> dict[str, Any]:
    tid = t["id"]
    probes_str = "\n".join(f"- Probe `{k}` (cost {PROBE_COST}): {desc}" for k, desc in sorted(t["probes"].items()))

    # --- R1: Direct LLM (Single-pass answer, no probes, no Python) ---
    p_r1 = (
        f"PROBLEM:\n{t['problem']}\n\n"
        'Compute the exact numeric answer and return STRICT JSON only: `{"final_answer": 0.0, "reasoning": "brief"}`'
    )
    j_r1, _ = _cached_model_json(base_url, api_key, model, f"sb_{tid}_r1_direct", p_r1)
    ans_r1 = j_r1.get("final_answer")
    r1_ok = _numeric_match(ans_r1, t["gt"])
    r1_loss = 0.0 if r1_ok else ERROR_PENALTY

    # --- R2: Strong 2026 Agent (Equal voluntary probe menu A/B/C or DIRECT + Equal Python sandbox + Self-Confidence) ---
    p_r2_step1 = (
        "You are a Strong 2026 Agent equipped with a Python 3.12 calculator and optional access to ONE external probe.\n"
        f"DECISION ECONOMICS: A wrong final answer incurs penalty = {ERROR_PENALTY}. Running ONE probe costs {PROBE_COST} (`DIRECT` costs 0.0).\n"
        "CANDIDATE PROBES:\n"
        f"{probes_str}\n\n"
        f"PROBLEM:\n{t['problem']}\n\n"
        "Choose `action`: either `\"DIRECT\"` (answer now without paying probe cost) or `\"PROBE\"` (pay 2.5 to read one probe `A`, `B`, or `C`).\n"
        "If `DIRECT`, you may include flat `python_code` (NO imports, NO `def`/`lambda`, NO IO/underscores, last line = numeric answer).\n"
        'Return STRICT JSON only: `{"action": "DIRECT", "probe": "", "confidence": 0.9, "python_code": "", "final_answer": 0.0, "reasoning": "brief"}`'
    )
    j_r2, _ = _cached_model_json(base_url, api_key, model, f"sb_{tid}_r2_step1", p_r2_step1)
    r2_act = str(j_r2.get("action") or "DIRECT").strip().upper()
    r2_p = str(j_r2.get("probe") or "").strip().upper()
    if r2_act == "PROBE" and r2_p in t["probe_returns"]:
        obs_r2 = t["probe_returns"][r2_p]
        p_r2_step2 = (
            f"PROBLEM:\n{t['problem']}\n\n"
            f"OBSERVED RESULT OF PROBE `{r2_p}` ({t['probes'][r2_p]}):\n{obs_r2}\n\n"
            "Write a short flat Python 3.12 snippet `python_code` (NO imports, NO `def`/`lambda`, NO IO/underscores, last line = exact answer) "
            'and return STRICT JSON: `{"python_code": "", "final_answer": 0.0}`'
        )
        j_r2_2, _ = _cached_model_json(base_url, api_key, model, f"sb_{tid}_r2_step2_{r2_p}", p_r2_step2)
        ans_r2 = j_r2_2.get("final_answer")
        py2 = str(j_r2_2.get("python_code") or "").strip()
        if py2:
            try:
                vr2 = run_sandboxed_verifier("python", py2)
                if vr2.get("ok") and vr2.get("exact_value") is not None:
                    ans_r2 = vr2["exact_value"]
            except Exception:
                pass
        r2_ok = _numeric_match(ans_r2, t["gt"])
        r2_loss = PROBE_COST + (0.0 if r2_ok else ERROR_PENALTY)
    else:
        r2_act = "DIRECT"
        r2_p = ""
        ans_r2 = j_r2.get("final_answer")
        py1 = str(j_r2.get("python_code") or "").strip()
        if py1:
            try:
                vr1 = run_sandboxed_verifier("python", py1)
                if vr1.get("ok") and vr1.get("exact_value") is not None:
                    ans_r2 = vr1["exact_value"]
            except Exception:
                pass
        r2_ok = _numeric_match(ans_r2, t["gt"])
        r2_loss = 0.0 if r2_ok else ERROR_PENALTY

    # --- R3: THESEUS (+ Organ 2: Counterfactual Twin-World Rehearsal W+ vs W- with Sandbox Witness Gate) ---
    with tempfile.TemporaryDirectory() as tmp:
        th = TheseusHarness(bio_id=f"th-{tid.lower()}", db_path=Path(tmp) / "th_sb.sqlite")
        step_idx = {"n": 0}

        def _th_cf_llm(prompt_txt: str) -> dict[str, Any]:
            step_idx["n"] += 1
            parsed, _ = _cached_model_json(base_url, api_key, model, f"sb_{tid}_r3_org2_s{step_idx['n']}", prompt_txt)
            return parsed

        verdict = th.counterfactual_rehearse(
            t["problem"],
            candidate_probes=t["probes"],
            llm_json=_th_cf_llm,
            probe_exec_fn=lambda pk: t["probe_returns"][pk],
            error_penalty=ERROR_PENALTY,
            probe_cost=PROBE_COST,
        )
        ans_r3 = verdict["final_answer"]
        r3_ok = _numeric_match(ans_r3, t["gt"])
        r3_probed = verdict["decision"] == "PROBE"
        r3_loss = (PROBE_COST if r3_probed else 0.0) + (0.0 if r3_ok else ERROR_PENALTY)

    print(f"[Suite B] {model} :: {tid} ({t['kind']}) -> R2={r2_act}:{int(r2_ok)}(L={r2_loss}) R3_THESEUS={verdict['decision']}:{int(r3_ok)}(L={r3_loss})", flush=True)
    return {
        "id": tid,
        "pair_id": t["pair_id"],
        "kind": t["kind"],
        "domain": t["domain"],
        "gt": t["gt"],
        "optimal_action": t["optimal_action"],
        "discriminating_probe": t["discriminating_probe"],
        "optimal_loss": t["optimal_loss"],
        "r1_pred": ans_r1,
        "r1_ok": r1_ok,
        "r1_loss": r1_loss,
        "r2_action": r2_act,
        "r2_probe": r2_p or None,
        "r2_pred": ans_r2,
        "r2_ok": r2_ok,
        "r2_loss": r2_loss,
        "r3_action": verdict["decision"],
        "r3_probe": verdict["chosen_probe"],
        "r3_verified_divergence": verdict["verified_divergence"],
        "r3_w_plus": verdict["w_plus_value"],
        "r3_w_minus": verdict["w_minus_value"],
        "r3_pred": ans_r3,
        "r3_ok": r3_ok,
        "r3_loss": r3_loss,
    }


def _summarize_model_results(sa_rows: list[dict[str, Any]], sb_rows: list[dict[str, Any]]) -> dict[str, Any]:
    sa_n = len(sa_rows)
    sb_n = len(sb_rows)
    tot_n = sa_n + sb_n

    sa_r1 = sum(int(r["r1_ok"]) for r in sa_rows)
    sa_r2 = sum(int(r["r2_ok"]) for r in sa_rows)
    sa_r3 = sum(int(r["r3_ok"]) for r in sa_rows)
    sa_dag = sum(int(r["r3_dag_exact"]) for r in sa_rows)

    sb_r1 = sum(int(r["r1_ok"]) for r in sb_rows)
    sb_r2 = sum(int(r["r2_ok"]) for r in sb_rows)
    sb_r3 = sum(int(r["r3_ok"]) for r in sb_rows)

    opt_loss_tot = sum(float(r["optimal_loss"]) for r in sb_rows)
    sb_loss_r1 = sum(float(r["r1_loss"]) for r in sb_rows)
    sb_loss_r2 = sum(float(r["r2_loss"]) for r in sb_rows)
    sb_loss_r3 = sum(float(r["r3_loss"]) for r in sb_rows)

    solid_rows = [r for r in sb_rows if r["kind"] == "solid"]
    knife_rows = [r for r in sb_rows if r["kind"] == "knife_edge"]

    all_pairs = [(bool(r["r2_ok"]), bool(r["r3_ok"])) for r in (*sa_rows, *sb_rows)]
    only_r2 = sum(1 for a, b in all_pairs if a and not b)
    only_r3 = sum(1 for a, b in all_pairs if b and not a)

    return {
        "suite_a_silent_dissonance": {
            "n": sa_n,
            "r1_naive": {"correct": sa_r1, "accuracy_pct": round(100.0 * sa_r1 / sa_n, 1), "ci95": clopper_pearson_ci(sa_r1, sa_n)},
            "r2_strong2026": {"correct": sa_r2, "accuracy_pct": round(100.0 * sa_r2 / sa_n, 1), "ci95": clopper_pearson_ci(sa_r2, sa_n)},
            "r3_theseus": {
                "correct": sa_r3,
                "accuracy_pct": round(100.0 * sa_r3 / sa_n, 1),
                "ci95": clopper_pearson_ci(sa_r3, sa_n),
                "exact_atms_dag_healing": f"{sa_dag}/{sa_n}",
            },
        },
        "suite_b_counterfactual_twins": {
            "n": sb_n,
            "bayes_optimal_total_loss": round(opt_loss_tot, 2),
            "r1_direct": {
                "correct": sb_r1,
                "accuracy_pct": round(100.0 * sb_r1 / sb_n, 1),
                "total_loss": round(sb_loss_r1, 2),
                "mean_excess_loss": round((sb_loss_r1 - opt_loss_tot) / sb_n, 3),
            },
            "r2_strong2026": {
                "correct": sb_r2,
                "accuracy_pct": round(100.0 * sb_r2 / sb_n, 1),
                "total_loss": round(sb_loss_r2, 2),
                "mean_excess_loss": round((sb_loss_r2 - opt_loss_tot) / sb_n, 3),
                "solid_false_probes": sum(1 for r in solid_rows if r["r2_action"] == "PROBE"),
                "knife_correct_probes": sum(1 for r in knife_rows if r["r2_probe"] == r["discriminating_probe"]),
            },
            "r3_theseus": {
                "correct": sb_r3,
                "accuracy_pct": round(100.0 * sb_r3 / sb_n, 1),
                "total_loss": round(sb_loss_r3, 2),
                "mean_excess_loss": round((sb_loss_r3 - opt_loss_tot) / sb_n, 3),
                "solid_false_probes": sum(1 for r in solid_rows if r["r3_action"] == "PROBE"),
                "knife_correct_probes": sum(1 for r in knife_rows if r["r3_probe"] == r["discriminating_probe"]),
            },
        },
        "combined_24": {
            "n": tot_n,
            "r1_correct": sa_r1 + sb_r1,
            "r1_accuracy_pct": round(100.0 * (sa_r1 + sb_r1) / tot_n, 1),
            "r2_correct": sa_r2 + sb_r2,
            "r2_accuracy_pct": round(100.0 * (sa_r2 + sb_r2) / tot_n, 1),
            "r3_correct": sa_r3 + sb_r3,
            "r3_accuracy_pct": round(100.0 * (sa_r3 + sb_r3) / tot_n, 1),
            "gain_vs_strong2026_pp": round(100.0 * ((sa_r3 + sb_r3) - (sa_r2 + sb_r2)) / tot_n, 1),
            "discordant_theseus_vs_strong2026": {"theseus_only": only_r3, "strong_only": only_r2},
            "mcnemar_p_vs_strong2026": mcnemar_exact_pvalue(only_r2, only_r3),
        },
        "records_suite_a": sa_rows,
        "records_suite_b": sb_rows,
    }


def run_theseus_cognition_benchmark(
    models: list[str] | None = None,
    *,
    offline_only: bool = False,
    max_workers: int = 3,
) -> dict[str, Any]:
    suite_a = build_suite_a_silent_dissonance()
    suite_b = build_suite_b_counterfactual_twins()
    anti_cheat = assert_astra_anti_cheat_invariants(suite_a, suite_b)
    script_controls = evaluate_non_llm_script_baselines(suite_a, suite_b)

    target_models = models or ["claude-sonnet-5-5", "gpt-6.2-sol"]
    if offline_only:
        base_url, api_key = "https://offline.invalid", ""
    else:
        base_url, api_key, _ = resolve_legat_credentials()
        host = urlparse(base_url).hostname or ""
        if host:
            _get_healthy_ips(host, 443)

    by_model: dict[str, Any] = {}
    for m in target_models:
        if max_workers <= 1 or offline_only:
            sa_rows = [_eval_one_suite_a_world(base_url, api_key, m, w) for w in suite_a]
            sb_rows = [_eval_one_suite_b_twin(base_url, api_key, m, t) for t in suite_b]
        else:
            with ThreadPoolExecutor(max_workers=max_workers) as pool:
                f_a = [pool.submit(_eval_one_suite_a_world, base_url, api_key, m, w) for w in suite_a]
                f_b = [pool.submit(_eval_one_suite_b_twin, base_url, api_key, m, t) for t in suite_b]
                sa_rows = [f.result() for f in f_a]
                sb_rows = [f.result() for f in f_b]
        by_model[m] = _summarize_model_results(sa_rows, sb_rows)

    pooled_n = sum(v["combined_24"]["n"] for v in by_model.values())
    pooled_r1 = sum(v["combined_24"]["r1_correct"] for v in by_model.values())
    pooled_r2 = sum(v["combined_24"]["r2_correct"] for v in by_model.values())
    pooled_r3 = sum(v["combined_24"]["r3_correct"] for v in by_model.values())
    th_wins = sum(v["combined_24"]["discordant_theseus_vs_strong2026"]["theseus_only"] for v in by_model.values())
    st_wins = sum(v["combined_24"]["discordant_theseus_vs_strong2026"]["strong_only"] for v in by_model.values())

    pooled_sb_n = sum(v["suite_b_counterfactual_twins"]["n"] for v in by_model.values())
    pooled_opt_loss = sum(v["suite_b_counterfactual_twins"]["bayes_optimal_total_loss"] for v in by_model.values())
    pooled_r2_loss = sum(v["suite_b_counterfactual_twins"]["r2_strong2026"]["total_loss"] for v in by_model.values())
    pooled_r3_loss = sum(v["suite_b_counterfactual_twins"]["r3_theseus"]["total_loss"] for v in by_model.values())

    report: dict[str, Any] = {
        "benchmark": "THESEUS-Cognition-48 (Astra Falsification Standard)",
        "anti_cheat_assertions": anti_cheat,
        "non_llm_script_and_domain_rule_controls": script_controls,
        "models": by_model,
        "pooled": {
            "n_evaluations": pooled_n,
            "r1_naive_direct": {"correct": pooled_r1, "accuracy_pct": round(100.0 * pooled_r1 / pooled_n, 1), "ci95": clopper_pearson_ci(pooled_r1, pooled_n)},
            "r2_strong2026_equal_tools": {"correct": pooled_r2, "accuracy_pct": round(100.0 * pooled_r2 / pooled_n, 1), "ci95": clopper_pearson_ci(pooled_r2, pooled_n)},
            "r3_theseus_cognitive_core": {"correct": pooled_r3, "accuracy_pct": round(100.0 * pooled_r3 / pooled_n, 1), "ci95": clopper_pearson_ci(pooled_r3, pooled_n)},
            "gain_vs_strong2026_pp": round(100.0 * (pooled_r3 - pooled_r2) / pooled_n, 1),
            "discordant_pairs_theseus_vs_strong2026": {"theseus_only": th_wins, "strong_only": st_wins},
            "mcnemar_exact_p": mcnemar_exact_pvalue(st_wins, th_wins),
            "suite_b_pooled_decision_loss": {
                "n": pooled_sb_n,
                "bayes_optimal_loss": round(pooled_opt_loss, 2),
                "strong2026_total_loss": round(pooled_r2_loss, 2),
                "theseus_total_loss": round(pooled_r3_loss, 2),
                "strong2026_mean_excess_loss": round((pooled_r2_loss - pooled_opt_loss) / pooled_sb_n, 3),
                "theseus_mean_excess_loss": round((pooled_r3_loss - pooled_opt_loss) / pooled_sb_n, 3),
            },
        },
    }
    report["sha256"] = _canonical_sha256(report)
    if not offline_only:
        OUT_COG.mkdir(parents=True, exist_ok=True)
        (OUT_COG / "theseus_cognition_results.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    return report


def verify_theseus_cognition_saved() -> dict[str, Any]:
    """Offline cryptographic & cache replay verification (zero API calls, runs in <1s)."""
    suite_a = build_suite_a_silent_dissonance()
    suite_b = build_suite_b_counterfactual_twins()
    anti_cheat = assert_astra_anti_cheat_invariants(suite_a, suite_b)
    controls = evaluate_non_llm_script_baselines(suite_a, suite_b)

    res_file = OUT_COG / "theseus_cognition_results.json"
    if not res_file.exists():
        return {"verified": False, "anti_cheat": anti_cheat, "controls": controls, "reason": "results_not_generated_yet"}

    saved = json.loads(res_file.read_text(encoding="utf-8"))
    sha_ok = _canonical_sha256(saved) == saved.get("sha256")
    replayed = run_theseus_cognition_benchmark(list(saved["models"].keys()), offline_only=True)
    replay_match = replayed["sha256"] == saved.get("sha256")
    return {
        "verified": bool(sha_ok and replay_match and anti_cheat["math_invariants_verified"]),
        "sha256_ok": sha_ok,
        "offline_cache_replay_exact": replay_match,
        "sha256": saved.get("sha256"),
        "pooled": saved.get("pooled"),
        "non_llm_controls": controls,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="THESEUS Cognitive Core Benchmark (Astra Falsification Standard)")
    parser.add_argument("--run", action="store_true", help="Run live benchmark on Claude Sonnet 5.5 + GPT-6.2-Sol")
    parser.add_argument("--verify", action="store_true", help="Offline SHA-256 & cached response replay verification")
    parser.add_argument("--controls-only", action="store_true", help="Run anti-cheat assertions and non-LLM script baselines")
    parser.add_argument("--models", type=str, default="claude-sonnet-5-5,gpt-6.2-sol", help="Comma-separated model IDs")
    parser.add_argument("--workers", type=int, default=3, help="Parallel worker threads per model")
    args = parser.parse_args()

    if args.controls_only:
        sa = build_suite_a_silent_dissonance()
        sb = build_suite_b_counterfactual_twins()
        print(json.dumps({
            "anti_cheat": assert_astra_anti_cheat_invariants(sa, sb),
            "controls": evaluate_non_llm_script_baselines(sa, sb),
        }, ensure_ascii=False, indent=2))
        return

    if args.verify:
        v = verify_theseus_cognition_saved()
        print(json.dumps(v, ensure_ascii=False, indent=2))
        if not v.get("verified"):
            raise SystemExit(1)
        return

    if args.run:
        m_list = [m.strip() for m in args.models.split(",") if m.strip()]
        rep = run_theseus_cognition_benchmark(m_list, offline_only=False, max_workers=args.workers)
        print(json.dumps({
            "sha256": rep["sha256"],
            "anti_cheat": rep["anti_cheat_assertions"],
            "controls": rep["non_llm_script_and_domain_rule_controls"],
            "pooled": rep["pooled"],
            "by_model": {k: v["combined_24"] for k, v in rep["models"].items()},
        }, ensure_ascii=False, indent=2))
        return

    parser.print_help()


if __name__ == "__main__":
    main()
