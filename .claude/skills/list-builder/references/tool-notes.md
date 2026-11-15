# Tool notes for list-builder

How to run the common sources. Use only the ones in the method plan.

## Cohort databases (members only)
Run the `cohort-databases` skill. The student downloads the file with their own cohort login. It is a free source, so it still goes through the Step 3 sample QA in `list-builder`.

## Clay (credits apply, plan first)
1. Run `clay whoami`. If there is no workspace, offer `connect-clay`.
2. Run `clay searches query-mode reference` and read the grammar before writing a query.
3. Turn the plan into a company query, for example `clay searches query-mode create --query 'select from companies where industry = "Software Development"'`. Show it and ask before running.
4. Run `clay searches query-mode run <searchId>` for one page of results (JSON). Free plans get about 50 results per search.
5. Do the same for people with the job titles from `strategy.md`.
6. Map results into the CSV schema. Set `source` to `clay search`.
Remember the best practice: build outside Clay and import, so credits go to enrichment.

## Free web research (Method 4, custom sources)
1. Search directories, "alternatives to" pages, news, association member lists. See `research.md`.
2. Check each company's own website. Keep only clear fits and write one sentence on why.
3. For people, use the company's team or about page. If no name is public, add a row with only the target title and `source` = `target title only`.

## Google Maps (Method 3)
Apify, Serper or Openmart return local businesses with an address and a website. Decision makers are usually missing, so plan a second step for contacts. Check each tool's pricing before running.

## Lookalikes (Method 2)
Give the tool 3 to 5 of the client's best customers (never invent them). Clean the output by hand, and run the Step 3 sample QA.

## AI agents (Method 5)
Set a budget before you start and validate a sample by hand. Agent results can look confident and be wrong.
