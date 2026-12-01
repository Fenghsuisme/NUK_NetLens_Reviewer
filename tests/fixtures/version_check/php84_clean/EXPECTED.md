# php84_clean — 預期結果（量誤報用）

- 設定：`require.php` 為 `^8.4`，`config.platform.php` 釘選 8.4.28（2026-11-25 快照中 8.4 線的最新修補版）
- 預期燈號：🟢 正常（8.4 線仍受支援，8.4.28 沒有已知 CVE）
- 預期相容性命中：0
- 量誤報時以 `--compat-range 8.1:8.6` 強制跑全部 PHP 8.2～8.6 規則，預期仍為 0 個命中

程式刻意使用「看起來相近但合法」的寫法：
建構子屬性提升與 `?int` 屬性宣告、`"{$this->name}"` 插值、`?Logger $logger = null` 與 `Logger|null $logger = null`、
`fputcsv(..., '')` 明確傳入 escape、`static::class`、拋出例外取代 `E_USER_ERROR`、`Random\Randomizer`。
