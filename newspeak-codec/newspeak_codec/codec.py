"""
Core hybrid reversible codec:
  1. Escape reserved marker characters so raw text can never collide with syntax.
  2. Replace pre-shared static codebook phrases with compact §<b62> markers.
  3. Optionally discover repeated phrases inside the current document and emit
     compact inline delta macros: ⟦<id>=<phrase>⟧ (e.g., ⟦d0=Ministry of Truth⟧).
  4. Apply reversible Newspeak morphological shorthand (¬, +, ++, ~f, ~w).

Decoding reverses steps 4 -> 3 -> 2 -> 1 exactly, restoring 100% of original
characters and token IDs.
"""
from __future__ import annotations

import re
import time
from collections import Counter
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .codebook import Codebook, _int_to_b62
from .rules import (
    apply_newspeak_decode,
    apply_newspeak_encode,
    escape_markers,
    unescape_markers,
)
from .tokenizer import BaseTokenizer, get_tokenizer

_SIGIL_PROFILES = {
    "unicode": {
        "prefix": "§",
        "open": "⟦",
        "close": "⟧",
        "header_re": re.compile(r"⟦([^=⟦⟧]+)=([^⟦⟧]*)⟧"),
        "delta_re": re.compile(r"§(d[0-9a-zA-Z]+)"),
        "static_re": re.compile(r"§([0-9a-zA-Z]+)"),
    },
    "ascii": {
        "prefix": "@",
        "open": "[",
        "close": "]",
        "header_re": re.compile(r"\[([^=\[\]]+)=([^\[\]]*)\]"),
        "delta_re": re.compile(r"@(d[0-9a-zA-Z]+)"),
        "static_re": re.compile(r"@([0-9a-zA-Z]+)"),
    },
}


@dataclass
class CompressionReport:
    original_bytes: int
    compressed_bytes: int
    byte_ratio: float
    byte_savings_pct: float
    original_tokens: int
    compressed_tokens: int
    token_ratio: float
    token_savings_pct: float
    exact_token_match: bool
    exact_text_match: bool
    elapsed_ms: float
    tokenizer_name: str
    delta_macros_added: int


