---
name: grilling
description: Grill the user about a plan, decision, process or idea, one question at a time, until you share an understanding. Use when the user wants to stress-test their thinking, or says "grill me".
---

Adapted from Matt Pocock's MIT licensed `grilling` skill (https://github.com/mattpocock/skills, commit 5863806, 12 Nov 2026). Changes: one question per message, no emoji, GTM wording, repo rules. His licence is in `LICENSE` next to this file.

Interview the user until you reach a shared understanding. Map the topic as a **design tree**: every decision branches into the decisions that hang off it.

## How to run it

1. Work out the **frontier**: every decision whose prerequisites are already settled, the questions you can ask now without guessing at answers you have not heard yet.
2. Ask **exactly one question per message**: the most important unsettled one from the frontier. Give your **recommended answer** with it, and word the question so that "yes" accepts your recommendation. Then stop and wait.
3. When they answer, update the tree. Settled decisions unblock the questions that depended on them. Pick the next question. A question whose answer depends on another open question waits.
4. Finding **facts** is your job, never the user's. If a question needs a fact you can look up (a file in this repo, a client's `strategy.md`, a tool's docs), look it up yourself and do not ask. Only put _decisions_ to the user.
5. The session is done when the frontier is empty: every branch visited, nothing assumed silently. Summarise the shared understanding in a short list and ask them to confirm. Do not act on it until they confirm.

## Style

Plain words. No em dashes or en dashes. No emoji. Keep each question short, with one recommended answer. If a question is really two questions, split it.

## When this is used for a GTM process

Typical questions to reach: what goes in, what comes out, who does each step, which tool does it, what can go wrong, what must never happen automatically (sending, buying, deleting, launching), how you will know it worked, and what is out of scope. For processes that send or spend, always settle the approval step and the safety rules before anything else.
