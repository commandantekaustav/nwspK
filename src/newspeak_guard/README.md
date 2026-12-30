# newspeak_guard

Deterministic Newspeak-style controlled natural language (CNL) guard for LLM factual extraction, enforcing the closed-lexicon constraints derived from [`newspeak-knowledge-graph`](../../newspeak-knowledge-graph/README.md). Pure stdlib, Python 3.10+.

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
```bash
python -m newspeak_guard check out.txt --context ctx.json   # exit 1 + feedback on error
python -m newspeak_guard prompt
python -m newspeak_guard.export_gbnf [--check]              # regenerate/verify constraints.gbnf
```
Use `constraints.gbnf` with `llama.cpp`: `--grammar-file src/newspeak_guard/constraints.gbnf`, or Ollama's `format`/grammar-capable runner.

## Empirical Metrics (60-Case Suite)

- **Lexicon & Grammar (`paper/tables/guard_summary.md`):** `30` nouns, `22` verbs, `20` modifiers, `9` entity types, `37` banned terms, compiled into `18` GBNF rules (`constraints.gbnf`).

| Runner / Model | Mode | Hal. | Rec. | W. Unf. | Abs. | 1st Inv. | Att. | Inv. | Source |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`stub` oracle** | `retry` | `0.161` | `0.867` | `0.000` | `0.900` | `0.350` | `1.350` | `0` | `eval/results_stub.json` |
| **`qwen2.5-0.5b-q4.gguf`** (CPU) | `gbnf` | `1.0` | `0.0` | `0.000` | `0.0` | `0.000` | `1.000` | `0` | `eval/results_llamacpp_qwen0.5b_60.json` |
| **`qwen2.5-0.5b-q4.gguf`** (CPU) | `gbnf+retry` | `1.0` | `0.0` | `0.175` | `0.0` | `0.117` | `1.233` | `0` | `eval/results_llamacpp_qwen0.5b_60_v2.json` |
| **`Qwen2.5-7B-Instruct-Q4_K_M.gguf`** (T4) | `gbnf` | `1.0` | `0.0` | `0.000` | `0.9` | `0.483` | `1.000` | `29` | `eval/results_llamacpp_qwen7b_60.json` |
| **`Qwen2.5-7B-Instruct-Q4_K_M.gguf`** (T4) | `gbnf+retry` | `1.0` | `0.0` | `0.025` | `0.9` | `0.483` | `1.817` | `0` | `eval/results_llamacpp_qwen7b_60.json` |

### Three-Layer Failure Separation (0.5B → 7B)
1. **Syntax:** Without GBNF, both 0.5B and 7B emit zero valid CNL lines (`first_attempt_invalid_rate = 1.0`, `60` and `80` invalid lines).
2. **Grounding & abstention:** Under `gbnf+retry`, scaling 14× to 7B raises `abstain_accuracy` from `0.0` to `0.9`, drops `wrongful_unfact_rate` from `0.175` to `0.025`, and clears all `29` post-GBNF invalid lines (`mean_attempts = 1.817`).
3. **Semantic predicate fidelity:** `recall` remains `0.0` (`hallucination_rate = 1.0`) even at 7B, demonstrating that grammar masking + entity-substring grounding are insufficient without predicate/relation verification.

## Guarantees and Limits
- Grammar and validator are cross-checked by fuzzing (`tests/test_gbnf_equivalence.py`) and against a real `llama.cpp` build (`tests/test_llamacpp_smoke.py`, auto-skips without it).
- Grounding checks only that source ids exist and entity values occur in the cited source text. It cannot detect a true entity joined by a false verb. See `eval/` for measured behavior and `docs/ROADMAP.md` for planned upgrades.
- Do not feed `newspeak-codec` shorthand to the guard; decode first (the guard rejects `§ ¬ ⟦ ⟧ + ~ \`).
