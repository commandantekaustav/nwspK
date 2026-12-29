"""Cross-check constraints.gbnf (via a pure-Python GBNF interpreter) against grammar.py."""
import random
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
sys.path.insert(0, str(HERE))

from gbnf_matcher import Grammar, GbnfError
from newspeak_guard import Lexicon, parse_line
from newspeak_guard.export_gbnf import build_gbnf

LEX = Lexicon.load()
G = Grammar(build_gbnf(LEX))
BAD_WORDS = ["big", "and", "purchase", "the", "unfact", "xyz", "goodful", "plusgood", "ununfastful", "Buy", "buy,"]


def ok(line: str) -> bool:
    return not parse_line(line, LEX)[1]


def mutate(line: str, rng: random.Random) -> str:
    t = line.split(" ")
    op = rng.choice(["swap", "drop", "dup", "insert", "suffix", "upper", "src", "trunc"])
    i = rng.randrange(len(t))
    if op == "swap" and len(t) > 1:
        j = rng.randrange(len(t))
        t[i], t[j] = t[j], t[i]
    elif op == "drop":
        del t[i]
    elif op == "dup":
        t.insert(i, t[i])
    elif op == "insert":
        t.insert(i, rng.choice(BAD_WORDS))
    elif op == "suffix":
        t[i] += rng.choice(["ful", "wise", "ed", "s", "un", "ing"])
    elif op == "upper":
        t[i] = t[i].upper()
    elif op == "src":
        t[-1] = rng.choice(["[S1]", "[S]", "[S1234]", "[1]", "S1", "[S1]."])
    elif op == "trunc":
        t = t[: max(1, len(t) - 1)]
    return " ".join(t)


class Lint(unittest.TestCase):
    def test_parses_and_rejects_bad_names(self):
        self.assertIn("root", G.rules)
        with self.assertRaises(GbnfError):
            Grammar("root ::= foo_bar\nfoo_bar ::= \"x\"")


class Equivalence(unittest.TestCase):
    def test_grammar_samples_pass_validator(self):
        rng = random.Random(7)
        n_null = 0
        for _ in range(3000):
            line = G.sample(rng, "line", cap=3)
            self.assertTrue(G.matches(line, "line"), line)
            line = line[:-1]
            n_null += line.startswith("unfact")
            self.assertEqual(parse_line(line, LEX)[1], [], line)
        self.assertGreater(n_null, 50)

    def test_mutations_agree(self):
        rng = random.Random(11)
        agree = rej = 0
        for _ in range(4000):
            base = G.sample(rng, "line", cap=2)[:-1]
            m = mutate(base, rng)
            g, v = G.matches(m + "\n", "line"), ok(m)
            self.assertEqual(g, v, f"grammar={g} validator={v}: {m!r}")
            rej += not v
            agree += 1
        self.assertGreater(rej, 1000)  # mutations really exercised rejection

    def test_known_edges(self):
        for line, want in [
            ("unfact [S1]", True),
            ("unfact [S1234]", False),
            ("team say team [S12]", True),
            ("team say team", False),
            ("@date:" + "a" * 41 + " say team [S1]", False),
            ("@date:" + "a" * 40 + " say team [S1]", True),
            ("goodful goodful goodful team say team [S1]", False),
        ]:
            self.assertEqual(G.matches(line + "\n", "line"), want, line)
            self.assertEqual(ok(line), want, line)


if __name__ == "__main__":
    unittest.main()
