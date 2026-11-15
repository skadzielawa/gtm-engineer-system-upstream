# What this costs, and how to track it per client

Two parts: a table of what each tool charges (so you can quote and plan), and a per-client ledger (so you know what each client actually costs).

**All prices here are examples from the cohort sessions and public pages, as of 15 Nov 2026. Prices change, so check each tool's own pricing page before you promise a client anything.** Anything marked "calculator" comes from the community's cold email infrastructure calculator, which uses the Forge products' prices as of Aug 2026. The community's own buying page (https://infra.unlockgtme.com/) may charge differently.

## What costs money (and what does not)

| Item | What drives the cost | Example figure | Free option |
|---|---|---|---|
| Claude plan | per person, per month | a paid plan is required for Claude Code | none |
| GitHub | repos | private repos are free | yes |
| Fathom (call recorder) | none on the free plan | free | yes, recommended |
| Obsidian | none | free app | yes |
| Cohort databases | none for members | free with cohort login | yes |
| Supabase | per project, per month | about $25 a month covered 7 clients (Louis, 11 Nov). Check current pricing | free tier for a first client |
| Clay | data credits and action credits for everything you do | free plan has limits (about 50 results a search). Waterfalls are the expensive part. Verification inside Clay costs roughly 3 to 4 times a direct verifier (Tim) | free plan |
| Contact finders (Prospeo, AI Ark, FullEnrich) | per lookup, per credit | varies by plan, run a 10 row test first | Loopster access is to be confirmed with the FullEnrich team. Do not assume FullEnrich is included free |
| Email verification (for example ZeroBounce) | about 1 credit per email | varies by plan | none |
| Domains | per domain per year | $14 a year each (calculator) | none |
| Mailboxes, Google Workspace and Microsoft 365 | per mailbox per month | $4.50 (calculator, Primeforge) | none |
| Mailboxes, SMTP on shared IPs | per mailbox per month | $3.00 (calculator, Mailforge) | none |
| Warmup | per mailbox per month | $10 each (calculator, Warmforge). The calculator calls warmup the biggest line item | none |
| Dedicated IPs | only above about 300,000 emails a month | not worth it before that (calculator, citing the vendor) | none |
| Email sequencer (SmartLead, Instantly, PlusVibe) | monthly plan | check each. PlusVibe's docs say the API key needs the Business plan | none |
| LinkedIn tool (HeyReach) and Sales Navigator | per seat, per month | check each | none |

## Sizing the sending setup (from the community calculator)

Open the calculator and do the math with the student: https://claude.ai/artifact/NXFiZpvCp2yvdpRDEMhGXN

- Sends a month = people you contact a month x emails each person receives.
- Mailboxes you need running = sends a month / (emails per mailbox per day x sending days). Calculator defaults: 15 emails per mailbox per day (30 is a ceiling, serious senders sit at 10 to 20) and 22 sending days.
- Domains = mailboxes / mailboxes per domain (default 2, which limits the damage when one mailbox gets into trouble).
- Spread across providers so no single one can take you offline. Calculator default split: 40 percent Google Workspace, 30 percent Microsoft 365, 30 percent SMTP.
- Double safe: buy twice. Batch A sends for two weeks while batch B rests and keeps warming, then swap.

## Tracking cost per client

Every client has a ledger: `clients/<client>/costs.csv` (copy `clients/_template/costs.csv`). Add one row each time you spend or sign up for something for that client. Ask the person before logging, and only log what they confirm. Never put card details or keys in it.

Columns: `date,category,tool,description,units,unit_cost,amount,currency,billing,start,end,notes`

- `billing` is `one_off`, `monthly` or `yearly`. A yearly cost counts as one twelfth a month.
- `amount` wins if filled, otherwise `units x unit_cost`.
- Give a monthly cost an `end` date when you stop paying for it.
- Categories to use: `domains`, `mailboxes`, `warmup`, `verification`, `data`, `sequencer`, `linkedin`, `database`, `ai`, `other`.

Skills that spend money (`contact-data`, `verify-emails`, `inbox-deliverability`) offer to log the cost after the person approves and runs the paid step.

## Roll it up

```bash
python3 -I scripts/cost_report.py --all                          # every real client
python3 -I scripts/cost_report.py --client acme-test --month 2026-11
python3 -I scripts/cost_report.py --client acme-test --contacts 800   # cost per verified contact
python3 -I scripts/cost_report.py --all --include-examples        # see the fictional examples
```

The report shows one-off cost, monthly run rate and a total for each client, with a breakdown by category. Use it to price a client (what does a month cost us to run) and to check a pilot stayed within budget.
