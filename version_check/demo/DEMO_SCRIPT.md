# 版本檢查 Demo 腳本（畢業專題展）

> 這是版本檢查功能的示範腳本。漏洞掃描的主 demo 請看 `product_demo/DEMO_SCRIPT.md`，兩份可以串在一起用（見第六節）。
> 腳本裡的數字都來自 2026-11-25 的實際執行結果。快照更新後如果版本號變了，`preflight` 會提醒你同步修改。

---

## 一、事前準備（換電腦或展前一天做一次）

```powershell
cd C:\Users\train\train\NetLens\reviewer
$py = "$PWD\product_demo\.venv\Scripts\python.exe"
$proj = "$env:USERPROFILE\NetLens_demo\campus-bookshop"

& $py -m version_check.demo.setup_demo     # 建立示範專案 %USERPROFILE%\NetLens_demo\campus-bookshop
& $py -m version_check.demo.preflight      # 展前自檢；全部 ✓ 或只有 ! 就可以開場
```

- 示範專案「校園二手書市集」：學長姐 2022 年寫的 PHP 網站，`composer.json` 寫的是 `"php": "^8.1"`。
- skill 只裝在示範專案自己的 `.claude\skills` 裡，不會影響這台電腦的其他專案。
- 要更新漏洞資料時（需要網路），執行 `& $py -m version_check.db_sync`，之後再跑一次 `preflight`。

### 當天開場前 10 分鐘

| ☐ | 項目 | 原因 |
|---|---|---|
| ☐ | 執行 `preflight` | 檢查環境，同時讓 Semgrep 熱機，第一位觀眾不用等 |
| ☐ | 開兩個 **Windows Terminal** 分頁，字體放大到 20 以上：**NetLens 分頁**停在 `reviewer` 資料夾（並設定上面的 `$py`、`$proj`），**Claude 分頁**停在示範專案資料夾 | `-m version_check...` 必須在 `reviewer` 資料夾執行；cmd 會把 🔴 顯示成 `?` |
| ☐ | 在 Claude Code 分頁先執行 `claude` 並登入 | 避免現場才出現登入畫面 |
| ☐ | 準備手機熱點 | Claude 需要網路，NetLens 本身不需要 |
| ☐ | 打開 `backup\round1_answer.md`、`round2_answer.md`，放在背景 | 網路斷掉時的備案 |

### 每位觀眾看完

```powershell
& $py -m version_check.demo.reset_demo     # 程式回到初始狀態（只動示範專案）
```

Claude Code 裡輸入 `/clear` 清掉對話。

---

## 二、三種長度

| 版本 | 適合誰 | 長度 |
|---|---|---|
| A. 電梯版 | 路過的觀眾、家長 | 30 秒，只講第三節的 ① 和 ② |
| B. **完整版** | 有興趣的同學、老師 | 約 4 分鐘，第三節全部（其中約 3 分鐘在等 Claude，等待時照口白講） |
| C. 技術加演 | 資工老師、業界評審 | 完整版加第四節 |

---

## 三、完整版逐段腳本（約 4 分鐘）

### ① 情境（0:00–0:20）

用編輯器（VS Code 或記事本）打開，不要用 PowerShell 5.1 的 `Get-Content`，否則中文會變成亂碼（真的要用的話，加上 `-Encoding UTF8`）。

| 畫面 | 口白 |
|---|---|
| 示範專案的 `README.md`、`composer.json` | 「假設你接手了學長姐留下來的二手書網站，它還在系上的伺服器上跑。設定檔寫的是 PHP 8.1。**這樣安全嗎？**」 |

### ② NetLens 離線檢查（0:20–1:00）

先把 Wi-Fi 關掉（或指著已經斷線的網路圖示）。

```powershell
& $py -m version_check.cli $proj --no-runtime
```

| 畫面 | 口白 |
|---|---|
| 🔴 立即更新 | 「**紅燈。** 8.1 去年底已經停止維護，而且有 3 個漏洞已經被駭客實際用來攻擊。」 |
| 原因那一行 | 「這些資料來自美國 NVD 和 CISA 的已遭利用漏洞清單，存在本機。**剛剛網路是關著的。**」 |
| 候選版本表 | 「NetLens 不會叫你『升到最新版』就結束，而是列出選項：升 8.3 要改 **4 處**，升 8.6 要改 **14 處**。**升到哪一版由你決定。**」 |
| 往下捲到相容性檢查 | 「每一處都標出檔案、行號和官方說明。這些是我們依照官方遷移指南整理的 119 項變更、93 條規則找出來的。」 |

