"""NetLens 決賽 demo 自動操作版：電腦照 DEMO_SCRIPT.md 的流程操作，講者在瀏覽器畫面按 Enter 進到下一步。

    run_autopilot_demo.bat          預設：在瀏覽器畫面按 Enter（或 →、PageDown、空白鍵、簡報器翻頁）做下一步
    run_autopilot_demo.bat --auto   全自動，照腳本節奏（不用按）

步驟（共 10 下）：
  ① 商店  1 填入一般查詢並查詢　2 填入攻擊字串　3 按查詢（撈出 10 位客人）
  ② NetLens  4 切到 NetLens　5 開始新檢測、選小芳的店　6 一鍵健檢並修復
     ③④ 掃描 → AI 修復 → 重新驗證：自動進行約 1～1.5 分鐘，這段按了不會有反應
  ⑤ 商店  7 切回商店並換上「修復版」　8 填入攻擊字串　9 按查詢（查無訂單）　10 一般查詢
  結束後瀏覽器保留給 QA；直接關掉瀏覽器視窗即可結束

畫面上會有藍色游標移動並點擊，評審看得出每一步在按什麼。
需要先執行 start_product_demo.bat（NetLens 8766 與示範商店 8770）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request

NETLENS = "http://[::1]:8766/"
SHOP = "http://127.0.0.1:8770/"
AUTO = False
SELFTEST = os.environ.get("NETLENS_AUTOPILOT_SELFTEST") == "1"  # 測試用：自己按 Enter
STEP = 0

PAGE_JS = """
(() => {
  if (window.__nlPilot) return; window.__nlPilot = true; window.__nlNext = false;
  // 下一步按鍵：攔下來，不讓 Enter 觸發頁面上目前聚焦的按鈕
  const NEXT = new Set(['Enter', 'NumpadEnter', 'ArrowRight', 'PageDown', ' ']);
  for (const type of ['keydown', 'keypress', 'keyup']) {
    addEventListener(type, e => {
      if (!NEXT.has(e.key)) return;
      e.preventDefault(); e.stopImmediatePropagation();
      if (type === 'keydown' && !e.repeat) window.__nlNext = true;
    }, true);
  }
  const add = () => {
    const c = document.createElement('div');
    c.style.cssText = 'position:fixed;z-index:2147483647;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;' +
      'background:rgba(56,132,255,.55);border:3px solid #fff;box-shadow:0 0 0 2px rgba(56,132,255,.9),0 2px 10px rgba(0,0,0,.4);' +
      'pointer-events:none;left:-50px;top:-50px;transition:transform .12s';
    document.documentElement.appendChild(c);
    addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
    addEventListener('mousedown', e => {
      c.style.transform = 'scale(.7)';
      const r = document.createElement('div');
      r.style.cssText = `position:fixed;z-index:2147483646;left:${e.clientX}px;top:${e.clientY}px;width:16px;height:16px;margin:-8px 0 0 -8px;` +
        'border-radius:50%;border:3px solid rgba(56,132,255,.9);pointer-events:none;transition:all .5s ease-out;opacity:1';
      document.documentElement.appendChild(r);
      requestAnimationFrame(() => { r.style.transform = 'scale(5)'; r.style.opacity = '0'; });
      setTimeout(() => r.remove(), 600);
    }, true);
    addEventListener('mouseup', () => { c.style.transform = ''; }, true);
  };
  document.readyState === 'loading' ? addEventListener('DOMContentLoaded', add) : add();
})();
"""


def step(page, what: str, auto_ms: int) -> None:
    """等講者在瀏覽器按 Enter（自動模式改為等待 auto_ms 毫秒），再做下一個動作。"""
    global STEP
    STEP += 1
    print(f"  {STEP:>2}. {what}", flush=True)
    if AUTO:
        page.wait_for_timeout(auto_ms)
        return
    page.bring_to_front()
    page.evaluate("window.__nlNext = false")
    if SELFTEST:
        page.wait_for_timeout(300); page.keyboard.press("Enter")
    page.wait_for_function("window.__nlNext === true", timeout=0, polling=100)


def glide_click(page, selector: str, pause: int = 300) -> None:
    loc = page.locator(selector).first
    loc.scroll_into_view_if_needed()
    box = loc.bounding_box()
    if box:
        page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2, steps=28)
        page.wait_for_timeout(pause)
    loc.click()


def get_json(url: str, data: dict | None = None) -> dict:
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Content-Type": "application/json"}, method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read())


def wait_servers() -> None:
    for i in range(60):
        try:
            get_json(SHOP + "api/version")
            urllib.request.urlopen(NETLENS, timeout=3).read(100)
            return
        except Exception:
            if i == 0:
                print("等待 NetLens（8766）與示範商店（8770）啟動……若沒有開，請先雙擊 start_product_demo.bat", flush=True)
            time.sleep(2)
    sys.exit("找不到 NetLens 或示範商店。請先執行 start_product_demo.bat。")


def main() -> None:
    global AUTO
    ap = argparse.ArgumentParser()
    ap.add_argument("--auto", action="store_true", help="全自動，照腳本節奏（預設是在瀏覽器按 Enter 做下一步）")
    ap.add_argument("--no-reset", action="store_true", help="不要清空 NetLens 紀錄")
    args = ap.parse_args()
    AUTO = args.auto
    wait_servers()

    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False,
                                    args=["--disable-infobars"],
                                    ignore_default_args=["--enable-automation"])
        ctx = browser.new_context(no_viewport=True)
        ctx.add_init_script(PAGE_JS)

        # ---- 準備：NetLens 清空、商店切回原始版 ----
        print("準備中：開啟 NetLens 與示範商店……", flush=True)
        nl = ctx.new_page()
        try:  # 整個視窗全螢幕（等同按 F11）；要離開全螢幕按 F11
            cdp = ctx.new_cdp_session(nl)
            win = cdp.send("Browser.getWindowForTarget")["windowId"]
            cdp.send("Browser.setWindowBounds", {"windowId": win, "bounds": {"windowState": "fullscreen"}})
        except Exception as exc:
            print(f"無法切換全螢幕（{exc}），請手動按 F11", flush=True)
        nl.goto(NETLENS)
        for _ in range(120):
            if nl.is_enabled("#open-scan"):
                break
            nl.wait_for_timeout(1000)
        if not args.no_reset:
            nl.click("#reset-demo"); nl.wait_for_timeout(500); nl.click("#reset-confirm"); nl.wait_for_timeout(1500)
        get_json(SHOP + "api/version", {"version": "original"})
        shop = ctx.new_page()
        shop.goto(SHOP); shop.wait_for_timeout(1200)
        shop.mouse.move(700, 450)
        print("準備完成：畫面停在示範商店。" + ("全自動模式，3 秒後開始。" if AUTO else "在瀏覽器按 Enter 做下一步。"), flush=True)
        if AUTO:
            shop.wait_for_timeout(3000)
        started_all = time.time()

        # ---- ① 攻擊 ----
        step(shop, "填入一般客人的手機並查詢", 4500)
        glide_click(shop, "#fill-ok"); shop.wait_for_timeout(700)
        glide_click(shop, ".go")
        step(shop, "填入攻擊字串", 4000)
        glide_click(shop, "#fill-atk")
        step(shop, "按查詢（攻擊）", 2500)
        glide_click(shop, ".go")

        # ---- ② 一鍵健檢 ----
        step(shop, "切到 NetLens", 9000)
        nl.bring_to_front(); nl.mouse.move(700, 450)
        step(nl, "開始新檢測，選「小芳的手作商店」", 2000)
        glide_click(nl, "#open-scan"); nl.wait_for_timeout(1500)
        glide_click(nl, "[data-sample=py-shop]"); nl.wait_for_timeout(600)
        nl.locator("#oneclick-scan").hover()
        step(nl, "一鍵健檢並修復（掃描 → AI 修復 → 驗證 自動進行）", 3500)
        glide_click(nl, "#oneclick-scan")

        # ---- ③④ 修復與驗證：舞台自動進行 ----
        started = time.time()
        done_sel = ("#stage-result:not(.hidden), #stage-pipeline [data-phase=verify].fail, "
                    "#stage-pipeline [data-phase=repair].fail")
        while not nl.locator(done_sel).count() and time.time() - started < 360:
            nl.wait_for_timeout(1000)
        passed = nl.locator("#stage-result:not(.hidden)").count() > 0
        print(f"      → {'全部通過' if passed else '仍有紅燈或逾時'}（掃描＋AI 修復＋驗證 {time.time() - started:.0f} 秒）", flush=True)

        # ---- ⑤ 再攻擊一次 ----
        step(nl, "切回商店，換上「修復版」", 6000)
        shop.bring_to_front(); shop.reload(); shop.wait_for_timeout(1000)
        shop.mouse.move(700, 450)
        glide_click(shop, "[data-v=fixed]")
        step(shop, "填入攻擊字串", 5500)
        glide_click(shop, "#fill-atk")
        step(shop, "按查詢（攻擊）", 1500)
        glide_click(shop, ".go")
        step(shop, "填入一般客人的手機並查詢", 5000)
        glide_click(shop, "#fill-ok"); shop.wait_for_timeout(700)
        glide_click(shop, ".go")
        shop.wait_for_timeout(1000)
        print(f"\ndemo 完成，總長 {int(time.time() - started_all) // 60}:{int(time.time() - started_all) % 60:02d}。"
              "瀏覽器保留給 QA 使用（按 F11 可離開全螢幕），自己關掉瀏覽器即可結束。", flush=True)
        if SELFTEST:
            print("selftest shop result:", shop.inner_text("#result").replace("\n", " ")[:60],
                  "| size:", shop.evaluate("[innerWidth, innerHeight]"), flush=True)
        try:
            while browser.is_connected() and ctx.pages:
                ctx.pages[0].wait_for_timeout(1000)
        except Exception:
            pass


if __name__ == "__main__":
    main()
