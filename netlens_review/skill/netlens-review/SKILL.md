---
name: netlens-review
description: NetLens 上線前整合檢查。使用者要上線、部署、交付、要求資安檢查或掃描漏洞、問執行環境（PHP / Python / Node.js）版本是否過舊或該升到哪一版時使用；寫了或改了 PHP / Python / JavaScript / Java 程式、準備說「完成了」之前也必須使用。One local run covers both lanes — runtime version risk + upgrade compatibility (NVD/KEV/EOL snapshot + Semgrep) and first-party code review (Semgrep + CodeBERT) — and produces a clickable HTML report.
---

# NetLens 上線前整合檢查

NetLens 一次跑兩條檢查線，全程在這台電腦執行、不連網：

- **Lane A 第三方執行環境**：偵測每個子專案的 PHP / Python / Node.js 版本 → 比對本地快照
  （endoflife.date、NVD、CISA KEV）給燈號 → 列出候選升級版本 → 用依官方遷移指南寫的規則找出升級會受影響的程式。
  **影響判斷交給你**（你就是海報上的「衝突評估」那一格）。
- **Lane B 第一方原始碼**：Semgrep 規則定位 → 抽出所在函式 → CodeBERT 判斷真假 → 融合成
  確認漏洞／建議複查／已過濾三層。

## 怎麼跑

在任何資料夾都可以執行，第一個參數是專案資料夾：

```bash
cd "{{REVIEWER}}" && "{{PYTHON}}" -m netlens_review "<專案資料夾>" --reset   # 這個任務的第一輪
cd "{{REVIEWER}}" && "{{PYTHON}}" -m netlens_review "<專案資料夾>"           # 修改後的每一輪
```

- 約 1 分鐘（第一次載入模型約 15 秒）。執行時間超過 2 分鐘是正常的上限，**不要中途中斷**。
- 使用者選了升級目標後加 `--target php=8.3,python=3.12`（只寫有選的語言）。
- 跑完讀 `<專案資料夾>/.netlens/agent.json`（用 Read 工具），所有數字以它為準。
  人看的整合報告在 `.netlens/report.html`，可以點開每一項看函式切片與模型判斷。
- 最後一行是 `verdict:`，只看 Lane B 的確認漏洞：`CLEAN` / `CONTINUE` / `STOP_NOPROGRESS` / `STOP_MAXROUNDS`。

## 第一次回報（還沒改任何檔案）

用工程師看得懂、但不囉嗦的方式回報，順序固定：

1. **一句話結論**：例如「還不能上線：4 個確認漏洞，兩個執行環境都是紅燈。」
2. **Lane B 表格**：確認漏洞逐列（類別、`檔案:行`、一句話說明會被怎麼攻擊）。
   建議複查（tier=review）**逐一讀程式判斷**是真漏洞還是誤報，寫出理由（指出第幾行、為什麼）。
   已過濾的只說數量，不用列。
3. **Lane A**：每個子專案一行燈號與原因（KEV、停止維護日期），附快照日期 `db_date`；
   候選版本整理成表格（版本、支援到期日、要改幾處、仍受影響的 CVE），標出預設建議；
   逐一判斷 `hits` 的影響：breaks / warning / none，**只根據 change 說明與 snippet**，不要憑印象編版本細節。
4. **報告位置**：`.netlens/report.html`。
5. **問使用者兩件事，然後停下來等回答**：要不要修 Lane B 的漏洞？執行環境要升到哪一版？

## 使用者同意後：修 → 再掃 → 直到 CLEAN

- **漏洞**：只修確認漏洞，以及你判斷為真漏洞的複查項。常見正確修法：
  SQL 用參數化查詢；檔案路徑先 `basename`／正規化，再確認仍在允許的資料夾內；系統指令不經 shell，改用參數陣列；
  金鑰只從環境變數讀取、**不留預設值**，並提醒使用者已曝光的金鑰要作廢重發。
- **升級**：只改與使用者所選目標版本相關的位置（`hit.introduced_in` ≤ 目標版本線），
  同時更新版本設定（composer.json、.python-version、pyproject.toml、Dockerfile）。
- 判斷是誤報的項目**不要動**，在回報裡說明理由。
- 修完重跑（不要加 `--reset`），依 verdict 行動：`CONTINUE` 繼續修；
  `STOP_*` 停止，把剩下的項目和你的判斷交給使用者。
- 原本的功能要保留：函式簽名、回傳格式、路由都不要改。

## 最後回報

- 紅燈變化（`history`，例如 `4 → 0`）、`resolved_since_last_round` 列出修好的項目。
- 執行環境：升到哪一版、改了哪幾處；升級後仍受影響的 CVE 照實說。
- 還沒處理的複查項與你的判斷。
- `.netlens/report.html` 的位置。
- 一句提醒：NetLens 是輔助檢測，不保證沒有漏洞；升級後要跑測試。

## 不可以做的事

- 未經使用者同意，不要修改任何檔案、不要升級執行環境。
- 不要為了讓警告消失而改正常的程式，也不要刪掉規則或掃描設定。
- 測試時若啟動了伺服器，只能用它自己的 PID 關掉。**絕對不要**用 `taskkill /IM python.exe`、`taskkill /IM php.exe`、
  `pkill python`、`wsl --shutdown` 之類一次關掉所有程序的指令：這台電腦上的示範網站和 NetLens 都正在執行。
- 不要說「已經完全安全」。
