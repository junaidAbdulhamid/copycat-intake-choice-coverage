import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from intake_coverage import evaluate

ROOT = Path(__file__).resolve().parent


def example(key="e", choice="a", outcome="Shelf"):
    return {"id": key, "choice": choice, "outcome": outcome}


def check(*examples):
    return evaluate({"required": {"a": "Shelf"}, "examples": list(examples)})


class CoverageTests(unittest.TestCase):
    def test_good(self):
        self.assertEqual(check(example())["verdict"], "PASS")

    def test_no_example(self):
        self.assertEqual(check()["choices"][0]["status"], "MISSING")

    def test_wrong_only(self):
        row = check(example(outcome="Donate"))["choices"][0]
        self.assertEqual((row["status"], row["matching_ids"]), ("REVIEW", []))

    def test_good_does_not_cancel_wrong(self):
        report = check(example(), example("f", outcome="Donate"))
        self.assertEqual(report["choices"][0]["mismatches"], [{"id": "f", "observed": "Donate"}])
        self.assertEqual(report["verdict"], "HOLD")

    def test_unplanned_not_covered(self):
        report = check(example(), example("f", "b"))
        self.assertEqual(report["counts"]["COVERED"], 1)
        self.assertEqual(report["unplanned"], [{"id": "f", "choice": "b"}])
        self.assertEqual(report["verdict"], "HOLD")

    def test_order_invariant(self):
        a, b = example("d"), example("b", outcome="Review")
        self.assertEqual(check(a, b), check(b, a))

    def test_duplicate_id_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate example id"):
            check(example(), example())

    def test_empty_plan_rejected(self):
        with self.assertRaises(ValueError):
            evaluate({"required": {}, "examples": []})

    def test_typo_field_rejected(self):
        with self.assertRaises(ValueError):
            check({"id":"a", "choice":"a", "outcom":"Shelf"})

    def test_whitespace_rejected(self):
        with self.assertRaises(ValueError):
            check(example(outcome="Shelf "))

    def test_wrong_type_rejected(self):
        with self.assertRaises(ValueError):
            check(example(choice=False))

    def test_linebreak_label_rejected(self):
        with self.assertRaises(ValueError):
            check(example(outcome="Shelf\nReview"))

    def test_demo_cli(self):
        result = subprocess.run([sys.executable, str(ROOT / "intake_coverage.py"), str(ROOT / "demo.json")],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["counts"], {"COVERED": 1, "MISSING": 1, "REVIEW": 1})

    def test_duplicate_key_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "dupe.json"
            path.write_text('{"required":{"a":"Shelf","a":"Donate"},"examples":[]}', encoding='utf-8')
            result = subprocess.run([sys.executable, str(ROOT / "intake_coverage.py"), str(path)],
                                    capture_output=True, text=True, check=False)
            self.assertEqual((result.returncode, result.stdout), (2, ""))
            self.assertIn("duplicate JSON field", result.stderr)


if __name__ == "__main__":
    unittest.main()
