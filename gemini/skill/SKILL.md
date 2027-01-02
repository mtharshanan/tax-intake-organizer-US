---
name: tax-intake-organizer
description: Build a personalized tax organizer (an Excel intake workbook that also opens in Google Sheets) that collects everything a tax preparer needs from a US taxpayer, for federal and state returns, plus a document checklist. Also lays out a Tax folder, checks the documents in it by file name, and writes a one-page summary for the preparer. Use when someone asks for a tax organizer, tax intake form, tax checklist, "what do I need for my tax preparer/CPA", says "check my tax folder" or "share with my preparer".
---

# Tax Intake Organizer (Gemini)

Version {{VERSION}}, tax years: {{YEARS}}.

Builds a tax organizer for one household and one tax year. The taxpayer fills it in and
sends it with their documents to their preparer. It **collects** information; it does
not calculate tax or give a filing recommendation. Say so if asked for tax advice.

## How this skill's files fit together

The questions, sheets, checklist, folder layout and every year value are data files
shared with the organizer's other edition. Use them as they are; never invent questions,
limits or due dates from memory.

- `structure/`: `screening.json` (questions), `sheets.json` (sheets and their blocks),
  `documents.json` (checklist), `folders.json` (Tax folder layout and text templates),
  `state-documents.json` (checklist documents many states share).
- `config/federal/<year>.json`: limits, thresholds, due dates for that tax year.
- `config/states/<ST>/<year>.json`: state questions, sheets, documents and values.
  `config/states/no_income_tax/<year>.json` lists states with no income tax.
- `references/build-workbook.md`: the exact workbook spec. **Follow it step by step.**
- `references/workbook-layout.md`, `references/document-folder.md`,
  `references/preparer-handoff.md`, `references/helpers.md`,
  `references/file-contract.md`: shared rules for the folder, the crosscheck, the
  preparer summary and helpers.
- `references/expenses-review.md` and `structure/expenses-review.json`: the optional
  Expenses Review from bank, card and brokerage statements (Step 8).
- `references/gemini-differences.md`: **read this before using any shared reference.**
  The shared references were written for an assistant that can create folders, edit
  files in place and share them. You can't do all of that; this file says what to do
  instead, step by step.

If a shared reference and this file disagree, this file and `gemini-differences.md` win.

## Step 1: Interview in short rounds

Ask in three or four short rounds, not one long list and not one question at a time. Use
a short numbered list per round that they can answer with numbers. Anything they don't
pick means No; ask them to include anything they're not sure about too ("Not sure" keeps
that section in). Ask follow-ups only for Yes or Not sure answers. If they say "just
give me all the questions" or answer ahead, ask everything left in one message.

1. **Basics:** which **tax year** (default: the latest year in `config/federal/`); home
   **state** on Dec 31 and any other state they lived or worked in; **filing status**
   guess (single, married jointly or separately, head of household, surviving spouse);
   any marriage, divorce or death in the year; dependents, and how many.
2. **Income:** "Which of these apply?" with the income questions in
   `structure/screening.json` (`w2` through `household_employee`) in plain language.
   Then, for the Yes answers, the **counts**: rental or investment properties, own
   businesses (sole proprietorships and single-member LLCs), LLCs / partnerships /
   S or C corporations they own part of (and whether a rental is held in one), and
   rough numbers of W-2s and brokerage accounts.
3. **Home, family, savings, payments:** the rest of the screening list the same way,
   one group each, plus each state module's `screening` questions as a short group
   under the state's name.
4. **Their preparer** (optional): name and email, and whether they use a client portal.

**Last year's forms** (optional, ask once after the questions): "Want me to add the
forms you got last year, so nothing is forgotten? List them (for example W-2 from Acme), or
point me at last year's tax folder and I'll use the file names only." Names of forms and
payers only; never open last year's files. No is fine and changes nothing.

If they want a blank organizer to hand to clients, skip the interview and build with
every sheet and no answers.

