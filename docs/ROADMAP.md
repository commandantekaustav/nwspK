# Roadmap

Status of the follow-ups listed in the project analysis.

| # | Item | Status |
|---|------|--------|
| 1 | Eval set (`eval/cases.jsonl`, 60 cases: answerable / two-source / unanswerable) | done (`eval/make_cases.py` regenerates it) |
| 2 | Harness (`eval/run_eval.py`): `stub`, `ollama`, `llamaserver` backends; conditions prompt-only, validate, retry, gbnf | done |
| 3 | Real-engine GBNF verification (llama.cpp) | done: `tests/test_llamacpp_smoke.py`; found+fixed unbounded `[S...]` digit loop |
| 4 | Semantic grounding upgrade | planned |
| 5 | Lexicon growth (domain packs) | planned |
| 6 | Paper: add guard as contribution 3 | planned |

## 4. Semantic grounding (next)
Current check: source id exists and every entity value occurs in the cited source text. It misses a true entity pair joined by a
false verb (measured in the eval as the persistent hallucination floor, e.g. `wrongverb`/`fabricate_known` faults).
- Add `surface` forms per verb in `lexicon.json` (`buy: [buy, bought, purchase, acquire]`); require one to occur between/near both
  entities in the source sentence. Keep it deterministic (token window, no ML).
- Normalise numbers/dates (`5_million` vs `5,000,000`, `2020` vs `Jan 2020`).
- Add eval cases with swapped roles and contradicting sources; target: wrong-verb claims rejected.

## 5. Lexicon growth
- `Lexicon.load(path)` already accepts any file. Add `lexicons/<domain>.json` packs and a `--lexicon` flag to CLI, `export_gbnf`, eval.
- Keep regular morphology: irregular English verbs must be listed in their regularised form (`payed`, not `paid`); the eval gold
  already follows this (a test caught `paid`). Consider an LLM-prompt hint for this.

## 6. Paper
Add section "Controlled-language guard" to `paper/outline.md`; report eval table per model, the GBNF finding (unbounded
repetition loops) and the codec ambiguity bug (`very very` vs `extremely`) found via fuzzing.

## Running a real model
```
# llama.cpp (grammar-constrained condition "gbnf" needs llama-server)
llama-server -m model.gguf --port 8099 -c 4096
python eval/run_eval.py --backend llamaserver --url http://127.0.0.1:8099
# Ollama (no GBNF condition)
python eval/run_eval.py --backend ollama --model llama3.2
```
`.tools/` (gitignored) holds a local llama.cpp build and models used by `tests/test_llamacpp_smoke.py`.
