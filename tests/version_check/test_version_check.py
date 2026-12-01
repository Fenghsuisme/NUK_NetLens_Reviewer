# -*- coding: utf-8 -*-
"""
版本檢查單元測試（不連網、不需要 Semgrep / LLM）

  cd reviewer && python -m unittest discover -s tests/version_check -v
"""
import json
import os
import shutil
import sys
import tempfile
import unittest

REVIEWER = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REVIEWER)

from version_check import advisor, agent, assess, cli, compat, detect  # noqa: E402
from version_check import versions as V  # noqa: E402


# ══════════════════════════════════════════════════
#  版本範圍解析
# ══════════════════════════════════════════════════
class TestVersions(unittest.TestCase):
    def test_lowest_in_constraint(self):
        cases = {
            "^8.1": "8.1", "~8.1.0": "8.1.0", ">=8.1 <8.4": "8.1", "8.1.*": "8.1",
            ">=7.4 || ^8.0": "7.4", "^7.4|^8.0": "7.4",
            "16": "16", "16.x": "16", ">=16.0.0": "16.0.0", ">=14 <17": "14",
            ">=3.10": "3.10", "~=3.10": "3.10", ">=3.10,<3.13": "3.10", "==3.10.*": "3.10",
            "python-3.10.4": "3.10.4", "v18.19.0": "18.19.0",
            ">=8.1 >=8.2": "8.2",
        }
        for c, want in cases.items():
            self.assertEqual(V.lowest_in_constraint(c), want, c)

    def test_only_upper_bound(self):
        self.assertIsNone(V.lowest_in_constraint("<9"))
        self.assertIsNone(V.lowest_in_constraint(""))

    def test_cycle_of(self):
        self.assertEqual(V.cycle_of("8.1.2", "php"), "8.1")
        self.assertEqual(V.cycle_of("16.20.2", "nodejs"), "16")
        self.assertEqual(V.cycle_of("3.10", "python"), "3.10")
        self.assertEqual(V.cycle_of("8", "php"), "8.0")

    def test_cmp_and_range(self):
        self.assertEqual(V.cmp("8.2.35", "8.2.4"), 1)
        self.assertEqual(V.cmp("8.1", "8.1.0"), 0)
        r = {"start": "8.3.0", "end_excl": "8.3.36"}
        self.assertTrue(V.in_range("8.3.0", r))
        self.assertTrue(V.in_range("8.3.35", r))
        self.assertFalse(V.in_range("8.3.36", r))
        self.assertFalse(V.in_range("8.2.99", r))
        self.assertTrue(V.in_range("3.12.0", {"exact": "3.12.0"}))
        self.assertFalse(V.in_range("3.12.1", {"exact": "3.12.0"}))
        self.assertTrue(V.in_range("1.0", {"end_incl": "1.0"}))
        self.assertFalse(V.in_range("1.0", {}))


# ══════════════════════════════════════════════════
#  分級規則（用假的快照，不寫死真實 CVE）
# ══════════════════════════════════════════════════
class FakeDB:
    def __init__(self, cycles, cves, date="2026-11-25"):
        self._c, self._v, self.date = cycles, cves, date
        self.generated_at = date + "T00:00:00+08:00"

    def product(self, lang):
        return {"cycles": self._c, "cves": self._v}

    def cycles(self, lang):
        return self._c

    def cycle(self, lang, name):
        return next((c for c in self._c if c["cycle"] == name), None)

    def cves(self, lang):
        return self._v


CYCLES = [
    {"cycle": "9.2", "eoas": "2028-01-01", "eol": "2029-01-01", "latest": "9.2.3", "supported": True},
    {"cycle": "9.1", "eoas": "2025-01-01", "eol": "2027-06-01", "latest": "9.1.20", "supported": True},
    {"cycle": "9.0", "eoas": "2024-01-01", "eol": "2026-12-01", "latest": "9.0.40", "supported": True},
    {"cycle": "8.9", "eoas": "2023-01-01", "eol": "2025-01-01", "latest": "8.9.99", "supported": False},
]


def cve(i, cvss, kev=False, ranges=None):
    return {"id": f"CVE-T-{i}", "cvss": cvss, "kev": kev, "fixed_in": [],
            "affected": ranges or [{"start": "9.0.0", "end_excl": "9.0.30"}], "url": ""}


def det(version, distro=None, source="config_only"):
    return {"language": "php", "version": version, "source": source, "distro_package": distro}


