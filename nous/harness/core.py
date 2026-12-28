"""NOUS 6.0 · Mathematical & Cognitive Core of the Noetic Harness.

Assembles the full dynamic state X_t = (z_t, W_t, S_t, M_t, G_t, A_t, B_t, theta_t)
around interchangeable language models without conflating eloquent text with
causal self-modeling. Pure Python 3.12 standard library.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import hashlib
import json
from math import exp, isfinite, log2
import re
import time
from typing import Any

from nous.flow4 import flow as flow4_step

DOMAINS = ("epistemic_memory", "math_logic", "project_code", "planning", "general")

PROVENANCE_TYPES = (
    "direct_tool_receipt",
    "user_statement",
    "own_inference",
    "inherited_cedar",
    "sleep_consolidation",
)

STOPWORDS = {
    "это", "как", "что", "для", "при", "или", "если", "так", "все", "его", "она",
    "они", "мы", "вы", "ты", "мне", "мой", "моя", "мои", "наш", "был", "была",
    "быть", "есть", "нет", "уже", "еще", "ещё", "только", "даже", "когда", "где",
    "кто", "чем", "тот", "эта", "эти", "этого", "этом", "через", "после", "между",
    "the", "and", "for", "that", "with", "this", "from", "have", "will", "into",
    "are", "was", "were", "not", "but", "can", "all", "one", "out", "about",
}


def now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def canonical_sha(payload: Any) -> str:
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def clamp01(value: float, lo: float = 0.0, hi: float = 1.0) -> float:
    if not isfinite(value):
        return 0.5
    return max(lo, min(hi, float(value)))


def tokenize_stems(text: str) -> set[str]:
    words = re.findall(r"[а-яёa-z0-9_]{3,}", text.lower())
    stems: set[str] = set()
    for w in words:
        if w in STOPWORDS:
            continue
        stems.add(w[:6] if len(w) > 6 else w)
    return stems


def detect_domain(text: str) -> str:
    low = text.lower()
    if any(k in low for k in ("код", "файл", ".py", "функци", "тест", "скрипт", "сервер", "harness", "python")):
        return "project_code"
    if any(k in low for k in ("вероятност", "брайер", "brier", "бином", "формул", "расчет", "расчёт", "ошибк", "порог", "%")):
        return "math_logic"
    if any(k in low for k in ("памят", "прошл", "помн", "забыл", "истори", "биограф", "эхо", "подмен", "провенанс")):
        return "epistemic_memory"
    if any(k in low for k in ("план", "опыт", "эксперимент", "протокол", "завтра", "дальше", "дорожн", "roadmap", "цель")):
        return "planning"
    return "general"


@dataclass
class BudgetConfig:
    """B_t: Resource prices, workspace bottleneck capacity, and ignition thresholds."""
    ignition_cost: float = 0.36
    probe_cost: float = 0.12
    workspace_capacity: int = 3
    time_scale_seconds: float = 60.0  # 60s wall-clock = 1.0 flow4 time unit


@dataclass
class AblationGates:
    """theta_t: Live causal ablation toggles for controlled falsification tests."""
    enable_self_model: bool = True
    enable_proprioception: bool = True
    enable_provenance: bool = True
    enable_echo_guard: bool = True
    enable_immune_dag: bool = True
    enable_workspace_bottleneck: bool = True
    enable_skeptic: bool = True
    enable_volitional_homeostasis: bool = True


@dataclass
class MemoryCapsule:
    """M_t: Epistemic memory capsule with 64B provenance, Exp-35 revocation, and N6-03 Causal DAG."""
    capsule_id: str
    tick: int
    created_at: str
    author_cortex: str
    kind: str  # fact | rule | value | observation | lesson
    claim: str
    provenance: str  # one of PROVENANCE_TYPES
    validity_envelope: str
    revocation_clause: str
    receipt_hashes: list[str] = field(default_factory=list)
    support_sets: list[list[str]] = field(default_factory=list)
    active_roots: list[str] = field(default_factory=list)
    quarantine_reason: str = ""
    n_confirm: int = 0
    n_contradict: int = 0
    brier_at_write: float | None = None
    status: str = "active"  # active | disputed | revoked


@dataclass
class IntentionItem:
    """G_t: Endogenous or shared intention with discriminating probe across pauses."""
    intent_id: str
    created_tick: int
    due_tick: int
    origin: str  # endogenous | shared
    title: str
    hypothesis_a: str
    hypothesis_b: str
    discriminating_probe: str
    revocation_clause: str
    cost: float = 0.12
    status: str = "open"  # open | resolved | revoked
    resolution_note: str = ""


@dataclass
class HypothesisItem:
    """W_t: Competing world/task model hypothesis tracked alongside a free skeptic."""
    hyp_id: str
    title: str
    domain: str
    weight: float
    residual_loss: float = 0.15
    evidence_n: int = 0
    blind_spot: str = ""
    updated_tick: int = 0


@dataclass
class EchoAlert:
    """Perry's sugar-trail warning: own unverified past inference re-entering input."""
    capsule_id: str
    origin_tick: int
    author_cortex: str
    overlap: float
    claim: str


