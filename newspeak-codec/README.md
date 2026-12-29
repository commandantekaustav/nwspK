# newspeak-codec

Offline, **100% token-level lossless**, LLM-native text shorthand codec in Python 3.12.

Combines:
1. **Marker Escaping** — Guarantees literal reserved characters (`\`, `§`, `¬`, `⟦`, `⟧`, `+`, `~`) never collide with codec syntax.
2. **Pre-Shared Static Codebook** — Replaces frequent multi-word boilerplate with compact `§<b62>` markers shared with the downstream LLM system prompt (`newspeak_codec.cli legend`).
3. **Inline Delta Macros** — Automatically discovers document-local repeated phrases and emits `⟦d0=phrase⟧` headers when they yield net savings.
4. **Reversible Newspeak Morphological Rules** — `extremely ` → `++`, `very ` → `+`, `not ` → `¬`, `ful\b` → `~f`, `wise\b` → `~w`.
5. **Pluggable Tokenizer Interface** — Supports `tiktoken`, HuggingFace `tokenizers`, and a zero-dependency offline fallback regex tokenizer.

> **Empirical note (`paper/tables/codec_summary.md`):** Across the deterministic 5-case benchmark, `newspeak-codec` achieves **5/5 exact text and token-ID round-trip bijection** with **23.11% byte savings**, while incurring a **23.81% token count increase (`-23.81%` token savings)** under `tiktoken:cl100k_base` due to BPE fragmentation of multi-byte Unicode sigils.

> **Note on the 90% (10:1) compression target:** Natural English prose has an information-theoretic entropy floor of ~1.0–1.5 bits/character. This codec **strictly guarantees 100% losslessness** (never silently drops tokens) and reports exact byte and token savings; hitting 90% reduction requires high repetition or a domain-trained codebook (`train` command).

## Quick Start

```bash
# Run unit tests
python3 -m unittest discover -s tests -v

# Encode with live metrics
echo "It is important to note that in order to be very helpful, do not fail." | python3 -m newspeak_codec.cli encode --stats

# Print the decoder legend for your LLM system prompt
python3 -m newspeak_codec.cli legend

# Train a custom domain codebook offline
python3 -m newspeak_codec.cli train corpus1.txt corpus2.txt -o data/my_codebook.json
```
