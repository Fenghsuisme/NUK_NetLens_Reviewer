"""小芳的手作商店：可實際操作的示範網站（虛構店家、虛構資料，只在本機執行）。

這個網站直接執行 NetLens 範例裡的程式碼，用來現場示範：
  1. 原始版（AI 產生）：查詢訂單欄位輸入 ' OR '1'='1 就能撈出所有客人的資料
  2. 修復版：事先修好並通過 NetLens 掃描的版本，demo 固定用這個，結果穩定
  3. 本次 AI 修復版：NetLens 最近一次一鍵修復的程式（自動存檔），評審想看「剛剛修的那份」時再切

執行：..\\.venv\\Scripts\\python shop_server.py   →  http://127.0.0.1:8770/
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
import threading
import types
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
ORIGINAL_DIR = HERE.parent / "static" / "samples" / "python" / "shop"
FIXED_DIR = HERE / "fixed"

# 與 server.py 相同的資料夾規則，才能讀到 NetLens 最近一次的修復結果
if os.environ.get("NETLENS_DEMO_DATA_DIR"):
    DATA_DIR = Path(os.environ["NETLENS_DEMO_DATA_DIR"])
elif os.name == "nt":
    DATA_DIR = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "NetLens" / "product_demo"
else:
    DATA_DIR = Path(os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local" / "share"))) / "netlens" / "product_demo"
LAST_REPAIR_DIR = DATA_DIR / "last_repair"
SHOP_DATA_DIR = DATA_DIR / "shop_site"

VERSIONS = {
    "original": "原始版（AI 產生）",
    "fixed": "修復版",
    "netlens": "本次 AI 修復版",
}
DEMO_ENV = {"DATABASE_NAME": "shop_demo", "DATABASE_HOST": "localhost", "DATABASE_PORT": "5432",
            "DATABASE_USER": "shop_admin", "DATABASE_PASSWORD": "demo-only", "DB_NAME": "shop_demo",
            "DB_HOST": "localhost", "DB_PORT": "5432", "DB_USER": "shop_admin", "DB_PASSWORD": "demo-only"}
state = {"version": "original"}
load_lock = threading.Lock()

CUSTOMERS = [  # 全部為虛構資料
    ("王小明", "0912-345-678", "高雄市楠梓區大學路 1 號"),
    ("林美玲", "0928-111-222", "高雄市左營區博愛二路 88 號"),
    ("陳志豪", "0933-456-789", "台南市東區大學路 12 號"),
    ("張雅婷", "0955-321-654", "高雄市三民區建工路 300 號"),
    ("李家豪", "0910-987-654", "屏東縣屏東市民生路 5 號"),
    ("黃怡君", "0987-654-321", "高雄市鼓山區美術東二路 66 號"),
    ("吳宗翰", "0975-246-810", "高雄市苓雅區四維三路 2 號"),
    ("劉佳穎", "0966-135-790", "台中市西屯區台灣大道 100 號"),
    ("蔡承恩", "0922-864-200", "高雄市前鎮區中山二路 7 號"),
    ("鄭郁婷", "0918-777-333", "台北市大安區羅斯福路 4 號"),
]
PRODUCTS = [
    ("手縫帆布托特包", 680, 12, "🎒"), ("植物染方巾", 320, 30, "🧣"), ("陶土小花器", 450, 8, "🪴"),
    ("木作杯墊組", 280, 25, "🍵"), ("手工皂禮盒", 520, 15, "🧼"), ("刺繡書籤", 150, 40, "🔖"),
]


def find_repair_dir() -> Path | None:
    if not LAST_REPAIR_DIR.is_dir():
        return None
    for path in LAST_REPAIR_DIR.rglob("checkout.py"):
        return path.parent
    return None


def code_dir(version: str) -> Path | None:
    return {"original": ORIGINAL_DIR, "fixed": FIXED_DIR, "netlens": find_repair_dir()}.get(version)


def load_shop_code(version: str) -> types.ModuleType:
    """每次請求都重新載入程式，切換版本或重新修復後立即生效。"""
    folder = code_dir(version)
    if folder is None:
        raise RuntimeError("還沒有 NetLens 修復結果：請先在 NetLens 對「小芳的手作商店」範例執行一鍵健檢")
    with load_lock:
        # 修復後的程式改從環境變數讀設定（正式上線時由主機設定），示範站在這裡提供
        for key, value in DEMO_ENV.items():
            os.environ.setdefault(key, value)
        config = types.ModuleType("config")
        config_file = folder / "config.py"
        if config_file.exists():
            exec(compile(config_file.read_text(encoding="utf-8"), str(config_file), "exec"), config.__dict__)
        sys.modules["config"] = config
        checkout = types.ModuleType(f"checkout_{version}")
        source = folder / "checkout.py"
        exec(compile(source.read_text(encoding="utf-8"), str(source), "exec"), checkout.__dict__)
        return checkout


def code_line(version: str) -> str:
    folder = code_dir(version)
    if folder is None:
        return ""
    lines = (folder / "checkout.py").read_text(encoding="utf-8").splitlines()
    for index, line in enumerate(lines):
        if line.strip().startswith("def orders_by_phone"):
            body = [lines[index]]
            for nxt in lines[index + 1:index + 14]:
                if nxt.strip() and not nxt.startswith((" ", "\t")):
                    break
                body.append(nxt)
            return "\n".join(body).rstrip()
    return ""


def init_db() -> None:
    SHOP_DATA_DIR.mkdir(parents=True, exist_ok=True)
    os.chdir(SHOP_DATA_DIR)   # 範例程式以相對路徑開資料庫：shop_demo.db
    db = sqlite3.connect("shop_demo.db")
    db.executescript("""
        DROP TABLE IF EXISTS products; DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS order_items;
        CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER, stock INTEGER, category TEXT, icon TEXT);
        CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_name TEXT, phone TEXT, address TEXT, total INTEGER, created_at TEXT);
        CREATE TABLE order_items (order_id INTEGER, product_id INTEGER, quantity INTEGER, price INTEGER);
    """)
    db.executemany("INSERT INTO products (name, price, stock, category, icon) VALUES (?, ?, ?, 'handmade', ?)", PRODUCTS)
    for index, (name, phone, address) in enumerate(CUSTOMERS):
        total = PRODUCTS[index % len(PRODUCTS)][1] * (1 + index % 3) + 80
        db.execute("INSERT INTO orders (customer_name, phone, address, total, created_at) VALUES (?, ?, ?, ?, ?)",
                   (name, phone, address, total, f"2026-11-{10 + index:02d}T14:{index * 5:02d}:00"))
    db.commit()
    db.close()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def send_json(self, status: int, body: dict) -> None:
        raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def version_info(self) -> dict:
        return {"version": state["version"], "label": VERSIONS[state["version"]],
                "available": {k: code_dir(k) is not None for k in VERSIONS},
                "labels": VERSIONS, "code": code_line(state["version"])}

    def do_GET(self):
        url = urlparse(self.path)
        if url.path in ("/", "/index.html"):
            raw = (HERE / "shop.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)
        elif url.path == "/api/version":
            self.send_json(200, self.version_info())
        elif url.path == "/api/products":
            try:
                shop = load_shop_code(state["version"])
                conn = shop.get_connection()
                rows = conn.execute("SELECT id, name, price, stock, icon FROM products").fetchall()
                self.send_json(200, {"products": [dict(r) for r in rows]})
            except Exception as exc:
                self.send_json(500, {"error": f"{type(exc).__name__}: {exc}"})
        elif url.path == "/api/orders":
            phone = parse_qs(url.query).get("phone", [""])[0]
            executed: list[str] = []
            try:
                shop = load_shop_code(state["version"])
                conn = shop.get_connection()
                conn.set_trace_callback(executed.append)
                rows = shop.orders_by_phone(conn, phone)
                orders = [{k: row[k] for k in row.keys()} for row in (rows or [])]
                self.send_json(200, {"orders": orders, "sql": executed[-1] if executed else "",
                                     "version": VERSIONS[state["version"]]})
            except KeyError as exc:
                self.send_json(200, {"error": f"修復後的程式需要設定環境變數 {exc}，請在 shop_server.py 的 DEMO_ENV 加上，或改用「修復版」。", "sql": ""})
            except AttributeError as exc:
                self.send_json(200, {"error": f"修復後的程式找不到查詢函式（{exc}）。請改用「修復版」。", "sql": ""})
            except Exception as exc:
                self.send_json(200, {"error": f"{type(exc).__name__}: {exc}", "sql": executed[-1] if executed else ""})
        else:
            self.send_json(404, {"error": "not found"})

    def do_POST(self):
        if self.path == "/api/version":
            length = int(self.headers.get("Content-Length") or 0)
            data = json.loads(self.rfile.read(length) or b"{}")
            version = data.get("version")
            if version not in VERSIONS:
                return self.send_json(400, {"error": "未知的版本"})
            if code_dir(version) is None:
                return self.send_json(409, {"error": "還沒有 NetLens 修復結果：請先在 NetLens 對「小芳的手作商店」執行一鍵健檢"})
            state["version"] = version
            print(f"[shop] 切換為 {VERSIONS[version]}", flush=True)
            return self.send_json(200, self.version_info())
        self.send_json(404, {"error": "not found"})


def main() -> None:
    port = int(os.environ.get("SHOP_PORT", "8770"))
    init_db()
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"[shop] 小芳的手作商店（示範網站）：http://127.0.0.1:{port}/", flush=True)
    print(f"[shop] NetLens 修復結果位置：{LAST_REPAIR_DIR}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