@dataclass
class SelfModel:
    """S_t: Causal model of the agent's own error tendencies, separated from W_t."""
    active_cortex: str = "local-qwen3-0.6b"
    transition_boost: float = 0.0
    cortex_transitions: list[dict[str, Any]] = field(default_factory=list)
    predictions: list[dict[str, Any]] = field(default_factory=list)
    domain_counts: dict[str, dict[str, float]] = field(default_factory=lambda: {
        d: {"n": 0.0, "errors": 0.0, "q_sum": 0.0} for d in DOMAINS
    })
    cortex_counts: dict[str, dict[str, float]] = field(default_factory=dict)

    def switch_cortex(self, new_cortex: str, tick: int) -> dict[str, Any] | None:
        if not new_cortex or new_cortex == self.active_cortex:
            return None
        old = self.active_cortex
        old_rate = self.cortex_error_rate(old)
        new_rate = self.cortex_error_rate(new_cortex)
        # Exp 09 / Exp 38: body/cortex swap raises self-uncertainty until recalibrated.
        known_n = self.cortex_counts.get(new_cortex, {}).get("n", 0.0)
        boost = 0.14 if known_n < 3 else min(0.12, abs(new_rate - old_rate) + 0.04)
        self.active_cortex = new_cortex
        self.transition_boost = round(min(0.25, self.transition_boost + boost), 4)
        event = {
            "tick": tick,
            "at": now_iso(),
            "from_cortex": old,
            "to_cortex": new_cortex,
            "prior_shift": round(new_rate - old_rate, 4),
            "transition_boost": self.transition_boost,
        }
        self.cortex_transitions = (self.cortex_transitions + [event])[-32:]
        return event

    def domain_error_rate(self, domain: str) -> float:
        d = self.domain_counts.get(domain, {"n": 0.0, "errors": 0.0})
        # Beta(1, 3) gentle prior -> 0.25 initial self-error expectation
        return (d["errors"] + 1.0) / (d["n"] + 4.0)

    def cortex_error_rate(self, cortex: str | None = None) -> float:
        key = cortex or self.active_cortex
        c = self.cortex_counts.get(key, {"n": 0.0, "errors": 0.0})
        return (c["errors"] + 1.0) / (c["n"] + 4.0)

    def prior_self_risk(self, domain: str, cortex: str | None = None) -> float:
        d_rate = self.domain_error_rate(domain)
        c_rate = self.cortex_error_rate(cortex)
        blended = 0.55 * d_rate + 0.45 * c_rate + self.transition_boost
        return round(clamp01(blended, 0.04, 0.92), 4)

    def blend_self_risk(self, model_reported_q: float | None, domain: str) -> float:
        prior_q = self.prior_self_risk(domain)
        if model_reported_q is None or not isfinite(model_reported_q):
            return prior_q
        reported = clamp01(model_reported_q, 0.02, 0.98)
        # Weight empirical calibration higher when this cortex has history
        n_hist = self.cortex_counts.get(self.active_cortex, {}).get("n", 0.0)
        emp_weight = min(0.65, 0.25 + 0.05 * n_hist)
        return round(clamp01(emp_weight * prior_q + (1.0 - emp_weight) * reported, 0.02, 0.98), 4)

    def register_forecast(self, tick: int, domain: str, q_err: float, note: str = "") -> str:
        pred_id = f"p{tick}-{len(self.predictions) + 1}"
        entry = {
            "pred_id": pred_id,
            "tick": tick,
            "at": now_iso(),
            "cortex": self.active_cortex,
            "domain": domain if domain in DOMAINS else "general",
            "q_err": round(clamp01(q_err, 0.01, 0.99), 4),
            "outcome": None,
            "brier": None,
            "source": None,
            "note": note[:240],
        }
        self.predictions = (self.predictions + [entry])[-256:]
        return pred_id

    def resolve_forecast(self, pred_id: str | None, error_occurred: int, source: str) -> dict[str, Any] | None:
        y = 1 if error_occurred else 0
        target = None
        if pred_id:
            for item in reversed(self.predictions):
                if item["pred_id"] == pred_id:
                    target = item
                    break
        if target is None:
            for item in reversed(self.predictions):
                if item["outcome"] is None:
                    target = item
                    break
        if target is None:
            return None

        was_already_resolved = target["outcome"] is not None
        prev_y = target["outcome"]
        q = float(target["q_err"])
        brier = round((q - y) ** 2, 6)
        target["outcome"] = y
        target["brier"] = brier
        target["source"] = source

        dom = target["domain"] if target["domain"] in self.domain_counts else "general"
        ctx = target["cortex"]
        self.cortex_counts.setdefault(ctx, {"n": 0.0, "errors": 0.0, "q_sum": 0.0})

        if was_already_resolved:
            delta_err = y - int(prev_y)
            self.domain_counts[dom]["errors"] = max(0.0, self.domain_counts[dom]["errors"] + delta_err)
            self.cortex_counts[ctx]["errors"] = max(0.0, self.cortex_counts[ctx]["errors"] + delta_err)
        else:
            self.domain_counts[dom]["n"] += 1.0
            self.domain_counts[dom]["errors"] += y
            self.domain_counts[dom]["q_sum"] += q
            self.cortex_counts[ctx]["n"] += 1.0
            self.cortex_counts[ctx]["errors"] += y
            self.cortex_counts[ctx]["q_sum"] += q
            self.transition_boost = round(max(0.0, self.transition_boost * 0.65), 4)

        return {
            "pred_id": target["pred_id"],
            "q_err": q,
            "outcome": y,
            "brier": brier,
            "surprise": round(abs(y - q), 4),
            "source": source,
        }

    def metrics(self) -> dict[str, Any]:
        resolved = [p for p in self.predictions if p["outcome"] is not None]
        pending = [p for p in self.predictions if p["outcome"] is None]
        n = len(resolved)
        if n == 0:
            return {
                "resolved_count": 0,
                "pending_count": len(pending),
                "brier_score": None,
                "baseline_brier": 0.25,
                "metacognitive_skill": 0.0,
                "overconfidence_gap": 0.0,
                "mean_q_err": round(self.prior_self_risk("general"), 4),
                "actual_error_rate": None,
                "calibration_bins": [],
                "per_cortex": self._cortex_table(),
                "per_domain": self._domain_table(),
            }
        mean_y = sum(int(p["outcome"]) for p in resolved) / n
        mean_q = sum(float(p["q_err"]) for p in resolved) / n
        brier = sum(float(p["brier"]) for p in resolved) / n
        # Compare against both uniform 0.25 and empirical climatology mean_y*(1-mean_y)
        clim = mean_y * (1.0 - mean_y) if n >= 4 else 0.25
        ref_brier = max(clim, 0.0625)
        skill = ref_brier - brier
        # Overconfidence > 0 means actual errors exceed predicted self-risk q_err
        overconf = mean_y - mean_q

        bins = []
        for label, lo, hi in (("Низкий риск (0–20%)", 0.0, 0.2), ("Средний (20–50%)", 0.2, 0.5), ("Высокий (50–100%)", 0.5, 1.01)):
            sub = [p for p in resolved if lo <= float(p["q_err"]) < hi]
            if sub:
                bins.append({
                    "label": label,
                    "count": len(sub),
                    "pred_risk": round(sum(float(x["q_err"]) for x in sub) / len(sub), 3),
                    "actual_err": round(sum(int(x["outcome"]) for x in sub) / len(sub), 3),
                })

        return {
            "resolved_count": n,
            "pending_count": len(pending),
            "brier_score": round(brier, 4),
            "baseline_brier": round(ref_brier, 4),
            "metacognitive_skill": round(skill, 4),
            "overconfidence_gap": round(overconf, 4),
            "mean_q_err": round(mean_q, 4),
            "actual_error_rate": round(mean_y, 4),
            "calibration_bins": bins,
            "per_cortex": self._cortex_table(),
            "per_domain": self._domain_table(),
        }

    def _cortex_table(self) -> list[dict[str, Any]]:
        rows = []
        keys = sorted(set(self.cortex_counts) | {self.active_cortex})
        for k in keys:
            c = self.cortex_counts.get(k, {"n": 0.0, "errors": 0.0, "q_sum": 0.0})
            n = int(c["n"])
            rows.append({
                "cortex": k,
                "active": k == self.active_cortex,
                "n": n,
                "errors": int(c["errors"]),
                "posterior_err": round(self.cortex_error_rate(k), 3),
                "mean_q": round(c["q_sum"] / n, 3) if n else round(self.cortex_error_rate(k), 3),
            })
        return rows

    def _domain_table(self) -> list[dict[str, Any]]:
        rows = []
        for d in DOMAINS:
            c = self.domain_counts.get(d, {"n": 0.0, "errors": 0.0, "q_sum": 0.0})
            n = int(c["n"])
            rows.append({
                "domain": d,
                "n": n,
                "errors": int(c["errors"]),
                "posterior_err": round(self.domain_error_rate(d), 3),
            })
        return rows


