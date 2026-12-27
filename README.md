# nwspK

Research repository investigating George Orwell's **Newspeak** (*Nineteen Eighty-Four*, 1949), its post-1949 scholarly extensions, and an **offline, 100% token-level lossless, LLM-native shorthand codec** inspired by Newspeak's morphological and lexical-compression rules.

## Repository Structure

```text
nwspK/
├── paper/                         # Research paper outline & manuscript workspace
│   ├── README.md
│   └── outline.md
├── newspeak-knowledge-graph/      # Lexical knowledge graph (116 nodes, 124 edges, 18 citations)
│   ├── citations/                 # Dedicated citations folder (sources.json, bibliography.bib, CITATIONS.md, rule_evidence_map.md)
│   ├── graph/                     # Canonical JSON, JSON Schema, RDF/Turtle, CSV exports
│   ├── scripts/                   # Validation, export, and CLI query utilities
│   └── visualizer/                # Interactive HTML graph explorer
└── newspeak-codec/                # Offline 100% lossless LLM-native shorthand codec (Python 3.12)
    ├── newspeak_codec/            # Codec, reversible rules, trainable codebook, pluggable tokenizer, CLI
    └── tests/                     # Round-trip losslessness unit tests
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
