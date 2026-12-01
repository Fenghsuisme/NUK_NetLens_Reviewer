# NetLens 使用者產品展示介面

依競賽企劃書四大核心功能製作的本機產品展示版：資安紅黃綠報告、AI 修復提示詞與重掃、個資法上線檢查清單、資安自主檢測紀錄。原有 `demo_console/` 是技術效能展示控制台，兩者用途不同；此介面獨立啟動，不改動原控制台。

## 啟動（本機掃描，不需網路）

第一次使用先雙擊 `setup_local.bat`，會在 `product_demo/.venv` 安裝 Semgrep、OpenVINO、transformers（不需 PyTorch／GPU）。
之後雙擊 `start_product_demo.bat` 即可；上台前用 `start_product_demo.bat --reset-demo` 清空展示紀錄。

```powershell
cd reviewer\product_demo
.venv\Scripts\python server.py            # 加 --reset-demo 重置、--no-browser 不開瀏覽器
```

伺服器啟動後會自動開啟瀏覽器 `http://[::1]:8766/`（IPv6 本機位址），並在背景預載 CodeBERT（OpenVINO INT8）。
掃描直接呼叫 `reviewer/scan.py` 的兩階段管線（見 `local_scanner.py`）；要改用遠端 MCP，設 `NETLENS_SCAN_BACKEND=mcp` 與 `NETLENS_MCP_URL`。
上台流程見 `DEMO_SCRIPT.md`。

## 功能

- 可上傳多個程式檔案直接掃描，或輸入需求，由已安裝的本機 Ollama 模型生成多檔專案。
- 在本機逐檔執行 NetLens 兩階段掃描，產生紅燈立即處理、黃燈建議檢查與無待處理項目的綠燈摘要；完整報告可列印或另存為 PDF。
- 每個 finding 可產生白話修復提示詞。也可選擇讓本機 Ollama 根據 findings 重新生成程式並自動交給 NetLens 重掃。
- 個資法上線檢查清單涵蓋資料最小化、存取權限、傳輸保護、保存刪除與事故應變。
- 實際掃描沒有待處理 finding 時，首頁顯示可取得資安自主檢測紀錄（有日期、範圍，90 天失效，不代表無漏洞）。
- Ollama 模型下拉選單會讀取本機已安裝模型。掃描支援 Python、JavaScript、PHP、Java。
- 展示企劃書中的免費檢測、單次健檢、守護方案、工作室、教育／通路、企業地端與專家複查方案。
- 方案選擇、掃描歷史與計費紀錄寫入使用者資料夾：Windows `%LOCALAPPDATA%\NetLens\product_demo\netlens_demo.sqlite3`，重新啟動後仍保留。若有舊版 `product_demo/data/netlens_demo.sqlite3`，首次啟動會自動搬入新位置。
- 首次啟動不會預先顯示掃描結果；報告只會在完成實際 NetLens 掃描後建立。

## 展示限制

計費表目前記錄展示訂單與選擇方案，**沒有連接金流，也不會實際扣款**。生成與修復使用本機 Ollama；掃描在本機執行，程式碼不會離開這台電腦。上傳程式不會在展示伺服器執行或保存。

資料庫是本機展示資料，勿用於正式客戶資料或正式收款。刪除 `%LOCALAPPDATA%\NetLens\product_demo\netlens_demo.sqlite3` 可重置展示紀錄。
