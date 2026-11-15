# Homework: map your GTM process (the data-input board)

Louis van Wyk set this homework on the 11 Nov session: map a GTM process in Whimsical, then use `process-to-skill` to turn it into something Claude can run. This page is a plain guide based on what was said on that call. **The exact assignment wording and template are Tim's, ask in the community if yours differs.**

## What you are making

One board that shows, for ONE process:

1. **Inputs.** What data or information starts the process (a company list, a people list, a signal, a client call, a form).
2. **Steps.** Each thing that happens, in order. Write them as a person would do them by hand first.
3. **Outputs.** Where the result goes (a sequencer, a CRM, a LinkedIn tool, a report, a message to a person).
4. **Who or what does each step.** You, Claude, a tool (name it), the client.
5. **Where it breaks.** The steps that go wrong, and what must never happen automatically (sending, buying, deleting, launching).

If you use Clay, this is the same lens as Input, Clay Action, Output (see `clay-table-planner`): Input, then what is done to it (enrich, qualify, personalize), then Output.

## How to build it in Whimsical

1. Create a new board and call it `<client or you>: <process name>`.
2. Make a flowchart, left to right. One box per step. Use one colour for "you", one for "Claude", one for "a tool".
3. Put inputs on the far left and outputs on the far right.
4. Draw a dashed box around any step that touches personal data, and a red box around any step that sends, spends or deletes.
5. Add a short note under each step: which tool, what it costs, how you would check it worked.

No Whimsical? A bulleted list in a markdown file works. The point is to see the whole process on one page.

## Pick a good first process

Small, repeated, and safe to test. Examples: "turn a client call into updates to `client.md`", "weekly report from my sequencer", "re-engage people who did not reply" (this is what the Loop GTM is), "find and verify contacts for a new segment".

## What to bring to `process-to-skill`

The board (or its text), the client it is for, how often you run it, and what goes wrong today. Then run `process-to-skill`. It will grill you on the details one question at a time.