### ③ 交給 AI 助理判斷（1:00–2:00）

重新連上網路，切到 Claude Code 分頁，輸入：

```
我接手了學長姐留下來的這個網站，PHP 版本會不會太舊？要升級的話升到哪版、要改哪些地方？
```

等待約 50 秒，邊等邊講：

> 「現在很多人用 Claude、Cursor 這類 AI 助理寫程式。NetLens 做成它的 skill：**NetLens 負責查資料、找位置，判斷交給使用者自己的 AI。** NetLens 本身不呼叫任何 AI，也不連網。
> AI 拿到的是官方變更說明和程式片段，不是叫它憑印象回答，所以不會亂編版本細節。」

回答出來後，**依序指三個地方**：

| 指哪裡 | 口白 |
|---|---|
| 14 處的判斷表，`AccountingLink.php` 那列（breaks） | 「大部分只是棄用警告，但這一處升到 8.4 後**會直接壞掉**：會計系統的連線永遠回傳 null。」 |
| `PaymentNotify.php:39` 的說明 | 「它還發現一個**現在就存在的 bug**：金流設定永遠讀成空陣列，跟升級無關。」 |
| 最後一段「我還沒有改任何檔案」 | 「重點是，**它不會自己動手改**，要等你決定。」 |

### ④ 讓觀眾選版本，順便做資安檢查（2:00–4:00）★ 高潮

問觀眾：「**你會選 8.3 還是 8.6？**」

- 選 **8.3**（建議，約 2 分鐘）：
  ```
  好，升到 8.3。請只修 8.3 需要處理的地方，修完再用 NetLens 重跑一次 --target 8.3 確認。
  ```
  Claude 會做三件事，約 2 分鐘（2026-11-26 實測 118 秒）：
  1. 修改 4 處。
  2. 用 NetLens 重新檢查版本相容性。
  3. **自動**用 NetLens 漏洞掃描（`netlens-guard` skill）檢查剛改過的程式。

  等待時依畫面講：

  | 畫面出現 | 口白 |
  |---|---|
  | 開始改檔案（權限確認） | 「每個修改都要使用者同意，它不會自己偷改。」 |
  | 執行 `version_check` | 「改完它不是說『我改好了』就結束，而是叫 NetLens 重新檢查。」 |
  | 執行 `netlens-guard`／`netlens_check` | 「**這一步我們沒叫它做。** AI 改了程式，就可能改出新的漏洞，所以我們另一個 skill 規定：只要改過程式，交付前一定要用 NetLens 掃描一次。**版本檢查管的是 PHP 本身，漏洞掃描管的是你寫的程式，兩個會自己串起來。**」 |

  回答出來後指兩個地方：
  - 「**4 處 → 0 處**」：停兩秒，「只改這 4 處，其他 10 處是 8.4 之後才會遇到的，它沒有亂動。」
  - 資安檢查「紅燈 0、黃燈 0」：「改完的程式也沒有引入新的漏洞。」

  如果觀眾想看漏洞掃描抓到紅燈的樣子，可以接第六節的主 demo。
- 選 **8.6**：一樣請它修，但會改 14 處，再加上資安檢查，**還沒實測時間，估計 3 分鐘以上**。建議改口說：「8.6 要改 14 處，會比較久，我們先看 8.3 的版本。」如果觀眾堅持，等待時講第五節的 Q&A 題目。

最後在 NetLens 分頁跑一次：

```powershell
& $py -m version_check.cli $proj --no-runtime --target 8.3
```

證明數字不是 AI 自己說的，是 NetLens 重新檢查的結果。

### ⑤ 收尾（4:00–4:15）

> 「燈號告訴你**為什麼**要升級，候選版本讓你**自己選**，規則告訴你**改哪裡**，AI 幫你**判斷和修改**，最後 NetLens **再檢查一次相容性和漏洞**。（指海報）這些數字都來自我們自建的測試專案。」

---

## 四、技術加演（給資工老師、業界評審）

