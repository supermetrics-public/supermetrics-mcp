import csv
import io
import os
import unittest

from script_loader import load_script, run_main, write_csv

SCRIPT = "supermetrics-wasted-spend-audit/scripts/search_term_auditor.py"


class SearchTermAuditorExportTest(unittest.TestCase):
    def setUp(self):
        self.module = load_script(SCRIPT)
        rows = [
            {"search_term": '=HYPERLINK("http://evil.example","x")', "campaign": "+Brand", "clicks": "10",
             "cost": "120", "conversions": "0"},
            {"search_term": "@SUM(1+1)", "campaign": "-Generic", "clicks": "5", "cost": "80", "conversions": "0"},
            {"search_term": "\tcmd", "campaign": "\rcamp", "clicks": "5", "cost": "70", "conversions": "0"},
            {"search_term": "free shoes", "campaign": "Shoes", "clicks": "4", "cost": "60", "conversions": "0"},
        ]
        self.input = write_csv(rows)
        self.addCleanup(os.unlink, self.input)

    def run_audit(self):
        code, out, _ = run_main(self.module, [self.input, "--min-cost", "50", "--exclude-patterns", "free"])
        self.assertEqual(code, 0)
        return {r["cost"]: r for r in csv.DictReader(io.StringIO(out))}

    def test_formula_like_text_cells_are_prefixed_with_a_quote(self):
        by_cost = self.run_audit()
        self.assertEqual(by_cost["120.0"]["search_term"], '\'=HYPERLINK("http://evil.example","x")')
        self.assertEqual(by_cost["120.0"]["suggested_negative"], '\'=HYPERLINK("http://evil.example","x")')
        self.assertEqual(by_cost["120.0"]["campaigns_affected"], "'+Brand")
        self.assertEqual(by_cost["80.0"]["search_term"], "'@SUM(1+1)")
        self.assertEqual(by_cost["80.0"]["campaigns_affected"], "'-Generic")
        self.assertEqual(by_cost["70.0"]["search_term"], "cmd")  # the script strips search terms
        self.assertEqual(by_cost["70.0"]["campaigns_affected"], "'\rcamp")

    def test_plain_text_and_numbers_are_unchanged(self):
        row = self.run_audit()["60.0"]
        self.assertEqual(row["search_term"], "free shoes")
        self.assertEqual(row["suggested_negative"], "free")
        self.assertEqual(row["campaigns_affected"], "Shoes")
        self.assertEqual(row["cpc"], "15.0")

    def test_negative_numbers_are_left_intact(self):
        self.assertEqual(self.module.neutralize_formula(-12.5), -12.5)
        self.assertEqual(self.module.neutralize_formula("-12.5"), "-12.5")
        self.assertEqual(self.module.neutralize_formula("-1+1"), "'-1+1")
        self.assertEqual(self.module.neutralize_formula("\t12"), "'\t12")

    def test_formulas_behind_whitespace_and_non_plain_numbers_are_prefixed(self):
        for value in (" =IMPORTXML(A1)", "\n=HYPERLINK(A1)", "  @SUM(A1)", "\n12", "+inf", "-nan", "+1_000", "-Infinity"):
            self.assertEqual(self.module.neutralize_formula(value), "'" + value, repr(value))
        for value in ("+12", "-0.5", "1e3", "-1.2E-3", " plain text", "a=b"):
            self.assertEqual(self.module.neutralize_formula(value), value, repr(value))


if __name__ == "__main__":
    unittest.main()
