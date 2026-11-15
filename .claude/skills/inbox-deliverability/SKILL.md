---
name: inbox-deliverability
description: >
  Set up and check the sending infrastructure for a client: plan sending domains
  and mailboxes (the community's white-labelled InboxKit, bought at https://infra.unlockgtme.com/), then audit SPF, DKIM,
  DMARC, blocklists, copy and bounces with a free open source checker. Use when
  someone says "buy domains", "set up mailboxes", "warmup", "deliverability",
  "emails going to spam", "check my DNS", "inbox placement", or before the first
  send for a client.
---

# Inbox deliverability

Cold email only works if it reaches the inbox. This skill has two parts: **setup** (domains, mailboxes, DNS, warmup, done by the person with InboxKit) and **checks** (an open source command line checker, `deliv`, that grades DNS, copy, headers, bounces and blocklists). Read `references/inboxkit-setup.md` first.

## Rules

1. **Claude never buys, pays or enters card details.** Buying domains and mailboxes is a human action that spends money. Walk the person through it, then stop and wait.
2. Read `clients/<client>/tools.md` first (this client's sequencer and mailbox provider), then `STACK.md`. Each client can use a different sequencer and LinkedIn tool, so never assume SmartLead or Instantly.
3. **Never send from the client's main website domain.** Use separate sending domains. Record them in `tools.md`.
4. **Never start or resume a campaign.** If infrastructure is not warmed or a check fails, say so and stop.
5. Links and videos come only from `references/inboxkit-setup.md`. If something there says `TO CONFIRM`, tell the person to check the lesson or ask in the community. Never invent a link, price or limit.
6. Third-party facts about InboxKit are unconfirmed. Say "check the video or the dashboard" instead of promising a feature.
7. Keys come from `.env`. Never print them, never ask for them in the chat.
8. No em dashes or en dashes.

## Part 1: Setup (once per client, or when adding mailboxes)

1. Read `tools.md`. If it is missing, run `new-client` or create it from `clients/_template/tools.md`.
2. Send the person to the community material in `references/inboxkit-setup.md`: the deliverability video, the lesson on buying Google and Microsoft 365 mailboxes (cohort login), the calculator, and the place to buy, https://infra.unlockgtme.com/. Anything in that file marked `TO CONFIRM` is not decided, say so and tell them to ask in the community.
3. **Size it before buying.** Do the sums with them, using the community calculator (https://claude.ai/artifact/NXFiZpvCp2yvdpRDEMhGXN) or by hand:
   - Sends a month = people contacted a month x emails each person gets.
   - Mailboxes needed = sends a month / (emails per mailbox per day x sending days). Calculator defaults: 15 emails per mailbox per day (30 is the ceiling, serious senders sit at 10 to 20), 22 sending days.
   - Domains = mailboxes / mailboxes per domain (default 2).
   - Spread across providers so no single one can take you offline. Calculator default: 40 percent Google Workspace, 30 percent Microsoft 365, 30 percent SMTP.
   - "Double safe": buy twice, batch A sends for two weeks while batch B rests and keeps warming, then swap.
   - Capacity check from the lists: how many days will these mailboxes take to work through the whole list? Say the answer out loud before the person commits to a timeline.
   - The calculator's prices were for the Forge products in Aug 2026. Use infra.unlockgtme.com for real prices.
   Propose 3 to 5 sending domain names that look like the client's brand but are not the main domain. Show the plan and the cost, and get approval before they buy anything.
4. The person buys the domains and mailboxes themselves. Ask them to say when done, then offer to log the cost in `clients/<client>/costs.csv` (ask first, never card details).
5. **DNS.** If the provider sets the DNS records, ask the person to confirm. Then run the audit in Part 2 for every sending domain. Quote the `remediation` text for any `warn` or `fail`.
6. **Connect** the mailboxes to the client's sequencer (per `tools.md`). Use the sequencer's own docs. Each client can use a different sequencer.
7. **Warm up** the mailboxes as the video says. `deliv warmup-plan` gives a planning schedule, not a guarantee of inbox placement. Say so.
8. Update `tools.md` with the sending domains, the mailbox count and the daily limit per mailbox. Never put keys in it.
9. Next step: only when the audit grades are good and warmup is done, `load-sequencer`.

## Part 2: Checks (before the first send and then regularly)

Uses `deliv` from https://github.com/andrewluxem/email-deliverability-suite (MIT licence). It is a small command line tool. We pin an exact version, and a person must approve installing it.

**Install (ask first, explain it in one sentence):**

```bash
deliv --version || pipx install "git+https://github.com/andrewluxem/email-deliverability-suite@5b53d6ceda841095f038a79a6e12533c2285093d"
```

What we know about it: we read its source on 15 Nov 2026. It does DNS lookups and fetches MTA-STS policy files over HTTPS, and it does not run other programs or delete files. We did NOT run it, and its tests were not run by us, so treat it as the author's tested tool, not ours. Pinning to that exact commit means it will not change under you. Update the pin only after reading what changed. If the person is unsure, they can skip the install and do the checks by hand with the free web tools the report names (for example MXToolbox, Spamhaus).

| The person wants to | Run |
|---|---|
| Check a sending domain's SPF, DKIM, DMARC | `deliv dns-audit <domain> --json` (add `--selector <name>` if DKIM shows "no key found", ask InboxKit or the sequencer for the selector) |
| Gate an email before sending | `deliv copy-check <file.eml> --json` (use an `.eml` test send when you can, only that checks the unsubscribe headers) |
| Score copy for spam risk | `deliv spam-scan <file> --json` |
| Know why mail landed in spam | `deliv header-analyze <file.eml> --json` |
| Decide whether to suppress a bounce | `deliv bounce-classify "<bounce text>" --json` |
| Check an IP or domain against blocklists | `deliv blacklist <ip-or-domain> --json` |
| Plan warmup | `deliv warmup-plan --esp gmail --start-volume 20 --target-volume 200 --days 14 --json` |
| One shareable report | `deliv report -i dns.json -i qa.json --format html -o deliverability-report.html` |

**Read the results like this:**
- Grades: A 90+, B 80 to 89, C 70 to 79, D 60 to 69, F under 60. A missing SPF or DMARC record, SPF `+all` or a broken SPF record caps the grade at F.
- Lead with the grade and the one-line summary, then every `fail`, then every `warn`, each with its `remediation`. Quote the remediation, do not paraphrase.
- `copy-check`: PASS means safe, REVIEW means a human reads the reasons first, FAIL blocks the send. Exit code 3 means the file could not be read, not a verdict.
- `blacklist`: if the status is `unverified`, never say the IP is clean. Suggest a rerun with `--nameserver` pointed at the person's own resolver.
- `bounce-classify`: `hard` bounces go on the suppression list. `block` means the problem is on our sending side (reputation, authentication or content), so do NOT suppress the person. `unknown` or low confidence means investigate.

## Safe limits

- Pause everything and run Part 2 if the bounce rate passes **1 percent** or spam complaints pass **0.1 percent**. These are the numbers the owner's own deliverability skill uses for the bounce rule, and they match `loop-gtm`.
- Start low and ramp as the warmup plan says. Never jump volume in a day.
- If a domain is blocklisted, stop sending from it, follow the delisting link in the report, and move volume to other domains while it is fixed.

## Output

Write `clients/<client>/reports/<date>-deliverability.md`: sending domains, grades per domain, every `fail` and `warn` with the fix, blocklist status, the warmup state, and the go or no-go for `load-sequencer`. Show it and ask: "Anything wrong?"