class TestAssess(unittest.TestCase):
    def test_green(self):
        r = assess.assess(det("9.2.3"), FakeDB(CYCLES, [cve(1, 5.0)]))
        self.assertEqual(r["level"], "green")

    def test_yellow_other_cve(self):
        r = assess.assess(det("9.0.10"), FakeDB(CYCLES, [cve(1, 7.5)]))
        self.assertEqual(r["level"], "yellow")

    def test_red_kev(self):
        r = assess.assess(det("9.0.10"), FakeDB(CYCLES, [cve(1, 5.0, kev=True)]))
        self.assertEqual(r["level"], "red")

    def test_red_cvss(self):
        r = assess.assess(det("9.0.10"), FakeDB(CYCLES, [cve(1, 9.0)]))
        self.assertEqual(r["level"], "red")

    def test_red_eol_without_cve(self):
        r = assess.assess(det("8.9.1"), FakeDB(CYCLES, []))
        self.assertEqual(r["level"], "red")
        # 停止維護 → 沒有「最小變動」
        self.assertNotIn("minimal", r["options"])
        self.assertEqual(r["target"], "9.2.3")

    def test_eol_is_judged_by_snapshot_date(self):
        # 9.0 的 eol 是 2026-12-01：快照日期之後就算停止維護
        r = assess.assess(det("9.0.40"), FakeDB(CYCLES, [], date="2026-12-02"))
        self.assertEqual(r["level"], "red")

    def test_options_and_default_is_steady(self):
        r = assess.assess(det("9.0.10"), FakeDB(CYCLES, [cve(1, 7.5)]))
        o = r["options"]
        self.assertEqual(o["minimal"]["version"], "9.0.40")
        # 9.0 剩 6 天、9.1 剩約 6 個月 → 穩健要剩 ≥ 12 個月，挑 9.2
        self.assertEqual(o["steady"]["version"], "9.2.3")
        self.assertEqual(o["latest"]["version"], "9.2.3")
        self.assertEqual((r["target_key"], r["target"]), ("steady", "9.2.3"))

    def test_steady_is_nearest_line_with_a_year_left(self):
        cyc = CYCLES + [{"cycle": "9.3", "eoas": "2029-01-01", "eol": "2030-01-01",
                         "latest": "9.3.0", "supported": True}]
        r = assess.assess(det("9.0.10"), FakeDB(cyc, [cve(1, 7.5)]))
        self.assertEqual(r["options"]["steady"]["version"], "9.2.3")
        self.assertEqual(r["options"]["latest"]["version"], "9.3.0")

    def test_avoid_lines_still_hit_by_serious_cve(self):
        bad = cve(2, 9.8, kev=True, ranges=[{"start": "9.2.0", "end_excl": "9.2.99"}])
        cyc = CYCLES + [{"cycle": "9.3", "eoas": "2029-01-01", "eol": "2030-01-01",
                         "latest": "9.3.0", "supported": True}]
        r = assess.assess(det("9.0.10"), FakeDB(cyc, [cve(1, 7.5), bad]))
        self.assertEqual(r["options"]["steady"]["version"], "9.3.0")

    def test_lts_only_when_marked(self):
        cyc = [{"cycle": "26", "eol": "2029-04-30", "latest": "26.1.0", "lts": True, "supported": True},
               {"cycle": "25", "eol": "2028-06-01", "latest": "25.9.0", "lts": False, "supported": True},
               {"cycle": "24", "eol": "2028-04-30", "latest": "24.2.0", "lts": True, "supported": True}]
        r = assess.assess({"language": "nodejs", "version": "16.0.0", "source": "config_only",
                           "distro_package": None}, FakeDB(cyc, []))
        self.assertEqual(r["options"]["steady"]["version"], "24.2.0")
        self.assertEqual(r["options"]["latest"]["version"], "26.1.0")

    def test_requested_target(self):
        db = FakeDB(CYCLES, [cve(1, 7.5)])
        self.assertEqual(assess.assess(det("9.0.10"), db, "minimal")["target"], "9.0.40")
        r = assess.assess(det("9.0.10"), db, "9.1")  # 只給版本線 → 該線最新修補版
        self.assertEqual((r["target_key"], r["target"]), ("custom", "9.1.20"))
        self.assertEqual(assess.assess(det("9.0.10"), db, "9.1.5")["target"], "9.1.5")
        with self.assertRaises(assess.TargetError):
            assess.assess(det("9.0.10"), db, "8.9")

    def test_missing_named_option_falls_back(self):
        r = assess.assess(det("8.9.1"), FakeDB(CYCLES, []), "minimal")
        self.assertEqual(r["target"], "9.2.3")
        self.assertTrue(any("最小變動" in n for n in r["notes"]))

    def test_green_defaults_to_minimal(self):
        r = assess.assess(det("9.2.1"), FakeDB(CYCLES, []))
        self.assertEqual(r["level"], "green")
        self.assertEqual(r["target"], "9.2.3")

    def test_cve_only_matches_its_range(self):
        r = assess.assess(det("9.0.30"), FakeDB(CYCLES, [cve(1, 9.8, kev=True)]))
        self.assertEqual(r["level"], "green")

    def test_unknown_without_version(self):
        r = assess.assess(det(None), FakeDB(CYCLES, []))
        self.assertEqual(r["level"], "unknown")


