"""把一份終端機 ANSI 擷取檔，用 term_player.html 播放並錄成乾淨 1080p 影片。

只錄網頁內容，不會錄到桌面 / 工作列。播放速度比真實快很多，順便解決等待過長。
"""
from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PLAYER = (HERE / "term_player.html").resolve().as_uri()
W, H = 1920, 1080


def record_terminal(ansi_path: str, out_webm: str, *, title: str = "netlens — zsh",
                    caption: str = "", speed: float = 1.0, line_delay: int = 150, tail: int = 1200,
                    shot_at: float | None = None) -> str:
    text = Path(ansi_path).read_text(encoding="utf-8", errors="replace")
    out = Path(out_webm)
    out.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        rec = None if shot_at is not None else str(out.parent)
        ctx = browser.new_context(viewport={"width": W, "height": H},
                                  record_video_dir=rec,
                                  record_video_size={"width": W, "height": H} if rec else None)
        page = ctx.new_page()
        page.goto(PLAYER, wait_until="load")
        page.evaluate("([t,cfg])=>{window.__ANSI=t;window.__CFG=cfg;}",
                      [text, {"title": title, "caption": caption, "speed": speed,
                              "lineDelay": line_delay, "tail": tail}])
        if shot_at is not None:
            page.evaluate("__play()")
            page.wait_for_timeout(int(shot_at * 1000))
            page.screenshot(path=out_webm)  # 當成截圖輸出
            ctx.close(); browser.close()
            return out_webm
        page.evaluate("__play()")
        page.wait_for_function("window.__done===true", timeout=120000)
        page.wait_for_timeout(200)
        vid = page.video
        ctx.close(); browser.close()
        if vid:
            src = Path(vid.path())
            if out.exists():
                out.unlink()
            src.rename(out)
    return str(out)


if __name__ == "__main__":
    # 測試：把 captures/scan.ansi 截一張圖
    a = HERE / "captures" / "scan.ansi"
    record_terminal(str(a), str(HERE / "clips" / "_scan_test.png"),
                    title="~/NetLens_demo/xingan-clinic — netlens", speed=2.0, shot_at=6.0)
    print("shot ok")
