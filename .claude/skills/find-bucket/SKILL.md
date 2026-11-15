---
name: find-bucket
description: >
  Work out which of the 4 student buckets (A founder, B in-house, C agency,
  D job-seeker) the person is in and save it to BUCKET.md. Use at the very start
  of a new repo, before new-client or gtm-strategy, or when someone says "which
  bucket am I", "who is this for", or "set up my repo". Also use if BUCKET.md is
  missing and someone asks for a client, strategy, list or copy.
---

# Find bucket (Phase 0)

The bucket decides how many client folders get built and who they are built for. Full guide: `context/student-buckets-guide.md`. Read it once per session.

## Rules

1. One question at a time. Wait for the answer.
2. Plain words. No em dashes or en dashes.
3. Never invent a company. A practice client must be a real company.
4. If they fit between two buckets, pick the one closest to where they are today. Buckets can change later.

## Steps

1. If `BUCKET.md` exists, read it, say which bucket it records, and ask if that is still right. If yes, stop and send them to `new-client` or `gtm-strategy`.
2. Ask the self-check in order:
   1. "Do you already have one specific company you are building GTM for?" If it is their own, Bucket A. If they work there or are about to, Bucket B. If no, go to question 3.
   2. "Do you have, or are you actively trying to get, more than one client?" If yes, Bucket C.
   3. No company yet means Bucket D.
   If they answer yes to question 2 while also running their own company, say they are Bucket C with a Bucket A folder alongside.
3. Say the bucket in one sentence and what it means for the repo:
   - **A, Founder:** one client folder, it is their own business. Run Phase 1 on their own product even though they think they know it.
   - **B, In-house:** one client folder, the client is their employer. Use internal case studies and CRM data in MPH Step 1. Do not just accept marketing's personas.
   - **C, Agency:** one folder per client, Phase 1 run in full for every client, never copied between clients. At 3+ clients or 50k+ contacts per month reached out to, offer `connect-supabase`.
   - **D, Job-seeker:** one practice client folder, a real company they know, a pro-bono client, or a real company publicly known to need outbound help. Never an invented one. The strategy.md and client.md become their portfolio.
4. Bucket D only: help them choose the practice client. Offer the three options in order of preference from the guide. Do not move on until they name a real company.
5. Write `BUCKET.md` in the repo root using the template below. Show it and ask: "Anything wrong?"
6. Next step: `new-client` for the first client folder, then `gtm-strategy`. Offer to save to GitHub with connect-github.

## BUCKET.md template

```markdown
# Bucket

Bucket: <A, B, C or D> (<name>)
Date set: <date>
Client folders planned: <number>
First client: <name, or "practice client still to choose">
Supabase: <not yet / set up when 3+ clients or 50k+ contacts per month reached out to>
Notes: <anything that does not fit neatly, e.g. "also running my own startup, Bucket A folder alongside">
```

## Moving buckets later

- D to B: new employer gets a new client folder, run Phase 1 fresh. The practice folder stays as a reference.
- D to C: the practice client becomes the first paying client, rename the folder, add a second when it arrives.
- A to C: keep the original folder alongside the new client folders.
- B to C: never carry the old employer's folder into a new repo, that data belongs to them.
Update `BUCKET.md` when the bucket changes.
