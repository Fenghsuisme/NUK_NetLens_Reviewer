# 真實專案噪音基準 — 收窄後 vs 收窄前

- 收窄後紀錄：`dataset/bench_real_projects_20260923_1854.md`（2026-09-23）
- 收窄前基線：`dataset/bench_analysis_baseline.md`（2026-09-22）
- 管道：scan.py 完整管道（Semgrep 自訂+補強，未含官方 + CodeBERT v7v8_safe）

## 整體

| 指標 | 收窄前 | 收窄後 |
|---|---|---|
| 呈現密度 | 1.06 /KLOC | **0.56 /KLOC（-47%）** |
| 呈現 finding（✅+🔍） | 984（432+552） | 357（217+140） |
| 模型過濾率 | 71% | 63%※ |
| 掃描 LOC | 924,943 | 640,485 |

※ 過濾率下降是因為最會被模型濾掉的 TS proto pollution 噪音整批消失（分母改變），非退步。
※ LOC 下降主因：TS 停用後 directus/nocodb 幾乎無檔可掃。

## 各專案密度（前 → 後）

| 專案 | 語言 | 前 | 後 |
|---|---|---|---|
| healthchecks | Python | 2.45 | 0.59 |
| saleor | Python | 0.96 | 0.33 |
| matomo | PHP | 0.92 | 0.59 |
| bagisto | PHP | 0.64 | 0.60 |
| firefly-iii | PHP | 0.73 | 0.71 |
| keycloak | Java | 0.45 | 0.29 |
| thingsboard | Java | 0.56 | 0.18 |
| Ghost | JS | 1.08 | 0.85 |
| directus | TS | 1.54 | n/a（TS 停用） |
| nocodb | TS | 1.90 | n/a（TS 停用，殘檔假象 12.72） |

**排除兩個 TS 專案（已停用、樣本過小為假象）後，8 個支援語言專案密度 ≈ 0.52/KLOC。**

## 規則層成效（前 → 後）

| 規則 | 前 | 後 | 收窄做法 |
|---|---|---|---|
| ts-*（proto/command/xss/path） | 420 | 0 | 停用未評估語言（TS/c#/c/cpp） |
| python-information-exposure-cwe200 | 94 | 15 | `str()` 限例外變數 |
| php-object-pollution-merge | 50 | ~0 | revert 陣列 pattern（無法與安全複製區分） |
| js-prototype-pollution-merge | 25 | <5 | 保留（真 proto 向量，無法乾淨收窄） |
| supplement-backdoor-auth-bypass-grant-js/py | 22+13 | 0 | 移除 next()/return True；py 加憑證 gate |
| java-hardcoded-credential-field | 20 | 13 | 排除欄位名值（access_token 等） |

## 收窄後仍在的前幾名（future work）

| 規則 | 後 | 狀態 |
|---|---|---|
| php-xss-echo-html | 113 | 未降——「echo 變數進 HTML、未在同句轉義」，真 XSS 與「在別處轉義」FP 混雜，需更深處理 |
| js-path-traversal | 33 | fs.* 殘留（path.join 已移除），再降需 taint、有召回風險 |
| backdoor-auth-bypass-header (js+php) | 23 | header 變體，與 grant 同型過寬，下一個收窄目標 |
| php-sql-injection | 21 | 放寬 sink 的代價，中等 |

## 結論
- 密度 1.06 → 0.56/KLOC，跨過「可實用」門檻（<1，理想 <0.5，8 專案已達 0.52）。
- 兩階段有效：純 Semgrep（模型前）約 3.6/KLOC → 模型過濾 63% → 0.56。
- ⚠️ 此為**誤報密度**，非辨識率；辨識率見 eval_e2e 逐類別（A 類端到端 78.7%）。
