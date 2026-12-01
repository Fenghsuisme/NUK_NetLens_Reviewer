# 真實專案噪音基準 — 收窄前基線（供重跑對照）

- 日期：2026-09-22（收窄批次「之前」）
- 原始紀錄：`dataset/bench_real_projects_20260922_0421.md`
- 管道：scan.py（Semgrep 自訂+補強，未含官方 + CodeBERT），每專案上限 800 檔（超過隨機抽樣）
- 排除：測試/範例/文件/生成資產目錄、壓縮/bundle/vendor 檔、>200KB 檔

## 整體
- 掃描 10 專案、924,943 行
- **呈現密度 1.06 個/KLOC**（confirmed 432 + disputed 552 = 984）
- **模型過濾率 71%**（Semgrep A 類 ~3346 → 濾掉 2362）

## 每專案

| 專案 | 語言 | 掃描/總檔 | LOC | ✅ | 🔍 | ⚪ | /KLOC | 過濾率 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| keycloak | Java | 800/6098 | 91,235 | 20 | 21 | 85 | 0.45 | 67% |
| thingsboard | Java | 800/5561 | 85,332 | 28 | 20 | 135 | 0.56 | 74% |
| bagisto | PHP | 800/2555 | 100,719 | 53 | 11 | 110 | 0.64 | 63% |
| firefly-iii | PHP | 800/1658 | 98,008 | 68 | 4 | 110 | 0.73 | 60% |
| matomo | PHP | 800/2879 | 126,714 | 63 | 54 | 234 | 0.92 | 67% |
| saleor | Python | 800/2572 | 81,031 | 20 | 58 | 74 | 0.96 | 49% |
| Ghost | JS | 800/3475 | 76,069 | 32 | 50 | 174 | 1.08 | 68% |
| directus | TS | 800/3028 | 99,161 | 55 | 98 | 449 | 1.54 | 75% |
| nocodb | TS | 800/2219 | 144,646 | 84 | 191 | 922 | 1.90 | 77% |
| healthchecks | Python | 419/419 | 22,028 | 9 | 45 | 69 | 2.45 | 56% |
| **總計** | | | 924,943 | 432 | 552 | 2362 | **1.06** | 71% |

## 噪音來源（呈現 finding 前 14 名，佔 ~84%）

| 規則 | 數 | 收窄批次處理 |
|---|---|---|
| ts-prototype-pollution-cwe1321 | 205 | 停用 TS |
| ts-command-injection-cwe78 | 175 | 停用 TS |
| php-xss-echo-html | 113 | 排除 concat 中的轉義 |
| python-information-exposure-cwe200 | 94 | str() 限例外變數 |
| php-object-pollution-merge | 50 | revert 陣列 pattern |
| js-prototype-pollution-merge | 25 | 保留（無法乾淨收窄） |
| ts-xss-cross-site-scripting-cwe79 | 24 | 停用 TS |
| supplement-backdoor-auth-bypass-grant-js | 22 | 移除 next()/=true |
| java-hardcoded-credential-field | 20 | 排除欄位名值 |
| js-path-traversal | 18 | 保留（已收窄過） |
| php-sql-injection-cwe89 | 17 | 保留（觀察） |
| ts-path-traversal-cwe22 | 16 | 停用 TS |
| js-sqli-raw-template | 16 | 保留（觀察） |
| js-xss | 15 | 保留（觀察） |

## 關鍵結論
- 1.06/KLOC 卡在「可用門檻」（<1）邊緣；模型過濾 71% 是主要價值（無模型會是 ~3.6/KLOC）。
- 噪音高度集中於少數過寬規則，其中 **TS 規則佔 43%**（未評估語言）。
- 收窄批次預期把密度降到 ~0.3–0.4/KLOC（重跑驗證）。

## ⚠️ 這份 bench 量的是「噪音（FP 密度）」，不是「辨識率（recall）」
真實專案沒有漏洞標籤，無法得知「該抓的抓到沒」。辨識率需另用**有標籤**的資料集量（見下）。
