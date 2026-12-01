# 交接：版本檢查模組＋畢業專題展準備

> 整理日期：2026-11-25。分支 `feature/version-check`，**尚未 push**。
> 接手的人先讀這份，再依需要看下面列出的文件。

---

## 0. 一句話現況

版本檢查（PHP / Node.js / Python）已經全部做完並測試通過，包括候選升級版本、agent 模式（交給使用者自己的 Claude 判斷）和 Claude Code skill。展覽示範套件和海報資料也準備好了。**剩下的工作是統一海報數字、在 B70 上重跑 AI 模式、排練 demo，以及決定要推到哪個遠端。**

---

## 1. Git 狀態

| 項目 | 內容 |
|---|---|
| 分支 | `feature/version-check`，從 `feat/openvino-intel`（`b9d552a`，已在 `research` 遠端）分出來 |
| 新增 commit | 10 個，`c701e0f` 到 `7d779fa` |
| push | **還沒有**。 |
| 沒 commit 的東西 | `product_demo/` 底下的修改和新檔（`JUDGE_QA.md`、`DEMO_SCRIPT.md`、`netlens-guard` skill 等）是使用者自己的工作，**這個分支刻意沒有包含**。其中 `product_demo/JUDGE_QA.md` 在 2026-11-25 依使用者要求刪掉了「每次檢測約 0.9 元」 |

**push 注意事項**
- 應該推到 **`research`**（NetLens_Research，私有）：`git push research feature/version-check`。
- **不要推到 `origin`**：比 `origin/main` 多出 97 個 commit，包含測試集、訓練資料和內部筆記。公開 repo 的 main 已經重寫過（見 `HANDOFF_ASUS.md`）。
- 要公開的內容，另外整理到 `release/openvino-intel`。

| commit | 內容 |
|---|---|
| `c701e0f` | M1：PHP 全流程（偵測、快照比對、相容性規則、AI／手動報告） |
| `004a2ae` | M2：加入 Node.js、Python |
| `645e7a5` | M3：`scan.py --version-check` |
| `7b26ce7` | 移除測試專案裡提示答案的註解 |
| `b09ca0d` | 給 LLM 的片段改成整個所在函式 |
| `922c001` | 候選升級版本讓使用者選；新增 agent 模式、skill、MCP 工具 |
| `b46574c` | 補齊 PHP 8.5／8.6、Python 3.15 的變更項目與規則 |
| `3136277` | 修正 Windows cp950 終端機遇到 🔴 會當掉 |
| `bd2e7a9` | 展覽示範套件、海報資料包 |
| `7d779fa` | 海報資料補上 8.9% 的出處 |

---

## 2. 做了什麼

**版本檢查（`reviewer/version_check/`）**
- 從設定檔、Dockerfile 偵測版本，也可以加 runtime 量實際版本。
- 比對本地快照（endoflife.date、NVD、CISA KEV）給紅黃綠燈。**掃描時不連網**，只有 `db_sync` 會連網。
- 候選版本：最小變動、穩健（剩 ≥ 12 個月支援）、最新長期、自訂（`--target`），每個選項都算出要改幾處。
- 相容性規則 93 條（PHP 43、Node.js 13、Python 37），每條都有正例和反例測試。
- 三種模式：
  - `manual`：只列出位置。
  - `ai`：NetLens 呼叫 LLM（本地 vLLM／OpenVINO；要用雲端必須明確指定）。
  - `agent`：輸出 JSON 給使用者自己的 AI 助理判斷。
- 接入點：
  - CLI
  - `scan.py --version-check`
  - Claude Code skill：`python -m version_check.install_skill`
  - MCP 工具：`core/mcp_api.py` 的 `check_runtime_versions`

**展覽示範（`reviewer/version_check/demo/`）**
- 示範專案「校園二手書市集」：已經建好在 `C:\Users\train\NetLens_demo\campus-bookshop`。
- 腳本：`setup_demo`、`reset_demo`、`preflight`。
- 講稿 `DEMO_SCRIPT.md`、問答 `JUDGE_QA.md`。
- 網路備案 `backup/`：2026-11-25 實際錄下的 Claude 回答和離線報告。

**海報（`reviewer/docs/POSTER_DATA.md`）**
- 整個 reviewer 的數字，每個都附來源和性質（實測／估算／自建），第 9 節列出各文件之間對不上的數字。

---

## 3. 常用指令（PowerShell，在 `reviewer` 資料夾）

