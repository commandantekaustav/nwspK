# Metric-to-Command Traceability Audit

> **Section Audit Status:** `paper/main.tex` and `paper/sections/00_abstract.tex`–`06_limitations.tex` are drafted. Every table in `paper/sections/05_evaluation.tex` is mapped below to its exact JSON artifact and reproducible CLI command.

## 0. Evaluation Table Traceability (`paper/sections/05_evaluation.tex`)

| Table Label | Description | Exact JSON / Table Artifact | Reproducible CLI Command | Status |
| --- | --- | --- | --- | :---: |
| `tab:codec_5case` | 5-case diagnostic codec benchmark (Unicode vs. ASCII-safe sigils) | `paper/tables/codec_summary.md` (Unicode) & `eval/results_codec_5case_ascii.json` (ASCII) | `python paper/tables/export_summary_tables.py` | VERIFIED |
| `tab:codec_120` | 120-case multi-domain codec benchmark (`default` vs. `trained` codebook) | `eval/results_codec_bench_120.json` | `python eval/bench_codec.py --json eval/results_codec_bench_120.json` | VERIFIED |
| `tab:codec_domains` | Domain breakdown (`code`, `legal`, `prose`, `wiki`) for `trained` codebook | `eval/results_codec_bench_120.json` (`runs["tiktoken:cl100k_base"][mode]["trained_codebook"]["by_domain"]`) | `python eval/bench_codec.py --json eval/results_codec_bench_120.json` | VERIFIED |
| `tab:sigil_bpe` | Per-sigil UTF-8 byte & `tiktoken:cl100k_base` token breakdown | `eval/results_codec_bench_120.json` (`sigil_breakdown["tiktoken:cl100k_base"]`) | `python eval/bench_codec.py --json eval/results_codec_bench_120.json` | VERIFIED |
| `tab:eval_stub` | 60-case `stub` oracle pipeline baseline (`prompt-only`, `validate`, `retry`) | `eval/results_stub.json` | `python eval/run_eval.py --backend stub --out eval/results_stub.json` | VERIFIED |
| `tab:eval_live` | Live 60-case `llama.cpp` evaluation (`qwen2.5-0.5b-q4.gguf` CPU vs. `Qwen2.5-7B-Instruct-Q4_K_M.gguf` T4 GPU, all 6 modes) | `eval/results_llamacpp_qwen0.5b_60.json`, `eval/results_llamacpp_qwen0.5b_60_v2.json`, `eval/results_llamacpp_qwen7b_60.json` | `python eval/run_eval.py --backend llamacpp --model <gguf> --out <json>` | VERIFIED |
| `sec:eval-codec` | `zlib` level-6 baseline & `newspeak-codec` wall-clock latency (120-case corpus) | `eval/results_codec_baselines.json` | `python eval/bench_codec_baselines.py` | VERIFIED |

## 1. Knowledge Graph Metrics (`newspeak-knowledge-graph/`)

| Metric | Observed Value | Reproducible CLI Command | Status |
| --- | --- | --- | :---: |
| Validation errors | `0` | `python newspeak-knowledge-graph/scripts/build_and_validate.py` | VERIFIED |
| Total nodes | `116` | `python newspeak-knowledge-graph/scripts/build_and_validate.py` | VERIFIED |
| Total edges | `124` | `python newspeak-knowledge-graph/scripts/build_and_validate.py` | VERIFIED |
| Citations / BibTeX keys | `18` | `python newspeak-knowledge-graph/scripts/build_and_validate.py` | VERIFIED |
| `Rule` nodes | `22` | `python newspeak-knowledge-graph/scripts/query_graph.py --type Rule` | VERIFIED |
| `Lexeme` / `Affix` / `DeletedConcept` | `32` / `16` / `12` | `python newspeak-knowledge-graph/scripts/build_and_validate.py` | VERIFIED |
| `Enhancement` / `Exception` | `10` / `4` | `python newspeak-knowledge-graph/scripts/build_and_validate.py` | VERIFIED |
| `IdeologicalPrinciple` / `VocabularyClass` / `HistoricalAntecedent` / `SourceLayer` | `6` / `5` / `5` / `4` | `python newspeak-knowledge-graph/scripts/build_and_validate.py` | VERIFIED |
| Layer: Orwell Appendix (1949) | `86` | `python newspeak-knowledge-graph/scripts/build_and_validate.py` | VERIFIED |
| Layer: Orwell Novel (1949) | `12` | `python newspeak-knowledge-graph/scripts/build_and_validate.py` | VERIFIED |
| Layer: Later Enhancements & Scholarship | `12` | `python newspeak-knowledge-graph/scripts/build_and_validate.py` | VERIFIED |
| Layer: Orwell Antecedents & Essays | `6` | `python newspeak-knowledge-graph/scripts/build_and_validate.py` | VERIFIED |
| Static visualizer artifact | `index.html` (98,859 bytes) | `newspeak-knowledge-graph/visualizer/index.html` | PRESENT |

## 2. Deterministic Codec Metrics (`newspeak-codec/` → `eval/` & `paper/tables/`)

