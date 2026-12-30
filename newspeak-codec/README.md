# newspeak-codec

Offline, **100% token-level lossless** morphological shorthand codec probe in Python 3.12, derived from the morphological rules in [`newspeak-knowledge-graph`](../newspeak-knowledge-graph/README.md).

Combines:
1. **Marker Escaping** — Guarantees literal reserved characters never collide with codec syntax in either **Unicode** (`§`, `¬`, `⟦`, `⟧`, `+`, `~`, `\`) or **ASCII-safe** (`@`, `!`, `[`, `]`, `+`, `~`, `\`) sigil mode.
2. **Pre-Shared Static Codebook** — Replaces frequent multi-word boilerplate with compact prefix + base-62 markers shared with the downstream LLM system prompt (`newspeak_codec.cli legend`).
3. **Inline Delta Macros** — Automatically discovers document-local repeated phrases and emits `⟦d0=phrase⟧` (Unicode) or `[d0=phrase]` (ASCII) headers when they yield net savings.
4. **Reversible Newspeak Morphological Rules** — `extremely ` → `++`, `very ` → `+`, `not ` → `¬` / `!`, `ful\b` → `~f`, `wise\b` → `~w`.
5. **Pluggable Tokenizer Interface** — Supports `tiktoken`, HuggingFace `tokenizers`, and a zero-dependency offline fallback regex tokenizer.

## Empirical Summary (`tiktoken:cl100k_base`)

Rather than pitching `newspeak-codec` as a general-purpose prompt compressor, we evaluate it as a controlled probe against `zlib` level 6 and BPE tokenization:

| Benchmark | Config | Byte Savings | Token Savings | Latency / Notes |
| :--- | :--- | ---: | ---: | :--- |
| **5-case diagnostic** (`paper/tables/codec_summary.md`) | Unicode, `default` | `23.11%` | `-23.81%` | `5/5` exact bijection |
| **5-case diagnostic** (`paper/tables/codec_summary.md`) | ASCII, `default` | `27.03%` | `-16.33%` | `5/5` exact bijection |
| **120-case multi-domain** (`eval/results_codec_bench_120.json`) | ASCII, `trained` | `11.78%` | `-2.61%` agg. (`+3.93%` `legal`) | `120/120` exact bijection |
| **`zlib` level-6 baseline** (`eval/results_codec_baselines.json`) | Standard `zlib` | `34.79%` (`33.32% ± 8.08%` mean) | — | `120/120` exact round-trip |
| **Wall-clock latency** (`eval/results_codec_baselines.json`) | ASCII, `trained` (5 runs) | — | — | `1.185 ms/KB` encode, `0.058 ms/KB` decode (`20.4×` faster decode) |

> **Note on entropy limits:** Natural English prose has an information-theoretic entropy floor of ~1.0–1.5 bits/character. This codec **strictly guarantees 100% losslessness** (never silently drops tokens) and reports exact byte and token savings; it trails `zlib` on raw byte compression and incurs BPE token inflation on non-repetitive text.

## Quick Start

```bash
# Run unit tests
python -m unittest discover -s tests -v

# Encode with live metrics
echo "It is important to note that in order to be very helpful, do not fail." | python -m newspeak_codec.cli encode --stats

# Print the decoder legend for your LLM system prompt
python -m newspeak_codec.cli legend

# Train a custom domain codebook offline
python -m newspeak_codec.cli train corpus1.txt corpus2.txt -o data/my_codebook.json
```
