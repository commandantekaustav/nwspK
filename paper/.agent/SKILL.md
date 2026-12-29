---
name: nwspk-paper-assistant
description: Rules for drafting, formatting, and reviewing the nwspK research paper in ACL LaTeX format.
---

# nwspK Paper Writing & Verification Rules

## 1. Target Format & Venue Constraints
- **Format:** Official ACL Rolling Review (ARR) LaTeX template (`acl.sty`, two-column A4, 11pt Times, `acl_natbib.bst`).
- **Length Target:** 4-page Short Paper (main content strictly <= 4 pages; Limitations, Ethics, and References appear after Conclusion and do not count toward the 4-page limit).
- **Anonymity:** Keep `\usepackage[review]{acl}` active during drafting. Never include author names, affiliations, or non-anonymized GitHub URLs in review text (use `\url{https://4open.science...}` or placeholder until camera-ready).

## 2. Token-Minimalist Context Discipline
- Never read entire directories or raw test logs unless explicitly asked.
- Only load: `paper/outline.md`, `paper/refs.bib`, `paper/tables/*`, and the single target file in `paper/sections/*.tex`.
- Pull quantitative numbers exclusively from pre-generated artifacts in `paper/tables/` or `newspeak-knowledge-graph/citations/rule_evidence_map.md`.

## 3. Evidence & Citation Grounding (Zero Hallucination)
- Every historical, linguistic, or related-work claim MUST end with `\cite{key}` where `key` exists in `paper/refs.bib` (synced from `newspeak-knowledge-graph/citations/bibliography.bib`).
- Every empirical claim, node/edge count, compression ratio, or eval score MUST include a LaTeX comment immediately above or beside the line tracing its repo source:
  `% EVIDENCE: eval/results_summary.csv | newspeak-knowledge-graph/graph/`
- Never invent benchmark numbers, baselines, or citation keys. If a metric is missing, insert `\todo{[MISSING METRIC: description]}` and stop.

## 4. Writing Style & Claim Calibration
- Write concise, active, technical prose suitable for *ACL reviewers. Avoid marketing adjectives ("revolutionary", "groundbreaking").
- **Losslessness vs. Comprehension:** Explicitly distinguish *symbolic/token round-trip losslessness* (codec encode/decode bijection) from *semantic task accuracy* under constrained decoding (`newspeak_guard`).
- **Entropy Honesty:** Frame the 90% compression target against Shannon entropy bounds of natural English (~1.0–1.5 bits/char), explaining why static codebooks + delta macros target structural/prompt redundancy rather than violating source-coding limits.

## 5. Section Drafting & Critique Workflow
- When asked to draft a section: output only the LaTeX for that section file (`paper/sections/XX_name.tex`).
- When asked to review a section: act as an *ACL Area Chair. Check (a) overclaiming, (b) missing `\cite{}` or `% EVIDENCE:` tags, and (c) column-line budget, then append actionable items to `paper/.agent/review_log.md`.
