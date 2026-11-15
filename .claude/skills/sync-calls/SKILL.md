---
name: sync-calls
description: >
  Turn recorded client calls into notes inside the client folder and propose
  updates to client.md and strategy.md. Use when someone says "sync my calls",
  "pull the call notes", "what did the client say", "update client.md from the
  call", or after a client or discovery call. Works with Fathom (recommended,
  free), Fireflies, or a pasted transcript.
---

# Sync calls

Calls are where the real proof, objections and buyer language live. This skill brings them into `clients/<client>/calls/` and proposes edits to the context files, so every later skill is smarter. It never edits `client.md` or `strategy.md` without approval.

## Rules

1. Read `STACK.md` for the call recorder (it is a repo-level choice, the person's own recorder). If none is recorded, ask which one they use and recommend **Fathom** (free plan). Record the answer in `STACK.md`.
2. **Privacy first.** Calls contain other people's words and data. Only sync calls the person was on and had consent to record. Use a private GitHub repo only.
3. **No full transcripts in Git.** Save call notes (summary, decisions, action items, quotes) to `calls/`. If a full transcript is needed, save it to `calls/transcripts/`, which is ignored by Git.
4. Quote the client's exact words for the language bank, and label them as the client's words. Never invent a quote or number.
5. Never edit `client.md` or `strategy.md` automatically. Write proposed changes to `calls/proposed-updates.md`, show the diff, and apply only after a clear yes.
6. Keys come from `.env` (for example `FATHOM_API_KEY`). Never print them or ask for them in the chat.
7. APIs change. Before the first sync, check the provider's current API or connector docs and follow them. If there is no working API, use a pasted transcript or an exported file.
8. No em dashes or en dashes.

## Provider paths

| Recorder | How |
|---|---|
| Fathom (recommended, free) | Use the Fathom connector for Claude if the person has it, or the Fathom API with `FATHOM_API_KEY` from `.env`. Pull meeting list, summary and action items |
| Fireflies | Fireflies connector or API with `FIREFLIES_API_KEY` |
| Anything else | Ask the person to export the summary or transcript to a file and give the path, or paste it |

## Steps

1. Pick the client folder (ask if more than one). Read `client.md`, `strategy.md` and the newest file in `calls/`, if any.
2. Find the calls for this client: match on the client's company name and the `Email domains` line in `client.md`. If that line is empty, ask the person for the client's email domains and write them there (with approval). Show the list (date, title, attendees) and ask which to sync. Skip calls already in `calls/` (match on the call date and title).
3. For each chosen call, write `clients/<client>/calls/<date>-<short-title>.md`:

```markdown
# <call title>
Date: <date>   Attendees: <names and company>   Link: <recording url>

## Summary
<3 to 5 lines>

## Decisions
-

## Action items
- <who>: <what>, <due date if said>

## Objections and worries
-

## Buyer language (their exact words)
- "<quote>"

## Proof or numbers mentioned (verify before use)
- <item>, marked TO CONFIRM
```

4. Build `calls/proposed-updates.md` with exact suggested edits:
   - `client.md`: new proof, tone words, exclusions, offer notes
   - `strategy.md`: new Language bank phrases, new Objections, a persona or angle that changed
   Mark each with the call it came from. Show the diff and ask: "Apply these?" Apply only the ones they approve.
5. With approval, add to `HANDOFF.md`: items WE owe under `What's next`, and items the client or others owe us under `Calls and tools` as `Waiting on <name>, due <date>`.
6. Update `calls/.last-sync` with today's date.
7. Next step: if proof or objections changed, re-run `new-campaign` or `copywriter` for the affected segment.

## Running it every day (optional)

Once the manual run is trusted, the person can schedule it with Claude Code's `/schedule` command so new calls arrive as notes each morning. A scheduled run may only write call notes and `proposed-updates.md`. It must never edit `client.md` or `strategy.md`, and `/catch-up` shows what is waiting for review.
