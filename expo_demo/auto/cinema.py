"""終端機「電影感」小工具：打字動畫、提示字元、停頓、串流子行程輸出。

全程只負責畫面節奏；真正的攻擊 / 掃描邏輯還是呼叫既有的 attack.py、netlens_review。
顏色用 ANSI，Windows Terminal / 新版主控台都支援。
"""
from __future__ import annotations

import os
import subprocess
import sys
import time

# ─ 顏色 ─
X = "\033[0m"
DIM = "\033[2m"
B = "\033[1m"
GREEN = "\033[38;5;156m"   # 和簡報一致的螢光綠
LIME = "\033[38;5;190m"
GREY = "\033[38;5;250m"
CYAN = "\033[38;5;80m"
WHITE = "\033[97m"
RED = "\033[38;5;203m"

# 節奏（SPEED 環境變數可整體加速，排練用：SPEED=3）
SPEED = float(os.environ.get("CINEMA_SPEED", "1"))


def _s(seconds: float) -> None:
    time.sleep(seconds / SPEED)


def enable_ansi() -> None:
    if os.name == "nt":
        os.system("")
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass


def hold(seconds: float = 2.0) -> None:
    """停在目前畫面，給剪輯時做縮放 / 慢放的素材。"""
    _s(seconds)


def prompt(cwd_label: str) -> None:
    sys.stdout.write(f"{GREEN}{cwd_label}{X} {DIM}❯{X} ")
    sys.stdout.flush()


def type_cmd(cwd_label: str, cmd: str, cps: float = 36.0, pre: float = 0.35, post: float = 0.4) -> None:
    """印出提示字元，再逐字「打」出指令，最後換行。"""
    prompt(cwd_label)
    _s(pre)
    for ch in cmd:
        sys.stdout.write(f"{WHITE}{ch}{X}")
        sys.stdout.flush()
        _s(1.0 / cps)
    sys.stdout.write("\n")
    sys.stdout.flush()
    _s(post)


def run(cmd: list[str], cwd: str | None = None, env: dict | None = None) -> int:
    """執行子行程並即時串流它的輸出（attack.py / netlens_review 本身就有彩色進度）。"""
    e = dict(os.environ)
    e.setdefault("PYTHONUNBUFFERED", "1")
    e.setdefault("PYTHONIOENCODING", "utf-8")
    if env:
        e.update(env)
    p = subprocess.Popen(cmd, cwd=cwd, env=e)
    return p.wait()


def rule(char: str = "─", color: str = DIM) -> None:
    try:
        w = min(os.get_terminal_size().columns, 80)
    except OSError:
        w = 70
    print(f"{color}{char * w}{X}")


def _width(cap: int = 78) -> int:
    try:
        return min(os.get_terminal_size().columns - 2, cap)
    except OSError:
        return cap


def banner(num: str, title: str, subtitle: str = "") -> None:
    """全寬大標題橫幅：raw 畫面也看得出現在這一幕在做什麼。"""
    w = _width()
    # 中文字寬約 2，估算可見寬度
    def vlen(s: str) -> int:
        return sum(2 if ord(ch) > 0x2E7F else 1 for ch in s)
    print()
    print(f"{GREEN}{'━' * w}{X}")
    head = f"  {num}   {B}{WHITE}{title}{X}"
    print(f"{GREEN}{head}{X}")
    if subtitle:
        print(f"  {DIM}{subtitle}{X}")
    print(f"{GREEN}{'━' * w}{X}")
    _s(0.7)


