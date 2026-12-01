"""python -m netlens_review <專案> [--target php=8.3,python=3.12] [--reset] [--open] [--lane a|b]

輸出（都放在 <專案>/.netlens/）：
  report.html   整合報告，可點開每一項看細節
  review.json   完整結果
  agent.json    給 AI 助理（Claude Code skill）讀的精簡版，附判斷指示
最後一行固定是 `verdict: <CLEAN|CONTINUE|STOP_NOPROGRESS|STOP_MAXROUNDS>`（只看 Lane B 的確認漏洞）。
全程在本機執行，不連網。
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
import webbrowser
from pathlib import Path

from . import __version__, lane_a, lane_b, report_html

MAX_ROUNDS = 4
LEVEL = {"red": "🔴 立即更新", "yellow": "🟡 建議更新", "green": "🟢 正常", "unknown": "⚪ 無法判斷"}
LANG_NAME = {"php": "PHP", "python": "Python", "nodejs": "Node.js"}

AGENT_INSTRUCTIONS = [
    "這是 NetLens 上線前整合檢查的結果。數字、版本、CVE 一律以這份 JSON 為準，不要用通用知識補充或猜測。",
    "Lane B（自己寫的程式）：tier=confirmed 是規則與模型都確認的漏洞（紅燈），使用者要求修復時必須逐一修好；"
    "tier=review 要逐一判斷是真漏洞還是誤報並說明理由，不能為了消除警告亂改正常程式；filtered 是模型判定的誤報，不用處理。",
    "Lane A（執行環境）：用白話說明每個子專案的燈號與原因，把 options 整理成表格（版本、支援到期日、要處理幾處），"
    "逐一判斷 hits 升級後的影響（breaks / warning / none），請使用者選升級目標。未經同意不可升級或修改設定檔。",
    "修改程式後要再執行一次同一個指令（不要加 --reset），直到 verdict 是 CLEAN；"
    "STOP_NOPROGRESS / STOP_MAXROUNDS 時停止，把剩下的項目和你的判斷交給使用者。",
    "回報時告訴使用者 report.html 的位置，並說明 NetLens 是輔助檢測，不保證沒有漏洞。",
]


def _w(msg: str = "") -> None:
    sys.stderr.write(msg + "\n")
    sys.stderr.flush()


def _parse_targets(raw: str | None) -> dict[str, str]:
    out = {}
    for part in (raw or "").split(","):
        if "=" in part:
            k, v = part.split("=", 1)
            k = k.strip().lower().replace("node", "nodejs").replace("nodejsjs", "nodejs")
            out[k] = v.strip()
    return out


def _load_state(path: Path, reset: bool) -> dict:
    if not reset and path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    return {"rounds": []}


def _verdict(history: list[int]) -> str:
    if not history or history[-1] == 0:
        return "CLEAN"
    if len(history) >= MAX_ROUNDS:
        return "STOP_MAXROUNDS"
    if len(history) >= 3 and history[-1] >= history[-2] >= history[-3]:
        return "STOP_NOPROGRESS"
    return "CONTINUE"


def _summary_lines(review: dict) -> list[str]:
    a, b = review["lane_a"], review["lane_b"]
    out = []
    bar = "─" * 66
    out.append(f"NetLens Review {__version__} · {review['project_name']} · {review['started_at'][:16].replace('T', ' ')}")
    out.append(bar)
    out.append("Lane A  第三方執行環境（NVD · CISA KEV · endoflife.date 快照 "
               f"{(a.get('db') or {}).get('date', '?')}）")
    if not a["runtimes"]:
        out.append("  （沒有偵測到 PHP / Python / Node.js 的版本設定）")
    for rt in a["runtimes"]:
        L = rt["result"]
        d, s = L["detect"], L["assessment"]
        kev = sum(1 for c in s.get("cves", []) if c.get("kev"))
        tag = f"KEV ×{kev}" if kev else ""
        out.append(f"  {rt['subproject'] + '/':<18}{LANG_NAME.get(rt['language'], rt['language'])} {d.get('version') or '?':<9}"
                   f"{LEVEL.get(s['level'], s['level'])}  {tag}")
        opts = []
        for k, o in s.get("options", {}).items():
            cost = (L["compat"].get("by_option") or {}).get(k) or {}
            mark = "★" if k == s.get("target_key") else " "
            opts.append(f"{mark}{o['version']} {o['label_zh']} {cost.get('hits', 0)} 處")
        if opts:
            out.append(" " * 20 + " │ ".join(opts))
    out.append("")
    out.append(f"Lane B  第一方原始碼  {b['files']} 個檔案 · {b['lines']:,} 行")
    out.append(f"  Semgrep 命中 {b['semgrep_hits']} → CodeBERT 判斷 {b['model_calls']} → "
               f"🔴 確認 {b['confirmed']} · 🟡 複查 {b['review']} · ⚪ 已過濾 {b['filtered_count']}")
    for f in b["findings"]:
        mark = "🔴" if f["tier"] == "confirmed" else "🟡"
        conf = f"{f['model_conf']:.3f}" if f.get("model_conf") is not None else "  —  "
        out.append(f"  {mark} {f['category_zh']:<8} {f['file']}:{f['line']}  {conf}")
    hist = review["history"]
    if len(hist) > 1:
        out.append(f"  紅燈變化：{' → '.join(map(str, hist))}")
    out.append(bar)
    t = review["timing"]
    out.append(f"耗時 {t['total_s']}s（Lane A {t['lane_a_s']}s · Lane B {t['lane_b_s']}s，Semgrep 平行 "
               f"{b['engine']['semgrep_parallel']}，模型 {b['timing']['model_s']}s）· 全程本機，未連網")
    out.append(f"報告  {review['report_path']}")
    return out


def _agent_view(review: dict) -> dict:
    a, b = review["lane_a"], review["lane_b"]
    return {
        "tool": "netlens-review", "version": __version__, "verdict": review["verdict"],
        "round": len(review["history"]), "history": review["history"],
        "report_html": review["report_path"],
        "instructions_for_agent": AGENT_INSTRUCTIONS,
        "lane_a": {"db_date": (a.get("db") or {}).get("date"), **a["agent"]},
        "lane_b": {
            "summary": {k: b[k] for k in ("files", "lines", "semgrep_hits", "confirmed", "review", "filtered_count")},
            "findings": [{k: f[k] for k in ("tier", "file", "line", "category_zh", "cwe", "model_label",
                                            "model_conf", "why_review", "snippet_start", "snippet", "fix")}
                         for f in b["findings"]],
            "resolved_since_last_round": review.get("resolved", []),
        },
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="netlens_review", description="NetLens 上線前整合檢查（版本檢查＋程式碼審查）")
    ap.add_argument("project", help="專案資料夾")
    ap.add_argument("--target", help="升級目標，例如 php=8.3,python=3.12（不指定時用預設建議）")
    ap.add_argument("--reset", action="store_true", help="新任務的第一輪：清除修復迴圈紀錄")
    ap.add_argument("--lane", choices=("a", "b", "all"), default="all", help="只跑其中一條線")
    ap.add_argument("--workers", type=int, default=6, help="Semgrep 平行數（預設 6）")
    ap.add_argument("--open", action="store_true", help="完成後用瀏覽器開啟報告")
    ap.add_argument("--json", action="store_true", help="stdout 輸出 agent.json 的內容")
    args = ap.parse_args(argv)

    root = Path(args.project).resolve()
    if not root.is_dir():
        _w(f"找不到專案資料夾：{root}")
        return 2
    out_dir = root / ".netlens"
    out_dir.mkdir(exist_ok=True)
    state_file = out_dir / "state.json"
    state = _load_state(state_file, args.reset)
    started = dt.datetime.now().astimezone()
    t0 = time.perf_counter()
    _w(f"▌NetLens Review {__version__}  {root}")

    lane_a_res = {"runtimes": [], "db": None, "agent": {"languages": [], "hits": [], "changes": []},
                  "timing": {"total_s": 0}}
    lane_b_res = {"files": 0, "lines": 0, "semgrep_hits": 0, "model_calls": 0, "confirmed": 0, "review": 0,
                  "filtered_count": 0, "findings": [], "filtered": [], "per_file": [],
                  "engine": {"semgrep_parallel": 0}, "timing": {"model_s": 0, "total_s": 0, "load_s": 0}}

    # 兩條線互不相依，同時執行：Lane A 的相容性掃描藏在 Lane B 的時間裡
    lane_a_thread, lane_a_box = None, {}
    if args.lane in ("a", "all"):
        import threading

        def _run_a():
            try:
                lane_a_box["res"] = lane_a.run(
                    root, _parse_targets(args.target),
                    progress=lambda i, n, sub, lang: _w(f"   A [{i}/{n}] {sub}/ · {LANG_NAME.get(lang, lang)} 版本與相容性"))
            except Exception as exc:  # noqa: BLE001 - 一條線失敗不拖垮另一條
                lane_a_box["err"] = exc
        _w("▌Lane A  偵測執行環境版本 → 比對本地快照 → 相容性規則")
        lane_a_thread = threading.Thread(target=_run_a, daemon=True)
        lane_a_thread.start()
    if args.lane in ("b", "all"):
        _w("▌Lane B  Semgrep 規則定位 → 函式切片 → CodeBERT 判斷（第一次載入模型約 15 秒）")
        lane_b_res = lane_b.run(root, workers=args.workers,
                                progress=lambda i, n, f, h: _w(f"   B [{i:>2}/{n}] {f}" + (f"  · 命中 {h}" if h else "")))
    if lane_a_thread:
        lane_a_thread.join()
        if "err" in lane_a_box:
            _w(f"⚠ Lane A 失敗：{lane_a_box['err']}")
        else:
            lane_a_res = lane_a_box["res"]

    red_keys = [f["key"] for f in lane_b_res["findings"] if f["tier"] == "confirmed"]
    prev = state["rounds"][-1] if state["rounds"] else None
    resolved = []
    if prev:
        old = {k: v for k, v in prev.get("red", {}).items()}
        resolved = [v for k, v in old.items() if k not in red_keys]
    state["rounds"].append({
        "at": started.isoformat(timespec="seconds"), "red_count": len(red_keys),
        "red": {f["key"]: {"file": f["file"], "line": f["line"], "category_zh": f["category_zh"]}
                for f in lane_b_res["findings"] if f["tier"] == "confirmed"},
        "lane_a": {f"{r['subproject']}:{r['language']}": r["result"]["assessment"]["level"] for r in lane_a_res["runtimes"]},
    })
    history = [r["red_count"] for r in state["rounds"]]
    verdict = _verdict(history) if args.lane != "a" else "CLEAN"

    report_path = out_dir / "report.html"
    review = {
        "tool": "netlens-review", "version": __version__,
        "project": str(root), "project_name": root.name,
        "started_at": started.isoformat(timespec="seconds"),
        "verdict": verdict, "history": history, "resolved": resolved,
        "rounds": state["rounds"],
        "lane_a": lane_a_res, "lane_b": lane_b_res,
        "report_path": str(report_path),
        "timing": {"lane_a_s": lane_a_res["timing"]["total_s"], "lane_b_s": lane_b_res["timing"]["total_s"],
                   "total_s": round(time.perf_counter() - t0, 1)},
    }
    state_file.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    (out_dir / "review.json").write_text(json.dumps(review, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    agent = _agent_view(review)
    (out_dir / "agent.json").write_text(json.dumps(agent, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    report_path.write_text(report_html.render(review), encoding="utf-8")

    if args.json:
        print(json.dumps(agent, ensure_ascii=False, indent=1, default=str))
    else:
        print("\n".join(_summary_lines(review)))
        print(f"給 AI 助理：{out_dir / 'agent.json'}")
    if args.open:
        webbrowser.open(report_path.as_uri())
    print(f"verdict: {verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
