# nwspK

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25813440.svg)](https://doi.org/10.5281/zenodo.25813440)

Research repository investigating George Orwell's **Newspeak** (*Nineteen Eighty-Four*, 1949), its post-1949 scholarly extensions, and an **offline, 100% token-level lossless, LLM-native shorthand codec** inspired by Newspeak's morphological and lexical-compression rules.

## Repository Structure

```text
nwspK/
├── paper/                         # ARR short-paper manuscript workspace
│   ├── README.md
│   ├── main.tex                   # Master LaTeX file (uses acl.sty)
│   ├── refs.bib                   # Synced from newspeak-knowledge-graph/citations/bibliography.bib
│   ├── sections/                  # 00_abstract.tex, 01_intro.tex, 02_knowledge_graph.tex
│   ├── tables/                    # codec_summary, guard_summary, eval_status (.tex / .md)
│   ├── figures/                   # system_architecture.tex
│   ├── metric_traceability.md     # Claim-to-artifact provenance
│   └── outline.md
├── newspeak-knowledge-graph/      # Lexical knowledge graph (116 nodes, 124 edges, 18 citations)
│   ├── citations/                 # Dedicated citations folder (sources.json, bibliography.bib, CITATIONS.md, rule_evidence_map.md)
│   ├── graph/                     # Canonical JSON, JSON Schema, RDF/Turtle, CSV exports
│   ├── scripts/                   # Validation, export, and CLI query utilities
│   └── visualizer/                # Interactive HTML graph explorer
├── newspeak-codec/                # Offline 100% lossless LLM-native shorthand codec (Python 3.12)
│   ├── newspeak_codec/            # Codec, reversible rules, trainable codebook, pluggable tokenizer, CLI
│   └── tests/                     # Round-trip, fuzz, CLI, codebook tests
├── src/newspeak_guard/            # Newspeak-CNL validator: lexicon.json, grammar.py, canonicalizer.py, constraints.gbnf
├── tests/                         # Guard tests: grammar, GBNF equivalence fuzz, llama.cpp smoke, interop, eval
├── eval/                          # 60-case eval set + harness (stub / ollama / llama.cpp backends)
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
python3 newspeak-knowledge-graph/scripts/build_and_validate.py
```

### 2. Run the Offline Codec Test Suite
```bash
python3 -m unittest discover -s newspeak-codec/tests -v
```

### 3. Encode Input & Generate LLM System Prompt Legend
```bash
echo "It is important to note that in order to be very careful, do not forget." \
  | PYTHONPATH=newspeak-codec python3 -m newspeak_codec.cli encode --stats

PYTHONPATH=newspeak-codec python3 -m newspeak_codec.cli legend
```

### 4. Validate LLM output with the guard
See [src/newspeak_guard/README.md](src/newspeak_guard/README.md).
```bash
echo "@org:acme_corp buy @org:beta_ltd [S1]" | PYTHONPATH=src python3 -m newspeak_guard check
PYTHONPATH=src python3 eval/run_eval.py --backend stub
```
