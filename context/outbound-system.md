# How a cold outbound system fits together

This is the bigger picture. Read it when you want to understand how the pieces connect, and where Claude Code, GitHub, your tools and the database sit. You do not need to build the whole thing at once: follow the Levels at the bottom.

Cold outbound means you write to people who do not know you yet, with a relevant offer, and you do it in a repeatable way. The system is a pipeline: decide who and what, find them, get a verified email, send safely, handle replies, then learn from the numbers and go round again.

## The map

```mermaid
flowchart TD
  A[1. Bucket, tools, client, strategy, offer] --> B[2. Find companies and people]
  B --> C[3. Contact data and verification]
  C --> D[4. Sending setup: domains, mailboxes, warmup]
  D --> E[5. Load the sequencer, paused. A human starts it]
  E --> F[6. Handle replies]
  F --> G[7. Report the numbers]
  G --> H[8. Loop: suppress, wait 14 to 30 days, try again with new copy]
  H --> E
```

Context sits beside the pipeline, not inside one step. Claude Code reads your files, GitHub stores them, your tools do the sending and enriching, and Supabase (optional) stores the people so you do not start from zero each time.

```mermaid
flowchart LR
  CC[Claude Code] --- GH[GitHub: context, skills, notes. Private repo]
  CC --- TL[Your tools: data, verifier, sequencer, LinkedIn tool]
  CC --- SB[Supabase: people, states, suppressions]
  CC --- CALLS[Call recorder: Fathom]
```

## The pieces, in plain words

**1. Bucket, tools, client, strategy, offer.** Before anything else, `find-bucket` works out whether you are a founder, in-house, an agency or a job-seeker. `setup-stack` records which tools you have. `new-client` writes `client.md`, and `gtm-strategy` writes `strategy.md`: the research, the segments, the personas and the angle. `offer-builder` and `mafia-offer` shape the offer. A great list with a weak offer still gets ignored, so do this first.

**2. Data sources.** You need companies and people. Free first: the free databases for cohort members (`cohort-databases`), public web research, then Clay's free plan. Paid databases come last and only with approval. `list-builder` does the small version.

**3. Contact data and verification.** A name and a company are not enough to send. `contact-data` finds real emails, free sources first, paid tools only with your approval and a 10 row test. `verify-emails` checks every address with your own verifier key. Never guess or invent an email. No verified status, no send.

**4. Sending infrastructure.** This is the plumbing that keeps mail out of spam.

- **Domains:** you send from domains you own, not your main website domain.
- **Mailboxes:** real mailboxes on those domains.
- **SPF, DKIM and DMARC:** DNS records that prove the email is allowed to come from you.
- **Warmup:** you start at low volume and build up so new mailboxes look like normal people.
- In this repo the `inbox-deliverability` skill walks through buying and setting these up with the community's InboxKit and audits them with a free checker.

**5. The sending tool.** This is where the campaign lives: the list, the sequence, the daily limits and the mailbox rotation. **Each client can use a different tool** (SmartLead, Instantly, PlusVibe or another, and a different LinkedIn tool). That choice is recorded per client in `clients/<client>/tools.md`. `load-sequencer` runs a 12 point check and loads the campaign **paused**. You press start in the tool yourself, Claude never does.

**6. Reply handling.** Someone writes back. A person should see it. Out of office and other automatic messages are not a real conversation. Positive replies need a fast, human follow up. `loop-gtm` classifies replies and makes sure unsubscribes are written down first.

**7. Reporting.** Sent, bounce rate, reply rate, positive replies, meetings. `campaign-report` is the simple version. Email 1 is the thing you test, so keep emails 2 and 3 fixed, test on 1,000 or more people, and judge when the campaign ends.

**8. The loop.** Find and verify your whole market once, then keep cycling the same people through improved campaigns. Details below.

**Calls.** After client calls, `sync-calls` turns the recording into notes in `clients/<client>/calls/` and proposes updates to `client.md` and `strategy.md`. Fathom is the recommended free recorder.

## Where Claude Code, GitHub, your tools and Supabase sit

- **Claude Code** is the operator. It reads your context, runs skills and helps you build lists, offers, copy and reports.
- **GitHub** is the filing cabinet. Keep the repo **private**: it holds lists, call notes and contact data.
- **Your tools** do the specialist work. They differ by person and by client, so they are recorded in `STACK.md` (your defaults) and `clients/<client>/tools.md` (per client).
- **Supabase** is optional memory. It is worth it at 3+ clients or 50k+ contacts per month reached out to, because it stops you paying to find and verify the same people twice.

They do not replace Clay, a sequencer or a CRM. They hold the context and the memory that make those tools work together.

## Connecting tools with API keys

An API is a way for two programs to talk. An API key is the password that proves it is you.

- Never paste a key into the chat.
- Never commit a key to GitHub.
- Put keys in a `.env` file in the project folder (plain text, `NAME=value` lines). `.env.example` shows the names.
- `.env` is in `.gitignore`. Check with `git check-ignore .env` before you commit.
- Several clients on the same tool? Add the client name to the variable, for example `SMARTLEAD_API_KEY_BRIGHTLEDGER`.
- If a key leaks, revoke it in the tool and create a new one.

## The loop (Loop GTM)

You keep the whole market in a database. A scheduled agent checks your sending tool twice a day. People who finished a campaign without replying go on a 14 to 30 day timer, then return to an eligible pool and get emailed again with improved copy. The expensive part (finding and verifying) is paid once, so recontacting is nearly free.

Safety rules that never bend: unsubscribes, "stop" replies, hard bounces, complaints and a plain "not interested" are suppressed permanently and written first. Positive replies leave the loop for a human. Three attempts maximum per person, and a new copy variant every pass. Dry run for the first week. See `.claude/skills/loop-gtm/SKILL.md`. Source: Louis van Wyk, 11 Nov 2026.

## The levels (a roadmap)

**Level 1: strategy and copy.** Bucket, stack, client, strategy, offer, a small list, a campaign brief and humanized emails. No paid tools needed.

**Level 2: real contacts.** Cohort databases or Clay, then `contact-data` (free first) and `verify-emails`. Still no sending.

**Level 3: sending.** Domains, mailboxes and warmup with `inbox-deliverability`, a sequencer chosen per client, and `load-sequencer` with the 12 point check. Loaded paused, started by you.

**Level 4: the loop.** `loop-gtm`, with a database and a scheduled agent. Worth it at 3+ clients or 50k+ contacts per month reached out to.

When you are unsure what to do next, finish the Level you are on before adding a new tool. If something breaks, see `context/troubleshooting.md`.
