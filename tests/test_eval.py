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

    def test_gbnf_validate_and_retry_conditions(self):
        """Verify gbnf accepts ungrounded CNL, gbnf+validate abstains, gbnf+retry self-corrects."""
        sample = [c for c in self.cases if c["kind"] == "answerable"][:3]

        def mock_gbnf_gen(system, user, case, attempt):
            if attempt == 0:
                return "@org:zork_industries buy @org:beta_ltd [S1]"
            return "\n".join(case["gold"])

        r_gbnf = run_eval.score(sample, mock_gbnf_gen, "gbnf")
        r_val = run_eval.score(sample, mock_gbnf_gen, "gbnf+validate")
        r_ret = run_eval.score(sample, mock_gbnf_gen, "gbnf+retry")

        self.assertEqual(r_gbnf["invalid_lines"], 0)
        self.assertEqual(r_gbnf["first_attempt_invalid_rate"], 0.0)
        self.assertEqual(r_gbnf["hallucination_rate"], 1.0)

        self.assertEqual(r_val["invalid_lines"], 0)
        self.assertEqual(r_val["hallucination_rate"], 0.0)
        self.assertEqual(r_val["mean_attempts"], 1.0)

        self.assertEqual(r_ret["invalid_lines"], 0)
        self.assertEqual(r_ret["hallucination_rate"], 0.0)
        self.assertEqual(r_ret["recall"], 1.0)
        self.assertEqual(r_ret["mean_attempts"], 2.0)

    def test_cli_conditions_filter_on_stub(self):
        """--conditions supports running a subset including gbnf+validate/gbnf+retry."""
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out.json"
            rc = run_eval.main([
                "--backend", "stub",
                "--limit", "6",
                "--conditions", "gbnf+validate", "gbnf+retry",
                "--json", str(out),
            ])
            self.assertEqual(rc, 0)
            data = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(list(data.keys()), ["gbnf+validate", "gbnf+retry"])

    def test_codec_baselines_module(self):
        """Verify bench_codec_baselines computes zlib level 6 savings and median latency."""
        import bench_codec_baselines
        mini = bench_codec_baselines._load_corpus()[:4]
        z = bench_codec_baselines.bench_zlib(mini, level=6)
        self.assertEqual(z["level"], 6)
        self.assertEqual(z["exact_roundtrip_pass"], 4)
        self.assertIn("code", z["by_domain"])
        lat = bench_codec_baselines.bench_codec_latency(mini, runs=2)
        self.assertEqual(lat["exact_text_pass"], 4)
        self.assertGreaterEqual(lat["encode_ms_per_kb_median"], 0.0)
        self.assertGreaterEqual(lat["decode_ms_per_kb_median"], 0.0)

    def test_colab_run_7b_script_contents(self):
        """Ensure Colab T4 7B runner script includes all 6 conditions and target output path."""
        script = (ROOT / "eval" / "colab_run_7b.sh").read_text(encoding="utf-8")
        self.assertIn("Qwen2.5-7B-Instruct-Q4_K_M.gguf", script)
        self.assertIn("DGGML_CUDA=ON", script)
        for cond in ("prompt-only", "validate", "retry", "gbnf", "gbnf+validate", "gbnf+retry"):
            self.assertIn(cond, script)
        self.assertIn("eval/results_llamacpp_qwen7b_60.json", script)


if __name__ == "__main__":
    unittest.main()
