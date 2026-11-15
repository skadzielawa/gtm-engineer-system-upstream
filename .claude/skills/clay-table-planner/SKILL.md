---
name: clay-table-planner
description: >
  Plan a Clay table before building it, using the Input, Clay Action, Output
  (I-C-O) framework: write the manual steps, map each to an enrichment, count
  columns and cost, and write a build plan. Use when someone says "plan a Clay
  table", "I-C-O", "how do I build this in Clay", "enrich this list in Clay", or
  before any Clay build. Optional if the person does not use Clay.
---

# Clay table planner

From Tim Yakubson's Clay session (10 Nov 2026). Simplify any Clay build by writing it as the manual steps a person would do, then mapping each step to Clay. Plan in this repo first, build the table in the Clay interface second.

## Rules

1. Plan before building. Do not create or run anything in Clay from this skill. It only writes a plan.
2. Free first. Use the free plan and the person's own keys where possible. Say where credits will be spent, before they are spent. Check current Clay pricing, it changes.
3. No guessing emails or phones. Finding them is `contact-data`, which has its own approval gate.
4. No em dashes or en dashes.

## The framework

- **Input:** where the data starts. Three types: a company list, a people list, or job data.
- **Clay Action:** what Clay does to it. Three things: enrich (add a data point), qualify (decide if it fits), personalize (write something specific). A signal is enrich first, then qualify.
- **Output:** where it goes. A sequencer, a LinkedIn tool, a call script or battle card, or a CRM record or task.
- Orchestration (Clay, Claude Code) centralises and connects. Execution (email and LinkedIn tools) sends. The Output side is usually execution.

## Steps

1. Read `STACK.md` and `clients/<client>/strategy.md` and `client.md`. Ask: "What do you want to end up with?" (for example, a list of qualified people with LinkedIn URLs, websites and emails, sent to a sequencer).
2. **Write the manual steps first.** Ask how a person would do it by hand: step 1, step 2, step 3. Do not mention Clay yet.
3. **Map each step to I-C-O.** One row per step: Input columns, Clay action, Output column, type (company, people, job), free or credit cost, risk.
4. **Choose the cheapest tool for each action.** Free web or AI step before a paid provider. One provider per data point. Waterfalls (many providers in order) cost a lot, add many columns (one example went from 5 to 31) and hit the 100-column cap per table, so avoid them unless the person has seen the cost.
5. **Inputs that avoid ambiguity.** Full name alone returns the wrong person. Add the company domain, LinkedIn URL or email domain as inputs. Email and mobile finders need full name plus company website.
6. **Write the AI prompts** from `references/claygent-prompts.md`: input, what to do, "output X and nothing else". Leave the model on Auto.
7. **Test plan:** Save and do not run, then run row 1, then 3 rows, check the result, then the rest. Count credits before the full run.
8. **Table hygiene:** one workbook is the spreadsheet and each table is a tab. Rename the table and every step ("step one, find LinkedIn URL"). Colour the input columns green. Put a header over the actions. Use "Add to column" on an output to keep it.
9. **Data in:** CSV import is simplest. Other ways: MCP, the CLI, a webhook source for another tool, or an HTTP API call for tools Clay does not support natively.
10. Save the plan to `clients/<client>/lists/<date>-clay-table-plan.md` and show it. Ask: "Anything wrong or missing?"
11. Next step: the person builds the table in Clay, then returns the results as a CSV to `lists/`, then `contact-data` or `new-campaign`.

## Plan template

```markdown
# Clay table plan: <name>
Client: <client>  |  Date: <date>  |  Goal: <end result>

## Manual steps
1.
2.

## I-C-O map
| # | Step | Input columns | Clay action (enrich, qualify, personalize) | Output column | Cost | Notes |
|---|---|---|---|---|---|---|

## Counts
- Rows: <n>   Columns planned: <n> of 100
- Estimated credits for a 3 row test: <n>   Full run: <n>

## Test plan
Save and do not run, row 1, 3 rows, then the rest.

## Output destination
<sequencer, LinkedIn tool, call script, CRM>
```
