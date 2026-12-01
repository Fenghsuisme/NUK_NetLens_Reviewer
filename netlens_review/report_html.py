"""整合報告 HTML（單一檔案、不需網路、不依賴 JavaScript；細節用 <details> 點開）。"""
from __future__ import annotations

import html

LANG_NAME = {"php": "PHP", "python": "Python", "nodejs": "Node.js"}
LEVEL = {"red": ("立即更新", "red"), "yellow": ("建議更新", "yellow"), "green": ("正常", "green"),
         "unknown": ("無法判斷", "gray")}
KEV_TAG = '<span class="tag red">KEV 已遭利用</span>'
IMPACT_TYPE = {"removed": "移除", "deprecated": "棄用", "behavior": "行為改變", "changed": "行為改變", "behavior_change": "行為改變"}


def e(v) -> str:
    return html.escape("" if v is None else str(v), quote=True)


def _code(snippet: str, start: int | None, marks: list[int], max_lines: int = 60) -> str:
    if not snippet:
        return ""
    lines = snippet.rstrip("\n").split("\n")
    start = start or 1
    cut = len(lines) > max_lines
    rows = []
    for i, text in enumerate(lines[:max_lines]):
        n = start + i
        cls = ' class="hit"' if n in marks else ""
        rows.append(f'<tr{cls}><td class="ln">{n}</td><td class="src">{e(text) or " "}</td></tr>')
    more = f'<div class="more">… 其餘 {len(lines) - max_lines} 行省略</div>' if cut else ""
    return f'<div class="code"><table>{"".join(rows)}</table>{more}</div>'


def _bar(p: float | None, cls: str = "") -> str:
    if p is None:
        return ""
    return f'<span class="bar {cls}"><i style="width:{max(2, round(p * 100))}%"></i></span><b class="pct">{p:.3f}</b>'


# ───────────────────────────── Lane A ─────────────────────────────

