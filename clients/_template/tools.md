# Tools: <Client name>

Each client can use different tools. This file records them for this client only. It overrides the defaults in `STACK.md`. Written by `new-client` (channels and tools are the first questions it asks, before Basics or the ICP), read by `/client`, `contact-data`, `verify-emails`, `inbox-deliverability`, `load-sequencer` and `loop-gtm`.

Keys never go in this file. They live in `.env`, with the client name added so keys for different clients do not clash, for example `SMARTLEAD_API_KEY_<CLIENT>` (client slug in capitals, hyphens as underscores).

## Channels
- Outreach channels for this client: <email / LinkedIn / both>

| Job | Tool | Account or workspace | .env variable | Status (ready, waiting, key added) |
|---|---|---|---|---|
| Email sequencer | <SmartLead, Instantly, PlusVibe, other, or none> | <workspace name> | <TOOL>_API_KEY_<CLIENT> | |
| Email infra (domains and mailboxes) | <existing, or buying via infra.unlockgtme.com> | | | <ready / to buy, see inbox-deliverability> |
| LinkedIn automation | <HeyReach, other, or none> | | | |
| LinkedIn profile URLs | <how many, and the URLs or where they are listed> | | | <connected to the automation tool above, or not yet> |
| Email verification | same as STACK.md (or override) | | | |
| CRM | <HubSpot, Attio, spreadsheet, none> | | | |
| Who owns these accounts | <the client / us> | | | |

## Notes
- Sending domains for this client (not the main website domain):
- Daily send limit per mailbox the client agreed to:
- Anything that does not fit the table:
