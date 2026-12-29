Working Title: nwspK: Formalizing Orwellian Newspeak as a Lexical Knowledge Graph and an Offline Lossless Shorthand Codec for LLM Pipelines

Target Format: ACL Rolling Review (ARR) Short Paper (acl.sty, 4 pages main body + uncounted Limitations & References)

Abstract

• Motivation: Context-window pressure in offline LLM pipelines vs. the requirement for 100% deterministic round-trip losslessness without cloud APIs or neural compressors.
• Contribution 1 (newspeak-knowledge-graph): A 100% citation-backed lexical knowledge graph (116 nodes, 124 edges, 18 BibTeX sources) formalizing Orwell's 1949 grammar rules (22 Rule, 4 Exception), historical antecedents, and post-1949 scholarly critiques (10 Enhancement).
• Contribution 2 (newspeak-codec): An offline, CPU-only, 100% lossless shorthand codec combining marker escaping, a static base-62 codebook (§<b62>), inline delta macros (⟦d<b62>=phrase⟧), and reversible Newspeak morphological rules (++, +, ¬, ~f, ~w).
• Key Empirical Finding: Exact text and token-ID round-trip bijection (5/5 verified), demonstrating 23.11% byte savings alongside a -23.81% token count increase under tiktoken:cl100k_base—quantifying the subword fragmentation penalty of non-ASCII shorthand sigils in standard BPE tokenizers.

1. Introduction (~0.75 pages)

• George Orwell's The Principles of Newspeak (1949) viewed as a formal specification for morphological regularization and lexical compression.
• Why Newspeak's design principles (affixation, POS interchangeability, vocabulary pruning) intersect with modern prompt compression.
• Core distinction: Orwellian ideological lossy reduction vs. strictly bijective, lossless round-trip encoding (nwspK).
• Summary of open-source artifacts (newspeak-knowledge-graph, newspeak-codec, interactive HTML visualizer) and Figure 1 (paper/figures/system_architecture.tex).

2. Formalizing Newspeak: Lexical Knowledge Graph (~1.0 page)

• Schema & Provenance (graph/, citations/claim_to_citation_table.md): 4-layer graph architecture (116 nodes across 10 types, 124 edges across 15 relations) with 100% citation coverage (18/18 BibTeX keys verified via build_and_validate.py).
• Core Grammar & Exceptions: A/B/C vocabularies, POS interchangeability, affix operators (un-, plus-, doubleplus-, -ful, -wise), morphological regularization (-ed, -s/-es, -er/-est), and 4 explicit Exception nodes (closed classes, pronoun/modal pruning, euphony overrides).
• Historical Antecedents & Post-1949 Enhancements: Summary taxonomy table linking Basic English (Ogden), Esperanto mal- (Verloren van Themaat), Nazi/Soviet syllabic contractions, and 10 scholarly enhancements/critiques (Klemperer, Young, Fowler et al., Lutz, Poole, Green, Dimitrov, Chomsky/Pullum/Pinker, Praditya, and 2024 cross-linguistic consistency constraints).

3. Offline Lossless Codec Architecture (newspeak-codec) (~1.0 page)

• Design Constraints: Deterministic CPU-only execution, zero external model dependencies, exact string and token-ID round-trip bijection.
• 3.1 4-Stage Reversible Pipeline:
	1. escape_markers(): Collision-free escaping of reserved sigils.
	2. Static Phrase Codebook (§<b62>): Trainable frequency-ranked dictionary substitution.
	3. Inline Delta Macros (⟦d<b62>=phrase⟧): Single-pass dynamic deduplication for local prompt repetition.
	4. Reversible Morphological Rules: Symbolic affix compaction (++, +, ¬, ~f, ~w) derived from the Section 2 knowledge graph.
• Pluggable Tokenizer Interface: tiktoken, HuggingFace tokenizers, and zero-dependency fallback.
• 3.2 newspeak_guard CNL & GBNF Constrained Decoding: lexicon.json loaded by grammar.py (Lexicon.load(), validate_text()), branching into export_gbnf.py -> constraints.gbnf (token-level --grammar-file mask for llama.cpp) and canonicalizer.py (compile_prompt(), validate_output(), self_correct() retry loop with E_SRC/E_UNGROUND checks).

4. Empirical Evaluation & Tokenization Trade-offs (~0.9 pages)

• Round-Trip Bijection & Deterministic Compression (paper/tables/codec_summary.tex): Verified across newspeak-codec test suite (python -m unittest discover -s newspeak-codec/tests -t newspeak-codec -v) and deterministic 5-case benchmark (23.11% byte reduction, 5/5 exact text & token-ID match).
• The BPE Sigil Fragmentation Effect: Analysis of why cl100k_base expands token count by 23.81% despite 23.11% byte savings—multi-byte Unicode delimiters (§, ⟦, ⟧, ¬) split across BPE merge boundaries—and how ASCII-safe sigils or custom tokenizer merges resolve this gap.
• Information-Theoretic Bounds: Contextualizing structural prompt deduplication against Shannon entropy limits of natural English (~1.0–1.5 bits/char).
• 4.3 60-Case Downstream Evaluation (paper/tables/eval_status.tex): Verified 60-case stub oracle metrics from eval/results_stub.json (prompt-only, validate, retry; 0 invalid lines under validate/retry) alongside runnable Ollama and llama.cpp (GBNF) backends.

5. Conclusion (~0.35 pages)

• Synthesis of the citation-backed knowledge graph and lossless offline codec, with reproducibility commands (paper/metric_traceability.md).

Limitations (Uncounted ARR Section)

• Subword fragmentation under off-the-shelf BPE tokenizers (cl100k_base) requiring tokenizer-aware delimiter selection.
• Live Ollama / llama.cpp evaluation runs are not yet executed (stub oracle verified); tests/*.py equivalence/smoke sources remain bytecode-only; latency overhead of Python morphological passes vs. future Rust/PyO3 bindings.
• Scope boundary between symbolic lossless compression and binary entropy coding (zstd/ANS).

References (Uncounted ARR Section)

• Synced directly from newspeak-knowledge-graph/citations/bibliography.bib (18 canonical entries).