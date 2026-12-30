"""Generate a deterministic 120-case multi-domain codec benchmark corpus.

Domains (30 samples each):
  - prose: analytical and narrative English with varied boilerplate and modifiers
  - code: Python/JS/SQL docstrings, config snippets, and technical comments
  - legal: policy clauses, contract terms, and regulatory compliance statements
  - wiki: encyclopedic summaries spanning history, science, geography, and linguistics

Usage:
  python eval/make_codec_corpus.py
"""
from __future__ import annotations

import json
import random
from pathlib import Path

OUT_PATH = Path(__file__).with_name("codec_corpus.jsonl")

PROSE_OPENERS = [
    "It is important to note that in order to achieve reliable results,",
    "As a result of sustained observation, researchers report that",
    "On the other hand, historical evidence suggests that",
    "In addition to direct experimentation, there is no substitute for",
    "Due to the fact that assumptions shift quickly, analysts should be",
    "For example, when reviewing draft manuscripts, editors do not",
]
PROSE_BODIES = [
    "careful revision remains very helpful and extremely valuable for clarity.",
    "thoughtful synthesis does not discard useful context or nuanced phrasing.",
    "the Records Department at the Ministry of Truth revised the archival ledger again.",
    "field teams cannot be expected to overlook very subtle procedural anomalies.",
    "stepwise verification would be wise before issuing a public summary report.",
    "readers will be grateful when arguments are peaceful, concise, and faithful.",
]
PROSE_TAILS = [
    "Otherwise, minor inconsistencies compound into systemic misunderstanding across later reviews.",
    "According to the committee minutes, the same standard applies to every contributing author.",
    "With respect to reproducibility, the Records Department at the Ministry of Truth archived both drafts.",
    "There is no indication that the outcome was accidental or merely temporary.",
    "Very very careful readers still notice the contrast between theory and practice.",
    "Indeed, a resourceful observer should be cautious about taking shortcuts in verification.",
]

CODE_TEMPLATES = [
    (
        "def validate_batch(records, schema):\n"
        '    """Validate incoming records in order to ensure schema compliance.\n\n'
        "    It is important to note that malformed entries do not raise immediately;\n"
        "    instead, as a result of strict auditing, errors are collected and returned.\n"
        '    """\n'
        "    if not records:\n"
        "        return []\n"
        "    return [r for r in records if schema.check(r)]\n"
    ),
    (
        "class RetryPolicy:\n"
        '    """Exponential backoff policy with respect to transient network failures.\n\n'
        "    For example, a timeout error should be retried up to max_attempts, whereas\n"
        "    a syntax error cannot be recovered by retrying the same request payload.\n"
        '    """\n'
        "    def __init__(self, max_attempts: int = 3, delay_ms: int = 250):\n"
        "        self.max_attempts = max_attempts\n"
        "        self.delay_ms = delay_ms\n"
    ),
    (
        "// Pipeline configuration: ensure markers like [0], @user, +, ~, and \\ are escaped.\n"
        "const config = {\n"
        '  mode: "strict", // do not disable validation in production builds\n'
        "  maxRetries: 3,  // otherwise transient failures will be dropped\n"
        "  timeoutMs: 5000\n"
        "};\n"
    ),
    (
        "-- Query active citations according to the canonical schema definition.\n"
        "SELECT node_id, node_type, source_layer\n"
        "FROM newspeak_nodes\n"
        "WHERE citation_count >= 1 AND node_type IN ('Rule', 'Exception', 'Enhancement')\n"
        "ORDER BY node_type, node_id;\n"
    ),
    (
        "# Build rule: regenerate derived artifacts when source lexicon changes.\n"
        "if len(errors) > 0:\n"
        '    raise ValueError(f"Validation failed with {len(errors)} issues: {errors[0]}")\n'
        "# It is important to note that automated checks do not replace manual review.\n"
    ),
    (
        "def compute_ratio(orig_bytes: int, enc_bytes: int) -> float:\n"
        '    """Compute compression savings; returns 0.0 for empty inputs.\n\n'
        "    In addition to byte savings, callers should be mindful of token counts\n"
        "    because non-ASCII symbols can split across BPE merge boundaries.\n"
        '    """\n'
        "    return (1.0 - enc_bytes / orig_bytes) * 100.0 if orig_bytes else 0.0\n"
    ),
]

LEGAL_OPENERS = [
    "Section {n}.1 (Scope of Compliance). Pursuant to the Agreement and with respect to all Deliverables,",
    "Section {n}.2 (Confidential Information). According to the terms set forth herein, the Receiving Party shall not",
    "Section {n}.3 (Limitation of Liability). Due to the fact that neither Party controls external networks,",
    "Section {n}.4 (Audit and Retention). In order to satisfy regulatory obligations, each Vendor will be required to",
    "Section {n}.5 (Termination Notice). On the other hand, if a material breach cannot be cured within thirty days,",
    "Section {n}.6 (Amendment Procedure). It is important to note that any modification to this Schedule does not",
]
LEGAL_MIDDLES = [
    "disclose protected records to unauthorized third parties without prior written consent from the Compliance Officer.",
    "maintain complete, accurate, and verifiable audit logs for a period of not less than five calendar years.",
    "be liable for indirect, incidental, or consequential damages arising as a result of delayed performance.",
    "take effect unless executed in writing by duly authorized representatives of both the Licensor and the Licensee.",
    "remain binding upon the Parties; in addition to accrued fees, all pending obligations should be settled promptly.",
    "perform a very thorough and extremely careful review of all subcontracted services before final acceptance.",
]
LEGAL_CLOSERS = [
    "For example, the Receiving Party agrees that electronic signatures carry full legal force under applicable law.",
    "There is no waiver of any right or remedy unless expressly signed by the non-breaching Party.",
    "Otherwise, the disputed clause shall be construed pointwise and strictly in favor of lawful compliance.",
    "The Compliance Officer will notify the Receiving Party in writing according to the notice schedule in Annex A.",
    "Such records would be made available upon reasonable advance request during normal business hours.",
    "Nothing in this Section limits remedies for willful misconduct or intentional violation of statutory duties.",
]

