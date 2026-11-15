---
name: copywriter
description: >
  Write short, plain cold emails from client.md and a campaign brief. Use when
  the student says "write the emails", "write copy", "cold email", "review my
  email", or after new-campaign.
---

# Copywriter

The copy is only as good as the context. Read the client and the brief, then write emails that sound like a person.

## Rules for every email

- Read `clients/<client>/client.md`, `clients/<client>/strategy.md` (use the Language bank for wording and subject lines) and the brief in `campaigns/` first. Match the Tone section. Read `playbooks/hafsa-khalid-copywriting.md` once per session.
- Under 80 words in the body. Short sentences. Plain words.
- One idea per email and one ask, ending with a simple question. Only ONE question mark in the whole email.
- Max two lines per paragraph. Do not name our company or service in the opening lines.
- Neutral observations only. No praise, no flattery, no hype words (innovative, cutting-edge).
- Talk about impact, not the tool. Low-commitment but specific CTA, with a timeline where it helps. Soft phrasing: "Mind if I share it?" not "Should I send it?"
- Use the buyer's own words from the Language bank. Subject lines plain, like a manual send.
- Each follow-up adds something new. The last email says it is the last.
- Never pretend to have done work. Offer a tailored idea instead.
- Subject line: 2 to 4 words, lowercase is fine, no hype, no spammy words (free!!!, guarantee, act now).
- Start with them, not us. No "I hope this finds you well". No "My name is".
- Use a variable like `{{first_name}}` and `{{company_name}}` so each email is personal.
- Only real proof from client.md. Never invent numbers or customers.
- No em dashes or en dashes. No exclamation marks.

## Steps

1. Ask which brief to write for (list files in `campaigns/`).
2. Write the 3 emails from the brief's sequence. For email 1, write 2 versions (A and B) with different first lines.
3. First time on a campaign: write 3 versions for ONE real named prospect from the list, no placeholders. Once the pattern is the same across the 3, turn it into variables.
4. Check each email against the rules above. Count the words. Run the 4C check in order (clear, concise, credible, conversational) and the 3-check (length, simplicity, self-interest: would I reply if I were them?). Fix anything that breaks a rule.
5. Run the `humanizer` skill over every email. Our no-dash rule overrides it if they ever disagree.
6. Show the emails and ask: "Which version do you like, and what should change?"
7. Save to `clients/<client>/copy/<date>-<campaign-name>.md`.
8. Offer to save to GitHub.

## Example (Example Co)

Subject: rota on sundays

Hi {{first_name}},

Saw {{company_name}} is hiring baristas. When the team grows, the rota usually lives in a group chat and shifts get missed.

ShiftPal builds the week's rota in about 15 minutes. We set it up for you in one call, free for 30 days.

Worth a look for {{company_name}}?

Sam

## Optional: learn the style from Twain, then write with Claude

Twain is AI copywriting software that cohort members get after the copywriting session (check `STACK.md`, it must be `ready`). The workflow: Twain writes copy, then you teach Claude how it wrote that copy, then Claude writes the copy after that. Use it only if the person has Twain.

1. Ask for 3 to 5 pieces of copy Twain wrote for THIS client (pasted or as a file). Never use another client's copy.
2. Reverse engineer them. For each, note how it was built: how it opens, what it says first, how long the sentences and paragraphs are, how it brings in the personal detail, what proof it uses and where, how it asks, how it ends, the tone and the words it favours or avoids. Then list the patterns that repeat across all of them.
3. Write the findings to `clients/<client>/copy/style-from-twain.md` as short, concrete rules (for example "opens with a single observation about the company, never a greeting", "one sentence of proof, then the ask"). Show them and ask what to keep or drop.
4. Write the emails with Claude using those rules AS A STYLE GUIDE, on top of the rules above and the playbook. Do not copy Twain's wording. If a Twain pattern breaks a house rule (a dash, two questions, naming our company in the intro, more than about 80 words), the house rule wins and you say so.
5. Compare the first draft against one of the Twain originals and ask which reads better. Keep the rules that helped, drop the ones that did not.

