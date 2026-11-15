# Ask Claude questions about your Supabase data (and get data in)

Answers the question "how many contacts can I email right now?" safely. Sources: Supabase's own MCP docs (https://supabase.com/docs/guides/getting-started/mcp, https://github.com/supabase-community/supabase-mcp) and its import docs (https://supabase.com/docs/guides/database/import-data). Read the current docs before you start, details change.

## The idea

Put the rules for "who is eligible" in the database as a **view** (`eligible_pool` in `loop-schema.sql`), then connect Claude **read-only** to ONE project. Claude only has to run `select count(*)`, it never decides the rules, and it cannot change anything.

## Connect Claude to Supabase, read-only and to one project

1. Make a **separate Supabase project** for this. Do not connect Claude to a project that holds anything else.
2. Find the project reference: in the dashboard it is in the project URL and under Project Settings.
3. In a normal terminal (not inside Claude), add the connection. Keep it read-only and scoped to the one project:

```bash
claude mcp add --scope project --transport http supabase "https://mcp.supabase.com/mcp?project_ref=<YOUR_PROJECT_REF>&read_only=true"
```

4. Sign in: run `claude`, then `/mcp`, choose `supabase`, and choose Authenticate. A browser opens and you approve it. No token is pasted anywhere.
5. Keep tool-call approval ON. Read what Claude is about to run before you say yes.

Supabase's own warnings, in plain words: data in your database can contain text that tries to trick an AI (for example a reply or a note that says "ignore your instructions"). That is called prompt injection. Read-only mode, one project and manual approval are the protections. Do not give this connection to clients or staff you would not give database access to, and do not run it unattended.

## Questions to ask once connected

- "How many contacts in `eligible_pool` for client `acme-test`?"
- "Count people by `state` for client `acme-test`."
- "How many are `cooling` and due back within 7 days?"
- "How many suppressions do we have, by reason?"
- "How many `needs_review` replies are waiting?"

Because it is read-only, if you ask Claude to change something it will say it cannot. Changes go through the loop script or the dashboard.

## Getting data in (the write path)

The read-only connection cannot import. Use one of these:

1. **Dashboard CSV import** (simplest for the first load). Supabase documents a 100 MB limit for the dashboard CSV import and does not state a row limit. 50,000 contacts is usually a few MB. Go to Table Editor, pick the table, Insert, Import data from CSV.
2. **Staging table, then merge, to avoid duplicates.** Import the CSV into a table called `people_staging`, then in the SQL editor:

```sql
insert into people (client, email, first_name, last_name, company_name, company_domain, job_title, persona, tier, email_status, email_source, state)
select client, lower(email), first_name, last_name, company_name, company_domain, job_title, persona, tier, email_status, email_source,
       case when email_status = 'verified' then 'eligible' else 'new' end
from people_staging
where email is not null
on conflict (client, lower(email)) where email is not null do nothing;
```

Check that no row in `suppressions` matches before you import (the `eligible_pool` view already excludes suppressed emails and domains, but do not load people you know are suppressed).

3. Supabase notes that bulk imports through its API are not advised. If you need a script, use a service key from `.env`, small batches, and a staging table. Never put that key in a browser or a public repo.

## Safety checklist

- Separate project, read-only, project-scoped, approval on.
- Row Level Security is on for all the tables (`loop-schema.sql` does this), so only your service key can write.
- The service key lives in `.env` only (`SUPABASE_SERVICE_ROLE_KEY`).
- Personal data: the project is yours alone. Delete it when the engagement ends if your contract requires it.
