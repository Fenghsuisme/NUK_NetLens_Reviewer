# NetLens Reviewer

**程式上線前的兩道資安檢查，全程在本機執行。**

- **版本檢查（Lane A）**：找出 PHP／Node.js／Python 執行環境的已知漏洞（CVE、CISA KEV、停止維護），並評估升級到哪一版、要改幾處程式。
- **程式碼審查（Lane B）**：Semgrep 規則先定位可疑位置，CodeBERT 再判斷真假，濾掉誤報。支援 PHP、JavaScript、Java、Python。

> 核心概念：**規則負責選點，模型負責判斷。**

國立高雄大學資訊工程學系 畢業專題。

---

## 架構

```
                 ┌─ Lane A 第三方執行環境 ─────────────────────────────────┐
                 │  偵測版本 → 比對漏洞快照(NVD·KEV·EOL) → 相容性規則 → 升級建議 │
  專案資料夾 ──┤                                                         ├─→ 整合報告
                 │  Semgrep 規則定位 → 函式切片 → CodeBERT 分類 → 決策融合     │   report.html
                 └─ Lane B 第一方原始碼 ───────────────────────────────────┘   agent.json
```

報告分三種燈號：🔴 確認漏洞，立即處理｜🟡 建議複查｜⚪ 模型判斷為誤報，已過濾。
`agent.json` 給 AI 程式助理（例如 Claude Code）讀，形成「寫 → 掃 → 修 → 重掃」的迴圈。

## 成果

| 指標 | 數字 | 依據 |
|---|---|---|
| 每千行警報數 | 3.6 → 0.56（**−84%**） | 實測，10 個開源專案、約 64 萬行 |
| 規則警報中被 CodeBERT 判為誤報 | 63% | 同上 |
| 端到端偵測率 | **78.7%** | 自建標註測試集，2,742 筆、4 種語言 |
| 版本相容性衝突偵測 | **32 / 32**，乾淨專案誤報 0 | 自建測試專案（PHP 14、Node.js 7、Python 11） |
| OpenVINO INT8 吞吐量 | **3.9×**（3.0 → 11.8 函式／秒），模型 476 → 121 MB | 實測，Intel CPU |
| 量化前後判定一致 | 99.3%（274 個 finding 中 272 個不變） | 實測 |

## 目錄

| 路徑 | 內容 |
|---|---|
| `netlens_review/` | 整合檢查入口，一次跑 Lane A + Lane B，輸出 HTML 報告 |
| `version_check/` | Lane A：版本檢查、相容性規則、升級建議 |
| `scan.py`、`transport_layer.py` | Lane B：兩階段掃描管線與函式切片 |
| `rules/` | Semgrep 規則（四種語言） |
| `data/version_db/` | 漏洞資料快照（離線使用） |
| `expo_demo/` | 畢業專題展示範：杏安診所（虛構）、攻擊腳本、攤位選單 |
| `product_demo/` | 本機掃描器包裝與網頁介面 |
| `training/`、`eval/`、`tests/` | 模型訓練、評估與測試 |

## 使用

需要 Windows + Python 3.11。

```powershell
cd product_demo
setup_local.bat                       # 建立 .venv，安裝 Semgrep、OpenVINO、transformers（不需 PyTorch／GPU）
cd ..
product_demo\.venv\Scripts\python -m netlens_review <專案資料夾> --open
```

常用參數：`--lane a|b` 只跑一條線、`--target php=8.3,python=3.12` 指定升級目標、`--json` 輸出給 AI 助理的結果。
只跑版本檢查：`python -m version_check.cli <專案資料夾>`（詳見 `version_check/README.md`）。

> **模型權重沒有放在這個 repo**（`models/` 檔案太大）。Lane B 需要 `models/codebert_ov_int8/`（OpenVINO IR）；沒有模型時只能跑 Lane A。

## 專題展示範（杏安診所）

一個刻意埋了漏洞的診所掛號系統（PHP 8.1 前台 + Python 3.9 通知服務，資料全為虛構），用來示範完整流程：

**攻擊成功 → NetLens 檢查（🔴 4 個確認漏洞）→ 修復 → 🔴 0 → 同一個攻擊失效**

```powershell
cd expo_demo
setup_demo.bat      # 把示範專案複製到 %USERPROFILE%\NetLens_demo\xingan-clinic
start_clinic.bat    # 啟動網站 http://127.0.0.1:8780（PHP 在 WSL 執行）
preflight.bat       # 展前自檢
```

攻擊腳本 `attack.py` 只接受 `127.0.0.1`。流程與口白見 `expo_demo/DEMO_SCRIPT.md`。

## 限制

- 「缺少檢查型」漏洞（例如缺少授權檢查）偵測率較低（16.7–33.3%），因為規則難以定位「不存在的程式碼」。
- 大型專案整包掃描較慢（模型逐一推論），建議以模組為單位掃描。
- 漏洞資料為離線快照（目前 2026-11-25），需定期更新。
