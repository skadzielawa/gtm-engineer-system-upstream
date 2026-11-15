# Working in one repo with other people

Louis van Wyk runs his whole agency out of one repo, with other staff sharing it and handing work to each other. It works, and it needs a few habits so nobody overwrites anybody. Read this before you invite anyone.

## The big decision first: who can see what

**GitHub access is for the whole repo. You cannot give someone only one folder.** Anyone you invite can read every client folder, every contact list, every call note.

| Option | Good when | Watch out |
|---|---|---|
| One private repo, trusted staff (Louis's model) | A small team, all under the same confidentiality terms | Everyone sees all clients. Fine only if your contracts and NDAs allow it |
| One private repo per client, shared skills copied in | A client's contract limits who can see their data, or one client is sensitive | More repos to keep up to date. Skills must be copied and updated in each |
| Your private repo only, no one else invited | Solo operator | Simplest, nothing to manage |

Contact lists and call notes are **personal data**. Giving a person access means giving them access to it. Check your contracts and your local data rules, and remove access and rotate any shared keys when someone leaves. This is guidance, not legal advice.

## Keys are never shared through the repo

Each person has their own `.env` on their own machine. Never commit it (the pre-commit check blocks it). Share a key only through a password manager, and prefer each person having their own login or API key.

## The daily routine (everyone)

1. **Pull first.** Before you start work: `git pull`. `/catch-up` will tell you what changed and what needs you. If someone else worked on your client, read their latest `HANDOFF.md` and call notes before you start.
2. **Work in one client folder at a time**, and say in the team chat which client you are in.
3. **Save and share in small steps.** Commit when something is done, with a plain message: `<client>: what you did` (for example `acme-test: finished strategy section 1.3`).
4. **Pull again, then push.** `git pull --rebase`, then `git push`. If it says there are changes you do not have, pull first. Never `git push --force`.
5. **End with `/handoff`** for the client you worked on. Add your initials to the dated session note: `sessions/2026-11-15-ab.md`. Separate files per person mean far fewer clashes than everyone editing one file.

## Who edits what

- **One owner per client at a time.** Put `Owner: <name>` at the top of the client's `HANDOFF.md`. Others read it, they do not change it unless they take over (say so in chat, and update the owner line).
- **Shared files** (`CLAUDE.md`, skills, `context/`, `scripts/`): change them on a branch and ask for a second pair of eyes before merging. A mistake here affects every client. Ask Claude: "make a branch called `fix-copywriter-rule`, make the change, and show me the diff".
- **Do not edit the same file at the same time.** If you must, say so in chat first.

## When you hit a merge conflict

Git is telling you two people changed the same lines. It looks like `<<<<<<<` and `>>>>>>>` in a file. Do not panic and do not delete either side blindly.

1. Stop and tell Claude: "Resolve the merge conflict in `<file>`. Keep both people's changes where they do not clash, and ask me about the rest."
2. Read what it proposes, especially for `HANDOFF.md`, `client.md` and `strategy.md`.
3. Only then `git add` the file and `git commit`.

If you are unsure, stop and ask the teammate who changed the file.

## The Loop database and other binary files

The Loop's local database (`loop.sqlite`) is not for Git (it is ignored on purpose, and merges badly). Only **one person or machine** should run the Loop for a client, or move it to Supabase so everyone reads the same shared data.

## New staff checklist

1. Invite them to the private repo with the lowest access they need (write access if they commit, read access if they only look).
2. They run `connect-github` (clone and set up, with the safety check), then `setup-stack` for their own keys.
3. They run `/catch-up`, read the client's `HANDOFF.md`, and work from there.
4. Agree who owns which client, and write it in each `HANDOFF.md`.

## When someone leaves

Remove their access to the repo first. Then rotate any keys they used and revoke their sequencer, database and tool logins. Check their clients have an owner.
