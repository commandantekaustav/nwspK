"""Export deterministic summary tables into paper/tables/.

Runs the runnable newspeak-codec benchmarks on a fixed corpus to measure byte
and token reduction plus exact round-trip losslessness, parses
eval/results_stub.json to report verified 60-case stub evaluation metrics, and
extracts src/newspeak_guard/ lexicon, GBNF, and eval/cases.jsonl metrics into
Markdown and LaTeX tables.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "newspeak-codec"))
sys.path.insert(0, str(ROOT / "src"))

from newspeak_codec.codebook import Codebook  # noqa: E402
from newspeak_codec.codec import NewspeakCodec  # noqa: E402
from newspeak_guard import Lexicon, __version__, validate_text  # noqa: E402
from newspeak_guard.export_gbnf import build_gbnf  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent
STUB_RESULTS_PATH = ROOT / "eval" / "results_stub.json"
LLAMACPP_RESULTS_PATH = ROOT / "eval" / "results_llamacpp_qwen0.5b_60.json"
CODEC_5CASE_ASCII_PATH = ROOT / "eval" / "results_codec_5case_ascii.json"
CASES_PATH = ROOT / "eval" / "cases.jsonl"
GBNF_PATH = ROOT / "src" / "newspeak_guard" / "constraints.gbnf"

REQUIRED_STUB_KEYS: tuple[str, ...] = (
    "hallucination_rate",
    "recall",
    "wrongful_unfact_rate",
    "abstain_accuracy",
    "first_attempt_invalid_rate",
    "mean_attempts",
    "words_per_claim",
    "invalid_lines",
)

PREFERRED_COND_ORDER: tuple[str, ...] = ("prompt-only", "validate", "retry")

TEST_SUITES: list[tuple[str, str]] = [
    ("GBNF equivalence", "tests/test_gbnf_equivalence.py"),
    ("Stub / interop tests", "tests/test_interop.py"),
    ("llama.cpp smoke test", "tests/test_llamacpp_smoke.py"),
    ("Newspeak guard unit tests", "tests/test_newspeak_guard.py"),
    ("Eval harness tests", "tests/test_eval.py"),
    ("Codec unit tests", "newspeak-codec/tests/test_codec.py"),
    ("Codec fuzz/CLI tests", "newspeak-codec/tests/test_codec_extra.py"),
]

CORPUS: list[tuple[str, str]] = [
    (
        "morph_rules",
        "It is extremely helpful and very careful not to fail otherwise.",
    ),
    (
        "static_codebook",
        (
            "It is important to note that in order to achieve this, "
            "there is no doubt that it should be done. As a result of this, "
            "on the other hand, it cannot be ignored."
        ),
    ),
    (
        "delta_macros",
        (
            "The Ministry of Truth revised the historical record. "
            "The Ministry of Truth issued a new directive about the historical record. "
            "The Ministry of Truth confirmed the historical record."
        ),
    ),
    (
        "escape_safety",
        r"Literal markers: \ § ¬ ⟦ ⟧ + ~ must not collide with very helpful rules.",
    ),
    (
        "mixed_prose",
        (
            "In order to be very efficient, it is important to note that "
            "we do not use extremely redundant boilerplate. For example, "
            "in addition to static phrases, the Ministry of Truth updates "
            "the Ministry of Truth archive stepwise and carefully."
        ),
    ),
]


def tex_escape(s: str) -> str:
    """Escape LaTeX special characters in a single pass."""
    replacements = {
        "\\": r"\textbackslash{}",
        "_": r"\_",
        "%": r"\%",
        "&": r"\&",
        "#": r"\#",
        "$": r"\$",
        "{": r"\{",
        "}": r"\}",
    }
    return "".join(replacements.get(ch, ch) for ch in str(s))


def load_stub(path: Path = STUB_RESULTS_PATH) -> tuple[dict[str, dict[str, Any]], list[str]]:
    """Load and validate eval/results_stub.json, returning (data, ordered_conditions)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not data:
        raise SystemExit(f"Invalid stub results in {path}: expected a non-empty JSON object.")

    for cond, metrics in data.items():
        if not isinstance(metrics, dict):
            raise SystemExit(f"Invalid stub results for condition '{cond}': expected a JSON object.")
        missing = [k for k in REQUIRED_STUB_KEYS if k not in metrics]
        if missing:
            raise SystemExit(
                f"Stub results for condition '{cond}' missing required keys: {', '.join(missing)}"
            )

    ordered = [c for c in PREFERRED_COND_ORDER if c in data]
    extras = sorted(c for c in data if c not in PREFERRED_COND_ORDER)
    return data, ordered + extras


