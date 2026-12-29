"""Real-engine check: llama.cpp must accept constraints.gbnf and emit validator-clean lines.

Auto-skips unless llama.cpp + a GGUF are found: set LLAMA_COMPLETION / LLAMA_MODEL, or place them
under .tools/ (see docs/ROADMAP.md). Any tiny model works: the grammar, not the model, shapes output.
"""
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from newspeak_guard import Lexicon, parse_line
from newspeak_guard.export_gbnf import OUT_PATH

LEX = Lexicon.load()
EXE = Path(os.environ.get("LLAMA_COMPLETION", ROOT / ".tools/llama/llama-completion.exe"))
MODEL = Path(os.environ.get("LLAMA_MODEL", ROOT / ".tools/stories260K.gguf"))


@unittest.skipUnless(EXE.exists() and MODEL.exists(), "llama.cpp or model not available")
class LlamaCpp(unittest.TestCase):
    def run_seed(self, seed: int, temp: str = "1.0") -> str:
        r = subprocess.run(
            [str(EXE), "-m", str(MODEL), "--grammar-file", str(OUT_PATH), "-n", "200",
             "-s", str(seed), "--temp", temp, "-p", "x", "--no-display-prompt"],
            capture_output=True, text=True, timeout=120, encoding="utf-8", errors="replace",
        )
        self.assertEqual(r.returncode, 0, r.stderr[-500:])
        self.assertNotIn("error", r.stderr.lower().split("sampler")[0].replace("no error", ""))
        return r.stdout

    def test_outputs_are_valid(self):
        total = 0
        for seed in range(1, 9):
            lines = [l for l in self.run_seed(seed).splitlines() if l.strip()][:-1]  # last is cut by -n
            for ln in lines:
                total += 1
                self.assertEqual(parse_line(ln, LEX)[1], [], f"seed {seed}: {ln!r}")
        self.assertGreater(total, 8, "engine produced too few complete lines")


if __name__ == "__main__":
    unittest.main()
