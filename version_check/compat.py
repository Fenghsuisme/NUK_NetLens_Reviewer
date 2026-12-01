# -*- coding: utf-8 -*-
"""
compat.py — 相容性檢查：依版本區間挑出規則，執行 Semgrep，取得命中位置與所在函式

只跑「目前版本線 < introduced_in ≤ 建議版本線」的變更項目規則。
規則放在 rules/compat/<lang>/<rule_id>.yml，metadata.change_id 對應 changes/<lang>.json 的 id。

Semgrep 只負責選點；少數 Semgrep 表達不了的條件（例如「屬性是否已在類別中宣告」）
由規則 metadata.postfilter 指定的 Python 函式再過濾一次。
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from . import COMPAT_RULES_DIR, REVIEWER_DIR
from . import versions as V
from .detect import SKIP_DIRS

# 給 extract_enclosing_function 用的語言名稱
EXTRACT_LANG = {"php": "php", "nodejs": "javascript", "python": "python"}
MAX_SNIPPET_LINES = 80


class SemgrepError(RuntimeError):
    pass


# ══════════════════════════════════════════════════
#  Semgrep 指令偵測
# ══════════════════════════════════════════════════
_SEMGREP = None


def find_semgrep():
    """
    依序嘗試：環境變數 NETLENS_SEMGREP → PATH 上的 semgrep → python -m semgrep
              → product_demo/.venv 內的 semgrep → WSL 備援（product_demo/semgrep_wsl.py）
    Windows 上資安軟體可能封鎖 semgrep.exe（WinError 4551），所以要多個備援。
    """
    global _SEMGREP
    if _SEMGREP is not None:
        return _SEMGREP
    cands = []
    env = os.environ.get("NETLENS_SEMGREP")
    if env:
        cands.append(env.split())
    if shutil.which("semgrep"):
        cands.append(["semgrep"])
    cands.append([sys.executable, "-m", "semgrep"])
    for rel in (("product_demo", ".venv", "Scripts", "semgrep.exe"), ("product_demo", ".venv", "bin", "semgrep")):
        p = os.path.join(REVIEWER_DIR, *rel)
        if os.path.exists(p):
            cands.append([p])
    wsl = os.path.join(REVIEWER_DIR, "product_demo", "semgrep_wsl.py")
    if os.path.exists(wsl) and shutil.which("wsl"):
        cands.append([sys.executable, wsl])
    for c in cands:
        try:
            r = subprocess.run(c + ["--version"], capture_output=True, timeout=120)
            if r.returncode == 0 and re.search(rb"\d+\.\d+", r.stdout or b""):
                _SEMGREP = c
                return c
        except (OSError, subprocess.SubprocessError):
            continue
    raise SemgrepError("找不到可用的 semgrep。請 pip install semgrep，或設定環境變數 NETLENS_SEMGREP。")


def run_semgrep(rule_files, target, timeout=600):
    """一次呼叫跑多份規則，回傳 Semgrep JSON。執行失敗拋出 SemgrepError（不當成「沒有命中」）。"""
    cmd = list(find_semgrep())
    for r in rule_files:
        cmd += ["--config", r]
    for d in sorted(SKIP_DIRS):
        cmd += ["--exclude", d]
    fd, out = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    try:
        env = dict(os.environ, PYTHONUTF8="1")
        base = ["--json", "--quiet", "--no-git-ignore", "--metrics=off", "--output", out, target]
        # Semgrep 預設的 .semgrepignore 會靜默略過 tests/、test/ 等目錄（實測掃目錄時 0 個檔案），
        # 使用者程式碼放在這些目錄時會漏掃；需要排除的目錄已用 --exclude 指定。
        p = subprocess.run(cmd + ["--x-ignore-semgrepignore-files"] + base,
                           capture_output=True, timeout=timeout, env=env)
        if p.returncode == 2 and b"no such option" in (p.stderr or b"").lower():
            p = subprocess.run(cmd + base, capture_output=True, timeout=timeout, env=env)
        try:
            with open(out, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            err = (p.stderr or b"").decode("utf-8", "ignore")[-400:]
            raise SemgrepError(f"Semgrep 沒有產生輸出（returncode={p.returncode}）：{err}")
        return data
    finally:
        try:
            os.unlink(out)
        except OSError:
            pass


# ══════════════════════════════════════════════════
#  後過濾（Semgrep 表達不了的條件）
# ══════════════════════════════════════════════════
def _class_blocks(text):
    """回傳 [(class_decl_start, body_start, body_end)]，大括號計數（忽略字串內容的誤差可接受）。"""
    out = []
    for m in re.finditer(r"\bclass\s+\w+[^{;]*\{", text):
        depth, i = 0, m.end() - 1
        while i < len(text):
            ch = text[i]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        out.append((m.start(), m.end(), i))
    return out


def pf_php_undeclared_property(text, line, mvars):
    """True = 保留。所在類別已宣告該屬性、或有 #[AllowDynamicProperties] 時捨棄。"""
    lines = text.split("\n")
    prop = (mvars.get("$PROP") or "").lstrip("$")
    if not prop and 0 < line <= len(lines):
        # 未登入的 Semgrep 不輸出 metavars，改從命中行取屬性名稱
        m = re.search(r"\$this\s*->\s*(\w+)\s*=", lines[line - 1])
        prop = m.group(1) if m else ""
    if not prop:
        return True
    off = sum(len(l) + 1 for l in lines[:line - 1])
    if 0 < line <= len(lines):  # 以 $this 的位置為準（單行類別時行首在類別本體之外）
        off += max(0, lines[line - 1].find("$this"))
    blocks = [b for b in _class_blocks(text) if b[1] <= off <= b[2]]
    if not blocks:
        return True
    start, body_s, body_e = max(blocks, key=lambda b: b[0])  # 最內層
    before = text[max(0, start - 300):start]
    if re.search(r"#\[\s*\\?AllowDynamicProperties\b", before.split("}")[-1]):
        return False
    body = text[body_s:body_e]
    decl = re.compile(r"\b(?:public|protected|private|var|readonly|static)\b[^;={}()]*?\$" + re.escape(prop) + r"\b")
    return not decl.search(body)


