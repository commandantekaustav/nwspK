# System Architecture: `newspeak-codec` & `src/newspeak_guard`

Verified against:
- `newspeak-codec/newspeak_codec/{rules,codebook,codec}.py`
- `src/newspeak_guard/{lexicon.json,grammar.py,export_gbnf.py,constraints.gbnf,canonicalizer.py}`
- `eval/run_eval.py`

> **Note:** `newspeak-codec` is **not** wired into `src/newspeak_guard` or `eval/run_eval.py`. The two subsystems are independent and depicted as two separate panels below.

## Mermaid Diagram

```mermaid
flowchart TB
    subgraph PanelA["(a) newspeak-codec (lossless round-trip)"]
        direction TB
        Raw["Raw Text"]
        E1["1. escape_markers()<br/>rules.py: \\ § ¬ ⟦ ⟧ + ~"]
        E2["2. Static Codebook<br/>codebook.py: §&lt;b62&gt;"]
        E3["3. Inline Delta Macros<br/>codec.py: ⟦d&lt;b62&gt;=phrase⟧"]
        E4["4. Newspeak Rules<br/>rules.py: ++ + ¬ ~f ~w"]
        Enc["Encoded Text"]
        Dec["Inverse Codec (4⁻¹ → 3⁻¹ → 2⁻¹ → 1⁻¹)"]
        RawOut["Raw Text<br/>(exact text & token round-trip)"]
        Raw --> E1 --> E2 --> E3 --> E4 --> Enc --> Dec --> RawOut
    end

    subgraph PanelB["(b) newspeak_guard (CNL + constrained decoding)"]
        direction TB
        Lex["lexicon.json<br/>(nouns, verbs, modifiers, types)"]
        Gram["grammar.py<br/>Lexicon.load() / validate_text()"]
        Exp["export_gbnf.py<br/>build_gbnf()"]
        GBNF["constraints.gbnf<br/>(--grammar-file mask)"]
        Prompt["canonicalizer.py<br/>compile_prompt()"]
        LLM["LLM backend (Ollama / llama.cpp)<br/>CNL prompt + context; GBNF mask (llama.cpp only)"]
        Val["canonicalizer.py: validate_output() / self_correct()<br/>(grammar codes + E_SRC / E_UNGROUND)"]
        Conds["eval conditions (eval/run_eval.py):<br/>prompt-only / validate / retry / gbnf"]

        Lex --> Gram
        Gram --> Exp --> GBNF
        Gram --> Prompt
        GBNF --> LLM
        Prompt --> LLM
        LLM --> Val
        Val -.->|feedback, ≤3 rounds| LLM
        Val --- Conds
    end
```