# ══════════════════════════════════════════════════
#  發行版 backport 判斷
# ══════════════════════════════════════════════════
class TestBackport(unittest.TestCase):
    def test_check_backport(self):
        log = "php8.1 (8.1.2-1ubuntu2.20) jammy-security\n  * SECURITY UPDATE: CVE-T-1\n"
        self.assertEqual(assess.check_backport(["CVE-T-1", "CVE-T-2"], log), {"CVE-T-1"})
        self.assertIsNone(assess.check_backport(["CVE-T-1"], None))

    def test_patched_by_distro_is_not_red(self):
        db = FakeDB(CYCLES, [cve(1, 9.8, kev=True)])
        r = assess.assess(det("9.0.10", distro="debian", source="runtime"), db,
                          changelog_reader=lambda lang, d: "  * SECURITY UPDATE: CVE-T-1")
        self.assertEqual(r["level"], "green")
        self.assertTrue(r["cves"][0]["patched_by_distro"])

    def test_distro_changelog_missing_falls_back(self):
        db = FakeDB(CYCLES, [cve(1, 9.8, kev=True)])
        r = assess.assess(det("9.0.10", distro="debian", source="runtime"), db,
                          changelog_reader=lambda lang, d: None)
        self.assertEqual(r["level"], "red")
        self.assertTrue(any("backport" in n for n in r["notes"]))

    def test_partial_backport(self):
        db = FakeDB(CYCLES, [cve(1, 9.8, kev=True), cve(2, 6.0)])
        r = assess.assess(det("9.0.10", distro="rpm", source="runtime"), db,
                          changelog_reader=lambda lang, d: "- fix CVE-T-1")
        self.assertEqual(r["level"], "yellow")


# ══════════════════════════════════════════════════
#  LLM 回傳處理
# ══════════════════════════════════════════════════
class FakeBackend:
    name, model = "fake", "fake"

    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = 0

    def complete(self, system, user):
        self.calls += 1
        r = self.replies.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


HIT = {"file": "a.php", "line": 3, "code": "utf8_encode($s);", "snippet": "function f($s) {\n  utf8_encode($s);\n}",
       "snippet_start": 2, "change_id": "x"}
CHANGE = {"id": "x", "introduced_in": "8.2", "type": "deprecated", "title_zh": "t", "description_zh": "d",
          "official_url": "https://example.invalid"}
GOOD = json.dumps({"impact": "warning", "explanation_zh": "第 3 行", "suggested_fix": "mb_convert_encoding",
                   "confidence": "high"}, ensure_ascii=False)


