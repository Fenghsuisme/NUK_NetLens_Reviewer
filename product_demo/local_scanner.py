"""本機 NetLens 掃描器：直接呼叫 reviewer/scan.py 的兩階段管線（Semgrep + CodeBERT/OpenVINO）。

不需要 MCP / 遠端 API。模型與 tokenizer 皆從 reviewer/models/codebert_ov_int8 載入，
Semgrep 只使用 reviewer/rules 下的本機規則，因此可完全離線執行。
"""
from __future__ import annotations

import os
import sys
import threading
import time
from pathlib import Path

PRODUCT_DIR = Path(__file__).resolve().parent
REVIEWER_DIR = PRODUCT_DIR.parent

# transport_layer 的補強規則使用相對路徑 "rules/..."，必須以 reviewer/ 為工作目錄。
os.chdir(REVIEWER_DIR)
if str(REVIEWER_DIR) not in sys.path:
    sys.path.insert(0, str(REVIEWER_DIR))
# venv 未啟用時 semgrep 不在 PATH；把目前 Python 的 Scripts 目錄放到最前面。
_scripts = Path(sys.executable).parent
os.environ["PATH"] = str(_scripts) + os.pathsep + os.environ.get("PATH", "")
os.environ.setdefault("PYTHONIOENCODING", "utf-8")
# 完全離線：不讓 Semgrep 連網檢查新版本或送出使用統計
os.environ.setdefault("SEMGREP_ENABLE_VERSION_CHECK", "0")
os.environ.setdefault("SEMGREP_SEND_METRICS", "off")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")

LANGUAGE_BY_EXT = {".py": "python", ".js": "javascript", ".jsx": "javascript",
                   ".php": "php", ".java": "java"}
SUPPORTED_EXTENSIONS = set(LANGUAGE_BY_EXT)
# 官方 p/security-audit 需要連網下載規則；展示預設關閉，設 NETLENS_OFFICIAL_RULES=1 開啟。
WITH_OFFICIAL = os.environ.get("NETLENS_OFFICIAL_RULES") == "1"
LOW_TRUST = {"csrf", "idor", "broken_access_control", "data_exfiltration", "ssrf"}

# 白話說明：給非資安背景使用者看的影響與修復方向。
PLAIN = {
    "sql_injection": ("攻擊者可在輸入欄位夾帶 SQL 指令，讀取、竄改或刪除整個資料庫，包含會員個資。",
                      "改用參數化查詢（prepared statement / placeholder），不要用字串拼接或 f-string 組 SQL。"),
    "command_injection": ("攻擊者可讓伺服器執行任意系統指令，等同取得主機控制權。",
                          "避免把使用者輸入放進 shell 指令；改用參數陣列呼叫（shell=False）並以白名單檢查輸入。"),
    "code_execution": ("使用者輸入被當成程式執行，攻擊者可直接在伺服器上跑任意程式。",
                       "移除 eval/exec 類用法，改用明確的資料解析（例如 json.loads）或白名單對應。"),
    "xss": ("攻擊者可在頁面植入惡意腳本，竊取登入狀態或冒用使用者身分操作。",
            "輸出到 HTML 前做跳脫；前端用 textContent 取代 innerHTML，或使用框架內建的安全綁定。"),
    "hardcoded_secret": ("密碼或金鑰寫死在程式碼中，只要原始碼外流（如上傳 GitHub），帳號就會被盜用。",
                         "改由環境變數或密鑰管理服務讀取，並立即更換已曝光的密碼。"),
    "path_traversal": ("攻擊者可用 ../ 讀取或覆寫伺服器上的任意檔案，例如設定檔與密碼檔。",
                       "只接受檔名、以白名單或 basename 正規化路徑，並確認最終路徑仍位於允許的資料夾內。"),
    "file_upload": ("未限制的上傳可能讓攻擊者上傳可執行的網頁木馬，進而控制網站。",
                    "在伺服器端檢查副檔名與檔案類型白名單、重新命名檔案，並存放在不可執行的目錄。"),
    "insecure_deserialization": ("反序列化不可信資料可能讓攻擊者執行任意程式。",
                                 "不要反序列化使用者提供的資料；改用 JSON 等純資料格式並驗證欄位。"),
    "weak_cryptography": ("使用過時或強度不足的加密／雜湊，資料可能被破解。",
                          "密碼請用 bcrypt/argon2，加密請用 AES-GCM 等現代演算法。"),
    "ssrf": ("攻擊者可讓伺服器代為連線內部網路，存取原本不對外的服務。",
             "限制可連線的網域白名單，並阻擋內網與雲端 metadata 位址。"),
    "csrf": ("攻擊者可誘使已登入的使用者在不知情下送出操作（如改密碼、轉帳）。",
             "對修改資料的請求加入 CSRF token，並設定 SameSite cookie。"),
    "idor": ("只要改網址中的編號就能看到別人的資料。",
             "每次存取資料都要在伺服器端確認該資料屬於目前登入的使用者。"),
    "broken_access_control": ("缺少權限檢查，未授權的人可能使用管理功能。",
                              "在伺服器端為每個敏感路由加上登入與角色檢查。"),
    "data_exfiltration": ("程式可能把敏感資料送到外部位置。",
                          "確認外送資料的目的地與內容是否必要，移除不必要的外傳。"),
    "malicious_import": ("引用了已知惡意或疑似仿冒（typosquatting）的套件，安裝即可能被植入後門。",
                         "移除該套件，改用官方正確名稱的套件並鎖定版本。"),
    "backdoor": ("程式中疑似存在隱藏的後門邏輯。", "移除可疑程式碼並檢查來源與提交紀錄。"),
    "prototype_pollution": ("攻擊者可污染 JavaScript 物件原型，改變程式行為。",
                            "合併物件時過濾 __proto__、constructor、prototype 等鍵，或使用 Object.create(null)。"),
}
LAW_NOTE = "若涉及個人資料，依個資法須採取適當安全措施，外洩時可能需通報並負賠償責任。"

