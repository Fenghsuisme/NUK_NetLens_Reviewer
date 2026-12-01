# C：模型重訓規劃（把過濾力從 52% 往上推）

## 為什麼要做

eval_clean 顯示**模型只濾掉 52.7% 的 semgrep 誤報**。兩階段「精確度靠模型」的承諾只兌現一半——這是「離實用還遠」的真正瓶頸，規則收窄已接近極限。要把殘留壓到個位數，主戰場在模型。

現行訓練腳本：`training/train_model_v7v8.py`，資料 `dataset/train_17_v7v8.csv`，`CodeDataset` 只做 tokenize（**未做 `_strip`/obfuscate**）。

---

## 三個根因（依投報排序）

### C1. 訓練/推論輸入格式不一致（D3，最高優先）

- **推論**餵的是 `extract_enclosing_function()` 抽出的**片段**（單一函式 + 最多 25 行 import 前綴），且經 `_strip_comments` 剝註解。
- **訓練**餵的是 CSV 的 `code` 欄——**需先確認是整檔還是片段**。

實測證據：片段管道比整檔對照低 4.3pp，報告推測「模型以完整函式訓練、對短片段格式不熟悉」。若訓練用整檔、推論餵片段，模型看到的是**沒見過的分布**，過濾力自然打折。

**先診斷**（在訓練環境）：
```bash
python3 -c "
import pandas as pd
df=pd.read_csv('dataset/train_17_v7v8.csv')
print('欄位:', list(df.columns))
print('label 分布:'); print(df.iloc[:,df.columns.get_loc('label') if 'label' in df.columns else -1].value_counts())
s=df['code'] if 'code' in df.columns else df.iloc[:,0]
print('code 平均行數:', s.str.count(chr(10)).mean(), '　中位數:', s.str.count(chr(10)).median())
print('含多個 def/function 的比例（整檔跡象）:', (s.str.count(r'\bdef |\bfunction ')>1).mean())
"
```

**修法**：重新產生訓練資料，把每筆漏洞樣本用 `extract_enclosing_function()` 抽成**片段**（與推論同一函式）、並套用**同一 `_strip_comments`**，讓訓練分布 = 推論分布。

### C2. 缺對抗性負樣本（hard negatives）

模型沒學會對「看起來可疑但安全」的碼說「正常」——所以濾不掉 semgrep 在安全碼上的誤報。現有 label 0 樣本若都是「明顯乾淨」的碼，模型只學到淺層特徵。

**修法**：把「安全但含敏感 sink」的樣本大量加進 label 0：
- 參數化查詢（`execute("...?", (x,))`）、PDO prepare、ORM
- `escapeshellarg`/`escapeshellcmd` 後的 exec、`shell=False` 的 subprocess
- `basename()`/`realpath()`+`startsWith` 檢查後的檔案操作
- `unserialize(..., ["allowed_classes"=>false])`、白名單驗證的上傳
- 帶 CSRF token 驗證的 POST handler、帶 ownership 檢查的查詢

來源：測試集現有 150 筆對抗 clean + `dataset_generate/` 擴增。目標讓 label 0 佔比與難度都提升。

**這是提升過濾力最直接的槓桿**——模型看過「這種形狀是安全的」才濾得掉。

### C3. 前處理對齊

訓練 `CodeDataset` 未做 `_strip_comments`（推論有做），且 `obfuscate.py` 目前不在 repo（`HAS_OBFUSCATE=False`）。三處要一致：
- 訓練、`scan.py` 推論、`eval_*` 評估，套用**同一套** `_strip` (+ obfuscate 若啟用)。
- 建議抽成共用 `preprocess(code, lang)`，三方 import，杜絕漂移（呼應 A1）。

---

## 執行順序與預期

1. **C1（片段對齊）** — 重生訓練資料為片段 + strip → 重訓 → 量片段管道是否逼近整檔（目標 +4pp）。
2. **C2（hard negatives）** — 擴增對抗 clean → 重訓 → 量 eval_clean 過濾率（目標 52% → 75%+）。
3. **C3（前處理對齊）** — 抽 `preprocess()` 共用。

**驗收**：`eval_clean` 過濾率明顯上升、殘留誤報率進個位數；`eval_e2e` 片段管道不降（理想上升）。

## 注意

- C 需在**訓練環境**執行（GPU + 資料生成管線），非本 repo 的無模型機。
- 每次重訓後跑 `eval_e2e --with-b -n 30`（召回）+ `eval_clean`（誤報）雙面驗證，避免只顧一邊。
- 保留舊模型，A/B 對照新舊過濾率再上線。

