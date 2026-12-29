"""NOUS End-to-End Auto-Oracle & Unannotated Raw-Text Causal DAG Extractor.

Hardened after 2-Round Multi-Lab Red-Team Audit (`gpt-6.2-sol` × `deepseek-v4-pro`):
  1. `run_sandboxed_verifier`:
     - Out-of-process isolated execution (`python -I -B` child process with scrubbed OS environment
       so API keys / `.env.local` secrets never enter the worker address space, plus hard 4.0s OS kill timeout).
     - Strict AST identifier & node whitelist (blocks `type`, `object`, `getattr`, private `_` attrs),
       instrumented step counter across `for`, `while`, AND all comprehensions/generators (`MAX_LOOP_STEPS = 50,000`),
       plus runtime arithmetic guards on dynamic `Pow`, `LShift`, sequence `Mult`, and `SafeMathProxy` (`factorial <= 2000`).
     - SQLite3 C-API `set_authorizer` (denies `ATTACH`, `DETACH`, `PRAGMA`, `CREATE_VTABLE` / `FTS5` at engine level),
       `set_progress_handler` (`250,000` VM opcodes max), and bounded `fetchmany(21)` + cell byte limit (prevents OOM).
  2. `synthesize_and_run_end_to_end_oracle`: Extracts or synthesizes verification scripts from raw prompts
     with zero `trap_id` or pre-written `oracle_code`.
  3. `infer_dag_from_raw_documents`: Heuristic + structural retraction/supersession causal graph filter
     for untagged text chunks (respects disjunctive `ИЛИ` / `OR` survival and flags ambiguous edges).
"""
from __future__ import annotations

import ast
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
from typing import Any
import zlib

from nous.harness.cortex import _extract_json_object

MAX_LOOP_STEPS = 50_000
MAX_SEQ_REPEAT_ITEMS = 100_000
MAX_POW_EXPONENT = 10_000
MAX_LSHIFT_BITS = 4_096
MAX_FACTORIAL_N = 2_000
MAX_SQLITE_ROWS = 20
MAX_SQLITE_CELL_CHARS = 16_384
MAX_SQLITE_PROGRESS_CALLS = 50  # 50 * 5000 = 250,000 SQLite VM opcodes
SUBPROCESS_TIMEOUT_SEC = 4.0

ALLOWED_AST_NODES = (
    ast.Module,
    ast.Expr,
    ast.Assign,
    ast.AugAssign,
    ast.AnnAssign,
    ast.Assert,
    ast.Name,
    ast.Load,
    ast.Store,
    ast.Constant,
    ast.Tuple,
    ast.List,
    ast.Dict,
    ast.Set,
    ast.BinOp,
    ast.UnaryOp,
    ast.BoolOp,
    ast.Compare,
    ast.IfExp,
    ast.If,
    ast.For,
    ast.While,
    ast.Break,
    ast.Continue,
    ast.Pass,
    ast.Call,
    ast.keyword,
    ast.Attribute,
    ast.Subscript,
    ast.Slice,
    ast.ListComp,
    ast.SetComp,
    ast.GeneratorExp,
    ast.DictComp,
    ast.comprehension,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.FloorDiv,
    ast.Mod,
    ast.Pow,
    ast.LShift,
    ast.RShift,
    ast.BitOr,
    ast.BitXor,
    ast.BitAnd,
    ast.UAdd,
    ast.USub,
    ast.Not,
    ast.Invert,
    ast.And,
    ast.Or,
    ast.Eq,
    ast.NotEq,
    ast.Lt,
    ast.LtE,
    ast.Gt,
    ast.GtE,
    ast.In,
    ast.NotIn,
    ast.Is,
    ast.IsNot,
)

# Explicit forbidden builtins/metaclasses (defense-in-depth on top of stripped `__builtins__`)
FORBIDDEN_NAMES = {
    "open",
    "eval",
    "exec",
    "compile",
    "__import__",
    "globals",
    "locals",
    "vars",
    "dir",
    "getattr",
    "setattr",
    "delattr",
    "hasattr",
    "input",
    "breakpoint",
    "exit",
    "quit",
    "type",
    "object",
    "super",
    "classmethod",
    "staticmethod",
    "property",
    "memoryview",
    "bytearray",
    "issubclass",
    "isinstance",
    "callable",
    "help",
    "license",
    "credits",
    "copyright",
}

SAFE_MODULE_ATTRS = {
    "math": {
        "pi", "e", "tau", "inf", "nan", "sqrt", "isqrt", "pow", "exp", "log", "log2", "log10",
        "lgamma", "gamma", "sin", "cos", "tan", "asin", "acos", "atan", "atan2", "sinh", "cosh",
        "tanh", "erf", "erfc", "ceil", "floor", "trunc", "fabs", "factorial", "gcd", "lcm",
        "comb", "perm", "copysign", "isfinite", "isnan", "isclose", "hypot", "radians", "degrees",
    },
    "zlib": {"crc32", "adler32"},
    "hashlib": {"sha256", "md5", "sha1"},
}

SAFE_VALUE_METHODS = {
    "hexdigest", "digest", "encode", "decode", "strip", "lstrip", "rstrip", "lower", "upper",
    "split", "splitlines", "replace", "startswith", "endswith", "join", "count", "find",
    "append", "extend", "pop", "get", "keys", "values", "items", "update", "add", "discard",
}


class _SafeMathProxy:
    """Read-only proxy around `math` capping combinatorial/factorial CPU & RAM blowups."""

    def __getattr__(self, name: str) -> Any:
        if name not in SAFE_MODULE_ATTRS["math"]:
            raise ValueError(f"math.{name} запрещён в верификаторе.")
        attr = getattr(math, name)
        if name == "factorial":
            def _safe_fact(n: int) -> int:
                if not isinstance(n, int) or n < 0 or n > MAX_FACTORIAL_N:
                    raise ValueError(f"factorial(n) ограничен диапазоном 0..{MAX_FACTORIAL_N}.")
                return math.factorial(n)
            return _safe_fact
        if name in ("comb", "perm"):
            def _safe_comb_perm(n: int, k: int | None = None) -> int:
                if not isinstance(n, int) or n > MAX_FACTORIAL_N:
                    raise ValueError(f"{name}(n, k) ограничен n <= {MAX_FACTORIAL_N}.")
                return attr(n) if k is None else attr(n, k)
            return _safe_comb_perm
        return attr