def claude_box(sentence: str) -> None:
    """模擬 Claude Code 的輸入框：一句話交給 AI。"""
    try:
        w = min(os.get_terminal_size().columns, 72)
    except OSError:
        w = 70
    inner = w - 4
    print()
    print(f"{GREY}  ╭{'─' * inner}╮{X}")
    # 標籤列
    label = " AI 助手"
    print(f"{GREY}  │{X}{LIME}{label}{X}{' ' * (inner - len(label))}{GREY}│{X}")
    print(f"{GREY}  │{' ' * inner}│{X}")
    # 逐字打出句子
    sys.stdout.write(f"{GREY}  │{X}  {GREEN}❯{X} ")
    sys.stdout.flush()
    _s(0.3)
    for ch in sentence:
        sys.stdout.write(f"{WHITE}{ch}{X}")
        sys.stdout.flush()
        _s(1.0 / 34)
    pad = inner - 5 - len(sentence)
    print(f"{' ' * max(0, pad)}{GREY}│{X}")
    print(f"{GREY}  ╰{'─' * inner}╯{X}")
    _s(0.6)


def ai_line(text: str, color: str = GREY) -> None:
    """Claude 的一行回應（打字感）。"""
    sys.stdout.write("  ")
    for ch in text:
        sys.stdout.write(f"{color}{ch}{X}")
        sys.stdout.flush()
        _s(1.0 / 70)
    sys.stdout.write("\n")
    _s(0.3)


def tool_call(cmd: str) -> None:
    """顯示 AI 正在呼叫的工具指令。"""
    print(f"  {DIM}⏺{X} {CYAN}Bash{X}{DIM}(netlens skill){X}")
    print(f"    {DIM}└{X} {WHITE}{cmd}{X}")
    _s(0.5)


# ───────────────── 字串版（給「純程式產片」組裝 ANSI 擷取用）─────────────────

def s_banner(num: str, title: str, subtitle: str = "") -> str:
    w = 78
    out = ["", f"{GREEN}{'━' * w}{X}", f"{GREEN}  {num}   {B}{WHITE}{title}{X}"]
    if subtitle:
        out.append(f"  {DIM}{subtitle}{X}")
    out.append(f"{GREEN}{'━' * w}{X}")
    return "\n".join(out)


def s_prompt_cmd(cwd_label: str, cmd: str) -> str:
    return f"{GREEN}{cwd_label}{X} {DIM}❯{X} {WHITE}{cmd}{X}"


def s_claude_box(sentence: str) -> str:
    inner = 70
    L = []
    L.append(f"{GREY}  ╭{'─' * inner}╮{X}")
    label = " AI 助手"
    L.append(f"{GREY}  │{X}{LIME}{label}{X}{' ' * (inner - len(label))}{GREY}│{X}")
    L.append(f"{GREY}  │{' ' * inner}│{X}")
    L.append(f"{GREY}  │{X}  {GREEN}❯{X} {WHITE}{sentence}{X}")
    L.append(f"{GREY}  ╰{'─' * inner}╯{X}")
    return "\n".join(L)


def s_ai(text: str) -> str:
    return f"  {GREY}{text}{X}"


def s_tool(cmd: str) -> str:
    return f"  {DIM}⏺{X} {CYAN}Bash{X}{DIM}(netlens skill){X}\n    {DIM}└{X} {WHITE}{cmd}{X}"


def s_diff(title: str, path: str, removed: list[str], added: list[str]) -> str:
    L = [f"  {B}{WHITE}✎ {title}{X}  {DIM}{path}{X}"]
    L += [f"    {RED}- {ln}{X}" for ln in removed]
    L += [f"    {GREEN}+ {ln}{X}" for ln in added]
    L.append(f"    {GREEN}✓ 已套用{X}")
    return "\n".join(L)


def diff_apply(title: str, path: str, removed: list[str], added: list[str]) -> None:
    """顯示一段 patch 套用動畫（紅減綠增）。"""
    print(f"  {B}{WHITE}✎ {title}{X}  {DIM}{path}{X}")
    _s(0.4)
    for line in removed:
        print(f"    {RED}- {line}{X}")
        _s(0.12)
    for line in added:
        print(f"    {GREEN}+ {line}{X}")
        _s(0.12)
    print(f"    {GREEN}✓ 已套用{X}")
    _s(0.5)
