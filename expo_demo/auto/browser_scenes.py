"""瀏覽器自動導覽（Playwright）。

兩種用法：
  * 即時演出（headed, kiosk）—— 給 OBS 錄的舊流程。
  * 直接錄成乾淨 1080p 影片（record_path=...）—— 只錄網頁內容，不會錄到桌面；
    錄影一律 headless + 1920×1080。這是「純程式產片」用的路徑。

報告那幕用「聚光燈」自己移到重點 + 平滑捲動。
"""
from __future__ import annotations

import os
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

SPEED = 1.0
W, H = 1920, 1080


def _s(sec: float) -> None:
    time.sleep(sec / SPEED)


_SPOT_JS = r"""
() => {
  if (window.__spotReady) return;
  const ov = document.createElement('div');
  ov.id = '__spot';
  ov.style.cssText = 'position:fixed;inset:0;z-index:2147483646;pointer-events:none;opacity:0;transition:opacity .5s';
  const hole = document.createElement('div');
  hole.id = '__spotHole';
  hole.style.cssText = 'position:absolute;border-radius:10px;border:2px solid #b6f24a;'
    + 'box-shadow:0 0 0 4px rgba(182,242,74,.25),0 0 0 100vmax rgba(8,10,14,.68);'
    + 'transition:top .6s cubic-bezier(.4,0,.2,1),left .6s cubic-bezier(.4,0,.2,1),'
    + 'width .6s cubic-bezier(.4,0,.2,1),height .6s cubic-bezier(.4,0,.2,1);';
  ov.appendChild(hole);
  document.body.appendChild(ov);
  window.__spotReady = true;
  window.__spot = (x,y,w,h) => { ov.style.opacity='1'; hole.style.left=x+'px'; hole.style.top=y+'px'; hole.style.width=w+'px'; hole.style.height=h+'px'; };
  window.__spotOff = () => { ov.style.opacity='0'; };
}
"""


def _scene(body, record_path: str | None, speed: float):
    """共用：啟動瀏覽器 → 跑 body(page) → （可選）存成影片。"""
    global SPEED
    SPEED = speed
    recording = record_path is not None
    headless = recording or os.environ.get("BROWSER_HEADLESS") == "1"
    with sync_playwright() as pw:
        args = ["--hide-scrollbars", "--force-device-scale-factor=1"]
        if not recording:
            args = ["--kiosk", "--start-fullscreen"] + args
        browser = pw.chromium.launch(headless=headless,
                                     ignore_default_args=["--enable-automation"], args=args)
        if recording:
            Path(record_path).parent.mkdir(parents=True, exist_ok=True)
            ctx = browser.new_context(viewport={"width": W, "height": H},
                                      record_video_dir=str(Path(record_path).parent),
                                      record_video_size={"width": W, "height": H})
        else:
            ctx = browser.new_context(no_viewport=True)
        page = ctx.new_page()
        try:
            body(page)
        finally:
            vid = page.video if recording else None
            ctx.close()
            browser.close()
            if vid:
                out = Path(record_path)
                if out.exists():
                    out.unlink()
                Path(vid.path()).rename(out)


def _spot(page, locator, pad: int = 12, settle: float = 1.4, center: float = 0.42):
    # 把要框的重點捲到畫面中央偏上（留下方給字卡），而不是只捲到「剛好看得到」
    try:
        locator.evaluate(
            """(el, c) => {
                 const r = el.getBoundingClientRect();
                 const target = window.innerHeight * c;
                 const delta = (r.top + r.height / 2) - target;
                 window.scrollBy({ top: delta, behavior: 'smooth' });
               }""",
            center,
        )
    except Exception:
        locator.scroll_into_view_if_needed(timeout=5000)
    _s(0.7)
    box = locator.bounding_box()
    if not box:
        return
    page.evaluate("([x,y,w,h]) => window.__spot(x,y,w,h)",
                  [box["x"] - pad, box["y"] - pad, box["width"] + pad * 2, box["height"] + pad * 2])
    _s(settle)


def _open(locator):
    try:
        if not locator.evaluate("el => el.open"):
            locator.locator("summary").first.click()
    except Exception:
        pass