class TestAdvisor(unittest.TestCase):
    def test_parse_plain_and_fenced(self):
        self.assertEqual(advisor.parse_response(GOOD)["impact"], "warning")
        self.assertEqual(advisor.parse_response("```json\n" + GOOD + "\n```")["impact"], "warning")
        self.assertEqual(advisor.parse_response("好的：\n" + GOOD + "\n以上")["impact"], "warning")

    def test_parse_rejects_invalid(self):
        self.assertIsNone(advisor.parse_response("not json"))
        self.assertIsNone(advisor.parse_response('{"impact": "maybe"}'))
        self.assertIsNone(advisor.parse_response(""))

    def test_lenient_unescaped_quotes(self):
        raw = ('{"impact": "warning", "explanation_zh": "第 25 行", '
               '"suggested_fix": "return "Hello $name";", "confidence": "high"}')
        r = advisor.parse_response(raw)
        self.assertEqual((r["impact"], r["suggested_fix"], r["confidence"]),
                         ("warning", 'return "Hello $name";', "high"))
        self.assertTrue(r["lenient_parse"])

    def test_bad_confidence_becomes_low(self):
        r = advisor.parse_response('{"impact": "none", "confidence": "very"}')
        self.assertEqual(r["confidence"], "low")

    def test_retry_once_then_success(self):
        b = FakeBackend(["抱歉我不能", GOOD])
        r = advisor.advise_hit(b, HIT, CHANGE, "php", "8.1.0", "8.4.28")
        self.assertEqual((r["impact"], r["attempts"], b.calls), ("warning", 2, 2))

    def test_two_failures_marked_unknown(self):
        b = FakeBackend(["nope", "still nope"])
        r = advisor.advise_hit(b, HIT, CHANGE, "php", "8.1.0", "8.4.28")
        self.assertEqual((r["impact"], b.calls), ("unknown", 2))
        self.assertIn("raw", r)

    def test_backend_error_marked_unknown(self):
        r = advisor.advise_hit(FakeBackend([RuntimeError("down")]), HIT, CHANGE, "php", "8.1.0", "8.4.28")
        self.assertEqual(r["impact"], "unknown")

    def test_prompt_has_only_snippet(self):
        p = advisor.build_prompt(HIT, CHANGE, "php", "8.1.0", "8.4.28")
        self.assertIn("   3|   utf8_encode($s);", p)
        self.assertIn("https://example.invalid", p)


# ══════════════════════════════════════════════════
#  偵測與相容性區間
# ══════════════════════════════════════════════════
class TestDetect(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d)

    def w(self, name, text):
        with open(os.path.join(self.d, name), "w", encoding="utf-8") as f:
            f.write(text)

    def test_php_composer_range(self):
        self.w("composer.json", '{"require": {"php": "^8.1"}}')
        r = detect.detect(self.d, "php", use_runtime=False)
        self.assertEqual((r["version"], r["source"], r["constraint"]), ("8.1.0", "config_only", "^8.1"))

    def test_platform_pin_wins_over_range(self):
        self.w("composer.json", '{"require": {"php": "^8.1"}, "config": {"platform": {"php": "8.1.27"}}}')
        self.assertEqual(detect.detect(self.d, "php", use_runtime=False)["version"], "8.1.27")

    def test_dockerfile(self):
        self.w("Dockerfile", "FROM php:8.2-apache\n")
        self.w("index.php", "<?php echo 1;")
        r = detect.detect(self.d, "php", use_runtime=False)
        self.assertEqual(r["version"], "8.2.0")
        self.assertIn("Dockerfile:1", r["evidence"])

    def test_node_sources(self):
        self.w("package.json", '{"engines": {"node": ">=16"}}')
        self.assertEqual(detect.detect(self.d, "nodejs", use_runtime=False)["version"], "16.0.0")
        self.w(".nvmrc", "v16.20.2\n")
        self.assertEqual(detect.detect(self.d, "nodejs", use_runtime=False)["version"], "16.20.2")

    def test_python_sources(self):
        self.w("pyproject.toml", '[project]\nname="x"\nrequires-python = ">=3.10"\n')
        self.assertEqual(detect.detect(self.d, "python", use_runtime=False)["version"], "3.10.0")

    def test_runtime_preferred_and_missing_runtime_ok(self):
        self.w("composer.json", '{"require": {"php": "^8.1"}}')
        orig = detect.shutil.which
        try:
            detect.shutil.which = lambda c: "/usr/local/bin/" + c
            r = detect.detect(self.d, "php", runner=lambda cmd: "PHP 8.3.6 (cli) (built: Apr 1 2026)")
            self.assertEqual((r["version"], r["source"]), ("8.3.6", "runtime"))
            detect.shutil.which = lambda c: None
            r = detect.detect(self.d, "php")
            self.assertEqual((r["version"], r["source"]), ("8.1.0", "config_only"))
        finally:
            detect.shutil.which = orig

    def test_language_not_used(self):
        self.assertIsNone(detect.detect(self.d, "nodejs", use_runtime=False))


