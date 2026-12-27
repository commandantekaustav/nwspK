#!/usr/bin/env python3
"""
CLI for the offline Newspeak lossless LLM-native shorthand codec.
Commands:
  encode      Compress a file or stdin and optionally print metrics
  decode      Restore original text losslessly
  train       Train a static phrase codebook JSON from a local corpus
  legend      Print the compact decoder legend for an LLM system prompt
  benchmark   Run round-trip losslessness and ratio check on a file
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .codec import NewspeakCodec
from .codebook import Codebook
from .tokenizer import get_tokenizer


def _read_input(path: str | None) -> str:
    if path and path != "-":
        return Path(path).read_text(encoding="utf-8")
    return sys.stdin.read()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Offline Newspeak lossless shorthand codec")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_enc = sub.add_parser("encode", help="Encode text to LLM-native shorthand")
    p_enc.add_argument("input", nargs="?", default="-", help="Input file path or '-' for stdin")
    p_enc.add_argument("-o", "--output", help="Optional output file path")
    p_enc.add_argument("--codebook", help="Path to custom static codebook JSON")
    p_enc.add_argument("--no-delta", action="store_true", help="Disable inline delta macros")
    p_enc.add_argument("--no-newspeak", action="store_true", help="Disable Newspeak morphological rules")
    p_enc.add_argument("--stats", action="store_true", help="Print compression metrics to stderr")
    p_enc.add_argument("--tokenizer", default="auto", choices=["auto", "tiktoken", "hf", "fallback"])

    p_dec = sub.add_parser("decode", help="Decode shorthand back to exact original text")
    p_dec.add_argument("input", nargs="?", default="-", help="Input file path or '-' for stdin")
    p_dec.add_argument("-o", "--output", help="Optional output file path")
    p_dec.add_argument("--codebook", help="Path to custom static codebook JSON")
    p_dec.add_argument("--no-newspeak", action="store_true", help="Disable Newspeak morphological rules")

    p_train = sub.add_parser("train", help="Train a static phrase codebook from local text files")
    p_train.add_argument("files", nargs="+", help="Training corpus files")
    p_train.add_argument("-o", "--output", required=True, help="Output codebook JSON path")
    p_train.add_argument("--max-entries", type=int, default=128)
    p_train.add_argument("--min-count", type=int, default=2)

    p_leg = sub.add_parser("legend", help="Print LLM system prompt shorthand key")
    p_leg.add_argument("--codebook", help="Path to custom static codebook JSON")

    p_bench = sub.add_parser("benchmark", help="Verify 100% losslessness and measure ratios")
    p_bench.add_argument("input", help="File to benchmark")
    p_bench.add_argument("--codebook", help="Path to custom static codebook JSON")
    p_bench.add_argument("--tokenizer", default="auto", choices=["auto", "tiktoken", "hf", "fallback"])

    args = parser.parse_args(argv)

    if args.cmd == "encode":
        cb = Codebook.load(args.codebook) if args.codebook else Codebook.default()
        tok = get_tokenizer(args.tokenizer)
        codec = NewspeakCodec(
            codebook=cb,
            tokenizer=tok,
            enable_delta_macros=not args.no_delta,
            enable_newspeak_rules=not args.no_newspeak,
        )
        text = _read_input(args.input)
        encoded, report = codec.encode_with_report(text)
        if args.output:
            Path(args.output).write_text(encoded, encoding="utf-8")
        else:
            sys.stdout.write(encoded)
        if args.stats:
            sys.stderr.write(
                f"[{report.tokenizer_name}] bytes: {report.original_bytes} -> {report.compressed_bytes} "
                f"({report.byte_savings_pct:.1f}% saved, {report.byte_ratio:.2f}x) | "
                f"tokens: {report.original_tokens} -> {report.compressed_tokens} "
                f"({report.token_savings_pct:.1f}% saved, {report.token_ratio:.2f}x) | "
                f"lossless_text={report.exact_text_match} lossless_tokens={report.exact_token_match} "
                f"delta_macros={report.delta_macros_added} time={report.elapsed_ms:.2f}ms\n"
            )
        return 0 if (report.exact_text_match and report.exact_token_match) else 1

    if args.cmd == "decode":
        cb = Codebook.load(args.codebook) if args.codebook else Codebook.default()
        codec = NewspeakCodec(codebook=cb, enable_newspeak_rules=not args.no_newspeak)
        decoded = codec.decode(_read_input(args.input))
        if args.output:
            Path(args.output).write_text(decoded, encoding="utf-8")
        else:
            sys.stdout.write(decoded)
        return 0

    if args.cmd == "train":
        texts = [Path(f).read_text(encoding="utf-8") for f in args.files]
        cb = Codebook.train(texts, max_entries=args.max_entries, min_count=args.min_count)
        cb.save(args.output)
        print(f"Trained codebook with {len(cb.entries)} entries -> {args.output}")
        return 0

    if args.cmd == "legend":
        cb = Codebook.load(args.codebook) if args.codebook else Codebook.default()
        print(cb.to_system_prompt())
        return 0

    if args.cmd == "benchmark":
        cb = Codebook.load(args.codebook) if args.codebook else Codebook.default()
        tok = get_tokenizer(args.tokenizer)
        codec = NewspeakCodec(codebook=cb, tokenizer=tok)
        text = _read_input(args.input)
        _, r = codec.encode_with_report(text)
        print(f"Tokenizer:        {r.tokenizer_name}")
        print(f"Bytes:            {r.original_bytes} -> {r.compressed_bytes} ({r.byte_savings_pct:.1f}% saved, {r.byte_ratio:.2f}x)")
        print(f"Tokens:           {r.original_tokens} -> {r.compressed_tokens} ({r.token_savings_pct:.1f}% saved, {r.token_ratio:.2f}x)")
        print(f"Delta Macros:     {r.delta_macros_added}")
        print(f"Exact Text Match: {r.exact_text_match}")
        print(f"Exact Tok Match:  {r.exact_token_match}")
        print(f"Round-trip Time:  {r.elapsed_ms:.2f} ms")
        return 0 if (r.exact_text_match and r.exact_token_match) else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
