---
name: tax-intake-organizer
description: Build a personalized tax organizer (intake workbook) in Excel that collects everything a tax preparer needs from a taxpayer: filing status, dependents, W-2s, 1099s, self-employment, LLCs and partnerships, rentals, home and mortgage, charity, investments, retirement and HSA, education, childcare, estimated payments, prior-year info, plus a document checklist. Can also set up a Tax-<year> folder in Google Drive, OneDrive, Dropbox, Box, iCloud Drive or a local folder, save the organizer there, and crosscheck the documents the person uploads against the checklist (received, missing, misplaced, duplicates), share everything with a tax preparer with a one-page summary, and share the folder with family helpers. Use whenever someone wants a "tax organizer," "tax intake form," "tax checklist," "what do I need for my tax preparer or CPA," a spreadsheet to gather tax documents for federal and state returns, or says "share with my preparer," "add a helper," or "open our tax folder."
---

# Tax Intake Organizer

Builds an Excel tax organizer for one household and one tax year. The taxpayer fills it
in and sends it with their documents to their preparer. It **collects** information; it
does not calculate tax or give a filing recommendation.

Claude builds the workbook itself with the built-in `xlsx` skill, following
`references/build-workbook`. The plugin ships no scripts; everything is data:

- **Structure** (questions, sheets, document checklist, folder layout) lives in
  `structure/` (`screening.json`, `sheets.json`, `documents.json`, `folders.json`, and
  `state-documents.json` for checklist documents many states share).
- **Year-specific numbers** (limits, thresholds, due dates) live in
  `config/federal/<year>.json`. Supported years: whatever files exist there.
- **State sections** are one file per state per year, in a `config/states` subfolder
  named by the state code.
  This plugin holds WA (capital gains tax only) and
  `config/states/no_income_tax/<year>.json` (no state sheet, only a note). The other
  2026 modules come in three state packs, each a separate plugin with its own skill;
  read the state's file from that skill's folder. This plugin lists the three packs as
  dependencies, so Claude Code adds them along with it; in Claude chat and Cowork a pack
  may still need adding on its own:
  - **tax-intake-organizer-us-northeast**: NY, NJ, CT, PA, MA, MD, VA, DC
  - **tax-intake-organizer-us-midwest**: MI, IN, OH, IL, WI, MN, MO, IA, KY
  - **tax-intake-organizer-us-south-and-west**: CA, OR, AZ, CO, UT, ID, GA, NC, SC, AL,
    MS, LA

  If a state's pack isn't available, tell the person that state's data isn't here and
  name the pack that covers it. If they'd rather go on now, build with a placeholder
  state sheet and offer a rebuild once the pack is available. A state in no pack also gets a placeholder
  sheet; say so. PA, MI, IN, OH, MD, MO, KY, OR and AL sheets also collect local tax.
- **Expenses Review** comes in the separate plugin tax-expenses-review-us (Tax
  Expenses Review (US), its own skill): it reads the person's bank, card and brokerage statements, with their
  permission, and copies the tax-related totals they confirm into the organizer. If the
  person asks for that and that plugin isn't available, name it; don't read statements.

## Step 1 — Interview in short rounds

**Joining an existing folder?** If the person says "open our tax folder", says they're
helping someone with their taxes, or pastes a link to a `Tax-<year>` folder that already
has an organizer, skip the interview and follow `references/helpers` ("Open our tax
folder"). The organizer in the folder is the profile.

Ask in three or four short rounds, not one long list and not one question at a time. Use
the app's tap-to-select choices where it has them (multi-select for "which of these
apply?"; split a long group into several questions if the app limits options per
question); otherwise a short numbered list they can answer with numbers. Anything they
don't pick means No; ask them to include anything they're not sure about too ("Not sure"
keeps that section in). Ask follow-ups only for Yes or Not sure answers. If they say
"just give me all the questions" or answer ahead, ask everything left in one message.

1. **Basics:** which **tax year** (default: the most recent year with a config file);
   home **state** on Dec 31 and any other state they lived or worked in; **filing
   status** guess (single, married jointly or separately, head of household, surviving
   spouse); any marriage, divorce or death in the year; dependents, and how many.
