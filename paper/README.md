# Paper Workspace

This directory holds the **`nwspK v0.1.0`** preprint manuscript, tables, and figures (compiled PDF: [`main.pdf`](main.pdf), **10 pages**, 0 LaTeX errors, 0 undefined references). Archived on Zenodo at [`10.5281/zenodo.25813440`](https://doi.org/10.5281/zenodo.25813440).

## Structure

- `main.tex` — master LaTeX document (`\usepackage[preprint]{acl}`; author: Kaustav Basu; `<INSERT_EMAIL>` TODO placeholder)
- `main.pdf` — compiled preprint (10 pages)
- `refs.bib` — synced from `../newspeak-knowledge-graph/citations/bibliography.bib` plus NLP/constrained-decoding citations and `@software{basu2026_nwspk}`
- `sections/` — all 7 sections complete: `00_abstract.tex`, `01_intro.tex`, `02_knowledge_graph.tex`, `03_codec.tex`, `04_guard.tex`, `05_evaluation.tex`, `06_limitations.tex`
- `tables/` — `codec_summary`, `guard_summary`, `eval_status` (`.md` and `.tex`) generated via `export_summary_tables.py`
- `figures/` — `system_architecture.tex`
- `metric_traceability.md` — claim-to-artifact provenance linking every table/metric to `../eval/` JSON outputs (`results_codec_bench_120.json`, `results_codec_baselines.json`, `results_stub.json`, `results_llamacpp_qwen0.5b_60.json`, `results_llamacpp_qwen0.5b_60_v2.json`, `results_llamacpp_qwen7b_60.json`)

## Building the Paper

`acl.sty` and `acl_natbib.bst` are present locally in `paper/` (upstream source: https://github.com/acl-org/acl-style-files).

- **Overleaf:** Zip `paper/` (`main.tex`, `refs.bib`, `acl.sty`, `acl_natbib.bst`, `sections/`, `tables/`, `figures/`), then upload via **New Project → Upload Project**.
- **Local MiKTeX (Windows):** Run outside any sandboxed terminal so MiKTeX can access its registry and `AppData\Roaming\MiKTeX`:
  ```powershell
  Set-Location paper
  pdflatex -interaction=nonstopmode -halt-on-error main.tex
  bibtex main
  pdflatex -interaction=nonstopmode -halt-on-error main.tex
  pdflatex -interaction=nonstopmode -halt-on-error main.tex
  ```

## Citations
Canonical bibliographic entries for Orwell/Newspeak scholarship are maintained at:
- [`../newspeak-knowledge-graph/citations/bibliography.bib`](../newspeak-knowledge-graph/citations/bibliography.bib)
- [`../newspeak-knowledge-graph/citations/sources.json`](../newspeak-knowledge-graph/citations/sources.json)
- [`../newspeak-knowledge-graph/citations/CITATIONS.md`](../newspeak-knowledge-graph/citations/CITATIONS.md)
- [`../newspeak-knowledge-graph/citations/rule_evidence_map.md`](../newspeak-knowledge-graph/citations/rule_evidence_map.md)
- [`../newspeak-knowledge-graph/citations/claim_to_citation_table.md`](../newspeak-knowledge-graph/citations/claim_to_citation_table.md)