```powershell
$py = "$PWD\product_demo\.venv\Scripts\python.exe"

# 測試
& $py -m unittest discover -s tests/version_check        # 45 個
& $py tests/compat/run_rule_tests.py                      # 93 條
& $py tests/fixtures/version_check/evaluate.py            # 4 個測試專案驗收

# 使用
& $py -m version_check.cli <專案> --no-runtime                    # 報告
& $py -m version_check.cli <專案> --no-runtime --target 8.3       # 指定目標
& $py -m version_check.cli <專案> --no-runtime --mode agent       # 給 AI 助理的 JSON
& $py -m version_check.db_sync                                     # 更新快照（會連網）

# 展覽
& $py -m version_check.demo.setup_demo [--force]
& $py -m version_check.demo.preflight [--offline]
& $py -m version_check.demo.reset_demo
```

---

## 4. 待辦（依優先順序）

| # | 事項 | 說明 |
|---|---|---|
| 1 | **統一海報數字** | `POSTER_DATA.md` 第 9 節。最重要的一點：8.9%（誤濾真漏洞）和 78.7%（偵測率）來自**不同次評估**，8.9% 那次的偵測率是 75.3%。要一起用的話，重跑 `eval/eval_e2e.py`（需要 torch 和模型，`product_demo/.venv` 沒有 torch，要在 WSL 跑） |
| 2 | **展前更新快照** | `db_sync` 之後跑 `preflight`。版本號變了的話，`preflight` 會提醒同步修改講稿 |
| 3 | **排練 demo** | 照 `DEMO_SCRIPT.md` 完整跑一次。「升到 8.6」那條路線**還沒實測時間** |
| 4 | **核對 Python 3.15 資料** | 3.15 的「Removed／Porting」段落是依官方頁面的摘要整理的，沒有逐字核對。每一項都附了官方連結，展前請對照一次 |
| 5 | **B70 上重跑 AI 模式** | 埋入的問題擴充到 32 個之後還沒重跑。舊的 23/24 不能再引用。指令：`python tests/fixtures/version_check/evaluate.py --mode ai --llm local_vllm --llm-base-url http://<B70>:8000/v1 --llm-model <模型>` |
| 6 | 決定 push 目標 | 見第 1 節，建議推到 `research` |
| 7 | （選做）和 `netlens-guard` 整合 | 讓漏洞掃描的 skill 也順便檢查版本。`netlens-guard` 在 `product_demo/skill/`，是使用者還沒 commit 的工作，**改之前先問** |
| 8 | （選做）skill 裝到全域 | 目前只裝在示範專案裡。要全域使用：`& $py -m version_check.install_skill` |

---

## 5. 已知問題與地雷

- **`core/mcp_api.py` 無法 import**：之前就有的問題，裝的 `mcp` 套件是 2.x。`check_runtime_versions` 本身用替代的 FastMCP 測過可以運作。所以目前以 skill 為主。
- **Windows 終端機**：用 Windows Terminal。cmd 或輸出被導向時，🔴、≥ 等符號會變成 `?`。`scan.py` 已經改成不會當掉，但顯示仍會跑掉。
- **Semgrep 的 `.semgrepignore` 會略過 `tests/`**：`compat.py` 一律加上 `--x-ignore-semgrepignore-files`。
- **`scan.py` 的程式碼審查部分**：`product_demo/.venv` 沒有 torch，要加 `--no-model`，或用有 torch 的環境（WSL）。
- **autocrlf=true**：檔案在 Windows 上會被轉成 CRLF，不影響行號。git 操作統一用 Windows 的 git，不要在 WSL 對 `/mnt/c` 下 git 指令。
- **版本檢查的偵測數字都來自自建測試專案**。對外一律註明：「以上數字來自自建測試專案，不是真實專案。」

---

## 6. 文件索引

| 要找什麼 | 看哪裡 |
|---|---|
| 版本檢查的設計與用法 | `reviewer/version_check/README.md` |
| 測試專案的預期結果 | `reviewer/tests/fixtures/version_check/*/EXPECTED.md` |
| 展覽 demo | `reviewer/version_check/demo/DEMO_SCRIPT.md`、`JUDGE_QA.md` |
| 海報數字 | `reviewer/docs/POSTER_DATA.md` |
| 漏洞掃描、OpenVINO、比賽的交接 | `HANDOFF_ASUS.md`、`ASUS_STAGE2_TODO.md`（repo 根目錄，未追蹤） |
| 漏洞掃描主 demo | `reviewer/product_demo/DEMO_SCRIPT.md`、`JUDGE_QA.md`（未 commit） |
