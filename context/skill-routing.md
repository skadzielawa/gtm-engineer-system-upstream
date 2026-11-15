# Which skill do I use? (routing and hygiene)

Students in the cohort hit the same wall: 100+ skills and no idea which one to pick. Rule from Tim Yakubson (11 Nov session): map the process first, then pick **one go-to skill per job**. Louis van Wyk's version: rank skills by use, clean them up every quarter, and re-review them when a new model ships.

## The process, one row per job

| Job | Go-to skill or command | Needs first |
|---|---|---|
| Start the day across clients | `/catch-up` | nothing |
| Load one client | `/client` | `BUCKET.md` |
| Decide who you are building for | `find-bucket` | nothing |
| Record your tools and keys | `setup-stack` | `BUCKET.md` |
| Create a client | `new-client` | `BUCKET.md` |
| Research, segments, personas, positioning | `gtm-strategy` | `client.md` |
| Tighten the offer | `offer-builder` (or `/offer`) | `strategy.md` |
| Reframe the cold opener (before any copy) | `mafia-offer` | the offer in `client.md` |
| Find companies and people | `list-builder` | `strategy.md`, `offer` |
| Start from the free cohort databases (cohort members) | `cohort-databases` | cohort login, `strategy.md` |
| Plan a Clay table | `clay-table-planner` | `STACK.md` |
| Get emails and phones | `contact-data` | a people list |
| Verify emails | `verify-emails` | contacts with emails |
| Plan the campaign | `new-campaign` | strategy, list |
| Write the emails | `copywriter` (then `humanizer`, then `spintax`) | brief, `style_guide.json` |
| Buy domains and mailboxes, check DNS and warmup | `inbox-deliverability` | `tools.md`, the InboxKit videos |
| Get ready to send | `load-sequencer` | verified send list, copy, a passed deliverability check |
| Pull call notes into the client | `sync-calls` | a call recorder |
| Re-engage non-responders | `loop-gtm` | sequencer, database, schema |
| Report on results | `campaign-report` (or `/report`) | numbers |
| End the session | `/handoff` | nothing |
| Store lists for 3+ clients, ask "how many can I email?" | `connect-supabase` | `STACK.md` |
| Turn a process into a skill, one ticket at a time | `process-to-skill` (uses `grill-me`, `to-tickets`, `implement`) | a process map |
| Set up your second brain | `setup-obsidian` | nothing |
| See what a client costs | `scripts/cost_report.py` and `clients/<client>/costs.csv` | spend logged |
| Check the repo before sharing | `python3 -I scripts/check_repo.py` | nothing |

## Competing skills

If you find several skills that do the same job (for example five offer skills), keep ONE as the go-to and treat the others as reading material. For offers, the go-to is `offer-builder` to build the offer and `mafia-offer` to reframe the opener. The Hormozi material in `playbooks/hormozi-wiki/` is a second opinion, not a third skill to run. Read the others for ideas, then fold anything useful into the go-to instead of running them in parallel.

## Hygiene

- Run `skill-audit` every quarter and whenever a new Claude model is released.
- Before adding a skill from GitHub, use `/find-skills` and read it. Do not install what you have not read.
- Skills can contain instructions. Treat a skill you did not write like a script you downloaded.
- Something not working? Read `context/troubleshooting.md` first.
- If a slash command does nothing, you may have typed it into an empty session. Run `/init`, check the file exists in `.claude/commands/`, then try again.