def load_llamacpp(path: Path = LLAMACPP_RESULTS_PATH) -> tuple[dict[str, dict[str, Any]], list[str]]:
    """Load and validate eval/results_llamacpp_qwen0.5b_60.json (read-only)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not data:
        raise SystemExit(f"Invalid llama.cpp results in {path}: expected a non-empty JSON object.")

    for cond, metrics in data.items():
        if not isinstance(metrics, dict):
            raise SystemExit(
                f"Invalid llama.cpp results for condition '{cond}': expected a JSON object."
            )
        missing = [k for k in REQUIRED_STUB_KEYS if k not in metrics]
        if missing:
            raise SystemExit(
                f"llama.cpp results for condition '{cond}' missing required keys: {', '.join(missing)}"
            )

    pref = ("prompt-only", "validate", "retry", "gbnf")
    ordered = [c for c in pref if c in data]
    extras = sorted(c for c in data if c not in pref)
    return data, ordered + extras


def run_pytest_counts() -> dict[str, dict[str, int]]:
    """Run pytest -v --tb=no and return per-file PASSED/FAILED/SKIPPED/ERROR counts."""
    cmd = [sys.executable, "-m", "pytest", "-v", "--tb=no", "tests", "newspeak-codec/tests"]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    counts: dict[str, dict[str, int]] = {}
    line_re = re.compile(r"^([^\s:]+\.py)::[^\s]+\s+(PASSED|FAILED|SKIPPED|ERROR)\b")
    for line in proc.stdout.splitlines():
        m = line_re.match(line.strip())
        if not m:
            continue
        rel = m.group(1).replace("\\", "/")
        outcome = m.group(2).lower()
        bucket = counts.setdefault(rel, {"passed": 0, "failed": 0, "skipped": 0, "error": 0})
        bucket[outcome] += 1
    return counts


def format_suite_result(rel_path: str, counts: dict[str, dict[str, int]]) -> tuple[str, str]:
    """Return (status, result_str) for a test suite file from live pytest counts."""
    c = counts.get(rel_path)
    if not c:
        return "Source present", "Not collected"
    passed = c["passed"]
    failed = c["failed"]
    skipped = c["skipped"]
    errors = c["error"]
    parts = [f"{passed} passed"]
    if failed:
        parts.append(f"{failed} failed")
    if skipped:
        parts.append(f"{skipped} skipped")
    if errors:
        parts.append(f"{errors} error")
    status = "FAIL" if (failed or errors) else "PASS"
    return status, f"{status} ({', '.join(parts)})"


def export_5case_ascii(path: Path = CODEC_5CASE_ASCII_PATH) -> dict[str, Any]:
    """Run the 5-case diagnostic corpus in ASCII-safe sigil mode and save JSON."""
    codec_ascii = NewspeakCodec(codebook=Codebook.default(prefix="@"), sigil_mode="ascii")
    case_records: list[dict[str, Any]] = []
    tot_ob = tot_cb = tot_ot = tot_ct = 0
    ok_text = ok_tok = 0

    for name, text in CORPUS:
        _, rep = codec_ascii.encode_with_report(text)
        case_records.append(
            {
                "name": name,
                "orig_bytes": rep.original_bytes,
                "comp_bytes": rep.compressed_bytes,
                "byte_savings_pct": round(rep.byte_savings_pct, 2),
                "orig_tokens": rep.original_tokens,
                "comp_tokens": rep.compressed_tokens,
                "token_savings_pct": round(rep.token_savings_pct, 2),
                "delta_macros_added": rep.delta_macros_added,
                "exact_text_match": rep.exact_text_match,
                "exact_token_match": rep.exact_token_match,
            }
        )
        tot_ob += rep.original_bytes
        tot_cb += rep.compressed_bytes
        tot_ot += rep.original_tokens
        tot_ct += rep.compressed_tokens
        ok_text += int(rep.exact_text_match)
        ok_tok += int(rep.exact_token_match)

    tot_b_sav = round((1.0 - tot_cb / tot_ob) * 100.0, 2) if tot_ob else 0.0
    tot_t_sav = round((1.0 - tot_ct / tot_ot) * 100.0, 2) if tot_ot else 0.0
    payload = {
        "tokenizer": codec_ascii.tokenizer.name,
        "sigil_mode": "ascii",
        "codebook": "Codebook.default(prefix='@')",
        "delta_macros": True,
        "cases": case_records,
        "totals": {
            "n_cases": len(case_records),
            "orig_bytes": tot_ob,
            "comp_bytes": tot_cb,
            "byte_savings_pct": tot_b_sav,
            "orig_tokens": tot_ot,
            "comp_tokens": tot_ct,
            "token_savings_pct": tot_t_sav,
            "exact_text_pass": ok_text,
            "exact_token_pass": ok_tok,
        },
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return payload


def guard_metrics() -> dict[str, Any]:
    """Collect lexicon, GBNF, and eval/cases.jsonl validation metrics."""
    lex = Lexicon.load()
    committed_gbnf = GBNF_PATH.read_text(encoding="utf-8")
    gbnf_rules = len(re.findall(r"^\s*[a-zA-Z0-9_-]+\s*::=", committed_gbnf, re.MULTILINE))
    gbnf_sync = "in sync" if build_gbnf(lex).strip() == committed_gbnf.strip() else "STALE"

    by_kind: dict[str, dict[str, int]] = {}
    abstain_cases = 0
    total_cases = 0
    total_gold_lines = 0
    total_gold_valid = 0
    issue_codes: Counter[str] = Counter()

    for raw_line in CASES_PATH.read_text(encoding="utf-8").splitlines():
        if not raw_line.strip():
            continue
        case = json.loads(raw_line)
        kind = str(case["kind"])
        gold = list(case.get("gold", []))
        stats = by_kind.setdefault(kind, {"cases": 0, "gold_lines": 0, "gold_valid": 0})
        stats["cases"] += 1
        total_cases += 1

        if not gold:
            abstain_cases += 1
            continue

        stats["gold_lines"] += len(gold)
        total_gold_lines += len(gold)
        stmts, issues = validate_text("\n".join(gold), lex)
        stats["gold_valid"] += len(stmts)
        total_gold_valid += len(stmts)
        for iss in issues:
            issue_codes[iss.code] += 1

    return {
        "version": __version__,
        "nouns": len(lex.nouns),
        "verbs": len(lex.verbs),
        "modifiers": len(lex.modifiers),
        "entity_types": len(lex.entity_types),
        "banned": len(lex.banned),
        "null_token": lex.null_token,
        "max_adj": lex.max_adj,
        "gbnf_rules": gbnf_rules,
        "gbnf_sync": gbnf_sync,
        "by_kind": by_kind,
        "abstain_cases": abstain_cases,
        "total_cases": total_cases,
        "total_gold_lines": total_gold_lines,
        "total_gold_valid": total_gold_valid,
        "issue_codes": dict(sorted(issue_codes.items())),
    }


def main() -> None:
    codec = NewspeakCodec(codebook=Codebook.default())
    rows = []
    tot_ob = tot_cb = tot_ot = tot_ct = 0
    all_text_ok = True
    all_tok_ok = True

    for name, text in CORPUS:
        _, rep = codec.encode_with_report(text)
        rows.append((name, rep))
        tot_ob += rep.original_bytes
        tot_cb += rep.compressed_bytes
        tot_ot += rep.original_tokens
        tot_ct += rep.compressed_tokens
        all_text_ok = all_text_ok and rep.exact_text_match
        all_tok_ok = all_tok_ok and rep.exact_token_match

    tot_b_sav = (1.0 - tot_cb / tot_ob) * 100.0 if tot_ob else 0.0
    tot_t_sav = (1.0 - tot_ct / tot_ot) * 100.0 if tot_ot else 0.0
    tok_name = rows[0][1].tokenizer_name

    # --- 1. codec_summary.md ---
    md_lines = [
        "# Codec Deterministic Summary Table",
        "",
        f"Tokenizer: `{tok_name}` | Codebook: `Codebook.default()` | Delta macros: enabled",
        "",
        "| Case | Orig Bytes | Enc Bytes | Byte Savings (%) | Orig Tokens | Enc Tokens | Token Savings (%) | Delta Macros | Exact Text | Exact Token |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: |",
    ]
    for name, r in rows:
        md_lines.append(
            f"| `{name}` | {r.original_bytes} | {r.compressed_bytes} | {r.byte_savings_pct:.2f} "
            f"| {r.original_tokens} | {r.compressed_tokens} | {r.token_savings_pct:.2f} "
            f"| {r.delta_macros_added} | {'PASS' if r.exact_text_match else 'FAIL'} "
            f"| {'PASS' if r.exact_token_match else 'FAIL'} |"
        )
    md_lines.append(
        f"| **Total** | **{tot_ob}** | **{tot_cb}** | **{tot_b_sav:.2f}** "
        f"| **{tot_ot}** | **{tot_ct}** | **{tot_t_sav:.2f}** "
        f"| — | **{'PASS' if all_text_ok else 'FAIL'}** | **{'PASS' if all_tok_ok else 'FAIL'}** |"
    )
    (OUT_DIR / "codec_summary.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    # --- 2. codec_summary.tex ---
    tex_lines = [
        "% Auto-generated by paper/tables/export_summary_tables.py",
        r"\begin{table}[htbp]",
        r"\centering",
        r"\caption{Deterministic \texttt{newspeak-codec} compression and round-trip losslessness summary (tokenizer: \texttt{" + tex_escape(tok_name) + r"}).}",
        r"\label{tab:codec_summary}",
        r"\begin{tabular}{lrrrrrrrcc}",
        r"\toprule",
        r"Case & Orig B & Enc B & B Sav.\ (\%) & Orig Tok & Enc Tok & Tok Sav.\ (\%) & $\Delta$ & Text & Tok \\",
        r"\midrule",
    ]
    for name, r in rows:
        tex_lines.append(
            f"\\texttt{{{tex_escape(name)}}} & {r.original_bytes} & {r.compressed_bytes} & {r.byte_savings_pct:.2f} "
            f"& {r.original_tokens} & {r.compressed_tokens} & {r.token_savings_pct:.2f} "
            f"& {r.delta_macros_added} & {'PASS' if r.exact_text_match else 'FAIL'} "
            f"& {'PASS' if r.exact_token_match else 'FAIL'} \\\\"
        )
    tex_lines.extend(
        [
            r"\midrule",
            f"\\textbf{{Total}} & \\textbf{{{tot_ob}}} & \\textbf{{{tot_cb}}} & \\textbf{{{tot_b_sav:.2f}}} "
            f"& \\textbf{{{tot_ot}}} & \\textbf{{{tot_ct}}} & \\textbf{{{tot_t_sav:.2f}}} "
            f"& --- & \\textbf{{{'PASS' if all_text_ok else 'FAIL'}}} & \\textbf{{{'PASS' if all_tok_ok else 'FAIL'}}} \\\\",
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{table}",
        ]
    )
    (OUT_DIR / "codec_summary.tex").write_text("\n".join(tex_lines) + "\n", encoding="utf-8")

    # --- Export 5-case ASCII-safe sigil benchmark JSON ---
    ascii_5case = export_5case_ascii()

    # --- Load eval/results_stub.json, eval/results_llamacpp_qwen0.5b_60.json, and pytest counts ---
    stub, cond_order = load_stub()
    llamacpp, llamacpp_order = load_llamacpp()
    pytest_counts = run_pytest_counts()
    gm = guard_metrics()

    val_inv = stub["validate"]["invalid_lines"] if "validate" in stub else None
    ret_inv = stub["retry"]["invalid_lines"] if "retry" in stub else None
    if val_inv == 0 and ret_inv == 0:
        stub_inv_summary = "0 invalid lines (validate/retry)"
    else:
        stub_inv_summary = f"{val_inv}/{ret_inv} invalid lines (validate/retry)"

    gbnf_m = llamacpp["gbnf"]
    po_m = llamacpp["prompt-only"]
    llamacpp_summary = (
        f"gbnf: {gbnf_m['invalid_lines']} inv, 1st_inv={gbnf_m['first_attempt_invalid_rate']:.1f}, "
        f"hal={gbnf_m['hallucination_rate']:.1f}, rec={gbnf_m['recall']:.1f}; "
        f"prompt-only: {po_m['invalid_lines']} inv"
    )

    # --- 3. eval_status.md ---
    status_md = [
        "# Evaluation Harness & Backend Status",
        "",
        "## 60-Case Stub Oracle Results (`eval/results_stub.json`)",
        "",
        "| Condition | Hallucination Rate | Recall | Wrongful Unfact Rate | Abstain Accuracy | 1st-Attempt Invalid Rate | Mean Attempts | Words/Claim | Invalid Lines |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for cond in cond_order:
        m = stub[cond]
        status_md.append(
            f"| `{cond}` | {m['hallucination_rate']:.3f} | {m['recall']:.3f} "
            f"| {m['wrongful_unfact_rate']:.3f} | {m['abstain_accuracy']:.3f} "
            f"| {m['first_attempt_invalid_rate']:.3f} | {m['mean_attempts']:.2f} "
            f"| {m['words_per_claim']:.1f} | {m['invalid_lines']} |"
        )
    status_md.extend(
        [
            "",
            "## 60-Case Live `llama.cpp` Results (`eval/results_llamacpp_qwen0.5b_60.json`)",
            "",
            "| Condition | Hallucination Rate | Recall | Wrongful Unfact Rate | Abstain Accuracy | 1st-Attempt Invalid Rate | Mean Attempts | Words/Claim | Invalid Lines |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for cond in llamacpp_order:
        m = llamacpp[cond]
        status_md.append(
            f"| `{cond}` | {m['hallucination_rate']:.3f} | {m['recall']:.3f} "
            f"| {m['wrongful_unfact_rate']:.3f} | {m['abstain_accuracy']:.3f} "
            f"| {m['first_attempt_invalid_rate']:.3f} | {m['mean_attempts']:.2f} "
            f"| {m['words_per_claim']:.3f} | {m['invalid_lines']} |"
        )
    status_md.extend(
        [
            "",
            "## Suite & Backend Status",
            "",
            "| Suite / Backend | Source Artifact | Status | Result |",
            "| --- | --- | --- | --- |",
            f"| `newspeak-codec` round-trip | `newspeak-codec/` | Runnable | {'PASS' if (all_text_ok and all_tok_ok) else 'FAIL'} (5/5 deterministic cases) |",
            f"| 60-case stub oracle | `eval/run_eval.py` (`--backend stub`) | Verified | `eval/results_stub.json` ({stub_inv_summary}) |",
            "| `ollama` backend | `eval/run_eval.py` (`--backend ollama`) | Not run | Runnable; requires local `ollama` daemon |",
            f"| `llama.cpp` backend | `eval/results_llamacpp_qwen0.5b_60.json` | Verified (60 cases) | {llamacpp_summary} |",
        ]
    )
    for label, rel_path in TEST_SUITES:
        status_str, result_str = format_suite_result(rel_path, pytest_counts)
        status_md.append(f"| {label} | `{rel_path}` | {status_str} | {result_str} |")
    (OUT_DIR / "eval_status.md").write_text("\n".join(status_md) + "\n", encoding="utf-8")

    # --- 4. eval_status.tex ---
    status_tex = [
        "% Auto-generated by paper/tables/export_summary_tables.py",
        r"\begin{table}[htbp]",
        r"\centering",
        r"\caption{60-case \texttt{stub} oracle evaluation results (\texttt{eval/results\_stub.json}).}",
        r"\label{tab:eval_stub_results}",
        r"\begin{tabular}{lrrrrrrrr}",
        r"\toprule",
        r"Condition & Halluc. & Recall & W.\ Unfact & Abstain & 1st Inv. & Attempts & Words/Claim & Inv.\ Lines \\",
        r"\midrule",
    ]
    for cond in cond_order:
        m = stub[cond]
        status_tex.append(
            f"\\texttt{{{tex_escape(cond)}}} & {m['hallucination_rate']:.3f} & {m['recall']:.3f} "
            f"& {m['wrongful_unfact_rate']:.3f} & {m['abstain_accuracy']:.3f} "
            f"& {m['first_attempt_invalid_rate']:.3f} & {m['mean_attempts']:.2f} "
            f"& {m['words_per_claim']:.1f} & {m['invalid_lines']} \\\\"
        )
    status_tex.extend(
        [
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{table}",
            "",
            r"\begin{table}[htbp]",
            r"\centering",
            r"\caption{Evaluation harness, GBNF equivalence, and backend execution status.}",
            r"\label{tab:eval_status}",
            r"\begin{tabular}{llll}",
            r"\toprule",
            r"Suite / Backend & Source Artifact & Status & Result \\",
            r"\midrule",
            f"\\texttt{{newspeak-codec}} round-trip & \\texttt{{newspeak-codec/}} & Runnable & {'PASS' if (all_text_ok and all_tok_ok) else 'FAIL'} (5/5 cases) \\\\",
            f"60-case stub oracle & \\texttt{{eval/run\\_eval.py}} & Verified & {tex_escape(stub_inv_summary)} \\\\",
            r"\texttt{ollama} backend & \texttt{eval/run\_eval.py} & Not run & Runnable (needs daemon) \\",
            f"\\texttt{{llama.cpp}} backend & \\texttt{{eval/results\\_llamacpp\\_qwen0.5b\\_60.json}} & Verified (60 cases) & {tex_escape(llamacpp_summary)} \\\\",
        ]
    )
    for label, rel_path in TEST_SUITES:
        status_str, result_str = format_suite_result(rel_path, pytest_counts)
        status_tex.append(
            f"{tex_escape(label)} & \\texttt{{{tex_escape(rel_path)}}} & {tex_escape(status_str)} & {tex_escape(result_str)} \\\\"
        )
    status_tex.extend(
        [
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{table}",
        ]
    )
    (OUT_DIR / "eval_status.tex").write_text("\n".join(status_tex) + "\n", encoding="utf-8")

    # --- 5. guard_summary.md ---
    lex_rows: list[tuple[str, str]] = [
        ("Version", str(gm["version"])),
        ("Nouns", str(gm["nouns"])),
        ("Verbs", str(gm["verbs"])),
        ("Modifiers", str(gm["modifiers"])),
        ("Entity types", str(gm["entity_types"])),
        ("Banned terms", str(gm["banned"])),
        ("Null token", str(gm["null_token"])),
        ("Max adjectives", str(gm["max_adj"])),
        ("GBNF rules", str(gm["gbnf_rules"])),
        ("GBNF sync", str(gm["gbnf_sync"])),
    ]
    kind_order = sorted(gm["by_kind"].keys())

    guard_md = [
        "# Newspeak Guard Lexicon, GBNF & Eval Cases Summary",
        "",
        "## Lexicon & GBNF Metrics (`src/newspeak_guard/`)",
        "",
        "| Metric | Value |",
        "| --- | --- |",
    ]
    for metric, val in lex_rows:
        guard_md.append(f"| {metric} | `{val}` |")
    guard_md.extend(
        [
            "",
            "## Evaluation Cases & Gold Validation (`eval/cases.jsonl`)",
            "",
            f"Abstain cases (empty gold): `{gm['abstain_cases']}`",
            "",
            "| Kind | Cases | Gold Lines | Gold Valid |",
            "| --- | ---: | ---: | ---: |",
        ]
    )
    for kind in kind_order:
        s = gm["by_kind"][kind]
        guard_md.append(f"| `{kind}` | {s['cases']} | {s['gold_lines']} | {s['gold_valid']} |")
    guard_md.append(
        f"| **Total** | **{gm['total_cases']}** | **{gm['total_gold_lines']}** | **{gm['total_gold_valid']}** |"
    )
    if gm["issue_codes"]:
        guard_md.extend(
            [
                "",
                "Gold validation issue codes: "
                + ", ".join(f"`{k}`={v}" for k, v in gm["issue_codes"].items()),
            ]
        )
    (OUT_DIR / "guard_summary.md").write_text("\n".join(guard_md) + "\n", encoding="utf-8")

    # --- 6. guard_summary.tex ---
    guard_tex = [
        "% Auto-generated by paper/tables/export_summary_tables.py",
        r"\begin{table}[htbp]",
        r"\centering",
        r"\caption{\texttt{newspeak\_guard} lexicon and GBNF grammar metrics (\texttt{src/newspeak\_guard/}).}",
        r"\label{tab:guard_lexicon}",
        r"\begin{tabular}{ll}",
        r"\toprule",
        r"Metric & Value \\",
        r"\midrule",
    ]
    for metric, val in lex_rows:
        guard_tex.append(f"{tex_escape(metric)} & \\texttt{{{tex_escape(val)}}} \\\\")
    guard_tex.extend(
        [
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{table}",
            "",
            r"\begin{table}[htbp]",
            r"\centering",
            r"\caption{Evaluation case breakdown and gold-line grammar validation (\texttt{eval/cases.jsonl}).}",
            r"\label{tab:eval_cases}",
            r"\begin{tabular}{lrrr}",
            r"\toprule",
            r"Kind & Cases & Gold lines & Gold valid \\",
            r"\midrule",
        ]
    )
    for kind in kind_order:
        s = gm["by_kind"][kind]
        guard_tex.append(
            f"\\texttt{{{tex_escape(kind)}}} & {s['cases']} & {s['gold_lines']} & {s['gold_valid']} \\\\"
        )
    guard_tex.extend(
        [
            r"\midrule",
            f"\\textbf{{Total}} & \\textbf{{{gm['total_cases']}}} & \\textbf{{{gm['total_gold_lines']}}} & \\textbf{{{gm['total_gold_valid']}}} \\\\",
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{table}",
        ]
    )
    (OUT_DIR / "guard_summary.tex").write_text("\n".join(guard_tex) + "\n", encoding="utf-8")

    print(f"Exported 6 table files to {OUT_DIR} and {CODEC_5CASE_ASCII_PATH}")
    print(f"Tokenizer (unicode): {tok_name} | Byte savings: {tot_b_sav:.2f}% | Token savings: {tot_t_sav:.2f}%")
    at = ascii_5case["totals"]
    print(
        f"Tokenizer (ascii):   {ascii_5case['tokenizer']} | Byte savings: {at['byte_savings_pct']:.2f}% "
        f"| Token savings: {at['token_savings_pct']:.2f}% | Pass: {at['exact_text_pass']}/{at['n_cases']}"
    )
    print(f"Exact text match: {all_text_ok} | Exact token match: {all_tok_ok}")
    print(f"Parsed stub conditions: {', '.join(cond_order)}")
    print(f"Parsed llama.cpp conditions: {', '.join(llamacpp_order)} ({llamacpp_summary})")
    print(
        f"Guard lexicon: nouns={gm['nouns']}, verbs={gm['verbs']}, modifiers={gm['modifiers']}, "
        f"entity_types={gm['entity_types']}, banned={gm['banned']} | "
        f"GBNF rules={gm['gbnf_rules']} ({gm['gbnf_sync']})"
    )
    print(
        f"Eval cases: {gm['total_cases']} (abstain={gm['abstain_cases']}) | "
        f"Gold valid: {gm['total_gold_valid']}/{gm['total_gold_lines']}"
        + (f" | Issues: {gm['issue_codes']}" if gm["issue_codes"] else "")
    )


if __name__ == "__main__":
    main()