def _runtime_card(rt: dict) -> str:
    L = rt["result"]
    d, s, c = L["detect"], L["assessment"], L["compat"]
    lang = LANG_NAME.get(rt["language"], rt["language"])
    label, color = LEVEL.get(s["level"], (s["level"], "gray"))
    cves = s.get("cves", [])
    kev = [x for x in cves if x.get("kev")]
    reasons = "".join(f"<li>{e(r)}</li>" for r in s.get("reasons", []))

    opt_rows = []
    for k, o in s.get("options", {}).items():
        cost = (c.get("by_option") or {}).get(k) or {}
        star = ' class="default"' if k == s.get("target_key") else ""
        remain = o.get("remaining_serious_cves") or o.get("remaining_cves") or []
        remain_txt = f'<span class="warn">仍受 {len(remain)} 個 CVE 影響</span>' if remain else '<span class="ok">無已知 CVE</span>'
        opt_rows.append(
            f'<tr{star}><td>{e(o["label_zh"])}{" ★ 預設建議" if star else ""}</td><td class="mono">{e(o["version"])}</td>'
            f'<td class="mono">{e(o.get("eol"))}</td><td class="num">{cost.get("hits", 0)}</td>'
            f'<td class="num">{cost.get("manual_changes", 0)}</td><td>{remain_txt}</td></tr>')
    options = ("<table class='grid'><tr><th>選項</th><th>版本</th><th>官方支援到</th><th>要改的程式</th>"
               "<th>需人工確認</th><th>升級後</th></tr>" + "".join(opt_rows) + "</table>") if opt_rows else ""

    changes = {x["id"]: x for x in c.get("changes", [])}
    hits = []
    for h in c.get("hits", []):
        ch = changes.get(h["change_id"], {})
        hits.append(
            f'<details class="item"><summary><span class="tag v">{e(h.get("introduced_in"))}</span>'
            f'<span class="mono path">{e(h["file"])}:{e(h["line"])}</span>'
            f'<span class="title">{e(ch.get("title_zh") or h["change_id"])}</span>'
            f'<span class="tag t">{e(IMPACT_TYPE.get(ch.get("type"), ch.get("type") or ""))}</span></summary>'
            f'<div class="body"><p>{e(ch.get("description_zh"))}</p>'
            f'{_code(h.get("snippet", ""), h.get("snippet_start"), [h["line"]])}'
            f'<p class="src-link">規則 <code>{e(h["change_id"])}</code> · 官方說明 '
            f'<a href="{e(ch.get("official_url"))}">{e(ch.get("official_url"))}</a></p></div></details>')
    manual = "".join(f'<li><span class="tag v">{e(m["introduced_in"])}</span> {e(m["title_zh"])} '
                     f'<a href="{e(m["official_url"])}">官方說明</a></li>' for m in c.get("manual", []))
    cve_rows = "".join(
        f'<tr><td class="mono"><a href="{e(x.get("url"))}">{e(x["id"])}</a></td><td class="num">{e(x.get("cvss"))}</td>'
        f'<td>{KEV_TAG if x.get("kev") else ""}</td>'
        f'<td class="mono">{e(", ".join(x.get("fixed_in") or []))}</td></tr>'
        for x in sorted(cves, key=lambda x: (not x.get("kev"), -(x.get("cvss") or 0)))[:12])

    return f'''
<article class="card lane-a">
  <header>
    <div><span class="sub mono">{e(rt["subproject"])}/</span><h3>{e(lang)} <span class="mono">{e(d.get("version") or "?")}</span></h3>
      <div class="dim">來源：{e("、".join(d.get("evidence") or []) or "—")}</div></div>
    <span class="light {color}">{e(label)}</span>
  </header>
  <ul class="reasons">{reasons}</ul>
  <details class="block"><summary>已知漏洞 {len(cves)} 個{f"，其中 {len(kev)} 個已遭實際利用（CISA KEV）" if kev else ""}</summary>
    <table class="grid"><tr><th>CVE</th><th>CVSS</th><th></th><th>修補版本</th></tr>{cve_rows}</table></details>
  <h4>候選升級版本 <span class="dim">— 升到哪一版由你決定</span></h4>
  {options}
  <h4>相容性衝突 {len(c.get("hits", []))} 處 <span class="dim">— 檢查範圍 {e(c.get("from"))} → {e(c.get("scan_to"))}，依官方遷移指南整理的規則</span></h4>
  <div class="list">{"".join(hits) or "<p class='dim'>沒有命中。</p>"}</div>
  {f'<details class="block"><summary>需人工確認的變更 {len(c.get("manual", []))} 項（無法用規則偵測）</summary><ul class="manual">{manual}</ul></details>' if manual else ""}
</article>'''


# ───────────────────────────── Lane B ─────────────────────────────

def _model_panel(f: dict) -> str:
    mi = f.get("model_input") or {}
    top = mi.get("top3") or []
    probs = "".join(f'<div class="prob"><span>{e(t["label"])}</span>{_bar(t["p"], "first" if i == 0 else "")}</div>'
                    for i, t in enumerate(top))
    tok = mi.get("tokens")
    tok_txt = f'{tok} / 512 token{"（已截斷）" if mi.get("truncated") else ""}' if tok else "—"
    return f'''<div class="panel"><h5>CodeBERT 判斷</h5>
      <div class="kv"><span>判定</span><b>{e(f.get("model_label") or "—")}</b></div>
      <div class="kv"><span>輸入</span><b class="mono">{e(tok_txt)}</b></div>
      {probs or ""}</div>'''


