#!/usr/bin/env python3
"""Roll up what each client costs to run, from clients/<client>/costs.csv.

Reads files only. No network. Run from the repo root:

  python3 -I scripts/cost_report.py --all                       # every real client
  python3 -I scripts/cost_report.py --client acme-test          # one client
  python3 -I scripts/cost_report.py --all --month 2026-11       # a specific month
  python3 -I scripts/cost_report.py --client acme-test --contacts 800   # adds cost per contact
  python3 -I scripts/cost_report.py --all --include-examples    # include the fictional example clients

costs.csv columns: date,category,tool,description,units,unit_cost,amount,currency,billing,start,end,notes
  billing is one_off, monthly or yearly. amount is used if filled, otherwise units x unit_cost.
  one_off costs count in the month of their date. monthly costs count every month between start and end
  (end blank means still running). yearly costs count as one twelfth a month.
"""
import argparse
import csv
import datetime as dt
import glob
import os
import sys

EXAMPLES = {"example-co", "example-ledger-co", "wrenfield-search", "brightkiln-systems", "marlowe-hale-advisory", "_template"}


def money(v):
    return f"{v:,.2f}"


def amount(r):
    a = (r.get("amount") or "").strip()
    if a:
        return float(a)
    u, c = (r.get("units") or "").strip(), (r.get("unit_cost") or "").strip()
    return float(u) * float(c) if u and c else 0.0


def month_bounds(m):
    y, mo = map(int, m.split("-"))
    start = dt.date(y, mo, 1)
    end = (dt.date(y + (mo == 12), (mo % 12) + 1, 1) - dt.timedelta(days=1))
    return start, end


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if (r.get("date") or r.get("start") or r.get("amount") or r.get("units"))]


def date_of(s):
    s = (s or "").strip()
    return dt.date.fromisoformat(s[:10]) if s else None


def client_report(name, rows, month, contacts):
    ms, me = month_bounds(month) if month else (None, None)
    cats = {}
    cur = set()
    for r in rows:
        cur.add((r.get("currency") or "").strip() or "?")
        cat = (r.get("category") or "other").strip() or "other"
        a = amount(r)
        billing = (r.get("billing") or "one_off").strip().lower()
        d = date_of(r.get("date"))
        s, e = date_of(r.get("start")) or d, date_of(r.get("end"))
        slot = cats.setdefault(cat, {"one_off": 0.0, "monthly": 0.0})
        if billing == "one_off":
            if (not month) or (d and ms <= d <= me):
                slot["one_off"] += a
        else:
            per_month = a if billing == "monthly" else a / 12.0
            if month:
                active = (s is None or s <= me) and (e is None or e >= ms)
            else:
                today = dt.date.today()
                active = (s is None or s <= today) and (e is None or e >= today)
            if active:
                slot["monthly"] += per_month
    one = sum(v["one_off"] for v in cats.values())
    run = sum(v["monthly"] for v in cats.values())
    return cats, one, run, cur


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--client")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--month", help="YYYY-MM")
    ap.add_argument("--contacts", type=int, help="verified contacts, to show cost per contact")
    ap.add_argument("--include-examples", action="store_true")
    ap.add_argument("--clients-dir", default="clients")
    a = ap.parse_args()
    if not (a.client or a.all):
        sys.exit("Use --client NAME or --all")
    if a.month:
        try:
            month_bounds(a.month)
        except Exception:
            sys.exit("--month must look like 2026-11")
    paths = sorted(glob.glob(os.path.join(a.clients_dir, "*", "costs.csv")))
    names = []
    for p in paths:
        n = os.path.basename(os.path.dirname(p))
        if a.client and n != a.client:
            continue
        if n == "_template":
            continue
        if not a.client and n in EXAMPLES and not a.include_examples:
            continue
        names.append((n, p))
    if not names:
        sys.exit("No costs.csv found for that selection. Copy clients/_template/costs.csv into the client folder.")
    label = a.month or "all one-off costs plus today's monthly run rate"
    print(f"# Cost report ({label})\n")
    grand_one = grand_run = 0.0
    currencies = set()
    print("| Client | One-off | Monthly run rate | One-off plus one month |\n|---|---|---|---|")
    detail = []
    for n, p in names:
        cats, one, run, cur = client_report(n, load(p), a.month, a.contacts)
        currencies |= cur
        grand_one += one
        grand_run += run
        total = one + run
        print(f"| {n} | {money(one)} | {money(run)} | {money(total)} |")
        detail.append((n, cats, one, run))
    print(f"| **All** | **{money(grand_one)}** | **{money(grand_run)}** | **{money(grand_one + grand_run)}** |\n")
    if len(currencies - {"?"}) > 1:
        print(f"WARNING: more than one currency appears ({', '.join(sorted(currencies))}). Totals add them as if they were the same.\n")
    for n, cats, one, run in detail:
        print(f"## {n}\n\n| Category | One-off | Monthly run rate |\n|---|---|---|")
        for c, v in sorted(cats.items()):
            print(f"| {c} | {money(v['one_off'])} | {money(v['monthly'])} |")
        if a.contacts and a.contacts > 0:
            print(f"\nCost per verified contact: {money((one + run) / a.contacts)} ({a.contacts} contacts, one-off plus one month of run rate).")
        print()
    print("Costs come from what you logged in costs.csv. Check each tool's real bill, prices change.")


if __name__ == "__main__":
    main()
