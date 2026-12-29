# Architecture Audit & Section Drafting Log (2026-12-29)

## 1. Audit of `paper/figures/system_architecture.tex` against `src/newspeak_guard/` & `eval/run_eval.py`

| ID | Finding | Resolution |
| --- | --- | --- |
| A1 | Codec stage 4 fed "Constrained LLM Decoding" (`e4 -> llm`) and LLM output fed Inverse Codec (`llm -> dec`), but neither `src/newspeak_guard/` nor `eval/run_eval.py` imports `newspeak_codec`. | Redrew Figure 1 as two independent side-by-side panels: `(a) newspeak-codec` and `(b) newspeak_guard`, removing all cross-panel arrows. |
| A2 | LLM node stated "encoded prompt + legend + GBNF mask", whereas the prompt is plain CNL text from `compile_prompt()` + `format_context()` and GBNF is only applied in `llamacpp` (`--grammar-file`). | Relabeled LLM node to `LLM backend (Ollama / llama.cpp)` with `CNL prompt + context; GBNF mask (llama.cpp only)`. |
| A3 | `grammar.py -> export_gbnf.py` and `grammar.py -> canonicalizer.py` imports. | Verified accurate; retained. |
| A4 | Validation node only listed `E_SRC, E_UNGROUND`, omitting grammar-level error codes from `grammar.py`. | Updated label to `grammar codes + E_SRC / E_UNGROUND`. |
| A5 | Retry loop had no iteration bound. | Labeled dashed feedback edge `feedback, <= 3 rounds` (matching `self_correct(max_rounds=3)` and `eval/run_eval.py`). |
| A6 | `constraints.gbnf` provenance from `build_gbnf()`. | Verified in sync via `export_summary_tables.py`; retained. |
| A7 | Evaluation conditions in `eval/run_eval.py` were omitted. | Added note box: `eval conditions (eval/run_eval.py): prompt-only / validate / retry / gbnf`. |

Also synced `paper/figures/system_architecture.md` to the same two-panel topology and copied `newspeak-knowledge-graph/citations/bibliography.bib` to `paper/refs.bib`.

## 2. Drafted Sections
- `paper/sections/00_abstract.tex`: Concise abstract (no `\cite{}`), all numbers anchored with `% EVIDENCE:` comments.
- `paper/sections/01_intro.tex`: Introduction framing 3 contributions, citing only verified `refs.bib` keys, marking missing prompt-compression and grammar-constrained-decoding citations with `\todo{[MISSING CITATION: ...]}`.
- `paper/main.tex`: Added `\usepackage{xcolor}`, `\newcommand{\todo}[1]{\textcolor{red}{#1}}`, and `figure*` wrapper (`\label{fig:arch}`) for `figures/system_architecture.tex`.
