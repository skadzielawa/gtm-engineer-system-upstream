---
name: to-tickets
description: Break a process, plan or spec into small ordered tickets, each saying what it blocks on, saved as one markdown file per ticket (GitHub issues only if the person asks and approves). Use after grill-me, or when someone says "make tickets" or "break this into steps".
disable-model-invocation: true
---

Adapted from Matt Pocock's MIT licensed `to-tickets` skill (https://github.com/mattpocock/skills, commit 5863806, 12 Nov 2026). Changes: written for GTM processes instead of software, local files by default, an approval step before anything goes to GitHub, no dashes. His licence is in `LICENSE` next to this file.

A **ticket** is one small piece of work that delivers something you can check from start to finish. Break the process into tickets, each naming the tickets that must finish before it can start.

## Rules

1. Read the process notes and spec first (`clients/<client>/process/<slug>/notes.md` and `spec.md`), or whatever is in the conversation. If they pass a file path or ticket number, read that.
2. **Local markdown is the default.** Do NOT create GitHub issues unless the person says they want that, has a private repo and `gh` signed in, and approves the exact list of titles first. Creating issues writes to a remote service, so ask every time.
3. Never include API keys. Never close or change any existing issue.
4. No em dashes or en dashes. Plain words.

## Steps

1. **Gather context.** Read the notes and spec. Look at the repo for anything the tickets should reuse (existing skills, scripts, `context/` files) and say what you found.
2. **Draft vertical slices.** Each ticket cuts a narrow but COMPLETE path through the process, so it can be checked on its own:
   - Good: "Import 20 verified contacts into the database and show the eligible count."
   - Bad: "Build the database layer", "Write all the prompts" (a slab of one layer that proves nothing alone).
   - Each ticket fits in one fresh chat.
   - Do prep work first (a small safe setup ticket), then the thin end to end slice, then widen it.
   - Anything that sends, spends, deletes or launches gets its own ticket with an explicit approval step and a dry run first.
3. **Give every ticket its blockers.** The other tickets that must finish first, or "None, can start now".
4. **Quiz the person.** Show a numbered list: title, blocked by, what it delivers. Ask: is the size right, are the blockers right, should any be merged or split? Iterate until they approve.
5. **Save the approved tickets.** One file per ticket at `clients/<client>/process/<slug>/tickets/<NN>-<slug>.md`, numbered from `01` in order (blockers first). Use the template below. Never one combined file.
   If, and only if, they chose GitHub: show the exact titles you will create, get a yes, create one issue per ticket in order with `gh issue create`, and apply the label `ready-for-agent`.
6. Tell them how to run one: open a **fresh chat**, then `/implement 01`.

## Ticket template

```markdown
# <NN>: <Ticket title>

**What to build:** what this ticket makes work, from the point of view of the person using the process.

**Blocked by:** the numbers or titles of the tickets that gate this one, or "None, can start now".

**Safety:** anything here that sends, spends, deletes or launches, and the approval needed. Otherwise "none".

**Status:** ready

- [ ] Acceptance check 1 (something you can see or count)
- [ ] Acceptance check 2
```

Avoid pasting code into tickets, it goes stale. If a tiny snippet or a table schema states a decision better than words, include only that part.
