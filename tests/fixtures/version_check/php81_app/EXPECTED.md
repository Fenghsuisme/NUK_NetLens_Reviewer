# php81_app — 預期結果

- 設定：`composer.json` 的 `require.php` 為 `^8.1` → 以 8.1.0 評估（範圍最低版本）
- 預期燈號：🔴 立即更新
  - PHP2Shell：CVE-2026-109618、CVE-2026-109619（NVD：CVSS 9.8 / 9.2，CISA KEV 收錄）
  - 8.1 已於 2025-12-31 停止官方維護 → 沒有「最小變動」選項
- 預期候選版本（2026-11-25 快照）：穩健＝8.3.37（預設建議，要處理 4 處）、最新長期＝8.6.0（要處理 14 處、人工確認 19 項）
- 以 `--no-runtime` 執行（只看設定檔）

## 故意埋入的衝突（14 個）

| # | 檔案:行 | 變更項目 | 版本 | 人工判斷 impact |
|---|---|---|---|---|
| 1 | src/User.php:18 | php82-dynamic-properties（`$this->lastLogin` 未宣告） | 8.2 | warning |
| 2 | src/User.php:25 | php82-dollar-brace-interpolation（`"Hello ${name}"`） | 8.2 | warning |
| 3 | src/Export.php:9 | php82-utf8-encode-decode（`utf8_decode()`） | 8.2 | warning |
| 4 | src/Export.php:17 | php84-csv-escape-default（`fputcsv($fh, $row)`） | 8.4 | warning |
| 5 | src/Repository.php:14 | php84-implicit-nullable-param（`Logger $logger = null`） | 8.4 | warning |
| 6 | src/Repository.php:25 | php84-mysqli-ping-kill-refresh（`mysqli_ping()`） | 8.4 | warning |
| 7 | src/Repository.php:32 | php84-resource-to-object（`is_resource(odbc_connect(...))` 在 8.4 永遠為 false） | 8.4 | **breaks** |
| 8 | src/Legacy.php:9 | php83-get-class-no-args（`get_class()`） | 8.3 | warning |
| 9 | src/Legacy.php:15 | php84-trigger-error-e-user-error | 8.4 | warning |
| 10 | src/Http.php:11 | php85-resource-free-functions（`curl_close()`） | 8.5 | warning |
| 11 | src/Http.php:17 | php86-is-alias-functions（`is_integer()`） | 8.6 | warning |
| 12 | src/Http.php:24 | php85-pdo-driver-constants（`PDO::MYSQL_ATTR_INIT_COMMAND`） | 8.5 | warning |
| 13 | src/Http.php:30 | php86-spl-object-hash | 8.6 | warning |
| 14 | src/Http.php:38 | php86-return-in-finally | 8.6 | warning |

人工判斷依據：1～6、8～14 升級後仍可執行但產生 E_DEPRECATED（官方標示為 Deprecated）；
7 在 8.4 起 ODBC 函式回傳 `Odbc\Connection` 物件，`is_resource()` 回傳 false，函式會誤判連線失敗而回傳 null，行為改變。

## 不應被抓到的寫法（同專案內的反例）

- `src/User.php` 的 `$this->name`、`$this->email`（已宣告的屬性）
- `src/User.php` 的 `"User {$this->name} <{$this->email}>"`（新式插值）
- `src/Logger.php` 的 `$this->lines[] = ...`（已宣告）
