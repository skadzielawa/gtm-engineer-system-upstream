---
name: loop-gtm
description: >
  Run the Loop GTM database motion with the bundled script: keep your market in a
  database, pull sequencer results, suppress unsubscribes and bounces FIRST, park
  non-responders for 14 to 30 days, return them to the eligible pool with new
  copy, max 3 attempts. PlusVibe and Instantly can be pulled directly, SmartLead
  works from an export. Use when someone says "loop gtm", "re-engage
  non-responders", "sync campaign results", "eligible pool", "recontact".
---

# Loop GTM

The idea (Louis van Wyk, 11 Nov 2026): find and verify your whole market once, store it, and keep cycling the same people through improved campaigns instead of building new lists. Finding and verifying emails is the expensive part, recontacting is nearly free, and replies tell you how to improve the copy.

**Louis's and ours.** The loop idea, the twice-daily sync, the 14 to 30 day timer, the eligible pool and the "worth it from 3+ clients or 50k+ contacts per month reached out to" advice are his. The state machine, the suppression rules, the 3-attempt cap and the script are ours. No public code for the Loop exists (we searched), so the script was built here and tested offline.

## What works today, and what does not (honest status)

| Piece | Status |
|---|---|
| Local database, the state machine, suppression first, timers, attempts cap | **Built and tested offline** (18 tests, invented data) |
| PlusVibe: read lead statuses with `pull-plusvibe` | Built from PlusVibe's published API docs. **The live call is untested** (no key here) |
| Instantly: read lead statuses with `pull-instantly` | Built from Instantly's published API v2 docs (a read only search request). **The live call is untested** |
| SmartLead | A classifier for SmartLead's documented statuses and categories, working from a **JSON or CSV export**. A **direct API pull is not built**: the pages we could read do not publish the lead record fields or the paging for listing leads, and SmartLead puts the API key in the URL |
| Reply classification | Claude reads the replies and runs `resolve`. Each tool's own labels help (PlusVibe INTERESTED and NOT_INTERESTED, Instantly interest status, SmartLead categories) |
| Running unattended twice a day | **Not built.** The local database lives on one computer, so an unattended run needs that computer on, or a shared database (Supabase). See "Scheduling" |
| Supabase as the shared database | Schema exists (`connect-supabase/references/loop-schema.sql`). The script does not use it yet. Use Supabase for read-only questions today |

## Prerequisites

1. `BUCKET.md` and `STACK.md` exist. `clients/<client>/tools.md` names this client's sequencer (each client can differ).
2. Contacts are verified (`contact-data`, `verify-emails`). Only verified contacts enter the pool.
3. The repo is **private**. This skill handles personal data. The database and downloads are git-ignored.
4. At least one campaign has been loaded and has run, or there is something to ingest.

## Hard rules

1. **Suppressions are written first, always, and are permanent.** The database refuses to delete them. Unsubscribes, "stop" replies, recipient hard bounces, a plain "not interested", and invalid emails are suppressed.
2. **A plain "not interested" is a refusal.** Recontacting after an explicit no is the highest complaint risk. This is our rule, not Louis's. Change it only by editing the script on purpose, and write it in `STACK.md`.
3. **Positive replies leave the loop.** They go to a person or the CRM, never back into a sequence.
4. **Sender-side bounces do not blame the contact.** PlusVibe marks bounces as `SENDER` (your mailbox or domain) or `RECIPIENT` (the address). A sender bounce triggers an alert and the `inbox-deliverability` checks.
5. Recontact window **14 to 30 days** (the script refuses anything else). Choose per client: 14 for small TAMs, fast buyers, fresh copy and healthy mailboxes; 21 to 30 for big pools, strict markets or weak mailbox health.
6. **Maximum 3 attempts** per person, then `dormant`. A **new copy variant** every pass, never identical text.
7. **Dry run first, always.** Every command that writes is a dry run until `--apply`. Run the loop in dry run for the first week and read the output.
8. **Nothing here starts a campaign.** `next-batch` writes a CSV for you to load into a **paused** campaign yourself.
9. A reply with no label is `needs_review`: held, never recontacted, until Claude or a human classifies it.
10. Keys come from `.env` and are never printed. Reply text is personal data, keep it out of Git.
11. Compliance: this is not legal advice. UK corporate email is lighter-touch, but sole traders and some partnerships count as individuals, and UK GDPR rights to object still apply. Several EU countries are stricter (Germany is widely seen as strict on B2B cold email). Ask a lawyer about the rules per country, how long you may keep non-responder data, and whether you need a documented legitimate interests assessment. Always include sender identity and a working opt-out.
12. No em dashes or en dashes.

## The states

```
new -> eligible -> in_sequence -> positive_reply   (leaves the loop)
                              -> cooling -> eligible again after 14 to 30 days (max 3 attempts, then dormant)
                              -> needs_review (a reply nobody has classified)
                              -> unsubscribed, bounced_hard   (permanent, written first)
wrong_person: re-enrich, do not recontact the old address
```

## The run

The script is `.claude/skills/loop-gtm/scripts/loop_gtm.py`. Run it from the repo root with `python3 -I`. Pick a database path per client, for example `clients/<client>/loop/loop.sqlite` (git-ignored).

