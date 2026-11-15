#!/usr/bin/env python3
"""Build the release zip for the Circle community. Reads this repo, writes ONE new zip file.

  python3 -I scripts/build_release.py --version 0.1 --out ~/Desktop

It copies the repo to a temporary folder, removes everything that must not be shared, runs the repo check in
release mode, then zips the result and prints a SHA-256 you can quote. It never changes your working copy and
never overwrites an existing zip.

Left OUT of the zip on purpose:
  .git, .env, BUCKET.md and STACK.md (yours, find-bucket and setup-stack make them for each student), data/,
  local databases, every real client folder (the template and the invented examples stay).

playbooks/hormozi-wiki ships by default (Tim's decision, 15 Nov 2026, despite its missing licence file).
Pass --exclude-hormozi to leave it out of a given build instead.
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KEEP_CLIENTS = {"example-co", "example-ledger-co", "wrenfield-search", "brightkiln-systems", "marlowe-hale-advisory", "_template"}
ALWAYS_SKIP = {".git", "__pycache__", "node_modules", ".DS_Store", ".env", "BUCKET.md", "STACK.md", "data", "outputs", ".obsidian"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", required=True)
    ap.add_argument("--out", default=os.path.expanduser("~/Desktop"))
    ap.add_argument("--exclude-hormozi", action="store_true", help="leave playbooks/hormozi-wiki out of this build")
    a = ap.parse_args()

    out_zip = os.path.join(os.path.expanduser(a.out), f"gtm-engineer-system-v{a.version}.zip")
    if os.path.exists(out_zip):
        sys.exit(f"{out_zip} already exists. I will not overwrite it. Pick a new --version or move the old file.")

    tmp = tempfile.mkdtemp(prefix="gtm-release-")
    dest = os.path.join(tmp, "gtm-engineer-system")

    def ignore(d, names):
        rel = os.path.relpath(d, ROOT).replace(os.sep, "/")
        skip = set()
        for n in names:
            p = (rel + "/" + n) if rel != "." else n
            if n in ALWAYS_SKIP or n.endswith((".pyc", ".sqlite", ".sqlite3", ".db")):
                skip.add(n)
            elif rel == "clients" and n not in KEEP_CLIENTS:
                skip.add(n)
            elif p == "playbooks/hormozi-wiki" and a.exclude_hormozi:
                skip.add(n)
        return skip

    shutil.copytree(ROOT, dest, ignore=ignore)
    # keep a folder so the brain and outputs exist for students
    os.makedirs(os.path.join(dest, "outputs"), exist_ok=True)
    open(os.path.join(dest, "outputs", ".gitkeep"), "w").close()
    for sub in ("clients/example-co/lists", "clients/example-co/campaigns", "clients/example-co/copy"):
        os.makedirs(os.path.join(dest, sub), exist_ok=True)

    r = subprocess.run([sys.executable, "-I", os.path.join(dest, "scripts", "check_repo.py"), "--release"], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())
    if r.returncode != 0:
        shutil.rmtree(tmp, ignore_errors=True)
        sys.exit("The repo check failed on the release copy. Nothing was written. Fix the problems above and run again.")

    os.makedirs(os.path.dirname(out_zip), exist_ok=True)
    n = 0
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for d, dirs, fs in os.walk(dest):
            for f in sorted(fs):
                full = os.path.join(d, f)
                z.write(full, os.path.relpath(full, tmp))
                n += 1
    h = hashlib.sha256(open(out_zip, "rb").read()).hexdigest()
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"Wrote {out_zip} ({n} files, {os.path.getsize(out_zip) // 1024} KB)")
    print(f"SHA-256: {h}")
    print("Left out: your BUCKET.md and STACK.md, .env, data/, real clients" + (", Hormozi wiki" if a.exclude_hormozi else "") + ".")
    print("Before you post it: keep the written confirmations from Louis (List Lab base) and Hafsa (her PDF), see THIRD_PARTY_NOTICES.md.")


if __name__ == "__main__":
    main()
