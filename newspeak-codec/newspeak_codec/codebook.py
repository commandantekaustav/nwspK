"""
Trainable offline phrase/template codebook for LLM-native shorthand substitution.
Maps frequent multi-word phrases and boilerplate to short, unambiguous Unicode markers
(e.g., §0, §1, ...) shared between encoder and downstream LLM system prompt.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


DEFAULT_STATIC_PHRASES: List[str] = [
    "in order to",
    "as a result of",
    "on the other hand",
    "for example",
    "in addition to",
    "due to the fact that",
    "it is important to note that",
    "with respect to",
    "according to the",
    "there is no",
    "do not",
    "does not",
    "cannot be",
    "should be",
    "would be",
    "will be",
]

_BASE62 = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _int_to_b62(n: int) -> str:
    if n == 0:
        return "0"
    chars = []
    while n > 0:
        n, r = divmod(n, 62)
        chars.append(_BASE62[r])
    return "".join(reversed(chars))


@dataclass
class Codebook:
    """Bijective mapping between short macro IDs and exact phrase strings."""

    prefix: str = "§"
    entries: Dict[str, str] = field(default_factory=dict)  # code -> phrase

    def __post_init__(self) -> None:
        self._phrase_to_code: Dict[str, str] = {v: k for k, v in self.entries.items()}

    def rebuild_index(self) -> None:
        self._phrase_to_code = {v: k for k, v in self.entries.items()}

    @classmethod
    def default(cls, prefix: str = "§") -> "Codebook":
        cb = cls(prefix=prefix)
        for i, phrase in enumerate(DEFAULT_STATIC_PHRASES):
            cb.entries[f"{cb.prefix}{_int_to_b62(i)}"] = phrase
        cb.rebuild_index()
        return cb

    @classmethod
    def train(
        cls,
        texts: Iterable[str],
        max_entries: int = 128,
        min_count: int = 2,
        min_words: int = 2,
        max_words: int = 6,
        prefix: str = "§",
    ) -> "Codebook":
        """
        Train a phrase codebook from a local corpus using net byte savings heuristic:
          savings = (len(phrase) - len(code)) * count
        """
        counts: Counter[str] = Counter()
        word_re = re.compile(r"\S+")
        for text in texts:
            words = word_re.findall(text)
            n = len(words)
            for k in range(min_words, min(max_words, n) + 1):
                for i in range(0, n - k + 1):
                    phrase = " ".join(words[i : i + k])
                    if len(phrase) >= 6:
                        counts[phrase] += 1

        candidates: List[Tuple[int, str]] = []
        for phrase, cnt in counts.items():
            if cnt < min_count:
                continue
            est_savings = (len(phrase) - 3) * cnt
            if est_savings > 0:
                candidates.append((est_savings, phrase))

        candidates.sort(key=lambda x: (-x[0], -len(x[1]), x[1]))
        entries: Dict[str, str] = {}
        selected: List[str] = []
        for _, phrase in candidates:
            if len(entries) >= max_entries:
                break
            # Skip exact duplicates or trivial prefix collisions
            if phrase in selected:
                continue
            code = f"{prefix}{_int_to_b62(len(entries))}"
            entries[code] = phrase
            selected.append(phrase)

        return cls(prefix=prefix, entries=entries)

    def sorted_phrases(self) -> List[Tuple[str, str]]:
        """Return (phrase, code) pairs ordered longest-first for greedy matching."""
        return sorted(((p, c) for c, p in self.entries.items()), key=lambda x: -len(x[0]))

    def save(self, path: str | Path) -> None:
        p = Path(path)
        p.write_text(
            json.dumps({"prefix": self.prefix, "entries": self.entries}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    @classmethod
    def load(cls, path: str | Path) -> "Codebook":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(prefix=data.get("prefix", "§"), entries=data.get("entries", {}))

    def to_system_prompt(self) -> str:
        """Render a compact decoder legend for a downstream LLM system prompt."""
        lines = [
            "NEWSPEAK-CODEC v0.1 SHORTHAND KEY:",
            "- Prefixes: ¬ = 'not ' / 'un-', + = 'very ', ++ = 'extremely '",
            "- Suffixes: ~f = '-ful', ~w = '-wise'",
            "- Inline delta macros: ⟦id=phrase⟧ defines §id for the rest of the message.",
            "- Static codebook:",
        ]
        for code, phrase in self.entries.items():
            lines.append(f"  {code} = {phrase}")
        return "\n".join(lines)
