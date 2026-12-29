# newspeak_guard

Deterministic Newspeak-style controlled language (CNL) for LLM factual extraction. Pure stdlib, Python 3.10+.

## Syntax
```
NP [ADV] VERB NP [Sn]        # one claim per line, lowercase, no punctuation
unfact [Sn]                  # no evidence in source Sn
```
- `NP` = up to 2 `ADJ` + (`noun`[`s`] | `@type:value`), e.g. `@org:acme_corp`
- `ADJ` = `[plus|doubleplus][un]MOD` + `ful`; `ADV` = same + `wise`; `VERB` = `[un]ROOT[ed]`
- Words come only from [lexicon.json](lexicon.json); synonyms, conjunctions, articles are rejected with a hint.

Error codes: `E_SRC` `E_UNK` `E_SYN` `E_AFFIX` `E_ORDER` `E_AMBIG` `E_CHAR` `E_CASE` `E_UNGROUND`.

## Use
```python
from newspeak_guard import compile_prompt, validate_output, self_correct
res = validate_output(llm_text, context={"S1": "Acme Corp bought Beta Ltd."})
res.ok, res.canonical, res.feedback()
```
```
python -m newspeak_guard check out.txt --context ctx.json   # exit 1 + feedback on error
python -m newspeak_guard prompt
python -m newspeak_guard.export_gbnf [--check]              # regenerate/verify constraints.gbnf
```
Use `constraints.gbnf` with llama.cpp: `--grammar-file src/newspeak_guard/constraints.gbnf`, or Ollama's `format`/grammar-capable runner.

## Current Metrics
- **Lexicon & Grammar (`paper/tables/guard_summary.md`):** 30 nouns, 22 verbs, 20 modifiers, 9 entity types, compiled into 18 GBNF rules (`constraints.gbnf`).
- **60-Case Stub-Oracle Eval (`paper/tables/eval_status.md`):** `prompt-only` → `retry` reduces hallucination rate from `0.411` to `0.161`, lifts recall from `0.550` to `0.867`, and yields `0` invalid lines under `validate` and `retry`. Live Ollama / `llama.cpp` runs remain pending.

## Guarantees and limits
- Grammar and validator are cross-checked by fuzzing (`tests/test_gbnf_equivalence.py`) and against a real
  llama.cpp build (`tests/test_llamacpp_smoke.py`, auto-skips without it).
- Grounding checks only that source ids exist and entity values occur in the cited source text. It cannot detect a true
  entity joined by a false verb. See `eval/` for measured behaviour and `docs/ROADMAP.md` for planned upgrades.
- Do not feed `newspeak-codec` shorthand to the guard; decode first (the guard rejects `§ ¬ ⟦ ⟧ + ~ \`).
