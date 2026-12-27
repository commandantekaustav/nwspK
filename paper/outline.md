# Working Title: *nwspK*: Formalizing Orwellian Newspeak as a Lexical Knowledge Graph and an Offline Lossless Shorthand Codec for LLM Pipelines

## Abstract
- Motivation: Context-window pressure in LLM pipelines vs. the need for 100% token-level losslessness offline.
- Contribution 1: A citation-backed lexical knowledge graph of Orwell's 1949 Newspeak rules, historical antecedents, and post-1949 scholarly enhancements (`newspeak-knowledge-graph/`).
- Contribution 2: An offline, CPU-only, 100% lossless LLM-native shorthand codec (`newspeak-codec/`) combining reversible Newspeak morphology, a trainable static phrase codebook, and inline delta macros.

## 1. Introduction
- George Orwell's *The Principles of Newspeak* (1949) as a formal language-reduction specification.
- Why Newspeak's design principles (morphological regularity, prefixation, compounding, vocabulary pruning) intersect with modern prompt compression.
- Distinction between ideological lossy reduction (Orwell) and strictly bijective lossless compression (`nwspK`).

## 2. Formalizing Newspeak: Lexical Knowledge Graph
- Schema & provenance model (`graph/schema.json`, `citations/sources.json`).
- Core Orwellian rules: A/B/C vocabularies, POS interchangeability, `un-`/`plus-`/`doubleplus-`, `-ful`/`-wise`, regularization (`-ed`, `-s/-es`, `-er/-est`), explicit exceptions (closed classes, `whom`/`shall`/`should` pruning, euphony overrides).
- Historical antecedents: Basic English (Ogden), Esperanto `mal-` (Verloren van Themaat), Nazi/Soviet syllabic contractions.
- Post-1949 scholarly enhancements & critiques: Klemperer (*LTI*), Young (*Counterlanguages*), Fowler et al. (Critical Linguistics), Lutz (*Doublespeak*), Poole (*Unspeak*), Green (*Dictionary of Jargon*), Dimitrov (*Strategic Silence*), Chomsky/Pullum/Pinker (determinism critiques), Praditya (neologisms), and 2024 cross-linguistic rule-consistency constraints.

## 3. Offline Lossless Codec Architecture (`newspeak-codec`)
- Design constraints: offline CPU-only, 100% token-level losslessness, LLM-native readability.
- 4-stage reversible pipeline:
  1. Marker escaping
  2. Pre-shared static codebook (`§<b62>`)
  3. Inline delta macros (`⟦d0=phrase⟧`)
  4. Reversible Newspeak morphological rules (`¬`, `+`, `++`, `~f`, `~w`)
- Pluggable tokenizer interface (`tiktoken`, HuggingFace `tokenizers`, zero-dependency fallback).

## 4. Empirical Evaluation & Entropy Limits
- Round-trip verification (exact text and exact token-ID match).
- Compression ratios across conversational prompts, repetitive system instructions, and domain-trained codebooks.
- Information-theoretic discussion of the 90% (10:1) target vs. natural English entropy (~1.0–1.5 bits/char).

## 5. Limitations & Future Work
- Trade-off between shorthand density and downstream LLM comprehension accuracy.
- Rust/PyO3 acceleration for high-throughput pipelines.
- Hybrid binary entropy coding (zstd/ANS) mode for storage/caching stages.

## 6. Conclusion
- Summary of artifacts and reproducibility instructions.
