"""備援：Windows 的「智慧型應用程式控制」封鎖 semgrep-core.exe（WinError 4551）時，改在 WSL 執行 Semgrep。

用法與 semgrep 相同（local_scanner 會自動切換）；參數中的 Windows 絕對路徑會轉成 /mnt/<磁碟>/...。
WSL 內 semgrep 的位置可用環境變數 NETLENS_WSL_SEMGREP 指定。
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import sys

WSL_SEMGREP = os.environ.get("NETLENS_WSL_SEMGREP", "/home/train/miniconda3/envs/CSIE_Project/bin/semgrep")
WIN_PATH = re.compile(r"^([A-Za-z]):[\\/](.*)$")


def to_wsl(arg: str) -> str:
    m = WIN_PATH.match(arg)
    if not m:
        # 相對路徑（例如 rules/xxx.yaml）以目前工作目錄為基準轉成絕對路徑
        if os.path.exists(arg) and not arg.startswith("-"):
            return to_wsl(os.path.abspath(arg))
        return arg
    return f"/mnt/{m.group(1).lower()}/" + m.group(2).replace("\\", "/")


WORK_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".semgrep_work")


def main() -> int:
    # 掃描目標若在 %TEMP%，WSL 版 Semgrep 每次要多花約 80 秒（在 /mnt/c 上往上找專案根目錄）；
    # 先複製到本專案內的 .semgrep_work 再掃，一次約 1～2 秒。結果中的路徑改回原檔名。
    argv = list(sys.argv[1:])
    copies = {}
    os.makedirs(WORK_DIR, exist_ok=True)
    for index, arg in enumerate(argv):
        prev = argv[index - 1] if index else ""
        if prev in ("--config", "-f", "--output", "-o", "-e", "--lang", "-l") or arg.startswith("-"):
            continue
        if os.path.isfile(arg):
            fd, copy = tempfile.mkstemp(suffix=os.path.splitext(arg)[1], dir=WORK_DIR)
            os.close(fd)
            shutil.copyfile(arg, copy)
            copies[copy] = arg
            argv[index] = copy
    try:
        proc = subprocess.run(["wsl", "-e", WSL_SEMGREP, *[to_wsl(a) for a in argv]], stdin=subprocess.DEVNULL)
    finally:
        for copy in copies:
            try:
                os.remove(copy)
            except OSError:
                pass
    if "--output" in argv and copies:
        out = argv[argv.index("--output") + 1]
        try:
            text = open(out, encoding="utf-8").read()
            for copy, original in copies.items():
                text = text.replace(to_wsl(copy), original.replace("\\", "/"))
            open(out, "w", encoding="utf-8").write(text)
        except OSError:
            pass
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
