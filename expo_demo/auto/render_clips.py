"""把 intro.html / outro.html 錄成 1080p 影片片段（開場、收尾數字）。

    python auto/render_clips.py            # 產生 clips/intro.webm, clips/outro.webm
    python auto/render_clips.py --shots    # 只截圖驗證畫面（clips/*.png）
片段之後由剪輯接在 demo 前後；webm 可再轉 mp4。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OUT = HERE / "clips"
W, H = 1920, 1080

CLIPS = {
    "intro": {"file": HERE / "intro.html", "seconds": 7.0,
              "shots": [4.6]},   # 38% 鉤子
    "outro": {"file": HERE / "outro.html", "seconds": 12.0,
              "shots": [3.2, 9.0]},  # 三數字 / 收尾卡
}


def record(name: str, spec: dict) -> None:
    OUT.mkdir(exist_ok=True)
    uri = spec["file"].resolve().as_uri()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": W, "height": H},
                                  record_video_dir=str(OUT),
                                  record_video_size={"width": W, "height": H})
        page = ctx.new_page()
        page.goto(uri, wait_until="load")
        page.wait_for_timeout(int(spec["seconds"] * 1000))
        vid = page.video
        ctx.close()
        browser.close()
        if vid:
            src = Path(vid.path())
            dst = OUT / f"{name}.webm"
            if dst.exists():
                dst.unlink()
            src.rename(dst)
            print(f"  ✓ {dst}  （約 {spec['seconds']:g}s）")


def shots(name: str, spec: dict) -> None:
    OUT.mkdir(exist_ok=True)
    uri = spec["file"].resolve().as_uri()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        for t in spec["shots"]:
            page = browser.new_page(viewport={"width": W, "height": H})
            page.goto(uri, wait_until="load")
            page.wait_for_timeout(int(t * 1000))
            p = OUT / f"{name}_{t:g}s.png"
            page.screenshot(path=str(p))
            page.close()
            print(f"  ✓ {p}")
        browser.close()


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", action="store_true", help="只截圖驗證，不錄影")
    ap.add_argument("--only", choices=list(CLIPS), help="只處理其中一個")
    args = ap.parse_args()
    names = [args.only] if args.only else list(CLIPS)
    for n in names:
        (shots if args.shots else record)(n, CLIPS[n])
    return 0


if __name__ == "__main__":
    sys.exit(main())
