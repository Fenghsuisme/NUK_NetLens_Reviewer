"""畢業專題展：杏安診所示範環境的建立、啟動、重置與展前自檢。

    python expo.py setup [--force]   建立 %USERPROFILE%\\NetLens_demo\\xingan-clinic（git repo、資料庫、skill）
    python expo.py serve             在 WSL 用 PHP 8.1 啟動示範網站 http://127.0.0.1:8780
    python expo.py reset             程式回到初始版本（git），重建資料庫，清掉 NetLens 紀錄
    python expo.py preflight         展前自檢
"""
from __future__ import annotations

import argparse
import os
import secrets
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEWER = HERE.parent
TEMPLATE = HERE / "clinic"
DEMO = Path(os.environ.get("NETLENS_EXPO_DIR", Path.home() / "NetLens_demo" / "xingan-clinic"))
PORT = 8780
WSL_DISTRO = os.environ.get("NETLENS_WSL_DISTRO", "Ubuntu-22.04")
IGNORE = shutil.ignore_patterns(".netlens", "__pycache__", "*.sqlite", ".env")


def wsl_path(p: Path) -> str:
    s = str(p.resolve())
    return f"/mnt/{s[0].lower()}/" + s[3:].replace("\\", "/")


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def git(*args):
    return run(["git", "-C", str(DEMO), *args], capture_output=True, text=True)


def write_env() -> None:
    # 虛構的設定值；路徑遊走示範時會被讀出來
    (DEMO / "web" / ".env").write_text(
        "APP_ENV=production\nAPP_URL=https://booking.xingan-clinic.example\nDB_PATH=storage/clinic.sqlite\n"
        "SESSION_NAME=xingan_sid\nNOTIFY_SERVICE_URL=http://notify:8090\n"
        f"NOTIFY_SERVICE_TOKEN=ntf_{secrets.token_hex(16)}\nMAIL_PASSWORD=Xa{secrets.token_hex(5)}!\n",
        encoding="utf-8")


def seed() -> None:
    run(["wsl", "-d", WSL_DISTRO, "--", "php", wsl_path(DEMO / "db" / "seed.php")], capture_output=True)


def setup(force: bool) -> None:
    if DEMO.exists():
        if not force:
            sys.exit(f"{DEMO} 已存在。要重建請加 --force（會刪掉整個資料夾）。")
        # git 會把 pack 物件設成唯讀，Windows 下 shutil 無法直接刪除
        def _force_rw(func, path, _exc):
            os.chmod(path, 0o700)
            func(path)
        shutil.rmtree(DEMO, onerror=_force_rw)
    DEMO.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(TEMPLATE, DEMO, ignore=IGNORE)
    run(["git", "init", "-q", str(DEMO)])
    git("config", "user.name", "Xing-An Clinic Dev")
    git("config", "user.email", "dev@xingan-clinic.example")
    git("config", "core.autocrlf", "false")
    git("add", "-A")
    git("commit", "-q", "-m", "v1.4.2: 掛號查詢 API、簡訊提醒、報告下載")
    git("tag", "expo-initial")
    write_env()
    seed()
    sys.path.insert(0, str(REVIEWER))
    from netlens_review.install_skill import install
    install(DEMO)
    git("add", "-A")
    git("commit", "-q", "-m", "chore: claude code skill")
    git("tag", "-f", "expo-initial")
    print(f"✓ 示範專案：{DEMO}")
    print("✓ skill：.claude/skills/netlens-review（只裝在示範專案）")


def reset() -> None:
    if not DEMO.exists():
        sys.exit("示範專案還沒建立，先執行 setup")
    git("reset", "-q", "--hard", "expo-initial")
    git("clean", "-q", "-fdx", "-e", "web/.env")
    write_env()
    seed()
    print("✓ 已重置：程式回到初始版本、資料庫重建、NetLens 紀錄清除")


def serve() -> None:
    print(f"杏安診所示範網站 http://127.0.0.1:{PORT}  （PHP 在 WSL 執行，關閉這個視窗即停止）")
    web = wsl_path(DEMO / "web")
    subprocess.run(["wsl", "-d", WSL_DISTRO, "--", "bash", "-c",
                    f"cd '{web}' && exec php -S 127.0.0.1:{PORT} -t public public/index.php"])


def preflight() -> int:
    ok = True

    def check(name, cond, hint=""):
        nonlocal ok
        ok &= bool(cond)
        print(f"  {'✓' if cond else '✗'} {name}" + (f"  → {hint}" if not cond and hint else ""))

    print("展前自檢")
    check("示範專案存在", DEMO.exists(), "python expo.py setup")
    check("skill 已安裝", (DEMO / ".claude" / "skills" / "netlens-review" / "SKILL.md").exists(), "python expo.py setup --force")
    try:
        status = subprocess.run(["git", "-C", str(DEMO), "status", "--porcelain"], capture_output=True, text=True).stdout
        check("程式是初始版本（沒有上一位觀眾的修改）", not status.strip(), "python expo.py reset")
    except OSError:
        check("git 可用", False)
    try:
        php = subprocess.run(["wsl", "-d", WSL_DISTRO, "--", "php", "-v"], capture_output=True, text=True, timeout=30).stdout
        check(f"WSL PHP：{php.splitlines()[0] if php else '?'}", php.startswith("PHP 8.1"))
    except Exception:  # noqa: BLE001
        check("WSL PHP 8.1", False, "sudo apt-get install php8.1-cli php8.1-sqlite3")
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=3) as r:
            check("示範網站已啟動", r.status == 200)
    except OSError:
        check("示範網站已啟動", False, "雙擊 start_clinic.bat")
    snap = sorted((REVIEWER / "data" / "version_db").glob("snapshot_*.json"))
    check(f"漏洞資料快照：{snap[-1].stem if snap else '無'}", bool(snap))
    check("Claude Code 已安裝", shutil.which("claude") is not None)
    print("可以開場 ✓" if ok else "有項目沒通過，處理後再跑一次")
    return 0 if ok else 1


def main() -> int:
    if os.name == "nt":
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("setup", "serve", "reset", "preflight"))
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if a.cmd == "setup":
        setup(a.force)
    elif a.cmd == "reset":
        reset()
    elif a.cmd == "serve":
        serve()
    else:
        return preflight()
    return 0


if __name__ == "__main__":
    sys.exit(main())
