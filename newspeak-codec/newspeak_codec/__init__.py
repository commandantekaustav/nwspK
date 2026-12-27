"""
newspeak_codec — Offline, 100% token-level lossless, LLM-native text shorthand codec
inspired by George Orwell's Newspeak (1984) plus a trainable offline phrase codebook.
"""

from .codec import CompressionReport, NewspeakCodec
from .codebook import Codebook
from .tokenizer import BaseTokenizer, get_tokenizer

__all__ = [
    "BaseTokenizer",
    "Codebook",
    "CompressionReport",
    "NewspeakCodec",
    "get_tokenizer",
]
__version__ = "0.1.0"