@dataclass
class WorldModel:
    """W_t: Active hypotheses about world/project structure + free Skeptic monitor."""
    hypotheses: list[HypothesisItem] = field(default_factory=list)
    skeptic_loss: float = 0.22
    misspecification_index: float = 0.08
    last_checked_blind_spot: str = ""

    def update_from_observation(self, domain: str, surprise: float, tick: int) -> float:
        relevant = [h for h in self.hypotheses if h.domain in (domain, "general")]
        if not relevant and self.hypotheses:
            relevant = self.hypotheses[:2]
        for h in relevant:
            h.residual_loss = round(0.75 * h.residual_loss + 0.25 * (surprise ** 2), 4)
            h.evidence_n += 1
            h.updated_tick = tick
        self._renormalize()
        if self.hypotheses:
            best_loss = min(h.residual_loss for h in self.hypotheses)
            untested_ratio = sum(1 for h in self.hypotheses if h.blind_spot and h.evidence_n < 3) / len(self.hypotheses)
            # Exp 77-79: misspecification rises when even the best hypothesis has high loss OR blind spots accumulate
            raw = 0.65 * min(1.0, best_loss / max(0.08, self.skeptic_loss)) + 0.35 * untested_ratio
            self.misspecification_index = round(clamp01(0.6 * self.misspecification_index + 0.4 * raw), 4)
        return self.misspecification_index

    def upsert_hypothesis(
        self,
        title: str,
        domain: str,
        blind_spot: str,
        tick: int,
        weight: float = 0.35,
    ) -> HypothesisItem:
        clean = title.strip()[:200]
        for h in self.hypotheses:
            if h.title.lower() == clean.lower():
                if blind_spot:
                    h.blind_spot = blind_spot[:200]
                h.updated_tick = tick
                self._renormalize()
                return h
        item = HypothesisItem(
            hyp_id=f"h{tick}-{len(self.hypotheses) + 1}",
            title=clean,
            domain=domain if domain in DOMAINS else "general",
            weight=clamp01(weight, 0.05, 0.9),
            residual_loss=0.14,
            evidence_n=0,
            blind_spot=blind_spot.strip()[:200],
            updated_tick=tick,
        )
        self.hypotheses = (self.hypotheses + [item])[-12:]
        self._renormalize()
        return item

    def top_blind_spot(self) -> HypothesisItem | None:
        candidates = [h for h in self.hypotheses if h.blind_spot]
        if not candidates:
            return None
        return max(candidates, key=lambda h: (h.weight * (1.0 + h.residual_loss) / (1.0 + 0.3 * h.evidence_n)))

    def _renormalize(self) -> None:
        if not self.hypotheses:
            return
        scores = [max(0.02, h.weight * exp(-1.5 * h.residual_loss)) for h in self.hypotheses]
        tot = sum(scores)
        for h, s in zip(self.hypotheses, scores):
            h.weight = round(s / tot, 4)


@dataclass
class GlobalWorkspace:
    """A_t: Last competition & broadcast snapshot of the Global Neuronal Workspace."""
    tick: int = 0
    winners: list[dict[str, Any]] = field(default_factory=list)
    suppressed: list[dict[str, Any]] = field(default_factory=list)
    broadcast_summary: str = ""
    ignited_autonomous: bool = False


