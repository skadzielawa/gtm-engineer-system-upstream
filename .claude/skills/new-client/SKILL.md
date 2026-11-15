---
name: new-client
description: >
  Interview the student about a client (or their own business) and write
  clients/<slug>/client.md. Use when the student says "new client", "set up my
  client", "write my client.md", or when list, campaign, or copy work starts and
  no client.md exists yet.
---

# New client

`client.md` is the context file. Every other skill reads it first, so the better it is, the better the lists and emails get. Your job is to fill it in by interviewing the student.

## Rules

1. One question at a time. Wait for the answer.
2. Plain words. Give a short example answer with each question (use `clients/example-co/client.md` for ideas).
3. Never invent proof, customers, or numbers. If they do not know, write `unknown` and move on.
4. No em dashes or en dashes.

## Steps

0. Read `BUCKET.md`. If it is missing, run `find-bucket` first. Bucket A or B with a client folder already in `clients/`: confirm they want a second one before creating it. Bucket D: the client must be a real company, never invented.
1. Ask for the client name and website. Make a slug: lowercase, hyphens, for example `acme-plumbing`.
2. Check `clients/<slug>/` does not exist. If it does, ask whether to update it instead.
3. Copy the template: `clients/_template/client.md` to `clients/<slug>/client.md`, copy `clients/_template/tools.md` to `clients/<slug>/tools.md`, copy `clients/_template/costs.csv` to `clients/<slug>/costs.csv`, and create `lists/`, `campaigns/`, `copy/`, `calls/` and `reports/` inside it, with an empty `.gitkeep` file in each so Git keeps the empty folders. `strategy.md` is created later by `gtm-strategy`, and `HANDOFF.md` and `sessions/` by `/handoff`.

4. **Channels and tools, first, before anything else.** Which channel this client runs on decides which later skills even apply, so ask this before Basics or the ICP. One question at a time:
   a. "Which channels do you want to run outreach on for this client: email, LinkedIn, or both?"
   b. **If email is in scope:**
      - "Which sequencer will you use: SmartLead, Instantly, PlusVibe, or another?"
      - "Do you already have email infrastructure for this client (sending domains and mailboxes), or do you need to buy it?" If they need to buy it, do not run `inbox-deliverability` now, just tell them: "Watch the deliverability video and the mailbox-buying lesson, then buy at https://infra.unlockgtme.com/, which Tim confirms is the lowest price to InboxKit on the market. We will run the full setup and DNS checks with `inbox-deliverability` before the first send." Links are in `.claude/skills/inbox-deliverability/references/inboxkit-setup.md`.
   c. **If LinkedIn is in scope:**
      - "How many LinkedIn profile URLs will be used for outreach on this client?"
      - "Are they already connected to HeyReach or another LinkedIn automation tool, or do we need to connect one?"
   d. Who owns these accounts, the client or you?
   e. Fill in `tools.md` right away with what you learned: the Channels line, the Email sequencer row (and whether infra is ready or still to buy), the LinkedIn automation row (tool, profile count, connected or not), and the owner. Use the `.env` variable names with the client slug in capitals and hyphens turned into underscores (for example client `acme-test` gives `SMARTLEAD_API_KEY_ACME_TEST`). Never ask for the keys themselves. Each client can use different tools, so do not copy another client's `tools.md`.

5. If they gave a website, offer to read it (free web fetch) and draft the Basics and Offer sections. Show the draft and ask what to fix.
6. Go through the sections in order: ICP, Offer, Proof, Tone, Exclusions. One question per bullet, but skip any bullet already answered.
7. Ask what CRM this client uses (HubSpot, Attio, spreadsheet, none) and add it to `tools.md`.
8. Write the files. Show the finished `client.md` and `tools.md` and ask: "Anything wrong or missing?"
9. Tell them: "This file is now Claude's memory for this client. Next, offer-builder can tighten the Offer section, then we can build a list with list-builder."
10. Offer to save it to GitHub with connect-github (commit and push, never `.env`).
