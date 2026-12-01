# -*- coding: utf-8 -*-
"""
版本檢查驗收：對 tests/fixtures/version_check/ 下每個測試專案執行，與 expected.json 比對，
並整理海報需要的數字。所有數字都來自實際執行結果。

  cd reviewer
  python tests/fixtures/version_check/evaluate.py                      # 無 AI 模式
  python tests/fixtures/version_check/evaluate.py --mode ai --llm local_vllm \
         --llm-base-url http://localhost:11434/v1 --llm-model qwen3:4b-instruct
  [--out eval.json] [--only php81_app,php84_clean]
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REVIEWER = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, REVIEWER)

from version_check.cli import run  # noqa: E402
from version_check.db import VersionDB  # noqa: E402


def evaluate_fixture(name, args):
    root = os.path.join(HERE, name)
    exp = json.load(open(os.path.join(root, "expected.json"), encoding="utf-8"))
    lang = exp["language"]
    crange = tuple(exp["fp_compat_range"]) if exp.get("fp_compat_range") else None
    res = run(root, args.mode, args.llm, args.db, use_runtime=False, languages=(lang,),
              llm_base_url=args.llm_base_url, llm_model=args.llm_model, compat_range=crange)
    L = next((x for x in res["languages"] if x["detect"]["language"] == lang), None)
    out = {"fixture": name, "language": lang, "timing": res["timing"]}
    if L is None:
        out["error"] = "沒有偵測到該語言"
        return out, res
    a, c = L["assessment"], L["compat"]
    cve_ids = {x["id"] for x in a["cves"]}
    out.update({
        "version": L["detect"]["version"], "level": a["level"], "expected_level": exp["expected_level"],
        "level_ok": a["level"] == exp["expected_level"],
        "expected_cves_found": [x for x in exp.get("expected_cves", []) if x in cve_ids],
        "expected_cves_missing": [x for x in exp.get("expected_cves", []) if x not in cve_ids],
        "target": c.get("target"),
        "applicable_changes": len(c.get("applicable", [])),
    })
    planted = {(x["file"], x["line"], x["change_id"]): x for x in exp["conflicts"]}
    hits = {(h["file"], h["line"], h["change_id"]): h for h in c.get("hits", [])}
    found = [k for k in planted if k in hits]
    out["planted"] = len(planted)
    out["detected"] = len(found)
    out["missed"] = [f"{k[0]}:{k[1]} {k[2]}" for k in planted if k not in hits]
    out["extra_hits"] = [f"{k[0]}:{k[1]} {k[2]}" for k in hits if k not in planted]
    out["false_positives"] = len(out["extra_hits"])
    if args.mode == "ai":
        agree, rows = 0, []
        for k in found:
            ai = hits[k].get("ai", {})
            ok = ai.get("impact") == planted[k]["expected_impact"]
            agree += ok
            rows.append({"loc": f"{k[0]}:{k[1]}", "change_id": k[2], "expected": planted[k]["expected_impact"],
                         "llm": ai.get("impact"), "agree": ok, "confidence": ai.get("confidence"),
                         "suggested_fix": ai.get("suggested_fix"), "latency_s": ai.get("latency_s")})
        out["ai_agree"] = agree
        out["ai_total"] = len(found)
        out["ai_rows"] = rows
    return out, res


def main():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("ai", "manual"), default="manual")
    ap.add_argument("--llm", default="local_vllm")
    ap.add_argument("--llm-base-url")
    ap.add_argument("--llm-model")
    ap.add_argument("--db")
    ap.add_argument("--only")
    ap.add_argument("--out")
    args = ap.parse_args()
    names = sorted(d for d in os.listdir(HERE) if os.path.exists(os.path.join(HERE, d, "expected.json")))
    if args.only:
        names = [n for n in names if n in args.only.split(",")]
    db = VersionDB(args.db)
    report = {"db_date": db.date, "mode": args.mode, "llm_model": args.llm_model, "fixtures": []}
    full = {}
    for n in names:
        r, res = evaluate_fixture(n, args)
        report["fixtures"].append(r)
        full[n] = res
        print(f"\n[{n}] {r.get('version')} → {r.get('level')}（預期 {r.get('expected_level')}）"
              f"{'✓' if r.get('level_ok') else '✗'}")
        if r.get("expected_cves_found") or r.get("expected_cves_missing"):
            print(f"  指定 CVE：找到 {r['expected_cves_found']}，缺少 {r['expected_cves_missing']}")
        print(f"  建議版本 {r.get('target')}，適用變更 {r.get('applicable_changes')} 項")
        print(f"  埋入衝突偵測：{r.get('detected')}/{r.get('planted')}；多出命中（誤報）{r.get('false_positives')}")
        for m in r.get("missed", []):
            print(f"    漏抓 {m}")
        for m in r.get("extra_hits", []):
            print(f"    多抓 {m}")
        if "ai_agree" in r:
            print(f"  AI impact 與人工判斷一致：{r['ai_agree']}/{r['ai_total']}")
            for row in r["ai_rows"]:
                print(f"    {'✓' if row['agree'] else '✗'} {row['loc']} 預期 {row['expected']} / LLM {row['llm']}")
        print(f"  耗時 {r['timing']}")
    # 變更項目統計
    print("\n[變更項目]")
    for lang in ("php", "nodejs", "python"):
        ch = db.changes(lang)
        if ch:
            d = sum(1 for c in ch if c.get("detectable"))
            print(f"  {lang}：{len(ch)} 項（可偵測 {d}、需人工 {len(ch) - d}）")
            report.setdefault("changes", {})[lang] = {"total": len(ch), "detectable": d, "manual": len(ch) - d}
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump({"summary": report, "results": full}, f, ensure_ascii=False, indent=1)
        print(f"\n已輸出 {args.out}")


if __name__ == "__main__":
    main()