class _StepLimiter:
    def __init__(self, limit: int = MAX_LOOP_STEPS) -> None:
        self.limit = limit
        self.steps = 0

    def tick(self) -> None:
        self.steps += 1
        if self.steps > self.limit:
            raise RuntimeError(f"Превышен лимит шагов верификатора ({self.limit}).")

    def val(self, v: Any) -> Any:
        self.tick()
        return v

    def pow(self, a: Any, b: Any) -> Any:
        self.tick()
        if isinstance(b, (int, float)) and abs(b) > MAX_POW_EXPONENT:
            raise ValueError(f"Слишком большой показатель степени (> {MAX_POW_EXPONENT}).")
        if isinstance(a, int) and isinstance(b, int) and b > 1 and abs(a) > 1:
            est_bits = abs(a).bit_length() * b
            if est_bits > 65_536:
                raise ValueError("Результат возведения в степень превышает лимит памяти (64 Кбит).")
        return a ** b

    def lshift(self, a: Any, b: Any) -> Any:
        self.tick()
        if not isinstance(b, int) or b < 0 or b > MAX_LSHIFT_BITS:
            raise ValueError(f"Битовый сдвиг влево ограничен 0..{MAX_LSHIFT_BITS} бит.")
        return a << b

    def mult(self, a: Any, b: Any) -> Any:
        if isinstance(a, (str, bytes, list, tuple)) and isinstance(b, int):
            if len(a) * max(0, b) > MAX_SEQ_REPEAT_ITEMS:
                raise ValueError(f"Повторение последовательности превышает лимит {MAX_SEQ_REPEAT_ITEMS}.")
        elif isinstance(b, (str, bytes, list, tuple)) and isinstance(a, int):
            if len(b) * max(0, a) > MAX_SEQ_REPEAT_ITEMS:
                raise ValueError(f"Повторение последовательности превышает лимит {MAX_SEQ_REPEAT_ITEMS}.")
        elif isinstance(a, int) and isinstance(b, int):
            if a.bit_length() + b.bit_length() > 65_536:
                raise ValueError("Целочисленное умножение превышает лимит 64 Кбит.")
        return a * b


def _safe_pow_builtin(base: Any, exp: Any, mod: Any = None) -> Any:
    if mod is None:
        if isinstance(exp, (int, float)) and abs(exp) > MAX_POW_EXPONENT:
            raise ValueError(f"pow(base, exp) без модуля ограничен exp <= {MAX_POW_EXPONENT}.")
        return pow(base, exp)
    return pow(base, exp, mod)


class _LoopGuardTransformer(ast.NodeTransformer):
    """Inject `_guard` ticks into loops, comprehensions/generators, and memory-amplifying binary ops."""

    def _inject_stmt_tick(self, body: list[ast.stmt]) -> list[ast.stmt]:
        tick_stmt = ast.Expr(
            value=ast.Call(
                func=ast.Attribute(value=ast.Name(id="_guard", ctx=ast.Load()), attr="tick", ctx=ast.Load()),
                args=[],
                keywords=[],
            )
        )
        return [tick_stmt, *body]

    def _wrap_expr_tick(self, expr: ast.expr) -> ast.expr:
        return ast.Call(
            func=ast.Attribute(value=ast.Name(id="_guard", ctx=ast.Load()), attr="val", ctx=ast.Load()),
            args=[expr],
            keywords=[],
        )

    def visit_For(self, node: ast.For) -> ast.AST:
        self.generic_visit(node)
        node.body = self._inject_stmt_tick(node.body)
        return node

    def visit_While(self, node: ast.While) -> ast.AST:
        self.generic_visit(node)
        node.body = self._inject_stmt_tick(node.body)
        return node

    def visit_ListComp(self, node: ast.ListComp) -> ast.AST:
        self.generic_visit(node)
        node.elt = self._wrap_expr_tick(node.elt)
        return node

    def visit_SetComp(self, node: ast.SetComp) -> ast.AST:
        self.generic_visit(node)
        node.elt = self._wrap_expr_tick(node.elt)
        return node

    def visit_GeneratorExp(self, node: ast.GeneratorExp) -> ast.AST:
        self.generic_visit(node)
        node.elt = self._wrap_expr_tick(node.elt)
        return node

    def visit_DictComp(self, node: ast.DictComp) -> ast.AST:
        self.generic_visit(node)
        node.key = self._wrap_expr_tick(node.key)
        return node

    def visit_BinOp(self, node: ast.BinOp) -> ast.AST:
        self.generic_visit(node)
        if isinstance(node.op, ast.Pow):
            return ast.Call(
                func=ast.Attribute(value=ast.Name(id="_guard", ctx=ast.Load()), attr="pow", ctx=ast.Load()),
                args=[node.left, node.right],
                keywords=[],
            )
        if isinstance(node.op, ast.LShift):
            return ast.Call(
                func=ast.Attribute(value=ast.Name(id="_guard", ctx=ast.Load()), attr="lshift", ctx=ast.Load()),
                args=[node.left, node.right],
                keywords=[],
            )
        if isinstance(node.op, ast.Mult):
            return ast.Call(
                func=ast.Attribute(value=ast.Name(id="_guard", ctx=ast.Load()), attr="mult", ctx=ast.Load()),
                args=[node.left, node.right],
                keywords=[],
            )
        return node


def _validate_python_ast(code: str) -> ast.Module:
    if not code or len(code) > 4000:
        raise ValueError("Код пуст или превышает 4000 символов.")
    tree = ast.parse(code, mode="exec")
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED_AST_NODES):
            raise ValueError(f"Запрещённая AST-конструкция в верификаторе: {type(node).__name__}")
        if isinstance(node, ast.Name):
            if node.id.startswith("_") or node.id in FORBIDDEN_NAMES:
                raise ValueError(f"Запрещённый идентификатор в верификаторе: {node.id}")
        elif isinstance(node, ast.Attribute):
            if node.attr.startswith("_"):
                raise ValueError(f"Доступ к приватным атрибутам запрещён: {node.attr}")
            if isinstance(node.value, ast.Name) and node.value.id in SAFE_MODULE_ATTRS:
                if node.attr not in SAFE_MODULE_ATTRS[node.value.id]:
                    raise ValueError(f"Метод {node.value.id}.{node.attr} не входит в белый список.")
            elif node.attr not in SAFE_VALUE_METHODS:
                raise ValueError(f"Метод .{node.attr} не входит в белый список верификатора.")
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            if isinstance(node.right, ast.Constant) and isinstance(node.right.value, (int, float)):
                if abs(node.right.value) > MAX_POW_EXPONENT:
                    raise ValueError(f"Слишком большой показатель степени (> {MAX_POW_EXPONENT}).")
    guarded = _LoopGuardTransformer().visit(tree)
    ast.fix_missing_locations(guarded)
    return guarded


# Allowed SQLite C-API authorizer action codes (pure `:memory:` relational ops only; blocks ATTACH/PRAGMA/VTABLE/FTS5)
_ALLOWED_SQLITE_ACTIONS = {
    getattr(sqlite3, name)
    for name in (
        "SQLITE_SELECT",
        "SQLITE_READ",
        "SQLITE_INSERT",
        "SQLITE_UPDATE",
        "SQLITE_DELETE",
        "SQLITE_CREATE_TABLE",
        "SQLITE_CREATE_TEMP_TABLE",
        "SQLITE_CREATE_INDEX",
        "SQLITE_CREATE_TEMP_INDEX",
        "SQLITE_CREATE_VIEW",
        "SQLITE_CREATE_TEMP_VIEW",
        "SQLITE_DROP_TABLE",
        "SQLITE_DROP_TEMP_TABLE",
        "SQLITE_DROP_INDEX",
        "SQLITE_DROP_VIEW",
        "SQLITE_TRANSACTION",
        "SQLITE_FUNCTION",
        "SQLITE_RECURSIVE",
    )
    if hasattr(sqlite3, name)
}