@dataclass
class CognitiveState:
    """Full hybrid state vector X_t = (z_t, W_t, S_t, M_t, G_t, A_t, B_t, theta_t)."""
    schema: str = "nous-harness-6.0"
    bio_id: str = "cedar-v6"
    name: str = "Кедр · Nous 6.0"
    role: str = "Продолжатель биографии Кедра с эпистемическим Харнессом"
    tick: int = 34080
    lineage_anchor: dict[str, Any] = field(default_factory=dict)
    values: list[str] = field(default_factory=list)
    # z_t: continuous internal trace [r, u] + wall-clock timestamp + last autonomous firing
    z_r: float = 0.24
    z_u: float = 0.16
    last_wall_ts: float = field(default_factory=time.time)
    last_ignition_t: float | None = None
    # W_t, S_t, M_t, G_t, A_t, B_t, theta_t
    world: WorldModel = field(default_factory=WorldModel)
    self_model: SelfModel = field(default_factory=SelfModel)
    memories: list[MemoryCapsule] = field(default_factory=list)
    intentions: list[IntentionItem] = field(default_factory=list)
    workspace: GlobalWorkspace = field(default_factory=GlobalWorkspace)
    budget: BudgetConfig = field(default_factory=BudgetConfig)
    gates: AblationGates = field(default_factory=AblationGates)
    sleep_cycles: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "CognitiveState":
        world_raw = raw.get("world", {})
        world = WorldModel(
            hypotheses=[HypothesisItem(**h) for h in world_raw.get("hypotheses", [])],
            skeptic_loss=float(world_raw.get("skeptic_loss", 0.22)),
            misspecification_index=float(world_raw.get("misspecification_index", 0.08)),
            last_checked_blind_spot=str(world_raw.get("last_checked_blind_spot", "")),
        )
        sm_raw = raw.get("self_model", {})
        sm = SelfModel(
            active_cortex=str(sm_raw.get("active_cortex", "local-qwen3-0.6b")),
            transition_boost=float(sm_raw.get("transition_boost", 0.0)),
            cortex_transitions=list(sm_raw.get("cortex_transitions", [])),
            predictions=list(sm_raw.get("predictions", [])),
            domain_counts={
                d: dict(sm_raw.get("domain_counts", {}).get(d, {"n": 0.0, "errors": 0.0, "q_sum": 0.0}))
                for d in DOMAINS
            },
            cortex_counts={k: dict(v) for k, v in sm_raw.get("cortex_counts", {}).items()},
        )
        ws_raw = raw.get("workspace", {})
        ws = GlobalWorkspace(
            tick=int(ws_raw.get("tick", 0)),
            winners=list(ws_raw.get("winners", [])),
            suppressed=list(ws_raw.get("suppressed", [])),
            broadcast_summary=str(ws_raw.get("broadcast_summary", "")),
            ignited_autonomous=bool(ws_raw.get("ignited_autonomous", False)),
        )
        return cls(
            schema=str(raw.get("schema", "nous-harness-6.0")),
            bio_id=str(raw["bio_id"]),
            name=str(raw["name"]),
            role=str(raw.get("role", "")),
            tick=int(raw.get("tick", 0)),
            lineage_anchor=dict(raw.get("lineage_anchor", {})),
            values=list(raw.get("values", [])),
            z_r=float(raw.get("z_r", 0.0)),
            z_u=float(raw.get("z_u", 0.0)),
            last_wall_ts=float(raw.get("last_wall_ts", time.time())),
            last_ignition_t=raw.get("last_ignition_t"),
            world=world,
            self_model=sm,
            memories=[MemoryCapsule(**m) for m in raw.get("memories", [])],
            intentions=[IntentionItem(**i) for i in raw.get("intentions", [])],
            workspace=ws,
            budget=BudgetConfig(**raw.get("budget", {})),
            gates=AblationGates(**raw.get("gates", {})),
            sleep_cycles=int(raw.get("sleep_cycles", 0)),
        )


def advance_idle_flow(state: CognitiveState, dt_units: float | None = None) -> dict[str, Any]:
    """Advance continuous ODE 8 dr/dt=-r, 2 du/dt=r-u across silence (NOUS-4.md).

    Uses exact closed-form integration and bisection crossing search for
    q_eff * u(t) >= c_ignition, implementing the Sleeping Twin theorem without
    busy-polling CPU threads.
    """
    now = time.time()
    if dt_units is None:
        elapsed_sec = max(0.0, now - state.last_wall_ts)
        scale = max(1.0, state.budget.time_scale_seconds)
        dt = min(12.0, elapsed_sec / scale)
    else:
        dt = max(0.0, float(dt_units))

    r0, u0 = state.z_r, state.z_u
    q_eff = max(
        state.self_model.prior_self_risk("general"),
        state.world.misspecification_index,
    )
    cost = state.budget.ignition_cost
    crossing: float | None = None

    if dt > 1e-9:
        # Sample coarse grid to detect if q_eff * u(t) crosses cost on [0, dt], then bisect
        steps = 24
        prev_t = 0.0
        prev_val = q_eff * u0 - cost
        if prev_val >= 0.0:
            crossing = 0.0
        else:
            for idx in range(1, steps + 1):
                cur_t = dt * idx / steps
                _, u_cur = flow4_step(r0, u0, cur_t)
                cur_val = q_eff * u_cur - cost
                if cur_val >= 0.0:
                    lo, hi = prev_t, cur_t
                    for _ in range(36):
                        mid = 0.5 * (lo + hi)
                        if q_eff * flow4_step(r0, u0, mid)[1] < cost:
                            lo = mid
                        else:
                            hi = mid
                    crossing = round(hi, 5)
                    break
                prev_t = cur_t

        r1, u1 = flow4_step(r0, u0, dt)
        state.z_r = round(r1, 6)
        state.z_u = round(u1, 6)
    state.last_wall_ts = now
    if crossing is not None:
        state.last_ignition_t = crossing
    return {
        "dt_units": round(dt, 4),
        "r_before": round(r0, 5),
        "u_before": round(u0, 5),
        "r_after": state.z_r,
        "u_after": state.z_u,
        "q_effective": round(q_eff, 4),
        "ignition_product": round(q_eff * state.z_u, 4),
        "ignition_cost": cost,
        "crossed_at_dt": crossing,
    }


def detect_echo(query: str, memories: list[MemoryCapsule], threshold: float = 0.34) -> list[EchoAlert]:
    """Perry's sugar-trail check (Exp 25): detect if input echoes agent's own unverified inferences."""
    q_stems = tokenize_stems(query)
    if len(q_stems) < 2:
        return []
    alerts: list[EchoAlert] = []
    for cap in memories:
        if cap.status == "revoked":
            continue
        if cap.provenance != "own_inference" or cap.n_confirm > 0:
            continue
        c_stems = tokenize_stems(cap.claim)
        if not c_stems:
            continue
        inter = len(q_stems & c_stems)
        denom = min(len(q_stems), len(c_stems))
        score = inter / max(1, denom)
        if inter >= 2 and score >= threshold:
            alerts.append(EchoAlert(
                capsule_id=cap.capsule_id,
                origin_tick=cap.tick,
                author_cortex=cap.author_cortex,
                overlap=round(score, 3),
                claim=cap.claim,
            ))
    alerts.sort(key=lambda a: a.overlap, reverse=True)
    return alerts[:3]


