"""Newspeak-CNL validator: closed lexicon, regular affixes, rigid SVO + [Sn].

Line form:  NP [ADV] VERB NP [Sn]     |     unfact [Sn]
  NP   = ADJ{0,max_adj} (NOUN[s] | @type:value)
  ADJ  = [plus|doubleplus][un]MOD+ful      ADV = [plus|doubleplus][un]MOD+wise
  VERB = [un]ROOT[ed]
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

LEX_PATH = Path(__file__).with_name("lexicon.json")
_INTENS = ("", "doubleplus", "plus")
_SUFFIX = ("", "ful", "wise", "ed", "s")
SRC_RE = re.compile(r"^\[(S\d{1,3})\]$")  # bounded: stops digit loops in weak models
ENT_RE = re.compile(r"^@([a-z]+):([a-z0-9_]{1,40})$")
_BODY_RE = re.compile(r"^[a-z0-9_@: ]*$")


@dataclass(frozen=True)
class Issue:
    code: str  # E_CHAR E_UNK E_SYN E_AFFIX E_SRC E_ORDER E_AMBIG E_CASE E_UNGROUND
    msg: str
    token: str = ""
    line: int = 0

    def __str__(self) -> str:
        t = f" '{self.token}'" if self.token else ""
        return f"L{self.line} {self.code}{t}: {self.msg}"


@dataclass(frozen=True)
class Lexicon:
    nouns: frozenset
    verbs: frozenset
    modifiers: frozenset
    entity_types: frozenset
    null_token: str = "unfact"
    max_adj: int = 2
    banned: dict = field(default_factory=dict)

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "Lexicon":
        d = json.loads(Path(path or LEX_PATH).read_text(encoding="utf-8"))
        return cls(
            nouns=frozenset(d["nouns"]),
            verbs=frozenset(d["verbs"]),
            modifiers=frozenset(d["modifiers"]),
            entity_types=frozenset(d["entity_types"]),
            null_token=d.get("null_token", "unfact"),
            max_adj=d.get("max_adj", 2),
            banned=dict(d.get("banned", {})),
        )


@dataclass(frozen=True)
class Statement:
    """One validated claim. `null` => `unfact [Sn]` (no evidence)."""
    source: str
    subject: tuple = ()
    adverb: str = ""
    verb: str = ""
    object: tuple = ()
    null: bool = False
    line: int = 0

    @property
    def text(self) -> str:
        if self.null:
            return f"unfact [{self.source}]"
        parts = [*self.subject, *([self.adverb] if self.adverb else []), self.verb, *self.object]
        return " ".join(parts) + f" [{self.source}]"

    @property
    def entities(self) -> list:
        return [ENT_RE.match(t).groups() for t in (*self.subject, *self.object) if ENT_RE.match(t)]


def _splits(tok: str):
    for i in _INTENS:
        if not tok.startswith(i):
            continue
        r1 = tok[len(i):]
        for n in ("", "un"):
            if not r1.startswith(n):
                continue
            r2 = r1[len(n):]
            for s in _SUFFIX:
                if s and not r2.endswith(s):
                    continue
                root = r2[: len(r2) - len(s)] if s else r2
                if root:
                    yield i, n, root, s


def classify(tok: str, lex: Lexicon) -> tuple[set, Optional[Issue]]:
    """Return (pos-set, issue). pos in {null, ent, noun, verb, adj, adv}."""
    if tok == lex.null_token:
        return {"null"}, None
    m = ENT_RE.match(tok)
    if m:
        if m.group(1) in lex.entity_types:
            return {"ent"}, None
        return set(), Issue("E_UNK", f"entity type '{m.group(1)}' not in {sorted(lex.entity_types)}", tok)
    if tok in lex.banned:
        return set(), Issue("E_SYN", f"banned; use: {lex.banned[tok]}", tok)
    if "unun" in tok:
        return set(), Issue("E_AFFIX", "double negation", tok)
    pos: set = set()
    bad = ""
    for i, n, root, s in _splits(tok):
        if root in lex.nouns:
            if not i and not n and s in ("", "s"):
                pos.add("noun")
            else:
                bad = bad or f"noun '{root}' takes only -s"
        if root in lex.verbs:
            if not i and s in ("", "ed"):
                pos.add("verb")
            else:
                bad = bad or f"verb '{root}' takes only un-/-ed"
        if root in lex.modifiers:
            if s == "ful":
                pos.add("adj")
            elif s == "wise":
                pos.add("adv")
            else:
                bad = bad or f"modifier '{root}' needs -ful/-wise"
    if pos:
        return pos, None
    if bad:
        return set(), Issue("E_AFFIX", bad, tok)
    for _, _, root, _ in _splits(tok):
        if root in lex.banned:
            return set(), Issue("E_SYN", f"banned root '{root}'; use: {lex.banned[root]}", tok)
    return set(), Issue("E_UNK", "not in lexicon", tok)


def parse_line(line: str, lex: Lexicon, n: int = 1) -> tuple[Optional[Statement], list]:
    """Validate one line. Returns (Statement|None, issues)."""
    line = line.strip()
    toks = line.split()
    if not toks:
        return None, [Issue("E_ORDER", "empty", line=n)]
    last = toks[-1]
    m = SRC_RE.match(last)
    if not m:
        why = "malformed source; use [S<digits>]" if "[" in line or "]" in line else "missing [Sn] source"
        return None, [Issue("E_SRC", why, last, n)]
    src, body = m.group(1), toks[:-1]
    text = " ".join(body)
    if not _BODY_RE.match(text):
        if text != text.lower():
            return None, [Issue("E_CASE", "lowercase only", line=n)]
        return None, [Issue("E_CHAR", "no punctuation; one statement per line", line=n)]
    if not body:
        return None, [Issue("E_ORDER", "expect: NP [ADV] VERB NP [Sn] | unfact [Sn]", line=n)]

    pos, issues = [], []
    for t in body:
        p, iss = classify(t, lex)
        pos.append(p)
        if iss:
            issues.append(Issue(iss.code, iss.msg, iss.token, n))
    if issues:
        return None, issues

    if body == [lex.null_token]:
        return Statement(source=src, null=True, line=n), []

    def np(i: int) -> Optional[int]:
        k = 0
        while i < len(pos) and "adj" in pos[i] and k < lex.max_adj:
            i, k = i + 1, k + 1
        return i + 1 if i < len(pos) and pos[i] & {"noun", "ent"} else None

    shape = "expect: [ADJ] NOUN [ADV] VERB [ADJ] NOUN [Sn]"
    a = np(0)
    if a is None:
        return None, [Issue("E_ORDER", f"bad subject; {shape}", body[0], n)]
    b = a + 1 if a < len(pos) and "adv" in pos[a] else a
    if b >= len(pos) or "verb" not in pos[b]:
        return None, [Issue("E_ORDER", f"verb missing/misplaced; {shape}", body[min(b, len(body) - 1)], n)]
    c = np(b + 1)
    if c is None:
        return None, [Issue("E_ORDER", f"bad object; {shape}", body[min(b + 1, len(body) - 1)], n)]
    if c != len(body):
        return None, [Issue("E_AMBIG", "extra tokens; one clause per line", body[c], n)]
    return Statement(
        source=src,
        subject=tuple(body[:a]),
        adverb=body[a] if b > a else "",
        verb=body[b],
        object=tuple(body[b + 1:]),
        line=n,
    ), []


def validate_text(text: str, lex: Optional[Lexicon] = None) -> tuple[list, list]:
    """Validate multi-line output. Returns (statements, issues)."""
    lex = lex or Lexicon.load()
    stmts, issues = [], []
    lines = [(i, l) for i, l in enumerate(text.splitlines(), 1) if l.strip()]
    if not lines:
        return [], [Issue("E_ORDER", "no statements; output unfact [Sn] if no evidence")]
    for i, l in lines:
        s, iss = parse_line(l, lex, i)
        if s:
            stmts.append(s)
        issues.extend(iss)
    return stmts, issues
