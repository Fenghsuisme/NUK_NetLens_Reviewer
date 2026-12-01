# -*- coding: utf-8 -*-
"""攤位現場掃描選單（Mode C）：評審挑一個語言 → 當場掃該語言的知名漏洞靶場 → 開報告。
全程本機、不連網。掃描的是預先整理好的 curated 子目錄，每次結果一致、約 15–40 秒。

用法：
  python booth_menu.py            # 互動選單（開場前它會先暖機載入模型）
  python booth_menu.py --warmup   # 只暖機（開攤前跑一次，之後掃描更快）
"""
from __future__ import annotations
import subprocess, sys, time, os
from pathlib import Path

PY = Path(r"C:\Users\train\train\NetLens\reviewer\product_demo\.venv\Scripts\python.exe")
# netlens_review 只能從 reviewer 根目錄用 -m 載入，掃描一律在這個 cwd 跑
REVIEWER = Path(r"C:\Users\train\train\NetLens\reviewer")
BOOTH = Path(r"C:\Users\train\NetLens_demo\targets\_booth")

# (熱鍵, 顯示名, 子目錄, 專案說明)
MENU = [
    ("1", "PHP  ·  DVWA 命令注入",          "php_dvwa",
     "DVWA（Damn Vulnerable Web App）——資安界最經典的教學靶場，\n"
     "2009 年至今是全球資安課程與滲透測試練習的標配，\n"
     "刻意塞滿 SQL 注入、命令注入、XSS 等漏洞。現場掃它的「命令注入」模組。"),
    ("2", "Node ·  dvna 核心處理",          "node_dvna",
     "dvna（Damn Vulnerable NodeJS App）——對應 OWASP Top 10 的\n"
     "Node.js 靶場，示範 Express 後端最常見的漏洞。現場掃它的核心請求處理。"),
    ("3", "Java ·  OWASP WebGoat SQL 注入",  "java_webgoat_intro",
     "OWASP 官方維護、用 Spring Boot 寫的教學專案，\n"
     "是 Java 資安教學最權威的教材之一。現場掃它的 SQL 注入課程。"),
    ("4", "Py   ·  訂房系統範例（自製）",     "python_shop",
     "我們自己寫的一小段訂房／結帳程式，埋了典型的 Python 漏洞\n"
     "（字串拼接查詢、硬編碼設定），用來補齊 Python 語言的示範。"),
]

C = {"g": "\033[92m", "c": "\033[96m", "y": "\033[93m", "d": "\033[90m",
     "b": "\033[1m", "x": "\033[0m"}
if os.name == "nt":
    os.system("")  # enable ANSI on Windows terminal


def banner():
    os.system("cls" if os.name == "nt" else "clear")
    print(f"""{C['g']}{C['b']}
  ╔══════════════════════════════════════════════════════════════╗
  ║   NetLens 現場掃描 · 全程在這台機器上執行 · 不連網            ║
  ╚══════════════════════════════════════════════════════════════╝{C['x']}
  {C['d']}挑一個語言，當場掃它的業界知名漏洞靶場：{C['x']}
""")
    for key, name, _, desc in MENU:
        print(f"    {C['c']}{C['b']}[{key}]{C['x']}  {C['b']}{name}{C['x']}")
        for ln in desc.split("\n"):
            print(f"         {C['d']}{ln}{C['x']}")
        print()
    print(f"\n    {C['d']}[q] 離開{C['x']}\n")


def scan(sub: str):
    target = BOOTH / sub
    if not target.exists():
        print(f"{C['y']}找不到 {target}，請先確認 _booth 目錄已備妥。{C['x']}")
        input("按 Enter 返回…"); return
    print(f"\n{C['g']}{C['b']}▶ 正在掃描 {sub} … 兩階段：Semgrep 規則定位 → CodeBERT 判真假{C['x']}\n")
    t0 = time.time()
    subprocess.run([str(PY), "-m", "netlens_review", str(target),
                    "--reset", "--workers", "6", "--lane", "b", "--open"],
                   cwd=str(REVIEWER))
    print(f"\n{C['g']}{C['b']}✓ 完成（{time.time()-t0:.0f} 秒）· 報告已開啟 · 全程未連網{C['x']}")
    input("\n按 Enter 返回選單…")


def warmup():
    print(f"{C['d']}暖機中：載入 CodeBERT 模型…（開攤前跑一次，現場掃描會更快）{C['x']}")
    sub = BOOTH / "node_dvna"  # 最小的一組，載模型用
    subprocess.run([str(PY), "-m", "netlens_review", str(sub),
                    "--reset", "--workers", "6", "--lane", "b"],
                   cwd=str(REVIEWER),
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"{C['g']}暖機完成，模型已在記憶體。{C['x']}")


def main():
    if "--warmup" in sys.argv:
        warmup(); return
    warmup()
    while True:
        banner()
        choice = input("  選擇語言鍵(1-4)，或 q 離開： ").strip().lower()
        if choice in ("q", "quit", "exit"):
            break
        for key, _, sub, _ in MENU:
            if choice == key:
                scan(sub); break
        else:
            continue


if __name__ == "__main__":
    main()
