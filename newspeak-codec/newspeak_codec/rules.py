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

ESCAPE_PAIRS_ASCII: List[Tuple[str, str]] = [
    ("\\", "\\\\"),
    ("@", "\\A"),
    ("!", "\\N"),
    ("[", "\\L"),
    ("]", "\\R"),
    ("+", "\\P"),
    ("~", "\\T"),
]

_UNESCAPE_MAP = {esc: raw for raw, esc in ESCAPE_PAIRS}
_UNESCAPE_RE = re.compile(r"\\([\\SNLRPT])")

_UNESCAPE_MAP_ASCII = {esc: raw for raw, esc in ESCAPE_PAIRS_ASCII}
_UNESCAPE_RE_ASCII = re.compile(r"\\([\\ANLRPT])")


def _check_sigil_mode(sigil_mode: str) -> str:
    if sigil_mode not in ("unicode", "ascii"):
        raise ValueError(f"Unknown sigil_mode: {sigil_mode!r} (expected 'unicode' or 'ascii')")
    return sigil_mode


def escape_markers(text: str, sigil_mode: str = "unicode") -> str:
    pairs = ESCAPE_PAIRS if _check_sigil_mode(sigil_mode) == "unicode" else ESCAPE_PAIRS_ASCII
    for raw, esc in pairs:
        text = text.replace(raw, esc)
    return text


def unescape_markers(text: str, sigil_mode: str = "unicode") -> str:
    mode = _check_sigil_mode(sigil_mode)
    umap = _UNESCAPE_MAP if mode == "unicode" else _UNESCAPE_MAP_ASCII
    ure = _UNESCAPE_RE if mode == "unicode" else _UNESCAPE_RE_ASCII

    def _repl(m: re.Match[str]) -> str:
        return umap[m.group(0)]

    return ure.sub(_repl, text)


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

_NEWSPEAK_PHRASE_RULES_ASCII: List[Tuple[re.Pattern[str], str, re.Pattern[str], str]] = [
    (re.compile(r"\bextremely "), "++", re.compile(r"\+\+"), "extremely "),
    (re.compile(r"\bvery (?!very |\+\+)"), "+", re.compile(r"\+"), "very "),
    (re.compile(r"\bnot "), "!", re.compile(r"!"), "not "),
    (re.compile(r"ful\b"), "~f", re.compile(r"~f"), "ful"),
    (re.compile(r"wise\b"), "~w", re.compile(r"~w"), "wise"),
]


def apply_newspeak_encode(text: str, sigil_mode: str = "unicode") -> str:
    rules = _NEWSPEAK_PHRASE_RULES if _check_sigil_mode(sigil_mode) == "unicode" else _NEWSPEAK_PHRASE_RULES_ASCII
    for pat, repl, _, _ in rules:
        text = pat.sub(repl, text)
    return text


def apply_newspeak_decode(text: str, sigil_mode: str = "unicode") -> str:
    # Decode in reverse order so longer markers (++ before +) match first
    rules = _NEWSPEAK_PHRASE_RULES if _check_sigil_mode(sigil_mode) == "unicode" else _NEWSPEAK_PHRASE_RULES_ASCII
    for _, _, rev_pat, orig in rules:
        text = rev_pat.sub(orig, text)
    return text
