"""Prompt compiler + output validator with self-correction feedback."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Mapping, Optional

from .grammar import Issue, Lexicon, Statement, validate_text


@dataclass
class Result:
    ok: bool
    statements: list = field(default_factory=list)
    issues: list = field(default_factory=list)

    def feedback(self) -> str:
        """Concise error list for an LLM retry."""
        if self.ok:
            return "OK"
        return "FIX (resend all lines):\n" + "\n".join(f"- {i}" for i in self.issues)

    @property
    def canonical(self) -> str:
        return "\n".join(s.text for s in self.statements)


def compile_prompt(lex: Optional[Lexicon] = None) -> str:
    """Token-minimal system prompt."""
    lex = lex or Lexicon.load()
    j = lambda s: " ".join(sorted(s))
    return (
        "NEWSPEAK-CNL. Map CONTEXT to claims. Output ONLY lines:\n"
        "NP [ADV] VERB NP [Sn]\n"
        f"No evidence: {lex.null_token} [Sn]\n"
        f"NP=[ADJ]{{0,{lex.max_adj}}} NOUN|@type:value. NOUN+s=plural.\n"
        "ADJ=[plus|doubleplus][un]MOD+ful. ADV=same+wise. VERB=[un]ROOT[ed]=past.\n"
        "1 claim/line, lowercase, no punctuation, no and/or/is/articles. "
        "value=lowercase_underscored copied from context. Sn=context id of evidence. "
        f"Never guess: unsupported => {lex.null_token}.\n"
        f"NOUN: {j(lex.nouns)}\nVERB: {j(lex.verbs)}\nMOD: {j(lex.modifiers)}\n"
        f"TYPE: {j(lex.entity_types)}"
    )


def format_context(context: Mapping[str, str]) -> str:
    return "\n".join(f"[{k}] {v}" for k, v in context.items())


def validate_output(
    text: str,
    lex: Optional[Lexicon] = None,
    context: Optional[Mapping[str, str]] = None,
) -> Result:
    """Grammar/lexicon check; with `context`, also check source ids + entity grounding."""
    lex = lex or Lexicon.load()
    stmts, issues = validate_text(text, lex)
    if context is not None:
        low = {k: v.lower() for k, v in context.items()}
        for s in stmts:
            if s.source not in low:
                issues.append(Issue("E_SRC", f"unknown source {s.source}", s.source, s.line))
            elif not s.null:
                for _, val in s.entities:
                    if val.replace("_", " ") not in low[s.source]:
                        issues.append(Issue("E_UNGROUND", f"'{val}' not in {s.source}; use unfact", val, s.line))
    return Result(ok=not issues, statements=[] if issues else stmts, issues=issues)


def self_correct(
    generate: Callable[[str, str], str],
    context: Mapping[str, str],
    query: str = "",
    lex: Optional[Lexicon] = None,
    max_rounds: int = 3,
) -> Result:
    """Loop: generate(system, user) -> text; validate; feed back errors. Returns last Result."""
    lex = lex or Lexicon.load()
    system = compile_prompt(lex)
    user = f"CONTEXT\n{format_context(context)}\nTASK {query}".strip()
    res = Result(False, issues=[Issue("E_ORDER", "no attempt")])
    for _ in range(max_rounds):
        out = generate(system, user)
        res = validate_output(out, lex, context)
        if res.ok:
            return res
        user += f"\nPREV:\n{out}\n{res.feedback()}"
    return res