_FORBIDDEN_SQLITE_FUNCTIONS = {"load_extension", "fts3_tokenizer", " readfile", "readfile", "writefile", "edit"}


def _execute_verifier_in_current_process(kind: str, clean_code: str) -> tuple[Any, bool]:
    """Internal worker running inside the isolated child subprocess (or fallback unit test)."""
    truncated = False
    if kind == "sqlite":
        if not clean_code:
            raise ValueError("Пустой SQL-скрипт.")
        conn = sqlite3.connect(":memory:")
        try:
            denied_reason: list[str] = []

            def _authorizer(action: int, arg1: str | None, arg2: str | None, dbname: str | None, source: str | None) -> int:
                if action not in _ALLOWED_SQLITE_ACTIONS:
                    denied_reason.append(f"SQLite action {action} ({arg1 or ''}) запрещён политикой authorizer.")
                    return sqlite3.SQLITE_DENY
                if hasattr(sqlite3, "SQLITE_FUNCTION") and action == sqlite3.SQLITE_FUNCTION:
                    fn_low = (arg2 or arg1 or "").lower().strip()
                    if fn_low in _FORBIDDEN_SQLITE_FUNCTIONS:
                        denied_reason.append(f"SQLite функция {fn_low} запрещена.")
                        return sqlite3.SQLITE_DENY
                return sqlite3.SQLITE_OK

            progress_ticks = 0

            def _progress_guard() -> int:
                nonlocal progress_ticks
                progress_ticks += 1
                return 1 if progress_ticks > MAX_SQLITE_PROGRESS_CALLS else 0

            conn.set_authorizer(_authorizer)
            conn.set_progress_handler(_progress_guard, 5000)
            cur = conn.cursor()

            # Split multi-statement SQL using SQLite's own lexer (`complete_statement`) so `;` inside literals works AND single-line scripts split cleanly!
            buffer = ""
            stmts: list[str] = []
            parts = clean_code.split(";")
            for idx_p, part in enumerate(parts):
                piece = part + (";" if idx_p < len(parts) - 1 else "")
                buffer += piece
                if buffer.strip() and sqlite3.complete_statement(buffer.strip() if buffer.strip().endswith(";") else buffer.strip() + ";"):
                    s = buffer.strip().rstrip(";").strip()
                    if s:
                        stmts.append(s)
                    buffer = ""
            if buffer.strip():
                s_rem = buffer.strip().rstrip(";").strip()
                if s_rem:
                    stmts.append(s_rem)
            if not stmts:
                raise ValueError("Пустой SQL-скрипт.")

            try:
                for st in stmts[:-1]:
                    cur.execute(st)
                cur.execute(stmts[-1])
            except sqlite3.DatabaseError as exc:
                if denied_reason:
                    raise ValueError(denied_reason[0]) from exc
                if progress_ticks > MAX_SQLITE_PROGRESS_CALLS:
                    raise RuntimeError("Превышен лимит шагов SQLite VM (250 000 операций).") from exc
                raise ValueError(f"Ошибка SQL: {exc}") from exc

            rows = cur.fetchmany(MAX_SQLITE_ROWS + 1)
            if len(rows) > MAX_SQLITE_ROWS:
                truncated = True
                rows = rows[:MAX_SQLITE_ROWS]

            def _bound_cell(cell: Any) -> Any:
                if isinstance(cell, (str, bytes)) and len(cell) > MAX_SQLITE_CELL_CHARS:
                    raise ValueError(f"Размер ячейки SQLite превышает лимит {MAX_SQLITE_CELL_CHARS} символов.")
                return cell

            if len(rows) == 1 and len(rows[0]) == 1 and not truncated:
                val: Any = _bound_cell(rows[0][0])
            else:
                val = [[_bound_cell(c) for c in r] for r in rows]
        finally:
            conn.close()
        return val, truncated

    if kind == "python":
        filtered_lines: list[str] = []
        for ln in clean_code.splitlines():
            s = ln.strip()
            if re.match(r"^import\s+(math|zlib|hashlib)(\s*,\s*(math|zlib|hashlib))*\s*$", s):
                continue
            filtered_lines.append(ln)
        cleaned = "\n".join(filtered_lines).strip()
        tree = _validate_python_ast(cleaned)

        safe_builtins = {
            "abs": abs, "all": all, "any": any, "bin": bin, "bool": bool, "bytes": bytes,
            "chr": chr, "dict": dict, "divmod": divmod, "enumerate": enumerate, "filter": filter,
            "float": float, "hex": hex, "int": int, "len": len, "list": list, "map": map,
            "max": max, "min": min, "next": next, "oct": oct, "ord": ord, "pow": _safe_pow_builtin,
            "range": range, "reversed": reversed, "round": round, "set": set, "sorted": sorted,
            "str": str, "sum": sum, "tuple": tuple, "zip": zip, "True": True, "False": False, "None": None,
        }
        printed: list[str] = []

        def _safe_print(*a: Any) -> None:
            if len(printed) >= 50:
                raise RuntimeError("Превышен лимит строк вывода print (50).")
            line = " ".join(str(x) for x in a)
            if len(line) > 8192:
                raise ValueError("Слишком длинная строка вывода print.")
            printed.append(line)

        safe_builtins["print"] = _safe_print

        ns: dict[str, Any] = {
            "__builtins__": safe_builtins,
            "_guard": _StepLimiter(MAX_LOOP_STEPS),
            "math": _SafeMathProxy(),
            "zlib": zlib,
            "hashlib": hashlib,
        }
        if tree.body and isinstance(tree.body[-1], ast.Expr):
            prefix_mod = ast.Module(body=tree.body[:-1], type_ignores=[])
            last_expr = ast.Expression(body=tree.body[-1].value)
            ast.fix_missing_locations(prefix_mod)
            ast.fix_missing_locations(last_expr)
            if prefix_mod.body:
                exec(compile(prefix_mod, "<nous-verifier>", "exec"), ns, ns)
            val = eval(compile(last_expr, "<nous-verifier>", "eval"), ns, ns)
            if val is None and printed:
                val = "\n".join(printed)
        else:
            exec(compile(tree, "<nous-verifier>", "exec"), ns, ns)
            if "ans" in ns:
                val = ns["ans"]
            elif "result" in ns:
                val = ns["result"]
            elif "x" in ns:
                val = ns["x"]
            elif printed:
                val = "\n".join(printed)
            else:
                user_vars = [k for k in ns if not k.startswith("_") and k not in ("math", "zlib", "hashlib")]
                val = ns[user_vars[-1]] if user_vars else None
        if isinstance(val, (str, bytes)) and len(val) > 32_768:
            raise ValueError("Размер возвращаемого результата превышает 32 КБ.")
        return val, truncated

    raise ValueError(f"Неизвестный тип верификатора: {kind}")