POSTFILTERS = {"php-undeclared-property": pf_php_undeclared_property}
# 通過後過濾的命中位置附上這句說明（片段只含所在函式，判斷者看不到類別宣告）
POSTFILTER_NOTES = {"php-undeclared-property":
                    "NetLens 已確認：此屬性沒有在所在類別中宣告，類別也沒有 #[\\AllowDynamicProperties]。"}


# ══════════════════════════════════════════════════
#  主流程
# ══════════════════════════════════════════════════
def applicable_changes(changes, current_version, target_version, language):
    """目前版本線 < introduced_in ≤ 建議版本線 的變更項目。"""
    if not current_version or not target_version:
        return []
    cur = V.cycle_of(current_version, language)
    tgt = V.cycle_of(target_version, language)
    return [c for c in changes
            if V.cmp(cur, c["introduced_in"]) < 0 <= V.cmp(tgt, c["introduced_in"])]


def rule_path(language, rule_id):
    return os.path.join(COMPAT_RULES_DIR, language, f"{rule_id}.yml")


def scan(project, language, changes, extract=True):
    """
    對專案跑 changes 中 detectable 項目的規則。
    回傳 (hits, manual, errors)
      hits:   [{change_id, rule_id, file, line, end_line, code, snippet, snippet_start, snippet_end}]
      manual: 不可偵測（需人工確認）的變更項目
    """
    detectable = [c for c in changes if c.get("detectable") and c.get("rule_id")]
    manual = [c for c in changes if not c.get("detectable")]
    rule_files, missing = [], []
    for c in detectable:
        p = rule_path(language, c["rule_id"])
        (rule_files if os.path.exists(p) else missing).append(p if os.path.exists(p) else c["rule_id"])
    errors = [f"缺少規則檔：{m}" for m in missing]
    if not rule_files:
        return [], manual, errors

    data = run_semgrep(rule_files, project)
    for e in data.get("errors", []):
        if e.get("level") == "error" or e.get("type") in ("Rule parse error", "InvalidRuleSchemaError"):
            errors.append(f"Semgrep：{e.get('type')} {str(e.get('message'))[:200]}")

    by_rule = {c["rule_id"]: c for c in detectable}
    cache = {}
    hits, seen = [], set()
    for r in data.get("results", []):
        rid = r["check_id"].rsplit(".", 1)[-1]
        meta = r.get("extra", {}).get("metadata", {})
        change = by_rule.get(rid) or next((c for c in detectable if c["id"] == meta.get("change_id")), None)
        if not change:
            continue
        path = r["path"]
        line = r["start"]["line"]
        key = (path, line, change["id"])
        if key in seen:
            continue
        if path not in cache:
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    cache[path] = f.read()
            except OSError:
                cache[path] = ""
        text = cache[path]
        pf = POSTFILTERS.get(meta.get("postfilter"))
        if pf:
            mvars = {k: v.get("abstract_content", "") for k, v in r.get("extra", {}).get("metavars", {}).items()}
            if not pf(text, line, mvars):
                continue
        seen.add(key)
        lines = text.split("\n")
        hit = {
            "change_id": change["id"], "rule_id": rid,
            "file": os.path.relpath(path, project).replace("\\", "/"),
            "line": line, "end_line": r["end"]["line"],
            "code": lines[line - 1].strip() if 0 < line <= len(lines) else "",
        }
        if pf and meta.get("postfilter") in POSTFILTER_NOTES:
            hit["verified_note"] = POSTFILTER_NOTES[meta["postfilter"]]
        if extract:
            hit.update(_snippet(text, line, language))
        hits.append(hit)
    hits.sort(key=lambda h: (h["file"], h["line"]))
    return hits, manual, errors


