#!/usr/bin/env python3
"""Find people who appear in TWO OR MORE audience lists (for example "follows Clay AND HubSpot").

Stdlib only, no network, reads only, writes one NEW file. Matches on a key column you choose
(usually a LinkedIn profile URL or an email), normalized so http/https, www and a trailing
slash don't cause a false miss.

  python3 -I match_audiences.py --inputs clay.csv hubspot.csv --key "Linkedin Profile URL" --out sample.csv --limit 200

Prints the row count of each input file and the TOTAL number of people in every file (the
intersection), then writes up to --limit of those matched rows to --out, merging columns from
every file that has them (first file's value wins when both have a non-empty value).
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


def load(path, key):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit(f"{path} has no rows")
    if key not in rows[0]:
        sys.exit(f"{path} has no '{key}' column. Columns found: {list(rows[0].keys())}")
    by_key = {}
    for r in rows:
        k = norm_key(r.get(key))
        if k and k not in by_key:  # first occurrence wins within a file
            by_key[k] = r
    return by_key, len(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inputs", nargs="+", required=True, help="two or more CSV files to match across")
    ap.add_argument("--key", required=True, help="the shared column name, e.g. 'Linkedin Profile URL' or 'Email'")
    ap.add_argument("--out", required=True, help="where to write the matched sample (a NEW file)")
    ap.add_argument("--limit", type=int, default=200, help="max matched rows to write (default 200)")
    args = ap.parse_args()

    if len(args.inputs) < 2:
        sys.exit("Give at least 2 --inputs to find who is in all of them.")
    if os.path.exists(args.out):
        sys.exit(f"{args.out} already exists. I will not overwrite it.")

    tables = []
    for path in args.inputs:
        by_key, n = load(path, args.key)
        print(f"{os.path.basename(path)}: {n} rows, {len(by_key)} with a usable '{args.key}'")
        tables.append(by_key)

    common_keys = set(tables[0])
    for t in tables[1:]:
        common_keys &= set(t)
    print(f"\nIn ALL {len(args.inputs)} files (the real trigger-qualified count): {len(common_keys)}")

    all_fields = []
    for t in tables:
        for row in t.values():
            for f in row.keys():
                if f not in all_fields:
                    all_fields.append(f)
            break

    sample_keys = list(common_keys)[: args.limit]
    out_rows = []
    for k in sample_keys:
        merged = {}
        for t in tables:
            row = t[k]
            for field, val in row.items():
                if val and not merged.get(field):
                    merged[field] = val
        out_rows.append(merged)

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=all_fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(out_rows)
    print(f"\nWrote {len(out_rows)} of {len(common_keys)} matched people to {args.out} (capped at --limit {args.limit}).")
    if len(common_keys) > args.limit:
        print("This is a SAMPLE, not the full list. Review it, then re-run with a higher --limit (or no cap) once you're happy.")


if __name__ == "__main__":
    main()
