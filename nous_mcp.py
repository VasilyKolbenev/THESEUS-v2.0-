"""NOUS MCP Server (`nous_mcp.py`) · Standard Model Context Protocol (JSON-RPC 2.0 over stdio).

Zero external dependencies (pure Python 3.11+ stdlib). Plug `NOUS Core` directly into
Claude Code, Cursor, Google Antigravity, Windsurf, or any MCP host in 30 seconds:

  {
    "mcpServers": {
      "nous": {
        "command": "python",
        "args": ["-B", "-X", "utf8", "C:/path/to/ProjectNous/nous_mcp.py"]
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

from nous.sdk import CognitiveHarness


MCP_TOOLS: list[dict[str, Any]] = [
    {
        "name": "nous_status",
        "description": "Получить статус когнитивного ядра NOUS: калиброванный риск по доменам S_t, число активных опор памяти, карантин зомби и SHA-256 хеш цепочки.",
        "inputSchema": {
            "type": "object",
            "properties": {"bio_id": {"type": "string", "description": "ID биографии (по умолчанию cedar-v6)"}},
        },
    },
    {
        "name": "nous_remember",
        "description": "Записать факт или правило в иммунную память NOUS с указанием провенанса, условий применимости (64Б) и каузальных корней support.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "claim": {"type": "string", "description": "Утверждение или правило для запоминания"},
                "capsule_id": {"type": "string", "description": "Необязательный идентификатор капсулы (например 'inc-14')"},
                "kind": {"type": "string", "enum": ["fact", "rule", "lesson", "observation"]},
                "support": {"type": "string", "description": "Каузальная опора, например 'R1' или дизъюнкция 'RA | RB'"},
                "validity_envelope": {"type": "string", "description": "Условия применимости записи"},
            },
            "required": ["claim"],
        },
    },
    {
        "name": "nous_revoke_and_sleep",
        "description": "Отозвать устаревший первичный факт, автоматически отправить зависимые зомби-выводы в карантин (N6-03) и сжать активные законы в L1-кэш <= 512 байт (F7-04).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "revoke_capsule_id": {"type": "string", "description": "ID отзываемой капсулы (оставьте пустым, чтобы просто выполнить Сон <= 512B)"}
            },
        },
    },
    {
        "name": "nous_filter_raw_rag",
        "description": "Пропустить сырые текстовые фрагменты RAG через каузальный детектор отмен NOUS, изолировав устаревшие производные инструкции без предразмеченных тегов.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "documents": {"type": "array", "items": {"type": "string"}, "description": "Список сырых фрагментов из RAG"}
            },
            "required": ["documents"],
        },
    },
    {
        "name": "nous_verify_oracle",
        "description": "Выполнить изолированный дочерний процесс-верификатор Python 3.12 (белый список AST + лимит операций) или in-memory SQLite3 (C-API set_authorizer + progress_handler) с квитанцией SHA-256 (F7-02).",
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
        "name": "nous_audit_consensus",
        "description": "Проверить спор нескольких агентов (F7-03): схлопнуть эхо-пересказы до независимых первичных SHA-256 корней и взвесить участников по их эмпирической ошибке Брайера.",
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
        "name": "nous_radar_check",
        "description": "Поставить файл/папку под контроль SHA-256 радара (F7-05) или выполнить тихий 0-токеновый такт проверки дрейфа файлов на диске.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "bind_path": {"type": "string", "description": "Относительный путь к файлу/папке для постановки на радар (необязательно)"},
                "dt_hours": {"type": "number", "description": "Шаг времени пульса в часах (по умолчанию 0.25)"},
            },
        },
    },
    {
        "name": "nous_theseus_capsule",
        "description": "Экспортировать компактную капсулу опыта и калибровки 'Тесей' (~1 КБ, 0 строк чата) или пересадить её в новую модель/биографию (N6-04).",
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
]


class NousMCPServer:
    """Pure-stdlib MCP Server supporting both newline-delimited JSON-RPC and Content-Length framing."""

    def __init__(self, bio_id: str = "cedar-v6", db_path: str | Path | None = None, *, allow_code_exec: bool = True) -> None:
        self.harness = CognitiveHarness(bio_id=bio_id, db_path=db_path)
        self.allow_code_exec = allow_code_exec

    def handle_tool_call(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        if name == "nous_status":
            if args.get("bio_id"):
                self.harness.bio_id = str(args["bio_id"])
            return self.harness.status()
        if name == "nous_remember":
            return self.harness.remember(
                str(args["claim"]),
                capsule_id=str(args.get("capsule_id") or ""),
                kind=str(args.get("kind") or "rule"),
                support=str(args.get("support") or ""),
                validity_envelope=str(args.get("validity_envelope") or "Рабочий инвариант среды"),
            )
        if name == "nous_revoke_and_sleep":
            rev_id = str(args.get("revoke_capsule_id") or "").strip()
            rev_info = self.harness.revoke(rev_id) if rev_id else None
            crystal = self.harness.sleep_512b()
            return {"revocation": rev_info, "l1_crystal_512b": crystal}
        if name == "nous_filter_raw_rag":
            docs = [str(x) for x in (args.get("documents") or [])]
            return self.harness.filter_raw_rag(docs)
        if name == "nous_verify_oracle":
            if not self.allow_code_exec:
                raise PermissionError("Исполнение кода отключено флагом --disable-code-exec.")
            return self.harness.verify(str(args["kind"]), str(args["code"]))
        if name == "nous_audit_consensus":
            return self.harness.audit_consensus(list(args.get("claims") or []))
        if name == "nous_radar_check":
            bpath = str(args.get("bind_path") or "").strip()
            bound = self.harness.bind_radar(bpath)["bound"] if bpath else None
            pulse = self.harness.check_radar(float(args.get("dt_hours") or 0.25))
            return {"bound": bound, "pulse_step": pulse}
        if name == "nous_theseus_capsule":
            act = str(args.get("action") or "export")
            if act == "transplant":
                return self.harness.transplant_theseus(
                    str(args["capsule_uri"]),
                    new_name=str(args.get("new_name") or "NOUS Vessel"),
                )
            return self.harness.export_theseus()
        raise ValueError(f"Неизвестный MCP-инструмент: {name}")

    def handle_jsonrpc(self, msg: dict[str, Any]) -> dict[str, Any] | None:
        method = msg.get("method", "")
        req_id = msg.get("id")
        params = msg.get("params") or {}

        # JSON-RPC Notifications (no `id`) do not expect a response frame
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
                    "serverInfo": {"name": "nous-cognitive-harness", "version": "1.0.0"},
                },
            }
        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": MCP_TOOLS}}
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
                        "content": [{"type": "text", "text": f"Ошибка NOUS MCP ({t_name}): {exc}"}],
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
    parser = argparse.ArgumentParser(description="NOUS Core · Standard MCP Server (stdio JSON-RPC 2.0)")
    parser.add_argument("--bio", type=str, default="cedar-v6", help="ID рабочей биографии")
    parser.add_argument("--db", type=str, default="", help="Путь к SQLite-базе (по умолчанию runtime/nous6.sqlite)")
    parser.add_argument("--disable-code-exec", action="store_true", help="Отключить инструмент nous_verify_oracle для недоверенных контуров")
    parser.add_argument("--self-test", action="store_true", help="Быстрая локальная проверка JSON-RPC 2.0 MCP цикла")
    args = parser.parse_args()

    srv = NousMCPServer(bio_id=args.bio, db_path=args.db or None, allow_code_exec=not args.disable_code_exec)
    if args.self_test:
        init_r = srv.handle_jsonrpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        list_r = srv.handle_jsonrpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        ora_r = srv.handle_jsonrpc({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "nous_verify_oracle", "arguments": {"kind": "python", "code": "sum([0.1]*10) == 1.0"}},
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
