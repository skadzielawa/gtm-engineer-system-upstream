---
name: contact-data
description: >
  Find and verify real emails and mobile numbers for a list, free sources first,
  then paid with approval. Use after list-builder, or when someone says "find
  emails", "get contact details", "verify emails", "enrich my list", "I need
  phone numbers". Reads STACK.md for which tools the person has.
---

# Contact data

`list-builder` gives companies and people with no emails or phones, on purpose. This skill is the safe route from that list to addresses you can actually send to. Free sources come first, paid tools only with approval. Read `context/tech-stack.md` once per session.

## Rules

1. Read `STACK.md`, and `clients/<client>/tools.md` if it overrides the finder or verifier. If `STACK.md` is missing, run `setup-stack` first. Read `clients/<client>/client.md` for Exclusions.
2. **Never guess, invent or pattern-match an email or phone number.** No "first.last@company.com" guesses, ever.
3. **Free before paid.** Work down the ladder in order. Say what the next rung costs before using it.
4. **Approval gate for anything paid.** Show: tool, what it will do, the number of rows, an estimated cost (check the tool's current pricing), and ask for a clear yes. Then test on 10 rows, show the result and hit rate, and ask again before the full run.
5. One provider at a time. Waterfalls (many providers in order) cost a lot and make many columns, so only use one if the person asks and has seen the cost.
6. **No verified status, no send.** Anything unverified is marked `unverified` and kept out of the send list.
7. Keys come from `.env`. Never print them. Never run a paid call to "test" a key.
8. Contact data is personal data. Keep it in the client folder, never in a public repo. Check the repo is private before committing any file from `lists/`.
9. Respect Exclusions in `client.md`, and respect do-not-contact and unsubscribe lists.
10. No em dashes or en dashes.

## The ladder

**Rung 1, free and already owned**
- The person's or client's own CRM, past campaign lists and customer lists.
- Public sources: the company's own contact, team and press pages, and directories.
- General company addresses (info@, hello@) found on the company's own site. These support the company-address tactic in `offer-builder`.

**Rung 2, free tiers of tools they already have**
- Any free plan in `STACK.md`, within its limits (for example Clay free plan, limited searches and credits). Say the limit out loud.

**Rung 3, paid with approval**
- The finder in `STACK.md` (for example FullEnrich, Prospeo, AI Ark). Work on the highest priority people first, not the whole list.
- Work emails for most roles. Recruiters usually need personal emails.
- Mobiles: one provider.

**Rung 4, verification**
- The verifier in `STACK.md` (for example ZeroBounce, bought directly with their own API key, which Tim noted is far cheaper than verifying inside Clay).
- Keep catch-all and risky addresses in a separate status, do not send to them by default.

## Steps

1. Pick the list: ask which `lists/*.csv` file. Show row counts and how many people have a name and a company domain.
2. Rung 1 and 2: fill what you can for free. Report how many rows now have a source-backed address.
3. Show the gap: rows still missing an address. Ask whether to go to Rung 3.
4. If yes, follow the approval gate (rule 4), then the **sample QA gate** before any large run:
   - Run the same 10 contacts through the provider you plan to use, then show the hit rate (how many came back with an address).
   - Run the same 10 through a second provider, export each result to CSV with the same key column (for example `linkedin_url`), and compare:
     `python3 -I .claude/skills/list-builder/scripts/compare_providers.py --a a.csv --b b.csv --key linkedin_url --fields email --cost-a <cost> --cost-b <cost>`
   - A single provider often covers only 50 to 60 percent. Show how much a waterfall (B only on what A missed) adds and what it costs per extra address, and let the person choose one provider or a waterfall. Do not trust a vendor's own benchmark, use this result.
   - Spot check 5 returned addresses by hand if you can (for example against the person's site or profile). Say how many look right.
   - Only then run the rest in batches, and ask before each paid batch.
5. Verify (Rung 4) with the same gate.
6. Save to `clients/<client>/lists/<date>-contacts.csv`. Never overwrite the source list. Columns:
   `client, company_domain, full_name, job_title, linkedin_url, email, email_status, email_source, phone, phone_source, verified_on, notes`
   `email_status` is one of `verified`, `catch-all`, `risky`, `invalid`, `unverified`. `email_source` is where it came from (for example `company contact page`, `client CRM`, `FullEnrich`).
7. Report: rows, how many verified, spend, and the recommended send list (verified only). Say plainly how many rows have no address.
8. After any paid step, offer to log it in `clients/<client>/costs.csv` (tool, units, cost, one_off), and only log what the person confirms. Never card details.
9. Next step: `new-campaign`, or `loop-gtm` once a sequencer is in `STACK.md`. Offer to save to GitHub (private repo only, never `.env`).

## Gotchas from the sessions

- Email and mobile finders need full name plus company website. Add the domain before running them.
- Set the column type to email or text before running a verifier, so values are read correctly.
- Same-name people return the wrong profile. Add company domain or LinkedIn URL as an input.
- Mobiles can take a while to come back. Do not re-run while waiting, that costs twice.
