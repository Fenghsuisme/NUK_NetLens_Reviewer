# node16_app — 預期結果（M2）

- 設定：`package.json` 的 `engines.node` 為 `16` → 以 16.0.0 評估
- 預期燈號：🔴 立即更新（Node.js 16 已停止維護；快照中 16.0.0 另有多個已知 CVE）
- 預期候選版本（2026-11-25 快照，只考慮 LTS 版本線）：穩健＝24.22.3（預設建議，要處理 6 處）、最新長期＝26.13.1（要處理 7 處）
- 以 `--no-runtime` 執行

## 故意埋入的衝突（7 個，皆在 16 → 26 區間內）

| # | 檔案:行 | 變更項目 | 生效版本 | 人工判斷 impact |
|---|---|---|---|---|
| 1 | src/server.js:7 | node24-url-parse（DEP0169，`url.parse()`） | 24 | warning |
| 2 | src/server.js:9 | node22-util-isarray（DEP0044） | 22 | warning |
| 3 | src/server.js:16 | node24-outgoingmessage-headers（DEP0066，`res._headers`） | 24 | breaks |
| 4 | src/server.js:21 | node23-util-is-removed（DEP0056，`util.isString()`） | 23 | breaks |
| 5 | src/storage.js:6 | node22-crypto-createcipher（DEP0106） | 22 | breaks |
| 6 | src/storage.js:13 | node24-fs-access-constants（DEP0176，`fs.R_OK`；v25 移除） | 24 | breaks |
| 7 | src/storage.js:22 | node25-fs-rmdir-recursive（DEP0147） | 25 | breaks |

人工判斷依據：1、2 在 26 仍可執行但發出棄用警告；3～7 在 26 已移除（End-of-Life），呼叫會丟出 TypeError、
或屬性變成 undefined 導致行為改變（6：`fs.R_OK` 為 undefined 時 accessSync 退回只檢查存在；7：非空目錄會丟 ENOTEMPTY）。

## 範圍外（不預期被抓到）

- src/storage.js:27 `new Buffer(text)`：DEP0005 自 v10 起就是執行期棄用，16 → 26 之間沒有新變化。
  依規格「只跑 目前版本 < introduced_in ≤ 建議版本 的規則」，不在檢查區間內。
  （規則 compat-node10-buffer-constructor 仍存在，從 v8 以下升級時會套用。）
