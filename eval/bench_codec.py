"""Benchmark newspeak-codec with a real tokenizer (tiktoken cl100k_base by default).

Usage:
  python eval/bench_codec.py
  python eval/bench_codec.py --tokenizer fallback --json eval/results_codec_bench.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "newspeak-codec"))

from newspeak_codec import Codebook, NewspeakCodec, get_tokenizer

SAMPLES = {
    "prose": (
        "It is important to note that in order to achieve clarity, for example, "
        "there is no reason it cannot be done as a result of very careful and extremely "
        "thorough analysis. Do not forget that careful thoughtfulness should be preserved "
        "so that the system does not fail under pressure."
    ),
    "repetitive_system_prompt": (
        "According to the Records Department at the Ministry of Truth, every historical "
        "document at the Ministry of Truth must be verified. It is important to note that "
        "the Records Department at the Ministry of Truth will be very careful and extremely "
        "thorough. In order to ensure accuracy, do not alter anything unless directed by "
        "the Records Department at the Ministry of Truth."
    ),
    "eval_contexts": "\n".join(
        f"[{k}] {v}"
        for c in (json.loads(l) for l in (ROOT / "eval/cases.jsonl").read_text(encoding="utf-8").splitlines()[:20])
        for k, v in c["context"].items()
    ),
}


def bench(tokenizer_name: str) -> dict:
    tok = get_tokenizer(tokenizer_name)
    cb_default = Codebook.default()
    cb_trained = Codebook.train(list(SAMPLES.values()) * 3, max_entries=32, min_count=2)

    out = {"tokenizer": tok.name, "default_codebook": {}, "trained_codebook": {}}
    for label, cb in (("default_codebook", cb_default), ("trained_codebook", cb_trained)):
        codec = NewspeakCodec(codebook=cb, tokenizer=tok)
        for name, text in SAMPLES.items():
            _, r = codec.encode_with_report(text)
            out[label][name] = {
                "orig_bytes": r.original_bytes,
                "comp_bytes": r.compressed_bytes,
                "byte_savings_pct": round(r.byte_savings_pct, 2),
                "orig_tokens": r.original_tokens,
                "comp_tokens": r.compressed_tokens,
                "token_savings_pct": round(r.token_savings_pct, 2),
                "delta_macros": r.delta_macros_added,
                "lossless_text": r.exact_text_match,
                "lossless_tokens": r.exact_token_match,
            }
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tokenizer", default="tiktoken", choices=["auto", "tiktoken", "hf", "fallback"])
    ap.add_argument("--json", help="write JSON results here")
    a = ap.parse_args(argv)
    res = bench(a.tokenizer)
    print(f"tokenizer={res['tokenizer']}")
    for label in ("default_codebook", "trained_codebook"):
        print(f"\n[{label}]")
        print(f"{'sample':26} {'bytes':>14} {'byte%':>8} {'tokens':>14} {'tok%':>8} {'macros':>7} {'ok':>5}")
        for name, m in res[label].items():
            ok = m["lossless_text"] and m["lossless_tokens"]
            print(
                f"{name:26} {m['orig_bytes']:>6}->{m['comp_bytes']:<6} {m['byte_savings_pct']:>7.1f}% "
                f"{m['orig_tokens']:>6}->{m['comp_tokens']:<6} {m['token_savings_pct']:>7.1f}% "
                f"{m['delta_macros']:>7} {str(ok):>5}"
            )
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=2), encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