def _finding(f: dict) -> str:
    tier = {"confirmed": ("確認漏洞", "red"), "review": ("建議複查", "yellow"), "rule_only": ("僅規則", "gray")}[f["tier"]]
    lines = sorted(set(f.get("lines") or [f["line"]]))
    conf = _bar(f.get("model_conf"), tier[1]) if f.get("model_conf") is not None else ""
    why = f'<p class="why">⚠ {e(f["why_review"])}</p>' if f.get("why_review") else ""
    return f'''
<details class="item finding {tier[1]}"><summary><span class="tag {tier[1]}">{tier[0]}</span>
  <span class="title">{e(f["category_zh"])}</span><span class="mono path">{e(f["file"])}:{e(",".join(map(str, lines)))}</span>
  <span class="conf">{conf}</span></summary>
  <div class="body">{why}
    <div class="cols">
      <div class="panel"><h5>Stage 1 · 規則定位</h5>
        <div class="kv"><span>規則</span><b class="mono">{e(", ".join(dict.fromkeys(f["rules"])))}</b></div>
        <div class="kv"><span>CWE</span><b class="mono">{e(f.get("cwe"))}</b></div>
        <div class="kv"><span>切片</span><b class="mono">第 {e(f.get("snippet_start"))}–{e(f.get("snippet_end"))} 行（所在函式）</b></div></div>
      {_model_panel(f)}
    </div>
    <h5>送進模型的函式切片</h5>
    {_code(f.get("snippet", ""), f.get("snippet_start"), lines)}
    <div class="cols"><div class="panel"><h5>會發生什麼事</h5><p>{e(f["impact"])}</p></div>
      <div class="panel"><h5>怎麼修</h5><p>{e(f["fix"])}</p></div></div>
  </div></details>'''


def _filtered(x: dict) -> str:
    return f'''
<details class="item finding gray"><summary><span class="tag gray">已過濾</span>
  <span class="title">規則：{e(x["category_zh"])}</span><span class="mono path">{e(x["file"])}:{e(x["line"])}</span>
  <span class="conf">{_bar(x.get("model_conf"), "green")}</span></summary>
  <div class="body"><p class="why ok">✓ {e(x["reason"])}（模型判為「{e(x["model_label"])}」）— 規則 <code>{e(x["rule"])}</code> 看到可疑寫法，
    但模型讀完整個函式後判斷不是漏洞，所以不顯示給使用者。</p>
    <div class="cols"><div class="panel"><h5>為什麼規則會標它</h5><p>規則只看語法樣式（例如變數組成的路徑、非字面量的查詢），看不出輸入是否已驗證或來自可信來源。</p></div>
      {_model_panel(x)}</div>
    {_code(x.get("snippet", ""), x.get("snippet_start"), [x["line"]])}
  </div></details>'''


# ───────────────────────────── page ─────────────────────────────

def render(review: dict) -> str:
    a, b = review["lane_a"], review["lane_b"]
    verdict = review["verdict"]
    vcls = "green" if verdict == "CLEAN" else "red" if verdict == "CONTINUE" else "yellow"
    vtxt = {"CLEAN": "可以上線：沒有確認漏洞", "CONTINUE": "尚未通過：有確認漏洞要修",
            "STOP_NOPROGRESS": "修復沒有進展，交由人工判斷", "STOP_MAXROUNDS": "已達修復輪數上限，交由人工判斷"}[verdict]
    hist = review["history"]
    hist_html = (f'<div class="history">紅燈 {" → ".join(f"<b>{n}</b>" for n in hist)}</div>' if len(hist) > 1 else "")
    resolved = "".join(f'<li>✓ {e(r["category_zh"])} <span class="mono">{e(r["file"])}</span>（原第 {e(r["line"])} 行）</li>'
                       for r in review.get("resolved", []))
    reds = sum(1 for r in a["runtimes"] if r["result"]["assessment"]["level"] == "red")
    a_hits = sum(len(r["result"]["compat"]["hits"]) for r in a["runtimes"])
    db = a.get("db") or {}
    t = review["timing"]
    per_file = "".join(f'<tr><td class="mono">{e(p["file"])}</td><td class="num">{p["lines"]}</td><td class="num">{p["seconds"]}</td>'
                       f'<td class="num">{p["confirmed"]}</td><td class="num">{p["disputed"]}</td><td class="num">{p["filtered"]}</td></tr>'
                       for p in b["per_file"])
    stages_a = [("版本風險評估", f'{len(a["runtimes"])} 個執行環境 · {reds} 紅燈'), ("相容性分析", f"{a_hits} 處衝突"),
                ("衝突評估", "交給 AI 助理判斷"), ("升級決策", "由你選擇版本")]
    stages_b = [("規則定位", f'{b["semgrep_hits"]} 處命中'), ("函式切片", f'{b["model_calls"]} 段'),
                ("CodeBERT", f'{b["model_calls"]} 次判斷'),
                ("決策融合", f'{b["confirmed"]} 確認 · {b["review"]} 複查 · {b["filtered_count"]} 過濾')]

    def strip(name, stages, anchor):
        cells = "".join(f'<a class="stage s{i+1}" href="#{anchor}"><small>{"Stage 1" if i < 2 else "Stage 2"}</small>'
                        f'<b>{e(n)}</b><span>{e(v)}</span></a>' for i, (n, v) in enumerate(stages))
        return f'<div class="lane"><div class="lane-name">{name}</div>{cells}</div>'

    return f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>NetLens Review · {e(review["project_name"])}</title>
