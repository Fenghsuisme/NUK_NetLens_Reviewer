"""NetLens 命令列檢查：給 Claude Code 等 AI 開發工具的「寫 → 掃 → 修 → 再掃」迴圈使用。

    python netlens_check.py --reset app.py templates/        # 新任務的第一輪
    python netlens_check.py app.py templates/                # 之後每一輪
    python netlens_check.py --json src/                      # 機器可讀輸出

最後一行一定是 `verdict: <結果>`：
    CLEAN            沒有紅燈，可以交付
    CONTINUE         還有紅燈，修完再跑一次
    STOP_NOPROGRESS  紅燈數沒有減少，停止並交給使用者判斷
    STOP_MAXROUNDS   已經跑滿 4 輪，停止並交給使用者判斷
完全在本機執行（Semgrep 規則 + CodeBERT/OpenVINO），程式碼不會離開這台電腦。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

MAX_ROUNDS = 4
MAX_FILES = 200
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", ".next", "vendor"}
EXTS = {".py", ".js", ".jsx", ".php", ".java"}


def collect(paths: list[str]) -> list[Path]:
    found: list[Path] = []
    for raw in paths:
        p = Path(raw).resolve()
        if p.is_file() and p.suffix.lower() in EXTS:
            found.append(p)
        elif p.is_dir():
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
                found += [Path(root) / f for f in files if Path(f).suffix.lower() in EXTS]
    unique = sorted(set(found))
    return unique[:MAX_FILES]


def main() -> int:
    ap = argparse.ArgumentParser(description="NetLens 本機資安檢查（寫→掃→修→再掃）")
    ap.add_argument("paths", nargs="+", help="要檢查的檔案或資料夾")
    ap.add_argument("--reset", action="store_true", help="新任務的第一輪：重設迴圈紀錄")
    ap.add_argument("--json", action="store_true", help="輸出 JSON")
    ap.add_argument("--state", default=".netlens_loop.json", help="迴圈紀錄檔（預設放在目前資料夾）")
    args = ap.parse_args()

    cwd = Path.cwd()
    state_file = (cwd / args.state).resolve()
    files = collect(args.paths)
    if not files:
        print("找不到可檢查的程式檔（支援 .py .js .jsx .php .java）")
        print("verdict: CLEAN")
        return 0
    payload = []
    for f in files:
        try:
            name = str(f.relative_to(cwd)).replace("\\", "/")
        except ValueError:
            name = f.name
        payload.append({"name": name, "content": f.read_text(encoding="utf-8", errors="replace")})

    print(f"NetLens 檢查中：{len(payload)} 個檔案（本機執行，第一次載入模型約 15 秒）…", file=sys.stderr, flush=True)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import local_scanner  # 匯入時會切換工作目錄，所以檔案要先讀完
    started = time.time()
    findings, per_file = local_scanner.scan_files(payload)
    elapsed = time.time() - started

    sources = {item["name"]: item["content"].splitlines() for item in payload}
    red = [f for f in findings if f["severity"] == "critical"]
    yellow = [f for f in findings if f["severity"] != "critical"]
    filtered = sum(x["filtered"] for x in per_file)

    state = {"rounds": [], "files": []}
    if not args.reset and state_file.exists():
        try:
            state = json.loads(state_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    state["rounds"].append(len(red))
    rounds = state["rounds"]
    if not red:
        verdict = "CLEAN"
    elif len(rounds) >= MAX_ROUNDS:
        verdict = "STOP_MAXROUNDS"
    elif len(rounds) >= 3 and rounds[-1] >= rounds[-2] >= rounds[-3]:
        verdict = "STOP_NOPROGRESS"
    else:
        verdict = "CONTINUE"
    try:
        state_file.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass

    if args.json:
        print(json.dumps({"verdict": verdict, "round": len(rounds), "history": rounds, "red": red,
                          "yellow": yellow, "filtered": filtered, "files": len(payload),
                          "seconds": round(elapsed, 1)}, ensure_ascii=False, indent=2))
        print(f"verdict: {verdict}")
        return 0

    print(f"\n━━ NetLens 資安檢查（第 {len(rounds)} 輪，{len(payload)} 個檔案，{elapsed:.1f} 秒）━━")
    print(f"🔴 紅燈 {len(red)}　🟡 黃燈 {len(yellow)}　⚪ AI 判定為誤報而過濾 {filtered}")
    if len(rounds) > 1:
        print("紅燈變化：" + " → ".join(str(n) for n in rounds))
    for group, mark in ((red, "🔴"), (yellow, "🟡")):
        for f in group:
            print(f"\n{mark} {f['file']}:{f['line']}  {f['title']}（{f['category']}）")
            print(f"   會發生什麼事：{f['impact']}")
            print(f"   怎麼修：{f['fix']}")
            source = sources.get(f["file"], [])
            if 0 < int(f.get("line") or 0) <= len(source):
                print(f"   程式：{source[int(f['line']) - 1].strip()[:160]}")
    print()
    if verdict == "CLEAN":
        print("✅ 沒有紅燈，可以交付。黃燈請逐一判斷，不要為了消除警告而亂改正常的程式。")
    elif verdict == "CONTINUE":
        print("➡ 請修正所有紅燈，然後再執行一次（不要加 --reset）。")
    else:
        print("⏹ 修正沒有讓紅燈減少（或已達 4 輪）。請停止修改，把剩下的項目與你的判斷（真漏洞或疑似誤報）交給使用者。")
    print(f"verdict: {verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
