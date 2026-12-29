# Paper Workspace

This directory holds the manuscript drafts, outlines, tables, and figures for the **`nwspK`** research paper (target format: ACL Rolling Review short paper, 4 pages main body + uncounted Limitations & References).

## Structure

- `main.tex` — master LaTeX document (`\usepackage[review]{acl}`)
- `refs.bib` — bibliography synced from `../newspeak-knowledge-graph/citations/bibliography.bib`
- `sections/` — `00_abstract.tex`, `01_intro.tex`, `02_knowledge_graph.tex` (with `03_architecture`–`06_limitations` planned)
- `tables/` — `codec_summary`, `guard_summary`, `eval_status` (`.md` and `.tex`) generated via `export_summary_tables.py`
- `figures/` — `system_architecture.tex`
- `metric_traceability.md` — traceability from paper claims to repository artifacts

## Building the Paper

`acl.sty` and `acl_natbib.bst` are not bundled in this repo; fetch them from https://github.com/acl-org/acl-style-files.

- **Overleaf:** Zip `paper/` (`main.tex`, `refs.bib`, `sections/`, `tables/`, `figures/`) plus `acl.sty` and `acl_natbib.bst`, then upload via **New Project → Upload Project**.
- **Local MiKTeX (Windows):** Run outside any sandboxed terminal so MiKTeX can access its registry and `AppData\Roaming\MiKTeX`:
  ```powershell
  Set-Location paper
  pdflatex -interaction=nonstopmode main.tex
  bibtex main
  pdflatex -interaction=nonstopmode main.tex
  pdflatex -interaction=nonstopmode main.tex
  ```

## Citations
All canonical bibliographic entries are maintained in the dedicated citations folder at:
- [`../newspeak-knowledge-graph/citations/bibliography.bib`](../newspeak-knowledge-graph/citations/bibliography.bib)
- [`../newspeak-knowledge-graph/citations/sources.json`](../newspeak-knowledge-graph/citations/sources.json)
- [`../newspeak-knowledge-graph/citations/CITATIONS.md`](../newspeak-knowledge-graph/citations/CITATIONS.md)
- [`../newspeak-knowledge-graph/citations/rule_evidence_map.md`](../newspeak-knowledge-graph/citations/rule_evidence_map.md)
- [`../newspeak-knowledge-graph/citations/claim_to_citation_table.md`](../newspeak-knowledge-graph/citations/claim_to_citation_table.md)
