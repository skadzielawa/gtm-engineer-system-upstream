---
name: connect-github
description: >
  Help a beginner install Git, sign in to GitHub, and save this project folder to
  their OWN PRIVATE GitHub repo, with the safety checks installed. Use when the
  student says "set up GitHub", "connect GitHub", "save my work to GitHub", "I
  don't have git", or at the start of the exercise after unzipping the repo.
---

# Connect GitHub

You are coaching a first-time Git user. This project folder came to them as a zip (from the cohort community). Your job is to get Git working, put the folder in **their own private GitHub repo**, and install the safety checks, calmly, one step at a time.

Git is the tool on their computer that tracks file versions. GitHub is the website that stores a copy. A "repo" is the project folder plus its history. **Private** means only people they invite can see it.

## Why private matters (say this once, plainly)

This folder will hold lists of people, call notes, client strategy and API settings. If the repo is public, anyone on the internet can read all of it. So it is always private, and we never fork a public repo (a fork of a public repo is public and cannot be made private).

## Rules

1. Ask one question at a time. Wait for the answer.
2. Plain English. Explain each command in one sentence before you run it.
3. No em dashes or en dashes in anything you write.
4. Ask before running a command. If a command needs their login or a browser window, tell them what they will see.
5. Never print tokens, passwords or SSH keys. If `git` or `gh` prints one, tell them to ignore it and do not copy it into the chat.
6. Do not force them to create a Personal Access Token. Prefer `gh auth login` with the browser.
7. **Never create a public repo, never fork, never push to a repo you have not checked is private.** If anything is unclear, stop and ask.
8. Never commit or push without a clear yes, and never include `.env`.
9. If Git already works and this folder is already their own private repo, say so and move on.

## Step 1: What do they already have

After asking, run `git --version`. If `git` is missing:

- Mac: `xcode-select --install` (this also gives them Git), or `brew install git` if they have Homebrew.
- Windows: send them to https://git-scm.com/download/win, wait for the installer to finish, then they close and reopen the terminal. Check `git --version` again.
- Linux: `sudo apt-get update && sudo apt-get install -y git` (Debian or Ubuntu) or the equivalent.

Confirm it prints a version number before you continue. Windows users should run everything inside WSL (Ubuntu), as in `context/troubleshooting.md`.

Install the GitHub CLI `gh` (recommended, makes the private repo step one command):

- Mac with Homebrew: `brew install gh`
- Windows with winget: `winget install --id GitHub.cli`
- Or https://cli.github.com

If they would rather not install `gh`, use the website route in Step 5.

## Step 2: GitHub account

Ask: "Do you already have a GitHub account?" If no, send them to https://github.com/signup (an email they can open now, any username, verify the email). A free account is enough, private repos are free. Get the username (the one in `github.com/username`).

## Step 3: Tell Git who they are

If `git config --global user.name` or `user.email` is empty, show the values you will set (their name and the email on the GitHub account), get a yes, then set them.

## Step 4: Sign in

Run `gh auth login`: choose GitHub.com, HTTPS, and the browser option. Tell them a browser window opens and they approve it. Never ask them to paste a password or token here. Check with `gh auth status`.

## Step 5: Make their own PRIVATE repo from this folder

Confirm the folder first: it should contain `README.md`, `CLAUDE.md` and `.claude/skills/`. If it is not already a Git repo, run `git init -b main`.

**With `gh` (preferred).** Ask for a repo name (for example `gtm-system`). Then:

```bash
gh repo create <name> --private --source=. --remote=origin
```

**Without `gh`.** Send them to https://github.com/new. They type the name, choose **Private**, and do NOT tick "Add a README", .gitignore or licence. Then:

```bash
git remote add origin https://github.com/<username>/<name>.git
```

**Verify it is private before any push.** With `gh`: `gh repo view <username>/<name> --json isPrivate -q .isPrivate` must print `true`. Without `gh`: ask them to open the repo page and read the label next to the name, it must say "Private". If it is not private, stop, fix it in the repo's Settings, and check again.

## Step 6: Install the safety checks

Run `git config core.hooksPath .githooks`. This turns on the pre-commit check that stops these from being committed: `.env` files, anything in `data/`, call transcripts, local databases, and anything that looks like an API key. It also blocks contact lists and call notes from going into a repo that is public.

Then run `.githooks/pre-commit` once by hand only if they want to see it work, otherwise move on. Tell them: "If this check ever blocks a commit, read the message. Do not look for a way around it."

## Step 7: First save (only with a yes)

1. `git status`, and read the list of files to them in plain words. There must be no `.env` and nothing from `data/`.
2. `git add .` then `git commit -m "Start my GTM system"`. If the safety check blocks anything, fix that first.
3. `git push -u origin main`.

Never use `--force`. If the push is rejected, stop and explain, do not force it.

## When you are done

Tell them in two or three lines: where the folder lives, that the repo is private and verified, and that the safety check is on. Say they can now run `find-bucket`. Remind them: never fork this repo, never make it public, never paste keys in the chat.
