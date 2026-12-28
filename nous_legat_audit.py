"""NOUS × Legat WorkSpace · Multi-Lab Red-Team Panel & Cross-Lab NOUS-Bench Evaluator.

Uses your OpenAI-compatible Legat WorkSpace endpoint (configured via `.env.local`,
environment variables `LEGAT_BASE_URL` / `LEGAT_API_KEY`, or `NOUS Spatial Lab` UI
`runtime/providers.json` under `legat-workspace`) to run:
  1. `--list-models`: Discover available model IDs on Legat WorkSpace (`/models`).
  2. `--redteam`: 2-Round Adversarial Red-Team Deliberation across models from distinct labs
     (e.g., Anthropic Claude + OpenAI GPT + DeepSeek/Grok):
       - Round 1: Independent ruthless technical & GTM critique of `README.md`, `SDK`, `MCP`,
         `auto_oracle.py`, and `NOUS-Bench`.
       - Round 2: Cross-examination where each model challenges or confirms the other labs'
         findings and converges on concrete pre-launch fixes.
  3. `--bench`: Run real Before vs After (`+ NOUS`) across all 6 `NOUS-Bench` suites on
     external labs' models via Legat WorkSpace.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import socket
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from typing import Any

# Force IPv4 resolution first to avoid 21-second Windows IPv6 SYN blackhole (WinError 10060) on Cloudflare gateways
_ORIG_GETADDRINFO = socket.getaddrinfo


def _ipv4_first_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    res = _ORIG_GETADDRINFO(host, port, family, type, proto, flags)
    v4 = [r for r in res if r[0] == socket.AF_INET]
    v6 = [r for r in res if r[0] != socket.AF_INET]
    return (v4 + v6) if v4 else res


socket.getaddrinfo = _ipv4_first_getaddrinfo


_HEALTHY_IPS_CACHE: dict[str, list[str]] = {}


def _get_healthy_ips(host: str, port: int = 443) -> list[str]:
    if host in _HEALTHY_IPS_CACHE:
        return _HEALTHY_IPS_CACHE[host]
    candidates: list[tuple[int, str]] = []
    seen: set[str] = set()
    for fam, _, _, _, sockaddr in _ORIG_GETADDRINFO(host, port, 0, socket.SOCK_STREAM):
        ip = sockaddr[0]
        if ip not in seen:
            seen.add(ip)
            candidates.append((fam, ip))

    def _probe(item: tuple[int, str]) -> tuple[float, str] | None:
        fam, ip = item
        t0 = time.perf_counter()
        s = socket.socket(fam, socket.SOCK_STREAM)
        s.settimeout(6.0)
        try:
            s.connect((ip, port))
            return (time.perf_counter() - t0, ip)
        except OSError:
            return None
        finally:
            try:
                s.close()
            except OSError:
                pass

    live: list[tuple[float, str]] = []
    for _round in range(2):
        with ThreadPoolExecutor(max_workers=max(1, len(candidates))) as pool:
            for r in pool.map(_probe, candidates):
                if r is not None and all(r[1] != existing[1] for existing in live):
                    live.append(r)
        if live:
            break
        time.sleep(0.3)

    live.sort(key=lambda x: x[0])
    ips = [ip for _, ip in live]
    if ips:
        print(f"[Net] {host}:{port} -> live Cloudflare IP(s): {', '.join(f'{ip} ({int(dt*1000)}ms)' for dt, ip in live)}")
        _HEALTHY_IPS_CACHE[host] = ips
    return ips


def _http_request_json(url: str, headers: dict[str, str], payload: dict[str, Any] | None = None, timeout: int = 240) -> tuple[int, dict[str, Any] | str]:
    """Fast Windows `curl.exe` JSON transport pinned to verified live Anycast IPs."""
    from urllib.parse import urlparse

    parsed = urlparse(url)
    host = parsed.hostname or ""
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    live_ips = _get_healthy_ips(host, port) if host else []

    method = "POST" if payload is not None else "GET"
    raw_body = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    tmp_path: Path | None = None
    try:
        if raw_body is not None:
            fd, tname = tempfile.mkstemp(suffix=".json")
            tmp_path = Path(tname)
            with open(fd, "wb") as f:
                f.write(raw_body)

        last_err = ""
        for attempt in range(8):
            t_req = time.perf_counter()
            if live_ips and attempt < len(live_ips) * 3:
                chosen_ip = live_ips[attempt % len(live_ips)]
                route_flags = ["--resolve", f"{host}:{port}:{chosen_ip}", "--connect-timeout", "22"]
            else:
                route_flags = ["--happy-eyeballs-timeout-ms", "250", "--connect-timeout", "22"]

            cmd = [
                "curl.exe", "-sS",
                *route_flags,
                "--speed-limit", "5",
                "--speed-time", "95",
                "--max-time", str(timeout),
                "-w", "\n__HTTP_STATUS__:%{http_code}",
                "-X", method, url,
            ]
            for hk, hv in headers.items():
                cmd.extend(["-H", f"{hk}: {hv}"])
            if tmp_path is not None:
                cmd.extend(["--data-binary", f"@{tmp_path}"])

            proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=timeout + 15)
            elapsed = time.perf_counter() - t_req
            if proc.returncode == 0:
                raw_out = proc.stdout
                if "\n__HTTP_STATUS__:" in raw_out:
                    body_txt, code_str = raw_out.rsplit("\n__HTTP_STATUS__:", 1)
                    status = int(code_str.strip() or "0")
                else:
                    body_txt, status = raw_out, 200
                if status in (502, 503, 504, 520, 522, 524) and attempt < 4:
                    last_err = f"HTTP {status}: {body_txt[:200]}"
                    time.sleep(1.0 * (attempt + 1))
                    continue
                try:
                    return status, json.loads(body_txt)
                except Exception:
                    return status, body_txt

            last_err = f"curl.exe exit {proc.returncode}: {proc.stderr.strip()}"
            if proc.returncode not in (6, 7, 28, 35, 52, 56) or (proc.returncode == 28 and elapsed > 26.0):
                break
            time.sleep(1.0 * (attempt + 1))
        raise RuntimeError(last_err)
    finally:
        if tmp_path and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass

from nous.bench.multi_bench import OUT_MULTI, build_before_after_plan, score_42_condition
from nous.harness.cortex import CortexRouter, _extract_json_object, _load_local_env

ROOT = Path(__file__).resolve().parent
OUT_REDTEAM = ROOT / "results" / "redteam"


def resolve_legat_credentials(cli_url: str = "", cli_key: str = "") -> tuple[str, str, list[str]]:
    env_cfg = _load_local_env()
    router = CortexRouter()
    saved = router.providers.get("legat-workspace")

    base_url = (
        cli_url.strip()
        or env_cfg.get("LEGAT_BASE_URL", "").strip()
        or (saved.base_url.strip() if saved else "")
    )
    api_key = (
        cli_key.strip()
        or env_cfg.get("LEGAT_API_KEY", "").strip()
        or (saved.api_key.strip() if saved else "")
    )
    panel_raw = env_cfg.get("LEGAT_PANEL_MODELS", "").strip()
    panel_models = [m.strip() for m in panel_raw.split(",") if m.strip()]

    if not base_url or not api_key:
        raise RuntimeError(
            "Не заданы LEGAT_BASE_URL или LEGAT_API_KEY. Укажите их в файле `.env.local` "
            "(он защищён в .gitignore) или в окне «Ключи API / Ollama → Legat WorkSpace» в Студии."
        )
    # Normalize base_url so it ends cleanly before `/models` or `/chat/completions`
    clean_url = base_url.rstrip("/")
    if clean_url.endswith("/chat/completions"):
        clean_url = clean_url[: -len("/chat/completions")]
    return clean_url, api_key, panel_models


def list_legat_models(base_url: str, api_key: str) -> list[str]:
    status, data = _http_request_json(
        f"{base_url}/models",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
            "User-Agent": "NOUS-Cognitive-Harness/1.0",
        },
        payload=None,
        timeout=25,
    )
    if status >= 400 or not isinstance(data, (dict, list)):
        raise RuntimeError(f"Ошибка /models ({status}): {str(data)[:300]}")
    items = data.get("data") if isinstance(data, dict) else data
    if not isinstance(items, list):
        return []
    return sorted(str(it.get("id", "")) for it in items if isinstance(it, dict) and it.get("id"))


def auto_pick_diverse_panel(available: list[str]) -> list[str]:
    """Pick 1 Claude + 1 GPT + 1 DeepSeek/Grok/Qwen from available Legat models."""
    picked: list[str] = []
    families = [
        ("claude", ("sonnet", "opus", "claude-4", "claude-3-7", "claude-3.7", "claude-3-5")),
        ("gpt", ("gpt-5", "gpt-4.1", "gpt-4o", "o3", "o4")),
        ("other", ("deepseek", "grok", "qwen", "kimi", "llama")),
    ]
    for fam, prefs in families:
        cands = [m for m in available if (fam in m.lower() if fam != "other" else any(p in m.lower() for p in prefs))]
        if not cands:
            continue
        best = cands[0]
        for pr in prefs:
            hit = next((m for m in cands if pr in m.lower()), None)
            if hit:
                best = hit
                break
        if best not in picked:
            picked.append(best)
    return picked[:3]


def _extract_any_text(data: dict[str, Any]) -> str:
    # Anthropic blocks
    if isinstance(data.get("content"), list):
        parts = [b.get("text", "") for b in data["content"] if isinstance(b, dict) and b.get("text")]
        if parts:
            return "\n".join(parts)
    if isinstance(data.get("content"), str) and data["content"].strip():
        return data["content"]
    # OpenAI Chat Completions
    if isinstance(data.get("choices"), list) and data["choices"]:
        msg = data["choices"][0].get("message") or {}
        txt = msg.get("content") or msg.get("reasoning_content") or ""
        if isinstance(txt, str) and txt.strip():
            return txt
    # OpenAI Responses API
    if isinstance(data.get("output_text"), str) and data["output_text"].strip():
        return data["output_text"]
    if isinstance(data.get("output"), list):
        out_parts: list[str] = []
        for item in data["output"]:
            if isinstance(item, dict):
                for c in item.get("content") or []:
                    if isinstance(c, dict) and c.get("text"):
                        out_parts.append(str(c["text"]))
        if out_parts:
            return "".join(out_parts)
    return ""


def call_legat_chat(
    base_url: str,
    api_key: str,
    model: str,
    messages: list[dict[str, str]],
    max_tokens: int = 2400,
    temperature: float = 0.2,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    root_host = base_url[:-3] if base_url.endswith("/v1") else base_url
    m_low = model.lower()

    # 1. ApiRuna serves Anthropic Claude via native `/v1/messages` protocol (use SSE stream=True so extended thinking never hits Cloudflare 100s idle timeout!)
    if "claude" in m_low:
        claude_max = max(max_tokens, 12000) if max_tokens > 3000 else 4096
        claude_payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "max_tokens": claude_max,
            "temperature": 1.0 if max_tokens <= 3000 else temperature,
            "stream": True,
        }
        if max_tokens <= 3000:
            claude_payload["thinking"] = {"type": "enabled", "budget_tokens": 1024}
        status, data = _http_request_json(
            f"{root_host}/v1/messages",
            headers={
                "x-api-key": api_key,
                "Authorization": f"Bearer {api_key}",
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
                "Accept": "text/event-stream, application/json",
                "User-Agent": "NOUS-Cognitive-Harness/1.0",
            },
            payload=claude_payload,
            timeout=180 if max_tokens <= 3000 else 360,
        )
        if status >= 400 or status == 0:
            raise RuntimeError(f"Claude HTTP {status} ({model}): {str(data)[:450]}")
        usage_info: dict[str, Any] = {}
        if isinstance(data, dict):
            text = _extract_any_text(data)
            usage_info = data.get("usage", {})
        else:
            # Parse Anthropic SSE stream lines (`data: {...}`)
            sse_chunks: list[str] = []
            for raw_ln in str(data).splitlines():
                ln = raw_ln.strip()
                if not ln.startswith("data:"):
                    continue
                js_str = ln[5:].strip()
                if not js_str or js_str == "[DONE]":
                    continue
                try:
                    ev = json.loads(js_str)
                except Exception:
                    continue
                ev_type = ev.get("type", "")
                if ev_type == "content_block_start":
                    cb = ev.get("content_block") or {}
                    if cb.get("type") == "text" and cb.get("text"):
                        sse_chunks.append(str(cb["text"]))
                elif ev_type == "content_block_delta":
                    dl = ev.get("delta") or {}
                    if dl.get("type") == "text_delta" and dl.get("text"):
                        sse_chunks.append(str(dl["text"]))
                elif ev_type in ("message_start", "message_delta"):
                    u = ev.get("usage") or (ev.get("message") or {}).get("usage")
                    if isinstance(u, dict):
                        usage_info.update(u)
            text = "".join(sse_chunks)
        if not text.strip():
            raise RuntimeError(f"Claude empty text ({model}, HTTP {status}): {str(data)[:450]}")
        return {
            "model": model,
            "content": text,
            "latency_ms": int((time.perf_counter() - t0) * 1000),
            "usage": usage_info,
        }

    hdrs = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "NOUS-Cognitive-Harness/1.0",
    }

    # 2. GPT-5.x / GPT-6.x on ApiRuna natively use OpenAI `/v1/responses`! Try it first to avoid 2x roundtrips.
    if m_low.startswith(("gpt-5", "gpt-6")):
        r_status, r_data = _http_request_json(
            f"{base_url}/responses",
            headers=hdrs,
            payload={
                "model": model,
                "input": "\n\n".join(m["content"] for m in messages),
                "max_output_tokens": max_tokens,
            },
            timeout=240,
        )
        if 200 <= r_status < 400 and isinstance(r_data, dict):
            text = _extract_any_text(r_data)
            if text.strip():
                return {
                    "model": model,
                    "content": text,
                    "latency_ms": int((time.perf_counter() - t0) * 1000),
                    "usage": r_data.get("usage", {}),
                }

    # 3. Standard OpenAI `/v1/chat/completions` (DeepSeek, Kimi, GLM, older GPT, etc.)
    eff_max_tokens = max(max_tokens, 8192) if "deepseek" in m_low else max_tokens
    status, data = _http_request_json(
        f"{base_url}/chat/completions",
        headers=hdrs,
        payload={
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": eff_max_tokens,
        },
        timeout=240,
    )
    if 200 <= status < 400 and isinstance(data, dict):
        text = _extract_any_text(data)
        if text.strip():
            return {
                "model": model,
                "content": text,
                "latency_ms": int((time.perf_counter() - t0) * 1000),
                "usage": data.get("usage", {}),
            }

    raise RuntimeError(f"HTTP {status} ({model}): {str(data)[:450]}")


def build_redteam_bundle() -> str:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    sdk = (ROOT / "nous" / "sdk.py").read_text(encoding="utf-8")[:5500]
    auto_ora = (ROOT / "nous" / "frontier7" / "auto_oracle.py").read_text(encoding="utf-8")[:7500]
    return (
        "=== 1. PUBLIC README.md ===\n"
        f"{readme}\n\n"
        "=== 2. nous/sdk.py (Embeddable Python SDK excerpt) ===\n"
        f"{sdk}\n\n"
        "=== 3. nous/frontier7/auto_oracle.py (AST Sandbox & Raw-Text DAG excerpt) ===\n"
        f"{auto_ora}"
    )


def run_two_round_redteam(base_url: str, api_key: str, models: list[str]) -> dict[str, Any]:
    OUT_REDTEAM.mkdir(parents=True, exist_ok=True)
    bundle = build_redteam_bundle()

    r1_prompt = (
        "Мы готовим публичный релиз open-source + B2B продукта `NOUS` (Epistemic & Cognitive Harness вокруг сменных LLM: "
        "`NOUS Core` Python SDK, стандартный MCP-сервер `nous_mcp.py`, визуальная среда `NOUS Spatial Lab` и `NOUS-Bench`).\n"
        "Выступи как предельно жёсткий, скептичный сеньор-рецензент (уровень Staff ML Systems Engineer / Hacker News Top Commenter / NeurIPS Reviewer / VC Tech Due Diligence).\n"
        "Без комплиментов и воды проверь приложенные реальные материалы (README + код SDK + код AST-песочницы и авто-DAG) по 4 осям:\n"
        "1. ТЕХНИЧЕСКИЕ И БЕЗОПАСНОСТНЫЕ УЯЗВИМОСТИ: можно ли обойти AST/SQLite песочницу, где сломается парсер `infer_dag_from_raw_documents` на реальных прод-документах, какие узкие места у SQLite/SDK?\n"
        "2. НАУЧНАЯ ЧЕСТНОСТЬ БЕНЧМАРКА: к чему придерутся ML-исследователи в формулировках таблиц `NOUS-Bench` и микро-срезов, что ещё стоит оговорить или докрутить?\n"
        "3. БАРЬЕРЫ ВНЕДРЕНИЯ И ПОЗИЦИОНИРОВАНИЯ: почему разработчик или CTO может пройти мимо за первые 30 секунд чтения README, чего не хватает для мгновенного adoption?\n"
        "4. ТОП-3 КОНКРЕТНЫХ ИСПРАВЛЕНИЯ ДО РЕЛИЗА (по убыванию критичности).\n"
        "Отвечай на русском языке чётко и предметно со ссылками на конкретные строки/механизмы из материалов.\n\n"
        f"{bundle}"
    )

    def _safe_call(m_id: str, r_tag: str, p_txt: str, max_tok: int) -> dict[str, Any]:
        ckpt = OUT_REDTEAM / f"cache_{r_tag}_{m_id.replace('/', '_')}.json"
        if ckpt.exists():
            cached = json.loads(ckpt.read_text(encoding="utf-8"))
            if cached.get("content", "").strip():
                return cached
        res = call_legat_chat(base_url, api_key, m_id, [{"role": "user", "content": p_txt}], max_tok, 0.2)
        if res.get("content", "").strip():
            ckpt.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        return res

    # Warm live Cloudflare IP cache once before launching worker threads
    from urllib.parse import urlparse
    _get_healthy_ips(urlparse(base_url).hostname or "api.apiruna.ai", 443)

    print(f"Раунд 1: независимый Red-Team разбор от {models}...")
    round1: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        futs = [(m, pool.submit(_safe_call, m, "r1", r1_prompt, 4096)) for m in models]
        for m, f in futs:
            try:
                res = f.result()
                print(f"  [OK R1] {m} ({res['latency_ms']} мс, {len(res['content'])} симв.)")
                round1.append(res)
            except Exception as exc:
                print(f"[WARN] Раунд 1 пропуск {m}: {exc}")
    if len(round1) < 2:
        raise RuntimeError("Менее 2 моделей завершили Раунд 1.")

    active_models = [r["model"] for r in round1]
    r1_digest = "\n\n".join(f"--- МНЕНИЕ МОДЕЛИ [{r['model']}] ---\n{r['content']}" for r in round1)
    r2_prompt = (
        "Раунд 2 перекрёстной панели (Cross-Examination):\n"
        "Ниже приведены независимые критические разборы нашего релиза `NOUS` от моделей из разных лабораторий.\n"
        "1. С чем у коллег ты СОГЛАСЕН как с главным блокер-риском (`CORE / KEEP`)?\n"
        "2. Где коллеги НЕПРАВЫ, перегнули палку или упустили суть кода (`CHALLENGE`)?\n"
        "3. Сформулируй единый финальный чек-лист из 3–5 самых важных правок перед выходом на рынок (что реально даст 80% защиты от критики).\n"
        "Отвечай лаконично на русском языке.\n\n"
        f"{r1_digest}"
    )

    print(f"Раунд 2: перекрёстная реакция моделей {active_models}...")
    round2: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        futs2 = [(m, pool.submit(_safe_call, m, "r2", r2_prompt, 3200)) for m in active_models]
        for m, f in futs2:
            try:
                res = f.result()
                print(f"  [OK R2] {m} ({res['latency_ms']} мс, {len(res['content'])} симв.)")
                round2.append(res)
            except Exception as exc:
                print(f"[WARN] Раунд 2 пропуск {m}: {exc}")

    doc = {
        "audit": "NOUS Pre-Launch Multi-Lab Red-Team Panel (via Legat WorkSpace)",
        "models": models,
        "round_1_independent_critiques": round1,
        "round_2_cross_reactions": round2,
    }
    doc["sha256"] = hashlib.sha256(json.dumps(doc, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    (OUT_REDTEAM / "legat_redteam_report.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")

    md_lines = [
        "# RED-TEAM АУДИТ ПЕРЕД РЕЛИЗОМ `NOUS` (Мульти-лабораторная панель через Legat WorkSpace)",
        f"\n**Модели панели:** {', '.join(f'`{m}`' for m in models)} · `SHA-256: {doc['sha256'][:16]}...`\n",
        "---\n\n## Раунд 2 · Перекрёстная реакция и согласованный план правок\n",
    ]
    for r in round2:
        md_lines.append(f"### Вердикт `{r['model']}` ({r['latency_ms']} мс)\n\n{r['content']}\n")
    md_lines.append("---\n\n## Раунд 1 · Независимые первичные разборы кода и README\n")
    for r in round1:
        md_lines.append(f"### Разбор `{r['model']}` ({r['latency_ms']} мс)\n\n{r['content']}\n")
    (ROOT / "REDTEAM-AUDIT.md").write_text("\n".join(md_lines), encoding="utf-8")
    return doc


def run_cross_lab_benchmark(base_url: str, api_key: str, models: list[str]) -> dict[str, Any]:
    OUT_REDTEAM.mkdir(parents=True, exist_ok=True)
    plan = build_before_after_plan()
    p_before = (OUT_MULTI / "prompt_before_harness.txt").read_text(encoding="utf-8")
    p_after = (OUT_MULTI / "prompt_after_nous_harness.txt").read_text(encoding="utf-8")

    def _bench_call(m_id: str, cond: str, ptxt: str) -> dict[str, Any]:
        ckpt = OUT_REDTEAM / f"cache_bench_{cond}_{m_id.replace('/', '_')}.json"
        if ckpt.exists():
            cached = json.loads(ckpt.read_text(encoding="utf-8"))
            if _extract_json_object(cached.get("content", "")):
                return cached
        res = call_legat_chat(base_url, api_key, m_id, [{"role": "user", "content": ptxt}], 6500, 0.0)
        if _extract_json_object(res.get("content", "")):
            ckpt.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        return res

    from urllib.parse import urlparse
    _get_healthy_ips(urlparse(base_url).hostname or "api.apiruna.ai", 443)

    jobs = [(m, "before_harness", p_before) for m in models] + [(m, "after_nous_harness", p_after) for m in models]
    print(f"[NOUS-Bench] Параллельный запуск {len(jobs)} прогонов на {models}...")
    with ThreadPoolExecutor(max_workers=2) as pool:
        futs = {
            (m, cond): pool.submit(_bench_call, m, cond, ptxt)
            for m, cond, ptxt in jobs
        }
        raw_out = {k: f.result() for k, f in futs.items()}

    results: dict[str, Any] = {}
    raw_json_by_model: dict[str, Any] = {}
    for m in models:
        jb = _extract_json_object(raw_out[(m, "before_harness")]["content"])
        ja = _extract_json_object(raw_out[(m, "after_nous_harness")]["content"])
        if not jb:
            raise RuntimeError(f"{m} (Before) не вернул JSON: {raw_out[(m, 'before_harness')]['content'][:350]}")
        if not ja:
            raise RuntimeError(f"{m} (After) не вернул JSON: {raw_out[(m, 'after_nous_harness')]['content'][:350]}")
        sb = score_42_condition("before_harness", jb, plan["sqe_ground_truth"])
        sa = score_42_condition("after_nous_harness", ja, plan["sqe_ground_truth"])
        results[m] = {"before_harness": sb, "after_nous_harness": sa}
        raw_json_by_model[m] = {"before_harness": jb, "after_nous_harness": ja}

    out_doc = {"scores": results, "raw_responses": raw_json_by_model}
    out_doc["sha256"] = hashlib.sha256(json.dumps(out_doc, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    out_path = OUT_MULTI / "legat_cross_lab_bench.json"
    out_path.write_text(json.dumps(out_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="NOUS × Legat WorkSpace Red-Team & Multi-Lab Benchmark Runner")
    parser.add_argument("--base-url", type=str, default="", help="Base URL шлюза Legat WorkSpace (например https://.../v1)")
    parser.add_argument("--api-key", type=str, default="", help="API-ключ Legat WorkSpace")
    parser.add_argument("--models", type=str, default="", help="Список моделей через запятую (если пусто — автоподбор Claude+GPT+Other)")
    parser.add_argument("--list-models", action="store_true", help="Вывести список всех доступных моделей в Legat WorkSpace")
    parser.add_argument("--redteam", action="store_true", help="Провести 2-раундовый перекрёстный Red-Team аудит релиза NOUS")
    parser.add_argument("--bench", action="store_true", help="Прогнать внешние модели на матрице 6 бенчмарков ДО и ПОСЛЕ NOUS")
    args = parser.parse_args()

    base_url, api_key, env_models = resolve_legat_credentials(args.base_url, args.api_key)

    if args.list_models:
        mods = list_legat_models(base_url, api_key)
        print(json.dumps({"count": len(mods), "suggested_panel": auto_pick_diverse_panel(mods), "models": mods}, ensure_ascii=False, indent=2))
        return

    chosen = [m.strip() for m in args.models.split(",") if m.strip()] or env_models
    if not chosen:
        avail = list_legat_models(base_url, api_key)
        chosen = auto_pick_diverse_panel(avail)
        if not chosen and avail:
            chosen = avail[:3]
    if not chosen:
        raise RuntimeError("Не удалось определить список моделей. Укажите `--models model1,model2`.")

    if args.redteam:
        rep = run_two_round_redteam(base_url, api_key, chosen)
        print(f"Готово! Отчёт сохранён в REDTEAM-AUDIT.md (модели: {rep['models']}, sha256: {rep['sha256'][:16]}...)")
    if args.bench:
        bres = run_cross_lab_benchmark(base_url, api_key, chosen)
        print(json.dumps(bres, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
