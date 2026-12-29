# Codec Deterministic Summary Table

Tokenizer: `tiktoken:cl100k_base` | Codebook: `Codebook.default()` | Delta macros: enabled

| Case | Orig Bytes | Enc Bytes | Byte Savings (%) | Orig Tokens | Enc Tokens | Token Savings (%) | Delta Macros | Exact Text | Exact Token |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| `morph_rules` | 63 | 45 | 28.57 | 12 | 18 | -50.00 | 0 | PASS | PASS |
| `static_codebook` | 158 | 116 | 26.58 | 38 | 34 | 10.53 | 0 | PASS | PASS |
| `delta_macros` | 181 | 139 | 23.20 | 31 | 49 | -58.06 | 2 | PASS | PASS |
| `escape_safety` | 78 | 72 | 7.69 | 20 | 27 | -35.00 | 0 | PASS | PASS |
| `mixed_prose` | 234 | 177 | 24.36 | 46 | 54 | -17.39 | 1 | PASS | PASS |
| **Total** | **714** | **549** | **23.11** | **147** | **182** | **-23.81** | — | **PASS** | **PASS** |
