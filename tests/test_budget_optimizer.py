import csv
import io
import os
import unittest

from script_loader import load_script, run_main, write_csv

SCRIPT = "supermetrics-budget-pacing-allocation/scripts/budget_optimizer.py"


def daily_rows(channels):
    """One day per channel: {name: (spend, roas)}. Under 8 days, every channel gets the same dampening."""
    return [{"channel": ch, "date": "2026-01-01", "spend": str(spend), "revenue": str(spend * roas)}
            for ch, (spend, roas) in channels.items()]


class BudgetOptimizerLeftoverTest(unittest.TestCase):
    def setUp(self):
        self.module = load_script(SCRIPT)

    def plan(self, channels, target):
        path = write_csv(daily_rows(channels))
        self.addCleanup(os.unlink, path)
        code, out, err = run_main(self.module, [path, "--target-spend", str(target), "--max-shift-pct", "25"])
        self.assertEqual(code, 0)
        table = out.split("\n--- Summary ---", 1)[0]
        return {r["channel"]: float(r["proposed_spend"]) for r in csv.DictReader(io.StringIO(table))}, err

    def test_cut_is_taken_from_channels_above_their_lower_cap(self):
        # A wants far more than its upper cap, B falls below its lower cap: leftover is negative.
        proposed, err = self.plan({"A": (1000, 10), "B": (1000, 1)}, target=1600)
        self.assertEqual(proposed["B"], 750.0)  # B stays at its lower cap
        self.assertAlmostEqual(proposed["A"], 850.0, delta=1)
        self.assertLessEqual(sum(proposed.values()), 1600 + 1)
        self.assertEqual(err, "")

    def test_extra_spend_spills_over_when_a_channel_reaches_its_upper_cap(self):
        # Positive leftover larger than B's remaining room: the rest has to go to C.
        proposed, err = self.plan({"A": (1000, 10), "B": (1000, 1), "C": (2000, 1)}, target=4750)
        self.assertEqual(proposed["A"], 1250.0)
        self.assertEqual(proposed["B"], 1250.0)
        self.assertAlmostEqual(sum(proposed.values()), 4750, delta=1)
        for ch, (spend, _) in {"A": (1000, 0), "B": (1000, 0), "C": (2000, 0)}.items():
            self.assertLessEqual(proposed[ch], spend * 1.25 + 0.01)
            self.assertGreaterEqual(proposed[ch], spend * 0.75 - 0.01)
        self.assertEqual(err, "")

    def test_unreachable_target_is_reported(self):
        # Every channel's lower cap together (1500) is above the target.
        proposed, err = self.plan({"A": (1000, 10), "B": (1000, 1)}, target=1000)
        self.assertEqual(proposed, {"A": 750.0, "B": 750.0})
        self.assertIn("Shift caps", err)


if __name__ == "__main__":
    unittest.main()
