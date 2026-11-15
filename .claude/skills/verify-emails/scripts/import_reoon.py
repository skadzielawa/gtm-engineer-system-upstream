#!/usr/bin/env python3
"""Merge a Reoon bulk-verification download into your contacts CSV. Stdlib only, no network, writes one NEW file.

  python3 -I import_reoon.py contacts.csv reoon-results.csv

Reoon (https://www.reoon.com/email-verifier/) is verified in its web app: you upload your contacts CSV, then
download the results. This script does the next step: it adds our `email_status` column to your contacts file so
the rest of the flow (send list, suppressions) works the same as with ZeroBounce.

It finds the email column and the status column in the Reoon file by name (any column whose name contains
"email" and any column whose name contains "status"). If your download uses other names, pass
--email-col and --status-col. It prints every distinct Reoon status it saw, so you can check the mapping.

Mapping (Reoon status -> email_status):
  safe, valid                                  -> verified
  catch-all, catch_all, accept-all             -> catch-all
  role, role account, inbox full, unknown      -> risky
  invalid, disposable, spamtrap, spam trap,
  disabled                                     -> invalid
  anything else                                -> risky (never verified by accident)

Only `verified` goes in the send list. Catch-all and risky stay out of the first send.
This script was written from Reoon's public status list and tested on invented files only. Check the printed
status counts against what Reoon shows you before you trust the send list.
"""
import argparse
import csv
import datetime
import os
import sys

MAP = {
    "safe": "verified", "valid": "verified",
    "catch-all": "catch-all", "catch_all": "catch-all", "catchall": "catch-all", "accept-all": "catch-all",
    "role": "risky", "role account": "risky", "role_account": "risky", "inbox full": "risky", "inbox_full": "risky",
    "unknown": "risky",
    "invalid": "invalid", "disposable": "invalid", "spamtrap": "invalid", "spam trap": "invalid",
    "spam_trap": "invalid", "disabled": "invalid",
}


def find_col(fields, word, given):
    if given:
        if given not in fields:
            sys.exit(f"Column '{given}' not found. Columns are: {fields}")
        return given
    hits = [f for f in fields if word in f.lower()]
    if not hits:
        sys.exit(f"No column containing '{word}' in {fields}. Pass it with --{word}-col.")
    return hits[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("contacts")
    ap.add_argument("reoon")
    ap.add_argument("--email-col", default="email", help="email column in YOUR contacts file (default: email)")
    ap.add_argument("--reoon-email-col", default=None)
    ap.add_argument("--status-col", default=None)
    a = ap.parse_args()

    out = os.path.splitext(a.contacts)[0] + "-verified.csv"
    if os.path.exists(out):
        sys.exit(f"{out} already exists. I will not overwrite it.")

    with open(a.reoon, newline="", encoding="utf-8-sig") as f:
        rr = list(csv.DictReader(f))
    if not rr:
        sys.exit("The Reoon file has no rows.")
    rf = list(rr[0].keys())
    ecol = find_col(rf, "email", a.reoon_email_col)
    scol = find_col(rf, "status", a.status_col)
    seen = {}
    status_by_email = {}
    for r in rr:
        e = (r.get(ecol) or "").strip().lower()
        s = (r.get(scol) or "").strip().lower()
        if e:
            status_by_email[e] = s
            seen[s] = seen.get(s, 0) + 1
    print("Reoon statuses seen:", ", ".join(f"{k or '(blank)'}={v}" for k, v in sorted(seen.items())))

    with open(a.contacts, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fields = list(reader.fieldnames or [])
    if a.email_col not in fields:
        sys.exit(f"'{a.email_col}' not in your contacts file. Columns are: {fields}")

    today = datetime.date.today().isoformat()
    counts = {}
    for r in rows:
        e = (r.get(a.email_col) or "").strip().lower()
        if e in status_by_email:
            r["email_status"] = MAP.get(status_by_email[e], "risky")
            r["verifier_detail"] = "reoon:" + status_by_email[e]
            r["verified_on"] = today
        else:
            r["email_status"] = "unverified"
            r["verifier_detail"] = "not in the reoon file"
            r["verified_on"] = ""
        counts[r["email_status"]] = counts.get(r["email_status"], 0) + 1
    for extra in ("email_status", "verified_on", "verifier_detail"):
        if extra not in fields:
            fields.append(extra)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print("Result:", ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    print(f"Wrote {out}")
    print("Send list = rows with email_status 'verified' only. Keep catch-all and risky out of the first send.")


if __name__ == "__main__":
    main()
