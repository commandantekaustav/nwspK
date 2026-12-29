# Literature Review (`nwspK`)

This document tracks external literature supporting the two core claims of `nwspK`:
1. **Lossless Newspeak-inspired shorthand codec (`newspeak-codec`)** — BPE token savings, tokenizer fertility, and LLM comprehension.
2. **Controlled-language guard (`newspeak_guard`)** — syntax/GBNF constraints, evidence preservation, and semantic grounding.

For the 18 foundational Orwellian and linguistic citations, see [`newspeak-knowledge-graph/citations/CITATIONS.md`](../newspeak-knowledge-graph/citations/CITATIONS.md) and [`bibliography.bib`](../newspeak-knowledge-graph/citations/bibliography.bib).

---

## 1. Context Compression & Evidence Preservation

| Paper | arXiv ID | Date | Relevance to `nwspK` |
|---|---|---|---|
| **ProofKV: Compiling Complete Evidence Chains into Reusable KV Memory for Structured-Evidence QA** | `2612.14415v1` | 2026-12-09 | Preserving verifiable 1-to-1 evidence chains while cutting runtime token cost. ([PDF](https://arxiv.org/pdf/2612.14415v1)) |
| **CoRA-Bench: Evaluating Evidence Preservation by Context Selectors Under Token Budgets** | `2611.10238v1` | 2026-11-06 | Benchmark framing for measuring evidence retention under tight token budgets. ([PDF](https://arxiv.org/pdf/2611.10238v1)) |
| **From Retrieved Context to Runtime Control: Adaptive Compression for Edge-based RAG** | `2608.19535v1` | 2026-08-20 | Offline/edge RAG deployment with runtime-controlled compression (matches local `llama.cpp` setup). ([PDF](https://arxiv.org/pdf/2608.19535v1)) |
| **Evaluating Context Compaction on the Questions That Come Later** | `2610.27301v1` | 2026-10-19 | Quantifies downstream accuracy loss from context compaction — directly motivates our plain-vs-encoded eval. ([PDF](https://arxiv.org/pdf/2610.27301v1)) |
| **LMMR: Learned Multigranular Memory Retrieval for Small Language Model Agents** | `2611.22425v1` | 2026-11-17 | Small local models (0.5B–3B) operating under tight token budgets. ([PDF](https://arxiv.org/pdf/2611.22425v1)) |
| **SourceKV: Efficient KV Retrieval for Long-Context LLM Inference via Head-Level Index Sharing** | `2612.41824v1` | 2026-12-25 | Long-context retrieval efficiency with source provenance. ([PDF](https://arxiv.org/pdf/2612.41824v1)) |
| **The 2KB Token: Attending Directly to a Shared Cross-Layer KV Cache** | `2612.40502v2` | 2026-12-24 | Memory/representation-level token shrinkage for long contexts. ([PDF](https://arxiv.org/pdf/2612.40502v2)) |

## 2. Tokenizer Fertility, Representation & Measurement Pitfalls

| Paper | arXiv ID | Date | Relevance to `nwspK` |
|---|---|---|---|
| **Same Weights, Different Tokens: How Silent Library Changes Distort Multilingual Evaluation** | `2612.44250v1` | 2026-12-28 | Directly parallels our finding that `fallback-regex-v1` masked the `tiktoken:cl100k_base` token inflation. ([PDF](https://arxiv.org/pdf/2612.44250v1)) |
| **The Baseline Is the Question: Degenerate Empty Contexts in Token-Level Information Measures for Language Models** | `2612.44095v1` | 2026-12-28 | Rigorous token-level entropy / baseline measurement methodology for Section 4. ([PDF](https://arxiv.org/pdf/2612.44095v1)) |
| **High-Fertility Languages Reason in Compressed, Load-Bearing Chains** | `2612.13913v1` | 2026-12-08 | How high-fertility tokens affect reasoning chains — bridges both codec markers and CNL claims. ([PDF](https://arxiv.org/pdf/2612.13913v1)) |
| **A Corpus-Driven SentencePiece Unigram Tokenizer for Sindhi: Design and Benchmark Against Fourteen Existing Tokenizers** | `2611.20126v1` | 2026-11-15 | Template for benchmarking `newspeak-codec` markers across multiple popular tokenizers. ([PDF](https://arxiv.org/pdf/2611.20126v1)) |
| **Adapting Small Language Models to Romanized Nepali: Tokenizer Fertility, Reference Likelihood, and Generation Metrics** | `2611.12628v1` | 2026-11-09 | Small-model behavior under altered input representations and tokenizer fertility. ([PDF](https://arxiv.org/pdf/2611.12628v1)) |
| **What If Chinese Were Latinized? A Counterfactual Study of Input Representation, Tokenization, and Language Modeling** | `2611.32525v1` | 2026-11-24 | Counterfactual methodology for comparing plain English vs Newspeak shorthand/CNL. ([PDF](https://arxiv.org/pdf/2611.32525v1)) |
| **Sphota-Kosh: Multilingual Byte-Level BPE for Smaller Language Models** | `2612.36773v1` | 2026-12-22 | BPE efficiency design for smaller language models. ([PDF](https://arxiv.org/pdf/2612.36773v1)) |

---

## 3. Synthesis & Gap That `nwspK` Fills
- Most recent compression work operates in **KV-cache / latent space** or uses **lossy prompt selection**; `nwspK` offers a **zero-dependency, 100% lossless, human- and LLM-readable** textual codec grounded in a formal linguistic specification (Orwell's 1949 Newspeak).
- Our `tiktoken:cl100k_base` benchmark confirms a critical negative result echoed by `2612.44250v1`: **byte savings do not imply BPE token savings**. Non-ASCII shorthand markers (`§`, `¬`, `⟦`, `⟧`, `~f`, `~w`) inflate `cl100k_base` tokens by 1.9%–19.3% on default prose, whereas domain-trained codebooks on repetitive text achieve **49.6% real BPE token savings** at 100% losslessness.
- On the safety/grounding side, `newspeak_guard` separates **syntactic guarantees** (GBNF: `invalid_lines = 0`) from **semantic grounding** (entity + future verb-surface verification).

*Note: All arXiv metadata retrieved via `literature-search-arxiv`. Please verify individual paper licenses and arXiv API terms at https://info.arxiv.org/help/api/index.html.*
