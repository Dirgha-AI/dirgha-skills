import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import funnel_model  # noqa: E402


class FunnelModelTest(unittest.TestCase):
    def test_known_answer(self):
        rows = dict(funnel_model.scenarios(1000, (1, 3), (30, 60), (5, 15)))
        self.assertAlmostEqual(rows["low"]["replies"], 10.0)
        self.assertAlmostEqual(rows["low"]["meetings"], 3.0)
        self.assertAlmostEqual(rows["low"]["term_sheets"], 0.15)
        self.assertAlmostEqual(rows["mid"]["replies"], 20.0)
        self.assertAlmostEqual(rows["mid"]["meetings"], 9.0)
        self.assertAlmostEqual(rows["mid"]["term_sheets"], 0.9)
        self.assertAlmostEqual(rows["high"]["replies"], 30.0)
        self.assertAlmostEqual(rows["high"]["meetings"], 18.0)
        self.assertAlmostEqual(rows["high"]["term_sheets"], 2.7)
        self.assertAlmostEqual(rows["low"]["touches_per_meeting"], 1000 / 3)

    def test_cli_prints_assumptions_and_arithmetic(self):
        output = io.StringIO()
        with redirect_stdout(output):
            code = funnel_model.main(
                [
                    "--touches",
                    "1000",
                    "--reply-rate",
                    "1,3",
                    "--meeting-rate",
                    "30,60",
                    "--term-sheet-rate",
                    "5,15",
                    "--label",
                    "test range",
                ]
            )
        text = output.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("source label: test range", text)
        self.assertIn("formula:", text)
        self.assertIn("touches per meeting", text)
        self.assertIn("2.7 term sheets", text)
        self.assertIn("This is arithmetic, not a forecast", text)

    def test_inverted_range_is_rejected(self):
        output = io.StringIO()
        with redirect_stdout(output):
            code = funnel_model.main(
                [
                    "--touches",
                    "100",
                    "--reply-rate",
                    "5,1",
                    "--meeting-rate",
                    "30,60",
                    "--term-sheet-rate",
                    "5,15",
                ]
            )
        self.assertEqual(code, 2)

    def test_zero_meetings_reports_unknown_ratio(self):
        row = funnel_model.compute(100, 1, 0, 10)
        self.assertEqual(row["meetings"], 0.0)
        self.assertTrue(funnel_model.math.isinf(row["touches_per_meeting"]))
        self.assertEqual(funnel_model.fmt(row["touches_per_meeting"]), "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
