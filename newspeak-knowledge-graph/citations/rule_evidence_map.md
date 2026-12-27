# Rule & Enhancement Evidence Traceability Matrix

Generated automatically by `scripts/build_and_validate.py` from `graph/newspeak_graph.json` and `citations/sources.json`.

## Core Newspeak Rules (Orwell 1949)

| ID | Rule | Domain | Formal Pattern | Citations |
| --- | --- | --- | --- | --- |
| `R_POS_INTERCHANGE` | Total Part-of-Speech Interchangeability | Morphosyntax | `∀w ∈ Lexicon: Cat(w) ⊇ {N, V, Adj, Adv}` | `orwell1949_appendix` |
| `R_NV_UNIFICATION` | Noun-Verb Root Unification | Morphology | `{N_root, V_root} → single NV_stem` | `orwell1949_appendix` |
| `R_ADJ_FUL` | Uniform Adjective Formation (-ful) | Morphology | `Adj(w) = w + '-ful'` | `orwell1949_appendix` |
| `R_ADV_WISE` | Uniform Adverb Formation (-wise) | Morphology | `Adv(w) = w + '-wise'` | `orwell1949_appendix`, `orwell1949_novel` |
| `R_NEG_UN` | Universal Negation Prefix (un-) | Morphology | `NEG(w) = 'un-' + w` | `orwell1949_appendix`, `orwell1949_novel` |
| `R_INTENS_PLUS` | Intensification Prefixes (plus- / doubleplus-) | Morphology | `INTENS₁(w) = 'plus-' + w; INTENS₂(w) = 'doubleplus-' + w` | `orwell1949_appendix`, `orwell1949_novel` |
| `R_PREP_PREFIX` | Prepositional Prefix Modification | Morphology | `MOD(w) = p + w, p ∈ {ante-, post-, up-, down-, ...}` | `orwell1949_appendix`, `orwell1949_novel` |
| `R_REG_VERB` | Regularized Verb Inflection (-ed) | Inflectional Morphology | `PAST(v) = PP(v) = v + '-ed'` | `orwell1949_appendix` |
| `R_REG_PLURAL` | Regularized Noun Plurals (-s / -es) | Inflectional Morphology | `PL(n) = n + ('-s' | '-es')` | `orwell1949_appendix` |
| `R_REG_COMP` | Regularized Comparatives & Superlatives (-er / -est) | Inflectional Morphology | `COMP(a) = a + '-er'; SUP(a) = a + '-est'` | `orwell1949_appendix` |
| `R_ANTONYM_ELIM` | Pairwise Antonym Elimination | Lexical Semantics | `{X, Y_ant} → {X, un-X} (delete Y_ant)` | `orwell1949_appendix` |
| `R_B_COMPOUND` | B-Vocabulary Mandatory Compounding | Word Formation | `B_word = clip(w₁) ⊕ clip(w₂) [+ ...] → NV_stem` | `orwell1949_appendix` |
| `R_NON_ETYM` | Non-Etymological Ordering & Clipping | Word Formation | `order(w₁, w₂) governed by phonology, not head-final/initial syntax` | `orwell1949_appendix` |
| `R_SYLLABIC_ABBR` | Syllabic Abbreviation / Telescoping | Word Formation & Pragmatics | `MultiWordName → 2–3 syllable blend` | `orwell1949_appendix` |
| `R_EUPHONY` | Euphony & Rapid Pronounceability | Phonology | `Euphony > Regularity (preserve MeaningExactness)` | `orwell1949_appendix` |
| `R_STACCATO` | Staccato Trochaic/Spondaic Rhythm | Prosody | `σ́ (σ) σ́  (2–3 syllables, dual primary stress)` | `orwell1949_appendix` |
| `R_BLANKET_WORD` | Blanket Ideological Subsumption | Lexical Semantics | `⋃{c₁, c₂, ..., cₙ} → single blanket lexeme` | `orwell1949_appendix` |
| `R_AMBIVALENCE` | Ideological Ambivalence (In-Group / Out-Group) | Pragmatics | `Eval(w, Party) = + ; Eval(w, Enemy) = -` | `orwell1949_appendix` |
| `R_EUPHEMISM_INV` | Euphemistic Polarity Inversion | Pragmatics & Semantics | `Name(institution) = Label(opposite_function)` | `orwell1949_appendix`, `orwell1949_novel` |
| `R_TELEGRAPHIC` | Telegraphic / Cablese Working Compression | Syntax & Discourse | — | `orwell1949_novel` |
| `R_C_COMPARTMENT` | C-Vocabulary Compartmentalization | Sociolinguistics | — | `orwell1949_appendix` |
| `R_SEMANTIC_BLEACH` | Semantic Purging & Narrowing | Lexical Semantics | — | `orwell1949_appendix` |

## Post-1949 Enhancements & Critiques

| ID | Enhancement / Model | Year | Domain | Citations |
| --- | --- | --- | --- | --- |
| `ENH_LTI` | LTI Philological Model (Klemperer) | 1947 / 2000 | Historical Philology | `klemperer1947_lti` |
| `ENH_COUNTERLANG` | Totalitarian Language & Counterlanguages (Young) | 1991 | Historical Sociolinguistics | `young1991_totalitarian`, `burgess1978_1985` |
| `ENH_CRITICAL_LING` | Critical Linguistics & CDA (Fowler, Hodge, Kress) | 1979 / 1991 | Discourse Analysis | `fowler1979_1991_critical` |
| `ENH_JARGON_DICT` | Institutional Jargon Extension (Green) | 1984 | Lexicography | `green1984_jargon` |
| `ENH_DOUBLESPEAK` | Doublespeak 4-Part Typology (Lutz) | 1989 | Rhetoric & Pragmatics | `lutz1989_doublespeak` |
| `ENH_UNSPEAK` | Unspeak: Presuppositional Framing (Poole) | 2006 | Pragmatics & Media | `poole2006_unspeak` |
| `ENH_SILENCE` | Strategic & Implicit Silence (Dimitrov) | 2019 | Strategic Communication | `dimitrov2019_silence` |
| `ENH_WHORF_CRITIQUE` | Determinism Critique & Mentalese (Chomsky, Pullum, Pinker) | 1979-1994 | Cognitive Linguistics | `chomsky1979_language`, `pullum1989_eskimo`, `pinker1994_instinct` |
| `ENH_NEOLOGISM_TAX` | Seven-Type Neologism Taxonomy (Praditya) | 2020 | Lexicology & Translation | `praditya2020_neologisms`, `translation2024_intrinsic` |
| `ENH_RULE_CONSISTENCY` | Cross-Linguistic Rule-Consistency Constraint (2024) | 2024 | Translation & Morphology | `translation2024_intrinsic` |

## Explicit Exceptions

| ID | Exception | Domain | Citations |
| --- | --- | --- | --- |
| `EXC_CLOSED_CLASS` | Closed-Class Irregular Retention | Inflectional Morphology | `orwell1949_appendix` |
| `EXC_WHOM_SHALL` | Deletion of whom, shall, and should | Syntax | `orwell1949_appendix` |
| `EXC_EUPHONY_OV` | Euphony Override of Regularity | Phonology / Morphology | `orwell1949_appendix` |
| `EXC_A_COMPOUND` | Non-Ideological A-Vocab Compounds | Word Formation | `orwell1949_appendix`, `orwell1949_novel` |