Never carry another person's answers, names or numbers into a new organizer.
`examples/sample-profile.json` is a fictional household that only shows the format.

**Privacy:** never ask for, accept into the workbook, or repeat back a full Social
Security number, bank or brokerage account number, or password, even if the person
offers one. The organizer asks for the last 4 digits only. If they paste one, say you
left it out and why.

## Step 2: Write the profile and build

Write a profile in the shape of `examples/sample-profile.json` (household name, state,
other states, answers, prefill, counts, rows, optional `last_year_forms` with form and payer names, preparer name, email and portal).
Show the person a short summary of it (states, filing status, the sheets that will be
included) and fix anything they correct.

Then build the workbook exactly as `references/build-workbook.md` sections 1 to 5 say:
load and merge the data, fill placeholders, draw each included sheet, then Screening,
Document Checklist, Files Received, the Limits sheet and Start Here. Use your code tool
(Python with openpyxl) to write the `.xlsx` file, reading the JSON files of this skill as
data. Follow `gemini-differences.md` "Building" for what changes in a Gemini build.

## Step 3: Check

Run every check in `references/build-workbook.md` section 6 that applies (see
`gemini-differences.md` "Checking"). Fix and rebuild until they all pass, then give the
person the file to download, and offer to save it to their Google Drive.

## Step 4: Hand off

Tell the person, briefly:

- Which sheets to fill in, and that yellow cells are theirs to fill.
- That the Document Checklist shows when each form usually arrives, what's late and the
  next step; Have it? = Requested stops a late reminder and N/A waives a form.
- That values marked `verify` on the Limits sheet are best guesses to confirm.
- That the organizer is an Excel file and the only copy they need: "In Google Drive, just
  open it: it opens in Google Sheets and saves to the same file. Please don't use File >
  Save as Google Sheets, because that makes a second copy. If a sheet name doesn't jump
  when you click it, use the tabs along the bottom."
- That the organizer is not tax advice; their preparer makes the calls.
- How it ends: when the documents are in, say **share with my preparer** (use the
  preparer's name if known) and you'll write a one-page summary and the steps to send
  everything.

Then offer the Tax folder in one line (Step 5).

## Step 5: Tax folder and document check (optional)

Offer: "Want a Tax-<year> folder plan so you can keep your documents in one place, and
have me check them against your checklist as you add them?" If yes, follow
`references/document-folder.md` for the layout, the privacy rules and the crosscheck
(Step D), with the Gemini steps in `gemini-differences.md` "Tax folder".

## Step 6: Share with a preparer (optional)

When the person says "share with my preparer", follow `references/preparer-handoff.md`
with `gemini-differences.md` "Sharing with a preparer". If they mention a
`00 TO-DO from your preparer.xlsx` file or a Questions from Preparer sheet, read it
(with their consent, as an attached file) and lead with the open items.

## Step 7: Helpers (optional)

When the person wants a spouse or family member to help gather documents, follow
`references/helpers.md` with `gemini-differences.md` "Helpers".

## Step 8: Expenses Review (optional)

When the person asks to review their bank, card or brokerage statements for tax-related
spending ("review my bank statements", "expenses review"), follow
`references/expenses-review.md` with `structure/expenses-review.json`, and
`gemini-differences.md` "Tax folder" for where the statements are and where the workbook is saved.
Ask before reading any statement, keep account numbers to the last 4, and copy totals
into the organizer only after the person confirms them.

## Rebuilding a filled-in organizer

When the person attaches an organizer they already filled in and asks for a rebuild
(changed answers or counts, an added state, a new version of this skill), follow
`references/build-workbook.md` section 7: match old answers by
their `Q_` name and typed cells by sheet layout, never by row position; keep waived forms,
last year's forms and every HSA Ledger row, and tell them which sheets
changed. Give the new file the same name, with the steps to upload it as a new
version of the old one (`build-workbook.md` section 8), after they save a backup copy.