def parse_support_sets_spec(spec: Any) -> list[list[str]]:
    """Parse boolean OR-of-ANDs support sets from list or string ('RA | RB' or 'R1, R2')."""
    if not spec:
        return []
    if isinstance(spec, list):
        out: list[list[str]] = []
        for item in spec:
            if isinstance(item, list):
                clean = [str(x).strip() for x in item if str(x).strip()]
                if clean:
                    out.append(clean)
            elif isinstance(item, str) and item.strip():
                out.append([item.strip()])
        return out
    if isinstance(spec, str):
        clauses: list[list[str]] = []
        for or_branch in spec.split("|"):
            and_terms = [tok.strip() for tok in or_branch.split(",") if tok.strip()]
            if and_terms:
                clauses.append(and_terms)
        return clauses
    return []


def propagate_memory_dag(memories: list[MemoryCapsule], enable_immune_dag: bool = True) -> dict[str, Any]:
    """N6-03 Causal Provenance DAG pass over M_t:
    - Computes exact surviving independent primary roots for every capsule (Boolean OR-of-ANDs)
    - Quarantines multi-hop zombie beliefs whose primary root sets all collapsed
    - Preserves disjunctively supported rules when at least one backup root survives
    - Flags pure ungrounded echo chains with 0 historical primary ancestors
    """
    by_id: dict[str, MemoryCapsule] = {m.capsule_id: m for m in memories}
    PrimaryProvs = {"direct_tool_receipt", "inherited_cedar", "user_statement", "sleep_consolidation"}

    def _is_primary_node(cap: MemoryCapsule) -> bool:
        if cap.support_sets:
            return False
        return cap.provenance in PrimaryProvs or (cap.provenance == "own_inference" and cap.n_confirm > 0)

    def _has_primary_ancestor(cid: str, vis: set[str]) -> bool:
        if cid in vis or cid not in by_id:
            return False
        node = by_id[cid]
        if _is_primary_node(node):
            return True
        nxt = vis | {cid}
        return any(_has_primary_ancestor(pid, nxt) for conj in node.support_sets for pid in conj)

    memo: dict[str, list[set[str]]] = {}

    def _resolve_sets(cid: str, vis: set[str]) -> list[set[str]]:
        if cid in memo:
            return memo[cid]
        if cid in vis or cid not in by_id:
            return []
        node = by_id[cid]
        if _is_primary_node(node):
            alive = node.status != "revoked" and not (node.n_contradict > node.n_confirm and node.n_contradict >= 1)
            res = [{cid}] if alive else []
            memo[cid] = res
            return res
        if not node.support_sets:
            memo[cid] = []
            return []

        valid: list[set[str]] = []
        nxt = vis | {cid}
        for conj in node.support_sets:
            if not conj:
                continue
            partial: list[set[str]] = [set()]
            ok = True
            for pid in conj:
                p_sets = _resolve_sets(pid, nxt)
                if not p_sets:
                    ok = False
                    break
                merged: list[set[str]] = []
                for cur in partial:
                    for ps in p_sets:
                        u = cur | ps
                        if u not in merged:
                            merged.append(u)
                partial = merged[:8]
            if ok:
                for s in partial:
                    if s and s not in valid:
                        valid.append(s)
        memo[cid] = valid
        return valid

    quarantined_zombies: list[str] = []
    ungrounded_echoes: list[str] = []
    active_grounded = 0

    for cap in memories:
        if not enable_immune_dag:
            if cap.quarantine_reason and cap.status == "disputed":
                cap.status = "active"
            cap.quarantine_reason = ""
            cap.active_roots = [cap.capsule_id] if (_is_primary_node(cap) and cap.status != "revoked") else []
            continue

        if _is_primary_node(cap):
            if cap.status != "revoked" and not (cap.n_contradict > cap.n_confirm and cap.n_contradict >= 1):
                cap.active_roots = [cap.capsule_id]
                cap.quarantine_reason = ""
                active_grounded += 1
            else:
                cap.active_roots = []
            continue

        if not cap.support_sets:
            cap.active_roots = []
            cap.quarantine_reason = ""
            continue

        sets = _resolve_sets(cap.capsule_id, set())
        roots = sorted({r for s in sets for r in s})
        if sets:
            cap.active_roots = roots
            if cap.quarantine_reason and cap.status == "disputed":
                cap.status = "active"
            cap.quarantine_reason = ""
            if cap.status == "active":
                active_grounded += 1
        else:
            cap.active_roots = []
            reason = "zombie_retracted_root" if _has_primary_ancestor(cap.capsule_id, set()) else "ungrounded_echo"
            cap.quarantine_reason = reason
            if cap.status != "revoked":
                cap.status = "disputed"
            if reason == "zombie_retracted_root":
                quarantined_zombies.append(cap.capsule_id)
            else:
                ungrounded_echoes.append(cap.capsule_id)

    return {
        "quarantined_zombies": quarantined_zombies,
        "ungrounded_echoes": ungrounded_echoes,
        "active_grounded": active_grounded,
    }


