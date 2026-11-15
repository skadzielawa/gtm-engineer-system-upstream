---
name: spintax
description: >
  Add spintax (random wording variants) to approved cold email copy so no two sends are identical, without
  changing the meaning or breaking the style rules. Use when the student says "add spintax", "spin this",
  "add variations", "deliverability variations", or after copywriter and humanizer are done. Handles PlusVibe,
  SmartLead and Instantly syntax and checks every combination with a bundled script.
---

# Spintax

Spintax lets the sequencer pick one wording option per send, so the emails are not identical. That reduces the pattern spam filters look for. It is the last step of copy, after `copywriter` and `humanizer`, and before `load-sequencer`.

Based on the MIT licensed `smartlead-spintax` skill from github.com/growthenginenowoslawski/coldoutboundskills (commit 25c5d85), extended with PlusVibe and Instantly syntax, Tim's rules and a combination checker. See `THIRD_PARTY_NOTICES.md`.

## Step 0: use the right syntax for the sequencer

Read `clients/<client>/tools.md` for the sequencer. Syntax differs, and the wrong one sends the raw braces to the prospect.

| Sequencer | Spintax syntax | Notes |
|---|---|---|
| PlusVibe | `{{random\|option1\|option2\|option3}}` | Double curly plus the word `random`. Variables stay `{{first_name}}`. |
| SmartLead | `{option1\|option2\|option3}` | Single curly. Variables are `{{first_name}}`. |
| Instantly | `{option1\|option2\|option3}` | Single curly. Check Instantly's own docs if a send looks wrong. |
| Anything else | check the tool's docs first | Send a test to yourself before a real send. |

Test before trusting it: load one email, send it to your own inbox twice, and read both.

## The golden rule: no broken combinations

Every combination the sequencer could assemble must read as a natural, complete sentence.

- Make each spintax block a self-contained phrase, so the options work whatever the next block picks.
- When the sentence structure makes separate blocks risky, wrap the whole sentence in one block with full sentence alternatives.

Bad (dependent blocks can collide), shown in PlusVibe syntax:
`{{random|let me know if|would}} {{first_name}} {{random|would be better to speak to|be a better person to ask}}`

Good (each option is a full sentence):
`{{random|Would you be the right person to ask about this?|Should I be asking someone else about this?}}`

## What to spin

2 to 3 options per block. Spin:
- Greetings: `Hi` or `Hey`.
- Connectors and verbs: `send back` or `hand back`, `Saw` or `Noticed`.
- The call to action: the same ask in different words.
- Opt out lines in the last email.

## What to never spin

- Variables: `{{first_name}}`, `{{company_name}}` or any custom field.
- Numbers, dates, prices, product names, brand names, customer names.
- Signature placeholders.
- Anything the client's `style_guide.json` marks as fixed (a mandatory opener, a fixed credibility line, fixed bullets).

## Spintax must not break the copy rules

A spun option may not add a dash, an exclamation mark, a banned phrase, a second question mark, a different tone, or a different meaning. Keep the word count inside the style guide target for every option. Spintax is the same approved copy, serialised.

## Steps

1. Take the approved, humanized copy from `clients/<client>/copy/`. Do not spin copy that is still changing, spintax makes debugging harder.
2. Add spintax to each email following the rules above.
3. Run the checker on each email body (and subject if spun):
   `python3 -I .claude/skills/spintax/scripts/check_spintax.py <file-with-one-email> --syntax plusvibe`
   It expands every combination, counts them, and flags dashes, exclamation marks, more than one question mark, unbalanced braces and any combination over the word limit. Use `--syntax single` for SmartLead and Instantly, `--max-words 80` or the number from the style guide.
4. Show the spun emails in the chat, one at a time, with the number of combinations and "all combos clean" only when the checker says so.
5. Save to `clients/<client>/copy/<date>-<campaign>-spintax.md`. Keep the plain version beside it.
6. Next step: `load-sequencer`.