_lock = threading.Lock()
_scanner = None
_load_error: str | None = None
_status = {"state": "idle", "detail": "尚未載入"}


def status() -> dict:
    return dict(_status, error=_load_error)


def _semgrep_probe(cmd: list[str]) -> bool:
    """實際跑一次極小的掃描；只看 --version 測不出 semgrep-core.exe 被封鎖。"""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "probe.py"
        src.write_text("eval(x)" + chr(10), encoding="utf-8")
        try:
            proc = subprocess.run(cmd + ["-e", "eval(...)", "--lang", "python", "--json", "--quiet", str(src)],
                                  capture_output=True, timeout=120)
        except Exception:
            return False
        return proc.returncode == 0 and b'"results"' in proc.stdout


def _ensure_semgrep_runs() -> None:
    """Windows「智慧型應用程式控制」可能封鎖 semgrep-core.exe（WinError 4551）；封鎖時改用 WSL 內的 Semgrep。"""
    import transport_layer
    if os.environ.get("NETLENS_SEMGREP_WSL") != "1" and _semgrep_probe(transport_layer._SEMGREP_CMD):
        return
    fallback = [sys.executable, str(PRODUCT_DIR / "semgrep_wsl.py")]
    if os.name == "nt" and _semgrep_probe(fallback):
        transport_layer._SEMGREP_CMD = fallback
        print("[product-demo] Windows 封鎖了 semgrep-core.exe，已改用 WSL 內的 Semgrep。", flush=True)
        return
    raise RuntimeError("Semgrep 無法執行（可能被 Windows 智慧型應用程式控制封鎖），WSL 備援也無法使用。")


def _build_scanner():
    import scan
    from transformers import AutoTokenizer
    from core.ov_backend import OVCodeBERT
    from transport_layer import _detect_semgrep_cmd
    _detect_semgrep_cmd()
    _ensure_semgrep_runs()
    s = scan.Scanner(use_model=False, with_official=WITH_OFFICIAL)
    s.backend, s.ov_device = "openvino", "CPU"
    s.model = OVCodeBERT(str(REVIEWER_DIR / scan.OV_MODEL_DIR), "CPU")
    # tokenizer 隨模型一起存放，不需連網下載 microsoft/codebert-base。
    s.tok = AutoTokenizer.from_pretrained(str(REVIEWER_DIR / scan.OV_MODEL_DIR))
    s.model_path, s.model_kind = scan.OV_MODEL_DIR, "OpenVINO IR"
    return s


