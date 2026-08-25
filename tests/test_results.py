import tempfile
import unittest
from pathlib import Path

import pandas as pd

from enrichment_app.results import load_results


class ResultsTests(unittest.TestCase):
    def test_missing_output_returns_empty_success(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = load_results(Path(tmpdir) / "missing.csv")

        self.assertEqual(result, {"success": True, "count": 0, "data": []})

    def test_load_results_preserves_verification_flags(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = Path(tmpdir) / "output.csv"
            pd.DataFrame(
                [
                    {
                        "Name": "Zane Talton",
                        "LinkedIn URL": "https://www.linkedin.com/in/zane-talton",
                    },
                    {
                        "Name": "Zane Talton",
                        "LinkedIn URL": "https://www.linkedin.com/in/xavier-talton",
                    },
                ]
            ).to_csv(output, index=False, encoding="utf-8-sig")

            result = load_results(output)

        self.assertTrue(result["success"])
        self.assertEqual(result["count"], 2)
        self.assertEqual(result["data"][0]["Flag"], "NO")
        self.assertEqual(result["data"][0]["Flag Reason"], "")
        self.assertEqual(result["data"][1]["Flag"], "YES")
        self.assertEqual(result["data"][1]["Flag Reason"], "mismatching profile")


if __name__ == "__main__":
    unittest.main()
