"""CLI: python -m newspeak_guard check [FILE|-] [--context ctx.json] | prompt"""
from __future__ import annotations

import argparse
import json
import sys

from .canonicalizer import compile_prompt, validate_output


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="newspeak_guard", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="validate CNL text; exit 1 + feedback on error")
    c.add_argument("file", nargs="?", default="-")
    c.add_argument("--context", help='JSON {"S1": "text", ...} to check sources/grounding')
    sub.add_parser("prompt", help="print the system prompt")
    a = ap.parse_args(argv)
    if a.cmd == "prompt":
        print(compile_prompt())
        return 0
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    ctx = json.load(open(a.context, encoding="utf-8")) if a.context else None
    res = validate_output(text, context=ctx)
    print(res.canonical if res.ok else res.feedback())
    return 0 if res.ok else 1


if __name__ == "__main__":
    sys.exit(main())
