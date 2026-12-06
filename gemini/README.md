# Tax Intake Organizer for Gemini

The same tax organizer as the Claude plugin, packaged as a skill for the Gemini app.
It interviews the person, builds the organizer workbook (`.xlsx`, which converts to a
Google Sheet), lays out a Tax folder, checks the documents in it by file name, and writes
the one-page summary for the preparer.

This folder is separate from the Claude plugin. Nothing here is read by the Claude plugin
directory, which only reads `plugins/tax-intake-organizer-us/`.

## What's in this folder, and what's shared

| Where | What |
|---|---|
| `gemini/skill/SKILL.md` | Gemini's instructions: interview, build, check, hand off |
| `gemini/skill/references/gemini-differences.md` | What Gemini does instead of the steps it can't do (create folders, update files in place, share) |
| `plugins/tax-intake-organizer-us/skills/tax-intake-organizer/structure/`, `config/`, `examples/`, `references/` | Shared with the Claude plugin: questions, sheets, checklist, folder layout, federal and state year values, the workbook spec and the folder, preparer and helper rules |

The shared files are copied into the Gemini package when it's built, so a yearly update
or a new state is made once, in the plugin folder, and covers both. In the copies,
"Claude" becomes "Gemini" in text the skill writes into files (Start Here, the READ ME
guide, Files Received notes).

## Build the package

```
python3 dev/build_editions.py gemini
```

This writes `dist/tax-intake-organizer-gemini-<version>.zip` (the version is the Claude
plugin's). Its main folder, `tax-intake-organizer/`, holds `SKILL.md`. `dist/` isn't
committed. `python3 dev/build_editions.py gemini --check` runs the checks only;
`dev/run_tests.py` runs it too.

## Add it to Gemini

1. On the web, open gemini.google.com > Customize > Skills (also in the Gemini Mac and
   phone apps).
2. Create > Upload, and choose the `.zip`.
3. In a chat, ask for a tax organizer, or @mention the skill.

To update it, delete the old skill and upload the new `.zip`.

## Share it

Gemini shares a skill from its Skills page on the web: Share, then Viewer access for
people who'll only use it. Gemini keeps the shared copy in Google Drive. GitHub stays the
source: rebuild the `.zip` from here for each release rather than editing the shared copy.

## What's different from the Claude plugin

Gemini can't create folders, update a file that's already in Drive, or share files and
folders, so for those it gives the person short steps. It reads the Tax folder's file
names through the person's Google Drive access in Gemini when it has it; otherwise the
person pastes the file names or a screenshot. To update the organizer after a folder
check, the person attaches it and Gemini returns an updated copy to upload as a new
version.

The organizer itself is the same: the same sheets, checklist, formulas, Limits values
and privacy rules (file names only for the crosscheck, last 4 digits of an SSN at most,
never account numbers or passwords).
