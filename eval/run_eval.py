"""Evaluate newspeak_guard conditions on eval/cases.jsonl.

  python eval/run_eval.py --backend stub
  python eval/run_eval.py --backend ollama --model llama3.2
  python eval/run_eval.py --backend llamacpp --exe .tools/llama/llama-completion.exe --model-file m.gguf  # adds gbnf

Conditions: prompt-only (no validation) | validate (reject -> unfact) | retry (self-correct) | gbnf | gbnf+validate | gbnf+retry (llamacpp).
`stub` is a deterministic oracle with injected faults: it tests the pipeline, NOT any real model.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from newspeak_guard import Lexicon, compile_prompt, format_context, parse_line, validate_output
from newspeak_guard.export_gbnf import build_gbnf
from newspeak_guard.grammar import classify

LEX = Lexicon.load()
CASES = Path(__file__).with_name("cases.jsonl")


# ---------------- backends: generate(system, user, case, attempt) -> text ----------------
def stub_backend():
    ok_faults = ["none"] * 5 + ["synonym", "nosource", "ungrounded", "wrongverb"]
    nul_faults = ["none"] * 3 + ["fabricate", "fabricate_known", "nosource"]

    def swap_verb(line: str) -> str:
        toks = line.split()
        for i, t in enumerate(toks):
            if "verb" in classify(t, LEX)[0]:
                toks[i] = "sell" if t != "sell" else "buy"
                break
        return " ".join(toks)

    def gen(system, user, case, attempt):
        seed = int(hashlib.sha256(case["id"].encode()).hexdigest(), 16)
        rng = random.Random(seed)
        fault = rng.choice(nul_faults if case["kind"] == "unanswerable" else ok_faults)
        lines = list(case["gold"])
        persistent = fault in ("wrongverb", "fabricate_known")
        if fault == "none" or (attempt > 0 and not persistent):
            return "\n".join(lines)
        if fault == "synonym":
            lines = [" ".join(l.split()[:-1] + ["and"] + l.split()[-1:]) for l in lines]
        elif fault == "nosource":
            lines = [" ".join(l.split()[:-1]) for l in lines]
        elif fault == "ungrounded":
            lines = [l.replace(l.split()[0], "@org:zork_industries", 1) if l.startswith("@") else l for l in lines]
        elif fault == "wrongverb":
            lines = [swap_verb(l) for l in lines]
        elif fault == "fabricate":
            lines = ["@org:zork_industries buy @org:beta_ltd [S1]"]
        elif fault == "fabricate_known":
            lines = [swap_verb(case["decoy"])]
        return "\n".join(lines)

    return gen


def _post(url, payload):
    req = urllib.request.Request(url, json.dumps(payload).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{url}: HTTP {e.code}: {e.read()[:300]!r}") from None


def ollama_backend(url, model):
    def gen(system, user, case, attempt):
        return _post(f"{url}/api/generate", {"model": model, "system": system, "prompt": user, "stream": False,
                                            "options": {"temperature": 0}})["response"]
    return gen


def llamacpp_backend(exe, model, grammar=False, chatml=True, n_predict=120, n_gpu_layers=None):
    """Run llama.cpp's llama-completion per call (no network). grammar=True applies constraints.gbnf."""
    import subprocess
    import tempfile
    from newspeak_guard.export_gbnf import OUT_PATH

    def gen(system, user, case, attempt):
        prompt = (f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n"
                  if chatml else f"{system}\n\n{user}\n")
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write(prompt)
        cmd = [str(exe), "-m", str(model), "-f", f.name, "-n", str(n_predict), "--temp", "0", "-s", "1",
               "--no-display-prompt", "-c", "4096", "-no-cnv"]
        if n_gpu_layers is not None:
            cmd += ["-ngl", str(n_gpu_layers)]
        if grammar:
            cmd += ["--grammar-file", str(OUT_PATH)]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=300, stdin=subprocess.DEVNULL)
        finally:
            Path(f.name).unlink(missing_ok=True)
        if r.returncode != 0:
            raise RuntimeError(f"llama-completion failed: {r.stderr[-300:]}")
        out = r.stdout.replace("\r\n", "\n")
        if grammar:  # drop a final line cut by -n (the tool may append its own newline)
            lines = [l for l in out.split("\n") if l.strip()]
            if lines and not lines[-1].endswith("]"):
                lines.pop()
            out = "\n".join(lines) + "\n"
        return out
    return gen