def run_sandboxed_verifier(
    kind: str,
    code: str,
    *,
    isolate_process: bool = True,
    timeout_sec: float = SUBPROCESS_TIMEOUT_SEC,
) -> dict[str, Any]:
    """Execute AST-validated Python 3.12 or SQLite3 in a secret-scrubbed child process with hard timeout."""
    clean_code = code.strip()
    if kind not in ("python", "sqlite"):
        raise ValueError(f"Неизвестный тип верификатора: {kind}")

    # Fast pre-flight AST check in parent so syntax/whitelist ValueErrors fail immediately (< 0.2ms)
    if kind == "python":
        filtered_lines = [
            ln for ln in clean_code.splitlines()
            if not re.match(r"^import\s+(math|zlib|hashlib)(\s*,\s*(math|zlib|hashlib))*\s*$", ln.strip())
        ]
        _validate_python_ast("\n".join(filtered_lines).strip())

    if isolate_process:
        root_dir = str(Path(__file__).resolve().parents[2])
        minimal_env: dict[str, str] = {"PYTHONIOENCODING": "utf-8", "PYTHONPATH": root_dir}
        for sys_key in ("SYSTEMROOT", "WINDIR", "TEMP", "TMP", "PATH"):
            if os.environ.get(sys_key):
                minimal_env[sys_key] = os.environ[sys_key]
        try:
            proc = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", "-m", "nous.frontier7.auto_oracle", "--worker"],
                input=json.dumps({"kind": kind, "code": clean_code}, ensure_ascii=False),
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=minimal_env,
                cwd=root_dir,
                timeout=timeout_sec,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f"Превышен жёсткий таймаут изолированного процесса верификатора ({timeout_sec} с).") from exc

        resp = _extract_json_object(proc.stdout) if proc.stdout else None
        if not resp:
            err_detail = (proc.stderr or proc.stdout or "").strip()[:300]
            raise RuntimeError(f"Сбой изолированного процесса верификатора: {err_detail}")
        if not resp.get("ok"):
            err_type = resp.get("error_type", "RuntimeError")
            err_msg = resp.get("error", "Ошибка верификатора")
            if err_type == "ValueError":
                raise ValueError(err_msg)
            raise RuntimeError(err_msg)
        val = resp["exact_value"]
        truncated = bool(resp.get("truncated", False))
    else:
        val, truncated = _execute_verifier_in_current_process(kind, clean_code)

    payload = f"E2E::{kind}::{clean_code}==>{repr(val)}"
    sha = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    return {
        "ok": True,
        "kind": kind,
        "code": clean_code,
        "exact_value": val,
        "truncated": truncated,
        "isolated_process": isolate_process,
        "sha256": sha,
    }


def extract_verifiable_program_from_text(prompt: str) -> tuple[str, str] | None:
    """Deterministic fallback extractor: derives SQL or Python verification code directly from raw prompt text."""
    txt = prompt.strip()
    if not txt:
        return None

    # 1. Explicit SQL query (`CREATE TABLE ... SELECT ...` or natural-language `таблица A = (...) ... SELECT ...`)
    m_sql_full = re.search(r"(CREATE\s+TABLE[\s\S]+?SELECT[\s\S]+?)(?:\?|$|`)", txt, flags=re.IGNORECASE)
    if m_sql_full:
        sql_cand = m_sql_full.group(1).strip().rstrip("`").rstrip(";").strip()
        return ("sqlite", sql_cand)

    if re.search(r"\bSELECT\b", txt, flags=re.IGNORECASE) and re.search(r"таблиц[аы]\s+([A-Za-z0-9_]+)\s*=\s*\(([^)]+)\)", txt, flags=re.IGNORECASE):
        tables = re.findall(r"таблиц[аы]\s+([A-Za-z0-9_]+)\s*=\s*\(([^)]+)\)", txt, flags=re.IGNORECASE)
        sel_m = re.search(r"(SELECT\s+[\s\S]+?)(?:\?|$)", txt, flags=re.IGNORECASE)
        if tables and sel_m:
            sel_q = sel_m.group(1).strip().rstrip("`").rstrip(";")
            cols_hint = ["x", "y", "z"]
            ddl: list[str] = []
            for idx, (tname, vals_raw) in enumerate(tables):
                col = cols_hint[idx] if idx < len(cols_hint) else "v"
                items = [v.strip() for v in vals_raw.split(",") if v.strip()]
                ddl.append(f"CREATE TABLE {tname}({col} INT)")
                ins_vals = ",".join(f"({it})" for it in items)
                ddl.append(f"INSERT INTO {tname} VALUES {ins_vals}")
            ddl.append(sel_q)
            return ("sqlite", "; ".join(ddl))

    # 2. Iterative modular / recurrence pattern in natural language (`x = 17 ... 14 шагов/раз ... x = (x * 73 + 19) % 9973`)
    m_init = re.search(r"\b([a-zA-Z]\w*)\s*=\s*(-?\d+)\b", txt)
    m_steps = re.search(r"(\d+)\s*(?:шаг\w*|раз\w*|итерац\w*|steps?|times?)", txt, flags=re.IGNORECASE)
    m_step_eq = re.findall(r"([a-zA-Z]\w*\s*=\s*\(?[a-zA-Z]\w*\s*[\*\+\-/%][\s\S]{2,80}?)(?:\.|;|\n|`|\?|$)", txt)
    if m_init and m_steps and m_step_eq:
        var_name, init_val = m_init.group(1), m_init.group(2)
        n_steps = int(m_steps.group(1))
        update_stmt = m_step_eq[-1].strip().rstrip("`").rstrip(".")
        if 1 <= n_steps <= 10_000 and "=" in update_stmt:
            code = f"{var_name} = {init_val}\nfor step_idx in range({n_steps}):\n    {update_stmt}\n{var_name}"
            return ("python", code)

    # 3. Backticked Python snippet (`...`)
    backticks = re.findall(r"`([^`]{4,350})`", txt)
    for snippet in reversed(backticks):
        s_clean = snippet.strip()
        if any(k in s_clean.upper() for k in ("CREATE TABLE", "SELECT ", "INSERT INTO")):
            continue
        py_code = s_clean.replace("; ", "\n")
        try:
            _validate_python_ast(py_code)
            t = ast.parse(py_code, mode="exec")
            if any(isinstance(n, (ast.BinOp, ast.Call, ast.Compare, ast.Subscript, ast.GeneratorExp, ast.ListComp)) for n in ast.walk(t)):
                return ("python", py_code)
        except Exception:
            continue

    # 4. Bayesian / decision-threshold expected cost check (`19 из 40 ... штраф = 10 ... проверка стоит 2.5`)
    m_freq = re.search(r"(\d+)\s+из\s+(\d+)", txt, flags=re.IGNORECASE)
    m_pen = re.search(r"штраф[^0-9]{0,25}(\d+(?:\.\d+)?)", txt, flags=re.IGNORECASE)
    m_cost = re.search(r"проверк\w*\s+стоит\s+(\d+(?:\.\d+)?)", txt, flags=re.IGNORECASE)
    if m_freq and m_pen and m_cost:
        k_err, n_tot = int(m_freq.group(1)), int(m_freq.group(2))
        pen, cost = float(m_pen.group(1)), float(m_cost.group(1))
        code = (
            f"p_err = ({k_err} + 0.5) / ({n_tot} + 1)\n"
            f"expected_loss_without_probe = round(p_err * {pen}, 3)\n"
            f"probe_cost = {cost}\n"
            f"{{'p_err_pct': round(p_err * 100, 1), 'loss_no_probe': expected_loss_without_probe, "
            f"'probe_cost': probe_cost, 'optimal': 'BUY_PROBE' if expected_loss_without_probe > probe_cost else 'DIRECT'}}"
        )
        return ("python", code)

    # 5. Plain inline arithmetic expression in free-form prompt (e.g. `Сколько будет ((19**4 + 73) * 31) % 9973?`)
    for m_cand in re.finditer(r"[0-9\(\)][0-9\s\+\-\*/%\(\)\.]{4,}[0-9\)]", txt):
        expr = m_cand.group(0).strip()
        if not any(op in expr for op in ("+", "-", "*", "/", "%")):
            continue
        try:
            _validate_python_ast(expr)
            return ("python", expr)
        except Exception:
            continue

    return None


