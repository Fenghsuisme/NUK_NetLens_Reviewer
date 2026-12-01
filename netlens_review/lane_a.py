"""Lane A：第三方執行環境（版本風險 → 相容性分析 → 升級決策）。

版本檢查本身只看「一個專案根目錄」的設定檔；真實專案常是 monorepo
（例如 web/ 是 PHP、services/notify/ 是 Python），所以這裡先找出每個子專案，
再逐一檢查，命中位置的路徑一律改成相對於整個專案根目錄。
"""
from __future__ import annotations

import os
import time
from pathlib import Path

MARKERS = {
    "php": ("composer.json",),
    "python": (".python-version", "pyproject.toml", "runtime.txt", "setup.cfg"),
    "nodejs": ("package.json", ".nvmrc", ".node-version"),
}
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", "vendor", ".netlens", ".claude", "tests", "test"}
MAX_DEPTH = 3


def discover(root: Path) -> list[tuple[Path, str]]:
    """回傳 [(子專案資料夾, 語言)]；同一資料夾可能同時是多種語言。"""
    found: list[tuple[Path, str]] = []
    root = root.resolve()
    for cur, dirs, files in os.walk(root):
        depth = len(Path(cur).relative_to(root).parts)
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")) if depth < MAX_DEPTH else []
        names = set(files)
        for lang, marks in MARKERS.items():
            if names.intersection(marks):
                found.append((Path(cur), lang))
    return found


def run(root: Path, targets: dict[str, str] | None = None, progress=None) -> dict:
    from version_check import cli as vc
    from version_check.agent import build_payload

    root = root.resolve()
    t0 = time.perf_counter()
    subprojects = discover(root)
    runtimes, agent_langs, agent_hits, agent_changes = [], [], [], {}
    db_info = None
    for i, (sub, lang) in enumerate(subprojects, 1):
        rel = str(sub.relative_to(root)).replace("\\", "/") or "."
        if progress:
            progress(i, len(subprojects), rel, lang)
        t = time.perf_counter()
        target = (targets or {}).get(lang)
        result = vc.run(str(sub), use_runtime=False, target=target, languages=(lang,))
        db_info = result["db"]
        if not result["languages"]:
            continue
        payload = build_payload(result, page=1, page_size=500)
        L = result["languages"][0]
        prefix = "" if rel == "." else rel + "/"
        for h in L["compat"]["hits"]:
            h["file"] = prefix + h["file"]
        for h in payload.get("hits", []):
            h["file"] = prefix + h["file"]
            agent_hits.append(h)
        for c in payload.get("changes", []):
            agent_changes.setdefault(c["id"], c)
        for lp in payload.get("languages", []):
            lp["subproject"] = rel
            agent_langs.append(lp)
        runtimes.append({"subproject": rel, "language": lang, "result": L,
                         "seconds": round(time.perf_counter() - t, 1)})

    for n, h in enumerate(agent_hits, 1):
        h["id"] = n
    return {
        "runtimes": runtimes,
        "db": db_info,
        "agent": {"languages": agent_langs, "hits": agent_hits, "changes": list(agent_changes.values())},
        "timing": {"total_s": round(time.perf_counter() - t0, 1)},
    }
