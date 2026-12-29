"""Generate constraints.gbnf from lexicon.json.  Usage: python -m newspeak_guard.export_gbnf [--check]"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

from .grammar import Lexicon

OUT_PATH = Path(__file__).with_name("constraints.gbnf")


def _alt(words) -> str:
    return "(" + " | ".join(f'"{w}"' for w in sorted(words)) + ")"


def build_gbnf(lex: Optional[Lexicon] = None) -> str:
    lex = lex or Lexicon.load()
    rules = [
        "# AUTO-GENERATED from lexicon.json by export_gbnf.py. Do not edit.",
        "root ::= line+",
        'line ::= (fact | nul) "\\n"',
        'fact ::= np " " (adv " ")? verb " " np " " src',
        f'nul ::= "{lex.null_token} " src',
        f'np ::= (adj " "){{0,{lex.max_adj}}} head',
        "head ::= noun | ent",
        'adj ::= intens? neg? mod "ful"',
        'adv ::= intens? neg? mod "wise"',
        'intens ::= "doubleplus" | "plus"',
        'neg ::= "un"',
        'verb ::= neg? vroot "ed"?',
        'noun ::= nroot "s"?',
        'ent ::= "@" etype ":" [a-z0-9_]{1,40}',
        'src ::= "[S" [0-9]{1,3} "]"',
        f"mod ::= {_alt(lex.modifiers)}",
        f"vroot ::= {_alt(lex.verbs)}",
        f"nroot ::= {_alt(lex.nouns)}",
        f"etype ::= {_alt(lex.entity_types)}",
    ]
    return "\n".join(rules) + "\n"


def main(argv: Optional[list] = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    text = build_gbnf()
    if "--check" in argv:
        ok = OUT_PATH.exists() and OUT_PATH.read_bytes().decode("utf-8").replace("\r\n", "\n") == text
        print("in sync" if ok else "OUT OF SYNC: run export_gbnf")
        return 0 if ok else 1
    OUT_PATH.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {OUT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