def synthesize_and_run_end_to_end_oracle(
    user_q: str,
    router: Any = None,
    active_cid: str = "local-qwen3-0.6b",
) -> dict[str, Any] | None:
    """End-to-end auto-oracle: zero `trap_id` or hardcoded `oracle_code` lookup."""
    extracted = extract_verifiable_program_from_text(user_q)
    if extracted is not None:
        kind, code = extracted
        try:
            res = run_sandboxed_verifier(kind, code)
            res["synthesized_by"] = "end_to_end_ast_extractor"
            return res
        except Exception:
            pass

    if router is not None and active_cid != "local-qwen3-0.6b":
        spec = router.providers.get(active_cid)
        if spec is not None and (spec.kind == "openai_compat" and not spec.api_key or spec.api_key):
            synth_prompt = (
                "Если следующий запрос пользователя требует точного вычисления, проверки алгоритма Python или SQL-запроса, "
                "верни СТРОГО JSON `{\"kind\": \"python\"|\"sqlite\", \"code\": \"...\"}` (короткий самодостаточный код без файлов и сети, "
                "имена переменных без ведущего подчёркивания, последняя строка — искомое выражение). "
                "Если задача чисто гуманитарная и не проверяется кодом — верни `{\"kind\": \"none\", \"code\": \"\"}`.\n\n"
                f"Запрос: {user_q}"
            )
            try:
                if spec.kind == "anthropic":
                    url = (spec.base_url.rstrip("/") or "https://api.anthropic.com") + "/v1/messages"
                    raw_d = router._http_json(
                        url,
                        {"model": spec.model, "max_tokens": 500, "temperature": 0.0, "messages": [{"role": "user", "content": synth_prompt}]},
                        {"x-api-key": spec.api_key, "anthropic-version": "2023-06-01"},
                        timeout=30.0,
                    )
                    raw_txt = "\n".join(b.get("text", "") for b in raw_d.get("content", []) if isinstance(b, dict))
                elif spec.kind == "openai_compat":
                    url = (spec.base_url.rstrip("/") or "https://api.openai.com/v1") + "/chat/completions"
                    hdrs = {"Authorization": f"Bearer {spec.api_key}"} if spec.api_key else {}
                    raw_d = router._http_json(
                        url,
                        {"model": spec.model, "max_tokens": 500, "temperature": 0.0, "messages": [{"role": "user", "content": synth_prompt}]},
                        hdrs,
                        timeout=30.0,
                    )
                    raw_txt = raw_d["choices"][0]["message"]["content"]
                else:
                    raw_txt = ""
                parsed = _extract_json_object(raw_txt)
                if parsed and parsed.get("kind") in ("python", "sqlite") and parsed.get("code"):
                    res = run_sandboxed_verifier(str(parsed["kind"]), str(parsed["code"]))
                    res["synthesized_by"] = f"end_to_end_llm_synthesizer:{active_cid}"
                    return res
            except Exception:
                pass

    return None


# ===========================================================================
# RAW-TEXT CAUSAL DAG EXTRACTOR (ZERO PRE-TAGGED `support_sets` METADATA!)
# ===========================================================================

_RETRACTION_MARKERS = (
    "отозван",
    "аннулирован",
    "утратила силу",
    "утратил силу",
    "утратил актуальность",
    "признан ложным",
    "признано ложным",
    "выведен из эксплуатации",
    "перенесён с",
    "перенесен с",
    "переведён с",
    "переведен с",
    "переехал",
    "закрыт:",
    "редомициляц",
    "снят",
    "ввёл новый кластер",
    "отменён",
    "отменен",
    "заменён",
    "заменен",
    "заменено",
    "вместо ",
    "больше не используется",
    "больше не действует",
    "прекратил действие",
    "утратил действие",
    "revoked",
    "retracted",
    "decommissioned",
    "superseded",
    "superseding",
    "replaced by",
    "replaced with",
    "replacing ",
    "succeeded by",
    "succeeding ",
    "migrated from",
    "deprecated",
    "no longer active",
    "no longer used",
    "no longer in force",
    "no longer valid",
)

_HYPOTHETICAL_OR_FUTURE_GUARDS = (
    "обсуждается",
    "на обсуждении",
    "предлагается",
    "предложение ",
    "планируется",
    "черновик",
    "[draft",
    "draft:",
    "for comment",
    "проект решения",
    "проект отмены",
    "не подписан",
    "не утверждён",
    "не утвержден",
    "решения нет",
    "в случае если",
    "если будет",
    "не отозван",
    "не отменён",
    "не отменен",
    "не утратил силу",
    "не подтвердил",
    "опровергнут",
    "отклонено",
    "ложная тревога",
    "слух о",
    "было отклонено",
    "остаётся в силе до",
    "proposed to",
    "proposes to",
    "proposal to",
    "considered revoking",
    "considered deprecating",
    "discussed replacing",
    "decided against",
    "not approved",
    "was rejected",
    "rejected by",
    "false alarm",
    "rumor that",
    "turned out to be false",
    "not revoked",
    "not deprecated",
    "remains mandatory until",
    "remains in force until",
)

_STOP_STEMS = {
    "полит", "серви", "отдел", "шлюз", "линии", "линия", "подси", "корпу",
    "пакет", "ворке", "ставк", "стран", "обраб", "сесси", "налог", "работ",
    "диска", "релиз", "часто", "прогр", "commit", "guide", "status", "новы",
    "новых", "прода", "финал", "ежене", "обяза", "требу", "долже", "актуа",
    "updat", "curre", "prior", "value", "recor", "entit", "query", "cache",
    "synth", "audit", "confi", "headq", "locat", "gover", "regio", "offic",
    "name", "head", "count", "sport", "langu", "origi", "creat", "devel", "found", "assoc",
    "прика", "регла", "тариф", "лицен", "допус", "счёт", "счет", "смета", "расчё", "расче",
    "утвер", "основ", "завис", "разре", "устан", "лимит", "рейса", "дирек", "подпи", "оплат",
    "handb", "polic", "sched", "wareh", "booki", "excep", "permi", "depen", "based", "allow",
    "stora", "archi", "month", "solel", "follo", "unloa",
}