def get_scanner():
    global _scanner, _load_error
    if _scanner is not None:
        return _scanner
    with _lock:
        if _scanner is None:
            _status.update(state="loading", detail="載入 CodeBERT（OpenVINO）與 Semgrep 規則")
            try:
                started = time.time()
                _scanner = _build_scanner()
                _load_error = None
                _status.update(state="ready", detail=f"已就緒（{_scanner.model.device}，載入 {time.time() - started:.1f} 秒）")
            except Exception as exc:  # noqa: BLE001 - 回報給 UI
                _load_error = f"{type(exc).__name__}: {exc}"
                _status.update(state="error", detail="本機掃描器載入失敗")
                raise RuntimeError(f"本機 NetLens 掃描器無法啟動：{_load_error}") from exc
    return _scanner


def warm_up() -> None:
    """背景預載模型，並用一小段程式碼讓 Semgrep 先跑過一次。"""
    try:
        get_scanner().scan_code("def f(x):\n    return x\n", "python", "warmup.py")
    except Exception as exc:  # noqa: BLE001
        print(f"[product-demo] 本機掃描器預載失敗：{exc}", flush=True)
        return
    print(f"[product-demo] 本機掃描器 {_status['detail']}", flush=True)


def _plain(category: str) -> tuple[str, str]:
    return PLAIN.get(category, ("NetLens 偵測到可能的安全風險，請檢查此程式位置。",
                                "依此類別採用該語言的安全 API 修正，修正後重新掃描確認。"))


def scan_files(files: list[dict]) -> tuple[list[dict], list[dict]]:
    """files: [{"name", "content"}] → (findings, per_file_summary)。findings 已轉成產品介面格式。"""
    scanner = get_scanner()
    findings, per_file = [], []
    for item in files:
        name = item["name"]
        language = LANGUAGE_BY_EXT.get(Path(name).suffix.lower())
        if not language:
            continue
        with _lock:  # Scanner 內部的 OpenVINO infer request 不可同時使用
            result = scanner.scan_code(item["content"], language, name)
        confirmed_lines = {r["line"] for r in result["confirmed"]}
        rows = [(r, "confirmed") for r in result["confirmed"]]
        rows += [(r, "disputed") for r in result["disputed"] if r["line"] not in confirmed_lines]
        for r, verdict in rows:
            category = r.get("engine_category") or ""
            title = r.get("engine_category_zh") or category or "NetLens finding"
            critical = verdict == "confirmed" and category not in LOW_TRUST
            impact, fix = _plain(category)
            if verdict == "disputed":
                impact = (f"規則判定為「{title}」，模型判定為「{r.get('model_name')}」，兩者不一致，建議人工確認。"
                          + impact)
            conf = r.get("model_conf")
            findings.append({
                "severity": "critical" if critical else "warning",
                "title": title if critical else f"{title}（建議人工複查）",
                "file": name, "line": r.get("line", 0),
                "category": r.get("engine_cwe") or category,
                "impact": impact, "law": LAW_NOTE, "fix": fix,
                "evidence": (r.get("snippet") or "").strip()[:600],
                "source": "Semgrep + CodeBERT" if verdict == "confirmed" else "Semgrep（模型意見不同）",
                "confidence": round(conf, 4) if conf is not None else None,
            })
        for r in result["engine_only"]:
            category = r.get("category") or ""
            impact, fix = _plain(category)
            findings.append({
                "severity": "warning", "title": r.get("category_zh") or category or "規則偵測",
                "file": name, "line": r.get("line", 0), "category": r.get("cwe") or category,
                "impact": impact, "law": LAW_NOTE, "fix": fix, "evidence": r.get("message", ""),
                "source": "Semgrep 規則", "confidence": None,
            })
        hits = []
        for r in result["confirmed"] + result["disputed"] + result["filtered"]:
            conf = r.get("model_conf")
            hits.append({"line": r.get("line", 0), "rule": (r.get("engine_rule") or "").split(".")[-1],
                         "category": r.get("engine_category_zh") or r.get("engine_category") or "",
                         "model": r.get("model_name"), "confidence": round(conf, 4) if conf is not None else None,
                         "verdict": r.get("verdict"), "reason": r.get("filter_reason")})
        for r in result["engine_only"]:
            hits.append({"line": r.get("line", 0), "rule": "rule-only", "category": r.get("category_zh") or "",
                         "model": None, "confidence": None, "verdict": "engine_only", "reason": None})
        hits.sort(key=lambda h: h["line"])
        per_file.append({"file": name, "language": language,
                         "lines": item["content"].count("\n") + 1, "hits": hits,
                         "confirmed": len(result["confirmed"]), "disputed": len(result["disputed"]),
                         "filtered": len(result["filtered"])})
    return findings, per_file
