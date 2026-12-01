# -*- coding: utf-8 -*-
"""
建立展覽示範專案（校園二手書市集，PHP ^8.1）。

  cd reviewer
  python -m version_check.demo.setup_demo                 # 建在 %USERPROFILE%\\NetLens_demo\\campus-bookshop
  python -m version_check.demo.setup_demo --dest D:\\demo  # 建在其他資料夾
  python -m version_check.demo.setup_demo --force         # 已存在時刪掉重建（只刪有示範標記的資料夾）

做的事：
  1. 複製 template/campus-bookshop
  2. 把 netlens-version-check skill 裝在專案自己的 .claude/skills（不動 ~/.claude）
  3. git init 並建立 demo-start 標籤，之後用 reset_demo 一鍵還原
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

from ..install_skill import install

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "template", "campus-bookshop")
MARKER = ".netlens-demo"
TAG = "demo-start"
DEFAULT_DEST = os.path.join(os.path.expanduser("~"), "NetLens_demo")


def _git(project, *args):
    # 示範專案用固定的本機身分 commit，不讀也不改使用者的 git 設定
    cmd = ["git", "-c", "user.name=NetLens Demo", "-c", "user.email=demo@localhost",
           "-c", "core.autocrlf=false", *args]
    return subprocess.run(cmd, cwd=project, capture_output=True, text=True, encoding="utf-8", check=True)


def project_dir(dest):
    return os.path.join(dest, "campus-bookshop")


def setup(dest=DEFAULT_DEST, force=False):
    if not shutil.which("git"):
        raise SystemExit("找不到 git，請先安裝 Git for Windows")
    proj = project_dir(dest)
    if os.path.exists(proj):
        if not os.path.exists(os.path.join(proj, MARKER)):
            raise SystemExit(f"{proj} 已存在且不是示範專案，為了安全不會動它；請改用 --dest")
        if not force:
            raise SystemExit(f"{proj} 已存在。要還原請執行 reset_demo；要重建請加 --force")

        def _onerror(func, path, _exc):  # .git 內有唯讀檔
            os.chmod(path, 0o666)
            func(path)
        shutil.rmtree(proj, onerror=_onerror)

    shutil.copytree(TEMPLATE, proj)
    with open(os.path.join(proj, MARKER), "w", encoding="utf-8") as f:
        json.dump({"created": time.strftime("%Y-%m-%d %H:%M:%S"), "template": "campus-bookshop"}, f)
    skill = install(os.path.join(proj, ".claude", "skills"))
    with open(os.path.join(proj, ".gitignore"), "w", encoding="utf-8") as f:
        f.write("vendor/\n")

    _git(proj, "init", "-q")
    _git(proj, "add", "-A")
    _git(proj, "commit", "-q", "-m", "學長姐留下來的版本")
    _git(proj, "tag", "-f", TAG)
    return proj, skill


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="建立展覽示範專案")
    ap.add_argument("--dest", default=DEFAULT_DEST, help=f"放示範專案的資料夾（預設 {DEFAULT_DEST}）")
    ap.add_argument("--force", action="store_true", help="已存在時刪除重建")
    a = ap.parse_args(argv)
    proj, skill = setup(a.dest, a.force)
    print(f"示範專案：{proj}")
    print(f"skill：{skill}")
    print("\n下一步：")
    print("  1. python -m version_check.demo.preflight          # 展前自檢（順便熱機）")
    print(f"  2. cd \"{proj}\" 後執行 claude")
    print("  3. 每位觀眾看完：python -m version_check.demo.reset_demo")
    return 0


if __name__ == "__main__":
    sys.exit(main())
