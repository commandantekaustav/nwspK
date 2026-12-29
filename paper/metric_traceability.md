# Metric-to-Command Traceability Audit

> **Section Audit Status:** `paper/sections/` and `paper/main.tex` are currently **empty** (0 drafted prose metrics to audit). This manifest anchors every verified repository metric to its exact reproducible CLI command so future section drafts can cite them directly.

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

## 2. Deterministic Codec Metrics (`newspeak-codec/` → `paper/tables/`)

| Metric | Observed Value | Reproducible CLI Command | Status |
| --- | --- | --- | :---: |
| Tokenizer | `tiktoken:cl100k_base` | `python paper/tables/export_summary_tables.py` | VERIFIED |
| Byte savings (5-case corpus) | `23.11%` | `python paper/tables/export_summary_tables.py` | VERIFIED |
| Token savings (5-case corpus) | `-23.81%` | `python paper/tables/export_summary_tables.py` | VERIFIED |
| Exact text round-trip | `True` (5/5) | `python paper/tables/export_summary_tables.py` | VERIFIED |
| Exact token round-trip | `True` (5/5) | `python paper/tables/export_summary_tables.py` | VERIFIED |
| Output determinism (2 runs) | SHA-256 identical | `python paper/tables/export_summary_tables.py` | VERIFIED |
| Unit tests (`newspeak-codec`) | `5/5 OK` (`0.010s`) | `$env:PYTHONPATH='newspeak-codec'; python -m unittest discover -s newspeak-codec/tests -v` | VERIFIED |

## 3. Guard & Evaluation Metrics

| Metric / Suite | Source Path | Observed Value / Status | Status |
| --- | --- | --- | :---: |
| `newspeak_guard` source | `src/newspeak_guard/` | `canonicalizer.py`, `grammar.py`, `export_gbnf.py`, `lexicon.json`, `constraints.gbnf` present | PRESENT |
| 60-case `stub` oracle | `eval/results_stub.json` (`eval/run_eval.py --backend stub`) | `prompt-only`: halluc `0.411`, recall `0.550`, inv `12` \| `validate`: halluc `0.233`, recall `0.550`, inv `0` \| `retry`: halluc `0.161`, recall `0.867`, inv `0` | VERIFIED |
| `ollama` backend | `eval/run_eval.py --backend ollama` | Not run (requires local `ollama` daemon) | RUNNABLE |
| `llama.cpp` backend | `eval/run_eval.py --backend llamacpp` | Not run (applies `constraints.gbnf`) | RUNNABLE |
| GBNF equivalence | `tests/test_gbnf_equivalence.py` | `__pycache__/*.pyc` only | PENDING SOURCE |
| Stub / interop tests | `tests/test_interop.py` | `__pycache__/*.pyc` only | PENDING SOURCE |
| `llama.cpp` smoke | `tests/test_llamacpp_smoke.py` | `__pycache__/*.pyc` only | PENDING SOURCE |
