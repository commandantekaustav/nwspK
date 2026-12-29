"""Round-trip losslessness tests and benchmark for newspeak_codec."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

_PKG_ROOT = str(Path(__file__).resolve().parent.parent)
if _PKG_ROOT not in sys.path:
    sys.path.insert(0, _PKG_ROOT)

from newspeak_codec import Codebook, NewspeakCodec, get_tokenizer


class TestNewspeakCodec(unittest.TestCase):
    def setUp(self) -> None:
        self.tok = get_tokenizer("fallback")
        self.codec = NewspeakCodec(tokenizer=self.tok)

    def _assert_lossless(self, text: str) -> None:
        enc, report = self.codec.encode_with_report(text)
        dec = self.codec.decode(enc)
        self.assertEqual(text, dec, f"Text mismatch!\nEncoded: {enc!r}")
        self.assertTrue(report.exact_text_match)
        self.assertTrue(report.exact_token_match)

    def test_basic_newspeak_rules(self) -> None:
        self._assert_lossless(
            "It is very good and extremely useful to speak speedwise, not bad, "
            "because careful thoughtfulness should be preserved."
        )

    def test_reserved_marker_escaping(self) -> None:
        self._assert_lossless(
            "Literal markers: \\ §0 §d0 ¬ + ++ ~f ~w ⟦d0=foo⟧ \\S \\N \\L \\R \\P \\T"
        )

    def test_static_codebook_phrases(self) -> None:
        self._assert_lossless(
            "It is important to note that in order to achieve clarity, for example, "
            "there is no reason it cannot be done as a result of careful analysis."
        )

    def test_delta_macro_compression_on_repetitive_prompt(self) -> None:
        text = (
            "According to the Records Department at the Ministry of Truth, "
            "every historical document at the Ministry of Truth must be verified. "
            "It is important to note that the Records Department at the Ministry of Truth "
            "will be very careful and extremely thorough. In order to ensure accuracy, "
            "do not alter anything unless directed by the Records Department at the Ministry of Truth."
        )
        enc, report = self.codec.encode_with_report(text)
        self.assertTrue(report.exact_text_match)
        self.assertTrue(report.exact_token_match)
        self.assertGreater(report.delta_macros_added, 0)
        self.assertGreater(report.byte_savings_pct, 15.0)

    def test_trained_codebook_roundtrip(self) -> None:
        corpus = [
            "System instruction: always answer concisely and accurately using verified facts.",
            "System instruction: always answer concisely and accurately without speculation.",
        ] * 5
        cb = Codebook.train(corpus, max_entries=16, min_count=2)
        codec = NewspeakCodec(codebook=cb, tokenizer=self.tok)
        enc, report = codec.encode_with_report(corpus[0])
        self.assertTrue(report.exact_text_match)
        self.assertTrue(report.exact_token_match)
        self.assertLess(len(enc), len(corpus[0]))


if __name__ == "__main__":
    unittest.main()