<style>{CSS}</style></head><body>
<header class="top">
  <div class="brand">▌NetLens <span>Review</span></div>
  <div class="meta mono">{e(review["project_name"])} · {e(review["started_at"][:19].replace("T", " "))} · 第 {len(hist)} 輪 · 全程本機，未連網</div>
</header>
<section class="verdict {vcls}"><div><div class="v-label">上線前整合檢查</div><div class="v-text">{e(vtxt)}</div>{hist_html}</div>
  <div class="v-nums"><div><b>{b["confirmed"]}</b><span>確認漏洞</span></div><div><b>{b["review"]}</b><span>建議複查</span></div>
  <div><b>{b["filtered_count"]}</b><span>誤報已過濾</span></div><div><b>{reds}</b><span>執行環境紅燈</span></div></div></section>
{f'<section class="resolved"><h4>本輪已修復</h4><ul>{resolved}</ul></section>' if resolved else ""}
<section class="pipeline">
  {strip("Lane A · 第三方執行環境", stages_a, "lane-a")}
  {strip("Lane B · 第一方原始碼", stages_b, "lane-b")}
</section>

<h2 id="lane-b">Lane B · 第一方原始碼 <span class="dim">{b["files"]} 個檔案 · {b["lines"]:,} 行</span></h2>
<p class="lede">規則先圈出可疑的位置，再把整個所在函式交給 CodeBERT 判斷真假。點開任一項可以看到兩個引擎各自的判斷依據。</p>
<div class="list">{"".join(_finding(f) for f in b["findings"]) or "<p class='ok big'>✓ 沒有需要處理的項目</p>"}</div>
<details class="block"><summary>⚪ 已過濾的誤報 {b["filtered_count"]} 個 — 規則標到、但模型判定為正常程式</summary>
  <div class="list">{"".join(_filtered(x) for x in b["filtered"])}</div></details>

<h2 id="lane-a">Lane A · 第三方執行環境 <span class="dim">{len(a["runtimes"])} 個子專案 · 快照 {e(db.get("date"))}</span></h2>
<p class="lede">程式寫得再安全，跑在已停止維護的執行環境上仍有風險。NetLens 比對本地快照給燈號，並算出每個升級選項要改哪些程式。</p>
<div class="cards">{"".join(_runtime_card(rt) for rt in a["runtimes"]) or "<p class='dim'>沒有偵測到執行環境版本設定。</p>"}</div>

