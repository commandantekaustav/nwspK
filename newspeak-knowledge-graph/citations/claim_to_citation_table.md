# Structured Claim-to-Citation Table (Newspeak Knowledge Graph)

Generated from [newspeak_graph.json](../graph/newspeak_graph.json) (116 nodes, 124 edges), [rule_evidence_map.md](rule_evidence_map.md), and [bibliography.bib](bibliography.bib).

## Coverage Summary

| Metric | Count |
| --- | ---: |
| Total nodes | 116 |
| Nodes with `citation_ids` | 116 |
| Total edges | 124 |
| Edges with `citation_ids` | 124 |
| Unique `bibliography.bib` keys defined | 18 |
| Unique `bibliography.bib` keys used in graph | 18 |
| Missing keys (in graph but not `.bib`) | 0 |

## 1. Linguistic Rules, Enhancements & Exceptions → Citations & Linked Edges

| Node ID | Type | Claim / Label | Domain | BibTeX Key(s) | Outgoing Edges | Incoming Edges |
| --- | --- | --- | --- | --- | --- | --- |
| `R_POS_INTERCHANGE` | `Rule` | Total Part-of-Speech Interchangeability | Morphosyntax | `orwell1949_appendix` | 3 (`E020`, `E021`, `E022`) | 1 (`E023`) |
| `R_NV_UNIFICATION` | `Rule` | Noun-Verb Root Unification | Morphology | `orwell1949_appendix` | 3 (`E023`, `E062`, `E063`) | 2 (`E110`, `E111`) |
| `R_ADJ_FUL` | `Rule` | Uniform Adjective Formation (-ful) | Morphology | `orwell1949_appendix` | 1 (`E024`) | 1 (`E052`) |
| `R_ADV_WISE` | `Rule` | Uniform Adverb Formation (-wise) | Morphology | `orwell1949_appendix`, `orwell1949_novel` | 2 (`E025`, `E064`) | — |
| `R_NEG_UN` | `Rule` | Universal Negation Prefix (un-) | Morphology | `orwell1949_appendix`, `orwell1949_novel` | 2 (`E026`, `E133`) | 3 (`E037`, `E113`, `E152`) |
| `R_INTENS_PLUS` | `Rule` | Intensification Prefixes (plus- / doubleplus-) | Morphology | `orwell1949_appendix`, `orwell1949_novel` | 2 (`E027`, `E028`) | 2 (`E112`, `E153`) |
| `R_PREP_PREFIX` | `Rule` | Prepositional Prefix Modification | Morphology | `orwell1949_appendix`, `orwell1949_novel` | 4 (`E029`, `E030`, `E031`, `E032`) | 1 (`E107`) |
| `R_REG_VERB` | `Rule` | Regularized Verb Inflection (-ed) | Inflectional Morphology | `orwell1949_appendix` | 3 (`E033`, `E050`, `E066`) | 2 (`E053`, `E114`) |
| `R_REG_PLURAL` | `Rule` | Regularized Noun Plurals (-s / -es) | Inflectional Morphology | `orwell1949_appendix` | 2 (`E034`, `E067`) | 1 (`E115`) |
| `R_REG_COMP` | `Rule` | Regularized Comparatives & Superlatives (-er / -est) | Inflectional Morphology | `orwell1949_appendix` | 2 (`E035`, `E068`) | 1 (`E116`) |
| `R_ANTONYM_ELIM` | `Rule` | Pairwise Antonym Elimination | Lexical Semantics | `orwell1949_appendix` | 3 (`E037`, `E060`, `E061`) | — |
| `R_B_COMPOUND` | `Rule` | B-Vocabulary Mandatory Compounding | Word Formation | `orwell1949_appendix` | 1 (`E038`) | 4 (`E055`, `E080`, `E089`, `E151`) |
| `R_NON_ETYM` | `Rule` | Non-Etymological Ordering & Clipping | Word Formation | `orwell1949_appendix` | 1 (`E039`) | 2 (`E085`, `E086`) |
| `R_SYLLABIC_ABBR` | `Rule` | Syllabic Abbreviation / Telescoping | Word Formation & Pragmatics | `orwell1949_appendix` | 4 (`E036`, `E040`, `E130`, `E131`) | 3 (`E102`, `E103`, `E122`) |
| `R_EUPHONY` | `Rule` | Euphony & Rapid Pronounceability | Phonology | `orwell1949_appendix` | 2 (`E052`, `E053`) | 1 (`E054`) |
| `R_STACCATO` | `Rule` | Staccato Trochaic/Spondaic Rhythm | Prosody | `orwell1949_appendix` | 1 (`E041`) | 1 (`E094`) |
| `R_BLANKET_WORD` | `Rule` | Blanket Ideological Subsumption | Lexical Semantics | `orwell1949_appendix` | 2 (`E042`, `E072`) | 4 (`E084`, `E091`, `E092`, `E148`) |
| `R_AMBIVALENCE` | `Rule` | Ideological Ambivalence (In-Group / Out-Group) | Pragmatics | `orwell1949_appendix` | 1 (`E043`) | 1 (`E087`) |
| `R_EUPHEMISM_INV` | `Rule` | Euphemistic Polarity Inversion | Pragmatics & Semantics | `orwell1949_appendix`, `orwell1949_novel` | 1 (`E044`) | 6 (`E095`, `E097`, `E099`, `E101`, `E140`…) |
| `R_TELEGRAPHIC` | `Rule` | Telegraphic / Cablese Working Compression | Syntax & Discourse | `orwell1949_novel` | 1 (`E048`) | 1 (`E106`) |
| `R_C_COMPARTMENT` | `Rule` | C-Vocabulary Compartmentalization | Sociolinguistics | `orwell1949_appendix` | 1 (`E045`) | — |
| `R_SEMANTIC_BLEACH` | `Rule` | Semantic Purging & Narrowing | Lexical Semantics | `orwell1949_appendix` | 2 (`E046`, `E047`) | 3 (`E108`, `E109`, `E144`) |
| `ENH_LTI` | `Enhancement` | LTI Philological Model (Klemperer) | Historical Philology | `klemperer1947_lti` | 2 (`E140`, `E141`) | — |
| `ENH_COUNTERLANG` | `Enhancement` | Totalitarian Language & Counterlanguages (Young) | Historical Sociolinguistics | `young1991_totalitarian`, `burgess1978_1985` | 2 (`E142`, `E143`) | — |
| `ENH_CRITICAL_LING` | `Enhancement` | Critical Linguistics & CDA (Fowler, Hodge, Kress) | Discourse Analysis | `fowler1979_1991_critical` | 2 (`E144`, `E145`) | — |
| `ENH_JARGON_DICT` | `Enhancement` | Institutional Jargon Extension (Green) | Lexicography | `green1984_jargon` | 1 (`E146`) | — |
| `ENH_DOUBLESPEAK` | `Enhancement` | Doublespeak 4-Part Typology (Lutz) | Rhetoric & Pragmatics | `lutz1989_doublespeak` | 1 (`E147`) | — |
| `ENH_UNSPEAK` | `Enhancement` | Unspeak: Presuppositional Framing (Poole) | Pragmatics & Media | `poole2006_unspeak` | 1 (`E148`) | — |
| `ENH_SILENCE` | `Enhancement` | Strategic & Implicit Silence (Dimitrov) | Strategic Communication | `dimitrov2019_silence` | 1 (`E149`) | — |
| `ENH_WHORF_CRITIQUE` | `Enhancement` | Determinism Critique & Mentalese (Chomsky, Pullum, Pinker) | Cognitive Linguistics | `chomsky1979_language`, `pullum1989_eskimo`, `pinker1994_instinct` | 1 (`E150`) | — |
| `ENH_NEOLOGISM_TAX` | `Enhancement` | Seven-Type Neologism Taxonomy (Praditya) | Lexicology & Translation | `praditya2020_neologisms`, `translation2024_intrinsic` | 1 (`E151`) | — |
| `ENH_RULE_CONSISTENCY` | `Enhancement` | Cross-Linguistic Rule-Consistency Constraint (2024) | Translation & Morphology | `translation2024_intrinsic` | 2 (`E152`, `E153`) | — |
| `EXC_CLOSED_CLASS` | `Exception` | Closed-Class Irregular Retention | Inflectional Morphology | `orwell1949_appendix` | 1 (`E051`) | 1 (`E050`) |
| `EXC_WHOM_SHALL` | `Exception` | Deletion of whom, shall, and should | Syntax | `orwell1949_appendix` | 1 (`E065`) | 1 (`E051`) |
| `EXC_EUPHONY_OV` | `Exception` | Euphony Override of Regularity | Phonology / Morphology | `orwell1949_appendix` | 1 (`E054`) | 3 (`E096`, `E098`, `E100`) |
| `EXC_A_COMPOUND` | `Exception` | Non-Ideological A-Vocab Compounds | Word Formation | `orwell1949_appendix`, `orwell1949_novel` | 1 (`E055`) | 1 (`E104`) |

