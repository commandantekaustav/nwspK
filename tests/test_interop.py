"""Guard <-> codec interop: guard text never collides with codec markers and survives the codec."""
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "newspeak-codec"))
sys.path.insert(0, str(ROOT / "tests"))

from gbnf_matcher import Grammar
from newspeak_codec import NewspeakCodec, get_tokenizer
from newspeak_guard import Lexicon, parse_line, validate_output
from newspeak_guard.export_gbnf import build_gbnf

LEX = Lexicon.load()


class Interop(unittest.TestCase):
    def test_guard_text_roundtrips_through_codec(self):
        codec = NewspeakCodec(tokenizer=get_tokenizer("fallback"))
        g, rng = Grammar(build_gbnf(LEX)), random.Random(5)
        for _ in range(300):
            text = "".join(g.sample(rng, "line", cap=2) for _ in range(rng.randint(1, 4)))
            self.assertEqual(codec.decode(codec.encode(text)), text, text)

    def test_guard_rejects_codec_markers(self):
        for marker in ["§0", "¬", "⟦d0=x⟧", "~f", "++", "\\S"]:
            line = f"team say {marker} [S1]"
            self.assertTrue(parse_line(line, LEX)[1], marker)

    def test_encoded_text_is_not_valid_cnl(self):
        codec = NewspeakCodec(tokenizer=get_tokenizer("fallback"))
        enc = codec.encode("it is very important to note that team say team [S1]")
        self.assertFalse(validate_output(enc, LEX).ok)


if __name__ == "__main__":
    unittest.main()