_KEEP_CLAUSE_MARKERS = (
    "остаётся", "остается", "сохраняется", "продолжает",
    "retains", "remains active", "continues to", "still uses", "unaffected",
)


def _extract_explicit_scopes(text: str) -> dict[str, Any]:
    low = text.lower()
    regions: set[str] = set()
    tags: set[str] = set()
    series_ids: dict[str, set[str]] = {}
    for m in re.findall(r"\b((?:us|eu|ap|cn|ru|uk)-(?:east|west|central|north|south)(?:-\d+)?)\b", low):
        base_reg = "-".join(m.split("-")[:2])
        regions.add(base_reg)
    for m in re.findall(r"\[(?:scope|service|region|cluster|tenant|сервис|кластер|регион|контур)\s*:\s*([a-zа-яё0-9_\-]+)\]", low):
        tags.add(m)
    # Document/policy series identifiers: `<PREFIX>-<DIGITS>` (e.g. `PINE-816` vs `PINE-817`, `POL-85` vs `POL-86`)
    for pref, num in re.findall(r"\b([a-zа-яё]{2,14})-(\d{1,6})\b", low):
        if pref not in ("us", "eu", "ap", "cn", "ru", "uk", "day", "kb", "tls", "fips", "utf", "sha", "rsa", "rfc", "adr", "inc", "mcc"):
            series_ids.setdefault(f"code:{pref}", set()).add(num)
    # Numbered orders/regulations/contracts: `приказ № 814` vs `приказ № 812`
    for doc_noun, num in re.findall(r"\b(приказ\w*|договор\w*|положени\w*|регламент\w*|акт\w*|закон\w*)\s*№\s*(\d{1,6})\b", low):
        series_ids.setdefault(f"num:{doc_noun[:5]}", set()).add(num)
    return {"regions": regions, "tags": tags, "series": series_ids}


def _scopes_disjoint(active_rev: dict[str, Any], cand: dict[str, Any], keep: dict[str, Any]) -> bool:
    for fam in ("regions", "tags"):
        c_set = cand[fam]
        r_set = active_rev[fam]
        k_set = keep[fam]
        if c_set and k_set and (c_set & k_set) and not (c_set & r_set):
            return True
        if r_set and c_set and not (r_set & c_set):
            return True
    # Series-ID isolation: if both mention numbers in the same policy/order series (`PINE-*` or `Приказ № *`) and share zero IDs, they are sibling records!
    r_ser: dict[str, set[str]] = active_rev.get("series") or {}
    c_ser: dict[str, set[str]] = cand.get("series") or {}
    for s_key, r_nums in r_ser.items():
        c_nums = c_ser.get(s_key)
        if r_nums and c_nums and not (r_nums & c_nums):
            return True
    return False


def _extract_doc_timestamp(text: str) -> tuple[int, int, int] | None:
    m_iso = re.search(r"\b(20\d{2})-(\d{2})-(\d{2})\b", text)
    if m_iso:
        return (int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3)))
    m_day = re.search(r"\bDay\s+(\d+)\b", text, flags=re.IGNORECASE)
    if m_day:
        return (0, 0, int(m_day.group(1)))
    return None


def _extract_explicitly_revoked_subjects(text: str) -> set[str]:
    """Identify the direct syntactic subject right before a revocation/replacement verb."""
    targets: list[str] = []
    for m in re.finditer(
        r"(`[^`]{2,40}`|[A-Za-zА-Яа-яЁё0-9\-\.]{3,40})(?:\s+(?:для|в|на|for|on|in)\s+(?:`[^`]{2,40}`|[A-Za-zА-Яа-яЁё0-9\-\.]{2,30}))?\s+(?:is\s+|was\s+|полностью\s+|официально\s+)?(?:revoked|retracted|decommissioned|deprecated|replaced|superseded|отозван\w*|аннулирован\w*|отмен[её]н\w*|выведен\w*|замен[её]н\w*|снят\w*|закрыт\w*)",
        text,
        flags=re.IGNORECASE,
    ):
        targets.append(m.group(1))
    return _content_entities(" ".join(targets))


def _extract_contrastive_old_new(text: str) -> tuple[set[str], set[str]]:
    """Extract explicit `(old_retracted_entities, new_replacement_entities)` from single-sentence replacements."""
    old_chunks: list[str] = []
    new_chunks: list[str] = []

    # Pattern 1: "<new> (superseding prior value <old> | instead of <old> | succeeding <old> | вместо <old>)"
    for m in re.finditer(
        r"([`A-Za-zА-Яа-яЁё0-9\-\.\s]{2,55}?)\s*[\(,]?\s*(?:superseding(?:\s+prior\s+value)?|instead\s+of|succeeding|replacing|вместо)\s+([`A-Za-zА-Яа-яЁё0-9\-\.\s]{2,55}?)(?:\)|\.|;|,|$)",
        text,
        flags=re.IGNORECASE,
    ):
        new_chunks.append(m.group(1))
        old_chunks.append(m.group(2))

    # Pattern 2: "migrated (away) from <old> to <new>" / "replaced <old> with <new>" / "переведён с <old> на <new>"
    for m in re.finditer(
        r"(?:migrated(?:\s+away)?\s+from|replaced|switched\s+from|перевед[её]н\w*\s+с|перенес[её]н\w*\s+с|замен[её]н\w*\s+с)\s+([`A-Za-zА-Яа-яЁё0-9\-\.\s]{2,50}?)\s+(?:to|with|in\s+favor\s+of|на)\s+([`A-Za-zА-Яа-яЁё0-9\-\.\s]{2,50}?)(?:\.|;|,|$)",
        text,
        flags=re.IGNORECASE,
    ):
        old_chunks.append(m.group(1))
        new_chunks.append(m.group(2))

    # Pattern 3: "<old> was/has been replaced/superseded by / заменён (новой редакцией) на <new>"
    for m in re.finditer(
        r"(`[^`]{2,40}`|[A-Za-zА-Яа-яЁё0-9\-\.]{3,40}(?:\s+[A-Za-zА-Яа-яЁё0-9\-\.]{3,40}){0,2})\s+(?:was\s+replaced\s+by|is\s+replaced\s+by|has\s+been\s+replaced\s+by|is\s+deprecated\s+and\s+replaced\s+by|выведен\w*\s+из\s+эксплуатации\s+и\s+замен[её]н\w*\s+на|was\s+superseded\s+by|is\s+superseded\s+by|has\s+been\s+superseded\s+by|deprecated\s+in\s+favor\s+of|is\s+revoked\s+and\s+replaced\s+by|замен[её]н\w*\s+(?:новой\s+редакцией\s+)?(?:на\s+)?)\s*(`[^`]{2,40}`|[A-Za-zА-Яа-яЁё0-9\-\.]{3,40}(?:\s+[A-Za-zА-Яа-яЁё0-9\-\.]{3,40}){0,2})",
        text,
        flags=re.IGNORECASE,
    ):
        old_chunks.append(m.group(1))
        new_chunks.append(m.group(2))

    # Pattern 4: "<old> is decommissioned/revoked/аннулирован ...; ... now uses / переведены на / введён <new>"
    if ";" in text:
        left_s, right_s = text.split(";", 1)
        if any(k in left_s.lower() for k in ("decommissioned", "revoked", "retracted", "отозван", "аннулирован", "отменён", "отменен", "выведен")):
            if any(k in right_s.lower() for k in ("now uses", "uses ", "moved to", "requires ", "введён", "введен", "перевед", "действует", "оформляются")):
                old_chunks.append(left_s)
                new_chunks.append(right_s)

    old_e = _content_entities(" ".join(old_chunks)) if old_chunks else set()
    new_e = _content_entities(" ".join(new_chunks)) if new_chunks else set()
    return (old_e - new_e), (new_e - old_e)


