# nwspK

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25813440.svg)](https://doi.org/10.5281/zenodo.25813440)

Empirical diagnostic and negative-result study testing whether George Orwell's **Newspeak** (*Nineteen Eighty-Four*, 1949)—formalized as a citation-backed lexical knowledge graph (`newspeak-knowledge-graph`)—yields practical gains when operationalized into two deterministic offline LLM subsystems: a lossless morphological shorthand codec (`newspeak-codec`) and a closed-lexicon controlled natural language (CNL) guard (`newspeak_guard`).

## Key Findings (`v0.1.0`)

| Component / Benchmark | Key Metrics | Artifact |
| :--- | :--- | :--- |
| **`newspeak-knowledge-graph`** | `116` nodes (`22` `Rule`), `124` edges, `18/18` verified BibTeX sources | `newspeak-knowledge-graph/graph/` |
| **`newspeak-codec`** (120-case, ASCII trained) | `11.78%` byte savings, `-2.61%` agg. token savings (`+3.93%` mean on `legal`), `120/120` exact bijection, `1.185 ms/KB` encode / `0.058 ms/KB` decode | `eval/results_codec_bench_120.json`, `eval/results_codec_baselines.json` |
| **`zlib` level-6 baseline** (120-case) | `34.79%` agg. byte savings (`33.32% ± 8.08%` mean), `120/120` exact round-trip | `eval/results_codec_baselines.json` |
| **`newspeak_guard` — stub** (60-case, `retry`) | `hal 0.161`, `rec 0.867`, `w_unf 0.000`, `abs 0.900`, `inv 0` | `eval/results_stub.json` |
| **`newspeak_guard` — 0.5B CPU** (`gbnf+retry`) | `hal 1.0`, `rec 0.0`, `w_unf 0.175`, `abs 0.0`, `inv 0` | `eval/results_llamacpp_qwen0.5b_60_v2.json` |
| **`newspeak_guard` — 7B T4** (`gbnf+retry`) | `hal 1.0`, `rec 0.0`, `w_unf 0.025`, `abs 0.9`, `inv 0` | `eval/results_llamacpp_qwen7b_60.json` |

*Takeaway:* `newspeak-codec` trails `zlib` in byte compression and inflates BPE tokens aggregate under `tiktoken:cl100k_base`. Scaling `newspeak_guard` 14× from 0.5B to 7B resolves abstention and post-GBNF recovery, yet `recall` remains `0.0` (`hallucination_rate = 1.0`)—isolating the gap between syntactic/entity compliance and semantic predicate fidelity.

## Repository Structure

```text
nwspK/
├── CITATION.cff                   # GitHub / Zenodo citation metadata (v0.1.0)
├── paper/                         # Preprint manuscript workspace (main.pdf, 10 pages)
│   ├── README.md
│   ├── main.tex                   # Master LaTeX file (\usepackage[preprint]{acl})
│   ├── main.pdf                   # Compiled preprint (0 errors, 0 undefined refs)
│   ├── refs.bib                   # KG citations + NLP/constrained-decoding refs + basu2026_nwspk
│   ├── sections/                  # 00_abstract.tex – 06_limitations.tex
│   ├── tables/                    # codec_summary, guard_summary, eval_status (.tex / .md)
│   ├── figures/                   # system_architecture.tex
│   ├── metric_traceability.md     # Claim-to-artifact provenance
│   └── outline.md
├── newspeak-knowledge-graph/      # Formal specification layer (116 nodes, 124 edges, 18 citations)
│   ├── citations/                 # sources.json, bibliography.bib, CITATIONS.md, rule_evidence_map.md
│   ├── graph/                     # Canonical JSON, JSON Schema, RDF/Turtle, CSV exports
│   ├── scripts/                   # Validation, export, and CLI query utilities
│   └── visualizer/                # Interactive HTML graph explorer
├── newspeak-codec/                # Offline lossless morphological codec probe (Python 3.12)
│   ├── newspeak_codec/            # Codec, reversible rules, trainable codebook, pluggable tokenizer, CLI
│   └── tests/                     # Round-trip, fuzz, CLI, codebook tests
├── src/newspeak_guard/            # Newspeak-CNL validator: lexicon.json, grammar.py, canonicalizer.py, constraints.gbnf
├── tests/                         # Guard tests: grammar, GBNF equivalence fuzz, llama.cpp smoke, interop, eval
├── eval/                          # 60-case eval set, 120-case codec corpus, baselines & JSON results
└── docs/ROADMAP.md                # Status and next steps
```

> The codec (compress) and the guard (constrain/validate) are independent. Guard text round-trips through the codec,
> but never feed codec-encoded text to the guard.

## Tests
```bash
pip install -r requirements-dev.txt
python -m pytest -q                              # guard + codec + eval (llama.cpp test skips if absent)
python -m unittest discover -s newspeak-codec/tests
PYTHONPATH=src python -m newspeak_guard.export_gbnf --check
```

## Quick Start

### 1. Validate the Lexical Knowledge Graph
```bash
python newspeak-knowledge-graph/scripts/build_and_validate.py
```

### 2. Run the Offline Codec Test Suite
```bash
python -m unittest discover -s newspeak-codec/tests -v
```

### 3. Encode Input & Generate LLM System Prompt Legend
```bash
echo "It is important to note that in order to be very careful, do not forget." \
  | PYTHONPATH=newspeak-codec python -m newspeak_codec.cli encode --stats

PYTHONPATH=newspeak-codec python -m newspeak_codec.cli legend
```

### 4. Validate LLM Output with the Guard
See [src/newspeak_guard/README.md](src/newspeak_guard/README.md).
```bash
echo "@org:acme_corp buy @org:beta_ltd [S1]" | PYTHONPATH=src python -m newspeak_guard check
PYTHONPATH=src python eval/run_eval.py --backend stub
```

## Citation

If you use this repository, knowledge graph, or evaluation data, please cite `nwspK v0.1.0` via [CITATION.cff](CITATION.cff) or the Zenodo DOI [`10.5281/zenodo.25813440`](https://doi.org/10.5281/zenodo.25813440):

```bibtex
@software{basu2026_nwspk,
  author    = {Basu, Kaustav},
  title     = {nwspK: Newspeak Knowledge Graph, Lossless Shorthand Codec, and Constrained CNL Guard},
  version   = {v0.1.0},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25813440},
  url       = {https://doi.org/10.5281/zenodo.25813440}
}
```
