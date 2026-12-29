# Newspeak Lexical Knowledge Graph

A comprehensive, citation-backed **lexical knowledge graph** encoding:
1. All core morphological, syntactic, phonological, prosodic, semantic, and pragmatic rules of **Newspeak** proposed by George Orwell in *Nineteen Eighty-Four* (1949 Appendix & novel narrative).
2. Historical antecedents and precursor essays (*Politics and the English Language*, Basic English, Esperanto `mal-`, Nazi/Soviet syllabic contractions).
3. Meaningful **post-1949 enhancements, scholarly frameworks, and critiques** (Klemperer's *LTI*, Young's *counterlanguages*, Fowler/Hodge/Kress Critical Linguistics, Lutz's 4-part *Doublespeak* typology, Poole's *Unspeak*, Green's *Dictionary of Jargon*, Dimitrov's *Strategic Silence*, Chomsky/Pullum/Pinker critiques of strong determinism, Praditya's 7-type neologism taxonomy, and the 2024 cross-linguistic rule-consistency constraint).

## Graph Summary

- **116 nodes** across 10 types: `Lexeme` (32), `Rule` (22), `Affix` (16), `DeletedConcept` (12), `Enhancement` (10), `IdeologicalPrinciple` (6), `VocabularyClass` (5), `HistoricalAntecedent` (5), `Exception` (4), `SourceLayer` (4).
- **124 directed edges** across 15 relation types (`EXAMPLE_OF`: 34, `USES_AFFIX`: 19, `ELIMINATES`: 13, `GOVERNED_BY`: 12, `APPLIES_TO`: 12, `DERIVES_FROM`: 8, `ENHANCES`: 7, etc.).
- **4 provenance layers:** *Orwell Appendix (1949)* (86), *Orwell Novel (1949)* (12), *Orwell Antecedents & Essays* (6), *Later Enhancements & Scholarship* (12).
- **18/18 verified BibTeX sources** (100% citation coverage).

## Directory Structure

```text
newspeak-knowledge-graph/
├── README.md
├── citations/                     # Dedicated folder for all citations & provenance
│   ├── CITATIONS.md               # Annotated bibliography by source tier
│   ├── bibliography.bib           # Standard BibTeX database
│   ├── sources.json               # Machine-readable citation registry referenced by graph
│   ├── rule_evidence_map.md       # Generated traceability matrix (Rule/Enhancement -> Citations)
│   └── claim_to_citation_table.md # Claim-to-citation audit table
├── graph/
│   ├── schema.json                # JSON Schema for nodes, edges, and required citations
│   ├── newspeak_graph.json        # Canonical property graph
│   ├── newspeak_graph.ttl         # W3C RDF/Turtle export
│   ├── newspeak_nodes.csv         # Flat CSV node table
│   └── newspeak_edges.csv         # Flat CSV edge table
├── scripts/
│   ├── build_and_validate.py      # Validates referential & citation integrity + generates exports
│   └── query_graph.py             # CLI query utility
└── visualizer/
    └── index.html                 # Interactive graph explorer
```

## Quick Start

Validate the graph and regenerate CSV, RDF/Turtle, and citation traceability exports:

```bash
python3 scripts/build_and_validate.py
```

Query nodes and citations from the command line:

```bash
python3 scripts/query_graph.py --type Rule
python3 scripts/query_graph.py --layer "Later Enhancements"
python3 scripts/query_graph.py --node R_EUPHONY
python3 scripts/query_graph.py --search doubleplus
```
