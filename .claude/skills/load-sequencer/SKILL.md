---
name: load-sequencer
description: >
  Run the pre-send gate and prepare a campaign for the person's sequencer
  (SmartLead, Instantly, PlusVibe or another): QA the copy, confirm the contacts
  are verified, build a sequencer-ready file, and leave the campaign paused. Use
  after verify-emails and copywriter, or when someone says "load the campaign",
  "send the emails", "upload to Smartlead", "is this ready to send". Never starts
  a campaign.
---

# Load sequencer

The last step before sending. It checks that everything upstream is done, prepares the files, and stops. The person presses start in their own tool.

## Rules

1. **Never start or resume a campaign.** Load paused, or give a file the person imports themselves. Starting is always a human action.
2. Read `clients/<client>/tools.md` for this client's sequencer first (each client can use a different one), then `STACK.md`. If neither names a sequencer, ask which one and record it in `tools.md`. If they have no sequencer, say so and show the options in `context/tech-stack.md` (avoid HubSpot, Apollo and Outreach sequences for cold email).
3. Do not push anything by API without a clear yes. Show what will be uploaded (count, campaign name, first email) and wait. Keys come from `.env`, never printed.
4. Read the sequencer's current API or import docs before the first upload. Fall back to a CSV import if the API is unclear.
5. Domains, mailboxes and warmup are set up with the `inbox-deliverability` skill (the community's InboxKit). If mailboxes are not warmed or the DNS audit has not passed, say so and stop.
6. No em dashes or en dashes.

## The gate (every item must pass, show the checklist)

| # | Check | Where to look |
|---|---|---|
| 1 | Strategy is complete | `strategy.md`, all five sections filled |
| 2 | Offer passes the 5 criteria and the cold-email-safe test | `client.md`, `offer-builder` |
| 3 | Copy was written by `copywriter` and humanized | `copy/<date>-<campaign>.md` |
| 4 | Every email follows the client's `style_guide.json` (word counts, banned phrases, call to action ladder), no dashes or exclamation marks, no unresolved `{{variables}}`, spintax checked with `check_spintax.py` if used, last email says it is the last | the copy file |
| 5 | Variables match columns in the send list | send list header |
| 6 | Sign-off and company name are right (brand is Unlock GTME for our own copy, the client's name for client copy) | the copy file |
| 7 | Contacts are verified only | `<date>-send-list.csv`, every row `verified` |
| 8 | Suppressions applied | no address or domain from `suppressions` in the list |
| 9 | Exclusions respected | `client.md` |
| 10 | Mailboxes warmed, DNS audit passed, sending limits set | `inbox-deliverability` report in `reports/`, and the person confirms |
| 11 | Time zones and send days match the market | the person confirms |
| 12 | A 5 person preview was read by a human | show 5 filled emails |

If anything fails, stop and say which item. Do not offer to skip.

## Steps

1. Pick the client and campaign. Read `STACK.md`, `strategy.md`, `client.md` and the copy file.
2. Run the gate. Show the table with pass or fail.
3. Show the 5 person preview (real rows, variables filled) and ask for approval.
4. Build `clients/<client>/campaigns/<date>-<campaign>-import.csv` in the sequencer's import format (check its docs for column names). Email 1 gets 2 variants (A and B) so email 1 is the test, and emails 2 and 3 stay fixed per test.
5. If an API upload is wanted and approved, upload in batches of 100, schedule the sending window, leave the campaign **paused**, and confirm in the tool's response that it is paused. Otherwise give import instructions for the sequencer.
6. Write `clients/<client>/campaigns/<date>-<campaign>-launch.md`: what was loaded, count, variants, the date to review results, and the review plan (test email 1 on 1,000 or more leads, judge only when the campaign ends, rotate copy every 2 to 3 months).
7. Say: "Everything is loaded and paused. Check your sequencer, then start it yourself." Then run `/handoff`.
8. After sending: `campaign-report` for numbers, `loop-gtm` for re-engagement.
