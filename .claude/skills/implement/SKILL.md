---
name: implement
description: Do ONE ticket from a process plan in a fresh chat: read it, confirm its title, do only that work, check each acceptance box with evidence, report. Use as "/implement 03" or "implement ticket 03".
disable-model-invocation: true
---

Adapted from Matt Pocock's MIT licensed `implement` skill (https://github.com/mattpocock/skills, commit 5863806, 12 Nov 2026). Changes: GTM tickets instead of code, no test runner or code review step, explicit safety rules, no pushing. His licence is in `LICENSE` next to this file.

## Rules

1. One ticket per chat. If the ticket is big, say so and stop, ask to split it with `to-tickets`.
2. **Never send, push, buy, launch, delete, or message anyone** as part of a ticket unless the ticket says so AND the person approves right now. Dry run first, show the result, then ask.
3. Never print or ask for API keys. Keys live in `.env`.
4. Do only what the ticket says. If you find something else that needs doing, add it to the ticket's notes, do not do it.
5. No em dashes or en dashes. Plain words.

## Steps

1. Find the ticket: a number like `03` means `clients/<client>/process/<slug>/tickets/03-*.md` (ask which client and process if unclear). A GitHub issue reference is allowed only if the person uses GitHub issues. If the reference is ambiguous, ask.
2. State the ticket's **title** and what it delivers, and read its blockers. If a blocker is not finished, stop and say which.
3. Make a short plan (3 to 6 lines) and get a yes if the ticket changes files outside its own folder, spends money, or touches client data.
4. Do the work in small steps. Reuse existing skills and scripts in this repo instead of rewriting them. Anything that changes data runs as a **dry run** first.
5. **Check every acceptance box with evidence**: show the file, the count, or the output that proves it. Tick a box only when you have shown it.
6. Update the ticket: set `Status` to `done` (or `blocked` with the reason), and add a short "What happened" note.
7. Do not commit unless asked. Never push.
8. Finish by saying what is done, what is left, and the next ticket that is now unblocked. Then suggest `/handoff`.
