"""THESEUS MCP Server (`theseus_mcp.py`) · Standard Model Context Protocol (JSON-RPC 2.0 over stdio).

Zero external dependencies (pure Python 3.11+ stdlib). Plug `THESEUS Cognitive Core`
into Claude Code, Cursor, Google Antigravity, Windsurf, or any MCP host:

  {
    "mcpServers": {
      "theseus": {
        "command": "python",
        "args": ["-B", "-X", "utf8", "C:/path/to/ProjectNous/theseus_mcp.py"]
      }
    }
  }
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

from theseus.sdk import TheseusHarness


THESEUS_MCP_TOOLS: list[dict[str, Any]] = [
    {
        "name": "theseus_status",
        "description": "Получить статус когнитивного ядра Тесей (THESEUS): калиброванный риск по доменам, число активных опор ATMS-памяти, карантин зомби и SHA-256 хеш цепочки.",
        "inputSchema": {
            "type": "object",
            "properties": {"bio_id": {"type": "string", "description": "ID биографии (по умолчанию theseus-core)"}},
        },
    },
    {
        "name": "theseus_remember",
        "description": "Записать факт или правило в причинную ATMS-память Тесея с поддержкой неизменяемых редакций (@revN), условий применимости и опор support.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "claim": {"type": "string", "description": "Утверждение или правило для запоминания"},
                "capsule_id": {"type": "string", "description": "Необязательный идентификатор капсулы (при перезаписи архивирует старую редакцию и инвалидирует устаревшие выводы)"},
                "kind": {"type": "string", "enum": ["fact", "rule", "lesson", "observation"]},
                "support": {"type": "string", "description": "Каузальная опора, например 'R1,R2' или дизъюнкция 'RA | RB'"},
                "validity_envelope": {"type": "string", "description": "Условия применимости записи"},
            },
            "required": ["claim"],
        },
    },
    {
        "name": "theseus_revoke_and_sleep",
        "description": "Атомарно отозвать устаревший первичный факт, отправить зависимые зомби-выводы в карантин и сжать активные законы в L1-кэш <= 512 байт.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "revoke_capsule_id": {"type": "string", "description": "ID отзываемой капсулы (оставьте пустым для выполнения только Сна <= 512B)"}
            },
        },
    },
    {
        "name": "theseus_reconcile_dissonance",
        "description": "Орган предиктивного диссонанса: сопоставить сырые наблюдения со следствиями из ATMS-памяти БЕЗ ключевых слов отмены, выделить минимальный конфликт (Nogood) и обновить/изолировать сломавшийся корень.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "observations": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Список новых эмпирических наблюдений / замеров среды",
                }
            },
            "required": ["observations"],
        },
    },
    {
        "name": "theseus_counterfactual_rehearse",
        "description": "Орган контрфактической репетиции (Zero-Shot): столкнуть гипотезу W+ с контр-миром W- и проверить свидетелей в песочнице Python 3.12 до принятия решения (без экранных подсказок EVSI).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "problem": {"type": "string", "description": "Формулировка задачи или решения"},
                "candidate_probes": {
                    "type": "object",
                    "description": "Необязательный словарь доступных проверок {'A': 'описание', ...}",
                },
                "error_penalty": {"type": "number", "description": "Цена ошибки (по умолчанию 10.0)"},
                "probe_cost": {"type": "number", "description": "Цена одной проверки (по умолчанию 2.5)"},
            },
            "required": ["problem"],
        },
    },
    {
        "name": "theseus_filter_raw_rag",
        "description": "Пропустить сырые текстовые фрагменты RAG через каузальный детектор отмен Тесея, изолировав устаревшие производные инструкции.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "documents": {"type": "array", "items": {"type": "string"}, "description": "Список сырых фрагментов из RAG"}
            },
            "required": ["documents"],
        },
    },
    {
        "name": "theseus_verify_oracle",
        "description": "Выполнить изолированный дочерний процесс-верификатор Python 3.12 (белый список AST) или in-memory SQLite3 (C-API set_authorizer) с квитанцией SHA-256.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "kind": {"type": "string", "enum": ["python", "sqlite"]},
                "code": {"type": "string", "description": "Проверочный код Python или SQL-запрос"},
            },
            "required": ["kind", "code"],
        },
    },
    {
        "name": "theseus_audit_consensus",
        "description": "Проверить спор нескольких агентов: схлопнуть эхо-пересказы до независимых первичных SHA-256 корней и взвесить участников по их эмпирической ошибке Брайера.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "claims": {
                    "type": "array",
                    "description": "Список позиций агентов: [{side: 'A'|'B', brier: 0.03, primary_sha256_roots: ['sha256:...']}]",
                    "items": {"type": "object"},
                }
            },
            "required": ["claims"],
        },
    },
    {
        "name": "theseus_radar_check",
        "description": "Поставить файл/папку под контроль SHA-256 радара или выполнить тихий 0-токеновый такт проверки дрейфа файлов на диске.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "bind_path": {"type": "string", "description": "Относительный путь к файлу/папке (необязательно)"},
                "dt_hours": {"type": "number", "description": "Шаг времени пульса в часах (по умолчанию 0.25)"},
            },
        },
    },
    {
        "name": "theseus_capsule",
        "description": "Экспортировать компактную капсулу опыта и калибровки 'Корабль Тесея' (~1 КБ, 0 строк чата) или пересадить её в новую модель.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["export", "transplant"]},
                "capsule_uri": {"type": "string", "description": "URI капсулы theseus://v6/... (для transplant)"},
                "new_name": {"type": "string", "description": "Имя нового сосуда (для transplant)"},
            },
            "required": ["action"],
        },
    },
    {
        "name": "theseus_ingest_episode",
        "description": "Zero-Touch Auto-ATMS (v3.0): автоматически разобрать сырой фрагмент диалога, логов или MEMORY.md на первичные корни и зависимые выводы без ручной разметки support.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "raw_text": {"type": "string", "description": "Сырой текст заметок, логов или MEMORY.md"},
            },
            "required": ["raw_text"],
        },
    },
    {
        "name": "theseus_register_causal_skill",
        "description": "Самоисцеляющийся каузальный навык (v3.0): зарегистрировать процедурный SKILL, привязанный к ATMS-корням среды, который автоматически уходит в карантин при тихом сдвиге среды.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "skill_id": {"type": "string"},
                "title": {"type": "string"},
                "trigger": {"type": "string"},
                "procedure_steps": {"type": "array", "items": {"type": "string"}},
                "support_roots": {"type": "array", "items": {"type": "string"}},
                "validity_envelope": {"type": "string"},
                "verification_code": {"type": "string"},
            },
            "required": ["skill_id", "title", "trigger", "procedure_steps", "support_roots"],
        },
    },
    {
        "name": "theseus_guard_command",
        "description": "Контрфактический предохранитель действий (v3.0): проверить терминальную/git/SQL/kubectl команду на скрытые катастрофические миры W- перед исполнением.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Команда для проверки перед запуском"},
                "context": {"type": "string", "description": "Контекст выполнения (необязательно)"},
            },
            "required": ["command"],
        },
    },
    {
        "name": "theseus_doctor",
        "description": "Самодиагностика среды THESEUS v3.5 (0 токенов): проверить провайдеров (OpenAI/Anthropic/Gemini/OpenRouter/Ollama), целостность SQLite ATMS-цепи, песочницу Python и капсулы .theseus.json.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "workspace_dir": {"type": "string", "description": "Путь к рабочей директории (по умолчанию '.')"},
            },
        },
    },
    {
        "name": "theseus_export_trajectories",
        "description": "Экспорт верифицированных траекторий самокоррекции и контрфактических пар (W+ chosen vs W- rejected) в форматах DPO и OpenAI SFT JSONL для дообучения моделей.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "out_dir": {"type": "string", "description": "Директория выгрузки (по умолчанию runtime/trajectories)"},
                "format": {"type": "string", "enum": ["all", "dpo", "openai-sft"]},
                "source": {"type": "string", "enum": ["all", "sqlite", "benchmarks"]},
            },
        },
    },
]


class TheseusMCPServer:
    """Pure-stdlib MCP Server for THESEUS Cognitive Harness (10 tools)."""

    def __init__(self, bio_id: str = "theseus-core", db_path: str | Path | None = None, *, allow_code_exec: bool = True) -> None:
        self.harness = TheseusHarness(bio_id=bio_id, db_path=db_path)
        self.allow_code_exec = allow_code_exec

    def handle_tool_call(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        if name == "theseus_status":
            if args.get("bio_id"):
                self.harness.bio_id = str(args["bio_id"])
            return self.harness.status()
        if name == "theseus_remember":
            return self.harness.remember(
                str(args["claim"]),
                capsule_id=str(args.get("capsule_id") or ""),
                kind=str(args.get("kind") or "rule"),
                support=str(args.get("support") or ""),
                validity_envelope=str(args.get("validity_envelope") or "Рабочий инвариант среды"),
            )
        if name == "theseus_revoke_and_sleep":
            rev_id = str(args.get("revoke_capsule_id") or "").strip()
            rev_info = self.harness.revoke(rev_id) if rev_id else None
            crystal = self.harness.sleep_512b()
            return {"revocation": rev_info, "l1_crystal_512b": crystal}
        if name == "theseus_reconcile_dissonance":
            obs = [str(x) for x in (args.get("observations") or [])]
            return self.harness.observe_and_reconcile(obs)
        if name == "theseus_counterfactual_rehearse":
            c_probes = args.get("candidate_probes") if isinstance(args.get("candidate_probes"), dict) else None
            return self.harness.counterfactual_rehearse(
                str(args["problem"]),
                candidate_probes=c_probes,
                error_penalty=float(args.get("error_penalty") or 10.0),
                probe_cost=float(args.get("probe_cost") or 2.5),
            )
        if name == "theseus_filter_raw_rag":
            docs = [str(x) for x in (args.get("documents") or [])]
            return self.harness.filter_raw_rag(docs)
        if name == "theseus_verify_oracle":
            if not self.allow_code_exec:
                raise PermissionError("Исполнение кода отключено флагом --disable-code-exec.")
            return self.harness.verify(str(args["kind"]), str(args["code"]))
        if name == "theseus_audit_consensus":
            return self.harness.audit_consensus(list(args.get("claims") or []))
        if name == "theseus_radar_check":
            bpath = str(args.get("bind_path") or "").strip()
            bound = self.harness.bind_radar(bpath)["bound"] if bpath else None
            pulse = self.harness.check_radar(float(args.get("dt_hours") or 0.25))
            return {"bound": bound, "pulse_step": pulse}
        if name == "theseus_capsule":
            act = str(args.get("action") or "export")
            if act == "transplant":
                return self.harness.transplant_theseus(
                    str(args["capsule_uri"]),
                    new_name=str(args.get("new_name") or "Сосуд Тесея"),
                )
            return self.harness.export_theseus()
        if name == "theseus_ingest_episode":
            return self.harness.ingest_episode(str(args["raw_text"]), use_llm=False)
        if name == "theseus_register_causal_skill":
            return self.harness.register_causal_skill(
                skill_id=str(args["skill_id"]),
                title=str(args["title"]),
                trigger=str(args["trigger"]),
                procedure_steps=[str(x) for x in (args.get("procedure_steps") or [])],
                support_roots=[str(x) for x in (args.get("support_roots") or [])],
                validity_envelope=str(args.get("validity_envelope") or "Действующая конфигурация среды"),
                verification_code=str(args.get("verification_code") or ""),
            )
        if name == "theseus_guard_command":
            return self.harness.guard_command(str(args["command"]), context=str(args.get("context") or ""))
        if name == "theseus_doctor":
            return self.harness.doctor(workspace_dir=str(args.get("workspace_dir") or "."), probe_ollama=False)
        if name == "theseus_export_trajectories":
            return self.harness.export_trajectories(
                out_dir=str(args.get("out_dir") or "runtime/trajectories"),
                fmt=str(args.get("format") or "all"),
                source=str(args.get("source") or "all"),
            )
        raise ValueError(f"Неизвестный инструмент THESEUS MCP: {name}")

    def handle_jsonrpc(self, msg: dict[str, Any]) -> dict[str, Any] | None:
        method = msg.get("method", "")
        req_id = msg.get("id")
        params = msg.get("params") or {}
        if "id" not in msg:
            return None
        if method == "initialize":
            proto = str(params.get("protocolVersion") or "2024-11-05")
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": proto,
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": {"name": "theseus-cognitive-harness", "version": "3.5.0"},
                },
            }
        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": THESEUS_MCP_TOOLS}}
        if method == "tools/call":
            t_name = str(params.get("name") or "")
            t_args = dict(params.get("arguments") or {})
            try:
                out = self.handle_tool_call(t_name, t_args)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, indent=2)}],
                        "isError": False,
                    },
                }
            except Exception as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": f"Ошибка THESEUS MCP ({t_name}): {exc}"}],
                        "isError": True,
                    },
                }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }

    def serve_stdio(self) -> None:
        stdin = sys.stdin.buffer
        stdout = sys.stdout.buffer
        while True:
            first_line = stdin.readline()
            if not first_line:
                break
            stripped = first_line.strip()
            if not stripped:
                continue
            use_content_length = stripped.lower().startswith(b"content-length:")
            if use_content_length:
                length = int(stripped.split(b":", 1)[1].strip())
                while True:
                    hdr = stdin.readline()
                    if not hdr or hdr in (b"\r\n", b"\n"):
                        break
                raw_body = stdin.read(length)
            else:
                raw_body = stripped
            try:
                req = json.loads(raw_body.decode("utf-8"))
            except Exception:
                continue
            resp = self.handle_jsonrpc(req)
            if resp is None:
                continue
            encoded = json.dumps(resp, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            if use_content_length:
                stdout.write(f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii") + encoded)
            else:
                stdout.write(encoded + b"\n")
            stdout.flush()


def main() -> None:
    parser = argparse.ArgumentParser(description="THESEUS · Standard MCP Server (stdio JSON-RPC 2.0)")
    parser.add_argument("--bio", type=str, default="theseus-core", help="ID рабочей биографии")
    parser.add_argument("--db", type=str, default="", help="Путь к SQLite-базе (по умолчанию runtime/nous6.sqlite)")
    parser.add_argument("--disable-code-exec", action="store_true", help="Отключить исполнение кода в верификаторе")
    parser.add_argument("--self-test", action="store_true", help="Быстрая локальная проверка JSON-RPC 2.0 MCP цикла")
    args = parser.parse_args()

    srv = TheseusMCPServer(bio_id=args.bio, db_path=args.db or None, allow_code_exec=not args.disable_code_exec)
    if args.self_test:
        init_r = srv.handle_jsonrpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        list_r = srv.handle_jsonrpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        ora_r = srv.handle_jsonrpc({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "theseus_verify_oracle", "arguments": {"kind": "python", "code": "sum([0.1]*10) == 1.0"}},
        })
        print(
            json.dumps(
                {
                    "mcp_server": init_r["result"]["serverInfo"],
                    "tools_count": len(list_r["result"]["tools"]),
                    "sample_oracle_call_ok": not ora_r["result"]["isError"],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return
    srv.serve_stdio()


if __name__ == "__main__":
    main()
