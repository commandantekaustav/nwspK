# Evaluation Harness & Backend Status

## 60-Case Stub Oracle Results (`eval/results_stub.json`)

| Condition | Hallucination Rate | Recall | Wrongful Unfact Rate | Abstain Accuracy | 1st-Attempt Invalid Rate | Mean Attempts | Words/Claim | Invalid Lines |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `prompt-only` | 0.411 | 0.550 | 0.175 | 0.750 | 0.167 | 1.00 | 4.0 | 12 |
| `validate` | 0.233 | 0.550 | 0.375 | 0.900 | 0.350 | 1.00 | 4.0 | 0 |
| `retry` | 0.161 | 0.867 | 0.000 | 0.900 | 0.350 | 1.35 | 4.0 | 0 |

## 60-Case Live `llama.cpp` Results (`eval/results_llamacpp_qwen0.5b_60.json`)

| Condition | Hallucination Rate | Recall | Wrongful Unfact Rate | Abstain Accuracy | 1st-Attempt Invalid Rate | Mean Attempts | Words/Claim | Invalid Lines |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `prompt-only` | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 1.00 | 0.000 | 60 |
| `validate` | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 1.00 | 0.000 | 0 |
| `retry` | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 3.00 | 0.000 | 0 |
| `gbnf` | 1.000 | 0.000 | 0.000 | 0.000 | 0.000 | 1.00 | 4.188 | 0 |

## Suite & Backend Status

| Suite / Backend | Source Artifact | Status | Result |
| --- | --- | --- | --- |
| `newspeak-codec` round-trip | `newspeak-codec/` | Runnable | PASS (5/5 deterministic cases) |
| 60-case stub oracle | `eval/run_eval.py` (`--backend stub`) | Verified | `eval/results_stub.json` (0 invalid lines (validate/retry)) |
| `ollama` backend | `eval/run_eval.py` (`--backend ollama`) | Not run | Runnable; requires local `ollama` daemon |
| `llama.cpp` backend | `eval/results_llamacpp_qwen0.5b_60.json` | Verified (60 cases) | gbnf: 0 inv, 1st_inv=0.0, hal=1.0, rec=0.0; prompt-only: 60 inv |
| GBNF equivalence | `tests/test_gbnf_equivalence.py` | PASS | PASS (4 passed) |
| Stub / interop tests | `tests/test_interop.py` | PASS | PASS (3 passed) |
| llama.cpp smoke test | `tests/test_llamacpp_smoke.py` | PASS | PASS (1 passed) |
| Newspeak guard unit tests | `tests/test_newspeak_guard.py` | PASS | PASS (17 passed) |
| Eval harness tests | `tests/test_eval.py` | PASS | PASS (4 passed) |
| Codec unit tests | `newspeak-codec/tests/test_codec.py` | PASS | PASS (5 passed) |
| Codec fuzz/CLI tests | `newspeak-codec/tests/test_codec_extra.py` | PASS | PASS (9 passed) |
