"""Lane B：第一方原始碼審查（Semgrep 規則定位 → 函式切片 → CodeBERT → 決策融合）。

和 product_demo/local_scanner 用同一個掃描器與模型，差別在：
  * Semgrep 以多執行緒平行執行（每個檔案啟動一次 Semgrep 的固定成本約 4 秒，
    平行後整個專案的時間大約只剩最慢的幾個檔案）；CodeBERT 推論仍一次一個。
  * 保留模型的完整機率分布、輸入 token 數，報告可以展開看「模型為什麼這樣判斷」。
"""
from __future__ import annotations

import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REVIEWER_DIR = Path(__file__).resolve().parent.parent
PRODUCT_DIR = REVIEWER_DIR / "product_demo"

EXTS = {".py": "python", ".php": "php", ".js": "javascript", ".jsx": "javascript", ".java": "java"}
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "vendor", ".netlens", ".claude"}
MAX_FILES = 300
LOW_TRUST = {"csrf", "idor", "broken_access_control", "data_exfiltration", "ssrf"}


def collect(root: Path, only: list[str] | None = None) -> list[Path]:
    targets = [Path(p).resolve() for p in only] if only else [root]
    found: list[Path] = []
    for t in targets:
        if t.is_file() and t.suffix.lower() in EXTS:
            found.append(t)
            continue
        for cur, dirs, files in os.walk(t):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
            found += [Path(cur) / f for f in sorted(files) if Path(f).suffix.lower() in EXTS]
    return sorted(set(found))[:MAX_FILES]


class _Probe:
    """包住 Scanner.classify：序列化推論，並記下完整機率分布與 token 數。"""

    def __init__(self, scanner):
        self.scanner = scanner
        self.lock = threading.Lock()
        self.detail: dict[str, dict] = {}
        self.model_seconds = 0.0
        self.calls = 0
        self._orig = scanner.classify
        scanner.classify = self.classify

    def classify(self, snippet, language=None):
        with self.lock:
            t = time.perf_counter()
            label, name, conf = self._orig(snippet, language)
            try:
                import scan
                enc = self.scanner.tok(snippet[:2000], max_length=512, truncation=True)
                tokens = len(enc["input_ids"])
                probs = None
                if getattr(self.scanner, "backend", "") == "openvino":
                    full = self.scanner.tok(snippet[:2000], max_length=512, padding="max_length",
                                            truncation=True, return_tensors="np")
                    p = self.scanner.model.predict_proba(full)[0]
                    order = p.argsort()[::-1][:3]
                    probs = [{"label": scan.LABEL_NAMES.get(int(i), str(i)), "p": round(float(p[i]), 4)}
                             for i in order]
                self.detail[snippet] = {"tokens": tokens, "truncated": tokens >= 512, "top3": probs}
            except Exception:  # noqa: BLE001 - 細節只是附加資訊
                pass
            self.model_seconds += time.perf_counter() - t
            self.calls += 1
            return label, name, conf


def _load_scanner():
    if str(PRODUCT_DIR) not in sys.path:
        sys.path.insert(0, str(PRODUCT_DIR))
    import local_scanner  # 匯入時會切換到 reviewer/，並在需要時改用 WSL 的 Semgrep
    t = time.perf_counter()
    scanner = local_scanner.get_scanner()
    return scanner, time.perf_counter() - t


def _plain(category: str) -> tuple[str, str]:
    import local_scanner
    return local_scanner._plain(category)


def _key(rec: dict) -> str:
    return f"{rec['file']}|{rec.get('engine_category') or rec.get('category')}|{rec.get('snippet_start')}"