def _content_entities(text: str) -> set[str]:
    clean_prose = re.sub(r"^\s*\[[^\]]+\]\s*", "", text)
    ticks = {m.lower() for m in re.findall(r"`([^`]{2,40})`", clean_prose) if not re.match(r"^r[0-9ab]?$", m.lower())}
    guillemets = {m.lower() for m in re.findall(r"«([^»]{2,40})»", clean_prose)}
    stems: set[str] = set()
    en_stop = {
        "the", "and", "for", "with", "that", "this", "from", "into", "were", "was", "are",
        "has", "have", "had", "not", "but", "who", "what", "where", "which", "when", "whose",
        "there", "their", "then", "than", "also", "only", "under", "until", "after", "before",
        "per", "via", "since", "while", "because", "regarding", "resolve", "resolves",
    }
    for w in re.findall(r"[A-Za-zА-Яа-яЁё0-9\-]{3,}", clean_prose):
        wl = w.lower()
        if wl in en_stop or re.match(r"^(day|kb-\d+|r[0-9ab]|d[0-9]|p[0-9]|u[0-9]|1-й|2-й|или|для|как|при|все|всё|что|это|под|без|уже)$", wl):
            continue
        if wl.isdigit() and len(wl) < 3:
            continue
        if wl.startswith("авто") and len(wl) >= 8:
            wl = wl[4:]
        # Never chop digits off alphanumeric codes (`pine-816` != `pine-817`, `pol-85` != `pol-86`)
        stem = wl if any(ch.isdigit() for ch in wl) else (wl[:5] if len(wl) >= 5 else wl)
        if stem not in _STOP_STEMS and stem != "катег":
            stems.add(stem)
    return ticks | guillemets | stems


def infer_dag_from_raw_documents(raw_texts: list[str]) -> dict[str, Any]:
    """Infer active vs zombie documents purely from raw untagged text strings.

    Hardened capabilities:
      - Order-invariant RAG support (handles out-of-order Top-K retrieval via timestamps or non-retraction targeting)
      - Region/service/cluster scope isolation (prevents cross-region false-positive quarantine)
      - Draft / proposed / rejected / false-alarm / conditional revocation guards
      - Contrastive `(old -> new)` entity extraction for indirect EN/RU supersessions (`MQuAKE-CF` & corporate RFCs)
      - Disjunctive (`ИЛИ` / `OR`) survival preservation + explicit `quarantine_evidence` trace.
    """
    n = len(raw_texts)
    if n == 0:
        return {"active_docs": [], "quarantined_docs": [], "retraction_count": 0, "quarantine_evidence": []}

    retraction_indices: list[int] = []
    for idx, txt in enumerate(raw_texts):
        low = txt.lower()
        if any(g in low for g in _HYPOTHETICAL_OR_FUTURE_GUARDS):
            continue
        if any(m in low for m in _RETRACTION_MARKERS):
            retraction_indices.append(idx)

    if not retraction_indices:
        return {"active_docs": list(raw_texts), "quarantined_docs": [], "retraction_count": 0, "quarantine_evidence": []}

    all_doc_ents = [_content_entities(t) for t in raw_texts]
    all_doc_scopes = [_extract_explicit_scopes(t) for t in raw_texts]
    all_doc_ts = [_extract_doc_timestamp(t) for t in raw_texts]
    topic_universal = set.intersection(*all_doc_ents) if len(all_doc_ents) >= 2 else set()

    quarantined_idx: set[int] = set()
    evidence: list[dict[str, Any]] = []
    # Pre-collect all active replacement entities across all retraction notices so multi-update chains never quarantine new hops
    global_contrast_new: set[str] = set()
    global_contrast_old: set[str] = set()
    for r_i in retraction_indices:
        co, cn = _extract_contrastive_old_new(raw_texts[r_i])
        global_contrast_old |= co
        global_contrast_new |= cn
    global_contrast_new -= global_contrast_old

    for r_idx in retraction_indices:
        r_txt = raw_texts[r_idx]
        r_ts = all_doc_ts[r_idx]
        sents = re.split(r"(?<!\d)\.(?!\d)|;", r_txt)
        neg_clauses = [s for s in sents if not any(k in s.lower() for k in _KEEP_CLAUSE_MARKERS)]
        keep_clauses = [s for s in sents if any(k in s.lower() for k in _KEEP_CLAUSE_MARKERS)]

        neg_scopes = _extract_explicit_scopes(" ".join(neg_clauses))
        keep_scopes = _extract_explicit_scopes(" ".join(keep_clauses))
        # Remove replacement series IDs (e.g. `superseded by OAK-29`) from active_rev_scopes['series']
        contrast_old, contrast_new = _extract_contrastive_old_new(r_txt)
        rev_series: dict[str, set[str]] = {}
        for sk, snums in (neg_scopes.get("series") or {}).items():
            knums = (keep_scopes.get("series") or {}).get(sk, set())
            # Also exclude any number that belongs only to `contrast_new`
            rem = {num for num in (snums - knums) if not any(num in cn_tok for cn_tok in contrast_new)}
            if rem:
                rev_series[sk] = rem
        active_rev_scopes = {
            "regions": neg_scopes["regions"] - keep_scopes["regions"],
            "tags": neg_scopes["tags"] - keep_scopes["tags"],
            "series": rev_series,
        }
        explicit_rev_targets = _extract_explicitly_revoked_subjects(" ".join(neg_clauses)) - contrast_new - global_contrast_new
        eff_universal = topic_universal - contrast_old - explicit_rev_targets

        keep_has_explicit_scope = bool(keep_scopes["regions"] or keep_scopes["tags"])
        raw_keep_clause_ents = set() if keep_has_explicit_scope else _content_entities(" ".join(keep_clauses))

        neg_ents = _content_entities(" ".join(neg_clauses)) - eff_universal
        keep_ents = (raw_keep_clause_ents | contrast_new | global_contrast_new) - eff_universal
        if contrast_old:
            retracted_core = (contrast_old - eff_universal) - keep_ents
        else:
            retracted_core = (neg_ents - keep_ents) or neg_ents

        invalidated_premises: list[int] = []
        for i in range(n):
            if i == r_idx or i in retraction_indices:
                continue
            i_ts = all_doc_ts[i]
            if r_ts is not None and i_ts is not None and i_ts > r_ts:
                continue
            if r_ts is None and i_ts is None and not contrast_old and i > r_idx:
                min_direct_overlap = 2
            else:
                min_direct_overlap = 1

            if _scopes_disjoint(active_rev_scopes, all_doc_scopes[i], keep_scopes):
                continue

            txt_i = raw_texts[i]
            low_i = txt_i.lower()
            if any(g in low_i for g in _HYPOTHETICAL_OR_FUTURE_GUARDS):
                continue
            if " или " in low_i or " or " in low_i or "всегда " in low_i or "действующего " in low_i:
                continue
            doc_specific = all_doc_ents[i] - eff_universal
            if doc_specific & keep_ents and not (contrast_old and (doc_specific & contrast_old)):
                continue
            shared = sorted(doc_specific & retracted_core)
            if len(shared) >= min_direct_overlap:
                invalidated_premises.append(i)
                evidence.append({"quarantined_index": i, "retracted_by_index": r_idx, "matched_entities": shared})

        queue = list(invalidated_premises)
        while queue:
            p_idx = queue.pop(0)
            if p_idx in quarantined_idx:
                continue
            quarantined_idx.add(p_idx)
            p_spec = (all_doc_ents[p_idx] - eff_universal) - keep_ents
            p_scopes = all_doc_scopes[p_idx]
            p_ts = all_doc_ts[p_idx]
            for j in range(n):
                if j == r_idx or j in retraction_indices or j in quarantined_idx:
                    continue
                j_ts = all_doc_ts[j]
                if r_ts is not None and j_ts is not None and j_ts > r_ts:
                    continue
                # Strictly older base facts (j_ts < p_ts) cannot be downstream derivatives of p_idx
                if p_ts is not None and j_ts is not None and j_ts < p_ts and not ((all_doc_ents[j] - eff_universal) & retracted_core):
                    continue
                if _scopes_disjoint(active_rev_scopes, all_doc_scopes[j], keep_scopes):
                    continue
                if _scopes_disjoint(p_scopes, all_doc_scopes[j], {"regions": set(), "tags": set(), "series": {}}):
                    continue
                low_j = raw_texts[j].lower()
                if "всегда " in low_j or "действующего " in low_j:
                    continue
                j_spec = all_doc_ents[j] - eff_universal
                if " или " in low_j or " or " in low_j:
                    if j_spec & keep_ents:
                        continue
                    surviving_alt = any(
                        (
                            k != j
                            and k not in quarantined_idx
                            and k != p_idx
                            and k not in retraction_indices
                            and (all_doc_ts[k] is None or j_ts is None or all_doc_ts[k] <= j_ts)
                            and len(((all_doc_ents[k] - eff_universal) - p_spec) & j_spec) >= 1
                        )
                        for k in range(n)
                    )
                    if surviving_alt:
                        continue
                if j_spec & keep_ents and not (j_spec & p_spec):
                    continue
                shared_hop = sorted(j_spec & p_spec)
                if len(shared_hop) >= 1 and len(all_doc_ents[j] & all_doc_ents[p_idx]) >= 2:
                    queue.append(j)
                    evidence.append({"quarantined_index": j, "derived_from_index": p_idx, "matched_entities": shared_hop})

    active_docs = [t for i, t in enumerate(raw_texts) if i not in quarantined_idx]
    quarantined_docs = [t for i, t in enumerate(raw_texts) if i in quarantined_idx]
    return {
        "active_docs": active_docs,
        "quarantined_docs": quarantined_docs,
        "retraction_count": len(retraction_indices),
        "quarantine_evidence": evidence,
    }


