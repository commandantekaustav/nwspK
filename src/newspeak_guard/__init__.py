"""Deterministic Newspeak-inspired CNL guard against LLM hallucination."""
from .canonicalizer import Result, compile_prompt, format_context, self_correct, validate_output
from .grammar import Issue, Lexicon, Statement, parse_line, validate_text

__all__ = [
    "Issue", "Lexicon", "Result", "Statement", "compile_prompt", "format_context",
    "parse_line", "self_correct", "validate_output", "validate_text",
]
__version__ = "0.1.0"
