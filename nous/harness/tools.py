"""NOUS 6.0 · Verified Workspace Tools with Cryptographic World Receipts.

Per CONTINUITY.md: 'Слова модели не заменяют измерение.'
Every tool execution is sandboxed to safe read-only access over ProjectNous
(plus safe note-writing inside runtime/workspace_notes/) and returns an
immutable SHA-256 receipt hash so the Harness distinguishes external facts
from internal model confabulations.
"""
from __future__ import annotations

import ast
from dataclasses import asdict, dataclass
import fnmatch
import hashlib
import json
import math
import operator
from pathlib import Path
import time
from typing import Any

from nous.flow4 import flow as flow4_step

ROOT = Path(__file__).resolve().parents[2]
NOTES_DIR = ROOT / "runtime" / "workspace_notes"
IGNORED_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv"}


@dataclass
class ToolReceipt:
    tool: str
    args: dict[str, Any]
    ok: bool
    output: str
    receipt_hash: str
    at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def available_tools_spec() -> list[dict[str, Any]]:
    return [
        {
            "name": "list_project_files",
            "description": "Список файлов ProjectNous по маске (например '*.md', 'nous/*.py', 'EXPERIMENT-7*.md').",
            "args": {"pattern": "glob-маска (по умолчанию '*.md')"},
        },
        {
            "name": "read_project_file",
            "description": "Чтение строк файла внутри ProjectNous с проверкой границ и хешем квитанции.",
            "args": {"path": "относительный путь", "start_line": "начальная строка (1..N)", "max_lines": "число строк (до 120)"},
        },
        {
            "name": "search_project",
            "description": "Поиск подстроки по документам и коду ProjectNous.",
            "args": {"query": "искомая фраза", "file_glob": "маска файлов (например '*.md' или '*.py')"},
        },
        {
            "name": "run_math_probe",
            "description": "Безопасный точный расчёт формул, вероятностей, ошибки Брайера, биномиального распределения, энтропии и потока flow4.",
            "args": {"expression": "математическое выражение, например 'brier(0.39, 1)' или '1 - binom_cdf(12, 2, 0.4)'"},
        },
        {
            "name": "write_workspace_note",
            "description": "Сохранение рабочего черновика, протокола опыта или заметки в безопасную папку runtime/workspace_notes/.",
            "args": {"filename": "имя файла (например 'PROTOCOL-80-DRAFT.md')", "content": "текст заметки"},
        },
    ]


def _safe_resolve_read(rel_path: str) -> Path:
    candidate = (ROOT / rel_path.strip().lstrip("/\\")).resolve()
    if not candidate.is_relative_to(ROOT):
        raise ValueError("Доступ за пределы ProjectNous запрещён.")
    if not candidate.exists() or not candidate.is_file():
        raise FileNotFoundError(f"Файл не найден: {rel_path}")
    return candidate


def _tool_list_files(args: dict[str, Any]) -> str:
    pattern = str(args.get("pattern") or "*.md").strip()
    matches: list[str] = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel_parts = p.relative_to(ROOT).parts
        if any(part in IGNORED_DIRS for part in rel_parts):
            continue
        rel_posix = "/".join(rel_parts)
        if fnmatch.fnmatch(rel_posix, pattern) or fnmatch.fnmatch(p.name, pattern):
            matches.append(f"{rel_posix} ({p.stat().st_size} B)")
        if len(matches) >= 80:
            break
    if not matches:
        return f"По маске '{pattern}' файлов не найдено."
    return f"Найдено файлов (показано {len(matches)}):\n" + "\n".join(matches)


def _tool_read_file(args: dict[str, Any]) -> str:
    rel = str(args.get("path") or "README.md")
    start = max(1, int(args.get("start_line") or 1))
    count = max(1, min(120, int(args.get("max_lines") or 60)))
    target = _safe_resolve_read(rel)
    text = target.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    end = min(len(lines), start + count - 1)
    snippet = "\n".join(f"{idx}: {lines[idx - 1]}" for idx in range(start, end + 1))
    file_sha = hashlib.sha256(target.read_bytes()).hexdigest()[:16]
    return f"Файл {rel} [sha256:{file_sha}, строки {start}..{end} из {len(lines)}]:\n{snippet}"


def _tool_search_project(args: dict[str, Any]) -> str:
    query = str(args.get("query") or "").strip()
    if not query:
        raise ValueError("Пустой поисковый запрос.")
    file_glob = str(args.get("file_glob") or "*.md").strip()
    q_low = query.lower()
    hits: list[str] = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel_parts = p.relative_to(ROOT).parts
        if any(part in IGNORED_DIRS or part == "results" or part == "runtime" for part in rel_parts):
            continue
        rel_posix = "/".join(rel_parts)
        if not (fnmatch.fnmatch(rel_posix, file_glob) or fnmatch.fnmatch(p.name, file_glob)):
            continue
        if p.stat().st_size > 300_000:
            continue
        try:
            lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        for lineno, line in enumerate(lines, 1):
            if q_low in line.lower():
                hits.append(f"{rel_posix}:{lineno}: {line.strip()[:160]}")
                if len(hits) >= 30:
                    return f"Совпадения для '{query}' (первые 30):\n" + "\n".join(hits)
    if not hits:
        return f"Совпадений для '{query}' в '{file_glob}' не найдено."
    return f"Совпадения для '{query}' ({len(hits)}):\n" + "\n".join(hits)


