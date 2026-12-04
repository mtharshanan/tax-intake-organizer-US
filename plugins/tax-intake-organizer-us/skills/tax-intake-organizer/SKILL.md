---
name: tax-intake-organizer
description: Build a personalized tax organizer (intake workbook) in Excel that collects everything a tax preparer needs from a taxpayer: filing status, dependents, W-2s, 1099s, self-employment, LLCs and partnerships, rentals, home and mortgage, charity, investments, retirement and HSA, education, childcare, estimated payments, prior-year info, plus a document checklist. Can also set up a Tax-<year> folder in Google Drive, OneDrive, Dropbox, Box, iCloud Drive or a local folder, save the organizer there, and crosscheck the documents the person uploads against the checklist (received, missing, misplaced, duplicates), share everything with a tax preparer with a one-page summary, and share the folder with family helpers. Use whenever someone wants a "tax organizer," "tax intake form," "tax checklist," "what do I need for my tax preparer/CPA," a spreadsheet to gather tax documents for federal and state returns, or says "share with my preparer," "add a helper," or "open our tax folder."
---

# Tax Intake Organizer

Builds an Excel tax organizer for one household and one tax year. The taxpayer fills it
in and sends it with their documents to their preparer. It **collects** information; it
does not calculate tax or give a filing recommendation.

Claude builds the workbook itself with the built-in `xlsx` skill, following
`references/build-workbook.md`. The plugin ships no scripts; everything is data:

- **Structure** (questions, sheets, document checklist, folder layout) lives in
  `structure/` (`screening.json`, `sheets.json`, `documents.json`, `folders.json`, and
  `state-documents.json` for checklist documents many states share).
- **Year-specific numbers** (limits, thresholds, due dates) live in
  `config/federal/<year>.json`. Supported years: whatever files exist there.
- **State sections** live in `config/states/<ST>/<year>.json`. If the state has no module for that year, the builder
  adds a placeholder state sheet; say so. California (`CA`), New York (`NY`), New Jersey
  (`NJ`), Connecticut (`CT`), Arizona (`AZ`), Colorado (`CO`), Georgia
  (`GA`), Illinois (`IL`), North Carolina (`NC`), Pennsylvania (`PA`), Michigan (`MI`),
  Massachusetts (`MA`), Indiana (`IN`), Virginia (`VA`), Ohio (`OH`), Maryland (`MD`),
  Minnesota (`MN`), Wisconsin (`WI`), Missouri (`MO`), Utah (`UT`), Kentucky (`KY`),
  Idaho (`ID`), Mississippi (`MS`), Iowa (`IA`), Oregon (`OR`), South Carolina (`SC`),
  Alabama (`AL`), Louisiana (`LA`), the District of Columbia (`DC`) and Washington
  (`WA`, capital gains tax) are available for 2026. PA, MI, IN, OH, MD, MO, KY, OR and AL sheets also collect
  local tax (PA local earned income tax and Philadelphia Wage Tax, Michigan city tax,
  Indiana county tax, Ohio city and school district tax, Maryland county tax, Kansas City
  and St. Louis earnings tax, Kentucky city and county occupational license tax, Portland
  Metro and Multnomah County taxes, Alabama city occupational tax). States with no income tax are listed in
  `config/states/no_income_tax/<year>.json`: they get no state sheet, only a note.

## Step 1 — Interview briefly

