"""
Pluggable tokenizer interface supporting:
  1. OpenAI tiktoken (if installed locally)
  2. HuggingFace tokenizers (if installed locally)
  3. Zero-dependency deterministic fallback tokenizer (always offline)
"""
from __future__ import annotations

import re
from abc import ABC, abstractmethod
from typing import List


class BaseTokenizer(ABC):
    name: str

    @abstractmethod
    def encode(self, text: str) -> List[int]:
        """Encode text into a list of integer token IDs."""

    @abstractmethod
    def decode(self, token_ids: List[int]) -> str:
        """Decode integer token IDs back into text."""

    def count(self, text: str) -> int:
        return len(self.encode(text))


class FallbackRegexTokenizer(BaseTokenizer):
    """
    Zero-dependency offline lossless tokenizer.
    Splits text into words, numbers, punctuation, and whitespace chunks so
    decode(encode(text)) == text with 100% fidelity.
    """

    _PATTERN = re.compile(r"\r\n|\n|\s+|[A-Za-z]+|\d+|[^\sA-Za-z\d]")

    def __init__(self) -> None:
        self.name = "fallback-regex-v1"
        self._id_to_tok: List[str] = []
        self._tok_to_id: dict[str, int] = {}

    def _intern(self, tok: str) -> int:
        tid = self._tok_to_id.get(tok)
        if tid is None:
            tid = len(self._id_to_tok)
            self._tok_to_id[tok] = tid
            self._id_to_tok.append(tok)
        return tid

    def encode(self, text: str) -> List[int]:
        return [self._intern(m.group(0)) for m in self._PATTERN.finditer(text)]

    def decode(self, token_ids: List[int]) -> str:
        return "".join(self._id_to_tok[tid] for tid in token_ids)


class TiktokenAdapter(BaseTokenizer):
    def __init__(self, encoding_name: str = "cl100k_base") -> None:
        import tiktoken  # type: ignore

        self._enc = tiktoken.get_encoding(encoding_name)
        self.name = f"tiktoken:{encoding_name}"

    def encode(self, text: str) -> List[int]:
        return self._enc.encode(text)

    def decode(self, token_ids: List[int]) -> str:
        return self._enc.decode(token_ids)


class HFTokenizerAdapter(BaseTokenizer):
    def __init__(self, path_or_name: str) -> None:
        from tokenizers import Tokenizer  # type: ignore

        self._tok = Tokenizer.from_file(path_or_name)
        self.name = f"hf:{path_or_name}"

    def encode(self, text: str) -> List[int]:
        return self._tok.encode(text).ids

    def decode(self, token_ids: List[int]) -> str:
        return self._tok.decode(token_ids)


def get_tokenizer(backend: str = "auto", model_or_file: str = "cl100k_base") -> BaseTokenizer:
    """
    Create a tokenizer backend.
      - 'auto': try tiktoken, else fallback-regex-v1
      - 'tiktoken': force tiktoken
      - 'hf': force HuggingFace tokenizer from local JSON file
      - 'fallback': force zero-dependency fallback tokenizer
    """
    if backend == "fallback":
        return FallbackRegexTokenizer()
    if backend == "tiktoken":
        return TiktokenAdapter(model_or_file)
    if backend == "hf":
        return HFTokenizerAdapter(model_or_file)
    if backend == "auto":
        try:
            return TiktokenAdapter(model_or_file)
        except Exception:
            return FallbackRegexTokenizer()
    raise ValueError(f"Unknown tokenizer backend: {backend}")