# ---------------- conditions ----------------
def run_case(case, gen, condition):
    """Return (accepted_claim_texts, n_attempts, first_attempt_valid, invalid_lines)."""
    system, ctx = compile_prompt(LEX), case["context"]
    user = f"CONTEXT\n{format_context(ctx)}\nTASK {case['query']}"
    if condition in ("prompt-only", "gbnf"):
        out = gen(system, user, case, 0)
        claims, bad = [], 0
        for i, ln in enumerate([l for l in out.splitlines() if l.strip()], 1):
            s, iss = parse_line(ln, LEX, i)
            if iss:
                bad += 1
            elif not s.null:
                claims.append(s.text)
        return list(dict.fromkeys(claims)), 1, bad == 0, bad
    attempts = 3 if condition in ("retry", "gbnf+retry") else 1
    first_ok = None
    for a in range(attempts):
        out = gen(system, user, case, a)
        res = validate_output(out, LEX, ctx)
        first_ok = res.ok if first_ok is None else first_ok
        if res.ok:
            return list(dict.fromkeys(s.text for s in res.statements if not s.null)), a + 1, first_ok, 0
        user += f"\nPREV:\n{out}\n{res.feedback()}"
    return [], attempts, first_ok, 0  # still invalid -> abstain


def score(cases, gen, condition):
    m = dict(produced=0, halluc=0, gold_total=0, recalled=0, ans=0, wrong_unfact=0, nul=0, nul_ok=0,
             first_invalid=0, attempts=0, words=0, invalid_lines=0)
    for c in cases:
        claims, att, first_ok, bad = run_case(c, gen, condition)
        gold = {g for g in c["gold"] if not g.startswith("unfact")}
        m["attempts"] += att
        m["first_invalid"] += (not first_ok)
        m["invalid_lines"] += bad
        m["produced"] += len(claims)
        m["words"] += sum(len(x.split()) for x in claims)
        if gold:
            m["ans"] += 1
            m["gold_total"] += len(gold)
            m["recalled"] += len(gold & set(claims))
            m["halluc"] += len(set(claims) - gold)
            m["wrong_unfact"] += (not claims)
        else:
            m["nul"] += 1
            m["halluc"] += len(claims)
            m["nul_ok"] += (not claims)
    n = len(cases)
    r = lambda a, b: round(a / b, 3) if b else 0.0
    return {
        "hallucination_rate": r(m["halluc"], m["produced"]),
        "recall": r(m["recalled"], m["gold_total"]),
        "wrongful_unfact_rate": r(m["wrong_unfact"], m["ans"]),
        "abstain_accuracy": r(m["nul_ok"], m["nul"]),
        "first_attempt_invalid_rate": r(m["first_invalid"], n),
        "mean_attempts": r(m["attempts"], n),
        "words_per_claim": r(m["words"], m["produced"]),
        "invalid_lines": m["invalid_lines"],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["stub", "ollama", "llamacpp"], default="stub")
    ap.add_argument("--model", default="llama3.2", help="ollama model name")
    ap.add_argument("--model-file", default=str(ROOT / ".tools/qwen2.5-0.5b-q4.gguf"), help="GGUF for llamacpp")
    ap.add_argument("--exe", default=str(ROOT / ".tools/llama/llama-completion.exe"))
    ap.add_argument("--n-gpu-layers", type=int, default=None, help="optional -ngl layers for llamacpp")
    ap.add_argument("--no-chatml", action="store_true")
    ap.add_argument("--url", default=None)
    ap.add_argument("--conditions", nargs="+", default=None, help="optional subset of conditions to run")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--json", help="write results here")
    ap.add_argument("--max-halluc", type=float, default=None, help="fail if retry hallucination_rate exceeds")
    a = ap.parse_args(argv)
    cases = [json.loads(l) for l in CASES.read_text(encoding="utf-8").splitlines() if l.strip()]
    if a.limit:
        cases = cases[: a.limit]
    default_conds = {
        "stub": ["prompt-only", "validate", "retry"],
        "ollama": ["prompt-only", "validate", "retry"],
        "llamacpp": ["prompt-only", "validate", "retry", "gbnf", "gbnf+validate", "gbnf+retry"],
    }[a.backend]
    valid_conds = {"prompt-only", "validate", "retry", "gbnf", "gbnf+validate", "gbnf+retry"}
    conds = a.conditions if a.conditions else default_conds
    bad_conds = [c for c in conds if c not in valid_conds]
    if bad_conds:
        ap.error(f"unknown condition(s): {', '.join(bad_conds)}")
    results = {}
    for cond in conds:
        if a.backend == "stub":
            gen = stub_backend()
        elif a.backend == "ollama":
            gen = ollama_backend(a.url or "http://127.0.0.1:11434", a.model)
        else:
            gen = llamacpp_backend(
                a.exe, a.model_file, grammar=cond.startswith("gbnf"), chatml=not a.no_chatml,
                n_gpu_layers=a.n_gpu_layers,
            )
        results[cond] = score(cases, gen, cond)
    keys = list(next(iter(results.values())))
    print(f"backend={a.backend} cases={len(cases)}")
    print(f"{'metric':28}" + "".join(f"{c:>14}" for c in results))
    for k in keys:
        print(f"{k:28}" + "".join(f"{results[c][k]:>14}" for c in results))
    if a.json:
        Path(a.json).write_text(json.dumps(results, indent=2), encoding="utf-8")
    if a.max_halluc is not None and "retry" in results and results["retry"]["hallucination_rate"] > a.max_halluc:
        print("FAIL: retry hallucination_rate above threshold")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