_CAP_JS = r"""
(text) => {
  let c = document.getElementById('__cap');
  if (!c) {
    c = document.createElement('div'); c.id = '__cap';
    c.style.cssText = 'position:fixed;left:50%;bottom:40px;transform:translateX(-50%);z-index:2147483647;'
      + 'white-space:nowrap;background:rgba(10,12,16,.96);border:2px solid #b6f24a;'
      + 'border-radius:16px;padding:20px 48px;font:700 40px "Microsoft JhengHei","Noto Sans TC",sans-serif;'
      + 'color:#f4f8fc;opacity:0;transition:opacity .5s;'
      + 'box-shadow:0 0 0 1px rgba(0,0,0,.5),0 0 34px rgba(182,242,74,.3),0 14px 48px rgba(0,0,0,.6)';
    document.body.appendChild(c);
  }
  c.textContent = text;
  requestAnimationFrame(()=>{ c.style.opacity = '1'; });
}
"""


def _caption(page, text: str):
    if text:
        page.evaluate(_CAP_JS, text)


# ───────────────────────── Scene 1：逛網站 ─────────────────────────

def site_tour(base_url: str, speed: float = 1.0, record_path: str | None = None, caption: str = "") -> None:
    def body(page):
        page.goto(base_url, wait_until="networkidle", timeout=15000)
        _caption(page, caption)
        _s(1.4)
        page.evaluate("window.scrollTo({top:document.body.scrollHeight*0.5,behavior:'smooth'})"); _s(1.1)
        page.evaluate("window.scrollTo({top:document.body.scrollHeight,behavior:'smooth'})"); _s(1.1)
        page.evaluate("window.scrollTo({top:0,behavior:'smooth'})"); _s(0.9)
    _scene(body, record_path, speed)


# ───────────────────────── Scene 4：報告自動導覽 ─────────────────────

def report_tour(report_path: str, speed: float = 1.0, record_path: str | None = None, caption: str = "") -> None:
    uri = Path(report_path).resolve().as_uri()

    def body(page):
        page.goto(uri, wait_until="load", timeout=15000)
        page.evaluate(_SPOT_JS)
        _caption(page, caption)
        _s(1.4)
        _spot(page, page.locator(".verdict").first, pad=16, settle=2.4)

        sqli = page.locator("details.finding.red", has_text="SQL 注入").first
        if sqli.count() == 0:
            sqli = page.locator("details.finding.red").first
        _spot(page, sqli, pad=10, settle=0.8)
        _open(sqli); _s(0.9)
        _spot(page, sqli, pad=10, settle=3.2)

        page.evaluate("window.__spotOff()")
        block = page.locator("details.block", has_text="已過濾的誤報").first
        block.scroll_into_view_if_needed(); _open(block); _s(0.8)
        fp = page.locator("details.block", has_text="已過濾的誤報").locator("details.finding.gray", has_text="seed.php").first
        if fp.count() == 0:
            fp = page.locator("details.block", has_text="已過濾的誤報").locator("details.finding.gray").first
        _spot(page, fp, pad=10, settle=0.8)
        _open(fp); _s(0.9)
        _spot(page, fp, pad=10, settle=3.2)

        page.evaluate("window.__spotOff()")
        page.locator("#lane-a").scroll_into_view_if_needed(); _s(0.9)
        card = page.locator("article.lane-a").first
        _spot(page, card.locator(".light").first, pad=10, settle=1.8)
        opts = card.locator("table.grid").last
        if opts.count():
            _spot(page, opts, pad=10, settle=3.2)
        page.evaluate("window.__spotOff()"); _s(1.2)
    _scene(body, record_path, speed)


# ───────────────────── Scene 5 收尾：綠燈報告 ─────────────────────

def report_green(report_path: str, speed: float = 1.0, record_path: str | None = None, caption: str = "") -> None:
    uri = Path(report_path).resolve().as_uri()

    def body(page):
        page.goto(uri, wait_until="load", timeout=15000)
        page.evaluate(_SPOT_JS)
        _caption(page, caption)
        _s(1.2)
        _spot(page, page.locator(".verdict").first, pad=16, settle=3.0)
        resolved = page.locator(".resolved").first
        if resolved.count():
            _spot(page, resolved, pad=12, settle=3.0)
        page.evaluate("window.__spotOff()"); _s(1.0)
    _scene(body, record_path, speed)
