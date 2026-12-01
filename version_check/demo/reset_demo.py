# -*- coding: utf-8 -*-
"""
把示範專案還原成剛建立時的樣子（每位觀眾看完執行一次）。

  cd reviewer
  python -m version_check.demo.reset_demo [--dest <資料夾>]

只對有 .netlens-demo 標記的資料夾動作：git reset --hard demo-start + git clean -fd。
"""
import argparse
import os
import sys

from .setup_demo import DEFAULT_DEST, MARKER, TAG, _git, project_dir


def reset(dest=DEFAULT_DEST):
    proj = project_dir(dest)
    if not os.path.exists(os.path.join(proj, MARKER)):
        raise SystemExit(f"{proj} 不是示範專案（找不到 {MARKER}），請先執行 setup_demo")
    changed = _git(proj, "status", "--porcelain").stdout.strip()
    _git(proj, "reset", "-q", "--hard", TAG)
    _git(proj, "clean", "-q", "-fd")
    return proj, changed


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="還原展覽示範專案")
    ap.add_argument("--dest", default=DEFAULT_DEST)
    a = ap.parse_args(argv)
    proj, changed = reset(a.dest)
    if changed:
        print("已還原以下變更：")
        print("\n".join("  " + x for x in changed.splitlines()))
    else:
        print("沒有變更，不需還原")
    print(f"示範專案已回到初始狀態：{proj}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
