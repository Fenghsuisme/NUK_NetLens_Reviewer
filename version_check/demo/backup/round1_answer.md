# 備案：第 1 輪對話（觀眾問版本）

> 2026-11-25 實際錄下的 Claude Code 回答（2.1.332 (Claude Code)，headless 模式），示範專案 campus-bookshop 初始狀態。
> 提問：「我接手了學長姐留下來的這個網站，PHP 版本會不會太舊？要升級的話升到哪版、要改哪些地方？」　耗時約 51 秒。
> 現場網路斷掉時，用這份＋離線 CLI 報告說明。每次回答的措辭會不同，數字（燈號、4 處／14 處）應該一致。

---

## 結論：PHP 版本太舊，應該盡快升級（🔴 立即更新）

NetLens 弱點資料庫快照日期：2026-11-25

`composer.json` 寫的是 `"php": "^8.1"`，所以下面用最低的 8.1.0 來評估。這次只讀設定檔，沒有量伺服器上實際裝的版本。主機上的小版本如果比較新，有一部分 CVE 可能已經修掉，但下面幾點不受小版本影響：

- **PHP 8.1 在 2025-12-31 已經停止官方維護**，之後的新漏洞都不會再修。
- 有 **3 個已經被駭客實際利用的漏洞**（列在 CISA KEV 清單）：CVE-2024-4577、CVE-2026-109618、CVE-2026-109619。後面兩個的修補只出到 8.2.35、8.3.36 以後的版本，**8.1 沒有修補版可以裝**。
- 另外有 10 個 CVSS ≥ 9.0 的嚴重漏洞，已知 CVE 總共 45 個。

## 候選版本

| 選項 | 版本 | 官方支援到期 | 要改的程式 | 需人工確認 | 升級後仍受影響的 CVE |
|---|---|---|---|---|---|
| **穩健（預設建議）** | **8.3.37** | 2027-12-31（約 13 個月） | 4 處 | 5 項 | 無 |
| 最新 | 8.6.0 | 2030-12-31（約 4 年） | 14 處 | 19 項 | 無 |

我的看法：升 8.3 改得最少，但大約一年後又要再升一次。這是交接下去的專案，如果之後沒人固定維護，可以考慮一次升到 8.6。也可以指定 8.4 或 8.5，我再幫你算那兩版要改哪些地方。

## 程式裡會受影響的地方

「升 8.3 要改？」那一欄打 ✔ 的 4 處，是選 8.3 時一定要處理的。

| # | 位置 | 從哪版開始 | 影響 | 說明與建議寫法 | 升 8.3 要改？ |
|---|---|---|---|---|---|
| 4 | `src/Member.php:19` | 8.2 | warning | `$this->lastLoginAt` 沒有宣告（動態屬性），會出現棄用警告。在類別裡宣告這個屬性，例如 `public ?int $lastLoginAt = null;` | ✔ |
| 5 | `src/Member.php:25` | 8.2 | warning | `"Hi ${name}…"` 這種寫法已棄用，改成 `"Hi {$name}…"` | ✔ |
| 6 | `src/OrderExport.php:9` | 8.2 | warning | `utf8_decode()` 已棄用。它是轉成 ISO-8859-1，中文會變成 `?`。要先確認舊系統到底要什麼編碼（Big5？），再改用 `mb_convert_encoding()`，**不確定時要問對接的單位** | ✔ |
| 13 | `src/Support.php:8` | 8.3 | warning | 不帶參數的 `get_class()` 已棄用。改成 `self::class`，結果一樣 | ✔ |
| 14 | `src/Support.php:13` | 8.4 | warning | `trigger_error(..., E_USER_ERROR)` 已棄用，改成拋例外或 `exit()`。原本會直接中止程式，改成例外後如果被外層 catch 住，程式就會繼續往下跑，要確認呼叫端 | |
| 1 | `src/AccountingLink.php:10` | 8.4 | **breaks** | 8.4 起 `odbc_connect()` 回傳的是物件，`is_resource()` 永遠是 false，結果 **每次都 return null，會計連線整個失效**。改成 `if ($conn === false)` | |
| 2 | `src/BookRepository.php:13` | 8.4 | warning | `Logger $logger = null` 改成 `?Logger $logger = null` | |
| 3 | `src/BookRepository.php:27` | 8.4 | warning | `mysqli_ping()` 已棄用，改成用 `SELECT 1` 之類的查詢檢查連線 | |
| 7 | `src/OrderExport.php:17` | 8.4 | warning | `fputcsv()` 要明確傳入 escape 參數。想維持原本行為就寫 `fputcsv($fh, $row, ',', '"', '\\')` | |
| 8 | `src/PaymentNotify.php:12` | 8.5 | warning | `curl_close()` 已棄用，直接刪掉這行就好 | |
| 10 | `src/PaymentNotify.php:25` | 8.5 | warning | 改用 `Pdo\Mysql::ATTR_INIT_COMMAND`。這個常數 8.4 以後才有，執行環境不能低於 8.4 | |
| 9 | `src/PaymentNotify.php:18` | 8.6 | warning | `is_integer()` 改成 `is_int()` | |
| 11 | `src/PaymentNotify.php:31` | 8.6 | warning | 改用 `spl_object_id()`。它回傳 int，但函式宣告回傳 string，要轉型：`(string) spl_object_id($event)` | |
| 12 | `src/PaymentNotify.php:39` | 8.6 | warning | ⚠️ **這裡現在就有 bug**：`finally` 裡的 `return []` 會蓋掉 try 的回傳值，所以 `loadGatewayConfig()` **現在永遠回傳空陣列**，讀不到金流設定。不管升不升級都建議修，改成用 `catch` 在失敗時才回傳 `[]` | |

## 規則偵測不到、要人工確認的變更

升到 8.3 的話要確認下面 5 項：
- 8.2：`str_split()` 對空字串改回傳空陣列；`strtolower()` 這類大小寫轉換不再受 locale 影響；`glob()` 在路徑全部被 open_basedir 擋住時改回傳空陣列。官方說明：https://www.php.net/manual/en/migration82.incompatible.php
- 8.3：對空字串或非數字字串用 `++` / `--` 已棄用；`range()` 有多項行為改變。官方說明：https://www.php.net/manual/en/migration83.deprecated.php 、 https://www.php.net/manual/en/migration83.incompatible.php

選 8.6 的話還要多確認 14 項，例如 session cookie 預設改成 HttpOnly / SameSite=Lax、`trim()` 也會去掉 `\f`、`??` 遇到魔術屬性時不再呼叫 `__get()` 等。你選定之後我再列完整清單。

## 注意事項

- 這份變更清單不是完整的，規則也可能漏掉寫法不同的程式，**升級後一定要跑測試**。
- Composer 套件本身的漏洞不在這次檢查範圍內，需要的話要另外查。
- 我還沒有改任何檔案。告訴我要升到哪一版，我就只改跟那一版相關的地方。`PaymentNotify.php:39` 那個 bug 要不要先修，也可以跟我說。
