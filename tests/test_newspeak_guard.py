import itertools
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from newspeak_guard import Lexicon, compile_prompt, parse_line, self_correct, validate_output
from newspeak_guard.export_gbnf import OUT_PATH, build_gbnf

LEX = Lexicon.load()
CTX = {"S1": "Acme Corp bought Beta Ltd in 2020 for 50 million.", "S2": "Alice leads Acme Corp."}


def codes(line):
    return {i.code for i in parse_line(line, LEX)[1]}


class Valid(unittest.TestCase):
    def test_basic_svo(self):
        s, iss = parse_line("@org:acme_corp buy @org:beta_ltd [S1]", LEX)
        self.assertEqual(iss, [])
        self.assertEqual(s.verb, "buy")
        self.assertEqual(s.source, "S1")

    def test_affixes(self):
        for ln in [
            "@org:acme_corp buyed @org:beta_ltd [S1]",
            "goodful groups growed doubleplusgoodful results [S2]",
            "plusunfastful team quickly_is_not [S1]".replace("quickly_is_not", "buy @thing:x"),
            "@person:alice fastwise lead @org:acme_corp [S2]",
            "@person:alice doubleplusunfastwise unconfirmed @org:acme_corp [S2]",
        ]:
            self.assertEqual(codes(ln), set(), ln)

    def test_canonical_text(self):
        r = validate_output("@person:alice lead @org:acme_corp [S2]\n", LEX, CTX)
        self.assertTrue(r.ok)
        self.assertEqual(r.canonical, "@person:alice lead @org:acme_corp [S2]")


class Rejected(unittest.TestCase):
    def test_synonym(self):
        self.assertIn("E_SYN", codes("bigful company buy @org:beta_ltd [S1]"))
        self.assertIn("E_SYN", codes("@org:acme_corp purchase @org:beta_ltd [S1]"))
        self.assertIn("E_SYN", codes("@org:acme_corp buy @org:a and @org:b [S1]"))

    def test_out_of_lexicon(self):
        self.assertIn("E_UNK", codes("@org:acme_corp devour @org:beta_ltd [S1]"))
        self.assertIn("E_UNK", codes("@alien:zog buy @org:beta_ltd [S1]"))

    def test_invalid_affixes(self):
        for ln in [
            "@org:a buy @org:b [S1]".replace("buy", "plusbuy"),
            "plusgood company buy @org:b [S1]",       # intensifier w/o -ful
            "unpersons buy @org:b [S1]",              # un- on noun
            "personful buy @org:b [S1]",              # -ful on noun
            "ununfastful company buy @org:b [S1]",    # double negation
            "company buyful @org:b [S1]",
        ]:
            self.assertTrue(codes(ln) & {"E_AFFIX", "E_UNK"}, ln)
        self.assertIn("E_AFFIX", codes("unpersons buy @org:b [S1]"))
        self.assertIn("E_AFFIX", codes("ununfastful company buy @org:b [S1]"))

    def test_structure(self):
        self.assertIn("E_ORDER", codes("buy @org:a @org:b [S1]"))
        self.assertIn("E_ORDER", codes("@org:a @org:b buy [S1]"))
        self.assertIn("E_AMBIG", codes("@org:a buy @org:b @org:c [S1]"))
        self.assertIn("E_ORDER", codes("goodful goodful goodful company buy @org:b [S1]".replace("goodful goodful goodful", "unfact")))
        self.assertIn("E_CHAR", codes("@org:a buy @org:b. [S1]"))
        self.assertIn("E_CASE", codes("@org:a Buy @org:b [S1]"))

    def test_missing_source(self):
        self.assertIn("E_SRC", codes("@org:a buy @org:b"))
        self.assertIn("E_SRC", codes("@org:a buy @org:b [1]"))
        self.assertIn("E_SRC", codes("@org:a buy @org:b [S1] extra"))
        self.assertIn("E_SRC", validate_output("@org:a buy @org:b [S9]", LEX, CTX).issues[0].code)


class Unfact(unittest.TestCase):
    def test_null(self):
        s, iss = parse_line("unfact [S1]", LEX)
        self.assertEqual(iss, [])
        self.assertTrue(s.null)

    def test_null_needs_source_and_no_mix(self):
        self.assertIn("E_SRC", codes("unfact"))
        self.assertIn("E_ORDER", codes("unfact buy @org:b [S1]"))

    def test_ungrounded_entity_rejected(self):
        r = validate_output("@org:zeta buy @org:beta_ltd [S1]", LEX, CTX)
        self.assertFalse(r.ok)
        self.assertEqual(r.issues[0].code, "E_UNGROUND")
        self.assertTrue(validate_output("unfact [S1]", LEX, CTX).ok)

    def test_empty_output(self):
        self.assertFalse(validate_output("  \n", LEX).ok)


class Loop(unittest.TestCase):
    def test_self_correct(self):
        outs = iter(["@org:acme_corp purchase @org:beta_ltd [S1]", "@org:acme_corp buyed @org:beta_ltd [S1]"])
        seen = []

        def gen(system, user):
            seen.append(user)
            return next(outs)

        r = self_correct(gen, CTX)
        self.assertTrue(r.ok)
        self.assertEqual(len(seen), 2)
        self.assertIn("E_SYN", seen[1])

    def test_prompt_compact(self):
        p = compile_prompt(LEX)
        self.assertIn("unfact", p)
        self.assertLess(len(p), 1800)


class Gbnf(unittest.TestCase):
    def test_in_sync(self):
        got = OUT_PATH.read_bytes().decode("utf-8").replace("\r\n", "\n")
        self.assertEqual(got, build_gbnf(LEX))

    def test_generated_sentences_validate(self):
        """Every sentence the grammar shape can produce must pass the validator."""
        adjs = ["", "goodful ", "plusunlowful ", "doubleplusfastful "]
        for a, adv, v, o in itertools.product(adjs, ["", "slowwise ", "unclearwise "], ["say", "unsay", "buyed"], ["groups", "@date:2020"]):
            ln = f"{a}team {adv}{v} {a}{o} [S3]"
            self.assertEqual(codes(ln), set(), ln)

    def test_rules_present(self):
        g = build_gbnf(LEX)
        for needle in ['"unfact "', '"ful"', '"wise"', '"buy"', "root ::="]:
            self.assertIn(needle, g)


if __name__ == "__main__":
    unittest.main()