2. **Income:** "Which of these apply?" with the income questions in
   `structure/screening.json` (`w2` through `household_employee`) in plain language.
   Then, for the Yes answers, the **counts** that size the workbook:
   - rental or investment properties (one column each on the Rental sheet);
   - businesses on their own return (sole proprietorships and single-member LLCs)
     (one column each on Self-Employment);
   - LLCs, partnerships, or S or C corporations they own all or part of, and whether a
     rental is held in one (one row each on Business Entities);
   - rough numbers of W-2s and brokerage accounts (blank rows).
3. **Home, family, savings, payments:** the rest of the screening list the same way,
   one group each, plus each state module's `screening` questions (ids like
   `ca_renter`) as a short group under the state's name.
4. **Your preparer** (optional): "Do you work with a tax preparer or CPA? Their name and
   email help me tailor the handoff at the end." A name goes on the Start Here sheet; the
   email is kept in the profile only, for the share step. Also ask: "Do they use a client
   portal? (TaxDome, SmartVault, ShareFile, Canopy, their tax software's portal, or
   other; a link if you have one.)" "No preparer" or "not yet" is fine; skip it.

If they just want a blank organizer to hand to clients, skip the interview and build
with every sheet included and no answers.

Never carry another person's answers, names, or numbers into a new organizer. The
`examples/sample-profile.json` household is fictional and only shows the format.

## Step 2 — Write the profile and build

Write a profile JSON (same shape as `examples/sample-profile.json`):

- `household_name`, optional `preparer` (name), `preparer_email`, `preparer_portal`
  (portal name) and `preparer_portal_link`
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

Then build the workbook by following `references/build-workbook` step by step:
load and merge the data, fill placeholders, draw each included sheet, then the
Screening, Document Checklist, Limits and Start Here sheets. Sheets whose screening
questions are all "No" are left out; Start Here and the Screening sheet both list them
as "not included". Don't add any other software; the built-in `xlsx` skill has what's needed.

Two rules that have caused real bugs:

- **Sheet links:** set the cell value to the tab name first, then give the cell an
  openpyxl `Hyperlink` object whose `ref` is the cell's own coordinate, whose `location`
  is the quoted tab name followed by `!A1`, and whose `display` is the tab name: the name
  always in single quotes (apostrophes doubled) and no leading hash. This jumps to
  the tab in Excel and in a converted Google Sheet (an `.xlsx` opened directly in Google
  Sheets doesn't follow any tab link; tell Sheets users to use File > Save as Google
  Sheets). Never a plain text link to the tab (Google
  Sheets shows the name but the click goes nowhere) or a `HYPERLINK()` formula.
- **File links** on Files Received point outside the workbook: setting the file's
  web view link directly as the hyperlink is right there.
- **Optional value fields:** in the year files, every value has `key`, `label` and
  `value`, but `fmt`, `status` and `source` may be missing. No `fmt` = write the value
  as is; no `status` or `source` = leave the cell blank. Never index them directly.

**Rebuilding an organizer the person already filled in** (new plugin version, changed
counts, an added state): follow `references/build-workbook` section 7. Match old
answers and counts to questions by question text, never by row position; carry typed
cells only into sheets whose layout is unchanged, and tell the person which sheets
changed and what was added; carry the checklist's "Have it?" and "Notes" by document
name; and list any new questions for them to answer.

**Privacy:** never put full SSNs, bank account numbers, or passwords in the workbook,
even if the person offers them. The organizer asks for the last 4 digits only.

## Step 3 — Verify

Recalculate with the `xlsx` skill until `total_errors: 0`, then run every check in
`references/build-workbook` section 6 (it lists them all, including the sheet-link
form, Files Received counts, Limits values without `fmt` and rebuild carry-over).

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

If they have rentals, a business, charity, childcare or education costs, add one
line: "Have bank or card statements? An Expenses Review can find the tax-related
spending in them."

Then offer the folder setup in one line (Step 5). Once there's a folder, mention once
that they can say "add a helper" if someone else helps gather documents.

## Step 5 — Offer a Tax folder and crosscheck documents (optional)