## 2. Node Coverage by Type (116 Nodes)

| Node Type | Node Count | Cited Nodes | BibTeX Key(s) Used |
| --- | ---: | ---: | --- |
| `Lexeme` | 32 | 32 | `orwell1949_appendix`, `orwell1949_novel` |
| `Rule` | 22 | 22 | `orwell1949_appendix`, `orwell1949_novel` |
| `Affix` | 16 | 16 | `orwell1949_appendix`, `orwell1949_novel` |
| `DeletedConcept` | 12 | 12 | `orwell1949_appendix` |
| `Enhancement` | 10 | 10 | `burgess1978_1985`, `chomsky1979_language`, `dimitrov2019_silence`, `fowler1979_1991_critical`, `green1984_jargon`, `klemperer1947_lti`, `lutz1989_doublespeak`, `pinker1994_instinct`, `poole2006_unspeak`, `praditya2020_neologisms`, `pullum1989_eskimo`, `translation2024_intrinsic`, `young1991_totalitarian` |
| `IdeologicalPrinciple` | 6 | 6 | `orwell1949_appendix`, `orwell1949_novel` |
| `HistoricalAntecedent` | 5 | 5 | `klemperer1947_lti`, `ogden1930_basic`, `orwell1946_politics`, `orwell1949_appendix`, `verloren1983_esperanto`, `young1991_totalitarian` |
| `VocabularyClass` | 5 | 5 | `burgess1978_1985`, `orwell1949_appendix`, `young1991_totalitarian` |
| `Exception` | 4 | 4 | `orwell1949_appendix`, `orwell1949_novel` |
| `SourceLayer` | 4 | 4 | `fowler1979_1991_critical`, `klemperer1947_lti`, `lutz1989_doublespeak`, `ogden1930_basic`, `orwell1946_politics`, `orwell1949_appendix`, `orwell1949_novel`, `poole2006_unspeak`, `translation2024_intrinsic`, `verloren1983_esperanto`, `young1991_totalitarian` |