class NewspeakCodec:
    """Offline, 100% token-level lossless, LLM-native shorthand codec."""

    def __init__(
        self,
        codebook: Optional[Codebook] = None,
        tokenizer: Optional[BaseTokenizer] = None,
        enable_delta_macros: bool = True,
        enable_newspeak_rules: bool = True,
        delta_min_count: int = 2,
        delta_max_macros: int = 32,
        sigil_mode: str = "unicode",
    ) -> None:
        if sigil_mode not in _SIGIL_PROFILES:
            raise ValueError(f"Unknown sigil_mode: {sigil_mode!r} (expected 'unicode' or 'ascii')")
        self.sigil_mode = sigil_mode
        prof = _SIGIL_PROFILES[sigil_mode]
        self._prefix: str = prof["prefix"]
        self._open: str = prof["open"]
        self._close: str = prof["close"]
        self._header_re: re.Pattern[str] = prof["header_re"]
        self._delta_re: re.Pattern[str] = prof["delta_re"]
        self._static_re: re.Pattern[str] = prof["static_re"]
        self.codebook = codebook if codebook is not None else Codebook.default(prefix=self._prefix)
        self.tokenizer = tokenizer if tokenizer is not None else get_tokenizer("auto")
        self.enable_delta_macros = enable_delta_macros
        self.enable_newspeak_rules = enable_newspeak_rules
        self.delta_min_count = delta_min_count
        self.delta_max_macros = delta_max_macros

    def _discover_delta_macros(self, text: str) -> List[Tuple[str, str]]:
        """Find repeated multi-word phrases inside `text` that yield net savings."""
        word_re = re.compile(r"[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*")
        words = [m.group(0) for m in word_re.finditer(text)]
        counts: Counter[str] = Counter()
        n = len(words)
        for k in range(2, min(6, n) + 1):
            for i in range(0, n - k + 1):
                phrase = " ".join(words[i : i + k])
                if len(phrase) >= 8 and phrase in text:
                    counts[phrase] += 1

        candidates: List[Tuple[int, str]] = []
        for phrase, cnt in counts.items():
            if cnt < self.delta_min_count:
                continue
            # Cost of header <open>d0=phrase<close> + cnt * len(<prefix>d0) vs cnt * len(phrase)
            overhead = len(phrase) + 6
            savings = cnt * (len(phrase) - 3) - overhead
            if savings > 0:
                candidates.append((savings, phrase))

        candidates.sort(key=lambda x: (-x[0], -len(x[1]), x[1]))
        macros: List[Tuple[str, str]] = []
        for _, phrase in candidates:
            if len(macros) >= self.delta_max_macros:
                break
            if any(phrase in existing or existing in phrase for _, existing in macros):
                continue
            mid = f"d{_int_to_b62(len(macros))}"
            macros.append((mid, phrase))
        return macros

    def encode(self, text: str) -> str:
        # Step 1: Escape reserved syntax characters
        body = escape_markers(text, sigil_mode=self.sigil_mode)

        # Step 2: Static codebook substitution (longest phrases first)
        # Note: use a word/boundary-safe plain replace on exact literal strings
        # after escaping so decoding with marker regex is unambiguous.
        for phrase, code in self.codebook.sorted_phrases():
            if phrase in body:
                # Ensure code isn't followed by alphanumeric without separation issues:
                # We only replace if code cannot merge with following alnum char.
                body = self._safe_replace(body, phrase, code)

        # Step 3: Optional inline delta macros for document-local repeats
        header = ""
        if self.enable_delta_macros:
            macros = self._discover_delta_macros(body)
            if macros:
                header_parts = []
                for mid, phrase in macros:
                    code = f"{self._prefix}{mid}"
                    replaced = self._safe_replace(body, phrase, code)
                    if replaced != body:
                        body = replaced
                        header_parts.append(f"{self._open}{mid}={phrase}{self._close}")
                if header_parts:
                    header = "".join(header_parts)

        # Step 4: Reversible Newspeak morphological shorthand
        if self.enable_newspeak_rules:
            body = apply_newspeak_encode(body, sigil_mode=self.sigil_mode)

        return header + body

    @staticmethod
    def _safe_replace(text: str, phrase: str, code: str) -> str:
        # Avoid replacing when immediately followed by [0-9A-Za-z], which would
        # make §0 + "a" parse ambiguously as §0a.
        pat = re.compile(re.escape(phrase) + r"(?![0-9A-Za-z])")
        return pat.sub(code, text)

    def decode(self, encoded: str) -> str:
        # Extract inline delta macro header (if any) from the start
        delta_map: Dict[str, str] = {}
        idx = 0
        while True:
            m = self._header_re.match(encoded, idx)
            if not m:
                break
            delta_map[m.group(1)] = m.group(2)
            idx = m.end()
        body = encoded[idx:]

        # Step 4 inverse: Newspeak morphological rules
        if self.enable_newspeak_rules:
            body = apply_newspeak_decode(body, sigil_mode=self.sigil_mode)

        # Step 3 inverse: Delta macros (always start with 'd')
        if delta_map:
            def _repl_delta(m: re.Match[str]) -> str:
                key = m.group(1)
                return delta_map.get(key, m.group(0))

            body = self._delta_re.sub(_repl_delta, body)

        # Step 2 inverse: Static codebook markers
        if self.codebook.entries:
            def _repl_static(m: re.Match[str]) -> str:
                full = m.group(0)
                return self.codebook.entries.get(full, full)

            body = self._static_re.sub(_repl_static, body)

        # Step 1 inverse: Unescape reserved markers
        return unescape_markers(body, sigil_mode=self.sigil_mode)

    def encode_with_report(self, text: str) -> Tuple[str, CompressionReport]:
        t0 = time.perf_counter()
        encoded = self.encode(text)
        decoded = self.decode(encoded)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        orig_bytes = len(text.encode("utf-8"))
        comp_bytes = len(encoded.encode("utf-8"))
        orig_ids = self.tokenizer.encode(text)
        comp_ids = self.tokenizer.encode(encoded)
        dec_ids = self.tokenizer.encode(decoded)

        delta_count = len(self._header_re.findall(encoded))
        b_ratio = (orig_bytes / comp_bytes) if comp_bytes else 1.0
        t_ratio = (len(orig_ids) / len(comp_ids)) if comp_ids else 1.0

        report = CompressionReport(
            original_bytes=orig_bytes,
            compressed_bytes=comp_bytes,
            byte_ratio=b_ratio,
            byte_savings_pct=(1.0 - comp_bytes / orig_bytes) * 100.0 if orig_bytes else 0.0,
            original_tokens=len(orig_ids),
            compressed_tokens=len(comp_ids),
            token_ratio=t_ratio,
            token_savings_pct=(1.0 - len(comp_ids) / len(orig_ids)) * 100.0 if orig_ids else 0.0,
            exact_token_match=(orig_ids == dec_ids),
            exact_text_match=(text == decoded),
            elapsed_ms=elapsed_ms,
            tokenizer_name=self.tokenizer.name,
            delta_macros_added=delta_count,
        )
        return encoded, report
