# -*- coding: utf-8 -*-
"""杏安診所 · 攤位導引 demo。一支腳本跑完整場，每一步按 Enter 才繼續，
你只負責講話。攻擊 → 掃描 → 離線修復+重掃(紅燈4→0) → 再攻擊失效。

展前：先雙擊 start_clinic.bat 把網站起起來。換下一位觀眾：reset_demo.bat。
"""
from __future__ import annotations
import os, sys, subprocess, urllib.request, webbrowser
from pathlib import Path

if os.name == "nt":
    os.system("")
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass

EXPO = Path(__file__).resolve().parent
REVIEWER = EXPO.parent
PY = REVIEWER / "product_demo" / ".venv" / "Scripts" / "python.exe"
CLINIC = Path(os.environ.get("NETLENS_DEMO", Path.home() / "NetLens_demo" / "xingan-clinic"))
BASE = os.environ.get("CLINIC_URL", "http://127.0.0.1:8780")

C = {"g":"\033[92m","c":"\033[96m","y":"\033[93m","r":"\033[91m","d":"\033[90m","b":"\033[1m","x":"\033[0m"}

def say(cue: str, line: str = ""):
    print(f"\n{C['d']}{'─'*64}{C['x']}")
    print(f"{C['c']}{C['b']}{cue}{C['x']}")
    input(f"{C['d']}  （按 Enter 執行）{C['x']}")

def run(args, cwd):
    subprocess.run([str(PY), *args], cwd=str(cwd))

def health() -> bool:
    try:
        with urllib.request.urlopen(BASE + "/health", timeout=4) as r:
            return r.status == 200
    except Exception:
        return False

def main():
    os.system("cls" if os.name == "nt" else "clear")
    print(f"{C['g']}{C['b']}  杏安診所 · 攤位導引 demo{C['x']}")
    print(f"{C['d']}  每一步按 Enter 繼續；你只要講話。全程本機。{C['x']}")
    if not health():
        print(f"\n{C['r']}  ⚠ 診所網站沒有回應（{BASE}）。{C['x']}")
        print(f"{C['d']}  先雙擊 start_clinic.bat 把網站起起來，再跑這支。{C['x']}")
        input("  （按 Enter 離開）"); return

    # ① 情境：打開診所網站
    webbrowser.open(BASE)
    say("① 情境 · 這是正常的診所系統",
        "線上掛號、查詢、病患專區——看起來很正常。點一下掛號、查詢頁給大家看。")

    # ② 攻擊
    say("② 攻擊 · 病患個資外洩",
        "查詢掛號我塞一段 SQL → 36 位病患個資全出來；下載檔名改成 ../../.env → 連伺服器密碼都讀得到。")
    run([str(EXPO / "attack.py"), "all"], EXPO)

    # ③ 掃描
    say("③ 掃描 · 一句話交給 NetLens（約 60 秒，邊等邊講）",
        "上線前完整檢查：規則先圈可疑位置，再用 CodeBERT 判真漏洞還是誤報；同時查執行環境版本。")
    print(f"{C['d']}  掃描中…報告會自動跳出。{C['x']}")
    run(["-m", "netlens_review", str(CLINIC), "--reset", "--open"], REVIEWER)
    print(f"\n{C['g']}  → 導覽報告：指「4 個確認漏洞」→ 展開 SQL 注入 → 展開一個『被過濾的誤報』。{C['x']}")

    # ④ 修復 + 重掃
    say("④ 修復 → 再掃一次（約 60 秒）",
        "照報告把 4 個漏洞逐一修好——參數化查詢、限制路徑、密碼讀環境變數、指令不走 shell；改完一定要再掃。")
    run([str(EXPO / "apply_fix.py")], EXPO)
    print(f"{C['d']}  重新檢查中…{C['x']}")
    run(["-m", "netlens_review", str(CLINIC), "--open"], REVIEWER)
    print(f"\n{C['g']}{C['b']}  → 紅燈 4 → 0，報告變綠『可以上線』。{C['x']}")

    # ⑤ 再攻擊
    say("⑤ 同一招再打一次 · 全部失效",
        "一模一樣的攻擊——SQL 回傳 0 筆、路徑遊走 404，什麼都拿不到，正常功能都沒壞。")
    run([str(EXPO / "attack.py"), "all"], EXPO)

    print(f"\n{C['g']}{C['b']}  演出結束。{C['x']}")
    print(f"{C['y']}  換下一位觀眾前，記得跑 reset_demo.bat 還原漏洞。{C['x']}")
    input("  （按 Enter 結束）")

if __name__ == "__main__":
    main()