---

## 讀完實際訓練腳本後的具體發現（2026-09 更新）

管道：`Generate_train_by_cwe_lang.py`（LLM 生漏洞碼 1-16）→ `integrate_safe_dataset.py`
（safe_dataset 全標 label 0）→ `merge_17class{,_obfuscated}.py` → `train_model_v7v8.py`。

### P0：obfuscate 一致性 —— 已釐清，無問題 ✅（原疑慮排除）

由檔名證據確認：
- `merge_17class.py` → 產出 `train_17_v7v8.csv`（= `train_model_v7v8.py` 讀的檔），**不去語意化**。
- `merge_17class_obfuscated.py` → 產出**不同檔** `train_17_v7_obfuscated.csv`（舊 v7 實驗），才有 `_rename_functions`。

**所以 v7v8_safe 用「未去語意化」資料訓練**；推論端 `obfuscate.py` 不存在也不去語意化
→ **兩邊一致，目前評估數字有效，無隱藏落差。**

已修的 footgun：`scan.py` / `eval_e2e.py` 的 `OBFUSCATE_FUNCS` 原為 `True`（過時，描述 v6_2），
已改為 `False` 並註明——避免日後放回 `obfuscate.py` 時推論誤啟去語意化、反而與訓練不一致。

註：D3 的片段 vs 整檔落差（-4.3pp）**因此與 obfuscate 無關**，是純粹的「片段格式 vs 整檔」
或模型能力問題 → C1（片段對齊訓練資料）仍值得驗證。

### P1：hard negative 覆蓋不足（B 已實測封死信心門檻，這是 FP 唯一解）

`integrate_safe_dataset.py` 機制在（讀 `safe_dataset/CWE-xxx/` 全標 0），但涵蓋不夠——
eval_clean 顯示模型**自信地**把安全碼判成漏洞。

**已備好種子集**：`dataset_generate/gen_hard_negatives.py` → 產生 49 筆高品質 hard negative
（13 個 CWE × 4 語言，均衡），涵蓋 eval_clean「模型濾不掉」清單的安全形狀：
path.join+basename+邊界檢查、參數化/ORM 查詢、escapeshellarg/execFile、轉義輸出/DOMPurify、
帶 CSRF token 的 POST handler、副檔名/MIME 白名單上傳、allowlist SSRF、帶授權檢查的刪除、
帶 ownership 的查詢、env 讀密碼、過濾危險 key 的合併等。已驗證與 `integrate_safe_dataset.py` 相容。

**整合步驟（訓練機）**：
```bash
python dataset_generate/gen_hard_negatives.py            # 產生 dataset/hard_negatives/CWE-*/
# 把 integrate_safe_dataset.py 的 SAFE_DATASET_ROOT 指向 dataset/hard_negatives
# （或把 CWE-*/ 內容複製進既有 safe_dataset/），然後：
python training/integrate_safe_dataset.py
python training/merge_17class.py
python training/train_model_v7v8.py
```

**擴量（種子 49 筆不足以推動數千筆訓練集，需放大）**：用同樣「安全形狀」的 prompt
交給 `dataset_generate/Generate_train_by_cwe_lang.py` 的 LLM（qwen2.5-coder 等）大量生成——
關鍵是 prompt 要明確要求「產生**安全版**：有驗證/轉義/參數化/token/白名單」，並標 label 0。
目標：每個高 FP 的 CWE 各數百筆，與正類樣本量級相當，模型才學得到「這種形狀是安全的」。

### P2：訓練腳本已改（本次 commit）

`train_model_v7v8.py` 已加：
- **類別加權**（sqrt 反頻率，`USE_CLASS_WEIGHTS`）——弱勢類別（資料外洩/IDOR/權限）
  與 label 0 提權，緩解不平衡。
- **macro-F1** 納入 metrics 且作為 `metric_for_best_model`——選 epoch 時弱類才算數。
這兩項對弱勢**正類**有幫助；但 **FP 的根治仍是 P1（資料）**，加權只是輔助、過猛會傷召回。

### 執行順序（訓練機）

1. **P0 先查**（obfuscate 一致性）——不先解決，後面重訓的數字都不可信。
2. **P1**（擴 safe_dataset）——FP 的真正解。
3. 用改好的 `train_model_v7v8.py` 重訓，`eval_clean` 看過濾率是否從 ~49% 上升、
   `eval_e2e` 看弱勢類別 macro-F1 與召回。