| 主題 | 怎麼示範 | 重點 |
|---|---|---|
| agent 模式的原始資料 | `& $py -m version_check.cli $proj --no-runtime --mode agent` | 給 AI 的是結構化 JSON：`instructions_for_agent`、官方變更說明、所在函式、分頁，AI 只負責判斷 |
| 規則和測試 | 打開 `rules/compat/php/` 任一條，再打開 `tests/compat/php/<規則>/` 的正例和反例 | 每條規則都有正例和反例；反引號規則的反例裡有 SQL 的 `` `users` ``，不會誤抓 |
| 不寫死 CVE | 打開 `data/version_db/snapshot_*.json` | CVE、修補版本都從快照讀，程式裡沒有寫死；`db_sync` 是唯一會連網的步驟 |
| 不只 PHP | `& $py -m version_check.cli tests\fixtures\version_check\node16_app --no-runtime`（Python 用 `python310_app`） | Node.js 只考慮 LTS 版本線；Python 3.10 也是紅燈 |
| 接在漏洞掃描前面 | `& $py scan.py <專案> --version-check --vc-no-runtime --no-model` | 先看執行環境，再看程式本身 |

以上指令都在 NetLens 分頁（`reviewer` 資料夾）執行。

---

## 五、出狀況時

| 狀況 | 處理 |
|---|---|
| 網路斷掉，Claude 不能用 | 第 ② 段照常（完全離線），③④ 改成打開 `backup\round1_answer.md`、`round2_answer.md`：「這是我們稍早實際跑的結果。」 |
| 第 ③ 段 Claude 超過 90 秒沒回應 | 先講「AI 助理是使用者自己的，速度取決於他用的服務」，再不行就切到備案 |
| 第 ④ 段超過 3 分鐘 | 正常是 2 分鐘左右。超過 3 分鐘就切到備案 `round2_answer.md`。注意：備案是 2026-11-25 錄的，那時還沒有自動資安檢查，要口頭補一句「現在它改完還會自動做資安檢查」 |
| 第 ④ 段沒有自動做資安檢查 | 確認 `%USERPROFILE%\.claude\skills\netlens-guard` 存在。如果還是沒做，直接輸入「請用 NetLens 做資安檢查」，效果一樣 |
| 示範專案多出 `.netlens_loop.json` | 這是 `netlens-guard` 的紀錄檔，`reset_demo` 會一起清掉 |
| Claude 跳出權限確認（要執行指令或改檔案） | **這是好事**，直接說：「每個動作都要經過使用者同意。」按允許 |
| Claude 的措辭和備案不一樣 | 正常，每次措辭都會不同。燈號、4 處／14 處、`AccountingLink` 會壞這幾點應該一致；不一致就以 NetLens 重跑的結果為準 |
| 終端機的 🔴 顯示成 `?` | 用的不是 Windows Terminal，換過去 |
| `preflight` 說示範專案有修改 | 執行 `reset_demo` |
| 掃描超過 30 秒 | 第一次跑 Semgrep 比較慢，開場前跑一次 `preflight` 熱機 |

---

## 六、和漏洞掃描主 demo 串接

主 demo（`product_demo/DEMO_SCRIPT.md`）講的是「**你寫的程式**有沒有漏洞」，這份講的是「**別人寫的那一層**（PHP、Node.js、Python 本身）有沒有漏洞」。串接時用這句轉場：

> 「剛剛修好的是我們自己寫的程式。但就算程式沒問題，跑在已經停止維護的 PHP 上，還是會被已知漏洞打穿。所以 NetLens 也會檢查執行環境。」

接著直接從第三節的 ② 開始，約 3.5 分鐘。

反方向也可以接：版本檢查第 ④ 段 Claude 自動跑 `netlens-guard` 時，觀眾如果想看「抓到漏洞是什麼樣子」，就轉到主 demo。

---

## 七、檔案

| 檔案 | 用途 |
|---|---|
| `template/campus-bookshop/` | 示範專案範本（不要直接在這裡示範，用 `setup_demo` 複製出去） |
| `expected.json` | 示範專案的預期結果，`preflight` 會用它比對 |
| `setup_demo.py`、`reset_demo.py`、`preflight.py` | 建立、還原、自檢 |
| `backup/round1_answer.md`、`round2_answer.md` | 2026-11-25 實際錄下的 Claude 回答（網路備案、海報截圖） |
| `backup/offline_report.txt`、`offline_report_after_fix.txt` | NetLens 離線報告（修改前、選 8.3 修改後） |
| `JUDGE_QA.md` | 評審和觀眾可能會問的問題 |
