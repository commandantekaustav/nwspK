"""Baseline compression (zlib level 6) and codec latency benchmark on eval/codec_corpus.jsonl.

Usage:
  python eval/bench_codec_baselines.py
  python eval/bench_codec_baselines.py --json eval/results_codec_baselines.json --runs 5
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
import zlib
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "newspeak-codec"))

from newspeak_codec import Codebook, NewspeakCodec  # noqa: E402
from newspeak_codec.tokenizer import get_tokenizer  # noqa: E402

CORPUS_PATH = Path(__file__).with_name("codec_corpus.jsonl")
DEFAULT_OUT = Path(__file__).with_name("results_codec_baselines.json")


def _stats(vals: List[float]) -> Dict[str, float]:
    if not vals:
        return {"mean": 0.0, "std": 0.0, "min": 0.0, "max": 0.0}
    return {
        "mean": round(statistics.mean(vals), 2),
        "std": round(statistics.pstdev(vals), 2),
        "min": round(min(vals), 2),
        "max": round(max(vals), 2),
    }


def _load_corpus(path: Path = CORPUS_PATH) -> List[Dict[str, Any]]:
    if not path.exists():
        raise SystemExit(f"Missing corpus {path}; run: python eval/make_codec_corpus.py")
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def bench_zlib(cases: List[Dict[str, Any]], level: int = 6) -> Dict[str, Any]:
    """Measure zlib (default level=6) byte savings across all cases and per domain."""
    all_b: List[float] = []
    by_dom_b: Dict[str, List[float]] = defaultdict(list)
    tot_ob = tot_cb = 0
    lossless_pass = 0

    for c in cases:
        raw = c["text"].encode("utf-8")
        comp = zlib.compress(raw, level=level)
        dec = zlib.decompress(comp)
        if dec == raw:
            lossless_pass += 1
        ob = len(raw)
        cb = len(comp)
        sav = (1.0 - cb / ob) * 100.0 if ob else 0.0
        all_b.append(sav)
        by_dom_b[c["domain"]].append(sav)
        tot_ob += ob
        tot_cb += cb

    by_domain = {
        dom: {"count": len(vals), "byte_savings_pct": _stats(vals)}
        for dom, vals in sorted(by_dom_b.items())
    }
    return {
        "level": level,
        "n_cases": len(cases),
        "orig_bytes": tot_ob,
        "comp_bytes": tot_cb,
        "overall_byte_savings_pct": round((1.0 - tot_cb / tot_ob) * 100.0, 2) if tot_ob else 0.0,
        "byte_savings_stats": _stats(all_b),
        "exact_roundtrip_pass": lossless_pass,
        "by_domain": by_domain,
    }


def bench_codec_latency(
    cases: List[Dict[str, Any]],
    runs: int = 5,
    tokenizer_name: str = "cl100k_base",
) -> Dict[str, Any]:
    """Measure wall-clock encode/decode latency in ms/KB (median of `runs`) for ASCII trained codec."""
    texts = [c["text"] for c in cases]
    total_kb = sum(len(t.encode("utf-8")) for t in texts) / 1024.0
    tok = get_tokenizer("auto", tokenizer_name)
    cb_trained = Codebook.train(texts, max_entries=32, min_count=3, prefix="@")
    codec = NewspeakCodec(codebook=cb_trained, tokenizer=tok, sigil_mode="ascii")

    # Warm-up pass (not timed)
    encoded_once = [codec.encode(t) for t in texts]
    decoded_once = [codec.decode(e) for e in encoded_once]
    exact_pass = sum(1 for orig, dec in zip(texts, decoded_once) if orig == dec)

    enc_ms_per_kb: List[float] = []
    dec_ms_per_kb: List[float] = []
    dom_kb: Dict[str, float] = defaultdict(float)
    dom_enc_runs: Dict[str, List[float]] = defaultdict(list)
    dom_dec_runs: Dict[str, List[float]] = defaultdict(list)

    for c in cases:
        dom_kb[c["domain"]] += len(c["text"].encode("utf-8")) / 1024.0

    for _ in range(runs):
        encoded: List[str] = []
        dom_enc_s: Dict[str, float] = defaultdict(float)
        t0 = time.perf_counter()
        for c in cases:
            ts = time.perf_counter()
            enc = codec.encode(c["text"])
            te = time.perf_counter()
            encoded.append(enc)
            dom_enc_s[c["domain"]] += te - ts
        t1 = time.perf_counter()
        enc_ms_per_kb.append(((t1 - t0) * 1000.0) / total_kb if total_kb else 0.0)
        for dom, secs in dom_enc_s.items():
            dom_enc_runs[dom].append((secs * 1000.0) / dom_kb[dom] if dom_kb[dom] else 0.0)

        dom_dec_s: Dict[str, float] = defaultdict(float)
        t2 = time.perf_counter()
        for c, enc in zip(cases, encoded):
            ts = time.perf_counter()
            codec.decode(enc)
            te = time.perf_counter()
            dom_dec_s[c["domain"]] += te - ts
        t3 = time.perf_counter()
        dec_ms_per_kb.append(((t3 - t2) * 1000.0) / total_kb if total_kb else 0.0)
        for dom, secs in dom_dec_s.items():
            dom_dec_runs[dom].append((secs * 1000.0) / dom_kb[dom] if dom_kb[dom] else 0.0)

    by_domain = {}
    for dom in sorted(dom_kb):
        by_domain[dom] = {
            "total_kb": round(dom_kb[dom], 3),
            "encode_ms_per_kb_median": round(statistics.median(dom_enc_runs[dom]), 4),
            "decode_ms_per_kb_median": round(statistics.median(dom_dec_runs[dom]), 4),
        }

    return {
        "sigil_mode": "ascii",
        "codebook": "trained(max_entries=32, min_count=3, prefix='@')",
        "tokenizer": tok.name,
        "runs": runs,
        "n_cases": len(cases),
        "total_kb": round(total_kb, 3),
        "exact_text_pass": exact_pass,
        "encode_ms_per_kb_median": round(statistics.median(enc_ms_per_kb), 4),
        "encode_ms_per_kb_runs": [round(x, 4) for x in enc_ms_per_kb],
        "decode_ms_per_kb_median": round(statistics.median(dec_ms_per_kb), 4),
        "decode_ms_per_kb_runs": [round(x, 4) for x in dec_ms_per_kb],
        "by_domain": by_domain,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default=str(CORPUS_PATH))
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--zlib-level", type=int, default=6)
    ap.add_argument("--json", default=str(DEFAULT_OUT))
    a = ap.parse_args(argv)

    cases = _load_corpus(Path(a.corpus))
    payload = {
        "n_cases": len(cases),
        "domains": sorted({c["domain"] for c in cases}),
        "zlib": bench_zlib(cases, level=a.zlib_level),
        "newspeak_codec_latency": bench_codec_latency(cases, runs=a.runs),
    }

    out_path = Path(a.json)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    z = payload["zlib"]
    lat = payload["newspeak_codec_latency"]
    print(f"Wrote {out_path} ({len(cases)} cases)")
    print(
        f"zlib (level {z['level']}): agg={z['overall_byte_savings_pct']:.2f}% "
        f"(mean={z['byte_savings_stats']['mean']:.2f}±{z['byte_savings_stats']['std']:.2f}%, "
        f"pass={z['exact_roundtrip_pass']}/{z['n_cases']})"
    )
    print(
        f"newspeak-codec (ascii, trained, {lat['runs']} runs): "
        f"encode={lat['encode_ms_per_kb_median']:.4f} ms/KB | "
        f"decode={lat['decode_ms_per_kb_median']:.4f} ms/KB "
        f"(pass={lat['exact_text_pass']}/{lat['n_cases']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
