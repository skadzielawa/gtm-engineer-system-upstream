---
description: Start a session by loading one client and all of its context. Run this first, every time.
argument-hint: "[client folder name, optional]"
---

# /client

Use this at the start of every session or new project. It loads the client you are working on so Claude has the full context before doing anything.

## Rules

1. Plain words. Short sentences. No em dashes or en dashes.
2. Read only. Do not create, change, or delete files in this step.
3. Never print API keys, tokens, or passwords, even if you see them.
4. Dates: judge age by the dates written in the files (the `Updated:` line in `HANDOFF.md`, the `Date:` line and filename of a call note, the date in a file name), never by when the file was last saved on disk. "Newest file" in `calls/` means the newest call note by date. Ignore `proposed-updates.md`, `.last-sync` and `transcripts/`.
5. Never do real work in `clients/_template/`, `clients/example-co/` or `clients/example-ledger-co/`. The two example clients are fictional, safe to read and learn from, and are labelled "(example)" when you list clients.

## Steps

1. If the student typed a name after `/client` (for example `/client acme`), use `clients/<name>/`. If not, list the folders in `clients/` (skip `_template`, label the two example clients "(example)") and ask: "Which client are we working on today?" If there are no real clients yet, say so and offer to run the `new-client` skill.
2. If the folder does not exist, say so, show the closest match, and ask. If `client.md` is missing, offer to run `new-client`. Do not guess the ICP or offer.
3. Read `BUCKET.md` and `STACK.md` in the repo root first. If `BUCKET.md` is missing, say so and offer `find-bucket` before anything else. If `STACK.md` is missing, say so and offer `setup-stack`, but carry on (it only blocks contact data, sending and call sync).
   Then read in this order:
   - `clients/<name>/client.md` in full
   - `clients/<name>/strategy.md` in full (the Phase 1 output). If it is missing or has empty sections, say so and offer to run the `gtm-strategy` skill. Do not offer list building, campaigns or copy until strategy is done.
   - `clients/<name>/tools.md` if it exists (this client's sequencer, LinkedIn tool and mailbox provider, which override `STACK.md`). Never print or ask for keys.
   - `clients/<name>/HANDOFF.md` if it exists
   - the newest note in `clients/<name>/calls/` if the folder exists (summary and action items only, never open anything in `calls/transcripts/`)
   - the newest `*-loop.md` or `*-deliverability.md` in `clients/<name>/reports/` if one exists
   - the newest file in `clients/<name>/sessions/`
   - the file names in `lists/`, `campaigns/`, `copy/`, and `reports/` (open the newest one in each only if it helps)
4. Give the student a short brief, no more than 14 lines:

```
Bucket: <A, B, C or D, from BUCKET.md>
Client: <name>, <one line on what they sell>
Who we target: <ICP in one line>
Strategy: <done, or which of the 5 steps is missing>
Angle: <the main Angle from strategy.md, or "not set">
Offer: <offer in one line>
Tools: <sequencer, LinkedIn tool, mailbox provider from tools.md, or "not set, run new-client or edit tools.md">
Last call: <date, the one thing WE owe from it, and anything the client owes us, or "no call notes">
Last session: <date from the `Updated:` line of HANDOFF.md and one line, else the newest file in sessions/, else "first session">
What we have: <N lists, N campaigns, N copy files, N reports, N call notes>
Next up: <the "Start here next time" line, or the next skill in the usual order>
Open questions: <from HANDOFF.md, or "none">
```

5. Ask: "Want to pick up from there, or work on something else?" Wait for the answer.
6. Remember this client for the rest of the session. Save every output inside `clients/<name>/`. At the end, run `/handoff` for this same client.

## Tell them

"Start every session with /client and end it with /handoff. That is how Claude remembers your client between sessions."
