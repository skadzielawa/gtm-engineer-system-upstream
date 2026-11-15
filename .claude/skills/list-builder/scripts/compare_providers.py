#!/usr/bin/env python3
"""Compare two data providers on the SAME sample, to choose one provider or a waterfall.

Makes no network calls and spends nothing. It only reads CSV files you already exported.

  python3 -I compare_providers.py --a provider_a.csv --b provider_b.csv --key domain
  python3 -I compare_providers.py --a a.csv --b b.csv --key domain --fields employee_count,linkedin_url
  python3 -I compare_providers.py --a a.csv --b b.csv --key linkedin_url --fields email --cost-a 0.05 --cost-b 0.03
  python3 -I compare_providers.py --a a.csv --b b.csv --key domain --truth hand_checked.csv --out report.md

Both files need the same key column (the thing you looked up, for example domain or linkedin_url).
Use --truth for a small hand-checked file (same key, the correct values) to measure accuracy.
It prints markdown. --out writes a NEW file and never overwrites one.
"""
import argparse
import csv
import os
import re
import sys


def norm_key(v):
    v = (v or "").strip().lower()
    v = re.sub(r"^https?://", "", v)
    v = re.sub(r"^www\.", "", v)
    return v.rstrip("/")


def norm_val(v):
    v = (v or "").strip().lower()
    if v.startswith("http") or v.startswith("www."):
        return norm_key(v)
    return re.sub(r"\s+", " ", v)


def load(path, key):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit(f"{path} has no rows")
    if key not in rows[0]:
        sys.exit(f"{path} has no '{key}' column. Columns: {list(rows[0].keys())}")
    out = {}
    for r in rows:
        k = norm_key(r.get(key))
        if k:
            out[k] = r
    return out, list(rows[0].keys())


def has(row, field):
    return bool(row) and bool((row.get(field) or "").strip())