def _binom_pmf(n: int, k: int, p: float) -> float:
    n_i, k_i = int(n), int(k)
    if k_i < 0 or k_i > n_i:
        return 0.0
    return math.comb(n_i, k_i) * (p ** k_i) * ((1.0 - p) ** (n_i - k_i))


def _binom_cdf(n: int, k: int, p: float) -> float:
    return sum(_binom_pmf(int(n), i, float(p)) for i in range(int(k) + 1))


def _entropy_bernoulli(p: float) -> float:
    p_f = float(p)
    if p_f <= 0.0 or p_f >= 1.0:
        return 0.0
    return -(p_f * math.log2(p_f) + (1.0 - p_f) * math.log2(1.0 - p_f))


SAFE_FUNCS: dict[str, Any] = {
    "abs": abs,
    "min": min,
    "max": max,
    "round": lambda x, nd=0: round(float(x), int(nd)),
    "sqrt": math.sqrt,
    "exp": math.exp,
    "log": math.log,
    "log2": math.log2,
    "comb": lambda n, k: math.comb(int(n), int(k)),
    "brier": lambda q, y: (float(q) - float(y)) ** 2,
    "binom_pmf": _binom_pmf,
    "binom_cdf": _binom_cdf,
    "entropy": _entropy_bernoulli,
    "flow4_u": lambda r, u, dt: flow4_step(float(r), float(u), float(dt))[1],
    "flow4_r": lambda r, u, dt: flow4_step(float(r), float(u), float(dt))[0],
}

SAFE_CONSTS = {"pi": math.pi, "e": math.e}
SAFE_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
SAFE_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _eval_ast(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _eval_ast(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.Name) and node.id in SAFE_CONSTS:
        return float(SAFE_CONSTS[node.id])
    if isinstance(node, ast.UnaryOp) and type(node.op) in SAFE_UNARY:
        return float(SAFE_UNARY[type(node.op)](_eval_ast(node.operand)))
    if isinstance(node, ast.BinOp) and type(node.op) in SAFE_BINOPS:
        left = _eval_ast(node.left)
        right = _eval_ast(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 1024:
            raise ValueError("Слишком большая степень.")
        return float(SAFE_BINOPS[type(node.op)](left, right))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in SAFE_FUNCS:
        if node.keywords:
            raise ValueError("Именованные аргументы не поддерживаются.")
        vals = [_eval_ast(a) for a in node.args]
        return float(SAFE_FUNCS[node.func.id](*vals))
    raise ValueError(f"Недопустимая конструкция в математической пробе: {type(node).__name__}")


def _tool_math_probe(args: dict[str, Any]) -> str:
    expr = str(args.get("expression") or "").strip()
    if not expr or len(expr) > 300:
        raise ValueError("Укажите корректное математическое выражение (до 300 символов).")
    tree = ast.parse(expr, mode="eval")
    result = _eval_ast(tree)
    return f"Расчёт `{expr}` = {result:.8g}"


def _tool_write_note(args: dict[str, Any]) -> str:
    raw_name = Path(str(args.get("filename") or "note.md")).name
    safe_name = "".join(c for c in raw_name if c.isalnum() or c in ("-", "_", "."))
    if not safe_name or safe_name.startswith("."):
        safe_name = "note.md"
    if "." not in safe_name:
        safe_name += ".md"
    content = str(args.get("content") or "")
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    target = (NOTES_DIR / safe_name).resolve()
    if not target.is_relative_to(NOTES_DIR.resolve()):
        raise ValueError("Запись разрешена только в runtime/workspace_notes/.")
    target.write_text(content, encoding="utf-8")
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]
    return f"Записан файл runtime/workspace_notes/{safe_name} ({len(content)} симв., sha256:{digest})."


DISPATCH = {
    "list_project_files": _tool_list_files,
    "read_project_file": _tool_read_file,
    "search_project": _tool_search_project,
    "run_math_probe": _tool_math_probe,
    "write_workspace_note": _tool_write_note,
}


def execute_tool(name: str, args: dict[str, Any] | None = None) -> ToolReceipt:
    clean_args = dict(args or {})
    ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    fn = DISPATCH.get(name)
    if fn is None:
        out = f"Неизвестный инструмент '{name}'. Доступны: {', '.join(sorted(DISPATCH))}."
        ok = False
    else:
        try:
            out = fn(clean_args)
            ok = True
        except Exception as exc:
            out = f"Ошибка инструмента {name}: {exc}"
            ok = False
    digest_payload = json.dumps(
        {"tool": name, "args": clean_args, "ok": ok, "output": out, "at": ts},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    receipt_hash = hashlib.sha256(digest_payload.encode("utf-8")).hexdigest()
    return ToolReceipt(
        tool=name,
        args=clean_args,
        ok=ok,
        output=out,
        receipt_hash=receipt_hash,
        at=ts,
    )
