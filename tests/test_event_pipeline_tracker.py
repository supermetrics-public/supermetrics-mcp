import csv
import io
import os
import unittest

from script_loader import load_script, run_main, write_csv

SCRIPT = "supermetrics-event-and-webinar-roi/scripts/event_pipeline_tracker.py"


class EventPipelineTrackerExportTest(unittest.TestCase):
    def setUp(self):
        self.module = load_script(SCRIPT)
        rows = [
            {"attendee_email": "=cmd|' /C calc'!A0", "attendee_company": "@Acme", "matched_in_crm": "yes",
             "opp_created_date": "2026-04-20", "opp_amount": "5000", "opp_stage": "won"},
            {"attendee_email": "jane@example.com", "attendee_company": "-Corp+1", "matched_in_crm": "no",
             "opp_created_date": "", "opp_amount": "", "opp_stage": ""},
            {"attendee_email": "bob@example.com", "attendee_company": "Plain Co", "matched_in_crm": "no",
             "opp_created_date": "", "opp_amount": "", "opp_stage": ""},
        ]
        self.input = write_csv(rows)
        self.addCleanup(os.unlink, self.input)

    def attendee_rows(self):
        code, out, _ = run_main(self.module, [self.input, "--event-date", "2026-04-15"])
        self.assertEqual(code, 0)
        table = out.split("--- Per attendee ---\n", 1)[1]
        return list(csv.DictReader(io.StringIO(table)))

    def test_registration_fields_cannot_run_as_formulas(self):
        rows = self.attendee_rows()
        self.assertEqual(rows[0]["email"], "'=cmd|' /C calc'!A0")
        self.assertEqual(rows[0]["company"], "'@Acme")
        self.assertEqual(rows[1]["company"], "'-Corp+1")

    def test_plain_values_and_numbers_are_unchanged(self):
        rows = self.attendee_rows()
        self.assertEqual(rows[0]["opp_value"], "5000.0")
        self.assertEqual(rows[0]["opps_post_event"], "1")
        self.assertEqual(rows[2]["email"], "bob@example.com")
        self.assertEqual(rows[2]["company"], "Plain Co")
        self.assertEqual(self.module.neutralize_formula(-12.5), -12.5)
        self.assertEqual(self.module.neutralize_formula("-12.5"), "-12.5")

    def test_formulas_behind_whitespace_and_non_plain_numbers_are_prefixed(self):
        for value in (" =IMPORTXML(A1)", "\n=HYPERLINK(A1)", "  @SUM(A1)", "\n12", "+inf", "-nan", "+1_000", "-Infinity"):
            self.assertEqual(self.module.neutralize_formula(value), "'" + value, repr(value))
        for value in ("+12", "-0.5", "1e3", "-1.2E-3", " plain text", "a=b"):
            self.assertEqual(self.module.neutralize_formula(value), value, repr(value))


if __name__ == "__main__":
    unittest.main()