| Metric | Observed Value | Reproducible CLI Command | Status |
| --- | --- | --- | :---: |
| Tokenizer | `tiktoken:cl100k_base` | `python paper/tables/export_summary_tables.py` | VERIFIED |
| Byte savings (5-case corpus, Unicode sigils) | `23.11%` (`714→549`) | `python paper/tables/export_summary_tables.py` | VERIFIED |
| Token savings (5-case corpus, Unicode sigils) | `-23.81%` (`147→182`) | `python paper/tables/export_summary_tables.py` | VERIFIED |
| Byte savings (5-case corpus, ASCII sigils) | `27.03%` (`714→521`) | `python paper/tables/export_summary_tables.py` (`eval/results_codec_5case_ascii.json`) | VERIFIED |
| Token savings (5-case corpus, ASCII sigils) | `-16.33%` (`147→171`) | `python paper/tables/export_summary_tables.py` (`eval/results_codec_5case_ascii.json`) | VERIFIED |
| Exact text round-trip (5-case, Unicode & ASCII) | `True` (5/5) | `python paper/tables/export_summary_tables.py` | VERIFIED |
| Exact token round-trip (5-case, Unicode & ASCII) | `True` (5/5) | `python paper/tables/export_summary_tables.py` | VERIFIED |
| 120-case multi-domain corpus | `eval/results_codec_bench_120.json` | `python eval/bench_codec.py --json eval/results_codec_bench_120.json` | VERIFIED |
| Unit tests (`newspeak-codec/tests/test_codec.py`) | `5 passed` | `pytest -v` | VERIFIED |
| Fuzz/CLI tests (`newspeak-codec/tests/test_codec_extra.py`) | `9 passed` | `pytest -v` | VERIFIED |

## 3. Guard & Evaluation Metrics

| Metric / Suite | Source Path | Observed Value / Status | Status |
| --- | --- | --- | :---: |
| `newspeak_guard` lexicon & GBNF | `src/newspeak_guard/` | `nouns=30, verbs=22, modifiers=20, entity_types=9, banned=37`, `GBNF rules=18 (in sync)` | VERIFIED |
| Evaluation cases (`eval/cases.jsonl`) | `eval/cases.jsonl` | `60` cases (`20` answerable, `20` two_source, `20` unanswerable), `80/80` gold lines valid | VERIFIED |
| 60-case `stub` oracle | `eval/results_stub.json` (`eval/run_eval.py --backend stub`) | `prompt-only`: halluc `0.411`, recall `0.550`, inv `12` \| `validate`: halluc `0.233`, recall `0.550`, inv `0` \| `retry`: halluc `0.161`, recall `0.867`, inv `0` | VERIFIED |
| `ollama` backend | `eval/run_eval.py --backend ollama` | Not run (requires local `ollama` daemon) | RUNNABLE |
| 60-case `llama.cpp` backend (0.5B CPU, v1 & v2) | `eval/results_llamacpp_qwen0.5b_60.json`, `eval/results_llamacpp_qwen0.5b_60_v2.json` | `prompt-only`: inv `60`, 1st_inv `1.0`, w_unf `1.0` \| `gbnf`: inv `0`, 1st_inv `0.0`, hal `1.0`, rec `0.0`, words/claim `4.188` \| `gbnf+validate`/`gbnf+retry`: inv `0`, 1st_inv `0.117`, w_unf `0.175`, abs `0.0`, hal `1.0`, rec `0.0` (att `1.0`/`1.233`, wpc `4.224`) | VERIFIED |
| 60-case `llama.cpp` backend (7B T4 GPU) | `eval/results_llamacpp_qwen7b_60.json` | `prompt-only`: inv `80`, 1st_inv `1.0`, w_unf `1.0` \| `gbnf`: inv `29`, 1st_inv `0.483`, abs `0.9`, hal `1.0`, rec `0.0`, wpc `4.541` \| `gbnf+retry`: inv `0`, 1st_inv `0.483`, w_unf `0.025`, abs `0.9`, att `1.817`, hal `1.0`, rec `0.0`, wpc `4.539` | VERIFIED |
| `zlib` & codec latency baseline | `eval/results_codec_baselines.json` | `zlib` level 6: `34.79%` aggregate byte savings (`33.32% ± 8.08%` mean, 120/120 exact) \| `newspeak-codec` (ASCII trained): `1.185 ms/KB` encode, `0.058 ms/KB` decode median (120/120 exact) | VERIFIED |
| GBNF equivalence | `tests/test_gbnf_equivalence.py` | `4 passed` (`pytest -v`) | VERIFIED |
| Stub / interop tests | `tests/test_interop.py` | `3 passed` (`pytest -v`) | VERIFIED |
| `llama.cpp` smoke test | `tests/test_llamacpp_smoke.py` | `1 passed` (`pytest -v`) | VERIFIED |
| Newspeak guard unit tests | `tests/test_newspeak_guard.py` | `17 passed` (`pytest -v`) | VERIFIED |
| Eval harness tests | `tests/test_eval.py` | `4 passed` (`pytest -v`) | VERIFIED |
| Combined `pytest -v` total | `pyproject.toml` (`tests`, `newspeak-codec/tests`) | `43 passed, 0 failed, 0 skipped, 1 warning in 7.14s` | VERIFIED |