_CONTROL = r"(if|else|elseif|for|foreach|while|do|switch|try|catch|finally|return)"
_FUNC_START = re.compile(
    r"\bfunction\b"                                             # PHP / JS function
    r"|=>\s*\{?\s*$"                                            # JS arrow function
    r"|^\s*(?:(?:public|private|protected|static|async|get|set)\s+)*"
    r"(?!" + _CONTROL + r"\b)[A-Za-z_$][\w$]*\s*\([^;]*\)\s*\{?\s*$"  # JS 類別方法
)


def _brace_function(lines, hit_idx):
    """
    大括號語言（PHP / JS）：往上找包住命中行的函式，支援 `{` 在下一行（PSR-12）。
    transport_layer.extract_enclosing_function 要求 `{` 與 function 同一行，
    且會把 `if (...) {` 當成函式起點；PSR-12 風格的 PHP 因此常退回「命中行 ±8 行」。
    """
    for i in range(hit_idx, -1, -1):
        if not _FUNC_START.search(lines[i]):
            continue
        j = next((k for k in range(i, min(len(lines), i + 4)) if "{" in lines[k]), None)
        if j is None:
            continue
        depth, started, end = 0, False, None
        for k in range(j, len(lines)):
            depth += lines[k].count("{") - lines[k].count("}")
            started = started or "{" in lines[k]
            if started and depth <= 0:
                end = k
                break
        if end is not None and end >= hit_idx:
            return i, end
    return None


def _snippet(text, line, language):
    try:
        from transport_layer import extract_enclosing_function
        lang = EXTRACT_LANG[language]
        found = _brace_function(text.split("\n"), line - 1) if lang != "python" else None
        if found:
            s, e = found[0] + 1, found[1] + 1
            snip = "\n".join(text.split("\n")[s - 1:e])
        else:  # Python（依縮排）或找不到時，沿用既有的抽取函式
            snip, s, e = extract_enclosing_function(text, line, lang, with_imports=False)
    except Exception:
        lines = text.split("\n")
        s, e = max(1, line - 8), min(len(lines), line + 8)
        snip = "\n".join(lines[s - 1:e])
    sl = snip.split("\n")
    if len(sl) > MAX_SNIPPET_LINES:  # 太長的函式只取命中行前後
        off = line - s
        lo = max(0, off - MAX_SNIPPET_LINES // 2)
        sl = sl[lo:lo + MAX_SNIPPET_LINES]
        s = s + lo
        e = s + len(sl) - 1
    return {"snippet": "\n".join(sl), "snippet_start": s, "snippet_end": e}