WIKI_TOPICS = [
    (
        "Controlled natural language",
        "a subset of natural language obtained by restricting grammar and vocabulary in order to reduce ambiguity and complexity. "
        "For example, Basic English proposed by C. K. Ogden in 1930 reduced English to 850 core words, and technical standards "
        "such as Simplified Technical English do not permit unnecessary synonyms. In addition to human readability, controlled "
        "languages should be amenable to deterministic parsing and formal verification.",
    ),
    (
        "Byte-pair encoding",
        "a subword tokenization algorithm widely used in modern language models. According to the standard training procedure, "
        "the algorithm iteratively merges the most frequent adjacent byte or character pairs. It is important to note that "
        "rare symbols and multi-byte Unicode characters cannot be merged efficiently, so they often fragment into multiple tokens.",
    ),
    (
        "Shannon entropy",
        "a measure of the average information content produced by a stochastic data source. As a result of structural redundancy "
        "and grammatical constraints, natural English prose exhibits an entropy far lower than uniform random strings. "
        "Lossless coding schemes cannot be expected to compress arbitrary messages beyond their source entropy bound.",
    ),
    (
        "Context-free grammar",
        "a formal grammar whose production rules replace single nonterminal symbols with sequences of terminals and nonterminals. "
        "In compiler design and constrained decoding, context-free grammars will be translated into pushdown automata or GBNF rules "
        "so that invalid strings cannot be emitted during autoregressive generation.",
    ),
    (
        "Linguistic relativity",
        "the hypothesis that the structure of a language influences its speakers' worldview or cognition. On the other hand, "
        "modern cognitive science does not support strong determinism, noting that speakers readily express novel concepts through "
        "circumlocution and composition. Still, lexical categories remain very useful for studying cultural variation.",
    ),
    (
        "Esperanto",
        "the most widely spoken constructed international auxiliary language, introduced by L. L. Zamenhof in 1887. "
        "Its remarkably regular affix system uses prefixes such as mal- to derive direct antonyms, a design principle that "
        "is very helpful for minimizing vocabulary size. Scholars frequently compare its regular morphology with Newspeak.",
    ),
]


def build_corpus() -> list[dict]:
    rng = random.Random(2026)
    cases: list[dict] = []

    # 30 prose cases
    for i in range(30):
        opener = PROSE_OPENERS[i % len(PROSE_OPENERS)]
        body = PROSE_BODIES[(i * 2 + 1) % len(PROSE_BODIES)]
        tail = PROSE_TAILS[(i * 3) % len(PROSE_TAILS)]
        text = f"{opener} {body} {tail}"
        if i % 5 == 0:
            # Inject longer repetitive text to exercise delta macros
            text += f" {body} {tail}"
        if i % 7 == 0:
            # Inject literal reserved markers to test escaping overhead in worst-case samples
            text += r" [ref: §0 + ¬⟦d0=x⟧ ~ \ @1 !]"
        cases.append({"id": f"prose_{i:02d}", "domain": "prose", "text": text})

    # 30 code cases
    for i in range(30):
        base = CODE_TEMPLATES[i % len(CODE_TEMPLATES)]
        variant = (
            f"# Case {i:02d} — module_alpha_{i % 4}\n"
            + base
        )
        if i % 4 == 0:
            variant += "\n# Note: check token ratio vs byte ratio for very small snippets.\n"
        if i % 6 == 0:
            variant += "# Escaped tokens: [a=b] @tag !flag +offset ~home \\path\n"
        cases.append({"id": f"code_{i:02d}", "domain": "code", "text": variant})

    # 30 legal cases
    for i in range(30):
        op = LEGAL_OPENERS[i % len(LEGAL_OPENERS)].format(n=i + 1)
        mid = LEGAL_MIDDLES[(i * 5 + 2) % len(LEGAL_MIDDLES)]
        cl = LEGAL_CLOSERS[(i * 3 + 1) % len(LEGAL_CLOSERS)]
        text = f"{op} {mid} {cl}"
        if i % 4 == 0:
            text += (
                " The Receiving Party and the Compliance Officer acknowledge that "
                "the Receiving Party shall review all records with the Compliance Officer."
            )
        cases.append({"id": f"legal_{i:02d}", "domain": "legal", "text": text})

    # 30 wiki cases
    for i in range(30):
        title, desc = WIKI_TOPICS[i % len(WIKI_TOPICS)]
        decade = 1930 + (i % 10) * 10
        text = f"{title} ({decade}s overview): {title} is {desc}"
        if i % 3 == 0:
            text += (
                f" In modern surveys, {title} is very closely linked to automated evaluation "
                f"and remains extremely important in offline pipelines."
            )
        cases.append({"id": f"wiki_{i:02d}", "domain": "wiki", "text": text})

    assert len(cases) == 120
    rng.shuffle(cases)  # deterministic shuffle? Keep sorted by domain+id for readability
    cases.sort(key=lambda c: (c["domain"], c["id"]))
    return cases


def main() -> int:
    cases = build_corpus()
    with OUT_PATH.open("w", encoding="utf-8", newline="\n") as f:
        for c in cases:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(f"Wrote {len(cases)} cases to {OUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