## 3. Edge Coverage by Relation (124 Edges)

| Relation | Edge Count | Cited Edges | BibTeX Key(s) Used |
| --- | ---: | ---: | --- |
| `EXAMPLE_OF` | 34 | 34 | `orwell1949_appendix`, `orwell1949_novel` |
| `USES_AFFIX` | 19 | 19 | `orwell1949_appendix`, `orwell1949_novel` |
| `ELIMINATES` | 13 | 13 | `orwell1949_appendix` |
| `APPLIES_TO` | 12 | 12 | `orwell1949_appendix` |
| `GOVERNED_BY` | 12 | 12 | `orwell1949_appendix`, `orwell1949_novel` |
| `DERIVES_FROM` | 8 | 8 | `ogden1930_basic`, `orwell1946_politics`, `orwell1949_appendix`, `orwell1949_novel`, `verloren1983_esperanto`, `young1991_totalitarian` |
| `ENHANCES` | 7 | 7 | `fowler1979_1991_critical`, `klemperer1947_lti`, `lutz1989_doublespeak`, `poole2006_unspeak`, `praditya2020_neologisms`, `translation2024_intrinsic` |
| `ATTESTED_IN` | 5 | 5 | `orwell1949_appendix`, `orwell1949_novel`, `young1991_totalitarian` |
| `EXTENDS_TO` | 4 | 4 | `dimitrov2019_silence`, `fowler1979_1991_critical`, `green1984_jargon`, `klemperer1947_lti` |
| `HAS_EXCEPTION` | 3 | 3 | `orwell1949_appendix` |
| `CRITIQUES` | 2 | 2 | `chomsky1979_language`, `pinker1994_instinct`, `pullum1989_eskimo`, `young1991_totalitarian` |
| `OVERRIDES` | 2 | 2 | `orwell1949_appendix` |
| `PRODUCES` | 1 | 1 | `young1991_totalitarian` |
| `REPLACES` | 1 | 1 | `orwell1949_appendix` |
| `SUBCLASS_OF` | 1 | 1 | `orwell1949_appendix` |

## 4. Per-Citation Footprint (`bibliography.bib` Keys)

| BibTeX Key | Nodes Citing | Edges Citing | Example Rules / Enhancements / Exceptions |
| --- | ---: | ---: | --- |
| `burgess1978_1985` | 2 | 0 | `ENH_COUNTERLANG` |
| `chomsky1979_language` | 1 | 1 | `ENH_WHORF_CRITIQUE` |
| `dimitrov2019_silence` | 1 | 1 | `ENH_SILENCE` |
| `fowler1979_1991_critical` | 2 | 2 | `ENH_CRITICAL_LING` |
| `green1984_jargon` | 1 | 1 | `ENH_JARGON_DICT` |
| `klemperer1947_lti` | 3 | 2 | `ENH_LTI` |
| `lutz1989_doublespeak` | 2 | 1 | `ENH_DOUBLESPEAK` |
| `ogden1930_basic` | 2 | 1 | — |
| `orwell1946_politics` | 3 | 1 | — |
| `orwell1949_appendix` | 89 | 95 | `R_POS_INTERCHANGE`, `R_NV_UNIFICATION`, `R_ADJ_FUL`, `R_ADV_WISE`, `R_NEG_UN`, `R_INTENS_PLUS`… |
| `orwell1949_novel` | 37 | 11 | `R_ADV_WISE`, `R_NEG_UN`, `R_INTENS_PLUS`, `R_PREP_PREFIX`, `R_EUPHEMISM_INV`, `R_TELEGRAPHIC`… |
| `pinker1994_instinct` | 1 | 1 | `ENH_WHORF_CRITIQUE` |
| `poole2006_unspeak` | 2 | 1 | `ENH_UNSPEAK` |
| `praditya2020_neologisms` | 1 | 1 | `ENH_NEOLOGISM_TAX` |
| `pullum1989_eskimo` | 1 | 1 | `ENH_WHORF_CRITIQUE` |
| `translation2024_intrinsic` | 3 | 3 | `ENH_NEOLOGISM_TAX`, `ENH_RULE_CONSISTENCY` |
| `verloren1983_esperanto` | 2 | 1 | — |
| `young1991_totalitarian` | 5 | 5 | `ENH_COUNTERLANG` |
