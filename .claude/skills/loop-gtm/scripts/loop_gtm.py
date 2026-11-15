#!/usr/bin/env python3
"""Loop GTM: a small, deterministic state machine for re-engaging cold email contacts.

Stdlib only. Local SQLite database. Every command that writes is a DRY RUN until you add --apply.
Nothing here starts, resumes or loads a campaign. It reads sequencer results and gives you lists.

Flow (run from the repo root):
  1. init             create the database
  2. import-contacts  load verified contacts for a client
  3. next-batch       write the contacts that are eligible to be emailed (a CSV for a PAUSED campaign)
  4. mark-loaded      record that you loaded that batch into a campaign
  5. pull-plusvibe or pull-instantly   (optional, read only) download lead statuses
  6. ingest           turn PlusVibe, Instantly or SmartLead data, or any sequencer CSV export, into events
  7. step             apply events: suppress FIRST, then park non-responders, then release those whose timer ended
  8. resolve          settle replies that need a human or Claude to classify
  9. stats            counts by state

Rules baked in: suppressions are permanent (the database refuses deletes), unsubscribes, stop replies,
recipient hard bounces and a plain "not interested" are suppressed, positive replies leave the loop,
recontact window is 14 to 30 days, maximum 3 attempts, sender-side bounces never blame the contact.
Not legal advice. Check your local rules on cold email before using it.
"""
import argparse
import csv
import datetime as dt
import json
import os
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

MIN_DAYS, MAX_DAYS, MAX_ATTEMPTS_DEFAULT = 14, 30, 3
STATES = ("new", "eligible", "in_sequence", "cooling", "positive_reply", "needs_review",
          "wrong_person", "unsubscribed", "bounced_hard", "dormant")

SCHEMA = """
CREATE TABLE IF NOT EXISTS people(
  id INTEGER PRIMARY KEY,
  client TEXT NOT NULL, email TEXT NOT NULL,
  first_name TEXT, last_name TEXT, company_name TEXT, company_domain TEXT, job_title TEXT,
  persona TEXT, tier TEXT,
  email_status TEXT DEFAULT 'unverified', email_source TEXT,
  state TEXT DEFAULT 'new', recontact_after TEXT, attempts INTEGER DEFAULT 0,
  last_sent_at TEXT, last_outcome TEXT, review_note TEXT,
  UNIQUE(client, email));
CREATE TABLE IF NOT EXISTS suppressions(
  id INTEGER PRIMARY KEY, client TEXT, email TEXT, domain TEXT,
  reason TEXT NOT NULL, source TEXT, created_at TEXT,
  CHECK(email IS NOT NULL OR domain IS NOT NULL));
CREATE INDEX IF NOT EXISTS sup_email ON suppressions(email);
CREATE TABLE IF NOT EXISTS sends(
  id INTEGER PRIMARY KEY, client TEXT, person_id INTEGER, campaign_id TEXT,
  copy_variant TEXT, loaded_at TEXT);
CREATE TABLE IF NOT EXISTS agent_runs(
  id INTEGER PRIMARY KEY, client TEXT, ran_at TEXT, dry_run INTEGER, counts TEXT, errors TEXT);
CREATE TRIGGER IF NOT EXISTS suppressions_no_delete BEFORE DELETE ON suppressions
BEGIN SELECT RAISE(ABORT, 'suppressions are permanent and cannot be deleted'); END;
"""


# ---------- helpers ----------
def today_str(override=None):
    return override or dt.date.today().isoformat()


def add_days(date_str, n):
    return (dt.date.fromisoformat(date_str[:10]) + dt.timedelta(days=n)).isoformat()


def norm_email(e):
    return (e or "").strip().lower()


def domain_of(e):
    return e.split("@", 1)[1] if "@" in e else ""


_OPEN = []


def connect(path):
    if not os.path.exists(path):
        sys.exit(f"No database at {path}. Run: init --db {path}")
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    _OPEN.append(con)
    return con


def is_suppressed(con, client, email):
    d = domain_of(email)
    r = con.execute(
        "SELECT 1 FROM suppressions WHERE (client IS NULL OR client=?) AND (email=? OR (domain IS NOT NULL AND domain=?)) LIMIT 1",
        (client, email, d)).fetchone()
    return r is not None