1. **Once:** `loop_gtm.py init --db clients/<client>/loop/loop.sqlite`
2. **Load contacts:** `import-contacts --db ... --client <client> --csv clients/<client>/lists/<date>-send-list.csv` (dry run, then `--apply`). The CSV needs `email` and `email_status`. Only `verified` go into the pool.
3. **Get the next batch:** `next-batch --db ... --client <client> --limit 100 --out batch.csv`. Load `batch.csv` into a **paused** campaign with a **new copy variant**. Then `mark-loaded --db ... --client <client> --file batch.csv --campaign-id <id> --variant v2 --apply`.
4. **After the campaign has run, pull results:**
   - PlusVibe: `pull-plusvibe --client <client> --campaign-id <id> --out leads.json` (add `--run` to make the read-only call). Keys: `PLUSVIBE_API_KEY_<CLIENT>` and `PLUSVIBE_WORKSPACE_ID_<CLIENT>` in `.env`. Then `ingest --source plusvibe --input leads.json --out events.json`.
   - Instantly: `pull-instantly --client <client> --campaign-id <id> --out leads.json` (add `--run`). Key: `INSTANTLY_API_KEY_<CLIENT>` in `.env`, with the `leads:read` scope. Then `ingest --source instantly --input leads.json --out events.json`. Instantly does not say whether a bounce was your mailbox's fault, so bounces are suppressed cautiously. Watch your bounce rate.
   - SmartLead: export the campaign's leads (CSV or JSON), then `ingest --source smartlead --input export.csv --map map.json --out events.json`. Help the person build `map.json` from the export's headers, for example `{"email":"Email","status":"Lead Status","category":"Lead Category"}`, and check the first rows by eye. SmartLead's documented statuses are STARTED, INPROGRESS, COMPLETED, PAUSED, STOPPED, BLOCKED, and its default categories are Interested, Meeting Request, Not Interested, Do Not Contact, Information Request, plus your custom ones. A custom category is held for review, never recontacted automatically.
   - Anything else: `ingest --source csv --input export.csv --map map.json --out events.json` with the canonical fields (`email`, `status`, `label`, `bounce_type`, `last_sent_at`, `campaign_id`, `replied_count`, and true or false columns `unsubscribed`, `bounced`, `replied`, `completed`).
5. **Apply the results:** `step --db ... --client <client> --events events.json --recontact-days 14` (dry run, read it, then `--apply`). Order inside: suppressions first, then positives, reviews and parking, then release of anyone whose timer ended.
6. **Settle replies that need a person:** read the replies (PlusVibe's inbox or the export), then `resolve --email ... --as positive|ooo|not_now|wrong_person|stop|not_interested --apply`. A reply the tool already marked as wrong person goes straight to `wrong_person`, so re-enrich that contact instead of recontacting the old address.
7. **Look at the numbers:** `stats --db ... --client <client>`. If the step reported sender-side bounces, stop and run `inbox-deliverability`.
8. **Write the note:** `clients/<client>/reports/<date>-loop.md` with counts by state, positives, suppressions added, the bounce picture and the next batch. `/catch-up` reads it. Weekly, group replies by copy variant, find what worked, and draft the next variant with `copywriter` for the person to approve.

Pause everything and run the deliverability checks if the bounce rate passes 1 percent or complaints pass 0.1 percent (the thresholds `inbox-deliverability` uses).

## Scheduling (twice a day)

Running it by hand is the honest starting point. Unattended runs have a catch: the database is a file on one computer.

- **Always-on computer:** a local scheduler (cron on Mac or Linux, Task Scheduler on Windows) can run the pull, ingest and `step` in dry run mode and write a report. Keep `--apply` for a human at first.
- **GitHub Actions cron** (UTC by default, minimum 5 minutes, runs only on the default branch, can be delayed under load, runners are wiped after each run): fine for the pull and the report, but the database would be lost each run. It needs a shared database, so use Supabase for that route (not built yet).
- **Claude Code scheduled tasks** (`/schedule`, cloud, needs a paid plan, minimum one hour, uses plan usage, network access must allow your sequencer and database): unattended runs cannot ask for approval, so give them read-only tools only.
Do not run `--apply` unattended until the dry runs have been clean for a week and you trust the output.

## Supabase (for sharing and for questions)

The same states and tables exist in Postgres: run `connect-supabase/references/loop-schema.sql`. Today use it for **read-only questions** ("how many contacts can I email?") through the read-only, project-scoped Supabase connection described in `connect-supabase`, and import with the dashboard CSV import. A Supabase backend for this script is the next build.

## Risks and the rule for each

| Risk | Rule |
|---|---|
| List decay | Re-verify addresses older than 90 days before loading them again |
| Hammering one market | 3 attempts, 14 day minimum gap, pause on bounce or complaint thresholds, rotate mailboxes |
| Copy fatigue | New variant every pass |
| Agent mistakes | Suppression first, dry run first, a human loads and starts campaigns |
| Empty pool | Alert, then add new companies with `list-builder` |
| Personal data | Private repo, database and downloads git-ignored, minimal reply text |
