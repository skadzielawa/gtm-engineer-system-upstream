#!/usr/bin/env python3
"""Pre-commit safety check. Blocks commits that would leak secrets or personal data.

Installed by the connect-github skill with:  git config core.hooksPath .githooks
It blocks these staged files: .env files (except .env.example), anything under data/, call transcripts,
local databases and sequencer downloads, and any added line that looks like an API key or secret.
If the GitHub CLI is available it also blocks contact lists and call notes from going into a PUBLIC repo.
Read the message it prints. Do not look for a way around it.
"""
import fnmatch
import os
import re
import subprocess
import sys

BLOCK_PATTERNS = [
    (".env", "an .env file holds your API keys"),
    (".env.*", "an .env file holds your API keys"),
    ("*/.env", "an .env file holds your API keys"),
    ("data/*", "data/ holds cohort-only downloads, not for Git"),
    ("*/calls/transcripts/*", "call transcripts hold other people's words"),
    ("*.sqlite", "a local database holds personal data"),
    ("*.sqlite3", "a local database holds personal data"),
    ("*.db", "a local database holds personal data"),
    ("clients/*/loop/*", "Loop files hold personal data"),
    ("*/leads.json", "a sequencer download holds personal data"),
    ("*/events.json", "a sequencer download holds personal data"),
]
ALLOW = {".env.example"}
EXAMPLE_CLIENTS = ("example-co", "example-ledger-co", "wrenfield-search", "brightkiln-systems", "marlowe-hale-advisory", "_template")
SECRET = re.compile(r"""(?i)(api[_-]?key|secret|token|password|passwd|service[_-]?role)\s*[:=]\s*['"]?[A-Za-z0-9_\-/+=.]{20,}""")


def sh(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def staged_files():
    r = sh("git", "diff", "--cached", "--name-only", "--diff-filter=ACMR")
    return [l for l in r.stdout.splitlines() if l.strip()]


def is_personal_client_file(path):
    parts = path.split("/")
    if len(parts) >= 4 and parts[0] == "clients" and parts[1] not in EXAMPLE_CLIENTS:
        return parts[2] in ("lists", "calls") or path.endswith("HANDOFF.md")
    return False


def repo_is_public():
    if sh("git", "remote", "get-url", "origin").returncode != 0:
        return False
    if sh("gh", "--version").returncode != 0:
        return False
    r = sh("gh", "repo", "view", "--json", "isPrivate", "-q", ".isPrivate")
    return r.returncode == 0 and r.stdout.strip() == "false"


def main():
    files = staged_files()
    problems = []
    for f in files:
        if os.path.basename(f) in ALLOW:
            continue
        for pat, why in BLOCK_PATTERNS:
            if fnmatch.fnmatch(f, pat) or fnmatch.fnmatch(os.path.basename(f), pat):
                problems.append(f"BLOCKED {f}: {why}.")
                break
    for f in files:
        if os.path.basename(f) in ALLOW:
            continue
        d = sh("git", "diff", "--cached", "-U0", "--", f).stdout
        for line in d.splitlines():
            if line.startswith("+") and not line.startswith("+++") and SECRET.search(line):
                problems.append(f"BLOCKED {f}: a line looks like an API key or secret. Put keys in .env, never in a tracked file.")
                break
    if any(is_personal_client_file(f) for f in files) and repo_is_public():
        problems.append("BLOCKED: this repo is PUBLIC and you are committing client lists or call notes. Make the repo private first (GitHub, Settings, Danger zone), then commit again.")
    if problems:
        print("\nSafety check stopped this commit:\n")
        for p in problems:
            print("  " + p)
        print("\nFix the problem and try again. Do not use --no-verify.\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
