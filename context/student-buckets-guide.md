# Which Bucket Are You? (Read This Before You Start the GTM Engineer Claude Code System)

> Companion file to `CLAUDE.md` (the operating manual in this repo). Do this identification step first, before Phase 1 of that system, it decides how many client folders you build and who they're built for.

Not everyone in this cohort is building the same thing. A first-time founder building their own outbound engine needs a completely different repo shape than an agency owner running five clients at once. Before you run `new-client` for the first time, figure out which of the four buckets below you're actually in.

This isn't a guess. It's built from the real applicant data across this cohort: of 45 applicants, 32 said their goal was to land a GTM engineering role, 9 said start or grow my own agency, 3 said upskill in my existing role, and 5 explicitly listed "Founder" or "Co-Founder" as their current title. If you don't fit neatly into one bucket, pick the one closest to where you are today, you can move buckets later (see the migration path at the end).

---

## The 4 Buckets

### Bucket A: First-Time Founder / Solo Operator

**You are this bucket if:** you run your own startup or small business, you're not selling GTM services to anyone else, and the thing you're trying to fix is your own company's outbound.

- **Repo shape:** ONE client folder. It's your business. There's no "client," there's just you.
- **What's different for you:** Phase 1 of the main system (Product & Pain, TAM mapping, MPH) gets run on your OWN product, for your OWN market. You are both the operator and the beneficiary.
- **Watch out for:** founders often skip the strategy phase because "I already know my business." Run it anyway, in writing. Most founders discover their actual segment or angle is narrower than they assumed once they do the Market → Segment → Persona → Angle exercise properly.

### Bucket B: In-House GTM (Employed at, or About to Join, One Company)

**You are this bucket if:** you work at a company (or you've just been hired/upskilled) and your job is to build or run that one company's outbound/GTM motion. You answered "upskill in my existing role" or you're a GTM engineer, RevOps, or sales-adjacent hire at a single employer.

- **Repo shape:** ONE client folder, same as Bucket A, but the "client" is your employer, not you personally. You may have less freedom over the offer and pricing (that's set by the business), but you still own the Phase 1 strategy work for how outbound gets segmented and targeted.
- **What's different for you:** You likely already have internal access to case studies, past customer data, and a CRM, use those directly in MPH Step 1 (validate with case studies) instead of researching competitors cold.
- **Watch out for:** don't skip Phase 1 just because "marketing already has personas." Marketing personas are rarely built for cold outbound specifically, run the Kellen framework yourself against what actually gets replies, not what a slide deck says the ICP is.

### Bucket C: Agency Owner / Freelance GTM Engineer (Multiple Clients)

**You are this bucket if:** you run an agency, you freelance across multiple clients, or your explicit goal is to "start or grow my own agency." This is Louis's own setup on the Wednesday call, where he ran 7+ clients out of one repo.

- **Repo shape:** MULTIPLE client folders, one per client, all living inside the same repo (`clients/<client-a>/`, `clients/<client-b>/`, etc.), sharing the same skills library. This is the structure Louis demoed live.
- **What's different for you:** Phase 1 (GTM Strategy) runs separately, in full, for EVERY client. Never reuse one client's Market/Segment/Persona/Angle table for another client, even in the same industry, their SAM and offer are different. Your `strategy.md` and `client.md` both live inside each client's own subfolder.
- **At scale (3+ clients, or 50k+ contacts per month reached out to):** this is the point Louis flagged where Supabase becomes worth setting up, instead of re-enriching the same companies per client, you hold one shared pool of verified data and pull from it per client.
- **Watch out for:** the Claude.md instinct is to "just copy what worked for client A onto client B." Resist it until Phase 1 is done for client B specifically, that's the whole point of running the segmentation framework per client instead of once for your agency.

### Bucket D: Aspiring GTM Engineer / Job-Seeker (No Company Yet)

**You are this bucket if:** you don't have a company, employer, or client yet, you're building skills to get hired or to land your first client. This is the largest single group in the cohort (the "land a GTM engineering role" answer, 32 of 45 applicants), and it includes students and people between roles.

- **Repo shape:** ONE "practice client" folder. You need a real company to build against, not a hypothetical one, the system doesn't work on invented data. Options, in order of preference:
  1. A real company you already know well (a friend's business, a past employer, a local business).
  2. A pro-bono or practice client sourced yourself (Upwork, your own network). This is what several Wednesday-call students were pointed toward instead of being matched to one of Tim's own network companies.
  3. If genuinely nothing else is available, pick one real, specific company publicly known to need outbound help, and build as if you were pitching them. Never invent a fake company, the whole point is building a real, defensible portfolio piece.
- **What's different for you:** your `strategy.md` and `client.md` for this practice client become your portfolio. When you apply for roles or pitch your first real client, this is the proof of work you show.
- **Watch out for:** don't skip straight to copywriting because "it's not a real client anyway." A sloppy practice project is a worse portfolio piece than a properly run one, treat it exactly like Bucket A or B would.

---

## Quick Self-Check

Answer these three questions, in order:

1. **Do you already have one specific company you're building GTM for?**
   - No → go to question 3.
   - Yes, and it's my own company → **Bucket A**.
   - Yes, and I'm employed there (or about to be) → **Bucket B**.

2. **Do you have, or are you actively trying to get, more than one client?**
   - Yes → **Bucket C**.

3. **You have no company yet.**
   - → **Bucket D**. Go find or choose a practice client before starting Phase 1.

---

## What Actually Changes in the Repo, Side by Side

| | Bucket A: Founder | Bucket B: In-House | Bucket C: Agency | Bucket D: Job-Seeker |
|---|---|---|---|---|
| Number of client folders | 1 | 1 | Many | 1 (practice) |
| Who is the "client" | Yourself | Your employer | Each paying client | A real company you chose |
| Phase 1 run how often | Once | Once (revisit if the product/market shifts) | Once per client, never shared | Once, for the practice client |
| Offer-builder constraints | Full control | Constrained by employer's pricing/positioning | Full control, per client | Full control, but keep it realistic |
| When Supabase matters | Rarely needed early | Depends on company's existing data scale | Once you pass ~3 clients or 50k+ contacts per month reached out to | Not yet, focus on one clean build |
| End goal of the repo | A working outbound engine for your business | A working outbound engine for your employer | A scalable, repeatable multi-client operation | A portfolio piece to get hired or land client #1 |

---

## Migration Path

Buckets aren't permanent:

- **Bucket D → Bucket B**: you land a job. Your practice client folder becomes a reference, your new employer becomes a new client folder, run Phase 1 fresh for them.
- **Bucket D → Bucket C**: your practice client becomes your actual first paying client, or you land a second client. Rename the folder, keep building, add a second client folder when the second client arrives.
- **Bucket A → Bucket C**: your own startup work turns into a service you offer other founders. At that point you're running Bucket A's original folder alongside new Bucket C client folders.
- **Bucket B → Bucket C**: you leave to freelance or start an agency. Don't carry your old employer's client folder into a new repo, that data belongs to them.

Whichever bucket you're in, the same rule from the main system applies: **strategy before tooling, every single client folder, no exceptions.**
