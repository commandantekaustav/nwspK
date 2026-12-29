# Research, Development & Publication Plan (`nwspK`)

## 1. Research Framing (One Paper, Two Empirical Claims)
Working title: ***nwspK*: Formalizing Orwellian Newspeak as a Knowledge Graph, Lossless Shorthand Codec, and Controlled-Language Guard for Local LLMs**

- **Contribution 1 (Resource):** Citation-backed lexical knowledge graph (116 nodes, 124 edges, 18 sources).
- **Contribution 2 (Codec):** 100% lossless Newspeak-inspired shorthand codec with an honest tokenizer-fertility study (negative result on naive default markers in `cl100k_base` vs **49.6% BPE token savings** with a domain-trained codebook on repetitive context).
- **Contribution 3 (Guard):** Deterministic Newspeak-CNL validator + auto-generated GBNF grammar + cross-checked fuzzing + real `llama.cpp` verification + semantic grounding upgrade.

---

## 2. Development Milestones

| Phase | Deliverable | Exit Criterion |
|---|---|---|
| **M1 — Done** | KG, codec + fuzz tests, guard + GBNF + fuzz equivalence + `llama.cpp` smoke test, 60-case eval set, `tiktoken` benchmark, `CHECKPOINT_01` | All 42 tests pass; `export_gbnf --check` clean |
| **M2 — Warm 3B Eval** | Add warm `llama-server` backend to `eval/run_eval.py`; run all 60 cases on `Qwen2.5-3B-Instruct` | `eval/results_3b_baseline.json` generated |
| **M3 — Grounding Upgrade** | Add verb `surface` lists to `lexicon.json` + deterministic verb check in `canonicalizer.py` driven by M2 failure modes; re-run 60 cases | `hallucination_rate < prompt-only` and `recall > 0.5` |
| **M4 — Codec Fertility & LLM Eval** | Add `eval/eval_codec_llm.py` (plain vs encoded + legend on 3B); optional single-token BPE marker variant | `eval/results_codec_llm.json` + multi-tokenizer table |
| **M5 — Manuscript** | Draft full paper from `paper/outline.md`, LaTeX figures/tables, reproducible artifact script | Complete PDF + anonymous/public repo release |

---

## 3. Target Publication Venues

### Preprint (Immediate upon M5)
- **arXiv (`cs.CL` primary, `cs.AI` secondary)** — Establishes priority, gets feedback quickly, and pairs with your reproducible GitHub release.

### Conferences & Workshops (Best Fit)
- **Short / Findings papers:** ACL, EMNLP, NAACL, or COLING (*Findings* tracks welcome strong negative results, resource papers, and compact empirical analyses like the byte-vs-BPE finding).
- **Workshops (highest acceptance fit for v1):**
  - *Efficient NLP / Prompt & Context Compression* workshops at ACL/EMNLP.
  - *Trustworthy / Grounded / Constrained Generation* workshops at ACL/EMNLP/NeurIPS.
  - *Linguistic Resources / Historical & Constructed Languages* workshops (great match for the Orwellian knowledge graph).

### Journals (For Expanded v2)
- **Computational Linguistics** (MIT Press) — If expanding the formal grammar / linguistic analysis.
- **Computer Speech & Language** (Elsevier) or **Natural Language Engineering** (Cambridge) — Good fit for applied controlled-language + compression engineering with reproducible artifacts.
- **Transactions of the Association for Computational Linguistics (TACL)** — Stretch target once multi-model (3B, 7B, 8B+) and multi-tokenizer benchmarks are complete.

---

## 4. Reproducibility & Submission Checklist
- [ ] Pin Python deps (`requirements-dev.txt`, `pyproject.toml`) and tag a release commit.
- [ ] Document exact `llama.cpp` build tag (`b13751`), model filenames/hashes, and prompts.
- [ ] Include **both positive and negative results** (default-codebook BPE inflation, 0.5B GBNF semantic hallucination, `[S...]` digit-loop bug, `very very` ambiguity bug).
- [ ] Verify all citations in `newspeak-knowledge-graph/citations/bibliography.bib` and `docs/LITERATURE_REVIEW.md` before submission.
