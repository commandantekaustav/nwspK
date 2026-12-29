"""Tiny GBNF interpreter (subset used by constraints.gbnf): match + random sampling.

Supports: rules, literals, [classes], ( ) groups, |, ? * + {m} {m,n}, rule refs, # comments.
Also lints llama.cpp-specific constraints (rule names are [a-z0-9-]).
"""
from __future__ import annotations

import random
import re
from typing import Optional

INF = 10**9


class GbnfError(ValueError):
    pass


class Grammar:
    def __init__(self, text: str):
        self.rules: dict = {}
        for raw in text.splitlines():
            line = raw.split("#", 1)[0].strip()  # no '#' inside our literals
            if not line:
                continue
            m = re.match(r"^([A-Za-z0-9_-]+)\s*::=\s*(.*)$", line)
            if not m:
                raise GbnfError(f"bad line: {raw!r}")
            name = m.group(1)
            if not re.fullmatch(r"[a-z0-9-]+", name):
                raise GbnfError(f"llama.cpp rule names must match [a-z0-9-]: {name}")
            self.rules[name], rest = self._alt(m.group(2), 0)
            if rest.strip():
                raise GbnfError(f"trailing text in {name}: {rest!r}")
        if "root" not in self.rules:
            raise GbnfError("no root rule")
        self._check_refs(self.rules)

    # ---- parsing ----
    def _alt(self, s: str, i: int):
        alts = []
        seq, i = self._seq(s, i)
        alts.append(seq)
        while True:
            i = self._ws(s, i)
            if i < len(s) and s[i] == "|":
                seq, i = self._seq(s, i + 1)
                alts.append(seq)
            else:
                break
        node = ("alt", alts) if len(alts) > 1 else alts[0]
        return node, s[i:]

    @staticmethod
    def _ws(s, i):
        while i < len(s) and s[i].isspace():
            i += 1
        return i

    def _seq(self, s: str, i: int):
        items = []
        while True:
            i = self._ws(s, i)
            if i >= len(s) or s[i] in "|)":
                break
            atom, i = self._atom(s, i)
            atom, i = self._postfix(atom, s, i)
            items.append(atom)
        return ("seq", items), i

    def _atom(self, s, i):
        c = s[i]
        if c == '"':
            j, out = i + 1, []
            while s[j] != '"':
                if s[j] == "\\":
                    out.append({"n": "\n", "t": "\t", '"': '"', "\\": "\\"}[s[j + 1]])
                    j += 2
                else:
                    out.append(s[j])
                    j += 1
            return ("lit", "".join(out)), j + 1
        if c == "[":
            j = s.index("]", i + 1)
            body, neg = s[i + 1:j], False
            if body.startswith("^"):
                neg, body = True, body[1:]
            ranges, k = [], 0
            while k < len(body):
                if k + 2 < len(body) and body[k + 1] == "-":
                    ranges.append((body[k], body[k + 2]))
                    k += 3
                else:
                    ranges.append((body[k], body[k]))
                    k += 1
            return ("class", neg, ranges), j + 1
        if c == "(":
            node, rest = self._alt(s, i + 1)
            consumed = len(s) - len(rest)
            j = self._ws(s, consumed)
            if j >= len(s) or s[j] != ")":
                raise GbnfError("unclosed (")
            return node, j + 1
        m = re.compile(r"[A-Za-z0-9_-]+").match(s, i)
        if not m:
            raise GbnfError(f"unexpected {s[i:i + 10]!r}")
        return ("ref", m.group(0)), m.end()

    def _postfix(self, atom, s, i):
        while i < len(s):
            c = s[i]
            if c in "?*+":
                lo, hi = {"?": (0, 1), "*": (0, INF), "+": (1, INF)}[c]
                atom, i = ("rep", atom, lo, hi), i + 1
            elif c == "{":
                j = s.index("}", i)
                parts = s[i + 1:j].split(",")
                lo = int(parts[0] or 0)
                hi = lo if len(parts) == 1 else (int(parts[1]) if parts[1] else INF)
                atom, i = ("rep", atom, lo, hi), j + 1
            else:
                break
        return atom, i

    def _check_refs(self, rules):
        def walk(n):
            if n[0] == "ref" and n[1] not in rules:
                raise GbnfError(f"undefined rule {n[1]}")
            for ch in n[1:]:
                if isinstance(ch, tuple):
                    walk(ch)
                elif isinstance(ch, list) and ch and isinstance(ch[0], tuple):
                    for x in ch:
                        walk(x)
        for n in rules.values():
            walk(n)

    # ---- matching ----
    def _m(self, n, s, ps):
        k = n[0]
        if k == "lit":
            return {p + len(n[1]) for p in ps if s.startswith(n[1], p)}
        if k == "class":
            _, neg, rg = n
            return {p + 1 for p in ps if p < len(s) and (any(a <= s[p] <= b for a, b in rg) != neg)}
        if k == "ref":
            return self._m(self.rules[n[1]], s, ps)
        if k == "seq":
            for it in n[1]:
                ps = self._m(it, s, ps)
                if not ps:
                    break
            return ps
        if k == "alt":
            out = set()
            for a in n[1]:
                out |= self._m(a, s, ps)
            return out
        if k == "rep":
            _, it, lo, hi = n
            cur, out, cnt = ps, set(), 0
            if lo == 0:
                out |= cur
            while cur and cnt < hi:
                cur = self._m(it, s, cur)
                cnt += 1
                if cnt >= lo:
                    new = cur - out
                    out |= cur
                    if not new:
                        break
                    cur = new
            return out
        raise GbnfError(k)

    def matches(self, s: str, rule: str = "root") -> bool:
        return len(s) in self._m(self.rules[rule], s, {0})

    # ---- sampling ----
    def sample(self, rng: random.Random, rule: str = "root", cap: int = 3) -> str:
        return self._g(self.rules[rule], rng, cap)

    def _g(self, n, rng, cap):
        k = n[0]
        if k == "lit":
            return n[1]
        if k == "class":
            _, neg, rg = n
            if neg:
                return rng.choice([c for c in "abcxyz09 " if not any(a <= c <= b for a, b in rg)])
            a, b = rng.choice(rg)
            return chr(rng.randint(ord(a), ord(b)))
        if k == "ref":
            return self._g(self.rules[n[1]], rng, cap)
        if k == "seq":
            return "".join(self._g(x, rng, cap) for x in n[1])
        if k == "alt":
            return self._g(rng.choice(n[1]), rng, cap)
        _, it, lo, hi = n
        return "".join(self._g(it, rng, cap) for _ in range(rng.randint(lo, min(hi, max(lo, cap)))))
