# -*- coding: utf-8 -*-
"""
展前自檢：開展前（以及換電腦後）跑一次。順便讓 Semgrep 熱機，第一位觀眾不用等。

  cd reviewer
  python -m version_check.demo.preflight [--dest <資料夾>] [--offline]

檢查項目：Python／Semgrep、資料庫快照日期、規則與變更資料、示範專案（skill、git 狀態）、
示範結果是否與 expected.json 一致、Claude Code、網路（--offline 時略過）、終端機編碼。
除了最後的網路檢查（只連線測試，不送資料），全程不連網。
"""
import argparse
import datetime
import json
import os
import shutil
import socket
import subprocess
import sys
import time

from .. import COMPAT_RULES_DIR, REVIEWER_DIR
from ..cli import run
from ..compat import find_semgrep
from ..db import VersionDB
from .setup_demo import DEFAULT_DEST, MARKER, project_dir

HERE = os.path.dirname(os.path.abspath(__file__))
OK, WARN, FAIL = "✓", "!", "✗"


class Report:
    def __init__(self):
        self.rows = []

    def add(self, status, item, detail=""):
        self.rows.append((status, item, detail))
        print(f"  [{status}] {item}" + (f"：{detail}" if detail else ""), flush=True)

    @property
    def failed(self):
        return [r for r in self.rows if r[0] == FAIL]

    @property
    def warned(self):
        return [r for r in self.rows if r[0] == WARN]


def check_env(r):
    r.add(OK if sys.version_info >= (3, 10) else FAIL, "Python", sys.version.split()[0] + f"（{sys.executable}）")
    t = time.perf_counter()
    sg = find_semgrep()
    if sg:
        ver = subprocess.run(sg + ["--version"], capture_output=True, text=True).stdout.strip()
        r.add(OK, "Semgrep", f"{ver}（{' '.join(sg)}，{time.perf_counter() - t:.1f}s）")
    else:
        r.add(FAIL, "Semgrep", "找不到；請確認 product_demo/.venv 已安裝 semgrep")
    r.add(OK if shutil.which("git") else FAIL, "git", shutil.which("git") or "找不到，reset_demo 需要 git")


def check_data(r, max_age_days):
    db = VersionDB()
    try:
        age = (datetime.date.today() - datetime.date.fromisoformat(db.date)).days
    except (TypeError, ValueError):
        age = None
    if age is None:
        r.add(WARN, "資料庫快照", f"日期無法解析：{db.date}")
    else:
        status = OK if age <= max_age_days else WARN
        hint = "" if status == OK else "；建議展前執行 python -m version_check.db_sync 更新"
        r.add(status, "資料庫快照", f"{db.date}（{age} 天前）{hint}")
    for lang in ("php", "nodejs", "python"):
        ch = db.changes(lang)
        rules = 0
        d = os.path.join(COMPAT_RULES_DIR, lang)
        if os.path.isdir(d):
            rules = sum(1 for f in os.listdir(d) if f.endswith((".yml", ".yaml")))
        det = sum(1 for c in ch if c.get("detectable"))
        status = OK if rules >= det else WARN
        r.add(status, f"變更資料 {lang}",
              f"{len(ch)} 項（可偵測 {det}），規則 {rules} 條，涵蓋到 {db.covered_through(lang)}")


def check_project(r, proj):
    if not os.path.exists(os.path.join(proj, MARKER)):
        r.add(FAIL, "示範專案", f"{proj} 不存在；請先執行 python -m version_check.demo.setup_demo")
        return False
    r.add(OK, "示範專案", proj)
    skill = os.path.join(proj, ".claude", "skills", "netlens-version-check", "SKILL.md")
    if os.path.exists(skill):
        text = open(skill, encoding="utf-8").read()
        bad = [p for p in (sys.executable, REVIEWER_DIR) if p not in text]
        if bad or "{{" in text:
            r.add(WARN, "skill", "SKILL.md 裡的路徑和這台電腦不同；請用 setup_demo --force 重建")
        else:
            r.add(OK, "skill", skill)
    else:
        r.add(FAIL, "skill", "示範專案裡沒有 skill；請用 setup_demo --force 重建")
    if shutil.which("git"):
        st = subprocess.run(["git", "status", "--porcelain"], cwd=proj, capture_output=True,
                            text=True, encoding="utf-8").stdout.strip()
        if st:
            r.add(WARN, "示範專案狀態", "有上一場留下的修改；請執行 python -m version_check.demo.reset_demo")
        else:
            r.add(OK, "示範專案狀態", "乾淨（初始狀態）")
    return True


