r"""
Reversible Newspeak-inspired morphological shorthand rules.
All rules are strictly bijective (100% lossless round-trip) when applied after
escape-protection of reserved marker characters.

Reserved markers (escaped first if present in raw input):
  \   -> \\
  §   -> \S
  ¬   -> \N
  ⟦   -> \L
  ⟧   -> \R
  +   -> \P
  ~   -> \T
"""
from __future__ import annotations

import re
from typing import List, Tuple

ESCAPE_PAIRS: List[Tuple[str, str]] = [
    ("\\", "\\\\"),
    ("§", "\\S"),
    ("¬", "\\N"),
    ("⟦", "\\L"),
    ("⟧", "\\R"),
    ("+", "\\P"),
    ("~", "\\T"),
]

_UNESCAPE_MAP = {esc: raw for raw, esc in ESCAPE_PAIRS}
_UNESCAPE_RE = re.compile(r"\\([\\SNLRPT])")


def escape_markers(text: str) -> str:
    for raw, esc in ESCAPE_PAIRS:
        text = text.replace(raw, esc)
    return text


def unescape_markers(text: str) -> str:
    def _repl(m: re.Match[str]) -> str:
        return _UNESCAPE_MAP[m.group(0)]

    return _UNESCAPE_RE.sub(_repl, text)


# Ordered longest/most-specific first for unambiguous reversible encoding.
# Each rule maps (regex_pattern, shorthand_replacement, reverse_literal_pattern, original_string)
_NEWSPEAK_PHRASE_RULES: List[Tuple[re.Pattern[str], str, re.Pattern[str], str]] = [
    # Doubleplus / plus intensifiers (Orwell Appendix: plus-, doubleplus-)
    (re.compile(r"\bextremely "), "++", re.compile(r"\+\+"), "extremely "),
    # `very ` stays literal before another `very `/`++`, else "very very " -> "++" would decode as "extremely ".
    (re.compile(r"\bvery (?!very |\+\+)"), "+", re.compile(r"\+"), "very "),
    # Universal negation (Orwell Appendix: un-)
    (re.compile(r"\bnot "), "¬", re.compile(r"¬"), "not "),
    # Productive suffixes (Orwell Appendix: -ful, -wise)
    (re.compile(r"ful\b"), "~f", re.compile(r"~f"), "ful"),
    (re.compile(r"wise\b"), "~w", re.compile(r"~w"), "wise"),
]


def apply_newspeak_encode(text: str) -> str:
    for pat, repl, _, _ in _NEWSPEAK_PHRASE_RULES:
        text = pat.sub(repl, text)
    return text


def apply_newspeak_decode(text: str) -> str:
    # Decode in reverse order so longer markers (++ before +) match first
    for _, _, rev_pat, orig in _NEWSPEAK_PHRASE_RULES:
        text = rev_pat.sub(orig, text)
    return text