<details class="block"><summary>執行細節：耗時、引擎、逐檔結果</summary>
  <div class="cols"><div class="panel"><h5>耗時</h5>
    <div class="kv"><span>總計</span><b>{t["total_s"]} s</b></div>
    <div class="kv"><span>Lane A</span><b>{t["lane_a_s"]} s</b></div>
    <div class="kv"><span>Lane B</span><b>{t["lane_b_s"]} s（模型載入 {b["timing"].get("load_s", 0)} s · 推論 {b["timing"]["model_s"]} s）</b></div></div>
  <div class="panel"><h5>引擎</h5>
    <div class="kv"><span>規則</span><b>{e(b.get("engine", {}).get("rules", "—"))}，Semgrep 平行 {e(b.get("engine", {}).get("semgrep_parallel"))}</b></div>
    <div class="kv"><span>模型</span><b>{e(b.get("engine", {}).get("model", "—"))} · {e(b.get("engine", {}).get("device", ""))}</b></div>
    <div class="kv"><span>漏洞資料</span><b>endoflife.date · NVD · CISA KEV（{e(db.get("date"))}）</b></div></div></div>
  <table class="grid"><tr><th>檔案</th><th>行數</th><th>秒</th><th>確認</th><th>不一致</th><th>過濾</th></tr>{per_file}</table>