**Joining an existing folder?** If the person says "open our tax folder", says they're
helping someone with their taxes, or pastes a link to a `Tax-<year>` folder that already
has an organizer, skip the interview and follow `references/helpers.md` ("Open our tax
folder"). The organizer in the folder is the profile.

Ask these together in one message, not one at a time:

1. Which **tax year**? (Default to the most recent year that has a config file.) Which
   **state** did they live in, and did they live or work in any other state?
2. **Filing status** guess (single, married jointly/separately, head of household,
   surviving spouse) and any marriage, divorce, or death in the year.
3. Run through the **screening list** in `structure/screening.json` in plain
   language, grouped: household, income, home and deductions, savings, family,
   payments. A quick "which of these apply to you?" list is fine. If the state has a
   module (California does), add its screening questions (`screening` in
   `config/states/<ST>/<year>.json`, ids like `ca_renter`) as a short "California"
   group. "Not sure" is a
   valid answer and keeps that section in.
4. **Counts** that size the workbook. Always ask these when the matching answer is Yes:
   - How many rental or investment properties? (one column each on the Rental sheet)
   - How many businesses do they report on their own return, i.e. sole proprietorships
     and single-member LLCs? (one column each on Self-Employment)
   - How many LLCs, partnerships, or S/C corporations do they own all or part of, and is
     any rental property held in one? (one row each on Business Entities)
   - Rough numbers of W-2s, dependents and brokerage accounts (blank rows).
5. **Your preparer** (optional): "Do you work with a tax preparer or CPA? Their name and
   email help me tailor the handoff at the end." A name goes on the Start Here sheet; the
   email is kept in the profile only, for the share step. "No preparer" or "not yet" is
   fine; skip it.

If they just want a blank organizer to hand to clients, skip the interview and build
with every sheet included and no answers.

Never carry another person's answers, names, or numbers into a new organizer. The
`examples/sample-profile.json` household is fictional and only shows the format.

## Step 2 — Write the profile and build

Write a profile JSON (same shape as `examples/sample-profile.json`):

- `household_name`, optional `preparer` (name) and `preparer_email`
- `state`: two-letter code of the home state on Dec 31 (its module's screening ids go in
  `answers` too)
- `other_states`: list of other states they lived in or earned income from this year
  (e.g. `["CA"]` for someone who moved from California to Texas). Each gets its own
  sheet, questions and documents.
- `answers`: screening id → `"Yes"`, `"No"`, or `"Not sure"`. Leave out unknowns.
- `prefill`: field id → value, or `[you, spouse]` for two-column fields
  (`first_name`, `last_name`, `filing_status`, `resident_state`)
- `counts`: `rental_properties`, `businesses`, `business_entities` (1-12). These set the
  number of property/business columns and entity rows, and show on the Screening sheet.
- `rows`: table id → number of blank rows (e.g. `{"w2": 3, "deps": 2}`)

Then build the workbook by following `references/build-workbook.md` step by step:
load and merge the data, fill placeholders, draw each included sheet, then the
Screening, Document Checklist, Limits and Start Here sheets. Sheets whose screening
questions are all "No" are left out; Start Here and the Screening sheet both list them
as "not included". Don't install anything; the built-in `xlsx` skill has what's needed.

Two rules that have caused real bugs:

- **Sheet links:** set the cell value to the tab name first, then
  `cell.hyperlink = Hyperlink(ref=cell.coordinate, location="'<tab>'!A1", display=<tab>)`,
  with the name always in single quotes (apostrophes doubled) and no `#`. This jumps to
  the tab in Excel and in a converted Google Sheet (an `.xlsx` opened directly in Google
  Sheets doesn't follow any tab link; tell Sheets users to use File > Save as Google
  Sheets). Never the plain string `"#'<tab>'!A1"` (Google
  Sheets shows the name but the click goes nowhere) or a `HYPERLINK()` formula.
- **File links** on Files Received are web addresses: the plain string
  `cell.hyperlink = "<URL>"` is right there.
- **Optional value fields:** in the year files, every value has `key`, `label` and
  `value`, but `fmt`, `status` and `source` may be missing. No `fmt` = write the value
  as is; no `status` or `source` = leave the cell blank. Never index them directly.

**Rebuilding an organizer the person already filled in** (new plugin version, changed
counts, an added state): follow `references/build-workbook.md` section 7. Match old
answers and counts to questions by question text, never by row position; carry typed
cells only into sheets whose layout is unchanged, and tell the person which sheets
changed and what was added; carry the checklist's "Have it?" and "Notes" by document
name; and list any new questions for them to answer.

**Privacy:** never put full SSNs, bank account numbers, or passwords in the workbook,
even if the person offers them. The organizer asks for the last 4 digits only.

## Step 3 — Verify

Recalculate with the `xlsx` skill and confirm `total_errors: 0`, then run the checks at
the end of `references/build-workbook.md` (no leftover placeholders, Needed? matches the
answers, column counts match, every sheet link is in the `location` form and the person
is asked to click two of them in Google Sheets, Files Received lists every folder file
once with a working link and the checklist's Files counts match, the Limits sheet built even where `fmt`, `status` or `source` is missing, and
after a rebuild the carried-over typed cells match the old workbook except for sheets
reported as changed).

## Step 4 — Hand off

Tell the person:

- Which sheets to fill in and that yellow cells are theirs to fill.
- That values marked `verify` on the Limits sheet are best guesses to confirm.
- If they use Google Sheets: the sheet links work after File > Save as Google Sheets;
  the tabs at the bottom always work.
- That the organizer is not tax advice; their preparer makes the calls.
- How it ends: "When your documents are in, say **share with my preparer**" (use the
  preparer's name if known: "share with Pat"). I'll write a one-page summary for them
  and help you send everything.

Then offer the folder setup in one line (Step 5). Once there's a folder, mention once
that they can say "add a helper" if someone else helps gather documents.

## Step 5 — Offer a Tax folder and crosscheck documents (optional)

Offer: "Want me to set up a Tax-<year> folder in Google Drive, OneDrive, Dropbox, Box,
iCloud Drive, or a folder on your computer, save this organizer there, and check your documents as you add them?"
If yes, follow `references/document-folder.md`. In short:

1. Ask which storage and which parent folder. Use the Google Drive connector, the
   Microsoft 365 connector, or local file access (also for a Dropbox, Box or iCloud
   Drive folder synced to this computer; needs Claude on the computer). If the needed connector or access
   isn't there, say so, suggest connecting it, and offer another target. Never install
   anything.
2. Work out the layout from `structure/folders.json` and create `Tax-<year>` with only
   the subfolders this household needs. Put the organizer in the `Tax-<year>` root as
   "00 START HERE - Tax Organizer <year> (<Name>).xlsx" next to "00 READ ME FIRST - How
   to use this folder.txt" (the guide text template is in `folders.json`).
3. Ask them to add documents to the subfolders shown in the checklist's "Save in folder"
   column, named by form and sender, unsure ones in `09 Unsorted`.
4. When they say so, list the folder's file names and crosscheck them against the
   needed documents (federal plus state) with the rules in
   `references/document-folder.md` Step D. Report Received / Missing, files in the wrong
   folder, duplicates, wrong-year files, and unrecognised files, and tick off the
   checklist in the organizer. Then refresh the **Files Received** sheet: one row per
   file with a link to it (Drive `https://drive.google.com/file/d/<id>/view`, the
   OneDrive web URL, or a relative path for a local folder), its folder and created
   date. Keep the person's notes and hand-set Have it? values, add new files, and mark
   vanished files in Notes instead of deleting rows. Tell the person the links only open
   for people who have access to the folder.

**Privacy:** match by file and folder names only. Never open, download, or read an
uploaded document unless the person explicitly agrees after you ask, and then report
only the form type. Files Received holds names, folder paths, links and created dates
only, never anything read from a document. Never copy numbers, names, SSNs or account numbers out of a
document. Don't delete, share, or change permissions on any file; ask before moving one.

## Step 6 — Share with a preparer (optional)

When the person says "share with my preparer" (or asks how to send everything), follow
`references/preparer-handoff.md`: refresh the folder check, write
`00 For your preparer.txt` (show it first), and help them share the folder or upload it.
Any preparer can use it; no plugin is needed on their side.

If the folder has a `00 TO-DO from your preparer.xlsx` or the organizer has a
`Questions from Preparer` sheet, the person's preparer left them a list. Read it when
they check their folder and lead with the open items. Keep that sheet and any
`Preparer:` comments when rebuilding the organizer (`build-workbook.md` section 7).

## Step 7 — Helpers (optional)

When the person says "add a helper" (or wants a spouse or family member to help gather
documents), follow `references/helpers.md`: confirm each email by reading it back,
share the `Tax-<year>` folder with edit access, write `00 For helpers.txt`, draft an
invite email for the person to send (never send it), and add the helper to the Helpers
list on Start Here. There is no limit on the number of helpers. "Remove a helper" takes
that person's access away and marks them removed on the list. Only the folder's owner
adds or removes helpers; a helper can do everything else, including folder checks and
"share with my preparer". Before writing to the organizer in a shared folder, follow
"Working on the same organizer" in `helpers.md` so nobody's changes are overwritten.

## Updating for a new tax year

See `docs/annual-update.md` in the plugin's GitHub repository. In short: copy the latest
`config/federal/<year>.json` to the new year, update every value from the IRS release
(the inflation-adjustment Rev. Proc. and the retirement-limits notice), update due dates,
and review `structure/` for new or expired provisions. A plain inflation update only
touches the year file.

## Reference files

- `references/build-workbook.md` — how to build the workbook from the data files: merge
  rules, styles, internal links, every block type, the fixed sheets, the final checks,
  and rebuilding a filled-in organizer.
- `references/workbook-layout.md` — what each sheet collects and how the formulas link.
- `references/document-folder.md` — Tax folder setup, storage targets, privacy rules,
  and the document crosscheck.
- `references/helpers.md` — adding and removing helpers, the invite email, joining an
  existing folder, and working on the same organizer at once.
- `references/preparer-handoff.md` — sharing with a preparer, the For your preparer
  summary, and reading the preparer's To-Do list and questions.
- `references/file-contract.md` — the files shared with the optional
  tax-preparer-assistant plugin (identical copy in both repositories).
