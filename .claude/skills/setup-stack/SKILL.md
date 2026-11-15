---
name: setup-stack
description: >
  Ask which tools the person already has (call recorder, data, email verifier,
  sequencer, LinkedIn tool, CRM, database), record them in STACK.md, and set up
  a local .env for their API keys. Use right after find-bucket, at the very start
  of a new repo, or when someone says "set up my tools", "my tech stack", "which
  tools do I need", "add an API key". Also use if STACK.md is missing and someone
  asks for contact data, sending, call sync or reporting.
---

# Setup stack (Phase 0.5)

Everyone brings their own tools. This skill finds out what the person already has, records it in `STACK.md`, and gets their access ready, so no later skill has to guess. Read `context/tech-stack.md` once per session.

## Rules

1. One question at a time. Wait for the answer. Plain words.
2. **Free first.** For every category, start from what they already have, then the free option, then paid. Never push a paid tool. Say the cost before recommending anything that costs money.
3. **Never ask for an API key in the chat.** Keys go in a local `.env` file the person fills in themselves. If a key appears in the chat anyway, tell them to ignore it, do not copy it anywhere, and suggest they rotate it.
4. Before writing `.env`, confirm it is ignored. If this folder is a Git repo, run `git check-ignore .env`. If it is not a Git repo yet (before `connect-github`), check that `.gitignore` contains a line `.env`. If it is not ignored, fix `.gitignore` first.
5. Do not test a key by sending, enriching or spending anything. Test with a free read call (account info) only, and only if they ask.
6. No em dashes or en dashes.

## Steps

1. If `STACK.md` exists, read it, summarise it in 5 lines, and ask what changed. Otherwise continue.
2. Read `BUCKET.md` for context (Bucket C usually needs the database sooner, Bucket D usually stays on free tools). Explain: `STACK.md` holds YOUR defaults. Each client can use a different email sequencer or LinkedIn tool, and that is recorded per client in `clients/<client>/tools.md` by `new-client`.
3. **Cohort free tools.** Ask: "Are you in the Unlock GTME cohort?" If yes, show this list and ask which ones they actually have access to. They can pick several, and tell you about any other tools they use (add those as extra rows):

   | Cohort free tool | Used for | .env variable |
   |---|---|---|
   | Clay | company and people data, enrichment, tables (`connect-clay`, `clay-table-planner`) | none, signs in by browser |
   | Cornersight | social signals: tracks LinkedIn engagement (likes, comments) on profiles and keywords to find active leads | none unless it gives you a key |
   | HeyReach | LinkedIn automation | `HEYREACH_API_KEY` |
   | Twain | AI copywriting. You have it write copy, then teach AI to reverse engineer how Twain wrote it, so Claude writes copy in that style after Twain. Access is given after the copywriting session in the cohort | none unless it gives you a key |
   | Loopster | data and enrichment lookups. **Access is to be confirmed with the FullEnrich team**, so mark it `waiting` until you have it | `LOOPSTER_API_KEY` |
   | Company Enrich | company and contact enrichment | `COMPANY_ENRICH_API_KEY` |

   For each one ticked, ask: "Can you log in or do you already have a key, or are you still waiting for access?" Record `ready` or `waiting` (Twain is `waiting` until the copywriting session). Mark the Source as `cohort`. Tools they are not sure about stay unticked, never assume access.
   If they are not in the cohort, skip this step and continue.
4. Go through the categories below in order. For each: ask "Which of these do you already have, if any?", list the options from `context/tech-stack.md`, and say which is free. If they have none, record `none yet` and the free default. Skip categories they say they do not need.

   | Category | Why we ask | Free default |
   |---|---|---|
   | Call recorder | `sync-calls` turns calls into client notes | **Fathom** (recommended, the free plan is enough). Others: Fireflies, Granola, Otter, or pasted transcripts |
   | Company and people data | `list-builder` | Free web research, then Clay free plan |
   | Contact data (emails, mobiles) | `contact-data` | Their own CRM and the client's lists first, then paid with approval |
   | Email verification | `contact-data` | Their tool's own check if it has one, then a paid verifier with approval |
   | Sequencer (default only) | sending and `loop-gtm`. Every client can use a different one, so the real choice is made per client in `clients/<client>/tools.md` | None yet (no free sequencer is recommended for real volume) |
   | LinkedIn tool (default only) | multichannel. Also chosen per client | None yet |
   | Domains and mailboxes | `inbox-deliverability` | InboxKit through the community white label, links and videos in `.claude/skills/inbox-deliverability/references/inboxkit-setup.md` |
   | CRM | tracking replies and deals | A spreadsheet |
   | Database | `connect-supabase` and `loop-gtm` | Not yet. Add at 3+ clients or 50k+ contacts per month reached out to |
   | Clay | tables and enrichment | Free plan, own account |

5. For each tool they have, write a row with: tool, plan (free or paid, if they know), what it is used for, and the `.env` variable name (use the names in `.env.example`, add a new one if needed).
6. Create `.env` by copying `.env.example` (blank values) if `.env` does not exist. Tell them: "Open `.env` in your editor and paste each key after the equals sign. Do not paste keys here. Tell me when you are done and I will check the names are filled, without reading the values." Check by testing whether each variable is non-empty, never print values.
7. Write `STACK.md` using the template below. Show it and ask: "Anything wrong?"
8. Tell them which skills are now unlocked or still blocked (for example: `sync-calls` needs a call recorder, `loop-gtm` needs a sequencer and a database).
9. Next step: `new-client`. Offer to save to GitHub (only `STACK.md`, never `.env`).

## STACK.md template

```markdown
# Stack

Date set: <date>
Rule: free first, paid only with approval.
In the Unlock GTME cohort: <yes / no>

| Category | Tool | Source (own or cohort) | Plan | Used for | .env variable | Status (ready, waiting, key added) |
|---|---|---|---|---|---|---|
| Call recorder | Fathom | own | free | sync-calls | FATHOM_API_KEY | key added / not yet |
| Company and people data | free web research, Clay | cohort | free | list-builder | none (Clay signs in by browser) | ready |
| Cohort databases | cohort downloads | cohort | free | cohort-databases | none (manual download) | ready / no login |
| Social signals | Cornersight | cohort | | | | ready / waiting |
| LinkedIn tool | HeyReach | cohort | | | HEYREACH_API_KEY | ready / waiting |
| Outreach copy | Twain | cohort | | | | waiting (given after the copywriting session) |
| Data and enrichment | Loopster | cohort | | contact-data | LOOPSTER_API_KEY | ready / waiting |
| Data and enrichment | Company Enrich | cohort | | contact-data | COMPANY_ENRICH_API_KEY | ready / waiting |
| Contact data | none yet | | | contact-data | | free sources only |
| Email verification | none yet | | | contact-data | | |
| Sequencer | | | | loop-gtm, sending | | |
| CRM | | | | | | |
| Database | none yet (add at 3+ clients or 50k+ contacts per month reached out to) | | | | | |

## Notes
- Anything that does not fit the table, including other tools the person uses:
```