def run(root: Path, only: list[str] | None = None, workers: int = 6, progress=None) -> dict:
    root = root.resolve()
    files = collect(root, only)
    t0 = time.perf_counter()
    scanner, load_s = _load_scanner()
    probe = _Probe(scanner)

    def one(path: Path):
        rel = str(path.relative_to(root)).replace("\\", "/")
        code = path.read_text(encoding="utf-8", errors="replace")
        t = time.perf_counter()
        # 單一檔案可能因 Semgrep（WSL）偶發 returncode=1 而失敗：先重試幾次，
        # 真的不行就回空結果跳過這個檔案，不讓它拖垮整個掃描。
        last = None
        for attempt in range(3):
            try:
                res = scanner.scan_code(code, EXTS[path.suffix.lower()], rel)
                return rel, code, res, time.perf_counter() - t
            except Exception as exc:  # noqa: BLE001
                last = exc
                time.sleep(0.8 * (attempt + 1))
        sys.stderr.write(f"   B ⚠ 跳過 {rel}（掃描重試 3 次仍失敗：{type(last).__name__}）\n")
        sys.stderr.flush()
        empty = {"confirmed": [], "disputed": [], "filtered": [], "engine_only": []}
        return rel, code, empty, time.perf_counter() - t

    results = []
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futures = [pool.submit(one, f) for f in files]
        for i, fut in enumerate(as_completed(futures), 1):
            rel, code, res, sec = fut.result()
            results.append((rel, code, res, sec))
            if progress:
                hits = len(res["confirmed"]) + len(res["disputed"]) + len(res["filtered"]) + len(res["engine_only"])
                progress(i, len(files), rel, hits)
    probe.scanner.classify = probe._orig
    results.sort(key=lambda x: x[0])

    findings, filtered, per_file = [], [], []
    seen: set[str] = set()
    semgrep_hits = 0

    def display_snippet(code_text: str, rec: dict) -> str:
        """報告顯示用：直接取函式本體（snippet_start..snippet_end），行號與檔案一致。
        掃描器存的 snippet 會把開頭 import 接在前面（給模型用），直接拿來顯示會與行號錯位。"""
        s, e = rec.get("snippet_start"), rec.get("snippet_end")
        if s and e:
            return "\n".join(code_text.split("\n")[s - 1:e])
        return rec.get("snippet", "")

    for rel, code, res, sec in results:
        lines = code.count("\n") + 1
        rows = [(r, "confirmed") for r in res["confirmed"]] + [(r, "disputed") for r in res["disputed"]]
        semgrep_hits += len(res["confirmed"]) + len(res["disputed"]) + len(res["filtered"]) + len(res["engine_only"])
        for r, verdict in rows:
            k = _key(r)
            if k in seen:  # 同一個函式被兩條規則標到同一類 → 合併為一筆
                for f in findings:
                    if f["key"] == k:
                        f["rules"].append(r.get("engine_rule", "").split(".")[-1])
                        f["lines"].append(r["line"])
                continue
            seen.add(k)
            cat = r.get("engine_category") or ""
            critical = verdict == "confirmed" and cat not in LOW_TRUST
            impact, fix = _plain(cat)
            findings.append({
                "key": k, "tier": "confirmed" if critical else "review",
                "file": rel, "line": r["line"], "lines": [r["line"]],
                "category": cat, "category_zh": r.get("engine_category_zh") or cat,
                "cwe": r.get("engine_cwe"), "rules": [r.get("engine_rule", "").split(".")[-1]],
                "model_label": r.get("model_name"), "model_conf": r.get("model_conf"),
                "why_review": None if critical else (
                    "屬於需要跨檔案上下文的低信任類別" if verdict == "confirmed"
                    else f"規則判為「{r.get('engine_category_zh')}」，模型判為「{r.get('model_name')}」，兩者不一致"),
                "snippet": display_snippet(code, r), "snippet_start": r.get("snippet_start"),
                "snippet_end": r.get("snippet_end"), "model_input": probe.detail.get(r.get("snippet", ""), {}),
                "impact": impact, "fix": fix,
            })
        for r in res["filtered"]:
            filtered.append({
                "file": rel, "line": r["line"], "category_zh": r.get("engine_category_zh"),
                "rule": r.get("engine_rule", "").split(".")[-1], "model_label": r.get("model_name"),
                "model_conf": r.get("model_conf"), "reason": r.get("filter_reason") or "模型判定為正常程式碼",
                "snippet": display_snippet(code, r), "snippet_start": r.get("snippet_start"),
                "model_input": probe.detail.get(r.get("snippet", ""), {}),
            })
        for r in res["engine_only"]:
            findings.append({
                "key": f"{rel}|{r.get('category')}|{r.get('line')}", "tier": "rule_only", "file": rel,
                "line": r.get("line", 0), "lines": [r.get("line", 0)], "category": r.get("category"),
                "category_zh": r.get("category_zh") or r.get("category"), "cwe": r.get("cwe"),
                "rules": [r.get("rule_id", "rule")], "model_label": None, "model_conf": None,
                "why_review": "記憶體安全類別，只用規則偵測，不送模型", "snippet": "", "snippet_start": None,
                "snippet_end": None, "model_input": {}, "impact": r.get("message", ""), "fix": "",
            })
        per_file.append({"file": rel, "lines": lines, "seconds": round(sec, 2),
                         "confirmed": len(res["confirmed"]), "disputed": len(res["disputed"]),
                         "filtered": len(res["filtered"])})

    order = {"confirmed": 0, "review": 1, "rule_only": 2}
    findings.sort(key=lambda f: (order[f["tier"]], f["file"], f["line"]))
    return {
        "files": len(files), "lines": sum(p["lines"] for p in per_file),
        "semgrep_hits": semgrep_hits, "model_calls": probe.calls,
        "confirmed": sum(f["tier"] == "confirmed" for f in findings),
        "review": sum(f["tier"] != "confirmed" for f in findings),
        "filtered_count": len(filtered),
        "findings": findings, "filtered": filtered, "per_file": per_file,
        "engine": {"rules": "NetLens 自訂規則（本機）", "model": "CodeBERT 17 類（OpenVINO INT8）",
                   "device": getattr(getattr(scanner, "model", None), "device", "CPU"),
                   "semgrep_parallel": workers},
        "timing": {"load_s": round(load_s, 1), "model_s": round(probe.model_seconds, 1),
                   "total_s": round(time.perf_counter() - t0, 1)},
    }
