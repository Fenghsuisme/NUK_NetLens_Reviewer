# python310_app — 預期結果（M2）

- 設定：`pyproject.toml` 的 `requires-python` 為 `>=3.10` → 以 3.10.0 評估
- 預期燈號：依快照判定。2026-11-25 快照中 3.10 線已於 2026-10-01 停止維護 → 🔴
- 預期候選版本（2026-11-25 快照）：穩健＝3.12.16（預設建議，要處理 6 處）、最新長期＝3.15.2（要處理 11 處、人工確認 4 項）
- 以 `--no-runtime` 執行（否則會量到執行掃描的這台機器上的 Python）

## 故意埋入的衝突（11 個）

| # | 檔案:行 | 變更項目 | 版本 | 人工判斷 impact |
|---|---|---|---|---|
| 1 | app/build.py:2 | py312-distutils | 3.12 | breaks |
| 2 | app/build.py:13 | py312-configparser-legacy（SafeConfigParser） | 3.12 | breaks |
| 3 | app/build.py:20 | py312-datetime-utcnow | 3.12 | warning |
| 4 | app/net.py:2 | py312-asyncore-asynchat | 3.12 | breaks |
| 5 | app/net.py:4 | py313-dead-batteries（telnetlib） | 3.13 | breaks |
| 6 | app/net.py:17 | py312-ssl-wrap-socket | 3.12 | breaks |
| 7 | app/net.py:33 | py314-asyncio-get-event-loop（同步函式中呼叫） | 3.14 | breaks |
| 8 | tests_app/test_build.py:9 | py312-unittest-aliases（assertEquals） | 3.12 | breaks |
| 9 | app/report.py:7 | py315-sqlite3-connect-keyword-only（`sqlite3.connect(path, 10.0)`） | 3.15 | breaks |
| 10 | app/report.py:11 | py315-strptime-day-without-year（`"%m-%d"`） | 3.15 | breaks |
| 11 | app/report.py:20 | py315-importlib-load-module | 3.15 | breaks |

人工判斷依據：移除的模組 / 函式在 3.14 會 ImportError 或 AttributeError；utcnow() 仍可用但發出 DeprecationWarning；
7 在沒有執行中事件迴圈的同步函式呼叫 get_event_loop()，3.14 起拋出 RuntimeError；
9 拋出 TypeError（timeout 只能用關鍵字傳入）、10 拋出 ValueError、11 拋出 AttributeError（3.15 起）。

## 不應被抓到的寫法

- tests_app/test_build.py:12 `self.assertEqual(...)`（正確名稱）
- app/report.py:15 `datetime.strptime(s, "%Y-%m-%d")`（有年份）
- app/net.py 的 `async def ping()`（沒有使用 get_event_loop）
