import csv
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import dedupe_merge  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"


class DedupeMergeTest(unittest.TestCase):
    def run_merge(self) -> tuple[list[dict[str, str]], str]:
        with tempfile.TemporaryDirectory() as tmpdir:
            output = Path(tmpdir) / "merged.csv"
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                code = dedupe_merge.main(
                    [
                        "--input",
                        str(FIXTURES / "merge-a.csv"),
                        "--input",
                        str(FIXTURES / "merge-b.csv"),
                        "--output",
                        str(output),
                    ]
                )
            self.assertEqual(code, 0)
            with output.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            return rows, stderr.getvalue()

    def test_priority_wins_and_conflicts_are_recorded(self):
        rows, _ = self.run_merge()
        merged = next(row for row in rows if row["firm_name"] == "ExampleCo Capital")
        self.assertEqual(merged["person_name"], "Alex Example")
        self.assertEqual(merged["stage_focus"], "seed")
        self.assertEqual(merged["route"], "form: https://example.com/contact")
        self.assertEqual(merged["merge_count"], "1")
        self.assertEqual(merged["conflict_fields"], "stage_focus")
        self.assertIn("merge-a.csv", merged["merge_sources"])
        self.assertIn("merge-b.csv", merged["merge_sources"])

    def test_row_accounting_and_near_duplicate_flag(self):
        rows, stderr = self.run_merge()
        self.assertEqual(len(rows), 4)
        flagged = [row for row in rows if row["near_duplicate_of"]]
        self.assertEqual(len(flagged), 1)
        self.assertIn("exampleco capita", flagged[0]["near_duplicate_of"])
        self.assertIn("input_rows=5", stderr)
        self.assertIn("output_rows=4", stderr)
        self.assertIn("exact_merges=1", stderr)
        self.assertIn("conflicts=1", stderr)
        self.assertIn("near_duplicates=1", stderr)

    def test_normalisation_handles_case_punctuation_and_suffix(self):
        self.assertEqual(dedupe_merge.firm_key("ExampleCo Capital, Inc."), "exampleco capital")
        self.assertEqual(dedupe_merge.firm_key("exampleco   capital llc"), "exampleco capital")
        self.assertEqual(dedupe_merge.person_key("Dr. Alex Example"), "alex example")

    def test_no_input_drops(self):
        rows, stderr = self.run_merge()
        self.assertEqual(len(rows), 4)
        self.assertIn("unkeyed_rows=0", stderr)
        firms = {row["firm_name"] for row in rows}
        self.assertEqual(
            firms,
            {"ExampleCo Capital", "ExampleCo Capita", "Sample Ventures", "Placeholder Partners"},
        )


if __name__ == "__main__":
    unittest.main()