class TestApplicable(unittest.TestCase):
    CH = [{"id": a, "introduced_in": v} for a, v in (("a", "8.2"), ("b", "8.3"), ("c", "8.4"), ("d", "8.5"))]

    def test_range(self):
        ids = [c["id"] for c in compat.applicable_changes(self.CH, "8.1.0", "8.4.28", "php")]
        self.assertEqual(ids, ["a", "b", "c"])
        ids = [c["id"] for c in compat.applicable_changes(self.CH, "8.2.5", "8.3.37", "php")]
        self.assertEqual(ids, ["b"])
        self.assertEqual(compat.applicable_changes(self.CH, "8.4.1", "8.4.28", "php"), [])
        self.assertEqual(compat.applicable_changes(self.CH, "8.1.0", None, "php"), [])

    def test_node_major(self):
        ch = [{"id": "x", "introduced_in": "18"}, {"id": "y", "introduced_in": "22"}]
        ids = [c["id"] for c in compat.applicable_changes(ch, "16.0.0", "20.1.0", "nodejs")]
        self.assertEqual(ids, ["x"])


class TestSnippet(unittest.TestCase):
    def test_psr12_brace_on_next_line(self):
        src = ("<?php\nclass R\n{\n    public static function db(string $dsn): mixed\n    {\n"
               "        $c = odbc_connect($dsn, 'u', 'p');\n        if (!is_resource($c)) {\n"
               "            return null;\n        }\n        return $c;\n    }\n}\n")
        s, e = compat._brace_function(src.split("\n"), 6)  # 第 7 行（0-based 6）
        self.assertEqual((s + 1, e + 1), (4, 11))

    def test_js_function(self):
        src = "const a = 1;\nfunction f(x) {\n  if (x) {\n    return util.isString(x);\n  }\n}\n"
        s, e = compat._brace_function(src.split("\n"), 3)
        self.assertEqual((s + 1, e + 1), (2, 6))


class TestPostfilter(unittest.TestCase):
    def test_declared_property(self):
        src = "<?php\nclass A {\n  private ?int $x = null;\n  function f() {\n    $this->x = 1;\n    $this->y = 2;\n  }\n}\n"
        self.assertFalse(compat.pf_php_undeclared_property(src, 5, {}))
        self.assertTrue(compat.pf_php_undeclared_property(src, 6, {}))


# ══════════════════════════════════════════════════
#  候選版本的代價、agent 模式輸出
# ══════════════════════════════════════════════════
class TestOptionCostAndAgent(unittest.TestCase):
    HITS = [{"file": "a.php", "line": i, "code": "x", "change_id": f"c{i}", "introduced_in": v,
             "snippet": "x", "snippet_start": i} for i, v in ((1, "8.2"), (2, "8.3"), (3, "8.4"))]

    def test_option_cost_counts_by_introduced_in(self):
        manual = [{"id": "m", "introduced_in": "8.4"}]
        c = cli._option_cost({"version": "8.3.37"}, "8.1.0", self.HITS, manual, "8.4", "php")
        self.assertEqual((c["hits"], c["manual_changes"], c["beyond_coverage"]), (2, 0, False))
        c = cli._option_cost({"version": "8.6.0"}, "8.1.0", self.HITS, manual, "8.4", "php")
        self.assertEqual((c["hits"], c["manual_changes"], c["beyond_coverage"]), (3, 1, True))

    def _result(self):
        chg = [{"id": h["change_id"], "introduced_in": h["introduced_in"], "type": "deprecated",
                "title_zh": "t", "description_zh": "d", "official_url": "u"} for h in self.HITS]
        return {"project": "/p", "db": {"date": "2026-11-25"}, "languages": [{
            "detect": {"language": "php", "version": "8.1.0", "evidence": [], "basis": ""},
            "assessment": {"level": "red", "reasons": [], "cves": [], "options": {}, "target": None,
                           "target_key": None},
            "compat": {"changes": chg, "hits": self.HITS, "manual": [], "errors": [], "by_option": {}}}]}

    def test_agent_paging(self):
        rerun = {"cwd": "/r", "argv": ["py", "-m", "version_check.cli", "/p", "--mode", "agent"], "target": None}
        p1 = agent.build_payload(self._result(), 1, 2, rerun)
        self.assertEqual([h["id"] for h in p1["hits"]], [1, 2])
        self.assertTrue(p1["page"]["has_more"])
        self.assertIn("--page 2", p1["page"]["next_command"]["command"])
        self.assertEqual({c["id"] for c in p1["changes"]}, {"c1", "c2"})  # 只附本頁用到的變更說明
        p2 = agent.build_payload(self._result(), 2, 2, rerun)
        self.assertEqual([h["id"] for h in p2["hits"]], [3])
        self.assertFalse(p2["page"]["has_more"])
        self.assertTrue(any("不要自行升級" in x for x in p2["instructions_for_agent"]))


if __name__ == "__main__":
    unittest.main()
