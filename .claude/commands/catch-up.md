---
description: Morning command. Scans every client and says what to work on first. Run it before /client.
---

# /catch-up

Use this at the start of the day when you run more than one client (Bucket C), or when you have been away. It reads every client and ranks what needs you. Then you pick one and run `/client`.

## Rules

1. Read only. Do not create, change or delete anything.
2. Plain words, short lines. No em dashes or en dashes.
3. Never print API keys, tokens or passwords.
4. Skip `clients/_template/`, `clients/example-co/` and `clients/example-ledger-co/` unless the person says "include the examples" (useful for learning what the brief looks like).
5. Never open a transcript file. Use call summaries only.
6. Dates: judge age by the dates written in the files (the `Updated:` line in `HANDOFF.md`, the `Date:` line and filename of a call note, the date in a file name), never by when the file was last saved on disk. "Newest file" in `calls/` means the newest call note by date. Ignore `proposed-updates.md`, `.last-sync` and `transcripts/`.

## Steps

1. Read `BUCKET.md` and `STACK.md` if they exist. If `BUCKET.md` is missing, say so and offer `find-bucket`. If `STACK.md` is missing, say so and offer `setup-stack`.
2. List the folders in `clients/` (skip `_template` and the example clients, unless asked). If there are none, say so and offer `new-client`.
3. For each client, read only what is quick to read:
   - `HANDOFF.md`: the "Start here next time" line, open questions, and its date
   - `strategy.md`: which of the five Phase 1 sections are empty
   - the date of the newest file in `lists/`, `campaigns/`, `copy/`, `reports/` and `calls/`
   - the newest file in `calls/` (summary and action items only), if the folder exists, and whether `calls/proposed-updates.md` is waiting for review
   - `tools.md`: is the sequencer, LinkedIn tool and mailbox provider set for this client? Is anything `waiting` or missing?
   - for clients with a running campaign: the newest note from `loop-gtm`, if it exists
4. Score each item and rank across all clients. Highest first:
   - something blocked by a missing prerequisite (no strategy, no contacts verified)
   - a promise or action item WE owe from a recent call, with its date and how overdue it is
   - a campaign with results that nobody has looked at, or contacts due for re-contact
   - a handoff older than 7 days
   - everything else
   Things the CLIENT or someone else owes us are never ranked as work for the person. They go in "Waiting on others", with how overdue they are.
5. Print a short brief, no more than 12 lines:

```
Today, <date>
Bucket: <A to D>   Clients: <n>
1. <client>: <one line, what and why>
2. <client>: <one line>
3. <client>: <one line>
Waiting on others: <items from calls or handoffs that depend on someone else>
Stale: <clients whose HANDOFF `Updated:` date or newest dated file is more than 14 days old>
Setup gaps: <missing BUCKET.md, STACK.md, no call recorder, clients with no tools.md or no sequencer>
```

6. Ask: "Which one do you want to start with?" When they answer, run `/client <name>` for that client and continue from there. At the end of the session, run `/handoff` for the same client.