def pct(n, d):
    return f"{(100.0 * n / d):.0f}%" if d else "n/a"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--a", required=True, help="provider A output CSV")
    ap.add_argument("--b", required=True, help="provider B output CSV")
    ap.add_argument("--key", required=True, help="column both files share, the thing you looked up")
    ap.add_argument("--fields", help="comma separated columns to compare (default: all shared columns)")
    ap.add_argument("--inputs", help="optional CSV of ALL the inputs you tried (same key), so misses count")
    ap.add_argument("--truth", help="optional hand-checked CSV with the correct values")
    ap.add_argument("--cost-a", type=float, default=None, help="cost per lookup for A")
    ap.add_argument("--cost-b", type=float, default=None, help="cost per lookup for B")
    ap.add_argument("--out", help="write the report to a NEW file")
    args = ap.parse_args()

    A, cols_a = load(args.a, args.key)
    B, cols_b = load(args.b, args.key)
    inputs = set(A) | set(B)
    if args.inputs:
        I, _ = load(args.inputs, args.key)
        inputs |= set(I)
    n = len(inputs)
    if args.fields:
        fields = [f.strip() for f in args.fields.split(",") if f.strip()]
    else:
        fields = [c for c in cols_a if c in cols_b and c != args.key]
    for f in fields:
        if f not in cols_a or f not in cols_b:
            sys.exit(f"Field '{f}' must be a column in both files")
    truth = None
    if args.truth:
        truth, tcols = load(args.truth, args.key)

    lines = []
    w = lines.append
    w(f"# Provider comparison on {n} inputs\n")
    w(f"A = `{os.path.basename(args.a)}`, B = `{os.path.basename(args.b)}`, key = `{args.key}`.\n")

    # Row-level: a row counts as found if any compared field is filled
    def row_found(P, k):
        return any(has(P.get(k), f) for f in fields)

    fa = sum(1 for k in inputs if row_found(A, k))
    fb = sum(1 for k in inputs if row_found(B, k))
    only_a = sum(1 for k in inputs if row_found(A, k) and not row_found(B, k))
    only_b = sum(1 for k in inputs if row_found(B, k) and not row_found(A, k))
    both = sum(1 for k in inputs if row_found(A, k) and row_found(B, k))
    union = fa + only_b
    w("## Row coverage (at least one compared field filled)\n")
    w("| | Found | Coverage |\n|---|---|---|")
    w(f"| A alone | {fa} | {pct(fa, n)} |")
    w(f"| B alone | {fb} | {pct(fb, n)} |")
    w(f"| Both found something | {both} | {pct(both, n)} |")
    w(f"| Only A | {only_a} | {pct(only_a, n)} |")
    w(f"| Only B | {only_b} | {pct(only_b, n)} |")
    w(f"| **Waterfall A then B** | {union} | **{pct(union, n)}** |")
    w(f"| Waterfall B then A | {fb + only_a} | {pct(fb + only_a, n)} |\n")
    w(f"Adding B after A gains **{only_b}** rows ({pct(only_b, n)} of the sample). Adding A after B gains {only_a}.\n")

    w("## Per field\n")
    w("| Field | A fills | B fills | Both | Agree when both | Waterfall fills |\n|---|---|---|---|---|---|")
    disagreements = []
    for f in fields:
        a_f = {k for k in inputs if has(A.get(k), f)}
        b_f = {k for k in inputs if has(B.get(k), f)}
        both_f = a_f & b_f
        agree = 0
        for k in both_f:
            if norm_val(A[k].get(f)) == norm_val(B[k].get(f)):
                agree += 1
            else:
                disagreements.append((k, f, A[k].get(f), B[k].get(f)))
        w(f"| {f} | {len(a_f)} ({pct(len(a_f), n)}) | {len(b_f)} ({pct(len(b_f), n)}) | {len(both_f)} | {pct(agree, len(both_f))} | {len(a_f | b_f)} ({pct(len(a_f | b_f), n)}) |")
    w("")
    if disagreements:
        w("## Disagreements (check these by hand, first 10)\n")
        w("| Key | Field | A says | B says |\n|---|---|---|---|")
        for k, f, av, bv in disagreements[:10]:
            w(f"| {k} | {f} | {av} | {bv} |")
        w("")

    if truth:
        w("## Accuracy against your hand-checked rows\n")
        w("| Provider | Rows checked | Values given | Correct | Accuracy of what it gave | Correct out of all checked |\n|---|---|---|---|---|---|")
        for name, P in (("A", A), ("B", B)):
            checked = given = correct = 0
            for k, trow in truth.items():
                for f in fields:
                    if not has(trow, f):
                        continue
                    checked += 1
                    if has(P.get(k), f):
                        given += 1
                        if norm_val(P[k][f]) == norm_val(trow[f]):
                            correct += 1
            w(f"| {name} | {checked} | {given} | {correct} | {pct(correct, given)} | {pct(correct, checked)} |")
        w("")

    if args.cost_a is not None or args.cost_b is not None:
        ca = args.cost_a or 0.0
        cb = args.cost_b or 0.0
        w("## Cost\n")
        w("Per lookup costs you gave. Check each tool's real pricing, they change.\n")
        w("| Plan | Lookups | Cost | Rows found | Cost per found row |\n|---|---|---|---|---|")
        cost_a_all = n * ca
        cost_b_all = n * cb
        cost_wf = n * ca + (n - fa) * cb
        def per(c, f):
            return f"{c / f:.3f}" if f else "n/a"
        w(f"| A alone | {n} | {cost_a_all:.2f} | {fa} | {per(cost_a_all, fa)} |")
        w(f"| B alone | {n} | {cost_b_all:.2f} | {fb} | {per(cost_b_all, fb)} |")
        w(f"| Waterfall (B only on A's misses) | {n} A + {n - fa} B | {cost_wf:.2f} | {union} | {per(cost_wf, union)} |")
        extra_cost = (n - fa) * cb
        w(f"\nThe extra rows from adding B cost {extra_cost:.2f} for {only_b} more found rows (about {per(extra_cost, only_b)} per extra row).\n")

    w("## How to read this\n")
    w("- If a waterfall adds few rows, one provider is enough and cheaper.")
    w("- If providers disagree a lot, trust neither until you hand-check the disagreements.")
    w("- A small sample (5 to 10 rows) only tells you the direction. Repeat on a second sample before you commit.")
    w("- Do not treat a vendor's own benchmark as proof. This comparison on your own ICP is the proof.")

    text = "\n".join(lines) + "\n"
    print(text)
    if args.out:
        if os.path.exists(args.out):
            sys.exit(f"{args.out} already exists. I will not overwrite it.")
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
