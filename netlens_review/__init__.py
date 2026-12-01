"""NetLens Review：上線前整合檢查。

一次跑完海報圖 1 的兩條檢查線，產生一份整合報告：
  Lane A  第三方執行環境：版本風險（NVD / KEV / EOL）→ 相容性分析 → 升級決策
  Lane B  第一方原始碼：Semgrep 規則定位 → 函式切片 → CodeBERT 判斷 → 決策融合

    python -m netlens_review <專案資料夾>
"""

__version__ = "1.0.0"