def check_result(r, proj):
    exp = json.load(open(os.path.join(HERE, "expected.json"), encoding="utf-8"))
    t = time.perf_counter()
    res = run(proj, "manual", use_runtime=False, languages=(exp["language"],))
    elapsed = time.perf_counter() - t
    L = next((x for x in res["languages"] if x["detect"]["language"] == exp["language"]), None)
    if L is None:
        r.add(FAIL, "示範結果", "沒有偵測到 PHP 版本")
        return
    a, c = L["assessment"], L["compat"]
    r.add(OK if L["detect"]["version"] == exp["version"] and a["level"] == exp["expected_level"] else FAIL,
          "燈號", f"PHP {L['detect']['version']} → {a['level']}（預期 {exp['expected_level']}）")
    for key, want in exp["options"].items():
        got = c["by_option"].get(key)
        if not got:
            r.add(FAIL, f"候選 {key}", "沒有這個選項")
            continue
        same = (got["version"], got["hits"], got["manual_changes"]) == (want["version"], want["hits"], want["manual_changes"])
        r.add(OK if same else WARN, f"候選 {key}",
              f"{got['version']}：要處理 {got['hits']} 處、人工確認 {got['manual_changes']} 項"
              + ("" if same else f"（講稿寫的是 {want['version']}／{want['hits']} 處／{want['manual_changes']} 項，"
                 "快照更新後版本號可能變動，請同步修改講稿）"))
    planted = {(x["file"], x["line"], x["change_id"]) for x in exp["conflicts"]}
    hits = {(h["file"].replace("\\", "/"), h["line"], h["change_id"]) for h in c["hits"]}
    missed, extra = planted - hits, hits - planted
    r.add(OK if not missed and not extra else FAIL, "相容性命中",
          f"{len(planted & hits)}/{len(planted)}，多出 {len(extra)}"
          + (f"；漏掉 {sorted(missed)}" if missed else "") + (f"；多出 {sorted(extra)}" if extra else ""))
    if c["errors"]:
        r.add(FAIL, "Semgrep 錯誤", "; ".join(c["errors"])[:300])
    r.add(OK if elapsed < 30 else WARN, "掃描時間", f"{elapsed:.1f}s")


def check_claude(r, offline):
    exe = shutil.which("claude")
    if not exe:
        r.add(FAIL, "Claude Code", "找不到 claude 指令；agent 示範需要它（離線示範不需要）")
    else:
        try:
            ver = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
            r.add(OK, "Claude Code", ver)
        except (OSError, subprocess.SubprocessError) as e:
            r.add(WARN, "Claude Code", f"無法執行：{e}")
    if offline:
        r.add(OK, "網路", "略過（--offline）")
        return
    try:
        t = time.perf_counter()
        socket.create_connection(("api.anthropic.com", 443), timeout=5).close()
        r.add(OK, "網路", f"可連到 api.anthropic.com（{(time.perf_counter() - t) * 1000:.0f} ms）")
    except OSError as e:
        r.add(WARN, "網路", f"連不到 api.anthropic.com（{e}）；改用手機熱點，或只做離線示範＋備案錄影")


def check_terminal(r):
    enc = (getattr(sys.stdout, "encoding", "") or "").lower()
    if os.environ.get("WT_SESSION"):
        r.add(OK, "終端機", "Windows Terminal")
    elif os.name == "nt":
        r.add(WARN, "終端機", f"不是 Windows Terminal（編碼 {enc}）；🔴 等符號可能顯示成 ?，建議改用 Windows Terminal")
    else:
        r.add(OK, "終端機", enc)


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="展前自檢")
    ap.add_argument("--dest", default=DEFAULT_DEST)
    ap.add_argument("--offline", action="store_true", help="不檢查網路")
    ap.add_argument("--max-age-days", type=int, default=14, help="快照超過幾天要提醒（預設 14）")
    a = ap.parse_args(argv)
    proj = project_dir(a.dest)
    r = Report()
    print("== 環境")
    check_env(r)
    print("== 資料")
    check_data(r, a.max_age_days)
    print("== 示範專案")
    if check_project(r, proj):
        print("== 示範結果（同時讓 Semgrep 熱機）")
        check_result(r, proj)
    print("== Claude Code 與網路")
    check_claude(r, a.offline)
    check_terminal(r)
    print()
    if r.failed:
        print(f"✗ 有 {len(r.failed)} 項失敗，請先處理再開場")
        return 1
    print(f"✓ 可以開場" + (f"（{len(r.warned)} 項提醒）" if r.warned else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
