#!/usr/bin/env python3
"""Expand every spintax combination in one email and check each one. Stdlib only, no network, reads one file.

  python3 -I check_spintax.py email.txt --syntax plusvibe
  python3 -I check_spintax.py email.txt --syntax single --max-words 80

--syntax plusvibe : {{random|a|b|c}}   (variables like {{first_name}} are left alone)
--syntax single   : {a|b|c}            (SmartLead, Instantly; variables are {{name}})

Nested spintax is supported. Prints the number of combinations, then for every combination: dashes (em, en,
double hyphen), exclamation marks, more than one question mark, doubled spaces, and a word count over --max-words.
Exits 1 if anything is flagged. If there are more than --limit combinations it checks a random sample and says so.
"""
import argparse
import itertools
import random
import re
import sys

DASHES = ("\u2014", "\u2013", "--")


VAR = re.compile(r"\{\{(?!random\|)[^{}]*\}\}")


def _seq(s, i, op, cl, nested):
    """Parse from i. Returns (segments, new_i). Stops at | or the close token when nested."""
    segs, buf = [], ""
    while i < len(s):
        if nested and (s.startswith(cl, i) or s[i] == "|"):
            break
        if s.startswith(op, i):
            if buf:
                segs.append(buf)
                buf = ""
            i += len(op)
            opts = []
            while True:
                o, i = _seq(s, i, op, cl, True)
                opts.append(o)
                if i >= len(s):
                    sys.exit("Unbalanced braces: a spintax block never closes.")
                if s[i] == "|":
                    i += 1
                    continue
                i += len(cl)
                break
            segs.append(opts)
        else:
            buf += s[i]
            i += 1
    if buf:
        segs.append(buf)
    return segs, i


def parse(text, syntax):
    """Return (segments, variables). Variables like {{first_name}} are protected and restored on output."""
    vars_ = []

    def keep(m):
        vars_.append(m.group(0))
        return f"\x00{len(vars_) - 1}\x00"

    text = VAR.sub(keep, text)
    op, cl = ("{{random|", "}}") if syntax == "plusvibe" else ("{", "}")
    segs, i = _seq(text, 0, op, cl, False)
    if i < len(text) or (syntax == "single" and text.count("{") != text.count("}")) or (syntax == "plusvibe" and "}}" in re.sub(r"\{\{random\|", "", text) and False):
        sys.exit("Unbalanced braces.")
    return segs, vars_


def restore(t, vars_):
    return re.sub("\x00(\\d+)\x00", lambda m: vars_[int(m.group(1))], t)


def count(segs):
    n = 1
    for s in segs:
        if isinstance(s, list):
            n *= sum(count(o) for o in s)
    return n


def expand(segs):
    parts = []
    for s in segs:
        if isinstance(s, str):
            parts.append([s])
        else:
            opts = []
            for o in s:
                opts.extend(expand(o))
            parts.append(opts)
    for combo in itertools.product(*parts):
        yield "".join(combo)


def pick(segs, rnd):
    res = ""
    for s in segs:
        res += s if isinstance(s, str) else pick(rnd.choice(s), rnd)
    return res


def issues(t, max_words):
    found = []
    flat = re.sub(r"\{\{[^}]*\}\}", "word", t)
    if any(d in t for d in DASHES):
        found.append("dash")
    if "!" in t:
        found.append("exclamation mark")
    if t.count("?") > 1:
        found.append("more than one question mark")
    if re.search(r"[^\S\n]{2,}", t):
        found.append("double space")
    if max_words and len(flat.split()) > max_words:
        found.append(f"over {max_words} words")
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--syntax", choices=["plusvibe", "single"], required=True)
    ap.add_argument("--max-words", type=int, default=0)
    ap.add_argument("--limit", type=int, default=5000)
    ap.add_argument("--show", type=int, default=3, help="print this many example combinations")
    a = ap.parse_args()
    text = open(a.file, encoding="utf-8").read()
    segs, vars_ = parse(text, a.syntax)
    n = count(segs)
    print(f"Combinations: {n}")
    if n <= a.limit:
        combos = [restore(c, vars_) for c in expand(segs)]
    else:
        rnd = random.Random(1)
        combos = [restore(pick(segs, rnd), vars_) for _ in range(a.limit)]
        print(f"More than {a.limit} combinations, checking a random sample of {a.limit}.")
    bad = {}
    for c in combos:
        for p in issues(c, a.max_words):
            bad.setdefault(p, []).append(c)
    for c in combos[: a.show]:
        print("\n--- example ---\n" + c.strip())
    if bad:
        print("\nFLAGGED:")
        for p, cs in bad.items():
            print(f"- {p}: {len(cs)} combination(s). First one:\n{cs[0].strip()}\n")
        sys.exit(1)
    print("\nAll checked combinations clean (dashes, exclamation marks, question marks, spacing" + (", word count" if a.max_words else "") + "). You still read a few for sense.")


if __name__ == "__main__":
    main()
