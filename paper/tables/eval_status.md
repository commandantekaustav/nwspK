# Evaluation Harness & Backend Status

## 60-Case Stub Oracle Results (`eval/results_stub.json`)

| Condition | Hallucination Rate | Recall | Wrongful Unfact Rate | Abstain Accuracy | 1st-Attempt Invalid Rate | Mean Attempts | Words/Claim | Invalid Lines |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `prompt-only` | 0.411 | 0.550 | 0.175 | 0.750 | 0.167 | 1.00 | 4.0 | 12 |
| `validate` | 0.233 | 0.550 | 0.375 | 0.900 | 0.350 | 1.00 | 4.0 | 0 |
| `retry` | 0.161 | 0.867 | 0.000 | 0.900 | 0.350 | 1.35 | 4.0 | 0 |

## Suite & Backend Status

| Suite / Backend | Source Artifact | Status | Result |
| --- | --- | --- | --- |
| `newspeak-codec` round-trip | `newspeak-codec/` | Runnable | PASS (5/5 deterministic cases) |
| 60-case stub oracle | `eval/run_eval.py` (`--backend stub`) | Verified | `eval/results_stub.json` (0 invalid lines (validate/retry)) |
| `ollama` backend | `eval/run_eval.py` (`--backend ollama`) | Not run | Runnable; requires local `ollama` daemon |
| `llama.cpp` backend | `eval/run_eval.py` (`--backend llamacpp`) | Not run | Runnable; applies `src/newspeak_guard/constraints.gbnf` |
| GBNF equivalence | `tests/test_gbnf_equivalence.py` | Source present | Not run (pytest skipped) |
| Stub / interop tests | `tests/test_interop.py` | Source present | Not run (pytest skipped) |
| llama.cpp smoke test | `tests/test_llamacpp_smoke.py` | Source present | Not run (pytest skipped) |
| Newspeak guard unit tests | `tests/test_newspeak_guard.py` | Source present | Not run (pytest skipped) |
| Eval harness tests | `tests/test_eval.py` | Source present | Not run (pytest skipped) |
