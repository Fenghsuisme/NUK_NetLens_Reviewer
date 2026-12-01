# -*- coding: utf-8 -*-
"""離線修復：把 4 個已驗證的修正檔套到杏安診所專案（不需 Claude、不需網路）。
修的正是報告裡 4 個確認漏洞：SQL 注入、路徑遊走、硬編碼密碼、指令注入。
用法：  python apply_fix.py
之後再跑一次 netlens_review，紅燈 4 → 0。"""
from __future__ import annotations
import os, shutil, sys
from pathlib import Path

if os.name == "nt":  # 讓 ✓ 等字元在 cp950 主控台也能輸出
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

EXPO = Path(__file__).resolve().parent
FIXED = EXPO / "auto" / "fixed"
PROJ = Path(os.environ.get("NETLENS_DEMO", Path.home() / "NetLens_demo" / "xingan-clinic"))

PATCHES = [
    ("SQL 注入 · 改用參數化查詢",      "web/src/Repository/AppointmentRepository.php"),
    ("路徑遊走 · 限制在報告資料夾內",  "web/src/Controller/ReportController.php"),
    ("硬編碼密碼 · 改讀環境變數",      "services/notify/notify/sms.py"),
    ("指令注入 · 改用參數陣列、不經 shell", "services/notify/notify/pdf.py"),
]

def main() -> int:
    if not PROJ.exists():
        print(f"找不到專案：{PROJ}\n先跑 setup_demo.bat 建立診所專案。"); return 1
    done = 0
    for title, rel in PATCHES:
        src, dst = FIXED / rel, PROJ / rel
        if not src.exists():
            print(f"  ⚠ 缺修正檔：{rel}"); continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        print(f"  ✓ {title}")
        done += 1
    print(f"\n已套用 {done}/{len(PATCHES)} 個修正。接著重新檢查：")
    print(r'  ..\product_demo\.venv\Scripts\python.exe -m netlens_review '
          f'"{PROJ}" --open   （在 reviewer 目錄執行）')
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
