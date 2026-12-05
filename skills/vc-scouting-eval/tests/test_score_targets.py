import csv
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import score_targets  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"
MANDATE_ARGS = [
    "--stage",
    "seed",
    "--sector",
    "b2b saas",
    "--geography",
    "us",
    "--cheque-min",
    "250000",
    "--cheque-max",
    "2000000",
    "--as-of",
    "2026-12-05",
]


class ScoreTargetsTest(unittest.TestCase):
    def run_score(self) -> tuple[list[dict[str, str]], str]:
        with tempfile.TemporaryDirectory() as tmpdir:
            output = Path(tmpdir) / "scored.csv"
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                code = score_targets.main(
                    ["--input", str(FIXTURES / "targets-score.csv"), "--output", str(output)]
                    + MANDATE_ARGS
                )
            self.assertEqual(code, 0)
            with output.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            return rows, stderr.getvalue()

    def test_expected_scores_tiers_and_order(self):
        rows, _ = self.run_score()
        actual = [
            (row["firm_name"], row["score"], row["tier"], row["confidence"], row["evidence_dimensions"])
            for row in rows
        ]
        expected = [
            ("ExampleCo Capital", "100.0", "A", "CONFIRMED", "6"),
            ("Synthetic Seed Fund", "100.0", "A", "CONFIRMED", "6"),
            ("Demo Fund", "92.9", "A", "PROVISIONAL", "6"),
            ("Placeholder Partners", "38.1", "C", "PROVISIONAL", "2"),
            ("Sample Ventures", "9.5", "D", "PROVISIONAL", "5"),
        ]
        self.assertEqual(actual, expected)

    def test_unknown_is_zero_and_never_imputed(self):
        rows, _ = self.run_score()
        placeholder = next(row for row in rows if row["firm_name"] == "Placeholder Partners")
        self.assertEqual(placeholder["stage_score"], "UNKNOWN")
        self.assertEqual(placeholder["recency_score"], "UNKNOWN")
        self.assertEqual(placeholder["route_score"], "UNKNOWN")
        self.assertEqual(placeholder["capacity_score"], "UNKNOWN")
        self.assertEqual(placeholder["score"], "38.1")
        self.assertIn("stage=unknown", placeholder["reason_codes"])

    def test_partial_stage_and_indirect_route(self):
        rows, _ = self.run_score()
        sample = next(row for row in rows if row["firm_name"] == "Sample Ventures")
        self.assertEqual(sample["stage_score"], "0.5")
        demo = next(row for row in rows if row["firm_name"] == "Demo Fund")
        self.assertEqual(demo["route_score"], "0.5")
        self.assertEqual(demo["confidence"], "PROVISIONAL")

    def test_cli_summary_and_determinism(self):
        rows, stderr = self.run_score()
        self.assertIn("scored 5 rows as of 2026-12-05", stderr)
        with tempfile.TemporaryDirectory() as tmpdir:
            first = Path(tmpdir) / "one.csv"
            second = Path(tmpdir) / "two.csv"
            for output in (first, second):
                with redirect_stderr(io.StringIO()):
                    code = score_targets.main(
                        ["--input", str(FIXTURES / "targets-score.csv"), "--output", str(output)]
                        + MANDATE_ARGS
                    )
                self.assertEqual(code, 0)
            self.assertEqual(first.read_bytes(), second.read_bytes())
        self.assertEqual(len(rows), 5)

    def test_bad_weights_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                code = score_targets.main(
                    [
                        "--input",
                        str(FIXTURES / "targets-score.csv"),
                        "--output",
                        str(Path(tmpdir) / "scored.csv"),
                        "--weights",
                        "stage=10,sector=10",
                    ]
                )
        self.assertEqual(code, 2)
        self.assertIn("missing weights", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