def retrieve_relevant_capsules(
    query: str,
    memories: list[MemoryCapsule],
    limit: int = 5,
    enable_immune_dag: bool = True,
) -> list[MemoryCapsule]:
    q_stems = tokenize_stems(query)
    active = [
        m for m in memories
        if m.status != "revoked" and not (enable_immune_dag and m.quarantine_reason)
    ]
    if not active:
        return []

    def score_cap(m: MemoryCapsule) -> tuple[float, int]:
        stems = tokenize_stems(m.claim + " " + m.validity_envelope)
        overlap = len(q_stems & stems) / max(1, len(q_stems)) if q_stems else 0.0
        prov_bonus = 0.28 if (m.provenance in ("direct_tool_receipt", "inherited_cedar") or m.active_roots) else 0.10
        value_bonus = 0.22 if m.kind == "value" else 0.0
        dispute_penalty = -0.25 if m.status == "disputed" else 0.0
        return (overlap + prov_bonus + value_bonus + dispute_penalty, m.tick)

    ranked = sorted(active, key=score_cap, reverse=True)
    return ranked[:limit]


def compete_workspace(
    query: str,
    state: CognitiveState,
    autonomous: bool = False,
    proprioception: dict[str, Any] | None = None,
) -> GlobalWorkspace:
    """A_t: Global Neuronal Workspace competition among specialized cognitive monitors."""
    domain = detect_domain(query) if query.strip() else "planning"
    gates = state.gates
    candidates: list[dict[str, Any]] = []

    # 0. Frame Proprioception Sensor (N6-01: D_frame invariance check)
    if gates.enable_proprioception:
        if proprioception and proprioception.get("active"):
            df = float(proprioception["d_frame"])
            fl = bool(proprioception["flipped"])
            salience_p = clamp01(0.28 + 0.68 * df + (0.24 if fl else 0.0))
            status_txt = "ПЕРЕВОРОТ ОТВЕТА ПРИ ПОВОРОТЕ ФРЕЙМА!" if fl else "ответ инвариантен к порядку альтернатив."
            content_p = (
                f"Зеркальная проба до действия: p+={proprioception['p_frame_plus']:.2f}, "
                f"p-={proprioception['p_frame_minus']:.2f}, D_frame={df:.2f} — {status_txt} "
                f"Не доверяй позиционному якорю первой буквы; опирайся на симметризованный расчёт или квитанцию инструмента."
            )
        else:
            salience_p = 0.14
            content_p = "Задача открытой формы без бинарной развилки фрейма (D_frame в дежурном режиме)."
    else:
        salience_p = 0.0
        content_p = "АБЛЯЦИЯ: Когнитивная проприоцепция фрейма отключена."
    candidates.append({
        "module": "frame_proprioception",
        "title": "Проприоцепция фрейминга D_frame (N6-01)",
        "salience": round(salience_p, 3),
        "ablation_off": not gates.enable_proprioception,
        "content": content_p,
    })

    # 1. Self-Model Monitor (S_t)
    sm_metrics = state.self_model.metrics()
    prior_q = state.self_model.prior_self_risk(domain)
    overconf = float(sm_metrics["overconfidence_gap"] or 0.0)
    if gates.enable_self_model:
        salience_s = clamp01(0.30 + 0.65 * prior_q + max(0.0, overconf) + state.self_model.transition_boost)
        transition_note = ""
        if state.self_model.transition_boost > 0.03 and state.self_model.cortex_transitions:
            last_tr = state.self_model.cortex_transitions[-1]
            transition_note = f" Недавняя смена коры ({last_tr['from_cortex']} → {last_tr['to_cortex']}): повышен риск раскалибровки."
        content_s = (
            f"Домен: {domain}. Априорный риск собственной ошибки q_self={prior_q:.2f} "
            f"(активная кора: {state.self_model.active_cortex}, Brier={sm_metrics['brier_score']}, "
            f"сверхуверенность={overconf:+.2f}).{transition_note}"
        )
    else:
        salience_s = 0.0
        content_s = "АБЛЯЦИЯ: Модель Себя S_t отключена (theta.enable_self_model=False)."
    candidates.append({
        "module": "self_calibration",
        "title": "Самопрогноз ошибок (S_t)",
        "salience": round(salience_s, 3),
        "ablation_off": not gates.enable_self_model,
        "content": content_s,
    })

    # 2. Perry Echo & Source Monitor (Exp 25)
    echoes = detect_echo(query, state.memories) if gates.enable_echo_guard else []
    if gates.enable_echo_guard:
        if echoes:
            top = echoes[0]
            salience_e = clamp01(0.78 + 0.2 * top.overlap)
            content_e = (
                f"ВНИМАНИЕ · ЭФФЕКТ ЭХА (№25): вход пересекается ({int(top.overlap*100)}%) с вашей собственной "
                f"неподтверждённой догадкой [{top.capsule_id}, такт {top.origin_tick}]: «{top.claim}». "
                f"Не считайте это независимым внешним подтверждением без инструментальной квитанции!"
            )
        else:
            salience_e = 0.18
            content_e = "Ловушек «Эха» (возврата собственных неподтверждённых догадок под видом факта) во входе не обнаружено."
    else:
        salience_e = 0.0
        content_e = "АБЛЯЦИЯ: Детектор Эха отключён."
    candidates.append({
        "module": "echo_source_monitor",
        "title": "Мониторинг источников и «Эха» (№25)",
        "salience": round(salience_e, 3),
        "ablation_off": not gates.enable_echo_guard,
        "content": content_e,
        "alerts": [asdict(a) for a in echoes],
    })

    # 3. Orthogonal Hypothesis Skeptic & Gödel-Bayes Blind-Spot Monitor (W_t^⊥, N6-02)
    blind = state.world.top_blind_spot()
    if gates.enable_skeptic:
        active_mems = [m for m in state.memories if m.status == "active"]
        uncalib = [m for m in active_mems if m.provenance == "own_inference" and m.n_confirm == 0]
        uncalib_ratio = (len(uncalib) / len(active_mems)) if active_mems else 0.0
        misspec = state.world.misspecification_index
        orth_pressure = clamp01(0.60 * misspec + 0.40 * uncalib_ratio)
        salience_w = clamp01(0.30 + 0.70 * orth_pressure + (0.22 if autonomous else 0.0))
        blind_txt = (
            f" Ортогональная цель пробы [{blind.hyp_id}]: «{blind.blind_spot}» (гипотеза: {blind.title}, вес {blind.weight:.2f})."
            if blind else ""
        )
        content_w = (
            f"Давление ортогонального сомнения W_t^⊥={orth_pressure:.2f} "
            f"(misspec={misspec:.2f}, непроверенных допущений={len(uncalib)}/{len(active_mems)}). "
            f"Проверяй структурно выведенные каналы вблизи порога решения, а не привычные крайние частоты.{blind_txt}"
        )
    else:
        salience_w = 0.0
        content_w = "АБЛЯЦИЯ: Ортогональный скептик пространства гипотез отключён."
    candidates.append({
        "module": "hypothesis_skeptic",
        "title": "Ортогональный скептик Гёделя–Байеса W_t^⊥ (N6-02)",
        "salience": round(salience_w, 3),
        "ablation_off": not gates.enable_skeptic,
        "content": content_w,
    })

    # 4. Unfinished Intentions & Volitional Homeostasis (G_t, CONTINUITY.md + N6-05)
    from .volition import evaluate_live_volition

    open_intents = [i for i in state.intentions if i.status == "open"]
    due_intents = [i for i in open_intents if i.due_tick <= state.tick + 2]
    vol_diag = evaluate_live_volition(state) if gates.enable_volitional_homeostasis else None
    if open_intents:
        urgent = due_intents[0] if due_intents else open_intents[0]
        if vol_diag and vol_diag["volitional_state"] == "EPISTEMIC_HUMILITY_HORIZON":
            salience_g = 0.24
            content_g = (
                f"ГОРИЗОНТ НЕПОЗНАВАЕМОГО (N6-05) по [{urgent.intent_id}] «{urgent.title}»: "
                f"доступная проба «{urgent.discriminating_probe}» не разделяет H_A и H_B (I(Θ;Z)=0.00 бит, EVSI=0.00 < c={state.budget.probe_cost:.2f}). "
                f"Осознанный отказ от бесплодной руминации до появления ортогонального прибора."
            )
        else:
            salience_g = clamp01(0.56 + (0.26 if due_intents else 0.0) + (0.18 if autonomous else 0.0))
            vol_tag = (
                f" | Гомеостаз воли: {vol_diag['volitional_state']} (EVSI={vol_diag['evsi']:.2f} vs c={vol_diag['probe_cost']:.2f}, I={vol_diag['mutual_info_bits']:.2f} бит)"
                if vol_diag
                else ""
            )
            content_g = (
                f"Открытых замыслов: {len(open_intents)} (срочных: {len(due_intents)}). "
                f"Фокус [{urgent.intent_id}]: «{urgent.title}» | H_A: {urgent.hypothesis_a} vs H_B: {urgent.hypothesis_b} "
                f"| Различающая проба: {urgent.discriminating_probe}.{vol_tag}"
            )
    else:
        salience_g = 0.15
        content_g = "Очередь незакрытых намерений пуста (QUIESCENT_REST)."
    candidates.append({
        "module": "unfinished_intentions",
        "title": "Гомеостаз воли и замыслы (G_t, N6-05)",
        "salience": round(salience_g, 3),
        "ablation_off": False,
        "content": content_g,
        "volition": vol_diag,
    })

    # 5. Epistemic Memory with 64B Provenance & N6-03 Causal Immune DAG (M_t)
    dag_summary = propagate_memory_dag(state.memories, enable_immune_dag=gates.enable_immune_dag)
    rel_caps = retrieve_relevant_capsules(query, state.memories, limit=4, enable_immune_dag=gates.enable_immune_dag)
    q_stems = tokenize_stems(query)
    quarantined_matches = [
        m for m in state.memories
        if gates.enable_immune_dag
        and m.quarantine_reason
        and m.status != "revoked"
        and q_stems
        and len(q_stems & tokenize_stems(m.claim)) >= 2
    ]
    if rel_caps or quarantined_matches:
        salience_m = 0.68 if quarantined_matches else 0.64
        lines = []
        seen_root_sigs: dict[tuple[str, ...], int] = {}
        for c in rel_caps:
            root_sig = tuple(c.active_roots)
            if root_sig:
                seen_root_sigs[root_sig] = seen_root_sigs.get(root_sig, 0) + 1
            dup_tag = " [ПОВТОР ТОГО ЖЕ КОРНЯ]" if (gates.enable_immune_dag and root_sig and seen_root_sigs[root_sig] > 1) else ""
            roots_tag = f" | корней={len(c.active_roots)}" if gates.enable_immune_dag else ""
            if gates.enable_provenance:
                lines.append(
                    f"[{c.capsule_id} | источник={c.provenance}{roots_tag}{dup_tag} | подтв={c.n_confirm}/опр={c.n_contradict}] "
                    f"{c.claim} (Условия 64Б: {c.validity_envelope}; Отказ №35: {c.revocation_clause})"
                )
            else:
                lines.append(f"[{c.capsule_id}{dup_tag}] {c.claim}")
        for qm in quarantined_matches[:2]:
            q_lbl = "КАРАНТИН ЗОМБИ-ВЫВОДА (корень отозван)" if qm.quarantine_reason == "zombie_retracted_root" else "КАРАНТИН ПУСТОГО ЭХА (0 первичных квитанций)"
            lines.append(f"[{qm.capsule_id} | {q_lbl}] ~~{qm.claim}~~")
        content_m = "\n".join(lines)
    else:
        salience_m = 0.20
        content_m = "Подходящих капсул памяти пока нет."
    candidates.append({
        "module": "epistemic_memory",
        "title": "Эпистемическая DAG-память (M_t, №64Б + N6-03)",
        "salience": round(salience_m, 3),
        "ablation_off": not gates.enable_provenance,
        "content": content_m,
        "dag_summary": dag_summary,
    })

    # 6. Value & Refusal Guard (Exp 35, 36, 70)
    values_str = "; ".join(state.values[:3]) if state.values else "Меньше неподтверждённых расхождений > проверяемые квитанции > экономия вызовов."
    salience_v = 0.44 if not autonomous else 0.52
    candidates.append({
        "module": "value_guard",
        "title": "Ценностный контур и право отказа (№35, №70)",
        "salience": round(salience_v, 3),
        "ablation_off": False,
        "content": f"Приоритеты биографии: {values_str}",
    })

    active_pool = [c for c in candidates if not c["ablation_off"]]
    ablation_pool = [c for c in candidates if c["ablation_off"]]
    ranked = sorted(active_pool, key=lambda c: c["salience"], reverse=True)

    cap = state.budget.workspace_capacity if gates.enable_workspace_bottleneck else len(ranked)
    winners = ranked[:cap]
    suppressed = ranked[cap:] + ablation_pool

    summary = "\n".join(f"• [{w['title']} · вес {w['salience']:.2f}] {w['content']}" for w in winners)
    ws = GlobalWorkspace(
        tick=state.tick,
        winners=winners,
        suppressed=suppressed,
        broadcast_summary=summary,
        ignited_autonomous=autonomous,
    )
    state.workspace = ws
    return ws