def check_days(n):
    if not (MIN_DAYS <= n <= MAX_DAYS):
        sys.exit(f"--recontact-days must be between {MIN_DAYS} and {MAX_DAYS} (got {n}).")


def read_env_value(names, env_path=".env"):
    for n in names:
        if os.environ.get(n):
            return os.environ[n].strip()
    if os.path.exists(env_path):
        with open(env_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                for n in names:
                    if line.startswith(n + "="):
                        return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def client_suffix(client):
    return client.upper().replace("-", "_")


# ---------- classification: sequencer lead -> event ----------
def classify_plusvibe(lead):
    """Turn one PlusVibe lead (documented field names) into an event.

    PlusVibe statuses: SKIPPED, COMPLETED, NOT_CONTACTED, CONTACTED, BOUNCED, REPLIED, UNSUBSCRIBED, PAUSED.
    Labels: INTERESTED, NOT_INTERESTED, or a custom label. bounce_type: SENDER or RECIPIENT (from 14 Sep 2026).
    """
    g = lambda k: (str(lead.get(k) or "")).strip()
    email = norm_email(g("email"))
    status, label, bt = g("status").upper(), g("label").upper(), g("bounce_type").upper()
    replied = 0
    try:
        replied = int(lead.get("replied_count") or 0)
    except (TypeError, ValueError):
        pass
    ev = {"email": email, "action": "none", "reason": "", "last_sent_at": g("last_sent_at")[:10],
          "campaign_id": g("campaign_id")}
    if g("is_email_verified").upper() == "INVALID":
        ev.update(action="suppress", reason="invalid_email")
    elif status == "UNSUBSCRIBED":
        ev.update(action="suppress", reason="unsubscribe")
    elif status == "BOUNCED":
        if bt == "SENDER":
            ev.update(action="sender_bounce", reason="sender_side_bounce")
        else:  # RECIPIENT, or empty on older data: be cautious and treat as a hard bounce
            ev.update(action="suppress", reason="hard_bounce")
    elif status == "REPLIED" or replied > 0:
        if label == "NOT_INTERESTED":
            ev.update(action="suppress", reason="not_interested")
        elif label == "INTERESTED":
            ev.update(action="positive", reason="interested")
        else:
            ev.update(action="needs_review", reason="reply_without_label")
    elif status == "COMPLETED" or str(lead.get("is_completed")) == "1":
        ev.update(action="cooling", reason="sequence_finished_no_reply")
    elif status == "SKIPPED":
        ev.update(action="needs_review", reason="skipped_by_tool")
    elif status in ("NOT_CONTACTED", "CONTACTED"):
        ev.update(action="in_sequence", reason=status.lower())
    return ev


def _first(lead, keys):
    for k in keys:
        v = lead.get(k)
        if v not in (None, "", []):
            return v
    return ""


def _truthy(v):
    return str(v).strip().lower() in ("1", "true", "yes", "y")


def classify_instantly(lead):
    """One Instantly lead (API v2 field names) into an event.

    status: 1 Active, 2 Paused, 3 Completed, -1 Bounced, -2 Unsubscribed, -3 Skipped.
    lt_interest_status: 0 Out of Office, 1 Interested, 2 Meeting Booked, 3 Meeting Completed, 4 Won,
    -1 Not Interested, -2 Wrong Person, -3 Lost, -4 No Show.
    Instantly does not say whether a bounce was the sender's fault, so every bounce is treated as a hard bounce
    (the cautious choice). Watch your bounce rate.
    """
    g = lambda k: str(lead.get(k) if lead.get(k) is not None else "").strip()
    email = norm_email(g("email"))
    ev = {"email": email, "action": "none", "reason": "",
          "last_sent_at": g("timestamp_last_contact")[:10], "campaign_id": g("campaign")}

    def num(k):
        try:
            return int(float(lead.get(k)))
        except (TypeError, ValueError):
            return None
    status, interest = num("status"), num("lt_interest_status")
    replies = num("email_reply_count") or 0
    if status == -2:
        ev.update(action="suppress", reason="unsubscribe")
    elif status == -1:
        ev.update(action="suppress", reason="hard_bounce")
    elif interest == -1:
        ev.update(action="suppress", reason="not_interested")
    elif interest in (1, 2, 3, 4, -4):
        ev.update(action="positive", reason="interested")
    elif interest == -2:
        ev.update(action="wrong_person", reason="wrong_person")
    elif interest == 0:
        ev.update(action="cooling", reason="out_of_office")
    elif interest == -3:
        ev.update(action="needs_review", reason="lost")
    elif replies > 0:
        ev.update(action="needs_review", reason="reply_without_interest_status")
    elif status == -3:
        ev.update(action="needs_review", reason="skipped_by_tool")
    elif status == 3:
        ev.update(action="cooling", reason="sequence_finished_no_reply")
    elif status in (1, 2):
        ev.update(action="in_sequence", reason="active" if status == 1 else "paused")
    return ev


def classify_smartlead(lead):
    """One SmartLead lead into an event, using the statuses and categories SmartLead documents.

    Statuses: STARTED, INPROGRESS, COMPLETED, PAUSED, STOPPED, BLOCKED.
    Default categories: Interested, Meeting Request, Not Interested, Do Not Contact, Information Request, plus custom.
    SmartLead's published pages do NOT list the fields of a lead record, so this reads common field names
    (status, category, is_unsubscribed, is_bounced, reply_count). Check the first rows of your export by eye.
    A bounce field is not documented, so any bounce flag is treated as a hard bounce (the cautious choice).
    """
    email = norm_email(str(_first(lead, ["email", "lead_email"])))
    status = str(_first(lead, ["status", "lead_status"])).strip().upper()
    cat = str(_first(lead, ["category", "lead_category", "category_name", "lead_category_name"])).strip().lower()
    ev = {"email": email, "action": "none", "reason": "",
          "last_sent_at": str(_first(lead, ["last_sent_at", "last_email_sent_at", "last_sent_time"]))[:10],
          "campaign_id": str(_first(lead, ["campaign_id", "campaign"]))}
    replied = _truthy(_first(lead, ["replied", "has_replied", "is_replied"])) or (str(_first(lead, ["reply_count", "replied_count"])) not in ("", "0"))
    if "do not contact" in cat:
        ev.update(action="suppress", reason="do_not_contact")
    elif status == "BLOCKED":
        ev.update(action="suppress", reason="blocked")
    elif _truthy(_first(lead, ["is_unsubscribed", "unsubscribed"])):
        ev.update(action="suppress", reason="unsubscribe")
    elif _truthy(_first(lead, ["is_bounced", "bounced", "has_bounced"])):
        ev.update(action="suppress", reason="hard_bounce")
    elif "not interested" in cat:
        ev.update(action="suppress", reason="not_interested")
    elif cat in ("interested", "meeting request", "information request"):
        ev.update(action="positive", reason=cat.replace(" ", "_"))
    elif "wrong person" in cat:
        ev.update(action="wrong_person", reason="wrong_person")
    elif "out of office" in cat or cat == "ooo":
        ev.update(action="cooling", reason="out_of_office")
    elif cat or replied:
        ev.update(action="needs_review", reason="reply_or_custom_category" if not cat else "custom_category_" + cat.replace(" ", "_"))
    elif status == "COMPLETED":
        ev.update(action="cooling", reason="sequence_finished_no_reply")
    elif status == "STOPPED":
        ev.update(action="needs_review", reason="stopped_for_unknown_reason")
    elif status in ("STARTED", "INPROGRESS", "PAUSED"):
        ev.update(action="in_sequence", reason=status.lower())
    return ev


def classify_generic(row, mp):
    """CSV export from any sequencer, with a column mapping {canonical: your column name}.

    Canonical fields: email, status, label, bounce_type, last_sent_at, campaign_id, replied_count,
    unsubscribed (true/1/yes), bounced (true/1/yes), replied (true/1/yes), completed (true/1/yes).
    """
    def val(k):
        c = mp.get(k)
        return (row.get(c) or "").strip() if c else ""

    def truth(k):
        return val(k).lower() in ("1", "true", "yes", "y")
    lead = {"email": val("email"), "status": val("status"), "label": val("label"),
            "bounce_type": val("bounce_type"), "last_sent_at": val("last_sent_at"),
            "campaign_id": val("campaign_id"), "replied_count": val("replied_count") or ("1" if truth("replied") else "0"),
            "is_completed": "1" if truth("completed") else "0"}
    if truth("unsubscribed"):
        lead["status"] = "UNSUBSCRIBED"
    elif truth("bounced"):
        lead["status"] = "BOUNCED"
    elif truth("replied") and not lead["status"]:
        lead["status"] = "REPLIED"
    return classify_plusvibe(lead)


# ---------- PlusVibe pull (read only) ----------
def plusvibe_fetch(api_key, params, timeout=30):
    url = "https://api.plusvibe.ai/api/v1/lead/workspace-leads?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"x-api-key": api_key, "User-Agent": "gtm-engineer-system"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def pull_all(fetch, api_key, workspace_id, campaign_id="", limit=1000, pause=0.15):
    leads, cursor, pages = [], "", 0
    while True:
        params = {"workspace_id": workspace_id, "limit": limit}
        if campaign_id:
            params["campaign_id"] = campaign_id
        if cursor:
            params["starting_after"] = cursor
        page = fetch(api_key, params)
        leads.extend(page.get("data") or [])
        pages += 1
        cursor = page.get("next_starting_after") or ""
        if not page.get("has_more") or not cursor or pages > 500:
            break
        time.sleep(pause)  # PlusVibe documents a limit of 10 requests a second
    return leads


def instantly_fetch(api_key, body, timeout=30):
    req = urllib.request.Request("https://api.instantly.ai/api/v2/leads/list", data=json.dumps(body).encode("utf-8"),
                                 headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json",
                                          "User-Agent": "gtm-engineer-system"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def pull_all_instantly(fetch, api_key, campaign_id="", limit=100, pause=0.25):
    leads, cursor, pages = [], "", 0
    while True:
        body = {"limit": limit}
        if campaign_id:
            body["campaign"] = campaign_id
        if cursor:
            body["starting_after"] = cursor
        page = fetch(api_key, body)
        items = page.get("items") or []
        leads.extend(items)
        pages += 1
        cursor = page.get("next_starting_after") or ""
        if not items or not cursor or pages > 1000:
            break
        time.sleep(pause)
    return leads


# ---------- commands ----------
def cmd_init(a):
    os.makedirs(os.path.dirname(os.path.abspath(a.db)), exist_ok=True)
    con = sqlite3.connect(a.db)
    _OPEN.append(con)
    con.executescript(SCHEMA)
    con.commit()
    print(f"Database ready at {a.db}. It holds personal data: keep it out of public repos (it is git-ignored).")


def cmd_import(a):
    con = connect(a.db)
    with open(a.csv, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows or "email" not in rows[0]:
        sys.exit("The CSV needs an 'email' column.")
    n_new = n_dup = n_supp = n_unver = 0
    for r in rows:
        e = norm_email(r.get("email"))
        if not e or "@" not in e:
            continue
        if is_suppressed(con, a.client, e):
            n_supp += 1
            continue
        status = (r.get("email_status") or "unverified").strip().lower()
        state = "eligible" if status == "verified" else "new"
        if status != "verified":
            n_unver += 1
        if con.execute("SELECT 1 FROM people WHERE client=? AND email=?", (a.client, e)).fetchone():
            n_dup += 1
            continue
        con.execute(
            "INSERT INTO people(client,email,first_name,last_name,company_name,company_domain,job_title,persona,tier,email_status,email_source,state)"
            " VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (a.client, e, r.get("first_name"), r.get("last_name"), r.get("company_name"),
             r.get("company_domain") or domain_of(e), r.get("job_title"), r.get("persona"), r.get("tier"),
             status, r.get("email_source"), state))
        n_new += 1
    print(f"Rows in file: {len(rows)} | would add: {n_new} | already in database: {n_dup} | suppressed, skipped: {n_supp} | not verified (kept out of the pool): {n_unver}")
    if a.apply:
        con.commit()
        print("Applied.")
    else:
        con.rollback()
        print("Dry run. Nothing written. Add --apply to save.")


def cmd_next_batch(a):
    con = connect(a.db)
    cutoff = add_days(today_str(a.today), -a.min_gap_days)
    q = ("SELECT * FROM people WHERE client=? AND state='eligible' AND email_status='verified' AND attempts<? "
         "AND (last_sent_at IS NULL OR last_sent_at='' OR last_sent_at<=?) ORDER BY attempts ASC, id ASC")
    out = [r for r in con.execute(q, (a.client, a.max_attempts, cutoff)).fetchall()
           if not is_suppressed(con, a.client, r["email"])]
    out = out[: a.limit]
    print(f"Eligible now for {a.client}: {len(out)} (limit {a.limit}, minimum gap {a.min_gap_days} days, max attempts {a.max_attempts}).")
    if a.out:
        if os.path.exists(a.out):
            sys.exit(f"{a.out} already exists. I will not overwrite it.")
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["email", "first_name", "last_name", "company_name", "company_domain", "job_title", "persona", "attempts_so_far"])
            for r in out:
                w.writerow([r["email"], r["first_name"], r["last_name"], r["company_name"], r["company_domain"], r["job_title"], r["persona"], r["attempts"]])
        print(f"Wrote {a.out}. Load it into a PAUSED campaign yourself, use a NEW copy variant, then run mark-loaded.")


def cmd_mark_loaded(a):
    con = connect(a.db)
    with open(a.file, newline="", encoding="utf-8") as f:
        emails = [norm_email(r.get("email")) for r in csv.DictReader(f)]
    n = 0
    for e in emails:
        r = con.execute("SELECT * FROM people WHERE client=? AND email=?", (a.client, e)).fetchone()
        if not r or r["state"] != "eligible" or is_suppressed(con, a.client, e):
            continue
        con.execute("UPDATE people SET state='in_sequence', attempts=attempts+1 WHERE id=?", (r["id"],))
        con.execute("INSERT INTO sends(client,person_id,campaign_id,copy_variant,loaded_at) VALUES(?,?,?,?,?)",
                    (a.client, r["id"], a.campaign_id, a.variant, today_str(a.today)))
        n += 1
    print(f"Would mark {n} of {len(emails)} contacts as in_sequence (attempt +1) for campaign {a.campaign_id}, variant {a.variant}.")
    if a.apply:
        con.commit(); print("Applied.")
    else:
        con.rollback(); print("Dry run. Nothing written. Add --apply to save.")


def cmd_pull(a):
    slug = client_suffix(a.client)
    key = read_env_value([f"PLUSVIBE_API_KEY_{slug}", "PLUSVIBE_API_KEY"], a.env)
    ws = a.workspace_id or read_env_value([f"PLUSVIBE_WORKSPACE_ID_{slug}", "PLUSVIBE_WORKSPACE_ID"], a.env)
    print(f"Plan: GET https://api.plusvibe.ai/api/v1/lead/workspace-leads (read only), workspace {'set' if ws else 'MISSING'}, "
          f"campaign {a.campaign_id or 'all'}, key {'found' if key else 'MISSING'} in .env (never printed).")
    if not a.run:
        print("Dry run. No network call made. Add --run to download lead statuses (free, read only).")
        return
    if not key or not ws:
        sys.exit(f"Need PLUSVIBE_API_KEY_{slug} (or PLUSVIBE_API_KEY) and PLUSVIBE_WORKSPACE_ID_{slug} in .env. Add them yourself, never in the chat.")
    if os.path.exists(a.out):
        sys.exit(f"{a.out} already exists. I will not overwrite it.")
    try:
        leads = pull_all(plusvibe_fetch, key, ws, a.campaign_id)
    except urllib.error.HTTPError as e:
        sys.exit(f"PlusVibe returned HTTP {e.code}. Check the key, workspace id and the current API docs.")
    except Exception as e:
        sys.exit(f"Could not reach PlusVibe: {type(e).__name__}")
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(leads, f)
    print(f"Wrote {len(leads)} leads to {a.out}. Contains personal data, do not commit it.")


def cmd_pull_instantly(a):
    slug = client_suffix(a.client)
    key = read_env_value([f"INSTANTLY_API_KEY_{slug}", "INSTANTLY_API_KEY"], a.env)
    print(f"Plan: POST https://api.instantly.ai/api/v2/leads/list (a read only search request, needs the leads:read scope), "
          f"campaign {a.campaign_id or 'all'}, key {'found' if key else 'MISSING'} in .env (never printed).")
    if not a.run:
        print("Dry run. No network call made. Add --run to download lead statuses (read only).")
        return
    if not key:
        sys.exit(f"Need INSTANTLY_API_KEY_{slug} (or INSTANTLY_API_KEY) in .env. Add it yourself, never in the chat.")
    if os.path.exists(a.out):
        sys.exit(f"{a.out} already exists. I will not overwrite it.")
    try:
        leads = pull_all_instantly(instantly_fetch, key, a.campaign_id)
    except urllib.error.HTTPError as e:
        sys.exit(f"Instantly returned HTTP {e.code}. Check the key, its scope (leads:read) and the current API docs.")
    except Exception as e:
        sys.exit(f"Could not reach Instantly: {type(e).__name__}")
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(leads, f)
    print(f"Wrote {len(leads)} leads to {a.out}. Contains personal data, do not commit it.")


def _load_leads(path, mp=None):
    if path.lower().endswith(".csv"):
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        if mp:
            return [{k: (r.get(c) or "") for k, c in mp.items()} for r in rows]
        return rows
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get("data") or data.get("items") or []
    return data


def cmd_ingest(a):
    events = []
    mp = None
    if a.map:
        with open(a.map, encoding="utf-8") as f:
            mp = json.load(f)
    if a.source == "plusvibe":
        events = [classify_plusvibe(l) for l in _load_leads(a.input, mp)]
    elif a.source == "instantly":
        events = [classify_instantly(l) for l in _load_leads(a.input, mp)]
    elif a.source == "smartlead":
        events = [classify_smartlead(l) for l in _load_leads(a.input, mp)]
    else:
        if not mp:
            sys.exit("--map is required for a CSV export, for example map.json: {\"email\":\"Email\",\"status\":\"Status\"}")
        with open(a.input, newline="", encoding="utf-8") as f:
            events = [classify_generic(r, mp) for r in csv.DictReader(f)]
    events = [e for e in events if e["email"]]
    counts = {}
    for e in events:
        counts[e["action"]] = counts.get(e["action"], 0) + 1
    print("Events by action:", counts)
    if os.path.exists(a.out):
        sys.exit(f"{a.out} already exists. I will not overwrite it.")
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(events, f, indent=1)
    print(f"Wrote {a.out}. Next: step --db ... --events {a.out} (dry run first).")


def cmd_step(a):
    check_days(a.recontact_days)
    con = connect(a.db)
    today = today_str(a.today)
    with open(a.events, encoding="utf-8") as f:
        events = json.load(f)
    c = {"suppressed": 0, "positive": 0, "needs_review": 0, "sender_bounce": 0, "parked": 0,
         "released": 0, "dormant": 0, "wrong_person": 0, "unknown_contacts": 0}
    # 1. SUPPRESSIONS FIRST
    for e in events:
        if e["action"] != "suppress":
            continue
        p = con.execute("SELECT * FROM people WHERE client=? AND email=?", (a.client, e["email"])).fetchone()
        if not con.execute("SELECT 1 FROM suppressions WHERE email=? AND (client IS NULL OR client=?)", (e["email"], a.client)).fetchone():
            con.execute("INSERT INTO suppressions(client,email,reason,source,created_at) VALUES(?,?,?,?,?)",
                        (a.client, e["email"], e["reason"], "sequencer", today))
        c["suppressed"] += 1
        if p:
            st = "bounced_hard" if e["reason"] in ("hard_bounce", "invalid_email") else "unsubscribed"
            con.execute("UPDATE people SET state=?, last_outcome=? WHERE id=?", (st, e["reason"], p["id"]))
        else:
            c["unknown_contacts"] += 1
    # 2. everything else
    for e in events:
        if e["action"] in ("suppress", "none", "in_sequence"):
            continue
        p = con.execute("SELECT * FROM people WHERE client=? AND email=?", (a.client, e["email"])).fetchone()
        if not p:
            c["unknown_contacts"] += 1
            continue
        if p["state"] in ("unsubscribed", "bounced_hard"):
            continue  # never move a suppressed person
        if e.get("last_sent_at"):
            con.execute("UPDATE people SET last_sent_at=? WHERE id=?", (e["last_sent_at"], p["id"]))
        if e["action"] == "positive":
            con.execute("UPDATE people SET state='positive_reply', last_outcome='positive' WHERE id=?", (p["id"],)); c["positive"] += 1
        elif e["action"] == "needs_review":
            con.execute("UPDATE people SET state='needs_review', review_note=?, last_outcome='needs_review' WHERE id=?", (e["reason"], p["id"])); c["needs_review"] += 1
        elif e["action"] == "wrong_person":
            con.execute("UPDATE people SET state='wrong_person', last_outcome='wrong_person' WHERE id=?", (p["id"],)); c["wrong_person"] += 1
        elif e["action"] == "sender_bounce":
            con.execute("UPDATE people SET review_note='sender side bounce, not the contact fault: check mailbox and domain', last_outcome='sender_bounce' WHERE id=?", (p["id"],)); c["sender_bounce"] += 1
        elif e["action"] == "cooling" and p["state"] == "in_sequence":
            base = (e.get("last_sent_at") or today)
            con.execute("UPDATE people SET state='cooling', recontact_after=?, last_outcome='no_reply' WHERE id=?",
                        (add_days(base, a.recontact_days), p["id"])); c["parked"] += 1
    # 3. release or retire
    for p in con.execute("SELECT * FROM people WHERE client=? AND state='cooling'", (a.client,)).fetchall():
        if p["attempts"] >= a.max_attempts:
            con.execute("UPDATE people SET state='dormant' WHERE id=?", (p["id"],)); c["dormant"] += 1
        elif p["recontact_after"] and p["recontact_after"] <= today and not is_suppressed(con, a.client, p["email"]):
            con.execute("UPDATE people SET state='eligible' WHERE id=?", (p["id"],)); c["released"] += 1
    print("Result:", c)
    con.execute("INSERT INTO agent_runs(client,ran_at,dry_run,counts) VALUES(?,?,?,?)",
                (a.client, today, 0 if a.apply else 1, json.dumps(c)))
    if c["sender_bounce"]:
        print(f"ALERT: {c['sender_bounce']} bounces were on the sender side (your mailbox or domain). Run the inbox-deliverability checks.")
    if c["needs_review"]:
        print(f"{c['needs_review']} replies need a human or Claude to classify. Use: resolve --email ... --as ...")
    if a.apply:
        con.commit(); print("Applied.")
    else:
        con.rollback()
        # keep the dry-run log honest: record the run itself
        con2 = connect(a.db)
        con2.execute("INSERT INTO agent_runs(client,ran_at,dry_run,counts) VALUES(?,?,?,?)", (a.client, today, 1, json.dumps(c)))
        con2.commit()
        print("Dry run. Contacts were not changed. Add --apply to save.")


def cmd_resolve(a):
    check_days(a.recontact_days)
    con = connect(a.db)
    e = norm_email(a.email)
    p = con.execute("SELECT * FROM people WHERE client=? AND email=?", (a.client, e)).fetchone()
    if not p:
        sys.exit("That contact is not in the database for this client.")
    today = today_str(a.today)
    kind = a.as_
    if kind in ("stop", "not_interested", "unsubscribe"):
        if not con.execute("SELECT 1 FROM suppressions WHERE email=? AND (client IS NULL OR client=?)", (e, a.client)).fetchone():
            con.execute("INSERT INTO suppressions(client,email,reason,source,created_at) VALUES(?,?,?,?,?)", (a.client, e, kind, "resolved", today))
        new = "unsubscribed"
    elif kind == "positive":
        new = "positive_reply"
    elif kind in ("ooo", "not_now"):
        new = "cooling"
    elif kind == "wrong_person":
        new = "wrong_person"
    else:
        sys.exit("--as must be one of: positive, ooo, not_now, wrong_person, stop, not_interested, unsubscribe")
    print(f"{e}: {p['state']} -> {new} ({kind})")
    if new == "cooling":
        con.execute("UPDATE people SET state='cooling', recontact_after=?, review_note=NULL WHERE id=?", (add_days(today, a.recontact_days), p["id"]))
    else:
        con.execute("UPDATE people SET state=?, review_note=NULL, last_outcome=? WHERE id=?", (new, kind, p["id"]))
    if a.apply:
        con.commit(); print("Applied.")
    else:
        con.rollback(); print("Dry run. Add --apply to save.")


def cmd_stats(a):
    con = connect(a.db)
    rows = con.execute("SELECT state, COUNT(*) n FROM people WHERE client=? GROUP BY state ORDER BY n DESC", (a.client,)).fetchall()
    print(f"People by state for {a.client}:")
    for r in rows:
        print(f"  {r['state']:<15} {r['n']}")
    s = con.execute("SELECT COUNT(*) n FROM suppressions WHERE client IS NULL OR client=?", (a.client,)).fetchone()["n"]
    due = con.execute("SELECT COUNT(*) n FROM people WHERE client=? AND state='cooling' AND recontact_after<=?", (a.client, add_days(today_str(a.today), 7))).fetchone()["n"]
    print(f"Suppressions: {s} (permanent). Cooling and due within 7 days: {due}.")


def build_parser():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp, client=True, apply=False):
        sp.add_argument("--db", required=True)
        sp.add_argument("--today", help="override today's date (YYYY-MM-DD), for testing")
        if client:
            sp.add_argument("--client", required=True)
        if apply:
            sp.add_argument("--apply", action="store_true", help="actually write (default is a dry run)")

    s = sub.add_parser("init"); s.add_argument("--db", required=True); s.set_defaults(f=cmd_init)
    s = sub.add_parser("import-contacts"); common(s, apply=True); s.add_argument("--csv", required=True); s.set_defaults(f=cmd_import)
    s = sub.add_parser("next-batch"); common(s)
    s.add_argument("--limit", type=int, default=100); s.add_argument("--min-gap-days", type=int, default=MIN_DAYS)
    s.add_argument("--max-attempts", type=int, default=MAX_ATTEMPTS_DEFAULT); s.add_argument("--out"); s.set_defaults(f=cmd_next_batch)
    s = sub.add_parser("mark-loaded"); common(s, apply=True)
    s.add_argument("--file", required=True); s.add_argument("--campaign-id", required=True); s.add_argument("--variant", required=True); s.set_defaults(f=cmd_mark_loaded)
    s = sub.add_parser("pull-plusvibe"); s.add_argument("--client", required=True)
    s.add_argument("--campaign-id", default=""); s.add_argument("--workspace-id", default=""); s.add_argument("--env", default=".env")
    s.add_argument("--out", required=True); s.add_argument("--run", action="store_true"); s.set_defaults(f=cmd_pull)
    s = sub.add_parser("pull-instantly"); s.add_argument("--client", required=True)
    s.add_argument("--campaign-id", default=""); s.add_argument("--env", default=".env")
    s.add_argument("--out", required=True); s.add_argument("--run", action="store_true"); s.set_defaults(f=cmd_pull_instantly)
    s = sub.add_parser("ingest"); s.add_argument("--source", choices=["plusvibe", "instantly", "smartlead", "csv"], required=True)
    s.add_argument("--input", required=True); s.add_argument("--map"); s.add_argument("--out", required=True); s.set_defaults(f=cmd_ingest)
    s = sub.add_parser("step"); common(s, apply=True)
    s.add_argument("--events", required=True); s.add_argument("--recontact-days", type=int, default=MIN_DAYS)
    s.add_argument("--max-attempts", type=int, default=MAX_ATTEMPTS_DEFAULT); s.set_defaults(f=cmd_step)
    s = sub.add_parser("resolve"); common(s, apply=True)
    s.add_argument("--email", required=True); s.add_argument("--as", dest="as_", required=True)
    s.add_argument("--recontact-days", type=int, default=MIN_DAYS); s.set_defaults(f=cmd_resolve)
    s = sub.add_parser("stats"); common(s); s.set_defaults(f=cmd_stats)
    return p


def main(argv=None):
    a = build_parser().parse_args(argv)
    try:
        a.f(a)
    finally:
        while _OPEN:
            _OPEN.pop().close()


if __name__ == "__main__":
    main()
