import csv
import io
import os
import unittest

from script_loader import load_script, run_main, write_csv

SCRIPT = "supermetrics-executive-marketing-report/scripts/unit_economics.py"


class UnitEconomicsPaybackTest(unittest.TestCase):
    def test_recent_cohort_reports_payback_against_its_own_latest_month(self):
        module = load_script(SCRIPT)
        # Three months of data, CAC 100, only 60 per customer recovered so far.
        rows = [{"cohort_month": "2026-09", "new_customers": "10", "marketing_spend_in_cohort_month": "1000",
                 "month_offset": str(o), "revenue": "200"} for o in range(3)]
        path = write_csv(rows)
        self.addCleanup(os.unlink, path)

        code, out, _ = run_main(module, [path])

        self.assertEqual(code, 0)
        cohort = next(r for r in csv.DictReader(io.StringIO(out)) if r["cohort_month"] == "2026-09")
        self.assertEqual(cohort["payback_months"], ">2")
        self.assertEqual(cohort["LTV_3mo"], "60.0")
        self.assertEqual(cohort["LTV_24mo"], "60.0")


if __name__ == "__main__":
    unittest.main()