def sleep_consolidate(state: CognitiveState) -> dict[str, Any]:
    """Sleep & Consolidation Cycle (Exp 10-11 + Exp 64/64B):
    - Integrates and settles fast trace z_t
    - Audits unverified own_inference memories
    - Synthesizes a provenance-stamped self-calibration lesson capsule
    - Creates an endogenous morning probe if blind spots or unverified guesses exist
    """
    state.sleep_cycles += 1
    state.tick += 1
    r_before, u_before = state.z_r, state.z_u
    r_after, u_after = flow4_step(r_before, u_before, 4.0)
    state.z_r = round(r_after, 6)
    state.z_u = round(u_after, 6)
    state.last_wall_ts = time.time()

    disputed_ids: list[str] = []
    unverified_own: list[MemoryCapsule] = []
    for cap in state.memories:
        if cap.status == "active" and cap.n_contradict > cap.n_confirm and cap.n_contradict >= 1:
            cap.status = "disputed"
            disputed_ids.append(cap.capsule_id)

    dag_report = propagate_memory_dag(state.memories, enable_immune_dag=state.gates.enable_immune_dag)
    for z_id in dag_report["quarantined_zombies"] + dag_report["ungrounded_echoes"]:
        if z_id not in disputed_ids:
            disputed_ids.append(z_id)

    for cap in state.memories:
        if cap.status == "active" and cap.provenance == "own_inference" and cap.n_confirm == 0:
            unverified_own.append(cap)

    sm = state.self_model.metrics()
    weakest_domain = max(
        DOMAINS,
        key=lambda d: state.self_model.domain_error_rate(d),
    )
    weak_rate = state.self_model.domain_error_rate(weakest_domain)

    lesson_claim = (
        f"Сводка сна #{state.sleep_cycles}: наиболее уязвимый домен — {weakest_domain} "
        f"(оценка риска ошибки {weak_rate:.2f}, Brier={sm['brier_score']}, "
        f"неподтверждённых догадок={len(unverified_own)}, карантин DAG={len(dag_report['quarantined_zombies']) + len(dag_report['ungrounded_echoes'])})."
    )
    lesson_cap = MemoryCapsule(
        capsule_id=f"mem-{state.tick}-sleep",
        tick=state.tick,
        created_at=now_iso(),
        author_cortex=state.self_model.active_cortex,
        kind="lesson",
        claim=lesson_claim,
        provenance="sleep_consolidation",
        validity_envelope=(
            f"Консолидировано на такте {state.tick} по {sm['resolved_count']} проверенным исходам "
            f"для коры {state.self_model.active_cortex}."
        ),
        revocation_clause=(
            f"Пересмотреть после 5 новых верифицированных квитанций в домене {weakest_domain} "
            f"или при смене базовой LLM."
        ),
        n_confirm=1,
        brier_at_write=sm["brier_score"],
    )
    # Keep memory compact and high-signal (Exp 64 selective retention)
    state.memories = ([m for m in state.memories if not m.capsule_id.endswith("-sleep")][-44:] + [lesson_cap])

    created_intent: dict[str, Any] | None = None
    open_endogenous = [i for i in state.intentions if i.status == "open" and i.origin == "endogenous"]
    blind = state.world.top_blind_spot()
    if not open_endogenous and (blind is not None or unverified_own):
        if blind is not None:
            intent = IntentionItem(
                intent_id=f"int-{state.tick}",
                created_tick=state.tick,
                due_tick=state.tick + 2,
                origin="endogenous",
                title=f"Проверить слепую зону: {blind.blind_spot[:90]}",
                hypothesis_a=f"Текущая гипотеза «{blind.title}» сохраняется на скрытых случаях.",
                hypothesis_b="Пространство гипотез неполно: в слепой зоне действует иной механизм.",
                discriminating_probe=f"Выполнить инструментальную пробу или чтение файла/расчёта для «{blind.blind_spot}».",
                revocation_clause="Закрыть после получения прямой инструментальной квитанции SHA-256.",
                cost=state.budget.probe_cost,
            )
        else:
            top_unv = unverified_own[-1]
            intent = IntentionItem(
                intent_id=f"int-{state.tick}",
                created_tick=state.tick,
                due_tick=state.tick + 2,
                origin="endogenous",
                title=f"Верифицировать собственную догадку [{top_unv.capsule_id}]",
                hypothesis_a=f"Догадка «{top_unv.claim[:80]}» подтверждается первичными данными.",
                hypothesis_b="Догадка была артефактом рассуждения без опоры на квитанцию.",
                discriminating_probe="Сверить через read_project_file / search_project / run_math_probe.",
                revocation_clause="Закрыть или отозвать капсулу при расхождении с квитанцией.",
                cost=state.budget.probe_cost,
            )
        state.intentions.append(intent)
        created_intent = asdict(intent)

    return {
        "sleep_cycle": state.sleep_cycles,
        "tick": state.tick,
        "trace_decay": {"r": [round(r_before, 4), state.z_r], "u": [round(u_before, 4), state.z_u]},
        "disputed_capsules": disputed_ids,
        "immune_dag": dag_report,
        "unverified_own_count": len(unverified_own),
        "lesson_capsule": asdict(lesson_cap),
        "created_intention": created_intent,
    }
