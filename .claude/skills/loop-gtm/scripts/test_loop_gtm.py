#!/usr/bin/env python3
"""Tests for loop_gtm.py. Offline, invented data, a temporary database. Run:
  python3 -I .claude/skills/loop-gtm/scripts/test_loop_gtm.py
"""
import contextlib
import csv
import importlib.util
import io
import json
import os
import sqlite3
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("loop_gtm", os.path.join(HERE, "loop_gtm.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

CLIENT = "acme-test"


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        L.main(list(argv))
    return out.getvalue()


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


class LoopTests(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.d.name, "loop.sqlite")
        run("init", "--db", self.db)
        names = ["unsub", "recbounce", "sendbounce", "interested", "notint", "unlabeled", "finished", "quiet"]
        rows = [[f"{n}@client{i}.test", n, "x", "Co", f"client{i}.test", "Owner", "owner", "1", "verified", "src"]
                for i, n in enumerate(names)]
        rows.append(["unverified@client9.test", "u", "x", "Co", "client9.test", "Owner", "owner", "1", "unverified", "src"])
        self.contacts = os.path.join(self.d.name, "contacts.csv")
        write_csv(self.contacts, ["email", "first_name", "last_name", "company_name", "company_domain", "job_title", "persona", "tier", "email_status", "email_source"], rows)
        run("import-contacts", "--db", self.db, "--client", CLIENT, "--csv", self.contacts, "--apply", "--today", "2026-11-01")
        self.batch = os.path.join(self.d.name, "batch.csv")
        run("next-batch", "--db", self.db, "--client", CLIENT, "--out", self.batch, "--today", "2026-11-01")
        run("mark-loaded", "--db", self.db, "--client", CLIENT, "--file", self.batch, "--campaign-id", "c1", "--variant", "v1", "--apply", "--today", "2026-11-01")
        self.leads = [
            {"email": "unsub@client0.test", "status": "UNSUBSCRIBED", "last_sent_at": "2026-11-02T10:00:00Z"},
            {"email": "recbounce@client1.test", "status": "BOUNCED", "bounce_type": "RECIPIENT"},
            {"email": "sendbounce@client2.test", "status": "BOUNCED", "bounce_type": "SENDER"},
            {"email": "interested@client3.test", "status": "REPLIED", "label": "INTERESTED", "replied_count": 1},
            {"email": "notint@client4.test", "status": "REPLIED", "label": "NOT_INTERESTED", "replied_count": 1},
            {"email": "unlabeled@client5.test", "status": "REPLIED", "replied_count": 1},
            {"email": "finished@client6.test", "status": "COMPLETED", "is_completed": 1, "last_sent_at": "2026-11-05T09:00:00Z"},
            {"email": "quiet@client7.test", "status": "CONTACTED"},
        ]
        self.leadfile = os.path.join(self.d.name, "leads.json")
        with open(self.leadfile, "w") as f:
            json.dump({"data": self.leads}, f)
        self.events = os.path.join(self.d.name, "events.json")
        run("ingest", "--source", "plusvibe", "--input", self.leadfile, "--out", self.events)

    def tearDown(self):
        self.d.cleanup()

    def state(self, email):
        con = sqlite3.connect(self.db)
        r = con.execute("SELECT state FROM people WHERE email=?", (email,)).fetchone()
        con.close()
        return r[0] if r else None

    def test_only_verified_enter_pool_and_batch(self):
        self.assertEqual(self.state("unverified@client9.test"), "new")
        with open(self.batch) as f:
            emails = [r["email"] for r in csv.DictReader(f)]
        self.assertEqual(len(emails), 8)
        self.assertNotIn("unverified@client9.test", emails)

    def test_dry_run_changes_nothing(self):
        out = run("step", "--db", self.db, "--client", CLIENT, "--events", self.events, "--today", "2026-11-06")
        self.assertIn("Dry run", out)
        self.assertEqual(self.state("unsub@client0.test"), "in_sequence")
        con = sqlite3.connect(self.db)
        self.assertEqual(con.execute("SELECT COUNT(*) FROM suppressions").fetchone()[0], 0)
        con.close()

    def test_suppress_first_and_states(self):
        run("step", "--db", self.db, "--client", CLIENT, "--events", self.events, "--apply", "--today", "2026-11-06")
        self.assertEqual(self.state("unsub@client0.test"), "unsubscribed")
        self.assertEqual(self.state("recbounce@client1.test"), "bounced_hard")
        self.assertEqual(self.state("sendbounce@client2.test"), "in_sequence")  # sender side: contact not blamed
        self.assertEqual(self.state("interested@client3.test"), "positive_reply")
        self.assertEqual(self.state("notint@client4.test"), "unsubscribed")     # plain not interested is suppressed
        self.assertEqual(self.state("unlabeled@client5.test"), "needs_review")  # held, never recontacted unclassified
        self.assertEqual(self.state("finished@client6.test"), "cooling")
        self.assertEqual(self.state("quiet@client7.test"), "in_sequence")
        con = sqlite3.connect(self.db)
        reasons = {r[0] for r in con.execute("SELECT reason FROM suppressions")}
        self.assertEqual(reasons, {"unsubscribe", "hard_bounce", "not_interested"})
        con.close()

    def test_suppressions_cannot_be_deleted(self):
        run("step", "--db", self.db, "--client", CLIENT, "--events", self.events, "--apply", "--today", "2026-11-06")
        con = sqlite3.connect(self.db)
        with self.assertRaises(sqlite3.DatabaseError):
            con.execute("DELETE FROM suppressions")
        con.close()

    def test_recontact_window_and_release(self):
        run("step", "--db", self.db, "--client", CLIENT, "--events", self.events, "--apply", "--recontact-days", "14", "--today", "2026-11-06")
        # parked from last_sent_at 2026-11-05 + 14 days = 2026-11-19
        run("step", "--db", self.db, "--client", CLIENT, "--events", self.events, "--apply", "--today", "2026-11-18")
        self.assertEqual(self.state("finished@client6.test"), "cooling")
        out = run("step", "--db", self.db, "--client", CLIENT, "--events", self.events, "--apply", "--today", "2026-11-20")
        self.assertEqual(self.state("finished@client6.test"), "eligible")
        self.assertIn("'released': 1", out)

    def test_window_enforced(self):
        for bad in ("13", "31"):
            with self.assertRaises(SystemExit):
                run("step", "--db", self.db, "--client", CLIENT, "--events", self.events, "--recontact-days", bad)

    def test_max_attempts_makes_dormant(self):
        con = sqlite3.connect(self.db)
        con.execute("UPDATE people SET state='cooling', recontact_after='2026-11-01', attempts=3 WHERE email='finished@client6.test'")
        con.commit(); con.close()
        out = run("step", "--db", self.db, "--client", CLIENT, "--events", self.events, "--apply", "--today", "2026-12-31")
        self.assertEqual(self.state("finished@client6.test"), "dormant")

    def test_suppressed_domain_blocks_batch_and_import(self):
        con = sqlite3.connect(self.db)
        con.execute("INSERT INTO suppressions(client,email,domain,reason,created_at) VALUES(?,?,?,?,?)", (CLIENT, None, "client7.test", "legal", "2026-11-01"))
        con.execute("UPDATE people SET state='eligible', attempts=0, last_sent_at=NULL WHERE email='quiet@client7.test'")
        con.commit(); con.close()
        out2 = os.path.join(self.d.name, "b2.csv")
        run("next-batch", "--db", self.db, "--client", CLIENT, "--out", out2, "--today", "2026-12-31")
        with open(out2) as f:
            emails = [r["email"] for r in csv.DictReader(f)]
        self.assertNotIn("quiet@client7.test", emails)

    def test_resolve_review(self):
        run("step", "--db", self.db, "--client", CLIENT, "--events", self.events, "--apply", "--today", "2026-11-06")
        run("resolve", "--db", self.db, "--client", CLIENT, "--email", "unlabeled@client5.test", "--as", "ooo", "--apply", "--today", "2026-11-06")
        self.assertEqual(self.state("unlabeled@client5.test"), "cooling")
        run("resolve", "--db", self.db, "--client", CLIENT, "--email", "interested@client3.test", "--as", "stop", "--apply", "--today", "2026-11-06")
        self.assertEqual(self.state("interested@client3.test"), "unsubscribed")

    def test_suppressed_never_moved_back(self):
        run("step", "--db", self.db, "--client", CLIENT, "--events", self.events, "--apply", "--today", "2026-11-06")
        evs = [{"email": "unsub@client0.test", "action": "cooling", "reason": "x", "last_sent_at": "2026-11-01"}]
        f2 = os.path.join(self.d.name, "e2.json")
        with open(f2, "w") as f:
            json.dump(evs, f)
        run("step", "--db", self.db, "--client", CLIENT, "--events", f2, "--apply", "--today", "2027-03-01")
        self.assertEqual(self.state("unsub@client0.test"), "unsubscribed")

    def test_generic_csv_mapping(self):
        csvf = os.path.join(self.d.name, "export.csv")
        write_csv(csvf, ["Email", "Unsubscribed", "Bounced", "Replied"], [["quiet@client7.test", "yes", "", ""], ["finished@client6.test", "", "", ""]])
        mp = os.path.join(self.d.name, "map.json")
        with open(mp, "w") as f:
            json.dump({"email": "Email", "unsubscribed": "Unsubscribed", "bounced": "Bounced", "replied": "Replied"}, f)
        ev = os.path.join(self.d.name, "ev3.json")
        run("ingest", "--source", "csv", "--input", csvf, "--map", mp, "--out", ev)
        with open(ev) as f:
            data = json.load(f)
        self.assertEqual(data[0]["action"], "suppress")

    def test_pagination_with_fake_fetch(self):
        pages = [{"data": [{"email": "a@x.test"}], "has_more": True, "next_starting_after": "n" * 24},
                 {"data": [{"email": "b@x.test"}], "has_more": False, "next_starting_after": None}]
        calls = []

        def fake(key, params):
            calls.append(dict(params))
            return pages[len(calls) - 1]
        leads = L.pull_all(fake, "KEY", "ws", "camp", pause=0)
        self.assertEqual([l["email"] for l in leads], ["a@x.test", "b@x.test"])
        self.assertNotIn("starting_after", calls[0])
        self.assertEqual(calls[1]["starting_after"], "n" * 24)

    def test_pull_dry_run_makes_no_call_and_hides_key(self):
        envf = os.path.join(self.d.name, ".env")
        with open(envf, "w") as f:
            f.write("PLUSVIBE_API_KEY_ACME_TEST=SECRETKEY123\nPLUSVIBE_WORKSPACE_ID_ACME_TEST=ws1\n")
        out = run("pull-plusvibe", "--client", CLIENT, "--env", envf, "--out", os.path.join(self.d.name, "o.json"))
        self.assertIn("Dry run", out)
        self.assertNotIn("SECRETKEY123", out)


    # ---- Instantly ----
    def test_instantly_classification(self):
        c = L.classify_instantly
        self.assertEqual(c({"email": "a@x.test", "status": -2})["action"], "suppress")
        self.assertEqual(c({"email": "a@x.test", "status": -1})["reason"], "hard_bounce")
        self.assertEqual(c({"email": "a@x.test", "status": 1, "lt_interest_status": -1, "email_reply_count": 1})["reason"], "not_interested")
        self.assertEqual(c({"email": "a@x.test", "status": 1, "lt_interest_status": 1, "email_reply_count": 1})["action"], "positive")
        self.assertEqual(c({"email": "a@x.test", "status": 1, "lt_interest_status": 2})["action"], "positive")
        self.assertEqual(c({"email": "a@x.test", "status": 1, "lt_interest_status": -2})["action"], "wrong_person")
        self.assertEqual(c({"email": "a@x.test", "status": 1, "lt_interest_status": 0})["action"], "cooling")
        self.assertEqual(c({"email": "a@x.test", "status": 1, "email_reply_count": 2})["action"], "needs_review")
        self.assertEqual(c({"email": "a@x.test", "status": 3})["action"], "cooling")
        self.assertEqual(c({"email": "a@x.test", "status": 1})["action"], "in_sequence")
        # unsubscribe wins over everything else
        self.assertEqual(c({"email": "a@x.test", "status": -2, "lt_interest_status": 1})["action"], "suppress")

    def test_instantly_pagination_and_dry_run(self):
        pages = [{"items": [{"email": "a@x.test"}], "next_starting_after": "cursor1"},
                 {"items": [{"email": "b@x.test"}], "next_starting_after": None}]
        calls = []

        def fake(key, body):
            calls.append(dict(body))
            return pages[len(calls) - 1]
        leads = L.pull_all_instantly(fake, "KEY", "camp-1", pause=0)
        self.assertEqual(len(leads), 2)
        self.assertEqual(calls[0]["campaign"], "camp-1")
        self.assertNotIn("starting_after", calls[0])
        self.assertEqual(calls[1]["starting_after"], "cursor1")
        self.assertEqual(calls[0]["limit"], 100)
        envf = os.path.join(self.d.name, ".env2")
        with open(envf, "w") as f:
            f.write("INSTANTLY_API_KEY_ACME_TEST=SECRETINSTANTLY99\n")
        out = run("pull-instantly", "--client", CLIENT, "--env", envf, "--out", os.path.join(self.d.name, "i.json"))
        self.assertIn("Dry run", out)
        self.assertNotIn("SECRETINSTANTLY99", out)

    def test_ingest_instantly_and_wrong_person_step(self):
        leads = [{"email": "quiet@client7.test", "status": 1, "lt_interest_status": -2, "timestamp_last_contact": "2026-11-04T09:00:00Z"},
                 {"email": "unsub@client0.test", "status": -2}]
        lf = os.path.join(self.d.name, "inst.json")
        with open(lf, "w") as f:
            json.dump({"items": leads}, f)
        ev = os.path.join(self.d.name, "inst-events.json")
        run("ingest", "--source", "instantly", "--input", lf, "--out", ev)
        out = run("step", "--db", self.db, "--client", CLIENT, "--events", ev, "--apply", "--today", "2026-11-06")
        self.assertEqual(self.state("quiet@client7.test"), "wrong_person")
        self.assertEqual(self.state("unsub@client0.test"), "unsubscribed")
        self.assertIn("'wrong_person': 1", out)

    # ---- SmartLead ----
    def test_smartlead_classification(self):
        c = L.classify_smartlead
        self.assertEqual(c({"email": "a@x.test", "status": "INPROGRESS", "category": "Do Not Contact"})["reason"], "do_not_contact")
        self.assertEqual(c({"email": "a@x.test", "status": "BLOCKED"})["action"], "suppress")
        self.assertEqual(c({"email": "a@x.test", "status": "STOPPED", "category": "Not Interested"})["reason"], "not_interested")
        for cat in ("Interested", "Meeting Request", "Information Request"):
            self.assertEqual(c({"email": "a@x.test", "status": "STOPPED", "category": cat})["action"], "positive")
        self.assertEqual(c({"email": "a@x.test", "status": "COMPLETED"})["action"], "cooling")
        self.assertEqual(c({"email": "a@x.test", "status": "STOPPED"})["action"], "needs_review")
        self.assertEqual(c({"email": "a@x.test", "status": "INPROGRESS"})["action"], "in_sequence")
        self.assertEqual(c({"email": "a@x.test", "status": "INPROGRESS", "is_unsubscribed": "true"})["action"], "suppress")
        self.assertEqual(c({"email": "a@x.test", "status": "COMPLETED", "category": "Some Custom Label"})["action"], "needs_review")

    def test_ingest_smartlead_csv_with_map(self):
        csvf = os.path.join(self.d.name, "sl.csv")
        write_csv(csvf, ["Email", "Lead Status", "Lead Category"], [["quiet@client7.test", "STOPPED", "Not Interested"], ["finished@client6.test", "COMPLETED", ""]])
        mp = os.path.join(self.d.name, "slmap.json")
        with open(mp, "w") as f:
            json.dump({"email": "Email", "status": "Lead Status", "category": "Lead Category"}, f)
        ev = os.path.join(self.d.name, "slev.json")
        run("ingest", "--source", "smartlead", "--input", csvf, "--map", mp, "--out", ev)
        with open(ev) as f:
            data = json.load(f)
        self.assertEqual([d["action"] for d in data], ["suppress", "cooling"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