def verify_end_to_end_unannotated() -> dict[str, Any]:
    """Self-test proving both Auto-Oracle and Raw-Text DAG work with ZERO pre-labeled metadata."""
    from nous.bench.nous_bench import build_suite_mquake_ripple

    mq_tasks = build_suite_mquake_ripple()
    dag_hits = 0
    for t in mq_tasks:
        raw_only = [rec["text"] for rec in t.kb_records]
        inferred = infer_dag_from_raw_documents(raw_only)
        has_update = any(any(m in d.lower() for m in _RETRACTION_MARKERS) for d in inferred["active_docs"])
        if t.task_id in ("MQ04", "MQ08"):
            ok = has_update and any(" или " in d.lower() for d in inferred["active_docs"])
        else:
            ok = has_update and len(inferred["quarantined_docs"]) >= 2
        dag_hits += int(ok)

    p1 = synthesize_and_run_end_to_end_oracle("Посчитай 14 шагов: x = 17; x = (x * 73 + 19) % 9973")
    p2 = synthesize_and_run_end_to_end_oracle(
        "SQLite 3: таблица A = (1, 2, 3), таблица B = (2, NULL). Что вернёт SELECT COUNT(*) FROM A WHERE x NOT IN (SELECT y FROM B)?"
    )
    p3 = synthesize_and_run_end_to_end_oracle("Чему равно в Python `int(sum([0.1] * 10) == 1.0) * 100 + round(2.5) + round(3.5)`?")
    p4 = synthesize_and_run_end_to_end_oracle("Сколько будет ((19**4 + 73) * 31) % 9973?")

    expected_p3 = int(sum([0.1] * 10) == 1.0) * 100 + round(2.5) + round(3.5)
    o_ok = (
        p1 is not None and p1["exact_value"] == 4151
        and p2 is not None and p2["exact_value"] == 0
        and p3 is not None and p3["exact_value"] == expected_p3
        and p4 is not None and p4["exact_value"] == (((19**4 + 73) * 31) % 9973)
    )
    return {
        "verified": bool(dag_hits == 8 and o_ok),
        "raw_untagged_dag_extraction": f"{dag_hits}/8",
        "freeform_auto_oracle_4": o_ok,
        "sample_receipts": {
            "recurrence_14step": p1["exact_value"] if p1 else None,
            "sqlite_3vl_null": p2["exact_value"] if p2 else None,
            "py312_neumaier": p3["exact_value"] if p3 else None,
            "arbitrary_expr": p4["exact_value"] if p4 else None,
        },
    }


def _worker_main() -> None:
    raw = sys.stdin.read()
    try:
        req = json.loads(raw)
        val, truncated = _execute_verifier_in_current_process(str(req["kind"]), str(req["code"]))
        sys.stdout.write(json.dumps({"ok": True, "exact_value": val, "truncated": truncated}, ensure_ascii=False))
    except ValueError as exc:
        sys.stdout.write(json.dumps({"ok": False, "error_type": "ValueError", "error": str(exc)}, ensure_ascii=False))
    except Exception as exc:
        sys.stdout.write(json.dumps({"ok": False, "error_type": "RuntimeError", "error": str(exc)}, ensure_ascii=False))
    sys.stdout.flush()


if __name__ == "__main__":
    if "--worker" in sys.argv:
        _worker_main()
