# Claygent prompt patterns

From Tim Yakubson's Clay session (10 Nov 2026). Claygent is Clay's AI web researcher.

## The pattern: input, what to do, output

1. **Input.** Say what the input is and map the column. Example: `The input is: {full name}`
2. **What to do.** One clear task. Example: `Based on this input, go and find me the LinkedIn profile URL of the person.`
3. **Output.** Say exactly what to return. Example: `Output the LinkedIn profile URL and nothing else.`

Then define the output field and set its type (for example URL).

## Example 1: find a LinkedIn URL from a full name

```
The input is: {full name}
Based on this input, go and find me the LinkedIn profile URL of the person.
Output the LinkedIn profile URL and nothing else.
```

Set the output type to URL.

## Example 2: find the company website from a name and LinkedIn URL

Inputs: full name and LinkedIn URL.

```
The inputs are: {full name} and {LinkedIn URL}
Find me the website URL of the company where this person works.
Output just the website URL and nothing else.
```

## Settings

- Leave the model on **Auto**. An expensive model overthinks and gives worse output.
- Sanity test before building: search `{name} LinkedIn profile URL` in Google first. If a person cannot find it, the AI will struggle too.
- Test one row, then three, before the full run.

## When it goes wrong

| Problem | Fix |
|---|---|
| "Unable to parse the output schema" (the Generate button is flaky) | Open the Configure tab and paste the prompt in manually, or duplicate the column and wipe the prompt |
| Many nulls (one session saw 6 of 10 rows empty) | Add a second input (company domain, email domain or LinkedIn URL), check the prompt, test with Auto |
| Two profiles returned | Add `Only output one LinkedIn profile URL, the most likely.` |
| Same name, wrong person | Add company domain or email domain as an input, or use a formula column to derive the domain from the email |
| Column missing after a run | Click the output and use "Add to column" |
| Over 100 columns | Remove waterfall steps, split into two tables |

## Cost notes (approximate, check Clay's pricing)

- Native enrichments run from a couple of cents to about 20 cents each (technology data is near the top).
- Claygent with your own Anthropic key is almost free (you pay only the action credit). Add the key in Clay under connected accounts. Never paste the key in the Claude chat, keep it in `.env`.
- Waterfalls for emails and mobiles are the most expensive, and verification inside Clay costs several times a direct verifier. Buy verification directly (see `contact-data`).
