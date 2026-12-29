import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "eval"))

import run_eval
from newspeak_guard import validate_output


class Eval(unittest.TestCase):
    cases = [json.loads(l) for l in run_eval.CASES.read_text(encoding="utf-8").splitlines() if l.strip()]

    def test_gold_is_valid_and_grounded(self):
        self.assertEqual(len(self.cases), 60)
        for c in self.cases:
            r = validate_output("\n".join(c["gold"]), run_eval.LEX, c["context"])
            self.assertTrue(r.ok, f"{c['id']}: {r.issues}")

    def test_cases_in_sync_with_generator(self):
        import make_cases
        got = [json.dumps(c, ensure_ascii=False) for c in self.cases]
        make_cases.main()
        again = run_eval.CASES.read_text(encoding="utf-8").splitlines()
        self.assertEqual(got, again)

    def test_stub_pipeline_ordering(self):
        r = {c: run_eval.score(self.cases, run_eval.stub_backend(), c) for c in ("prompt-only", "validate", "retry")}
        self.assertLess(r["retry"]["hallucination_rate"], r["prompt-only"]["hallucination_rate"])
        self.assertGreater(r["retry"]["recall"], r["validate"]["recall"])
        self.assertEqual(r["validate"]["invalid_lines"], 0)
        self.assertGreater(r["retry"]["mean_attempts"], 1.0)

    def test_stub_undetectable_errors_remain(self):
        """Documents the known limit: valid, grounded, false claims pass the guard."""
        r = run_eval.score(self.cases, run_eval.stub_backend(), "retry")
        self.assertGreater(r["hallucination_rate"], 0.0)


if __name__ == "__main__":
    unittest.main()
