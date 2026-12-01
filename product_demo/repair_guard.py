"""AI 修復的「還能不能跑」檢查（目前針對 Python）。

本機 7B 模型修漏洞時常順手重構沒有漏洞的函式，結果漏洞修好了、程式卻跑不起來
（例如新增的函式用了沒 import 的模組，或拿掉了 row_factory）。這裡做三件事：

1. find_problems：語法錯誤、未定義名稱、跨檔 import 不存在、沒有漏洞的函式被改動或刪除。
2. merge_minimal：補修仍失敗時的保底——以原檔為底，只換上「有漏洞」的函式／設定行與新增的 import。
"""
from __future__ import annotations

import ast
import builtins
from pathlib import PurePosixPath

_BUILTINS = set(dir(builtins)) | {"__file__", "__name__", "__doc__", "__spec__", "__package__", "__builtins__"}


def _py(files: list[dict]) -> dict[str, str]:
    return {f["name"]: f.get("content") or "" for f in files if str(f.get("name", "")).lower().endswith(".py")}


def _parse(code: str):
    try:
        return ast.parse(code)
    except SyntaxError:
        return None


def _top_defs(tree: ast.Module) -> dict[str, ast.AST]:
    return {n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def _top_names(tree: ast.Module) -> set[str]:
    names = set(_top_defs(tree))
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in targets:
                names |= {n.id for n in ast.walk(t) if isinstance(n, ast.Name)}
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            names |= {(a.asname or a.name).split(".")[0] for a in node.names}
    return names


def _undefined(tree: ast.Module) -> set[str]:
    bound, loaded = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            (loaded if isinstance(node.ctx, ast.Load) else bound).add(node.id)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound.add(node.name)
        elif isinstance(node, ast.arg):
            bound.add(node.arg)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names:
                if a.name == "*":
                    return set()  # 無法判斷，不檢查
                bound.add((a.asname or a.name).split(".")[0])
        elif isinstance(node, ast.ExceptHandler) and node.name:
            bound.add(node.name)
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            bound |= set(node.names)
    return loaded - bound - _BUILTINS


def _span(node: ast.AST) -> tuple[int, int]:
    start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
    return start, node.end_lineno


def _defs_with_findings(tree: ast.Module, lines: set[int]) -> set[str]:
    return {name for name, node in _top_defs(tree).items()
            if any(_span(node)[0] <= ln <= _span(node)[1] for ln in lines)}


def _finding_lines(findings: list[dict], name: str) -> set[int]:
    out = set()
    for f in findings:
        if f.get("file") == name:
            try:
                out.add(int(f.get("line") or 0))
            except (TypeError, ValueError):
                pass
    return out


def _module_of(name: str) -> str:
    return PurePosixPath(name).stem


def find_problems(original: list[dict], repaired: list[dict], findings: list[dict]) -> list[str]:
    before, after = _py(original), _py(repaired)
    trees = {n: _parse(c) for n, c in after.items()}
    modules = {_module_of(n): t for n, t in trees.items() if t is not None}
    problems = []
    for name, tree in trees.items():
        if tree is None:
            problems.append(f"{name} 有語法錯誤，程式無法執行")
            continue
        old = _parse(before.get(name, ""))
        new_undef = _undefined(tree) - (_undefined(old) if old else set())
        if new_undef:
            problems.append(f"{name} 使用了沒有定義或沒有 import 的名稱：{', '.join(sorted(new_undef))}（程式會直接出錯）")
        for node in tree.body:
            if isinstance(node, ast.ImportFrom) and node.module in modules and node.level == 0:
                missing = [a.name for a in node.names if a.name != "*" and a.name not in _top_names(modules[node.module])]
                if missing:
                    problems.append(f"{name} 從 {node.module} 匯入了不存在的名稱：{', '.join(missing)}")
        if old is None:
            continue
        touched = _defs_with_findings(old, _finding_lines(findings, name))
        old_defs, new_defs = _top_defs(old), _top_defs(tree)
        removed = sorted(set(old_defs) - set(new_defs))
        if removed:
            problems.append(f"{name} 刪除了原本的函式：{', '.join(removed)}，必須保留")
        changed = sorted(n for n in old_defs if n in new_defs and n not in touched
                         and ast.dump(old_defs[n]) != ast.dump(new_defs[n]))
        if changed:
            problems.append(f"{name} 修改了沒有漏洞的函式：{', '.join(changed)}。這些函式必須和原本一字不差，只能修改有漏洞的那幾行")
    return problems


def merge_minimal(original: list[dict], repaired: list[dict], findings: list[dict]) -> list[dict]:
    """以原檔為底，只換上有漏洞的頂層函式／設定行，並補上修復版新增的 import。"""
    by_name = {f["name"]: f for f in repaired}
    out = []
    for item in original:
        name = item["name"]
        fixed = by_name.get(name)
        old_code = item.get("content") or ""
        if fixed is None or not name.lower().endswith(".py"):
            out.append(dict(fixed or item))
            continue
        old, new = _parse(old_code), _parse(fixed.get("content") or "")
        if old is None or new is None:
            out.append(dict(fixed))
            continue
        new_lines = (fixed.get("content") or "").split("\n")
        lines = old_code.split("\n")
        hit = _finding_lines(findings, name)
        new_defs = _top_defs(new)
        new_assigns = {}
        for node in new.body:
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                for t in targets:
                    if isinstance(t, ast.Name):
                        new_assigns[t.id] = node
        replacements = []  # (start, end, new_text_lines)
        for node in old.body:
            start, end = _span(node) if hasattr(node, "end_lineno") else (node.lineno, node.lineno)
            if not any(start <= ln <= end for ln in hit):
                continue
            repl = None
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name in new_defs:
                repl = new_defs[node.name]
            elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                key = next((t.id for t in targets if isinstance(t, ast.Name)), None)
                repl = new_assigns.get(key)
            if repl is not None:
                s, e = _span(repl)
                replacements.append((start, end, new_lines[s - 1:e]))
        for start, end, text in sorted(replacements, reverse=True):
            lines[start - 1:end] = text
        merged_tree = _parse("\n".join(lines))
        missing = _undefined(merged_tree) if merged_tree is not None else set()
        extra = []
        for n in new.body:  # 只補合併後真的缺少的名稱，不把修復版其他 import 帶進來
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                keep = [a for a in n.names if (a.asname or a.name).split(".")[0] in missing]
                if keep:
                    n2 = ast.ImportFrom(n.module, keep, n.level) if isinstance(n, ast.ImportFrom) else ast.Import(keep)
                    extra.append(ast.unparse(n2))
                    missing -= {(a.asname or a.name).split(".")[0] for a in keep}
        if extra:
            at = 0
            if old.body and isinstance(old.body[0], ast.Expr) and isinstance(getattr(old.body[0], "value", None), ast.Constant):
                at = old.body[0].end_lineno  # 放在模組說明文字之後
            lines[at:at] = [x for x in extra if x]
        out.append({**fixed, "content": "\n".join(lines)})
    known = {f["name"] for f in out}
    out += [dict(f) for f in repaired if f["name"] not in known]
    return out


_STDLIB = set(getattr(__import__("sys"), "stdlib_module_names", ())) or {
    "os", "sys", "re", "json", "html", "sqlite3", "subprocess", "hashlib", "hmac", "secrets", "pathlib", "shlex", "urllib"}


def _add_stdlib_imports(code: str) -> str:
    tree = _parse(code)
    if tree is None:
        return code
    missing = sorted(n for n in _undefined(tree) if n in _STDLIB)
    if not missing:
        return code
    at = 0
    for node in tree.body:  # 放在模組說明文字與 from __future__ 之後
        if (isinstance(node, ast.Expr) and isinstance(getattr(node, "value", None), ast.Constant) and at == 0
                and node is tree.body[0]) or (isinstance(node, ast.ImportFrom) and node.module == "__future__"):
            at = node.end_lineno
        else:
            break
    lines = code.split("\n")
    lines[at:at] = [f"import {m}" for m in missing]
    return "\n".join(lines)


def autofix_imports(files: list[dict]) -> list[dict]:
    """AI 常用了 os／sqlite3 等標準模組卻忘了 import：直接補上。"""
    return [{**f, "content": _add_stdlib_imports(f.get("content") or "")}
            if str(f.get("name", "")).lower().endswith(".py") else f for f in files]
