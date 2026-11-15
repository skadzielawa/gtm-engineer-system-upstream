-- Loop GTM schema: run AFTER the two tables in connect-supabase/SKILL.md exist.
-- Extends companies and people, adds suppressions, sends, agent_runs and the eligible_pool view.
-- Safe to run once. Read it before you paste it. Design notes: .claude/skills/loop-gtm/SKILL.md
-- Run it in a project with NO real people in it first, or take a backup.

-- 1. People: contact, loop state and timers
alter table people add column if not exists email text;
alter table people add column if not exists email_status text default 'unverified';   -- verified, catch-all, risky, invalid, unverified
alter table people add column if not exists email_source text;
alter table people add column if not exists linkedin_url text;
alter table people add column if not exists persona text;
alter table people add column if not exists state text default 'new';                  -- new, eligible, in_sequence, cooling, positive_reply, bounced_hard, unsubscribed, dormant
alter table people add column if not exists recontact_after timestamptz;
alter table people add column if not exists attempts int default 0;
alter table people add column if not exists last_sent_at timestamptz;
alter table people add column if not exists last_outcome text;
alter table people add column if not exists verified_at timestamptz;

create unique index if not exists people_client_email_idx on people (client, lower(email)) where email is not null;
create index if not exists people_state_idx on people (client, state, recontact_after);

-- 2. Companies: disqualify without deleting
alter table companies add column if not exists status text default 'active';           -- active, disqualified
alter table companies add column if not exists about text;
alter table companies add column if not exists people_count int;

-- 3. Suppressions: permanent. Never delete rows from this table.
create table if not exists suppressions (
  id bigint generated always as identity primary key,
  client text,                       -- null means applies to every client
  email text,
  domain text,                       -- set only when the whole company objected
  reason text not null,              -- unsubscribe, stop_reply, do_not_contact, hard_bounce, complaint, not_interested, legal
  source text,                       -- sequencer name, reply, manual
  created_at timestamptz default now(),
  check (email is not null or domain is not null)
);
create index if not exists suppressions_email_idx on suppressions (lower(email));
create index if not exists suppressions_domain_idx on suppressions (lower(domain));

-- 4. Sends: one row per person per campaign, for learning from replies
create table if not exists sends (
  id bigint generated always as identity primary key,
  client text,
  person_id bigint references people(id),
  campaign_id text,
  sequence_version text,
  copy_variant text,
  mailbox text,
  sent_at timestamptz,
  outcome text,                      -- none, positive, negative, ooo, wrong_person, bounce, unsubscribe
  reply_class text,
  reply_text text,                   -- optional, personal data, leave null if you do not need it
  created_at timestamptz default now()
);
create index if not exists sends_person_idx on sends (person_id);

-- 5. Agent runs: a log of every sync
create table if not exists agent_runs (
  id bigint generated always as identity primary key,
  client text,
  ran_at timestamptz default now(),
  dry_run boolean default true,
  counts jsonb,
  errors text
);

-- 6. The eligible pool is a VIEW, so it can never drift out of sync
create or replace view eligible_pool with (security_invoker = true) as
select p.*
from people p
where p.state = 'eligible'
  and p.email is not null
  and p.email_status = 'verified'
  and coalesce(p.attempts, 0) < 3
  and not exists (
    select 1 from suppressions s
    where (s.client is null or s.client = p.client)
      and (lower(s.email) = lower(p.email)
           or (s.domain is not null and lower(s.domain) = lower(p.company_domain)))
  );

-- 7. Lock the tables down. With no policies, only your secret (service role) key can read or write.
alter table companies enable row level security;
alter table people enable row level security;
alter table suppressions enable row level security;
alter table sends enable row level security;
alter table agent_runs enable row level security;
-- Keep the secret key in .env only (SUPABASE_SERVICE_ROLE_KEY). Never put it in a browser or a public repo.
