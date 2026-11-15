# The 6 ways to build a lead list

Source: Marco Pereira, "List Building 101", Clay GTM Engineer Cohort week 2. Tool names are the ones named in the session. Check current pricing and terms before using any of them, and judge each by your own sample test, not by vendor benchmarks. For non-sponsored rankings use the cohort's tool directory: https://www.unlockgtme.com/tool-directory

## How to choose

| Rule | Situation | Method |
|---|---|---|
| 1 | Big, clear B2B market | LinkedIn-based data |
| 2 | Niche but fuzzy definition | Lookalike tools |
| 3 | Local businesses | Google Maps scraping |
| 4 | Hidden or structured sources | Custom scraping |
| 5 | Ultra niche or unknown TAM | AI agents, semantic search |
| 6 | High volume, cost matters more than precision | Unlimited data tools |

Most real ICPs need **two or more methods combined**. Example from the session: standard manufacturers came from Method 1 (LinkedIn), but an orchard segment barely exists on LinkedIn or standard databases, so it came from regional industry association websites (Method 4).

## The methods

**1. LinkedIn-based data.** Tools: Prospeo, AI Ark. Pros: high quality, self-updating job titles, best for targeting specific roles, easy to scale. Cons: data can go stale, limited private-profile access, messy company data. Best for most B2B outreach where the audience is active on LinkedIn (about 80 percent of cases, per the session).

**2. Lookalike tools.** Tools: Ocean.io, Disco, Company Enrich. Input a few companies and the tool finds similar ones from website or content data. Pros: great for niche markets without clean filters, goes beyond LinkedIn. Cons: results can be vague, needs manual cleaning. Best when the ICP does not fit clean industry filters (for example fintech).

**3. Google Maps scraping.** Tools: Serper, Openmart, Apify. Pros: excellent for local businesses, easy volume. Cons: hard to find decision makers, noisy. Best for local and service businesses.

**4. Custom scraping.** Examples: directories, databases, government sites, associations. Tools: AI coding tools (Cursor, Claude), scraping extensions, Instant Data Scraper (Chrome extension). Pros: highly targeted hidden sources, low competition. Cons: manual effort to find sources, smaller datasets. Best for unique niches.

**5. AI agents, semantic search (advanced).** Tools: Exa, Parallel, Manus, context.dev. Feed it a few examples and it finds similar companies from patterns. Pros: powerful for ultra niche markets with a hidden TAM, can find new segments. Cons: more setup, needs budget control and validation. Best for very niche markets.

**6. Unlimited data tools.** Tools: Enrichment API, GetLeads, FullEnrich, LeadOcean, BlitzAPI, Loopster. They claim effectively unlimited email and mobile lookups through MCP, CLI or their own database, by combining many providers. Pros: very cheap per contact at scale, a strong fit for agency-style high volume. Cons: the underlying data market consolidates as providers acquire or resell each other, so quality and vendor stability can shift. Best for high volume where cost per contact matters more than perfect precision.

## Data waterfalls

Run several providers in sequence on the same company or contact. A single provider often covers only 50 to 60 percent of a list, and stacking providers (for example through FullEnrich) gets the most coverage, at a higher cost. Compare providers on your own sample with `.claude/skills/list-builder/scripts/compare_providers.py` before choosing one provider or a waterfall.

## Quality gates (do not skip)

- Test 5 then 10 companies, and 5 then 10 contacts, before scaling.
- Ask what percentage of businesses each qualifier screens out. Fix a criterion that removes about 99 percent instead of guessing.
- Spot check by hand. Count how many sampled rows are really right.

## Where to build

Build and qualify the list outside Clay, then bring it in (API, MCP, CLI, webhook or a native integration, at least 5 ways in). Clay charges data credits and action credits for everything, so use it for enrichment and orchestration.

## If you have no ICP of your own (practice example from the session)

A solar installer targeting about 1,370 electronics manufacturing facilities in three US states. Qualifiers: a real facility, privately or family owned, 10+ years in business, 50+ employees, tiered A, B or C by energy use and size. Contacts: owner or CEO, CFO, COO, and plant, facilities, engineering or sustainability leads.
