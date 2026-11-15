# Replay Louis's session

Louis van Wyk's session on 11 Nov 2026 (Clay GTM Engineer Cohort #1, "Claude Code for GTM engineering") showed a stack and a set of habits. This guide lets you do every one of them yourself, in order, and check you got the result. Tick each box when you have the evidence.

**What each tool is for, in one line each**
- **Claude Code** does the work, using the skills in this repo.
- **GitHub** is the filing cabinet: your context, notes, lists and copy, so nothing is lost between chats. Keep it **private**.
- **Supabase** is the shared database for a big market. Optional until you have 3+ clients or 50k+ contacts per month reached out to.
- **Obsidian** is your second brain for what has worked, as plain markdown.
- **Your sequencer** (PlusVibe, SmartLead, Instantly) does the sending. Claude never starts a campaign.

Compare your results with the example clients in `clients/` (all invented or anonymized): `example-co` is a finished client, `example-ledger-co` is half done, and the three others show different tools and shapes.

## Part 1: Set up (the foundation)

1. **Install and open the repo** in Claude Code. Run `/init` so Claude reads the repo. Check: Claude can describe the folder layout. [ ]
2. **Save it to your own private GitHub repo** with the `connect-github` skill. Check: the repo page says Private, and `git config core.hooksPath` prints `.githooks`. [ ]
3. **Find your bucket** with `find-bucket`. Check: `BUCKET.md` exists. [ ]
4. **Record your tools** with `setup-stack`, including your call recorder (Fathom is free). Check: `STACK.md` exists and `.env` holds your keys, never the chat. [ ]

## Part 2: The core loop Louis ran live

5. **`/new_client`** (here: `new-client`) for a practice client. Check: `clients/<slug>/client.md` and `tools.md` exist. [ ]
6. **`/client <slug>`** at the start of a session loads everything. Check: you get the short brief with Bucket, Strategy, Angle, Offer, Tools. [ ]
7. **`gtm-strategy`**. Check: `strategy.md` has all five sections, with real buyer language in the language bank. Compare with `clients/example-co/strategy.md`. [ ]
8. **Offer engineering**, which Louis called the new core skill: `offer-builder`, then `mafia-offer` to reframe the opener. Try the two extra angles he showed for small markets: the company-address email ("I have a business opportunity for {company}, who should I speak to?") and the referral email (to someone near your ICP). Check: you have a one-line offer that passes the five checks and a reframed opener. [ ]
9. **`/find-skills`** to search GitHub for a skill, and read it before you add it. Check: you can say what the skill does before installing. [ ]
10. **`/humanizer`** on every email and client-facing text. Check: no dashes, no "not X but Y" lines. [ ]
11. **`/handoff`** at the end. Check: `HANDOFF.md` has a "Start here next time" line. [ ]
12. **`/catch-up`** the next morning. Louis uses this when staff share a repo. Check: it ranks what needs you across clients. [ ]

## Part 3: The list and the data (build it properly)

13. **Choose the method before the tool.** Run `list-builder`. Check: you wrote the ICP (company-level, contact-level, triggers) and a method plan using at least two of the six methods. [ ]
14. **QA a small sample**: 5 then 10 companies, spot check by hand, compare two providers with `compare_providers.py`. Check: you can say which provider or waterfall you chose and why, from your own numbers. [ ]
15. **Contacts**: `contact-data` (free first), then `verify-emails`. Check: `<date>-send-list.csv` contains verified emails only. [ ]
16. **Where Louis's data stack idea fits:** the unlimited-data tools are one of the six methods (Method 6), good for high volume, and always tested on a sample first. [ ]

## Part 4: The Loop (the part everyone asked about)

17. **Understand it:** keep your whole market in a database, pull sequencer results twice a day, suppress first, park non-responders for 14 to 30 days, return them to the eligible pool with a new variant. Read `.claude/skills/loop-gtm/SKILL.md`. [ ]
18. **Run it on invented data first:** `python3 -I .claude/skills/loop-gtm/scripts/test_loop_gtm.py` should end with `OK`. [ ]
19. **Run it for real, in dry run:** `init`, `import-contacts`, `next-batch`, load a PAUSED campaign yourself, `mark-loaded`, later `pull-plusvibe` or `pull-instantly` (for SmartLead, export the leads and use `ingest --source smartlead`), then `ingest`, `step`. Check: the dry run output makes sense before you add `--apply`. [ ]
20. **Ask "how many contacts can I email?"**: connect Supabase read-only (`connect-supabase`, `references/supabase-questions.md`) and ask Claude. Check: it answers from the `eligible_pool` view and cannot change anything. [ ]
21. **Schedule it** only after a clean week of dry runs. Read the scheduling section first. [ ]

## Part 5: Calls, team and your own processes

22. **Sync a call** into the client with `sync-calls`. Louis's version: a recorder feeds your repo daily. Check: a note in `clients/<slug>/calls/` and a `proposed-updates.md` you approve line by line. [ ]
23. **Work with other people** in one repo: read `context/shared-repo-workflow.md`, pull first, one owner per client. [ ]
24. **Keep your second brain**: `setup-obsidian`. Check: your first anonymized winning-campaign note exists in `brain/`. [ ]
25. **Map a process on Whimsical** (the homework): `context/whimsical-process-map-homework.md`. [ ]
26. **Turn it into a skill** with `process-to-skill`: map, `grill-me`, spec, `to-tickets`, then `/implement 01` in a fresh chat for each ticket. Check: one ticket done with evidence. [ ]
27. **Keep your skills tidy**: ranking by use, cleaning up each quarter, re-reviewing when a new model ships. Run `skill-audit`. [ ]

## Part 6: Money and safety

28. **Know what a client costs:** `context/cost-table.md`, and log spend in `clients/<slug>/costs.csv`, then `python3 -I scripts/cost_report.py --client <slug>`. [ ]
29. **Sending setup:** `inbox-deliverability`, with the community video, lesson and the calculator. Check: the DNS audit passes and mailboxes are warmed before `load-sequencer`. [ ]

## What this guide cannot promise yet

- The PlusVibe and Instantly pulls follow the published APIs and have not been run against live accounts. SmartLead works only from an export for now.
- Running the Loop unattended needs a shared database. Today a human runs it.
- Links Louis promised (his repos and videos, the ColdIQ MCP) are not here until Tim has them.
- Compliance notes are guidance, not legal advice.
