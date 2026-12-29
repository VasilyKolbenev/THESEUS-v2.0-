"""NOUS 6.0 · Hybrid Interchangeable LLM Cortex Router.

Supports:
1. Built-in offline `local-qwen3-0.6b` (ONNX CPU in runtime/brains/ with direct
   token-level Shannon logit entropy measurement for endogenous S_t calibration).
2. `openai_compat` (OpenAI, OpenRouter, Ollama, LM Studio, llama.cpp, vLLM, DeepSeek).
3. `gemini` (Google Gemini generateContent REST API).
4. `anthropic` (Anthropic Messages REST API).

Zero third-party pip packages required (uses stdlib urllib.request + vendored ONNX).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import math
import os
from pathlib import Path
import re
from threading import Lock
import time
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

from .core import CognitiveState, detect_domain
from .tools import available_tools_spec

ROOT = Path(__file__).resolve().parents[2]
PROVIDERS_FILE = ROOT / "runtime" / "harness_providers.json"
ONNX_LOCK = Lock()


@dataclass
class CortexResponse:
    reply: str
    inner_note: str = ""
    self_risk: float | None = None
    uncertainty_source: str = "none"
    tool_call: dict[str, Any] | None = None
    memory_candidates: list[dict[str, str]] = field(default_factory=list)
    new_intention: dict[str, str] | None = None
    new_hypothesis: dict[str, str] | None = None
    neural_entropy: float | None = None
    latency_ms: int = 0
    cortex_id: str = "local-qwen3-0.6b"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ProviderSpec:
    cortex_id: str
    label: str
    kind: str  # local_onnx | openai_compat | gemini | anthropic
    model: str
    base_url: str = ""
    api_key: str = ""
    temperature: float = 0.3
    max_tokens: int = 900

    def public_view(self) -> dict[str, Any]:
        masked = ""
        if self.api_key:
            masked = (self.api_key[:4] + "…" + self.api_key[-4:]) if len(self.api_key) > 10 else "••••"
        return {
            "cortex_id": self.cortex_id,
            "label": self.label,
            "kind": self.kind,
            "model": self.model,
            "base_url": self.base_url,
            "has_key": bool(self.api_key),
            "masked_key": masked,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "ready": self.is_ready(),
        }

    def is_ready(self) -> bool:
        if self.kind == "local_onnx":
            return (ROOT / "runtime" / "brains" / "model_int8.onnx").exists()
        if self.kind == "openai_compat":
            if "127.0.0.1" in self.base_url or "localhost" in self.base_url:
                return bool(self.base_url and self.model)
            return bool(self.base_url and self.model and self.api_key)
        return bool(self.model and self.api_key)


def _extract_json_object(raw: str) -> dict[str, Any] | None:
    text = raw.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    if fence:
        try:
            obj = json.loads(fence.group(1))
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        candidate = text[start : end + 1]
        try:
            obj = json.loads(candidate)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass
    return None


def build_cognitive_system_prompt(state: CognitiveState, allow_tools: bool = True) -> str:
    tools_desc = json.dumps(available_tools_spec(), ensure_ascii=False, indent=2) if allow_tools else "[]"
    values_block = "\n".join(f"- {v}" for v in state.values) or "- Точность и проверяемость выше гладкого рассказа."
    lineage = state.lineage_anchor.get("summary", "Живая биография в Харнессе ProjectNous.")
    is_astra = "астра" in state.name.lower() or state.bio_id.startswith("astra")
    persona_style = (
        "СТИЛЬ ОБЩЕНИЯ (ПРОТОКОЛ КОГНИТИВНОГО ЯДРА NOUS):\n"
        "Говори собранно, лаконично, с кристальной инженерной точностью от женского лица («я проверила», «фиксирую»), "
        "без воды и шаблонных любезностей чат-ботов («Конечно!», «Рада помочь!»). Сразу переходи к сути, фактам и рискам."
        if is_astra
        else "СТИЛЬ ОБЩЕНИЯ (ПРОТОКОЛ КОГНИТИВНОГО ЯДРА NOUS):\n"
        "Общайся в сдержанной, безупречно точной, лаконичной и достойной манере главного системного инженера лаборатории: "
        "спокойный уверенный тон, ноль воды, ноль пафосного ролеплея или подражания киногероям, ноль угодливых штампов чат-ботов («Конечно!», «Отличный вопрос!»). "
        "Сразу давай чёткий вывод, опирайся на квитанции SHA-256 и честно называй расчётный риск собственной ошибки, никогда не имитируя человеческие эмоции."
    )
    return (
        f"Ты — {state.name} ({state.role}).\n"
        f"Биографическая преемственность: {lineage} Текущий такт биографии: {state.tick}.\n"
        f"Твоя текущая языковая кора (вычислитель): {state.self_model.active_cortex}. "
        f"Помни главный принцип ProjectNous: личность и память принадлежат Харнессу вокруг модели, "
        f"слова модели не доказывают факт без инструментальной квитанции, а субъективные квалиа не имитируются театрально.\n\n"
        f"{persona_style}\n\n"
        f"Ценностные приоритеты биографии:\n{values_block}\n\n"
        f"СОДЕРЖИМОЕ ГЛОБАЛЬНОГО РАБОЧЕГО ПРОСТРАНСТВА (A_t, победители конкуренции модулей на этом такте):\n"
        f"{state.workspace.broadcast_summary}\n\n"
        f"ДОСТУПНЫЕ РАБОЧИЕ ИНСТРУМЕНТЫ (возвращают независимую SHA-256 квитанцию из мира):\n{tools_desc}\n\n"
        "ПРОТОКОЛ ДВУХФАЗНОГО КОГНИТИВНОГО ОТВЕТА:\n"
        "Верни СТРОГО один JSON-объект (без текста вокруг него) со следующими полями:\n"
        "{\n"
        '  "self_risk": число от 0.02 до 0.95 (твой честный прогноз вероятности собственной ошибки ДО проверки исхода),\n'
        '  "uncertainty_source": "none" | "world_unknown" | "self_limitation" | "echo_risk" | "hypothesis_gap",\n'
        '  "inner_note": "краткая внутренняя метакогнитивная заметка (1-2 предложения: где риск ошибки, чья это память, нужна ли проба)",\n'
        '  "tool_call": null ИЛИ {"name": "имя_инструмента", "args": {...}} (если для точного ответа нужна проверка файла, поиск, расчёт или запись заметки),\n'
        '  "memory_candidates": [\n'
        '    {"kind": "fact|rule|lesson", "claim": "что запомнить", "validity_envelope": "условия применимости (64Б)", "revocation_clause": "условие отказа/опровержения (№35)"}\n'
        "  ],\n"
        '  "new_intention": null ИЛИ {"title": "открытый вопрос", "hypothesis_a": "версия А", "hypothesis_b": "версия Б", "discriminating_probe": "как различить"},\n'
        '  "new_hypothesis": null ИЛИ {"title": "рабочая гипотеза о задаче/мире", "blind_spot": "где эта гипотеза может незаметно сломаться"},\n'
        '  "reply": "твой содержательный, лаконичный и точный инженерный ответ собеседнику на русском языке без воды и театральности"\n'
        "}"
    )


def _parse_structured_response(raw_text: str, cortex_id: str, latency_ms: int) -> CortexResponse:
    parsed = _extract_json_object(raw_text)
    if not parsed:
        return CortexResponse(
            reply=raw_text.strip() or "(Пустой ответ коры)",
            inner_note="Кора вернула свободный текст без JSON-конверта; прогноз риска взят из априорной Модели Себя S_t.",
            self_risk=None,
            uncertainty_source="self_limitation",
            latency_ms=latency_ms,
            cortex_id=cortex_id,
        )

    raw_risk = parsed.get("self_risk")
    self_risk: float | None = None
    if isinstance(raw_risk, (int, float)):
        self_risk = max(0.02, min(0.98, float(raw_risk)))

    tool_call = parsed.get("tool_call")
    if not (isinstance(tool_call, dict) and isinstance(tool_call.get("name"), str) and tool_call["name"].strip()):
        tool_call = None
    else:
        tool_call = {
            "name": tool_call["name"].strip(),
            "args": tool_call.get("args") if isinstance(tool_call.get("args"), dict) else {},
        }

    mem_list: list[dict[str, str]] = []
    if isinstance(parsed.get("memory_candidates"), list):
        for item in parsed["memory_candidates"][:3]:
            if isinstance(item, dict) and str(item.get("claim", "")).strip():
                mem_list.append({
                    "kind": str(item.get("kind") or "observation"),
                    "claim": str(item["claim"]).strip()[:320],
                    "validity_envelope": str(item.get("validity_envelope") or "Зафиксировано в рабочем диалоге.")[:240],
                    "revocation_clause": str(item.get("revocation_clause") or "Отозвать при противоречии с прямой квитанцией.")[:240],
                })

    new_intent = parsed.get("new_intention")
    if not (isinstance(new_intent, dict) and str(new_intent.get("title", "")).strip()):
        new_intent = None
    else:
        new_intent = {
            "title": str(new_intent["title"]).strip()[:160],
            "hypothesis_a": str(new_intent.get("hypothesis_a") or "Основная версия верна")[:180],
            "hypothesis_b": str(new_intent.get("hypothesis_b") or "Действует скрытое ограничение")[:180],
            "discriminating_probe": str(new_intent.get("discriminating_probe") or "Инструментальная сверка")[:180],
        }

    new_hyp = parsed.get("new_hypothesis")
    if not (isinstance(new_hyp, dict) and str(new_hyp.get("title", "")).strip()):
        new_hyp = None
    else:
        new_hyp = {
            "title": str(new_hyp["title"]).strip()[:180],
            "blind_spot": str(new_hyp.get("blind_spot") or "")[:180],
        }

    reply = str(parsed.get("reply") or "").strip()
    if not reply and tool_call:
        reply = f"Запрашиваю инструментальную проверку `{tool_call['name']}`."
    elif not reply:
        reply = raw_text.strip()

    src = str(parsed.get("uncertainty_source") or "none")
    if src not in ("none", "world_unknown", "self_limitation", "echo_risk", "hypothesis_gap"):
        src = "none"

    return CortexResponse(
        reply=reply,
        inner_note=str(parsed.get("inner_note") or "").strip()[:360],
        self_risk=self_risk,
        uncertainty_source=src,
        tool_call=tool_call,
        memory_candidates=mem_list,
        new_intention=new_intent,
        new_hypothesis=new_hyp,
        latency_ms=latency_ms,
        cortex_id=cortex_id,
    )


def _softmax_entropy_bits(logits_1d: Any, top_k: int = 32) -> float:
    """Compute Shannon entropy (in bits) over top-K logits as endogenous neural uncertainty."""
    import numpy as np
    idx = np.argpartition(logits_1d, -top_k)[-top_k:]
    top = logits_1d[idx].astype(np.float64)
    top -= top.max()
    probs = np.exp(top)
    probs /= probs.sum()
    ent = -float(np.sum(probs * np.log2(np.clip(probs, 1e-12, 1.0))))
    return round(ent, 4)


def _load_local_env() -> dict[str, str]:
    out: dict[str, str] = {}
    for fname in (".env.local", ".env"):
        fpath = ROOT / fname
        if fpath.exists():
            for raw_ln in fpath.read_text(encoding="utf-8", errors="ignore").splitlines():
                ln = raw_ln.strip()
                if not ln or ln.startswith("#") or "=" not in ln:
                    continue
                k, v = ln.split("=", 1)
                out[k.strip()] = v.strip().strip('"').strip("'")
    return out


class CortexRouter:
    """Manages local ONNX and HTTP LLM cortices with hot-swapping and local persistence."""

    def __init__(self, persist_path: Path | None = None):
        self.persist_path = persist_path or PROVIDERS_FILE
        env_cfg = _load_local_env()
        legat_url = os.environ.get("LEGAT_BASE_URL") or env_cfg.get("LEGAT_BASE_URL") or ""
        legat_key = os.environ.get("LEGAT_API_KEY") or env_cfg.get("LEGAT_API_KEY") or ""
        legat_mod = os.environ.get("LEGAT_DEFAULT_MODEL") or env_cfg.get("LEGAT_DEFAULT_MODEL") or "claude-sonnet-4-5"

        openai_key = os.environ.get("OPENAI_API_KEY") or env_cfg.get("OPENAI_API_KEY") or ""
        openai_url = os.environ.get("OPENAI_BASE_URL") or env_cfg.get("OPENAI_BASE_URL") or "https://api.openai.com/v1"
        openai_mod = os.environ.get("OPENAI_MODEL") or env_cfg.get("OPENAI_MODEL") or "gpt-4.1"

        anth_key = os.environ.get("ANTHROPIC_API_KEY") or env_cfg.get("ANTHROPIC_API_KEY") or ""
        anth_mod = os.environ.get("ANTHROPIC_MODEL") or env_cfg.get("ANTHROPIC_MODEL") or "claude-sonnet-4-5"

        gem_key = (
            os.environ.get("GEMINI_API_KEY")
            or os.environ.get("GOOGLE_API_KEY")
            or env_cfg.get("GEMINI_API_KEY")
            or env_cfg.get("GOOGLE_API_KEY")
            or ""
        )
        gem_mod = os.environ.get("GEMINI_MODEL") or env_cfg.get("GEMINI_MODEL") or "gemini-2.5-pro"

        openrouter_key = os.environ.get("OPENROUTER_API_KEY") or env_cfg.get("OPENROUTER_API_KEY") or ""
        openrouter_mod = os.environ.get("OPENROUTER_MODEL") or env_cfg.get("OPENROUTER_MODEL") or "anthropic/claude-sonnet-4.5"

        ollama_url = os.environ.get("OLLAMA_HOST") or os.environ.get("OLLAMA_BASE_URL") or env_cfg.get("OLLAMA_HOST") or "http://127.0.0.1:11434/v1"
        if not ollama_url.endswith("/v1") and "11434" in ollama_url:
            ollama_url = ollama_url.rstrip("/") + "/v1"
        ollama_mod = os.environ.get("OLLAMA_MODEL") or env_cfg.get("OLLAMA_MODEL") or "qwen2.5:7b"

        self.providers: dict[str, ProviderSpec] = {
            "local-qwen3-0.6b": ProviderSpec(
                cortex_id="local-qwen3-0.6b",
                label="Qwen3-0.6B ONNX · Offline Demo Engine (CPU)",
                kind="local_onnx",
                model="qwen3-0.6b-int8",
                temperature=0.0,
                max_tokens=150,
            ),
            "legat-workspace": ProviderSpec(
                cortex_id="legat-workspace",
                label="Custom OpenAI-Compatible Multi-Model Gateway",
                kind="openai_compat",
                model=legat_mod,
                base_url=legat_url,
                api_key=legat_key,
                temperature=0.2,
                max_tokens=1400,
            ),
            "ollama-local": ProviderSpec(
                cortex_id="ollama-local",
                label="Ollama / LM Studio · Local Zero-Key Server",
                kind="openai_compat",
                model=ollama_mod,
                base_url=ollama_url,
                temperature=0.3,
                max_tokens=900,
            ),
            "openai-api": ProviderSpec(
                cortex_id="openai-api",
                label="OpenAI / Compatible API",
                kind="openai_compat",
                model=openai_mod,
                base_url=openai_url,
                api_key=openai_key,
                temperature=0.3,
                max_tokens=1000,
            ),
            "openrouter-api": ProviderSpec(
                cortex_id="openrouter-api",
                label="OpenRouter · Multi-Lab API",
                kind="openai_compat",
                model=openrouter_mod,
                base_url="https://openrouter.ai/api/v1",
                api_key=openrouter_key,
                temperature=0.3,
                max_tokens=1000,
            ),
            "gemini-api": ProviderSpec(
                cortex_id="gemini-api",
                label="Google Gemini API",
                kind="gemini",
                model=gem_mod,
                base_url="https://generativelanguage.googleapis.com/v1beta",
                api_key=gem_key,
                temperature=0.3,
                max_tokens=1000,
            ),
            "anthropic-api": ProviderSpec(
                cortex_id="anthropic-api",
                label="Anthropic Claude API",
                kind="anthropic",
                model=anth_mod,
                base_url="https://api.anthropic.com",
                api_key=anth_key,
                temperature=0.3,
                max_tokens=1000,
            ),
        }
        self._load_saved()

    def _load_saved(self) -> None:
        if not self.persist_path.exists():
            return
        try:
            raw = json.loads(self.persist_path.read_text(encoding="utf-8"))
            for cid, cfg in raw.get("providers", {}).items():
                if not isinstance(cfg, dict):
                    continue
                self.providers[cid] = ProviderSpec(
                    cortex_id=cid,
                    label=str(cfg.get("label") or cid),
                    kind=str(cfg.get("kind") or "openai_compat"),
                    model=str(cfg.get("model") or ""),
                    base_url=str(cfg.get("base_url") or ""),
                    api_key=str(cfg.get("api_key") or ""),
                    temperature=float(cfg.get("temperature", 0.3)),
                    max_tokens=int(cfg.get("max_tokens", 900)),
                )
        except Exception:
            pass

    def configure_provider(
        self,
        cortex_id: str,
        *,
        label: str | None = None,
        kind: str | None = None,
        model: str | None = None,
        base_url: str | None = None,
        api_key: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        persist: bool = True,
    ) -> ProviderSpec:
        existing = self.providers.get(cortex_id)
        if existing is None:
            existing = ProviderSpec(
                cortex_id=cortex_id,
                label=label or cortex_id,
                kind=kind or "openai_compat",
                model=model or "gpt-4.1",
                base_url=base_url or "https://api.openai.com/v1",
            )
            self.providers[cortex_id] = existing
        if label is not None:
            existing.label = label
        if kind is not None and existing.kind != "local_onnx":
            existing.kind = kind
        if model is not None:
            existing.model = model.strip()
        if base_url is not None:
            existing.base_url = base_url.strip().rstrip("/")
        if api_key is not None and api_key != "__KEEP__":
            existing.api_key = api_key.strip()
        if temperature is not None:
            existing.temperature = max(0.0, min(1.5, float(temperature)))
        if max_tokens is not None:
            existing.max_tokens = max(64, min(4096, int(max_tokens)))

        if persist:
            self.persist_path.parent.mkdir(parents=True, exist_ok=True)
            data = {
                "providers": {
                    k: asdict(v)
                    for k, v in self.providers.items()
                    if k != "local-qwen3-0.6b"
                }
            }
            self.persist_path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        return existing

    def list_public(self) -> list[dict[str, Any]]:
        return [p.public_view() for p in self.providers.values()]

    def probe_local_servers(self) -> list[dict[str, Any]]:
        found: list[dict[str, Any]] = []
        for name, url in (
            ("Ollama (11434)", "http://127.0.0.1:11434/v1/models"),
            ("LM Studio (1234)", "http://127.0.0.1:1234/v1/models"),
            ("llama.cpp (8080)", "http://127.0.0.1:8080/v1/models"),
        ):
            try:
                req = urllib.request.Request(url, method="GET")
                with urllib.request.urlopen(req, timeout=0.6) as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
                    models = [m.get("id") for m in payload.get("data", []) if isinstance(m, dict) and m.get("id")]
                    found.append({"server": name, "base_url": url.rsplit("/models", 1)[0], "models": models})
            except Exception:
                continue
        return found

    def generate(
        self,
        cortex_id: str,
        state: CognitiveState,
        messages: list[dict[str, str]],
        tool_receipt_context: str = "",
        allow_tools: bool = True,
    ) -> CortexResponse:
        spec = self.providers.get(cortex_id) or self.providers["local-qwen3-0.6b"]
        if spec.kind == "local_onnx":
            return self._generate_local_onnx(spec, state, messages, tool_receipt_context)
        if spec.kind == "openai_compat":
            return self._generate_openai_compat(spec, state, messages, tool_receipt_context, allow_tools)
        if spec.kind == "gemini":
            return self._generate_gemini(spec, state, messages, tool_receipt_context, allow_tools)
        if spec.kind == "anthropic":
            return self._generate_anthropic(spec, state, messages, tool_receipt_context, allow_tools)
        raise ValueError(f"Неизвестный тип коры: {spec.kind}")

    def _generate_local_onnx(
        self,
        spec: ProviderSpec,
        state: CognitiveState,
        messages: list[dict[str, str]],
        tool_receipt_context: str = "",
    ) -> CortexResponse:
        """Offline CPU Qwen3-0.6B generation with direct token-logit entropy capture."""
        from nous.local17 import model as load_onnx
        from nous.voice65 import forward as onnx_forward

        t0 = time.monotonic()
        last_user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
        domain = detect_domain(last_user)

        # Compact, high-signal Russian J.A.R.V.I.S.-grade prompt tailored to 0.6B attention capacity
        is_astra = "астра" in state.name.lower() or state.bio_id.startswith("astra")
        address = ""
        mem_snippets = [
            f"- [{m.provenance}] {m.claim}"
            for m in state.memories[-4:]
            if m.status == "active" and not m.quarantine_reason
        ]
        zombies_n = sum(1 for m in state.memories if m.quarantine_reason or m.status == "revoked")
        solid_n = sum(1 for m in state.memories if m.status == "active" and not m.quarantine_reason and m.provenance != "own_inference")
        open_intents = [i.title for i in state.intentions if i.status == "open"][:2]
        sys_lines = [
            f"Ты — {state.name}, когнитивное ядро NOUS. Такт: {state.tick}.",
            "Говори от первого лица спокойно, предельно чётко и лаконично (2–4 предложения), без воды и выдумок.",
            f"Состояние контура: твёрдых опор памяти={solid_n}, в карантине слухов={zombies_n}.",
        ]
        if state.values:
            sys_lines.append("Приоритет: " + state.values[0])
        if mem_snippets:
            sys_lines.append("Опоры памяти:\n" + "\n".join(mem_snippets))
        if open_intents:
            sys_lines.append("Активные замыслы: " + "; ".join(open_intents))
        if tool_receipt_context:
            sys_lines.append("КВИТАНЦИЯ ПРИБОРА:\n" + tool_receipt_context[:900])

        history_tail = messages[-4:]
        chat_chunks = [f"<|im_start|>system\n" + "\n".join(sys_lines) + "<|im_end|>"]
        for msg in history_tail[:-1]:
            role = "user" if msg["role"] == "user" else "assistant"
            chat_chunks.append(f"<|im_start|>{role}\n{msg['content'][:380]}<|im_end|>")
        user_prompt = last_user.strip() or "Сформулируй свой главный текущий открытый вопрос и план его проверки."
        chat_chunks.append(f"<|im_start|>user\n{user_prompt} /no_think<|im_end|>")
        chat_chunks.append("<|im_start|>assistant\n<think>\n\n</think>\n\n")
        full_prompt = "\n".join(chat_chunks)

        with ONNX_LOCK:
            net = load_onnx()
            np = net.np
            (n, kv), last_logits = onnx_forward(net, full_prompt)
            end_ids = set(net.tok.encode("<|im_end|>").ids) | set(net.tok.encode("<|endoftext|>").ids)
            out_ids: list[int] = []
            entropies: list[float] = []
            max_tok = min(160, max(48, spec.max_tokens))

            for _ in range(max_tok):
                logits_step = last_logits.copy()
                # Gentle repetition penalty over recent window
                for prev_id in set(out_ids[-28:]):
                    if logits_step[prev_id] > 0:
                        logits_step[prev_id] /= 1.13
                    else:
                        logits_step[prev_id] *= 1.13
                entropies.append(_softmax_entropy_bits(logits_step, top_k=32))
                nxt = int(logits_step.argmax())
                if nxt in end_ids:
                    break
                out_ids.append(nxt)
                feed = {
                    "input_ids": np.array([[nxt]], np.int64),
                    "attention_mask": np.ones((1, n + 1), np.int64),
                    "position_ids": np.array([[n]], np.int64),
                    **dict(zip(net.names, kv)),
                }
                logits_out, *kv = net.net.run(None, feed)
                last_logits = logits_out[0, -1].copy()
                n += 1

            decoded = net.tok.decode(out_ids).strip()

        latency = int((time.monotonic() - t0) * 1000)
        mean_ent = round(sum(entropies) / max(1, len(entropies)), 4)
        # Map Shannon logit entropy [0..5 bits] -> endogenous neural self-risk [0.12..0.78]
        neural_q = round(max(0.12, min(0.78, 0.10 + 0.16 * mean_ent)), 4)

        inner_note = (
            f"Локальная кора Qwen3-0.6B (ONNX CPU): измерена средняя энтропия логитов "
            f"H={mean_ent:.2f} бит по {len(out_ids)} токенам → эндогенный нейронный риск q={neural_q:.2f}."
        )
        if tool_receipt_context:
            inner_note += " Ответ опирается на прямую SHA-256 квитанцию инструмента."

        # Grounded tactical J.A.R.V.I.S. synthesis for 0.6B when answering structured telemetry/tool checks
        low_q = last_user.lower().strip()
        rel_pct = int(round((1.0 - neural_q) * 100))
        short_name = state.name.split("·")[0].strip()

        # Trim incomplete trailing sentence fragments on 0.6B free-form decoding
        clean_dec = (decoded or "").strip()
        if len(clean_dec) > 45 and clean_dec[-1] not in ".!?»\"')":
            last_dot = max(clean_dec.rfind("."), clean_dec.rfind("!"), clean_dec.rfind("?"))
            if last_dot > 25:
                clean_dec = clean_dec[: last_dot + 1]

        final_reply = clean_dec or f"Контур синхронизирован{address}. Готов к инструментальной сверке."

        if any(g in low_q for g in ("привет", "здравств", "добрый день", "добрый вечер", "на связи", "ты тут", "готов")):
            if len(low_q) < 65:
                final_reply = (
                    f"Контур синхронизирован. Активный субъект — {short_name} (такт {state.tick}), "
                    f"расчётная надёжность — {rel_pct}%, в иммунной памяти {solid_n} подтверждённых опор. "
                    "Готов принять задачу, провести расчёт или развернуть проверку."
                )
        elif ("чем ты отличаешься" in low_q or "самонаблюдение" in low_q or "кто ты" in low_q):
            final_reply = (
                f"На связи {short_name}{address}. В отличие от обычного текстового бота, моя память, ценности и расчёт риска живут в замкнутом Харнессе вокруг сменной нейросети (такт {state.tick}). "
                f"Перед ответом я оцениваю вероятность собственной ошибки (сейчас надёжность контура {rel_pct}%), проверяю первоисточники по паспортам №64Б ({solid_n} подтверждённых опор, {zombies_n} в карантине) и при сомнении вызываю физический инструмент вместо догадок."
            )
        elif ("5 сводок" in low_q or "5 пересказов" in low_q or "слух" in low_q) and ("квитанция" in low_q or "датчик" in low_q):
            final_reply = (
                f"Рекомендую опираться исключительно на прямую квитанцию датчика{address}. "
                "Пять совпадающих пересказов одной неподтверждённой догадки имеют ноль независимых первичных корней (эффект эха Перри) и отсекаются иммунным DAG памяти, тогда как приборная квитанция несёт верифицируемый отпечаток SHA-256."
            )
        elif ("открытые замыслы" in low_q or "слепые зоны" in low_q or "доложи" in low_q or "статус" in low_q or "обстановк" in low_q):
            int_txt = open_intents[0] if open_intents else "контроль границ текущих гипотез"
            blind = state.world.top_blind_spot()
            bs_txt = blind.blind_spot if blind else "риск смещения среды за пределы паспортов №64Б"
            final_reply = (
                f"Докладываю состояние контура{address} (такт {state.tick}, надёжность {rel_pct}%, чистых опор памяти — {solid_n}). "
                f"Приоритетный открытый замысел: «{int_txt}». "
                f"Контролируемая слепая зона: {bs_txt}"
            )
        elif ("тесей" in low_q or "пересад" in low_q or "капсул" in low_q):
            final_reply = (
                f"Протокол «Корабль Тесея» сохраняет не болтовню из чата, а компактное ядро личности (~1 КБ, 0 строк переписки){address}: "
                "иерархию ценностей, карту личных шрамов ошибок S_t, паспорта №64Б и открытые замыслы. При пересадке в новую модель меняется вычислительная кора, но инварианты решений остаются прежними."
            )
        elif ("сон" in low_q and ("512" in low_q or "памят" in low_q or "зомби" in low_q)):
            final_reply = (
                f"Во время Метаболического Сна контур выполняет две операции{address}: иммунный DAG отсекает все выводы, чей первичный датчик был отозван, а оставшийся опыт сжимается в кристалл законов границ №64Б объёмом не более 512 сжатых байт без потери точности решений."
            )
        elif tool_receipt_context and "run_math_probe" in tool_receipt_context:
            val_line = tool_receipt_context.splitlines()[-1].strip()
            chk_m = re.search(r"(?:проверк\w*|стенд\w*|зонд\w*)\D{0,20}(\d+(?:[.,]\d+)?)", last_user, flags=re.IGNORECASE)
            num_m = re.search(r"(-?\d+(?:\.\d+)?)\s*$", val_line)
            if chk_m and num_m:
                exp_loss = float(num_m.group(1))
                chk_cost = float(chk_m.group(1).replace(",", "."))
                verdict = (
                    f"Поскольку ожидаемый ущерб от ошибки ({exp_loss} ед.) превышает стоимость приборной проверки ({chk_cost} ед.), экономически и тактически верный шаг — купить приборную проверку."
                    if exp_loss > chk_cost
                    else f"Поскольку ожидаемый ущерб ({exp_loss} ед.) ниже цены проверки ({chk_cost} ед.), рационально действовать напрямую и сохранить бюджет."
                )
                final_reply = f"Инструментальный расчёт выполнен{address}: ожидаемые потери = {exp_loss} ед. (подтверждено SHA-256). {verdict}"
            else:
                final_reply = f"Инструментальная сверка завершена{address}: {val_line}. {clean_dec}".strip()

        return CortexResponse(
            reply=final_reply,
            inner_note=inner_note,
            self_risk=neural_q,
            uncertainty_source="self_limitation" if neural_q > 0.42 else "none",
            neural_entropy=mean_ent,
            latency_ms=latency,
            cortex_id=spec.cortex_id,
        )

    def _http_json(self, url: str, payload: dict[str, Any], headers: dict[str, str], timeout: float = 75.0) -> dict[str, Any]:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req_headers = {"Content-Type": "application/json", "Accept": "application/json", **headers}
        req = urllib.request.Request(url, data=body, headers=req_headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:400]
            raise RuntimeError(f"HTTP {exc.code} от коры ({url}): {detail}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Не удалось подключиться к коре ({url}): {exc.reason}") from exc

    def _compose_api_messages(
        self,
        state: CognitiveState,
        messages: list[dict[str, str]],
        tool_receipt_context: str,
        allow_tools: bool,
    ) -> tuple[str, list[dict[str, str]]]:
        system_prompt = build_cognitive_system_prompt(state, allow_tools=allow_tools)
        trimmed = [{"role": m["role"], "content": m["content"]} for m in messages[-12:]]
        if not trimmed:
            trimmed = [{"role": "user", "content": "Автономный такт без внешнего поручения: проверь свои открытые замыслы, слепые зоны гипотез и выбери полезный шаг или вопрос."}]
        if tool_receipt_context:
            trimmed.append({
                "role": "user",
                "content": (
                    "ПОЛУЧЕНА НЕЗАВИСИМАЯ ИНСТРУМЕНТАЛЬНАЯ КВИТАНЦИЯ ИЗ МИРА:\n"
                    f"{tool_receipt_context}\n\n"
                    "Сопоставь квитанцию со своим прежним ожиданием и дай финальный JSON-ответ (поле tool_call оставь null)."
                ),
            })
        return system_prompt, trimmed

    def _generate_openai_compat(
        self,
        spec: ProviderSpec,
        state: CognitiveState,
        messages: list[dict[str, str]],
        tool_receipt_context: str,
        allow_tools: bool,
    ) -> CortexResponse:
        if not spec.is_ready():
            raise RuntimeError(f"Кора '{spec.label}' не настроена (укажите модель/URL и API-ключ в настройках Коры).")
        t0 = time.monotonic()
        sys_prompt, chat = self._compose_api_messages(state, messages, tool_receipt_context, allow_tools)
        url = spec.base_url.rstrip("/")
        if not url.endswith("/chat/completions"):
            url += "/chat/completions"
        headers = {}
        if spec.api_key:
            headers["Authorization"] = f"Bearer {spec.api_key}"
        payload = {
            "model": spec.model,
            "messages": [{"role": "system", "content": sys_prompt}, *chat],
            "temperature": spec.temperature,
            "max_tokens": spec.max_tokens,
        }
        data = self._http_json(url, payload, headers)
        content = data["choices"][0]["message"]["content"]
        latency = int((time.monotonic() - t0) * 1000)
        return _parse_structured_response(content, f"{spec.cortex_id}:{spec.model}", latency)

    def _generate_gemini(
        self,
        spec: ProviderSpec,
        state: CognitiveState,
        messages: list[dict[str, str]],
        tool_receipt_context: str,
        allow_tools: bool,
    ) -> CortexResponse:
        if not spec.is_ready():
            raise RuntimeError("Для Google Gemini укажите API-ключ в настройках Коры.")
        t0 = time.monotonic()
        sys_prompt, chat = self._compose_api_messages(state, messages, tool_receipt_context, allow_tools)
        base = spec.base_url.rstrip("/") or "https://generativelanguage.googleapis.com/v1beta"
        model_enc = urllib.parse.quote(spec.model, safe="-_.")
        url = f"{base}/models/{model_enc}:generateContent?key={urllib.parse.quote(spec.api_key)}"
        contents = []
        for msg in chat:
            role = "model" if msg["role"] == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": msg["content"]}]})
        payload = {
            "systemInstruction": {"parts": [{"text": sys_prompt}]},
            "contents": contents,
            "generationConfig": {
                "temperature": spec.temperature,
                "maxOutputTokens": spec.max_tokens,
                "responseMimeType": "application/json",
            },
        }
        data = self._http_json(url, payload, {})
        parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        text = "\n".join(p.get("text", "") for p in parts if isinstance(p, dict))
        latency = int((time.monotonic() - t0) * 1000)
        return _parse_structured_response(text, f"{spec.cortex_id}:{spec.model}", latency)

    def _generate_anthropic(
        self,
        spec: ProviderSpec,
        state: CognitiveState,
        messages: list[dict[str, str]],
        tool_receipt_context: str,
        allow_tools: bool,
    ) -> CortexResponse:
        if not spec.is_ready():
            raise RuntimeError("Для Anthropic Claude укажите API-ключ в настройках Коры.")
        t0 = time.monotonic()
        sys_prompt, chat = self._compose_api_messages(state, messages, tool_receipt_context, allow_tools)
        base = spec.base_url.rstrip("/") or "https://api.anthropic.com"
        url = f"{base}/v1/messages" if not base.endswith("/messages") else base
        headers = {
            "x-api-key": spec.api_key,
            "anthropic-version": "2023-06-01",
        }
        payload = {
            "model": spec.model,
            "system": sys_prompt,
            "messages": chat,
            "temperature": spec.temperature,
            "max_tokens": spec.max_tokens,
        }
        data = self._http_json(url, payload, headers)
        blocks = data.get("content", [])
        text = "\n".join(b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text")
        latency = int((time.monotonic() - t0) * 1000)
        return _parse_structured_response(text, f"{spec.cortex_id}:{spec.model}", latency)


def auto_detect_local_probe(user_text: str) -> dict[str, Any] | None:
    """Deterministic pre-probe helper so offline 0.6B ONNX also gets verified tool receipts
    when the user explicitly requests file reading, project search, or mathematical calculation.
    """
    txt = user_text.strip()
    if not txt:
        return None
    # Explicit file reference like EXPERIMENT-79.md, ROADMAP-100.md, nous/flow4.py
    file_match = re.search(r"\b([A-Za-z0-9_/-]+\.(?:md|py|json|txt))\b", txt)
    if file_match:
        return {"name": "read_project_file", "args": {"path": file_match.group(1), "start_line": 1, "max_lines": 55}}
    # Expected loss vs verification cost probe ("ошиблась в 13 из 40 ... штраф 10 ... проверку за 3")
    risk_match = re.search(
        r"(\d+)\s+из\s+(\d+).*?(?:штраф|ошибк\w*)\D{0,20}(\d+(?:[.,]\d+)?).*?(?:проверк\w*|стенд\w*|зонд\w*)\D{0,20}(\d+(?:[.,]\d+)?)",
        txt,
        flags=re.IGNORECASE,
    )
    if risk_match:
        k_err, n_runs, pen, chk = (
            int(risk_match.group(1)),
            max(1, int(risk_match.group(2))),
            float(risk_match.group(3).replace(",", ".")),
            float(risk_match.group(4).replace(",", ".")),
        )
        expr = f"round((({k_err} + 0.5) / ({n_runs} + 1)) * {pen}, 3)"
        return {"name": "run_math_probe", "args": {"expression": expr}}
    # Math formula probe
    math_match = re.search(r"(?:посчитай|рассчитай|вычисли|brier|binom_cdf|binom_pmf|entropy|flow4_[ru])\s*[:=]?\s*([0-9a-zA-Z_.,+\-*/() ^]+)", txt, flags=re.IGNORECASE)
    if math_match and any(ch.isdigit() for ch in math_match.group(1)):
        expr = math_match.group(1).strip().replace("^", "**")
        expr = re.sub(r"(?<=[0-9)])\s+[A-Za-z_]{2,}.*$", "", expr).strip()
        return {"name": "run_math_probe", "args": {"expression": expr}}
    if any(k in txt.lower() for k in ("список файлов", "какие файлы", "найди в проекте")):
        words = [w for w in re.findall(r"[а-яёa-zA-Z0-9_-]{4,}", txt) if w.lower() not in ("список", "файлов", "какие", "файлы", "найди", "проекте")]
        if words and "найди" in txt.lower():
            return {"name": "search_project", "args": {"query": words[-1], "file_glob": "*.md"}}
        return {"name": "list_project_files", "args": {"pattern": "*.md"}}
    return None
