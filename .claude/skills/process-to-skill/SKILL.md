---
name: process-to-skill
description: >
  Turn a GTM process you do by hand into a working, safe skill: map it, grill it
  until it is clear, write a short spec, break it into tickets, build one ticket
  per fresh chat, then package it as a skill. Use when someone says "turn my
  process into a skill", "automate this workflow", "build my own skill", "Louis's
  Grill Me workflow", or after the process-map homework.
---

# Process to skill

This is the workflow Louis van Wyk uses to build things like the Loop GTM: map the process, grill it until there is a shared understanding, break it into tickets, build one ticket per fresh chat, then keep the result as a skill. It is how a student goes from using this repo to extending it.

## Rules

1. One question at a time. Plain words. No em dashes or en dashes.
2. Anything the process does that **sends, spends, deletes or launches** must have a dry run and a human approval step. Settle that before building anything.
3. Keys live in `.env`, never in the chat, a spec or a ticket.
4. Save work in `clients/<client>/process/<slug>/`: `notes.md`, `spec.md`, `tickets/`. A process that is useful for every client can later move into `.claude/skills/`.
5. Free first. Say the cost before any paid tool is part of a step.
6. Design before building. Do not write code or skills until the spec is approved.

## Steps

1. **Pick the process and the client.** Ask what process, who does it today, how often, and what goes wrong. Choose a short `<slug>` (lowercase, hyphens). Check `context/skill-routing.md`: if a skill already does most of it, say so and offer to extend that skill instead.
2. **Map it.** Use the homework in `context/whimsical-process-map-homework.md`: the inputs, each step, the outputs, who or what does each step, and the tools. A Whimsical board is ideal, a written list is fine. Save the map (or its link and a text version) in `notes.md`.
3. **Grill it.** Run `grill-me` on the process (one question at a time, with a recommended answer). Save the settled decisions to `notes.md` as you go. Make sure it settles: what must never happen automatically, how a dry run works, where approvals sit, which data is personal, and how you will know it worked.
4. **Write the spec.** One page, `spec.md`: the problem, inputs, outputs, steps, rules and safety, tools and where keys go, success numbers, and what is out of scope. Show it and get a yes.
5. **Make tickets.** Run `to-tickets`. Tickets are small end to end slices, each safe on its own. Local files by default.
6. **Build one ticket per fresh chat** with `/implement 01`, then `02`, and so on. After each, check the evidence and run `/handoff`.
7. **Package it as a skill** once it has worked on a real client at least three times:
   - Create `.claude/skills/<name>/SKILL.md` with frontmatter (`name` equal to the folder, a `description` that says what it does and when to use it, with trigger phrases), then Rules and Steps, in the same style as the other skills here.
   - Put scripts in `<name>/scripts/` using only the standard library where possible, a dry run as the default, a flag like `--apply` or `--run` for anything that writes or spends, and a small offline test file. See `.claude/skills/loop-gtm/scripts/` for the pattern.
   - Run `python3 -I scripts/check_repo.py` and `skill-audit`.
   - Add a row to `context/skill-routing.md`.
8. **Share it** only after removing client names, keys and personal data. Check `THIRD_PARTY_NOTICES.md` if you used anyone else's work, and keep their licence.

## Ideas worth grilling

Re-engagement rules for a client's market, a signal-to-outreach routine, a weekly report from your sequencer, a handover pack, a routine for turning calls into proof and objections.
