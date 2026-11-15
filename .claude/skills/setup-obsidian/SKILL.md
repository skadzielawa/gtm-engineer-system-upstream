---
name: setup-obsidian
description: >
  Walk a beginner through installing Obsidian, opening this repo's brain folder
  as a vault, and using it as a second brain for winning campaigns, pricing and
  learnings. Use when someone says "set up Obsidian", "install Obsidian", "second
  brain", "obsidian vault", or "where do I keep my winning campaigns".
---

# Set up Obsidian (your second brain)

Obsidian is a free notes app that reads plain markdown files. Markdown beats PDFs as context for Claude, because Claude can read it directly. The idea (Louis van Wyk, 11 Nov): keep your best past campaigns, pricing and learnings as markdown, so every new client starts from what already worked. You do not need Obsidian for the rest of this system, it is optional.

## Rules

1. One step at a time. Plain words. Ask before running a command.
2. No em dashes or en dashes.
3. Do not install community plugins or anything from a source the person cannot vouch for. Obsidian's built-in features are enough.
4. Never put client names, contact data, keys or call transcripts in the brain folder. Keep it to your own learnings and anonymized patterns, so you can share it safely.
5. Do not set up Obsidian Sync or Publish (paid). Git already saves the folder.

## Steps

1. **Install Obsidian.**
   - Mac: download from https://obsidian.md, or `brew install --cask obsidian` if they use Homebrew.
   - Windows: download the installer from https://obsidian.md, or `winget install Obsidian.Obsidian`.
   - If a command fails, use the website download. Open the app once.
2. **Open the brain folder as a vault.** In Obsidian choose "Open folder as vault" and pick the `brain/` folder inside this repo. If `brain/` does not exist, create it from the template below first. Opening just `brain/` keeps client folders out of Obsidian.
3. **Learn the three habits** (explain in your own words):
   - One note per idea, named plainly (for example `winning campaigns/2026-11 niche recruiter, trigger based.md`).
   - Link notes with `[[double brackets]]` so they connect.
   - Put properties at the top of a note (`type`, `date`, `client-pattern`, `result`) so you can filter later.
4. **Create the starter structure** if it is not there (ask first):
   - `brain/README.md` (what this is and the rules above)
   - `brain/winning-campaigns/`, `brain/pricing/`, `brain/swipe-file/`, `brain/learnings/`, `brain/offers/`
5. **Add a first note together** from something real: ask for a campaign or offer that worked, and write an anonymized note: the market, the angle, the offer, the numbers, why it worked. Use the `obsidian-markdown` skill for the format.
6. **Optional, the command line.** Obsidian ships a command line tool that lets Claude read and write notes while the app is open. To check: run `obsidian help`. If it is missing, follow https://help.obsidian.md/cli to turn it on. Obsidian must be open. The `obsidian-cli` skill explains the commands. Do not install the unrelated `obsidian-cli` package from npm.
7. **Check Git is ignoring machine-specific files.** `.obsidian/workspace*.json` and `.obsidian/cache` should be ignored (they are in `.gitignore`). The notes themselves are saved with the rest of the repo.
8. **Show how Claude uses it.** Ask Claude something like "check my `brain/winning-campaigns` folder for a campaign that worked in a similar market, then suggest an angle for this client". Point out that only anonymized patterns should be in there.

## Troubleshooting

- Obsidian shows "vault not found" or opens the wrong folder: choose "Open folder as vault" again and pick `brain/`.
- `obsidian help` says command not found: it is optional, skip it, or follow the CLI page above. On Windows with WSL use `Obsidian.com`, not `Obsidian.exe`, as the `obsidian-cli` skill explains.
- Notes look strange: Obsidian uses markdown. See the `obsidian-markdown` skill.
- You want your notes on your phone: that is Obsidian Sync (paid). Skip it unless you want it.

## Other Obsidian skills in this repo (use when needed)

`obsidian-markdown` (format), `obsidian-bases` (table views of your notes), `obsidian-cli` (read and write notes), `json-canvas` (visual maps), `defuddle` (turn a web page into clean markdown), `knap` (render data into note templates). `obsidian-headless` is only for servers and Sync, skip it.
