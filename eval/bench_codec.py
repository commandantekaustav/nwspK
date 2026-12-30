"""Benchmark newspeak-codec across multi-domain corpus, sigil modes, and tokenizers.

Usage:
  python eval/bench_codec.py
  python eval/bench_codec.py --json eval/results_codec_bench_120.json
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "newspeak-codec"))

from newspeak_codec import Codebook, NewspeakCodec
from newspeak_codec.tokenizer import TiktokenAdapter, get_tokenizer

CORPUS_PATH = Path(__file__).with_name("codec_corpus.jsonl")

SIGIL_PAIRS = [
    ("static_prefix", "§", "@"),
    ("delta_open", "⟦", "["),
    ("delta_close", "⟧", "]"),
    ("negation", "¬", "!"),
    ("plus", "+", "+"),
    ("doubleplus", "++", "++"),
    ("suffix_ful", "~f", "~f"),
    ("suffix_wise", "~w", "~w"),
]


def _stats(vals: List[float]) -> dict:
    if not vals:
        return {"mean": 0.0, "std": 0.0, "min": 0.0, "max": 0.0}
    return {
        "mean": round(statistics.mean(vals), 2),
        "std": round(statistics.pstdev(vals), 2),
        "min": round(min(vals), 2),
        "max": round(max(vals), 2),
    }


def _load_corpus() -> List[dict]:
    if not CORPUS_PATH.exists():
        raise SystemExit(f"Missing corpus {CORPUS_PATH}; run: python eval/make_codec_corpus.py")
    return [json.loads(l) for l in CORPUS_PATH.read_text(encoding="utf-8").splitlines() if l.strip()]


def _sigil_breakdown(tok_names: List[str]) -> dict:
    out = {}
    for tname in tok_names:
        tok = TiktokenAdapter(tname)
        rows = []
        for label, u_sym, a_sym in SIGIL_PAIRS:
            u_ids = tok.encode(u_sym)
            a_ids = tok.encode(a_sym)
            u_ctx = tok.encode(f" {u_sym}0") if label == "static_prefix" else tok.encode(f" {u_sym}")
            a_ctx = tok.encode(f" {a_sym}0") if label == "static_prefix" else tok.encode(f" {a_sym}")
            rows.append({
                "role": label,
                "unicode": u_sym,
                "unicode_bytes": len(u_sym.encode("utf-8")),
                "unicode_tokens": len(u_ids),
                "unicode_ctx_tokens": len(u_ctx),
                "ascii": a_sym,
                "ascii_bytes": len(a_sym.encode("utf-8")),
                "ascii_tokens": len(a_ids),
                "ascii_ctx_tokens": len(a_ctx),
            })
        out[f"tiktoken:{tname}"] = rows
    return out


def _eval_config(cases: List[dict], codec: NewspeakCodec) -> dict:
    all_b, all_t = [], []
    by_dom_b: Dict[str, List[float]] = defaultdict(list)
    by_dom_t: Dict[str, List[float]] = defaultdict(list)
    tot_ob = tot_cb = tot_ot = tot_ct = 0
    ok_text = ok_tok = 0
    tot_macros = 0
    for c in cases:
        _, r = codec.encode_with_report(c["text"])
        all_b.append(r.byte_savings_pct)
        all_t.append(r.token_savings_pct)
        by_dom_b[c["domain"]].append(r.byte_savings_pct)
        by_dom_t[c["domain"]].append(r.token_savings_pct)
        tot_ob += r.original_bytes
        tot_cb += r.compressed_bytes
        tot_ot += r.original_tokens
        tot_ct += r.compressed_tokens
        tot_macros += r.delta_macros_added
        ok_text += int(r.exact_text_match)
        ok_tok += int(r.exact_token_match)

    domains = {}
    for dom in sorted(by_dom_b):
        domains[dom] = {
            "count": len(by_dom_b[dom]),
            "byte_savings_pct": _stats(by_dom_b[dom]),
            "token_savings_pct": _stats(by_dom_t[dom]),
        }
    return {
        "n_cases": len(cases),
        "orig_bytes": tot_ob,
        "comp_bytes": tot_cb,
        "overall_byte_savings_pct": round((1.0 - tot_cb / tot_ob) * 100.0, 2) if tot_ob else 0.0,
        "byte_savings_stats": _stats(all_b),
        "orig_tokens": tot_ot,
        "comp_tokens": tot_ct,
        "overall_token_savings_pct": round((1.0 - tot_ct / tot_ot) * 100.0, 2) if tot_ot else 0.0,
        "token_savings_stats": _stats(all_t),
        "delta_macros_total": tot_macros,
        "exact_text_pass": ok_text,
        "exact_token_pass": ok_tok,
        "by_domain": domains,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--encodings", nargs="+", default=["cl100k_base", "o200k_base"])
    ap.add_argument("--json", default=str(ROOT / "eval" / "results_codec_bench_120.json"))
    a = ap.parse_args(argv)

    cases = _load_corpus()
    texts = [c["text"] for c in cases]

    results = {
        "n_cases": len(cases),
        "domains": sorted({c["domain"] for c in cases}),
        "sigil_breakdown": _sigil_breakdown(a.encodings),
        "runs": {},
    }

    for enc_name in a.encodings:
        tok = TiktokenAdapter(enc_name)
        enc_key = tok.name
        results["runs"][enc_key] = {}
        for mode in ("unicode", "ascii"):
            prefix = "§" if mode == "unicode" else "@"
            cb_default = Codebook.default(prefix=prefix)
            cb_trained = Codebook.train(texts, max_entries=32, min_count=3, prefix=prefix)
            results["runs"][enc_key][mode] = {
                "default_codebook": _eval_config(cases, NewspeakCodec(codebook=cb_default, tokenizer=tok, sigil_mode=mode)),
                "trained_codebook": _eval_config(cases, NewspeakCodec(codebook=cb_trained, tokenizer=tok, sigil_mode=mode)),
            }

    out_path = Path(a.json)
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({len(cases)} cases)")
    for enc_key, modes in results["runs"].items():
        print(f"\n=== {enc_key} ===")
        print(f"{'mode':8} {'codebook':18} {'byte% (agg)':>12} {'b_mean±std (min)':>20} {'tok% (agg)':>11} {'t_mean±std (min)':>20} {'pass':>8}")
        for mode, cbs in modes.items():
            for cb_label, m in cbs.items():
                bs, ts = m["byte_savings_stats"], m["token_savings_stats"]
                print(
                    f"{mode:8} {cb_label:18} {m['overall_byte_savings_pct']:>11.2f}% "
                    f"{bs['mean']:>5.1f}±{bs['std']:<4.1f} ({bs['min']:>5.1f}) "
                    f"{m['overall_token_savings_pct']:>10.2f}% "
                    f"{ts['mean']:>5.1f}±{ts['std']:<4.1f} ({ts['min']:>5.1f}) "
                    f"{m['exact_text_pass']}/{m['n_cases']}"
                )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
