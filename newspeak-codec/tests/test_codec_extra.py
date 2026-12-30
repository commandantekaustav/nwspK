"""Extra codec tests: CLI, codebook persistence, escape rules, tokenizer, randomized round-trip."""
from __future__ import annotations

import contextlib
import io
import random
import sys
import tempfile
import unittest
from pathlib import Path

_PKG_ROOT = str(Path(__file__).resolve().parent.parent)
if _PKG_ROOT not in sys.path:
    sys.path.insert(0, _PKG_ROOT)

from newspeak_codec import Codebook, NewspeakCodec, get_tokenizer
from newspeak_codec.cli import main as cli_main
from newspeak_codec.rules import escape_markers, unescape_markers

WORDS = ["very", "extremely", "not", "careful", "speedwise", "it", "is", "important", "to", "note", "that",
         "in", "order", "the", "Ministry", "of", "Truth", "good", "ful", "wise", "un"]
MARKS = ["\\", "§", "¬", "⟦", "⟧", "+", "~", "++", "\\S", "§0", "⟦d0=x⟧", "~f", "\n", "  ", "é", "日本"]


def run_cli(*argv: str):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli_main(list(argv))
    return code, out.getvalue(), err.getvalue()


class TestRules(unittest.TestCase):
    def test_escape_roundtrip_fuzz(self):
        rng = random.Random(1)
        for _ in range(500):
            s = "".join(rng.choice(MARKS + WORDS + [" "]) for _ in range(rng.randint(0, 25)))
            e = escape_markers(s)
            self.assertEqual(unescape_markers(e), s, repr(s))
            for ch in "§¬⟦⟧+~":
                self.assertNotIn(ch, e)


class TestFuzzRoundTrip(unittest.TestCase):
    def test_random_text_is_lossless(self):
        codec = NewspeakCodec(tokenizer=get_tokenizer("fallback"))
        rng = random.Random(2)
        for _ in range(300):
            s = " ".join(rng.choice(MARKS + WORDS) for _ in range(rng.randint(0, 40)))
            enc = codec.encode(s)
            self.assertEqual(codec.decode(enc), s, repr(s))

    def test_empty_and_whitespace(self):
        codec = NewspeakCodec(tokenizer=get_tokenizer("fallback"))
        for s in ["", " ", "\n\n", "\t x \t"]:
            self.assertEqual(codec.decode(codec.encode(s)), s)

    def test_ascii_mode_roundtrip_fuzz(self):
        ascii_marks = ["\\", "@", "!", "[", "]", "+", "~", "++", "\\A", "@0", "[d0=x]", "~f", "\n", "  ", "é", "日本"]
        codec = NewspeakCodec(tokenizer=get_tokenizer("fallback"), sigil_mode="ascii")
        rng = random.Random(3)
        for _ in range(300):
            s = " ".join(rng.choice(ascii_marks + WORDS) for _ in range(rng.randint(0, 40)))
            enc = codec.encode(s)
            self.assertEqual(codec.decode(enc), s, repr(s))
        for s in ["", "very very good", "Literal @0 [d0=foo] ! + ~ \\ end", "extremely careful and not awful."]:
            self.assertEqual(codec.decode(codec.encode(s)), s, repr(s))


class TestCodebook(unittest.TestCase):
    def test_save_load_roundtrip(self):
        cb = Codebook.train(["always answer concisely and accurately"] * 6, max_entries=8, min_count=2)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "cb.json"
            cb.save(p)
            cb2 = Codebook.load(p)
        self.assertEqual(cb.entries, cb2.entries)
        self.assertEqual(cb.prefix, cb2.prefix)

    def test_legend_lists_entries(self):
        cb = Codebook.default()
        legend = cb.to_system_prompt()
        for code in list(cb.entries)[:3]:
            self.assertIn(code, legend)


class TestTokenizer(unittest.TestCase):
    def test_fallback_roundtrip(self):
        tok = get_tokenizer("fallback")
        s = "It is very good, isn't it?  Yes."
        self.assertEqual(tok.decode(tok.encode(s)), s)
        self.assertEqual(tok.count(s), len(tok.encode(s)))


class TestCli(unittest.TestCase):
    def test_encode_decode_roundtrip(self):
        text = "It is important to note that in order to be very careful, do not forget."
        with tempfile.TemporaryDirectory() as d:
            src, enc, dec = (Path(d) / n for n in ("a.txt", "a.enc", "a.dec"))
            src.write_text(text, encoding="utf-8")
            self.assertEqual(run_cli("encode", str(src), "-o", str(enc), "--tokenizer", "fallback")[0], 0)
            self.assertEqual(run_cli("decode", str(enc), "-o", str(dec))[0], 0)
            self.assertEqual(dec.read_text(encoding="utf-8"), text)

    def test_legend_train_benchmark(self):
        code, out, _ = run_cli("legend")
        self.assertEqual(code, 0)
        self.assertIn("NEWSPEAK-CODEC", out)
        with tempfile.TemporaryDirectory() as d:
            corpus, cb = Path(d) / "c.txt", Path(d) / "cb.json"
            corpus.write_text("always answer concisely and accurately. " * 8, encoding="utf-8")
            code, out, _ = run_cli("train", str(corpus), "-o", str(cb), "--min-count", "2")
            self.assertEqual(code, 0)
            self.assertTrue(cb.exists())
            code, out, _ = run_cli("benchmark", str(corpus), "--codebook", str(cb), "--tokenizer", "fallback")
            self.assertEqual(code, 0)
            self.assertIn("Exact Text Match: True", out)


if __name__ == "__main__":
    unittest.main()