Offer: "Want me to set up a Tax-<year> folder in Google Drive, OneDrive, Dropbox, Box,
iCloud Drive, or a folder on your computer, save this organizer there, and check your documents as you add them?"
If yes, follow `references/document-folder`. In short:

1. Ask which storage and which parent folder. Use the Google Drive connector, the
   Microsoft 365 connector, or local file access (also for a Dropbox, Box or iCloud
   Drive folder synced to this computer; needs Claude on the computer). If the needed connector or access
   isn't there, say so, suggest connecting it, and offer another target. Never add tools
   or connectors yourself.
2. Work out the layout from `structure/folders.json` and create `Tax-<year>` with only
   the subfolders this household needs. Put the organizer in the `Tax-<year>` root as
   "00 START HERE - Tax Organizer <year> (<Name>).xlsx" next to "00 READ ME FIRST - How
   to use this folder.txt" (the guide text template is in `folders.json`).
3. Ask them to add documents to the subfolders shown in the checklist's "Save in folder"
   column, named by form and sender, unsure ones in `09 Unsorted`.
4. When they say so, list the folder's file names and crosscheck them against the
   needed documents (federal plus state) with the rules in
   `references/document-folder` Step D. Report Received / Missing, files in the wrong
   folder, duplicates, wrong-year files, and unrecognised files, and tick off the
   checklist in the organizer. Files in a `10 Bank Statements` subfolder are for the
   Expenses Review: count them there, not as unrecognised. Then refresh the **Files Received** sheet: one row per
   file with a link to it (the Drive or OneDrive web view link, or a relative path for a local folder), its folder and created
   date. Keep the person's notes and hand-set Have it? values, add new files, and mark
   vanished files in Notes instead of deleting rows. Tell the person the links only open
   for people who have access to the folder.

**Privacy:** match by file and folder names only. Never open, copy, or read an
uploaded document unless the person explicitly agrees after you ask, and then report
only the form type. Files Received holds names, folder paths, links and created dates
only, never anything read from a document. Never copy numbers, names, SSNs or account numbers out of a
document. Don't delete, share, or change permissions on any file; ask before moving one.

## Step 6 — Share with a preparer (optional)

When the person says "share with my preparer" (or asks how to send everything), follow
`references/preparer-handoff`: refresh the folder check, write
`00 For your preparer.txt` (show it first), and help them share the folder or, for a
portal, upload it from an upload list that later lists only new files.
Any preparer can use it; no plugin is needed on their side.

If the folder has a `00 TO-DO from your preparer.xlsx` or the organizer has a
`Questions from Preparer` sheet, the person's preparer left them a list. Read it when
they check their folder and lead with the open items. Keep that sheet and any
`Preparer:` comments when rebuilding the organizer (`build-workbook` section 7).

## Step 7 — Helpers (optional)

When the person says "add a helper" (or wants a spouse or family member to help gather
documents), follow `references/helpers`: confirm each email by reading it back,
share the `Tax-<year>` folder with edit access, write `00 For helpers.txt`, draft an
invite email for the person to send (never send it), and add the helper to the Helpers
list on Start Here. There is no limit on the number of helpers. "Remove a helper" takes
that person's access away and marks them removed on the list. Only the folder's owner
adds or removes helpers; a helper can do everything else, including folder checks and
"share with my preparer". Before writing to the organizer in a shared folder, follow
"Working on the same organizer" in `helpers` so nobody's changes are overwritten.

## Updating for a new tax year

See `docs/annual-update` in the plugin's GitHub repository. A plain inflation update
only touches `config/federal/<year>.json`.

## Reference files

- `references/build-workbook`: building, checking and rebuilding the workbook.
- `references/workbook-layout`: what each sheet collects and how formulas link.
- `references/document-folder`: Tax folder setup, storage, privacy, crosscheck.
- `references/helpers`: helpers, the invite email, joining a folder, shared editing.
- `references/preparer-handoff`: sharing with a preparer, portal uploads, the summary,
  and the preparer's To-Do list and questions.
- `references/file-contract`: files shared with the optional tax-preparer-assistant
  plugin (identical copy in both repositories).
