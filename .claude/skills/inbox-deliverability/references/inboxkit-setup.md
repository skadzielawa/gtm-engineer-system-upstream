# Domains and mailboxes: the community setup (InboxKit, white labelled)

Read by the `inbox-deliverability` skill. Links below were given by Tim on 15 Nov 2026.

## The links

- **Where to buy domains and mailboxes:** https://infra.unlockgtme.com/ (Tim confirms this is the **lowest price to InboxKit on the market** when you buy through it). Buy through this link, not through InboxKit directly.
- **Domains and mailboxes calculator** (sizing and cost, do this before you buy): https://claude.ai/artifact/NXFiZpvCp2yvdpRDEMhGXN
- **Video, how deliverability works:** https://www.youtube.com/watch?v=ILu9iA1d_tA&t=77s
- **Lesson, how to buy Google and Microsoft 365 mailboxes** (needs your cohort login): https://community.unlockgtme.com/c/sales-tools/sections/1156112/lessons/4425311

Still to confirm with Tim (do not guess these, tell the student to check the lesson or ask in the community):
- Any community discount, minimum order or contract terms: **TO CONFIRM**
- Whether each client can have a separate workspace in the community account: **TO CONFIRM**
- Whether the first video above is the deliverability explainer (assumed): **TO CONFIRM**

## What the calculator does

It sizes the setup from how many people you want to contact a month and how many emails each person gets, then works out mailboxes, domains, the split across providers and a monthly cost. Do the sums with the student and copy the result into `clients/<client>/tools.md` and `costs.csv`.

**Its prices are not necessarily what infra.unlockgtme.com charges.** The calculator was checked in Aug 2026 against the Forge products (Primeforge $4.50 a mailbox a month for Google and Microsoft, Mailforge $3.00 for SMTP, Warmforge $10 for warmup, domains $14 a year). Use the calculator for the SIZE of the setup, and use infra.unlockgtme.com for the real price, which Tim says is the lowest price to InboxKit available anywhere.

## What public sources say about InboxKit (unconfirmed for the community's version)

Found by a web search on 15 Nov 2026. These are third party descriptions, not InboxKit's documentation.

- InboxKit is described as cold email infrastructure that automates domain registration, DNS records and mailbox setup on Google Workspace and Microsoft 365, with warmup monitoring, and it appears to offer a REST API.
- A G2 listing says agencies can organise domains and mailboxes by workspace so client infrastructure stays separate.
- Smartlead's help centre lists InboxKit mailboxes as a supported source. Check each other sequencer's docs before promising it works.
- Sources: https://sourceforge.net/software/product/InboxKit/ , https://www.g2.com/products/inboxkit/discuss , https://helpcenter.smartlead.ai/en/articles/419-smartsenders-mailbox-infrastructure-overview-zapmail-inboxkit-mailreef-infrainbox

## The student's order of operations

1. Watch the deliverability video, then read the mailbox lesson (cohort login).
2. Use the calculator to size the setup, and write the numbers down.
3. Buy at https://infra.unlockgtme.com/ (the lowest price to InboxKit on the market). Claude never buys, pays or enters card details.
4. Let the provider set the DNS records if it offers that, then check them with the audit in `inbox-deliverability`.
5. Connect the mailboxes to the sequencer named in `clients/<client>/tools.md`.
6. Warm the mailboxes as the video says. Do not load a campaign until they are warmed and the audit has passed.
7. Log what you bought in `clients/<client>/costs.csv`.
