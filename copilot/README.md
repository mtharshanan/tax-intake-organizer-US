# Tax Intake Organizer for Microsoft Copilot

The same tax organizer as the Claude plugin, packaged as a skill for Microsoft 365
Copilot. It interviews the person, builds the organizer workbook (`.xlsx`, for Excel),
lays out a Tax folder (OneDrive recommended), checks the documents in it by file name, and
writes the one-page summary for the preparer.

**Status:** tested 2026-12-07 in Copilot Cowork on a personal Microsoft 365 Premium
account: the skill installed, Copilot used it on its own, and it built the full organizer
(Start Here, Screening, Document Checklist, Files Received, Limits and the California
sheet) with working formulas. Copilot Chat on a work account without a Copilot licence
(Basic) accepts the upload but never loads the skill. v0.23.0 (forms tracker and HSA
Ledger) passes the package checks but hasn't been tested in Copilot yet.

This folder is separate from the Claude plugin. Nothing here is read by the Claude plugin
directory, which only reads `plugins/tax-intake-organizer-us/`.

## What's in this folder, and what's shared

| Where | What |
|---|---|
| `copilot/skill/SKILL.md` | Copilot's instructions: interview, build, check, hand off |
| `copilot/skill/references/copilot-differences.md` | What Copilot does instead of the steps it doesn't do here (create folders, update files in place, share, send email) |
| `plugins/tax-intake-organizer-us/skills/tax-intake-organizer/structure/`, `config/`, `examples/`, `references/` | Shared with the Claude plugin and the Gemini edition: questions, sheets, checklist, folder layout, federal and state year values, the workbook spec and the folder, preparer and helper rules |

The shared files are copied into the Copilot package when it's built, so a yearly update
or a new state is made once, in the plugin folder, and covers every edition. In the
copies, "Claude" becomes "Copilot" in text the skill writes into files (Start Here, the
READ ME guide, Files Received notes).

## Build the package

```
python3 dev/build_editions.py copilot
```

This writes `dist/tax-intake-organizer-copilot-<version>.zip` (the version is the Claude
plugin's). `SKILL.md` is at the root of the zip, with no main folder above it, as Copilot
requires. `LICENSE` is packaged as `LICENSE.txt` because Copilot only takes listed file
types. The state files are merged into one `config/states-<year>.json` per year, keyed by
state code, with the paths in the copied text changed to match: a personal skill may have
at most 20 files besides `SKILL.md`, and no path may be more than 3 levels deep. The
package is 19 files (18 besides `SKILL.md`). `dist/` isn't committed. `python3 dev/build_editions.py copilot --check` runs the
checks only (front matter, file types, file count, folder depth, size); `dev/run_tests.py`
runs them too.

## Add it to Copilot

Skills need a **Microsoft Copilot (Premium)** plan (a work or school Microsoft 365
Copilot licence, or a personal plan that includes Copilot Premium features). Copilot Chat
(Basic) doesn't have them.

1. Download `tax-intake-organizer-copilot-<version>.zip` from the
   [Releases](https://github.com/mtharshanan/tax-intake-organizer-US/releases) page.
2. Open Microsoft Copilot (copilot.cloud.microsoft, or the Microsoft 365 Copilot app).
3. Right-click **Agents** (or select it) > **More agents**.
4. Open the drop-down next to **Add** and choose **Upload skill**.
5. Choose the `.zip`, check the name and description, and save.
6. In a chat, ask for a tax organizer, or pick the skill. Leave **Let Copilot use this
   skill automatically** on so it starts when you ask.

**Personal Microsoft 365 Premium (Copilot Cowork):** open Copilot, choose **Cowork**,
start a new task, attach the `.zip` and ask "Install this skill". Copilot checks it and
saves it to the skills folder in your OneDrive; it shows under Cowork > **Customize**.
A personal skill can have at most 20 files besides `SKILL.md`, which this package meets.
Files Cowork makes are also copied to OneDrive (Documents > Cowork > Tasks).

To update it, remove the old skill in **Agents & Skills** and upload the new `.zip`.

## Share it

Copilot has no share link for a personal skill. People download the `.zip` from the
GitHub release and upload it themselves. A firm's IT admin can deploy the skill to
everyone at once from the Microsoft 365 admin center, where agents, skills and plugins
are managed.
GitHub stays the source: rebuild the `.zip` from here for each release.

## What's different from the Claude plugin

In this skill Copilot doesn't create folders, update a file that's already in OneDrive,
share files and folders, or send email; for those it gives the person short steps. It
reads the Tax folder's file names when it can search the person's OneDrive or SharePoint
files; otherwise the person pastes the file names or a screenshot. To update the
organizer after a folder check, the person attaches it and Copilot returns an updated copy
to upload over the old one (OneDrive keeps the old one in Version history).

The organizer itself is the same: the same sheets, checklist, formulas, Limits values
and privacy rules (file names only for the crosscheck, last 4 digits of an SSN at most,
never account numbers or passwords).
