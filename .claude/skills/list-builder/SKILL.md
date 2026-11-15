---
name: list-builder
description: >
  Build a lead list the way strong GTM engineers do: understand the ICP, pick the
  best method (and tools you already have) to find it, then QA a small sample and
  A/B or waterfall providers before scaling. Use when the student says "build a
  list", "find companies", "find prospects", "which tool should I use for my
  list", "pull a list from Clay", or after new-client and gtm-strategy.
---

# List builder

Method from Marco Pereira's "List Building 101" session (Clay GTM Engineer Cohort, week 2). There is no single best data source. It depends on where your ICP exists and how easy it is to find. The order is always: **understand the ICP, choose the method and tools, test a small sample, only then scale.** Read `references/methods.md` once per session.

## Rules

1. Read `clients/<client>/client.md` and `strategy.md` first. If either is missing or `strategy.md` is incomplete, stop and run `new-client` or `gtm-strategy`. The list only works once Market, Segment, Persona and Angle are locked.
2. One question at a time. Ask before every command.
3. **Test small first.** New builds run on 5 companies, then 10, before any scale. Same for contacts: 5, then 10. Never run a new build at full volume on the first try.
4. Never guess, invent or pattern-match emails or phones. List files hold companies and people only. Emails and phones are `contact-data`.
5. Respect Exclusions in `client.md` and the suppression list.
6. Use tools the person already has first, then free sources, then paid, and paid only with approval and a cost estimate. Say the cost before any paid call.
7. **Build and qualify the list outside Clay first**, then bring the finished list in. Clay charges data credits and action credits for everything, so keep Clay credits for enrichment and orchestration (Marco). If the person insists on building in Clay, say what it will cost and plan it with `clay-table-planner`.
8. Do not trust public vendor "benchmark" reports, most are written by competitors. Judge providers by your own sample test (Step 3). Use the cohort's own tool directory for non-sponsored rankings: https://www.unlockgtme.com/tool-directory
9. No em dashes or en dashes.

## Step 1 (a): Understand the ICP

Before touching any tool, write down three things, one segment at a time (use the segment you are building first from `strategy.md`):

- **Company-level fields and qualifiers:** industry, size, revenue, ownership, location, years in business, and anything specific to this market.
- **Contact-level fields and qualifiers:** the job titles that matter (decision maker first), and conditions on them (for example "facilities lead, but only if the company runs its own plant").
- **Triggers at both levels:** company-level and contact-level signals worth acting on.

Fill each from `strategy.md` (Segment table and Persona x Tier Matrix) and `client.md`. Ask only for what is missing. Write the three lists back in plain words, add "What to skip" and "How many companies (default 15)", and ask: "Does this look right?"

## Step 2 (b): Choose the method and the tools

1. Place the ICP with the rules in `references/methods.md` (big clear B2B market, niche but fuzzy, local businesses, hidden or structured sources, ultra niche or unknown TAM, or high volume where cost matters more than precision). Most real ICPs need **two or more methods combined**, for example LinkedIn data for standard companies and association websites for a segment that barely exists on LinkedIn.
2. Check what the person already has: `STACK.md` and `tools.md`, the free cohort databases (`cohort-databases`), Clay, and anything else they name. Match each tool to a method.
3. Write a **method plan** per segment: primary method, second method, tools they have, tools they would need (marked `needs approval and cost check`), and a one-line reason. If the best method needs a tool they do not have, say so, offer the best free alternative, and never push a paid tool.
4. Show the plan and ask for approval before running anything.

## Step 3 (c): QA a small sample, then compare providers

Do not scale until this passes.

1. **Company sample.** Run the chosen method on 5 companies, then 10. Report: how many pass the ICP qualifiers, how many fields are filled (domain, size, location, LinkedIn page), and any duplicates.
2. **Spot check accuracy.** Pick 5 rows and check them by hand against the company website or LinkedIn. Say how many were right. Never accept a provider's own accuracy claim.
3. **Drop-off check.** For each qualifier, ask what percentage of companies it screens out. If one criterion removes about 99 percent, relax or rework that criterion with the person instead of guessing.
4. **A/B or waterfall.** Run the same 10 inputs through a second provider or method. Save each provider's output as a CSV with the same key column and compare them:
   `python3 -I .claude/skills/list-builder/scripts/compare_providers.py --a a.csv --b b.csv --key domain --fields employee_count,linkedin_url`
   It reports coverage per provider, what only A or only B found, how often they agree, and how much a **waterfall** (run B only on what A missed) adds. A single provider often covers only around 50 to 60 percent, which is why waterfalls exist, but they cost more. Add `--cost-a` and `--cost-b` per lookup to see the cost of each extra find.
5. Do the same for **contacts** (5, then 10) before any large contact run, using `contact-data` (see its sample gate).
6. Decide with the person: one provider, A then B (waterfall), or a different method. Record the decision and the numbers in `clients/<client>/lists/<date>-method-notes.md` so the next list starts from it.

## Step 4: Build in this order

1. Build the **company list**.
2. **Enrich and qualify** the companies.
3. Build the **contact list** from the qualified companies.
4. **Enrich and qualify the contacts** (`contact-data`, then `verify-emails`).
5. **Push the finished list** to Clay, Claude Code or the person's orchestration tool.

Start with 10 to 20 companies and at most 2 people each. Scale only after Step 3 passed.

## Step 5: Score and save

- Score each company 3 (strong fit), 2 (possible), 1 (weak). Drop the 1s unless the list is tiny.
- Save to `clients/<client>/lists/<date>-companies.csv` and `<date>-people.csv` using `references/csv-schema.md`. Set `source` to the method and tool used (for example `Method 4 association site: NY Apple Association`).
- Clean the company file: `python3 -I .claude/skills/list-builder/scripts/clean_companies.py clients/<client>/lists/<date>-companies.csv`
- Show a short summary: companies, people, the top 5 and why, and which methods were used.

## Step 6: Next

- Emails or phones: `contact-data`, then `verify-emails`.
- Plan a Clay table: `clay-table-planner`.
- Capacity: before committing to a timeline, check how long the available mailboxes and LinkedIn accounts will take to work through the list (`inbox-deliverability`, planning step).
- Then `new-campaign`. Offer to save to GitHub, and to load the lists into Supabase with `connect-supabase` if set up.

## Beyond the first list

- **Lookalike list:** seed a lookalike tool with your best existing customers.
- **Tier 1 ICP list:** your smallest, highest value accounts, for account-based work.
- **Signals and triggers:** the next layer on top of any list.
- A scraped pool can often be reused across clients who sell to the same market. Keep the source and date, and check the data terms first.

## Homework

Build a list for your ICP using **at least 2 of the 6 methods**, and note which combinations worked. Include the sample QA numbers from Step 3.
