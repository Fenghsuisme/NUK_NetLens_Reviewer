"""Local NetLens product demo: scanning UI + persistent demo billing ledger."""
from __future__ import annotations

import json
import hashlib
import asyncio
import calendar
import os
import re
import socket
import sqlite3
import urllib.error
import urllib.request
import uuid
import webbrowser
from datetime import datetime, timedelta, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse

import repair_guard

HERE = Path(__file__).resolve().parent
LEGACY_DB_PATH = HERE / "data" / "netlens_demo.sqlite3"
if os.environ.get("NETLENS_DEMO_DATA_DIR"):
    DATA_DIR = Path(os.environ["NETLENS_DEMO_DATA_DIR"])
elif os.name == "nt":
    DATA_DIR = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "NetLens" / "product_demo"
else:
    DATA_DIR = Path(os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local" / "share"))) / "netlens" / "product_demo"
DB_PATH = DATA_DIR / "netlens_demo.sqlite3"
LAST_REPAIR_DIR = DATA_DIR / "last_repair"   # 最近一次 AI 修復結果；示範商店可直接載入
STATIC = HERE / "static"
MAX_BODY = 12 * 1024 * 1024
SIMULATION_SUPPORTED = {".py", ".js", ".php", ".java"}
NETLENS_SUPPORTED = {".py", ".js", ".jsx", ".ts", ".tsx", ".php", ".java",
                    ".cs", ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hxx"}
DEFAULT_NETLENS_URL = os.environ.get("NETLENS_MCP_URL", "http://100.91.27.35:8000/mcp")
DEFAULT_OLLAMA_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/v1")
DEFAULT_OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:7b")
# local：直接在本機跑 reviewer/scan.py（預設，不需網路）；mcp：轉送到 NETLENS_MCP_URL。
SCAN_BACKEND = os.environ.get("NETLENS_SCAN_BACKEND", "local").lower()
# 展示版預設不限檢測次數；設 NETLENS_DEMO_QUOTA=1 可恢復免費方案每月 1 次的限制。
DEMO_UNLIMITED = os.environ.get("NETLENS_DEMO_QUOTA", "0") != "1"
if SCAN_BACKEND == "local":
    import local_scanner  # noqa: E402  （會把工作目錄切到 reviewer/）
    NETLENS_SUPPORTED = set(local_scanner.SUPPORTED_EXTENSIONS)
SAMPLE_DIR = STATIC / "samples"


def canonical_code(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def load_sample_signatures() -> dict[str, dict]:
    catalog_path = SAMPLE_DIR / "catalog.json"
    if not catalog_path.exists():
        return {}
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    signatures = {}
    for project in catalog:
        for source_file in project["files"]:
            code_path = SAMPLE_DIR / source_file["path"]
            if code_path.exists():
                code = canonical_code(code_path.read_text(encoding="utf-8"))
                case = {"project_id": project["id"], "project_title": project["title"],
                        "language": project["language"], **source_file}
                signatures[hashlib.sha256(code.encode("utf-8")).hexdigest()] = case
    return signatures


SAMPLE_SIGNATURES = load_sample_signatures()


def normalize_project_path(value: str) -> str:
    raw = str(value or "").strip().replace("\\", "/")
    raw = re.sub(r"^[A-Za-z]:/", "", raw).lstrip("/")
    parts = [part for part in raw.split("/") if part not in {"", "."}]
    if not parts or ".." in parts:
        return ""
    return "/".join(parts)


SUPPORTED_EXTENSIONS = {".py", ".js", ".jsx", ".ts", ".tsx", ".php", ".java",
                        ".cs", ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hxx"}


def infer_source_extension(language: str = "", source: str = "", prompt: str = "") -> str:
    hint = f"{language} {prompt}".lower()
    lang = language.strip().lower()
    if lang in {"c", "c11", "c17"}:
        return ".c"
    if lang in {"c++", "cpp", "cxx", "cc"}:
        return ".cpp"
    if lang in {"c#", "csharp", "cs"}:
        return ".cs"
    if lang in {"ts", "typescript"}:
        return ".ts"
    if lang == "tsx":
        return ".tsx"
    aliases = [(".tsx", ("tsx",)), (".ts", ("typescript", "type script", ".ts")),
               (".cs", ("csharp", "c#", ".cs")),
               (".cpp", ("c++", "cpp", ".cpp", ".cc", ".cxx")),
               (".c", ("language c", "lang c", ".c")),
               (".jsx", ("jsx",)), (".py", ("python", ".py")),
               (".php", ("php", ".php")), (".java", ("java", ".java")),
               (".js", ("javascript", "node.js", "node", ".js"))]
    for extension, terms in aliases:
        if any(term in hint for term in terms):
            return extension
    code = source.lstrip().lower()
    if code.startswith("<?php"):
        return ".php"
    if code.startswith(("<!doctype html", "<html", "<div", "<script")):
        return ".js" if "<script" in code else ".html"
    if re.search(r"^\s*(from\s+\w+\s+import|import\s+\w+|def\s+\w+\s*\(|print\s*\()", source):
        return ".py"
    if re.search(r"\b(function|const|let|var)\b|console\.log\s*\(", source):
        return ".js"
    if re.search(r"\b(public\s+)?class\s+\w+\b", source):
        return ".java"
    return ".py"


SECRET_KEY_RE = r"""["']?[A-Za-z0-9_]*(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|API_?KEY|PRIVATE_?KEY|CREDENTIAL)[A-Za-z0-9_]*["']?"""
STR_RE = r"""(?:"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*')"""
SECRET_DEFAULT_PATTERNS = [
    # Python：os.getenv("X_PASSWORD", "預設") / os.environ.get("X_PASSWORD", "預設") → os.environ["X_PASSWORD"]
    (re.compile(rf"""os\.(?:getenv|environ\.get)\(\s*({SECRET_KEY_RE})\s*,\s*{STR_RE}\s*\)""", re.I), r"os.environ[\1]"),
    # JavaScript：process.env.X_TOKEN || "預設" / ?? "預設"
    (re.compile(rf"""(process\.env(?:\.{SECRET_KEY_RE}|\[\s*{SECRET_KEY_RE}\s*\]))\s*(?:\|\||\?\?)\s*{STR_RE}""", re.I), r"\1"),
    # PHP：getenv('X') ?: '預設' / $_ENV['X'] ?? '預設' / $_SERVER['X'] ?? '預設'
    (re.compile(rf"""((?:getenv\(\s*{SECRET_KEY_RE}\s*\)|\$_(?:ENV|SERVER)\[\s*{SECRET_KEY_RE}\s*\]))\s*(?:\?:|\?\?)\s*{STR_RE}""", re.I), r"\1"),
    # Java：System.getenv().getOrDefault("X", "預設") / Optional.ofNullable(System.getenv("X")).orElse("預設")
    (re.compile(rf"""System\.getenv\(\)\.getOrDefault\(\s*({SECRET_KEY_RE})\s*,\s*{STR_RE}\s*\)""", re.I), r"System.getenv(\1)"),
    (re.compile(rf"""Optional\.ofNullable\(\s*(System\.getenv\(\s*{SECRET_KEY_RE}\s*\))\s*\)\s*\.orElse\(\s*{STR_RE}\s*\)""", re.I), r"\1"),
]


def strip_secret_defaults(code: str) -> tuple[str, int]:
    """AI 修復常把原本的密碼留成環境變數的預設值，等於沒修。這裡把機密類環境變數的預設值移除。"""
    total = 0
    for pattern, replacement in SECRET_DEFAULT_PATTERNS:
        code, n = pattern.subn(replacement, code)
        total += n
    return code, total


def parse_project_files(text: str, default_name: str = "", prompt: str = "",
                        preserve_files: list[dict] | None = None) -> list[dict]:
    # 程式碼區塊後若有模型的說明文字（.*? 吃到下一個 <<<FILE: 為止），不可併入檔案內容。
    marker = re.compile(r"<<<FILE:\s*(.+?)\s*>>>\s*(?:```([a-zA-Z0-9_+#.\-]*)\s*\r?\n(.*?)```.*?|(.+?))(?=\s*<<<FILE:|\s*$)", re.DOTALL)
    fence = re.compile(r"```([a-zA-Z0-9_+#.\-]*)\s*\r?\n(.*?)```", re.DOTALL)
    path_hint = re.compile(r"(?:^|\n)\s*(?:#{1,6}\s*)?(?:File(?:\s+name)?|檔案|檔名)?\s*[:：`*\s]*([\w./\\-]+\.(?:py|js|jsx|ts|tsx|php|java|cs|c|h|cc|cpp|cxx|hpp|hxx))\s*[*`\s]*$", re.IGNORECASE)
    candidates = []

    for match in marker.finditer(text):
        path = normalize_project_path(match.group(1))
        if match.group(2) is not None:
            body, language = match.group(3), match.group(2)
        else:
            raw_body = match.group(4) or ""
            inner = fence.search(raw_body)  # 標記後先有說明、再有程式碼區塊
            body, language = (inner.group(2), inner.group(1)) if inner else (raw_body, "")
        body = body.strip().strip("`").strip()
        language = (language or "").strip().lower()
        if path and body:
            candidates.append((path, language, body, True))

    if not candidates:
        blocks = list(fence.finditer(text))
        for index, block in enumerate(blocks, start=1):
            preceding = text[max(0, block.start() - 300):block.start()]
            names = list(path_hint.finditer(preceding))
            language, body = block.group(1).strip().lower(), block.group(2).strip()
            extension = infer_source_extension(language, body, prompt)
            path = normalize_project_path(names[-1].group(1)) if names else ""
            if not path:
                base = Path(default_name) if default_name else Path(f"main{extension}")
                suffix = base.suffix.lower() if default_name and base.suffix.lower() in SUPPORTED_EXTENSIONS else extension
                path = base.name if len(blocks) == 1 else f"{base.stem or 'module'}_{index}{suffix}"
            candidates.append((path, language, body, bool(names)))

    if not candidates:
        raw = text.strip()
        raw = re.sub(r"^```[a-zA-Z0-9_+#.\-]*\s*\r?\n|\r?\n```$", "", raw).strip()
        looks_like_code = bool(re.search(
            r"(?m)^\s*(?:#!|from\s+\w+\s+import|import\s+\w+|def\s+\w+|class\s+\w+|function\s+\w+|(?:const|let|var)\s+\w+|<\?php|#include|using\s+System|public\s+static|<!doctype|<html)|console\.log\s*\(|print\s*\(|;\s*$",
            raw))
        if looks_like_code and raw:
            extension = infer_source_extension("", raw, prompt)
            fallback = Path(default_name) if default_name else Path(f"main{extension}")
            name = fallback.name if default_name and fallback.suffix.lower() in SUPPORTED_EXTENSIONS else f"main{extension}"
            candidates.append((name, extension.lstrip("."), raw, False))

    unique = {}
    for path, language, content, explicit in candidates:
        path = normalize_project_path(path)
        if not path or not content or Path(path).suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        if len(content.encode("utf-8")) > 2_000_000:
            continue
        unique[path] = {"name": path, "content": content, "size": len(content.encode("utf-8")),
                        "language": language or Path(path).suffix.lstrip(".").lower(), "_explicit": explicit}
        if len(unique) > 100:
            raise ValueError("Ollama 產生超過 100 個檔案，請縮小專案需求後重試。")

    if not unique:
        raise ValueError("Ollama 回覆中找不到可用的程式碼，請調整需求後重試。")

    parsed = list(unique.values())
    if preserve_files and len(parsed) == 1 and len(preserve_files) > 1 and not parsed[0]["_explicit"]:
        replacement = parsed[0]
        original = [dict(item) for item in preserve_files]
        match = next((i for i, item in enumerate(original)
                      if Path(item.get("name", "")).suffix.lower() == Path(replacement["name"]).suffix.lower()), 0)
        original[match].update({key: replacement[key] for key in ("content", "size", "language")})
        parsed = original

    if preserve_files:
        merged = {normalize_project_path(item.get("name")): dict(item) for item in preserve_files
                  if normalize_project_path(item.get("name"))}
        for item in parsed:
            merged[item["name"]] = item
        parsed = list(merged.values())

    for item in parsed:
        item.pop("_explicit", None)
    return parsed


def ollama_generate_files(base_url: str, model: str, system: str, user: str,
                          default_name: str = "", preserve_files: list[dict] | None = None) -> list[dict]:
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    response = ollama_chat(base_url, model, messages)
    try:
        return parse_project_files(response, default_name=default_name, prompt=user, preserve_files=preserve_files)
    except ValueError:
        retry_system = (system + " 即使無法輸出檔名標記，也必須提供實際程式碼；"
                        "單一程式可以只輸出一個程式碼區塊，不要只回覆說明或步驟。")
        retry_user = (user + "\n\n格式修正：上一個回覆未包含可擷取的原始程式碼。請現在直接生成完整可用程式碼；"
                      "可使用一個檔案或多個檔案，檔名前可寫路徑，也可直接輸出程式碼區塊。")
        response = ollama_chat(base_url, model, [
            {"role": "system", "content": retry_system}, {"role": "user", "content": retry_user}])
        return parse_project_files(response, default_name=default_name, prompt=user, preserve_files=preserve_files)


def ollama_chat(base_url: str, model: str, messages: list[dict]) -> str:
    parsed = urlparse(base_url.strip())
    if parsed.scheme not in {"http", "https"} or parsed.hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("Ollama 網址必須是本機位址，例如 http://localhost:11434/v1。")
    endpoint = base_url.rstrip("/")
    if not endpoint.endswith("/chat/completions"):
        endpoint += "/chat/completions"
    payload = json.dumps({"model": model.strip(), "messages": messages, "temperature": 0.2}).encode("utf-8")
    request = urllib.request.Request(endpoint, data=payload, headers={
        "Content-Type": "application/json", "Authorization": "Bearer ollama"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=240) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:1000]
        raise RuntimeError(f"Ollama 回應 HTTP {exc.code}：{detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"連不到本機 Ollama（{base_url}）：{exc.reason}。請確認 Ollama 已啟動且模型已安裝。") from exc
    choices = result.get("choices") or []
    if not choices:
        raise RuntimeError("Ollama 沒有回傳生成內容。")
    content = choices[0].get("message", {}).get("content") or ""
    if not content.strip():
        raise RuntimeError("Ollama 回傳空白內容。")
    return content


def project_prompt_block(files: list[dict]) -> str:
    return "\n\n".join(f"<<<FILE: {item['name']}>>>\n```{item.get('language') or Path(item['name']).suffix.lstrip('.')}\n{item['content']}\n```" for item in files)


def finding_line_text(files: list[dict], finding: dict) -> str:
    source = next((f for f in files if f.get("name") == finding.get("file")), None)
    try:
        line = int(finding.get("line") or 0)
    except (TypeError, ValueError):
        return ""
    if not source or line < 1:
        return ""
    lines = canonical_code(source.get("content") or "").split("\n")
    return lines[line - 1].strip() if line <= len(lines) else ""


SECRET_FINDING_RE = re.compile(r"密碼|金鑰|權杖|憑證|機密|secret|credential|password|token", re.I)


def check_repair(original: list[dict], repaired: list[dict], findings: list[dict]) -> list[str]:
    """檢查 AI 修復結果：漏洞那一行是否原封不動、原本寫死的機密字串是否還在。"""
    problems = []
    by_name = {f["name"]: canonical_code(f.get("content") or "") for f in repaired}
    for item in findings:
        name, text = item.get("file"), finding_line_text(original, item)
        code = by_name.get(name)
        if code is None or not text:
            continue
        if len(text) >= 8 and any(line.strip() == text for line in code.split("\n")):
            problems.append(f"{name} 第 {item.get('line')} 行的漏洞程式完全沒有修改：{text}")
        if SECRET_FINDING_RE.search(f"{item.get('title', '')} {item.get('category', '')}"):
            for literal in re.findall(r"""["']([^"'\n]{6,})["']""", text):
                if literal in code:
                    problems.append(f"{name} 仍然出現原本寫死的機密字串「{literal}」，必須完全刪除，改為只從環境變數讀取且不可有預設值")
    return problems


# 給本機小模型的具體修法範例（依漏洞類型與語言）；只講原則時 7B 模型常常只改表面或不改。
REPAIR_HINTS = [
    (re.compile(r"路徑|path.?traversal", re.I), {
        ".java": 'Path base = Paths.get(根目錄).toAbsolutePath().normalize(); Path target = base.resolve(filename).normalize(); if (!target.startsWith(base)) throw new IllegalArgumentException("不允許的路徑"); 再用 target.toFile()。注意 new File(根目錄, filename) 仍然不安全',
        ".py": "base = Path(根目錄).resolve(); target = (base / filename).resolve(); 若 not target.is_relative_to(base) 就 raise ValueError",
        ".php": "$base = realpath(根目錄); $target = realpath($base . '/' . basename($name)); 若 $target === false 或不是以 $base 開頭就拒絕",
        ".js": "const base = path.resolve(根目錄); const target = path.resolve(base, name); 若 !target.startsWith(base + path.sep) 就拒絕",
    }),
    (re.compile(r"SQL", re.I), {
        ".py": 'cursor.execute("SELECT ... WHERE id = ?", (order_id,))',
        ".java": 'PreparedStatement ps = connection.prepareStatement("SELECT ... WHERE name = ?"); ps.setString(1, username);',
        ".php": '$stmt = $pdo->prepare("SELECT ... WHERE username = ?"); $stmt->execute([$username]);',
        ".js": 'db.query("SELECT ... WHERE id = ?", [orderId])',
    }),
    (re.compile(r"跨站|XSS", re.I), {
        ".php": "所有輸出到 HTML 的變數都要 htmlspecialchars($值, ENT_QUOTES, 'UTF-8')，包含 echo 字串裡內嵌的變數",
        ".js": "改用 element.textContent = 值，不要用 innerHTML 插入使用者可控的內容",
        ".java": "輸出前把 & < > \" ' 轉成 HTML 實體（例如使用 HtmlUtils.htmlEscape 或自行轉義）",
        ".py": "使用 html.escape(值) 或模板引擎的自動轉義",
    }),
    (re.compile(r"密碼|金鑰|權杖|憑證|機密|secret|credential", re.I), {
        ".py": 'os.environ["DATABASE_PASSWORD"]（沒有預設值）',
        ".java": 'System.getenv("DB_PASSWORD")，若為 null 就拋出 IllegalStateException；不可保留原本的字串常數',
        ".php": "getenv('DATABASE_PASSWORD')，若為 false 就拋出例外；不可保留原本的字串",
        ".js": "前端不可保存權杖：刪除寫死的權杖，改用 credentials: \"include\" 讓瀏覽器帶伺服器發的登入 cookie",
    }),
    (re.compile(r"命令|command", re.I), {
        ".py": 'subprocess.run(["cat", filename], shell=False)，並先驗證 filename 只含允許的字元',
        ".java": 'new ProcessBuilder("cat", filename)，不要經過 sh -c',
        ".php": "escapeshellarg($值)，或改用不呼叫 shell 的函式",
        ".js": 'execFile("cat", [filename])，不要用 exec 拼字串',
    }),
]


def repair_hint(finding: dict) -> str:
    text = f"{finding.get('title', '')} {finding.get('category', '')}"
    ext = Path(str(finding.get("file") or "")).suffix.lower()
    ext = ".js" if ext in {".jsx", ".ts", ".tsx"} else ext
    for pattern, by_lang in REPAIR_HINTS:
        if pattern.search(text) and ext in by_lang:
            return by_lang[ext]
    return ""


def build_repair_findings(findings: list[dict], files: list[dict] | None = None) -> str:
    rows = []
    for index, item in enumerate(findings, start=1):
        text = finding_line_text(files or [], item)
        rows.append(
            f"{index}. 檔案：{item.get('file', '')}，第 {item.get('line', '未知')} 行\n"
            + (f"   有漏洞的程式碼：{text}\n" if text else "") +
            f"   漏洞：{item.get('title') or item.get('category', '安全問題')}；等級：{item.get('severity', '未知')}\n"
            f"   證據／說明：{item.get('impact') or item.get('category', '')}\n"
            f"   建議：{item.get('fix', '請修正漏洞並保留原功能。')}"
            + (f"\n   參考寫法：{repair_hint(item)}" if repair_hint(item) else "")
        )
    return "\n".join(rows)


async def _call_netlens_mcp_session(transport_factory, ClientSession, netlens_url: str,
                                   files: list[dict], use_codebert: bool) -> list[dict]:
    results = []
    async with transport_factory(netlens_url) as streams:
        read, write = streams[0], streams[1]
        async with ClientSession(read, write) as session:
            await session.initialize()
            for item in files:
                response = await session.call_tool(
                    "scan_code",
                    arguments={"code_content": item["content"], "file_name": item["name"], "use_codebert": use_codebert},
                )
                if getattr(response, "isError", False):
                    raise RuntimeError(f"NetLens 掃描 {item['name']} 失敗：MCP 工具回傳錯誤。")
                structured = getattr(response, "structuredContent", None)
                if isinstance(structured, dict):
                    report = structured
                else:
                    text_result = next((part.text for part in (response.content or []) if getattr(part, "text", None)), None)
                    if not text_result:
                        raise RuntimeError(f"NetLens 沒有回傳 {item['name']} 的掃描結果。")
                    try:
                        report = json.loads(text_result)
                    except json.JSONDecodeError as exc:
                        raise RuntimeError(f"NetLens 回傳的 {item['name']} 結果不是有效 JSON：{text_result[:400]}") from exc
                if report.get("status") == "error":
                    raise RuntimeError(f"NetLens 掃描 {item['name']} 失敗：{report.get('message', '未知錯誤')}")
                results.append({"name": item["name"], "report": report})
    return results


async def call_netlens_mcp(netlens_url: str, files: list[dict], use_codebert: bool) -> list[dict]:
    try:
        from mcp import ClientSession
        try:
            from mcp.client.streamable_http import streamable_http_client
        except ImportError:
            # MCP 1.x exposes the same Streamable HTTP transport under this name.
            from mcp.client.streamable_http import streamablehttp_client as streamable_http_client
    except ImportError as exc:
        raise RuntimeError(f"無法載入相容的 MCP Client：{exc}。請確認啟動展示服務的 Python 環境已安裝相容的 mcp 套件。") from exc
    return await _call_netlens_mcp_session(streamable_http_client, ClientSession, netlens_url, files, use_codebert)

PLANS = [
    {"id": "free", "name": "免費檢測", "price": 0, "unit": "元", "cycle": "month", "cycle_label": "每月", "description": "每月 1 次檢測，查看紅綠燈數量與等級", "audience": "所有人", "features": ["每月 1 次掃描", "紅黃綠風險摘要"]},
    {"id": "single", "name": "單次健檢", "price": 390, "unit": "元／次", "cycle": "once", "cycle_label": "單次", "description": "完整白話報告、修復提示詞、7 天內不限次重掃", "audience": "網站上線前檢查", "features": ["完整白話報告", "AI 修復提示詞", "7 天內不限次重掃"]},
    {"id": "guardian_monthly", "name": "守護方案（月繳）", "price": 190, "unit": "元／月", "cycle": "month", "cycle_label": "月繳", "description": "不限次檢測、GitHub 自動檢測、資安自主檢測紀錄、個資清單", "audience": "小店家、工作室、創作者", "features": ["不限次掃描", "GitHub 自動檢測", "資安自主檢測紀錄", "個資法清單"]},
    {"id": "guardian_yearly", "name": "守護方案（年繳）", "price": 1900, "unit": "元／年", "cycle": "year", "cycle_label": "年繳", "description": "守護方案年繳價，約省 380 元", "audience": "長期使用者", "features": ["不限次掃描", "GitHub 自動檢測", "資安自主檢測紀錄", "個資法清單"]},
    {"id": "studio", "name": "工作室夥伴方案", "price": 990, "unit": "元／月", "cycle": "month", "cycle_label": "月繳", "description": "10 個專案、聯名檢測報告、優先客服", "audience": "接案工作室、架站業者", "features": ["10 個專案", "聯名檢測報告", "優先客服"]},
    {"id": "education", "name": "通路與教育授權", "price": 60000, "unit": "元／年起", "cycle": "year", "cycle_label": "年約", "description": "課程學員或校內師生帳號、教學儀表板", "audience": "程式課程、補習班、大學", "features": ["團體帳號", "教學儀表板", "通路合作"]},
    {"id": "enterprise", "name": "企業地端授權", "price": 300000, "unit": "元／年起", "cycle": "year", "cycle_label": "年約", "description": "地端部署、規則與模型客製、導入服務", "audience": "軟體公司、企業", "features": ["地端部署", "規則與模型客製", "導入服務"]},
    {"id": "expert", "name": "專家複查", "price": 3000, "unit": "元／案", "cycle": "once", "cycle_label": "單案", "description": "由合作資安顧問人工確認高風險項目", "audience": "有正式交付需求者", "features": ["資安顧問人工複核", "高風險項目確認"]},
]

def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    # Preserve any records made by an earlier build that stored SQLite in the repo.
    if not DB_PATH.exists() and LEGACY_DB_PATH.exists():
        with sqlite3.connect(LEGACY_DB_PATH) as source, sqlite3.connect(DB_PATH) as target:
            source.backup(target)
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    return db


def init_db() -> None:
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS scans (
            id TEXT PRIMARY KEY, created_at TEXT NOT NULL, project_name TEXT NOT NULL,
            source TEXT NOT NULL, report_json TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS billing_records (
            id TEXT PRIMARY KEY, created_at TEXT NOT NULL, plan_id TEXT NOT NULL,
            plan_name TEXT NOT NULL, amount INTEGER NOT NULL, cycle_label TEXT NOT NULL,
            payer_name TEXT NOT NULL, status TEXT NOT NULL, reference TEXT NOT NULL,
            note TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS account (
            id INTEGER PRIMARY KEY CHECK (id=1), current_plan TEXT NOT NULL,
            plan_since TEXT NOT NULL
        );
        INSERT OR IGNORE INTO account(id,current_plan,plan_since) VALUES(1,'free',datetime('now'));
        """)
        db.execute("DELETE FROM scans WHERE source='demo'")


def list_scans(db: sqlite3.Connection) -> list[dict]:
    rows = db.execute("SELECT * FROM scans ORDER BY created_at DESC LIMIT 30").fetchall()
    return [{"id": r["id"], "created_at": r["created_at"], "project_name": r["project_name"],
             "source": r["source"], **json.loads(r["report_json"])} for r in rows]


def list_billing(db: sqlite3.Connection) -> list[dict]:
    return [dict(r) for r in db.execute("SELECT * FROM billing_records ORDER BY created_at DESC LIMIT 100")]

def current_usage(db: sqlite3.Connection, plan_id: str, plan_since: str) -> dict:
    """Return persisted scan usage for the active plan's relevant period."""
    now = datetime.now().astimezone()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    try:
        started = datetime.fromisoformat(plan_since)
        if started.tzinfo is None:
            started = started.replace(tzinfo=timezone.utc)
        started = started.astimezone(now.tzinfo)
    except (TypeError, ValueError):
        started = month_start

    # Subscription usage follows its billing anniversary. Free usage resets
    # at the start of each calendar month.
    period_start = month_start if plan_id == "free" else started
    if plan_id in {"guardian_monthly", "studio"}:
        anchor_day = min(started.day, calendar.monthrange(now.year, now.month)[1])
        candidate = started.replace(year=now.year, month=now.month, day=anchor_day)
        if now < candidate:
            previous_month = now.replace(day=1) - timedelta(days=1)
            year, month = previous_month.year, previous_month.month
            anchor_day = min(started.day, calendar.monthrange(year, month)[1])
            candidate = started.replace(year=year, month=month, day=anchor_day)
        period_start = candidate
    elif plan_id in {"guardian_yearly", "education", "enterprise"}:
        anniversary = started.replace(year=now.year,
                                      day=min(started.day, calendar.monthrange(now.year, started.month)[1]))
        if now < anniversary:
            anniversary = started.replace(year=now.year - 1,
                                           day=min(started.day, calendar.monthrange(now.year - 1, started.month)[1]))
        period_start = anniversary

    # Only successful real NetLens scans consume plan usage; simulated/demo rows
    # remain visible in history but do not affect billing counters.
    rows = db.execute("SELECT created_at, project_name FROM scans WHERE source = 'netlens'").fetchall()
    scans = []
    for row in rows:
        try:
            created = datetime.fromisoformat(row["created_at"])
            if created.tzinfo is None:
                created = created.replace(tzinfo=timezone.utc)
            created = created.astimezone(now.tzinfo)
        except (TypeError, ValueError):
            continue
        if created >= period_start:
            scans.append((created, row["project_name"]))

    monthly_scans = 0
    for row in rows:
        try:
            created = datetime.fromisoformat(row["created_at"])
            if created.tzinfo is None:
                created = created.replace(tzinfo=timezone.utc)
            if created.astimezone(now.tzinfo) >= month_start:
                monthly_scans += 1
        except (TypeError, ValueError):
            continue

    project_count = len(scans)
    return {
        "scan_count": len(scans),
        "monthly_scan_count": monthly_scans,
        "project_count": project_count,
        "period_start": period_start.isoformat(timespec="seconds"),
        "single_check_expires_at": (started + timedelta(days=7)).isoformat(timespec="seconds")
        if plan_id == "single" else None,
    }




class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC), **kwargs)

    def log_message(self, fmt, *args):
        print("[product-demo] " + fmt % args)

    def end_headers(self):
        if not self.path.startswith("/api/"):
            self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()

    def send_json(self, status: int, value: dict | list) -> None:
        body = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length < 1 or length > MAX_BODY:
            raise ValueError("請提供有效資料（最多 12 MB）。")
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self):
        if self.path == "/api/state":
            with connect() as db:
                acct = db.execute("SELECT * FROM account WHERE id=1").fetchone()
                usage = current_usage(db, acct["current_plan"], acct["plan_since"])
                self.send_json(200, {"plans": PLANS, "scans": list_scans(db), "billing": list_billing(db),
                                     "current_plan": acct["current_plan"], "plan_since": acct["plan_since"],
                                     "usage": usage, "demo_unlimited": DEMO_UNLIMITED,
                                     "mode": "netlens", "netlens_url": DEFAULT_NETLENS_URL, "scan_backend": SCAN_BACKEND,
                                     "scanner": local_scanner.status() if SCAN_BACKEND == "local" else None,
                                     "ollama_url": DEFAULT_OLLAMA_URL, "ollama_model": DEFAULT_OLLAMA_MODEL})
            return
        if self.path == "/api/ollama-models":
            parsed = urlparse(DEFAULT_OLLAMA_URL)
            if parsed.hostname not in {"localhost", "127.0.0.1", "::1"}:
                self.send_json(400, {"error": "模型清單只允許從本機 Ollama 讀取。"})
                return
            tags_url = f"{parsed.scheme}://{parsed.netloc}/api/tags"
            request = urllib.request.Request(tags_url, headers={"Accept": "application/json"})
            try:
                with urllib.request.urlopen(request, timeout=5) as response:
                    payload = json.loads(response.read().decode("utf-8"))
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
                self.send_json(503, {"error": "無法連線本機 Ollama。請確認 Ollama 已啟動並已下載模型。"})
                return
            models = sorted({str(item.get("name") or item.get("model")) for item in payload.get("models", [])
                             if item.get("name") or item.get("model")})
            self.send_json(200, {"models": models, "preferred": DEFAULT_OLLAMA_MODEL})
            return
        if self.path == "/health":
            self.send_json(200, {"ok": True, "mode": "local-demo", "scan_backend": SCAN_BACKEND,
                                 "scanner": local_scanner.status() if SCAN_BACKEND == "local" else None})
            return
        return super().do_GET()

    def do_POST(self):
        try:
            if self.path == "/api/billing":
                self.create_billing()
            elif self.path == "/api/generate":
                self.generate_project()
            elif self.path == "/api/repair":
                self.repair_project()
            elif self.path == "/api/reset":
                reset_demo_data()
                print("[product-demo] 已從網頁清空展示資料。", flush=True)
                self.send_json(200, {"ok": True})
            elif self.path == "/api/scan":
                self.run_scan()
            else:
                self.send_json(404, {"error": "找不到這個功能。"})
        except (ValueError, json.JSONDecodeError) as exc:
            self.send_json(400, {"error": str(exc)})
        except Exception as exc:
            self.send_json(500, {"error": f"處理失敗：{type(exc).__name__}: {exc}"})

    def create_billing(self):
        data = self.read_json()
        plan = next((p for p in PLANS if p["id"] == data.get("plan_id")), None)
        if not plan:
            raise ValueError("找不到所選方案。")
        payer = (data.get("payer_name") or "NetLens 展示帳戶").strip()[:80]
        record_id = "NL-" + uuid.uuid4().hex[:10].upper()
        created = now_iso()
        note = "展示模式紀錄，未串接金流、未實際扣款。"
        with connect() as db:
            db.execute("INSERT INTO billing_records VALUES(?,?,?,?,?,?,?,?,?,?)",
                       (record_id, created, plan["id"], plan["name"], plan["price"], plan["cycle_label"], payer,
                        "展示紀錄", record_id, note))
            db.execute("UPDATE account SET current_plan=?,plan_since=? WHERE id=1", (plan["id"], created))
            billing = list_billing(db)
            usage = current_usage(db, plan["id"], created)
        self.send_json(201, {"ok": True, "record": billing[0], "billing": billing, "current_plan": plan["id"], "usage": usage})

    def generate_project(self):
        data = self.read_json()
        prompt = str(data.get("prompt") or "").strip()
        if len(prompt) < 3 or len(prompt) > 12000:
            raise ValueError("請輸入 3 至 12,000 字的程式需求。")
        system = ("你是安全導向的資深軟體工程師。只使用 Python、JavaScript、PHP 或 Java，依使用者需求產生完整可用程式碼。"
                  "簡單需求可用單一檔案；需要多檔時輸出完整專案。請優先以 <<<FILE: 相對路徑>>> 加程式碼區塊標示每個檔案，"
                  "但不要因格式限制而省略程式碼。不可只給解說、計畫或片段。檔案路徑不可為絕對路徑或含 ..；勿產生惡意程式。")
        files = ollama_generate_files(str(data.get("ollama_url") or DEFAULT_OLLAMA_URL),
                                      str(data.get("ollama_model") or DEFAULT_OLLAMA_MODEL), system, prompt)
        self.send_json(200, {"ok": True, "files": files, "model": str(data.get("ollama_model") or DEFAULT_OLLAMA_MODEL)})

    def repair_project(self):
        data = self.read_json()
        files = data.get("files") or []
        findings = data.get("findings") or []
        if not files or len(files) > 100:
            raise ValueError("找不到可修復的專案檔案。")
        for item in files:
            item["name"] = normalize_project_path(item.get("name"))
            item["content"] = str(item.get("content") or "")
            if not item["name"] or len(item["content"].encode("utf-8")) > 2_000_000:
                raise ValueError("專案檔案路徑或大小不正確。")
        report = build_repair_findings(findings, files)
        system = ("你是資安修復工程師。只使用 Python、JavaScript、PHP 或 Java，根據 NetLens 實際掃描 findings 修正整個專案。"
                  "只修改有漏洞的那幾行；沒有漏洞的函式、import、資料庫連線設定都要一字不差保留，不要重構、不要加型別註記、不要新增或改名函式，修完的程式必須能直接執行。不要聲稱無法驗證的事情。密碼、金鑰等機密只能從環境變數讀取，不可保留任何預設值或備用值（例如 os.getenv(\"X\", \"預設密碼\") 是錯誤的）；SQL 一律使用參數化查詢。若 findings 為空，仍檢視程式並改善明顯安全問題。"
                  "請回傳完整修復後程式碼。優先用 <<<FILE: 相對路徑>>> 加程式碼區塊標示各檔案；單檔專案可只回傳一個程式碼區塊。不可只回解說。")
        user = f"NetLens 掃描發現：\n{report or '沒有 finding。'}\n\n原始完整專案：\n{project_prompt_block(files)}"
        ollama_url = str(data.get("ollama_url") or DEFAULT_OLLAMA_URL)
        ollama_model = str(data.get("ollama_model") or DEFAULT_OLLAMA_MODEL)
        stripped, passes, problems = 0, 0, []
        base = files
        while True:
            passes += 1
            repaired = ollama_generate_files(ollama_url, ollama_model, system, user, preserve_files=base)
            for item in repaired:
                item["content"], n = strip_secret_defaults(item["content"])
                stripped += n
            problems = check_repair(files, repaired, findings)
            if not problems or passes >= 2:
                break
            # 自我檢查沒過：把問題回饋給模型，以第一次的修正版為基礎再修一次
            print(f"[product-demo] AI 修復自我檢查未通過，自動補修：{problems}", flush=True)
            base = [{"name": f["name"], "content": f["content"]} for f in repaired]
            user = (f"NetLens 掃描發現：\n{report}\n\n你上一次的修復還有以下問題，請全部修正：\n"
                    + "\n".join(f"- {x}" for x in problems)
                    + f"\n\n上一次修復後的完整專案：\n{project_prompt_block(base)}")
        repaired = repair_guard.autofix_imports(repaired)
        if repair_guard.find_problems(files, repaired, findings):
            # 修復改動過多、會讓程式跑不起來：不再請模型重修（太慢），直接改為「原檔＋只換上有漏洞的函式／設定行」
            merged = repair_guard.autofix_imports(repair_guard.merge_minimal(files, repaired, findings))
            if not repair_guard.find_problems(files, merged, findings):
                print("[product-demo] AI 修復改動過多，已改為只套用漏洞所在函式的修正", flush=True)
                repaired = merged
            problems = check_repair(files, repaired, findings) + repair_guard.find_problems(files, repaired, findings)
        if stripped:
            print(f"[product-demo] 已移除 AI 修復保留的 {stripped} 個機密預設值", flush=True)
        try:
            save_last_repair(repaired)
        except OSError as exc:
            print(f"[product-demo] 無法保存修復結果：{exc}", flush=True)
        self.send_json(200, {"ok": True, "files": repaired, "stripped_secret_defaults": stripped,
                             "repair_passes": passes, "unresolved": problems,
                             "model": ollama_model})

    def run_scan(self):
        data = self.read_json()
        mode = data.get("mode", "simulation")
        if mode not in {"simulation", "netlens"}:
            raise ValueError("不支援的掃描模式。")
        files = data.get("files") or []
        if not files or len(files) > 500:
            raise ValueError("請選擇 1 至 500 個程式檔案。")
        supported = SIMULATION_SUPPORTED if mode == "simulation" else NETLENS_SUPPORTED
        accepted = []
        for item in files:
            name = str(item.get("name", "")).replace("\\", "/")
            rel = PurePosixPath(name)
            if rel.is_absolute() or ".." in rel.parts:
                continue
            if Path(rel.name).suffix.lower() not in supported:
                continue
            try:
                size = max(0, int(item.get("size", 0)))
            except (TypeError, ValueError):
                size = 0
            if size > 2_000_000:
                continue
            content = str(item.get("content", ""))
            if len(content.encode("utf-8")) > 2_000_000:
                continue
            digest = hashlib.sha256(canonical_code(content).encode("utf-8")).hexdigest()
            accepted.append({"name": rel.as_posix(), "content": content,
                             "case": SAMPLE_SIGNATURES.get(digest)})
        if not accepted:
            if mode == "simulation":
                raise ValueError("模擬模式支援 .py、.js、.php、.java；單檔上限 2 MB。")
            raise ValueError("目前支援 Python、JavaScript、PHP、Java（.py／.js／.jsx／.php／.java）；單檔上限 2 MB。")
        project = (data.get("project_name") or "我的專案").strip()[:100]
        if mode == "netlens" and SCAN_BACKEND == "local":
            started = datetime.now(timezone.utc)
            try:
                findings, per_file = local_scanner.scan_files(accepted)
            except RuntimeError as exc:
                self.send_json(503, {"error": str(exc)})
                return
            files_with_findings = {f["file"] for f in findings}
            critical = sum(1 for finding in findings if finding["severity"] == "critical")
            warning = len(findings) - critical
            elapsed = (datetime.now(timezone.utc) - started).total_seconds()
            report = {"files_scanned": len(accepted), "critical": critical, "warning": warning,
                      "filtered": max(0, len(accepted) - len(files_with_findings)), "findings": findings,
                      "model": "NetLens 本機掃描（Semgrep + CodeBERT／OpenVINO）", "trace": per_file,
                      "elapsed_sec": elapsed,
                      "summary_note": f"NetLens 在本機掃描 {len(accepted)} 個檔案，回傳 {len(findings)} 個 finding；程式碼未離開這台電腦。"}
            scan_id = "scan-" + uuid.uuid4().hex[:10]
            with connect() as db:
                db.execute("INSERT INTO scans VALUES(?,?,?,?,?)", (scan_id, now_iso(), project, "netlens", json.dumps(report, ensure_ascii=False)))
                scans = list_scans(db)
                acct = db.execute("SELECT * FROM account WHERE id=1").fetchone()
                usage = current_usage(db, acct["current_plan"], acct["plan_since"])
            self.send_json(200, {"ok": True, "scan": scans[0], "scans": scans, "usage": usage})
            return
        if mode == "netlens":
            netlens_url = str(data.get("netlens_url") or DEFAULT_NETLENS_URL).strip()
            parsed_url = urlparse(netlens_url)
            if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
                raise ValueError("請輸入有效的 NetLens MCP 網址（http:// 或 https://）。")
            started = datetime.now(timezone.utc)
            try:
                mcp_results = asyncio.run(call_netlens_mcp(netlens_url, accepted, bool(data.get("use_codebert", True))))
            except Exception as exc:
                self.send_json(503, {"error": f"無法連線 NetLens 掃描服務（{netlens_url}），請確認服務已啟動。"})
                return
            findings = []
            files_with_findings = set()
            for file_result in mcp_results:
                report = file_result["report"]
                for result_file in report.get("files", []):
                    result_path = result_file.get("file_path") or file_result["name"]
                    for raw in result_file.get("findings", []):
                        severity_raw = str(raw.get("severity") or "UNKNOWN").upper()
                        severity = "critical" if severity_raw in {"CRITICAL", "HIGH"} else "warning"
                        title = raw.get("display_name") or raw.get("name") or raw.get("category") or "NetLens finding"
                        category = raw.get("cwe") or raw.get("cwe_id") or raw.get("category") or title
                        evidence = raw.get("evidence") or raw.get("code_snippet") or "NetLens 實際掃描回報此項目。"
                        sources = raw.get("sources") or []
                        findings.append({"severity": severity, "title": title, "file": result_path,
                                         "line": raw.get("line", 0), "category": category,
                                         "impact": str(raw.get("explanation") or evidence),
                                         "law": "請依實際資料類型與部署情境確認相關個資及營運風險。",
                                         "fix": str(raw.get("fix_suggestion") or f"請依 NetLens 回報的 {title} 檢查此程式位置，採用該語言的安全 API 修正。"),
                                         "source": ", ".join(sources), "confidence": raw.get("confidence")})
                        files_with_findings.add(result_path)
            critical = sum(1 for finding in findings if finding["severity"] == "critical")
            warning = len(findings) - critical
            elapsed = (datetime.now(timezone.utc) - started).total_seconds()
            report = {"files_scanned": len(accepted), "critical": critical, "warning": warning,
                      "filtered": max(0, len(accepted) - len(files_with_findings)), "findings": findings,
                      "model": "NetLens MCP + CodeBERT" if data.get("use_codebert", True) else "NetLens MCP 規則掃描",
                      "elapsed_sec": elapsed,
                      "summary_note": f"NetLens MCP 實際掃描 {len(accepted)} 個檔案，回傳 {len(findings)} 個 finding。"}
            scan_id = "scan-" + uuid.uuid4().hex[:10]
            with connect() as db:
                db.execute("INSERT INTO scans VALUES(?,?,?,?,?)", (scan_id, now_iso(), project, "netlens", json.dumps(report, ensure_ascii=False)))
                scans = list_scans(db)
            with connect() as usage_db:
                acct = usage_db.execute("SELECT * FROM account WHERE id=1").fetchone()
                usage = current_usage(usage_db, acct["current_plan"], acct["plan_since"])
            self.send_json(200, {"ok": True, "scan": scans[0], "scans": scans, "usage": usage})
            return
        findings = []
        for item in accepted:
            case = item["case"]
            if case:
                for saved_finding in case["findings"]:
                    finding = dict(saved_finding)
                    finding["file"] = item["name"]
                    findings.append(finding)
            else:
                finding = {"severity": "warning", "title": "一般展示範例結果", "line": 1,
                           "category": "未收錄範例", "impact": "這個檔案沒有對應內建範例；展示版不會實際分析程式內容。",
                           "law": "此結果為模擬內容，不代表程式實際風險。",
                           "fix": "本展示版沒有分析此程式。正式產品需由 NetLens 掃描器檢查後再提供修復建議。"}
                finding["file"] = item["name"]
                findings.append(finding)
        critical = sum(1 for finding in findings if finding["severity"] == "critical")
        warning = len(findings) - critical
        report = {"files_scanned": len(accepted), "critical": critical,
                  "warning": warning, "filtered": max(0, len(accepted) * 8 - len(findings)),
                  "findings": findings, "model": "展示模擬（未呼叫掃描器或模型）",
                  "elapsed_sec": 11.0,
                  "summary_note": "此為展示用模擬結果，依上傳檔案對應預設案例；沒有呼叫 NetLens 掃描器或模型，也沒有分析程式內容。"}
        scan_id = "scan-" + uuid.uuid4().hex[:10]
        with connect() as db:
            db.execute("INSERT INTO scans VALUES(?,?,?,?,?)", (scan_id, now_iso(), project, "simulation", json.dumps(report, ensure_ascii=False)))
            scans = list_scans(db)
        with connect() as usage_db:
            acct = usage_db.execute("SELECT * FROM account WHERE id=1").fetchone()
            usage = current_usage(usage_db, acct["current_plan"], acct["plan_since"])
        self.send_json(200, {"ok": True, "scan": scans[0], "scans": scans, "usage": usage})
        return



class IPv6ThreadingHTTPServer(ThreadingHTTPServer):
    address_family = socket.AF_INET6

    def server_bind(self):
        self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
        super().server_bind()


def save_last_repair(files: list[dict]) -> None:
    """把最近一次修復結果寫到磁碟，讓示範商店（shop_site）可以直接執行修好的程式。"""
    import shutil
    shutil.rmtree(LAST_REPAIR_DIR, ignore_errors=True)
    for item in files:
        name = normalize_project_path(item.get("name"))
        if not name:
            continue
        target = (LAST_REPAIR_DIR / name).resolve()
        if not target.is_relative_to(LAST_REPAIR_DIR.resolve()):
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(str(item.get("content") or ""), encoding="utf-8")


def reset_demo_data() -> None:
    """清空檢測紀錄與計費紀錄，方案回到免費檢測。"""
    with connect() as db:
        db.execute("DELETE FROM scans")
        db.execute("DELETE FROM billing_records")
        db.execute("UPDATE account SET current_plan='free', plan_since=? WHERE id=1", (now_iso(),))
    import shutil
    shutil.rmtree(LAST_REPAIR_DIR, ignore_errors=True)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="NetLens 使用者介面與計費展示服務")
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--host", default="::1", help="本機監聽位址；預設 IPv6 loopback")
    parser.add_argument("--no-browser", action="store_true", help="啟動後不要自動開啟瀏覽器")
    parser.add_argument("--reset-demo", action="store_true",
                        help="清空檢測紀錄與計費紀錄，方案回到免費檢測（上台前使用）")
    args = parser.parse_args()
    init_db()
    if args.reset_demo:
        reset_demo_data()
        print("已重置展示資料：檢測紀錄、計費紀錄清空，方案回到免費檢測。")
    if SCAN_BACKEND == "local":
        import threading
        threading.Thread(target=local_scanner.warm_up, daemon=True).start()
        print("本機掃描器背景預載中（約 10 秒）…")
    try:
        server_class = IPv6ThreadingHTTPServer if ":" in args.host else ThreadingHTTPServer
        server = server_class((args.host, args.port), Handler)
    except OSError as exc:
        raise SystemExit(f"無法使用連接埠 {args.port}：{exc}\n請關閉舊的 NetLens 展示視窗，或改用 --port 8767。")
    display_host = f"[{args.host}]" if ":" in args.host else args.host
    url = f"http://{display_host}:{args.port}/"
    print(f"NetLens 產品展示介面：{url}")
    print(f"計費紀錄資料庫：{DB_PATH}")
    print("展示模式：不會進行實際扣款。按 Ctrl+C 結束。")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
