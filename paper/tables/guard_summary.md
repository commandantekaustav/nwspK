# Newspeak Guard Lexicon, GBNF & Eval Cases Summary

## Lexicon & GBNF Metrics (`src/newspeak_guard/`)

| Metric | Value |
| --- | --- |
| Version | `0.1.0` |
| Nouns | `30` |
| Verbs | `22` |
| Modifiers | `20` |
| Entity types | `9` |
| Banned terms | `37` |
| Null token | `unfact` |
| Max adjectives | `2` |
| GBNF rules | `18` |
| GBNF sync | `in sync` |

## Evaluation Cases & Gold Validation (`eval/cases.jsonl`)

Abstain cases (empty gold): `0`

| Kind | Cases | Gold Lines | Gold Valid |
| --- | ---: | ---: | ---: |
| `answerable` | 20 | 20 | 20 |
| `two_source` | 20 | 40 | 40 |
| `unanswerable` | 20 | 20 | 20 |
| **Total** | **60** | **80** | **80** |