</details>
<footer>NetLens 是輔助檢測：規則與模型都可能漏掉寫法不同的問題，修改後仍需執行測試。報告由 netlens_review {e(review["version"])} 產生。</footer>
</body></html>'''


CSS = """
:root{--bg:#0e1116;--panel:#151a22;--panel2:#1b212b;--line:#262e3a;--fg:#d8dee9;--dim:#8a94a6;--amber:#f2a93b;
--red:#ef5350;--yellow:#e8c547;--green:#4caf7d;--gray:#7b8494;--mono:"JetBrains Mono","Cascadia Code",Consolas,monospace}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Noto Sans TC","Microsoft JhengHei",system-ui,sans-serif;padding:0 40px 60px;max-width:1280px;margin:auto}
a{color:var(--amber)}code,.mono{font-family:var(--mono)}.dim{color:var(--dim);font-weight:400;font-size:.85em}
.top{display:flex;justify-content:space-between;align-items:baseline;padding:22px 0;border-bottom:1px solid var(--line)}
.brand{font:700 22px var(--mono);color:var(--amber)}.brand span{color:var(--fg);font-weight:400}.meta{color:var(--dim);font-size:13px}
.verdict{display:flex;justify-content:space-between;align-items:center;margin:24px 0;padding:24px 28px;border-radius:10px;background:var(--panel);border-left:6px solid}
.verdict.red{border-color:var(--red)}.verdict.green{border-color:var(--green)}.verdict.yellow{border-color:var(--yellow)}
.v-label{color:var(--dim);font-size:13px}.v-text{font-size:26px;font-weight:700}.history{font-family:var(--mono);margin-top:6px;color:var(--dim)}.history b{color:var(--fg);font-size:18px}
.v-nums{display:flex;gap:28px}.v-nums div{text-align:center}.v-nums b{display:block;font:700 34px var(--mono)}.v-nums span{color:var(--dim);font-size:12px}
.verdict.red .v-nums div:first-child b{color:var(--red)}
.resolved{background:#13241c;border:1px solid #23462f;border-radius:8px;padding:10px 20px;margin-bottom:20px}.resolved h4{margin:6px 0;color:var(--green)}.resolved ul{margin:0;padding-left:18px}
.pipeline{display:grid;gap:10px;margin:10px 0 30px}.lane{display:grid;grid-template-columns:200px repeat(4,1fr);gap:8px;align-items:stretch}
.lane-name{font-weight:700;display:flex;align-items:center;font-size:14px}
.stage{display:block;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px;text-decoration:none;color:var(--fg);position:relative}
.stage:hover{border-color:var(--amber)}.stage small{color:var(--dim);font:11px var(--mono)}.stage b{display:block}.stage span{font:13px var(--mono);color:var(--amber)}
.stage.s3,.stage.s4{background:#1e1a14;border-color:#3a3020}
h2{margin:40px 0 4px;font-size:22px;border-bottom:1px solid var(--line);padding-bottom:8px}.lede{color:var(--dim);margin:6px 0 16px}
.list{display:grid;gap:8px}.item{background:var(--panel);border:1px solid var(--line);border-radius:8px}
.item>summary{list-style:none;cursor:pointer;display:grid;grid-template-columns:auto auto 1fr auto;gap:12px;align-items:center;padding:12px 16px}
.item>summary::-webkit-details-marker{display:none}.item[open]>summary{border-bottom:1px solid var(--line)}
.lane-a .item>summary{grid-template-columns:auto auto 1fr auto}
.item .title{font-weight:600}.path{color:var(--dim);font-size:13px}.body{padding:14px 18px}
.finding.red{border-left:4px solid var(--red)}.finding.yellow{border-left:4px solid var(--yellow)}.finding.gray{border-left:4px solid var(--gray)}
.tag{font:600 12px var(--mono);padding:2px 8px;border-radius:4px;background:var(--panel2);white-space:nowrap}
.tag.red{background:#3a1718;color:#ff8a87}.tag.yellow{background:#3a3214;color:var(--yellow)}.tag.gray{background:#262b33;color:#aab2c0}.tag.v{color:var(--amber)}.tag.t{color:var(--dim)}
.conf{display:flex;align-items:center;gap:8px}.bar{display:inline-block;width:110px;height:8px;background:var(--panel2);border-radius:4px;overflow:hidden}
.bar i{display:block;height:100%;background:var(--dim)}.bar.red i{background:var(--red)}.bar.yellow i{background:var(--yellow)}.bar.green i,.bar.first i{background:var(--green)}
.pct{font:12px var(--mono);color:var(--dim)}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:10px 0}.panel{background:var(--panel2);border-radius:6px;padding:10px 14px}
h5{margin:4px 0 8px;font-size:13px;color:var(--amber);font-weight:600}h4{margin:20px 0 8px}
.kv{display:flex;gap:12px;font-size:14px;padding:2px 0}.kv span{color:var(--dim);min-width:56px}.prob{display:grid;grid-template-columns:110px auto auto;gap:8px;align-items:center;font-size:13px}
.why{background:#2a2414;border-radius:6px;padding:8px 12px;margin:0 0 10px}.why.ok{background:#13241c}
.code{background:#0a0d12;border:1px solid var(--line);border-radius:6px;overflow:auto;margin:8px 0;max-height:520px}
.code table{border-collapse:collapse;font:13px/1.55 var(--mono);width:100%}.code td{padding:0 10px;white-space:pre}.ln{color:#4b5566;text-align:right;user-select:none;width:1%}
.code tr.hit{background:#3a1718}.code tr.hit .ln{color:var(--red)}.more{color:var(--dim);font-size:12px;padding:4px 10px}
.cards{display:grid;gap:18px}.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:20px 24px}
.card header{display:flex;justify-content:space-between;align-items:flex-start}.card h3{margin:2px 0;font-size:24px}.sub{color:var(--dim);font-size:13px}
.light{font-weight:700;padding:6px 14px;border-radius:20px;font-size:15px}.light.red{background:#3a1718;color:#ff8a87}.light.yellow{background:#3a3214;color:var(--yellow)}.light.green{background:#13241c;color:var(--green)}.light.gray{background:#262b33}
.reasons{margin:12px 0;padding-left:20px;color:#c3cad6}
.grid{width:100%;border-collapse:collapse;font-size:14px;margin:6px 0}.grid th{text-align:left;color:var(--dim);font-weight:500;border-bottom:1px solid var(--line);padding:6px 8px}
.grid td{padding:6px 8px;border-bottom:1px solid #1d232d}.grid tr.default td{background:#221d12}.num{text-align:center;font-family:var(--mono)}
.warn{color:var(--yellow)}.ok{color:var(--green)}.big{font-size:20px}
.block{margin:14px 0;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 16px}.block>summary{cursor:pointer;font-weight:600}
.manual li{margin:4px 0}.src-link{font-size:13px;color:var(--dim)}
footer{margin-top:40px;color:var(--dim);font-size:13px;border-top:1px solid var(--line);padding-top:14px}
@media (max-width:900px){.lane{grid-template-columns:1fr 1fr}.cols{grid-template-columns:1fr}body{padding:0 16px}}
"""
