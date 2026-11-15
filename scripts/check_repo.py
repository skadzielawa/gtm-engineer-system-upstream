#!/usr/bin/env python3
"""Repo health check. Run before you share or release this repo:

  python3 -I scripts/check_repo.py            # normal checks
  python3 -I scripts/check_repo.py --release  # also checks the repo is clean to hand to students

Checks:
  1. Every skill has a SKILL.md with frontmatter, a name equal to its folder, and a description.
  2. No em dashes or en dashes in OUR files (third-party files are exempt, see THIRD_PARTY below).
  3. Every file path written in backticks in our docs exists.
  4. No key-like secrets in tracked-looking files.
  5. --release only: no .env, no BUCKET.md or STACK.md of yours, no real clients, no data/ downloads,
     no local databases, and the licence files are present.
Exits 1 if anything fails. Reads files only.
"""
import glob
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
THIRD_PARTY = (
    "playbooks/hormozi-wiki/", "playbooks/source/", ".claude/skills/mafia-offer/", ".claude/skills/humanizer/",
    ".claude/skills/obsidian-", ".claude/skills/json-canvas/", ".claude/skills/knap/", ".claude/skills/defuddle/",
    "context/listlab-original-CLAUDE.md", "THIRD_PARTY_NOTICES.md", "LICENSE",
)
SKIP_DIRS = {".git", "__pycache__", "node_modules", "data"}  # data/ holds raw personal/cohort data, never ours to style-check
OPTIONAL = ("playbooks/hormozi-wiki",)  # left out of the release zip until permission is confirmed
EXAMPLE_CLIENTS = {"example-co", "example-ledger-co", "wrenfield-search", "brightkiln-systems", "marlowe-hale-advisory", "_template"}
TEXT_EXT = (".md", ".txt", ".json", ".py", ".sh", ".sql", ".csv", ".yml", ".yaml", ".example")
SECRET = re.compile(r"""(?i)(api[_-]?key|secret|token|password|service[_-]?role)\s*[:=]\s*['"]?[A-Za-z0-9_\-/+=.]{24,}""")
problems = []


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, "/")


def files():
    for d, dirs, fs in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in fs:
            yield os.path.join(d, f)


def is_third(r):
    return any(r.startswith(t) for t in THIRD_PARTY)


def check_skills():
    for sk in sorted(glob.glob(os.path.join(ROOT, ".claude/skills/*/"))):
        name = os.path.basename(sk.rstrip("/"))
        f = os.path.join(sk, "SKILL.md")
        if not os.path.exists(f):
            problems.append(f"skill {name}: no SKILL.md")
            continue
        t = open(f, encoding="utf-8").read()
        m = re.match(r"^---\n(.*?)\n---\n", t, re.S)
        if not m:
            problems.append(f"skill {name}: SKILL.md has no frontmatter")
            continue
        fm = m.group(1)
        n = re.search(r"^name:\s*(.+)$", fm, re.M)
        if not n or n.group(1).strip().strip('"') != name:
            problems.append(f"skill {name}: frontmatter name does not match the folder")
        if not re.search(r"^description:", fm, re.M):
            problems.append(f"skill {name}: no description")


def check_dashes():
    for p in files():
        r = rel(p)
        if is_third(r) or not r.endswith(TEXT_EXT):
            continue
        try:
            t = open(p, encoding="utf-8").read()
        except Exception:
            continue
        if "\u2014" in t or "\u2013" in t:
            problems.append(f"{r}: contains an em dash or en dash")


def check_paths():
    pat = re.compile(r"`((?:context|playbooks|clients|\.claude|scripts|brain|examples)/[A-Za-z0-9_.\-/<>*]+)`")
    for p in files():
        r = rel(p)
        if is_third(r) or not r.endswith(".md"):
            continue
        for m in pat.finditer(open(p, encoding="utf-8", errors="ignore").read()):
            x = m.group(1).rstrip("/")
            if any(c in x for c in "<>*") or x.endswith("-archive") or "/transcripts" in x or "proposed-updates" in x or "/loop/" in x:
                continue
            if x.startswith("clients/") and x.split("/")[1] not in EXAMPLE_CLIENTS:
                continue
            if x.startswith(OPTIONAL):
                continue
            if not os.path.exists(os.path.join(ROOT, x)) and not os.path.exists(os.path.join(os.path.dirname(p), x)):
                problems.append(f"{r}: refers to {x} which does not exist")


def check_secrets():
    for p in files():
        r = rel(p)
        if r == ".env.example" or is_third(r) or not r.endswith(TEXT_EXT):
            continue
        for i, line in enumerate(open(p, encoding="utf-8", errors="ignore"), 1):
            if SECRET.search(line):
                problems.append(f"{r}:{i}: looks like an API key or secret")


def check_release():
    for must in ("LICENSE", "THIRD_PARTY_NOTICES.md", ".gitignore", ".env.example", ".claude/settings.json", ".githooks/pre-commit", "scripts/precommit_check.py"):
        if not os.path.exists(os.path.join(ROOT, must)):
            problems.append(f"release: missing {must}")
    for bad in (".env", "BUCKET.md", "STACK.md", "data"):
        if os.path.exists(os.path.join(ROOT, bad)):
            problems.append(f"release: remove {bad} before sharing (see scripts/build_release.py)")
    cdir = os.path.join(ROOT, "clients")
    if os.path.isdir(cdir):
        for c in os.listdir(cdir):
            if c not in EXAMPLE_CLIENTS and not c.startswith("."):
                problems.append(f"release: real client folder clients/{c} must not be shared")
    for p in files():
        if p.endswith((".sqlite", ".sqlite3", ".db")):
            problems.append(f"release: local database {rel(p)} must not be shared")


def main():
    check_skills()
    check_dashes()
    check_paths()
    check_secrets()
    if "--release" in sys.argv:
        check_release()
    if problems:
        print(f"{len(problems)} problem(s):")
        for x in problems:
            print("  - " + x)
        sys.exit(1)
    print("Repo check passed." + (" Clean to release." if "--release" in sys.argv else ""))


if __name__ == "__main__":
    main()
