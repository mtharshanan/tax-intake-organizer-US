# Building the Workbook

Claude builds the organizer with the built-in `xlsx` skill (openpyxl is fine if it is
already available; never add other software). Everything the workbook contains comes from
data files, so follow this spec exactly rather than improvising:

| What | File |
|---|---|
| Screening questions | `structure/screening.json` |
| Sheets and their blocks | `structure/sheets.json` |
| Document Checklist rows | `structure/documents.json` |
| Tax folder layout (for the "Save in folder" column) | `structure/folders.json` |
| Checklist documents many states share | `structure/state-documents.json` |
| Year values, due dates, form dates, notes | `config/federal/<year>.json` |
| State questions, sheets, documents, values | `config/states/<ST>/<year>.json`, `config/states/no_income_tax/<year>.json` |
| The household | the profile (see SKILL file Step 2) |
| A rebuild of a filled-in organizer | the old workbook (see section 7) |

### Value entries

Each entry in a `values` list (federal and state files) always has `key`, `label` and
`value`. `fmt`, `status` and `source` are optional: read them with a default (for
example `v.get("fmt")`), never `v["fmt"]`, which crashes on a missing one.

- No `fmt`: write the value as it is (text stays text, a number gets no number format).
- No `status` or no `source`: leave that cell blank.

## 1. Load and merge

1. Load the federal year file. If it doesn't exist, stop and say that year isn't
   supported yet.
2. States = the profile's `state`, then each of `other_states`, without repeats. For each:
   - `config/states/<ST>/<year>.json` exists in this skill's folder, or in the state
     pack's skill folder for that state (SKILL file, "State sections"): use it.
   - Else the code is in `no_income_tax/<year>.json` `states`: treat it as a module with
     no questions, sheets, documents or values, `no_income_tax: true`, `name` from that
     list, and one note: the file's `note` with `{state_name}` filled in.
   - Else: a placeholder module. It gets one sheet, id `state_<ST>`, tab `State - <ST>`,
     title `<ST> State Information`, intro "No state module exists yet for this state and
     year. Use this sheet for notes; your preparer will ask for state-specific items.",
     with one table (id `state_notes_<ST>`, 10 rows, columns `Item` text width 30 and
     `Details` text width 60). Tell the person.
3. Screening list = federal questions, then each state's `screening`, in state order.
4. Sheet list = federal sheets, with every state's `sheets` inserted (in state order)
   just before the sheet whose id is `payments`.
5. Documents = federal documents, then each state's `documents`. If a state document has
   the same `doc` name as one already listed, don't add a row: add its `needs` ids to
   the existing row (unless that row is `always`; if the state's is `always`, the row
   becomes `always`).
   A state document written as `{"std": "<id>", "needs": [...]}` is shorthand for a
   document many states share: take every field of `documents.<id>` in
   `structure/state-documents.json`, then the state entry's own fields (its `needs`).
   Expand it before the merge above. After the merge, a document with no `due` or
   `next` takes them from `tracking.<doc name>` in the same file, if it is there.
   Then add last year's forms ("Last year's forms", section 5).
6. A sheet is **included** unless it has `applies_if` and every listed screening answer
   in the profile is exactly `"No"`. With no profile, or for a blank organizer,
   include every sheet.

## 2. Placeholders

Text anywhere (titles, intros, labels, help, notes, column names, checklist "what") can
contain `{key}`. Replace:

- `{tax_year}`; `{due_1}`..`{due_4}` = the estimated payment dates written like
  `Apr 15, 2026`; `{state_name}` = the first state's `name`.
- Every `values[].key` from the federal and state files. Format by `fmt`: `currency` →
  7,500 with a dollar sign in front (no cents), `percent` → `0.5%` (value 0.005), anything else, or no `fmt`, as
  written.
- Leave any unknown `{key}` as is (it shows up, which makes a renamed key easy to spot).

`{n}` in a repeated column name and `{c3}` / `{r3}` in row formulas are not
placeholders; see below.

## 3. Styles (use these exactly)

| Use | Style |
|---|---|
| Sheet title (A1) | Calibri 16 bold, color 1F3864; text = title + `  \|  Tax Year <year>` |
| Intro (A2) | Calibri 9 italic, color 595959, no wrap |
| Section heading | Calibri 12 bold, 1F3864 |
| Table/field header row | white Calibri 10 bold on fill 1F3864, wrap, vertically centered; row height 45 if any header is longer than 34 characters, else 30 |
| Input cell | fill FFF2CC, font blue 0000FF, thin border BFBFBF, top-aligned, wrap for text |
| Formula cell | fill E2EFDA, bold, thin border |
| Label cell | fill F2F2F2, thin border, wrap, top-aligned |
| Help / note text | Calibri 9 italic 595959 |
| Link | 0563C1 underlined |

### Internal links (one way only)

Every link to another sheet in this workbook is written like this:

1. Set the cell's value **first**, to the tab name.
2. Set its hyperlink to an openpyxl `Hyperlink` object with `ref` = the cell's
   coordinate, `location` = the quoted tab name followed by `!A1` (quoting rule below)
   and `display` = the tab name.
3. Use the link font: color 0563C1, underlined.

**Quoting rule:** always wrap the tab name in single quotes, and double any apostrophe
inside it: `'Home & Vehicles'!A1`, `'Plain'!A1`. `location` has **no** leading `#`. Write `&` as a plain `&` (openpyxl
escapes it in the file).

Never use a plain text hyperlink to the tab or a HYPERLINK() formula: Google Sheets treats
both as outside links, so clicking doesn't move to the tab. A link on a cell with no value,
or without `display`, can show Google's internal sheet id instead of a name.

**In Google Drive** the `.xlsx` opens in Google Sheets and saves to the same file, so never
convert it. These links jump in desktop Excel but not there; the tabs along the bottom
always work, in every app.

This applies to the Screening "Fill in sheet" column and the Start Here "Sheets in this
workbook" list.

Number formats: currency = a quoted dollar sign then `#,##0`, and for negatives `[Red]-`, the quoted dollar sign and `#,##0` again (two sections joined by a semicolon), percent `0.0#%` (so 4.45% and 4.95% show both decimals), date `mm/dd/yyyy`,
number `#,##0`. Hide gridlines on every sheet. Every sheet: landscape, fit to 1 page
wide, any number of pages tall.

A field or column with no `kind` is `text`. Data validation by `kind`: `yesno` → list `Yes,No`; `choice` → list of its `options`;
`date` → date after 1900-01-01 with the error "Enter a date like 04/15/2026"; `currency`
and `number` → decimal ≥ 0 with "Enter a number (no dollar sign needed)". Text and percent:
no validation.

Column widths: each block asks for widths; a column's width is the largest any block on
that sheet asked for.

## 4. Each included sheet

Start at row 1 with the title, row 2 the intro, then draw blocks from row 4 in order.
Freeze panes at A4.

- **heading**: the text in column A, heading style; next row.
- **note**: "Note: " + text in column A, help style; skip one blank row after.
- **fields**: header row `Question | Answer | (blank) | Notes / help`, or with
  `"both": true`, `Question | You | Spouse | Notes / help`. One row per field: label in A
  (label style), input cell(s) in B (and C when `both`), help text in D. Without `both`,
  merge B:C on the header and on every field row. Widths A 52, B 18, C 18, D 50.
  - A block with `widths` uses those four column widths instead.
  - `kind: "formula"`: a formula cell instead of an input. In `formula`, replace each
    `{fieldid}` with `N(<cell>)`, where `<cell>` is that field's cell in the **same
    column** (so the You and Spouse columns each check their own numbers). With `fmt`, use that number format.
  - Prefill: if the field has an `id` that is in the profile's `prefill`, write the
    value (a two-item list fills You and Spouse).
  - Skip one blank row after the block.
- **table**:
  1. Expand columns: a column with `repeat` becomes N copies, N = the profile's
     `counts[<repeat>]` (whole number 1-12), or the column's `default` if not given;
     replace `{n}` in the name with 1..N.
  2. Rows: if the table has `labels`, one row per label (the `label` column shows it, in
     label style). Otherwise `rows` blank rows, or the profile's `rows[<table id>]` if
     given; and if the table has `rows_count`, at least `counts[<rows_count>]` rows (when
     `rows[<id>]` isn't given).
  3. Header row with the column names, then the data rows: `label` columns as above,
     `rowformula` columns as formula cells (help font, wrapped), all others input cells
     with their validation.
  4. `rowformula`: in `formula`, `{cK}` = this row's cell in column K (1-based), and
     `{rK}` = column K's whole data range as an absolute range (e.g. column F, rows 6 to 13, with a dollar sign before each column letter and
     row number).
  5. If `"total": true`: a row with "Total" (bold) in column A and, under every currency
     column, `=SUM(<that column's data range>)` as a formula cell in currency format.
     Name each total cell `T_<tableid>_<column number>`.
     If `"names": true`: name each column's data range `R_<tableid>_<column number>`.
  6. Column widths: each column's `width`, default 15. Skip one blank row after.

## 5. Fixed sheets

Order of the finished workbook: **Start Here, Screening, Document Checklist, Files
Received**, then the included sheets in list order, then **`<year> Limits`**. Build Screening first and the
Limits sheet before any formula needs a `Y_` name (openpyxl doesn't care about order;
Excel only needs the names to exist).

### Screening

Title "Screening Questions". Intro: "Answer every question. 'Yes' or 'Not sure' tells you
which sheets to fill in and which documents to gather. 'How many?' set the number of
columns when this file was built; if it changes, ask for a rebuild." Header (row 4):
`# | Question | Answer | How many? | Fill in sheet | Why it matters`. One row per question:

- A: number (centered). B: question text (wrapped, bordered).
- C: answer from the profile's `answers` (input style). Name it `Q_<id>`. List
  validation `Yes,No,Not sure` on the whole column range.
- D: if the question has `count`, an input cell with `counts[<count>]` and number
  validation; otherwise label fill.
- E: if the target sheet is included, its tab name as an internal link (written exactly
  as in "Internal links", section 3); else `(<tab>: not included)` in help style, with no
  link.
- F: `count_q` and `help` joined with a space, help style.

Widths A 5, B 70, C 12, D 11, E 30, F 55. Freeze at A5.

### Document Checklist

Title "Document Checklist". Intro: "Built from your Screening answers. Mark each needed
document when you have it. If you keep scans in a Tax folder, save each one in the
folder shown under Save in folder. Status follows Have it?: pick Requested to stop a late
reminder, or N/A if a form isn't coming." Header: `Document | What it covers | Who sends it |
Needed? | Have it? | Notes | Save in folder | Files | Expected by | Status | Next step |
Source`. One row per document:

- A doc (bordered), B `what` and C `from` (help style).
- D formula cell. `needs: "always"` → `="Needed"`. Otherwise, with q1..qn the `Q_` names:
  `=IF(OR(q1="Yes",q1="Not sure",q2="Yes",...),"Needed",IF(AND(q1="No",q2="No",...),"Not needed","Answer screening"))`,
  with this row's `L="Last year"` (column L) as the first item inside the OR.
- E input, list `Yes,No,Requested,N/A`. F input (text).
- G `Tax-<year>/<folder name>` from `folders.json` (help style), blank if no folder.
- H formula cell (number format `#,##0`, centered):
  a COUNTIF over the whole of column A of the Files Received sheet (absolute: dollar
  signs before both A's), counting cells equal to this row's column A: the number of
  files listed for this document on the Files Received sheet.

- I, J: the tracker, both formula cells. The document's `due` is a `form_dates` key in the
  year file without its `due_`; its date is the named Limits cell `Y_due_<due>`. Never type
  a date into the checklist or use one that isn't in the year file.
  - I `Expected by`: blank unless D is "Needed". Then `By <date>` when the entry's status is
    `verified`, else `Usually by <date>`, or `Usually <start> to <date>` when it has a
    `start` (written like `Mar 15`). `<date>` is `TEXT(Y_due_<due>,"mmm d, yyyy")`. No
    `due`: `No set date`.
  - J `Status`, first match wins: D isn't "Needed" → D's text; E is Yes → `Received`; E is
    N/A → `Waived / not coming`; E is Requested → `Waiting`; the date is before TODAY() →
    `Late — follow up`; else `Waiting`. No `due`: never late. So Have it? is the person's
    override; never type over a Status formula.
- K `Next step` (help style): the text of the document's `next` in `next_steps`
  (`documents.json`). No `next`: the `own` text when `from` is blank or starts with "You",
  else `Request a copy from: <from>`.
- L `Source` (help style): `Last year` for a form from last year's list, else `Screening`.

Conditional formatting: J dark red C00000 with white bold text when it starts with "Late".
On A:G, red fill F8CBAD when D="Needed" and E is not "Yes" or "N/A"; green fill C6EFCE when
D="Needed" and E="Yes". On A:L, grey font A6A6A6 when D="Not needed", or D="Needed" and
E="N/A". Define `DOC_NEEDED`, `DOC_HAVE` and `DOC_STATUS` = the D, E and J data ranges.
Widths A 42, B 48, C 26, D 16, E 12, F 30, G 34, H 8, I 24, J 20, K 48, L 12. Freeze at B5.

**Last year's forms.** For each entry in the profile's `last_year_forms`, find its
checklist row by matching `form` like a file name (`document-folder` Step D.2), else by the
exact document name. Write `Last year` in Source, which makes the row Needed even when
Screening says No, and `Last year: <payer>; <payer>` in Notes when payers were given. No
matching row: add one at the end named as the person wrote it, What "On last year's list",
folder `unsorted`, `="Needed"`, no date, next step `own`. With no list, nothing changes. A
form that isn't coming this year is waived with N/A; don't delete rows.

### Files Received

Always built (the checklist's `Files` formula points at it), even with no Tax folder.
Title "Files Received". Intro: "One row per file found in your Tax folder, with a link
to open it. Updated each time Claude checks the folder. The Notes column is yours."
Header (row 4): `Checklist document | File | Folder | Date added | Notes | Added by`.
Data rows start at row 5. After a folder check, A3 (help style) says `Folder last checked:
<date>`.

- A: the matched checklist document's name, exactly as in Document Checklist column A
  (so the `Files` count finds it), or `Not on checklist` for a file that matched no
  needed document or wasn't recognised. A file that counts for several documents
  through a `combined_forms` keyword (a consolidated 1099) gets one row per document it
  counts for, each with the same link.
- B: the file name as the cell value, with the file's web view link set directly as
  the cell's hyperlink text (it points outside the workbook, so the plain form is right
  here; never a `location` link, which is for tabs). Calibri 9,
  color 0563C1, underlined.
  - Google Drive: the file's web view link from the listing (Google Sheets shows a hover
    preview for Drive file links).
  - OneDrive / SharePoint: the item's web link from the listing.
  - Local folder: the path relative to the `Tax-<year>` root (for example
    `02 Income/W-2 - Acme.pdf`). It opens in desktop Excel when the workbook sits in the
    root; Google Sheets can't open local files.
- C: the file's actual current folder, relative to `Tax-<year>` (`02 Income`, or
  `(top of Tax folder)`).
- D: the file's created date from the storage listing (date format `mm/dd/yyyy`). For
  a local folder with no created date, use the modified date and say so in the intro.
- E: input cell (text), the person's own notes. Claude writes here only to flag a
  problem, always appended after any text already there, as `[Claude: ...]`:
  `[Claude: checklist suggests 03 Investments]` when C differs from that document's
  Document Checklist folder (column G), `[Claude: possible duplicate of <file>]`, and what
  the person said about an unclear name (`document-folder` Step D.2).
- F: who added the file, when the storage listing says (Google Drive: the file's
  owner or creator display name; OneDrive: the creator's display name). If the email
  matches a row on the Start Here Helpers list, use that row's name. Blank when the
  listing doesn't say (a local folder never does). Names only, never email addresses.
  F comes after Notes so that organizers built before 0.11 keep Notes in E: when a
  folder check finds a Files Received sheet with no `Added by` header, write it in F4
  (help style) and fill F from then on.

No input fill on A-D and F (help style, bordered); E is an input cell. Widths A 42, B 50,
C 28, D 12, E 40, F 18. Freeze at A5. With no files yet, leave one help-style row: "No files
checked yet. Ask Claude to check your Tax folder."

Built and refreshed from file names, folder paths, links, created dates and the person's
answers only (see `document-folder`, Step D). Never open a document to fill any column. A link works
only for people who can open the folder; say so when the sheet is first filled in.

### `<year> Limits`

Title "Tax Year Limits & Key Numbers", intro "Reference values used in this organizer.
Your preparer applies the actual rules." Header `Item | Value | Status | Source`. A group
heading "Federal", then one row per federal value: label, value (bold, number format by
`fmt`; no `fmt` = the value as is, no number format), status (red fill if `verify`;
blank if there is no `status`), source (help style; blank if there is no `source`).
Name every numeric value cell `Y_<key>`, with or without `fmt`. Then the heading "When forms
usually arrive" and one row per `form_dates` entry, the same four columns: the value as a real
date (`mmm d, yyyy`, left-aligned) named `Y_<key>`. Then one group per state that has `values`, headed by its `name`. Then "Notes
for this year": the federal `notes` and each state's `notes` (placeholders filled), one
"• " line each. Last, "Status key: " + `_status_legend`. Widths A 58, B 22, C 11, D 70.

### Start Here (first sheet)

- A1 "`<year>` Tax Organizer" (20 bold, 1F3864). A2 "Prepared for: <household_name or
  'Your household'>" plus "   |   Preparer: <preparer>" and "   |   Portal: <preparer_portal>" if
  given (bold).
- A3 (help style), only if there are states: "States: " + each state joined with "; ":
  its name, then ` (<start_label>)` if it has one, else ` (no state income tax return)`
  if `no_income_tax`, else ` (other state)` for any state after the first.
- "How to use this workbook" heading and these lines:
  1. Answer every question on the Screening sheet (Yes / No / Not sure).
  2. Fill in the yellow cells on each sheet the Screening sheet points you to. Leave anything that doesn't apply blank.
  3. Gather the documents marked Needed on the Document Checklist, and mark them as you get them.
     (indented) Using a Tax folder? Save each document in the numbered folder shown under Save in folder, then ask Claude to "check my tax folder" to see what's received and what's still missing.
     (indented) Status on the checklist follows Have it?. Yes = received, Requested = keep waiting with no late reminder, N/A = not coming this year.
  4. Write anything you're unsure about on Questions for Preparer.
  5. When you're done, say "share with my preparer" in Claude. Claude writes a one-page summary for your preparer and helps you share the Tax folder or upload it to their secure portal.
  (indented, under 5) Someone helping you gather documents? Say "add a helper" in Claude to share the Tax folder with them.
- "Privacy": Don't type full Social Security numbers, bank account numbers, or passwords
  into this file. Give those to your preparer through a secure channel.
- "Helpers" heading, then a header row `Name | Email, access and date` (bold) and one
  row per helper from `references/helpers`: A the name; B
  `<email>  ·  Can edit since <mm/dd/yyyy>`, or `<email>  ·  Removed <mm/dd/yyyy>` for
  a removed helper (help style, grey font). Help style, bordered. With no helpers, one
  help-style row in A: "Nobody yet. Say "add a helper" in Claude to share your Tax
  folder with someone helping you gather documents." Define the name `HELPERS` on the
  A:B range of these rows (header excluded) so later updates can find it. When a helper
  is added to a built workbook, insert a row at the end of this range (replacing the
  "Nobody yet" row) and extend `HELPERS`. The preparer is never listed here.
- "Color key": three rows, a swatch in A and the meaning in B (yellow input, green
  calculated, grey label).
- "Progress" (formula cells in B): Screening questions answered
  `=COUNTA(<C range>)&" of "&ROWS(<C range>)`; Documents needed
  `=COUNTIF(DOC_NEEDED,"Needed")`; Documents received
  `=COUNTIFS(DOC_NEEDED,"Needed",DOC_HAVE,"Yes")`; Documents still missing (the
  next two added); Waiting `=COUNTIF(DOC_STATUS,"Waiting")` and Late, follow up `"Late*"`
  (both labels indented four spaces); Waived / not coming `"Waived*"`.
- "Key dates": Q1-Q4 estimated payments, filing deadline, extended deadline, as dates
  formatted `mmm d, yyyy`.
- "Sheets in this workbook": one line per sheet, in workbook order, listing the same
  sheets the Screening sheet's column E knows about, so the two never disagree:
  - Every sheet in the workbook except Start Here (Files Received included): its tab name
    as an internal link
    (written exactly as in "Internal links", section 3).
  - Then every sheet left out because all its screening answers are "No": the text
    `(<tab>: not included)` in help style, with no link, the same wording Screening
    column E uses. After them, one help-style line: "Sheets marked not included were
    left out because every screening answer for them is No. Change the answer to Yes or
    Not sure and ask for a rebuild to add them."
  - A left-out sheet that no screening question points to (HSA Ledger) isn't listed.
  - A blank organizer includes every sheet, so it has no "not included" lines.
- Last line (help style): "This organizer collects information for your preparer. It
  does not calculate your tax."
- Widths A 60, B 50.

## 6. Save, recalculate, check

Save as `<household_name> <year> Tax Organizer.xlsx` (or `Blank Tax Organizer
<year>.xlsx`). Run the `xlsx` skill's recalc step and fix anything until it reports
`total_errors: 0`. Then confirm:

- No `{...}` placeholder text is left anywhere except intentionally unknown keys.
- Every `Q_` name used in a checklist formula exists (a state document can need a state
  question; the state's questions must be on Screening).
- The Needed? column matches the answers given, and the property / business / entity
  columns match the counts.
- Tracker: every Needed row has Expected by, Status and Next step; every Not needed row has a
  blank Expected by; the Waiting, Late, Received and Waived counts on Start Here add up to
  Documents needed; every `Y_due_` name used exists. HSA Ledger is there only when `hsa`
  isn't No, and its totals are 0 while it is empty.
- Sheet links: every link on Start Here and in Screening column E is in the exact form of
  "Internal links" (section 3), and shows a tab name, not a sheet id. Then tell the person:
  "Open the workbook in Excel and click two sheet names on Start Here, for example
  Screening and Document Checklist. Each should jump to that tab. In Google Drive, open it
  as it is and use the tabs at the bottom."
- Start Here's "not included" lines are exactly the sheets Screening column E marks `(<tab>: not
  included)`.
- Files Received: every file in the Tax folder (after the Step D skips) appears once, or
  once per document for a consolidated form, with a link that opens it; each checklist
  `Files` count equals the number of Files Received rows naming that document; and
  Files Received is on Start Here's list of sheets. With no Tax folder: the sheet has
  only its header and the "No files checked yet" row, and every count is 0. Its header
  ends with `Added by` in F.
- Start Here has a Helpers section: every helper from the old workbook (after a rebuild)
  or from this conversation, or the "Nobody yet" row, and `HELPERS` covers those rows.
- After a rebuild (section 7): the number of typed cells carried over matches the old
  workbook, sheet by sheet, except for sheets reported as changed, and every Screening
  answer, count and checklist row either carried over or was reported.

## 7. Rebuilding an organizer the person already filled in

Use this when someone asks for a rebuild (new plugin version, changed counts, a state
added, an answer that should add a sheet) and has an organizer with entries in it. The
new build may add, drop or reorder questions, sheets, rows and columns, so **never map
anything by row number or position**. Match by text, as below.

1. **Keep the live file.** Build the new workbook as a working copy and pass the section 6
   checks. Then save a backup **copy** of the live file as `<name> (before rebuild).xlsx`, and
   put the new contents into the live file as section 8 says, so its name and link stay.
   Never rename the live file. In a shared folder everyone with access can see the
   backup: say so, and keep it until the person says to remove it.
2. **Screening answers.** In the old Screening sheet, find the header row by its text
   (`Question`, `Answer`, `How many?`), then read each row. Each answer cell has the
   defined name `Q_<id>`: match by that id. Only for a row without one, match by question
   text after normalizing both: fill the new question's
   placeholders as for this build, then in both texts drop dollar amounts,
   other numbers and `%`, drop punctuation, lowercase, and collapse spaces. Carry an
   answer only when it is `Yes`, `No` or `Not sure`. Never match by row number or `#`.
3. **Counts.** Carry `How many?` the same way.
4. **Update the profile, then build.** Put the carried answers and counts into the
   profile (anything the person tells you now wins), with `Preparer:` and `Portal:` from
   the old Start Here A2, then build as usual. Answers and
   counts decide which sheets are included and how many columns they get, so they must
   be in place before the sheets are drawn. Count each old table's rows into the profile's
   `rows`, so a table the person or an earlier build made longer stays that long, and put every
   checklist row whose Source is `Last year` into `last_year_forms`.
5. **Typed input cells, sheet by sheet.** A typed cell is an input-style cell (fill
   FFF2CC) with a value. Pair sheets by tab name. Carry a sheet's typed cells to the same
   addresses only when its layout is unchanged: the same column A labels top to bottom,
   and the same number of used rows and columns. A label that only got reworded and plainly
   asks for the same thing counts as the same; name it in the report. Copy values only into cells that are
   input cells in the new sheet; never overwrite a formula, label or header. A carried
   entry wins over a `prefill` value unless the person gave a new one this time.
   If a sheet's layout changed (new field, new row, another property column, a state
   section), **skip it** and tell the person which sheet and what changed (the labels
   added or removed, or rows/columns added), and how many typed cells they will need to
   re-enter, rather than guessing where they belong. Also report any old sheet that is
   no longer included and had typed cells.
6. **Document Checklist.** Match rows by the `Document` text (trimmed, case-insensitive)
   and carry `Have it?` and `Notes`. That keeps waived and requested forms, since Status
   follows Have it?. Report old documents with entries that no longer
   appear. Never carry or overwrite `Files`, `Expected by` or `Status`; they are formulas.
   **Files Received** doesn't use the layout rule: carry its rows by link (the same Drive
   file id or OneDrive item link; for a local folder, the same path), keeping the
   person's Notes. If the Tax folder is reachable, refresh it as in
   `document-folder` Step D.4 and report new and missing files.
7. **Preparer items.** Keep the `Questions from Preparer` sheet and any `Preparer:` cell
   comments as they are (see `file-contract`).
   **Helpers.** Carry every row of the Start Here Helpers list (the `HELPERS` range,
   or the rows under the "Helpers" heading) by email, removed ones included, so the
   list of who has access survives the rebuild. Files Received's `Added by` carries
   with its row.
8. **Report** to the person: answers, counts and typed cells carried (per sheet);
   sheets skipped because their layout changed, with what changed; **new questions that
   weren't in the old workbook** (ask them to answer these); old questions with no match.

## 8. Updating the live organizer

The `.xlsx` is the only live organizer. An update replaces the contents of that same
file, so its link, sharing and history stay. Never convert it to a Google Sheet or
suggest it. **Creating a file is never an update:** never save a second organizer and
delete, trash or rename the first.

1. **Find it.** The START HERE name, `.xlsx`, in the `Tax-<year>` root. If there are
   several (a converted Google Sheet, a "(1)" copy), list them with their modified times
   and ask which is live. A `(before rebuild)` copy is only a backup.
2. **Check your tools before changing anything.** Can one replace the contents of an
   existing file? Go by what the tool says it does: one that only creates files, or only
   changes a file's name or details, can't.
3. **If you can** (a local or synced folder, or a tool that replaces contents):
   - Note the file's id or path, and its version marker if the tool gives one, or else
     its modified time.
   - Change a working copy, then recalculate and compare it (part 5).
   - Write to the same id or path, passing the version marker. Without one, read the
     modified time again just before writing. If the file changed, take the newer copy
     and redo the change on it; never write over a newer version.
   - Confirm it's the same file, still `.xlsx`, with no extra copy in the folder. A
     modified time leaves a gap of a few seconds, so where the storage lists versions,
     check that nobody saved one in between. If someone did, tell the person and add
     those entries back.
4. **If you can't** (a Google Drive connector that only creates files): change nothing in
   the folder and say: "I can't update this file directly in Google Drive from here. I
   haven't changed anything or made a copy. You can mark these rows yourself, or I can
   give you an updated file to upload as a new version, which keeps your link and sharing."
   - **About 10 cells or fewer:** list them by sheet and row ("Document Checklist, Form
     W-2: set Have it? to Yes"). Say that Files Received isn't refreshed this way.
   - **More:** ask whether anyone edited the organizer since you read it (if so, start
     again from the newest copy), then give the updated file with the same name. Google
     Drive: right-click the `.xlsx` > File information > Manage versions > Upload new
     version. Don't drag it into the folder as a new file; that can make a second copy.
     OneDrive: upload it to the same folder with the same name and choose Replace.
   - Mention once that a folder synced to their computer can be updated directly.
5. **Compare before you write it or hand it over.** Saving with openpyxl clears the saved
   result of every formula, so recalculate. Save the result in the same folder as its
   input: LibreOffice rewrites relative file links when the folder differs. Against the
   file you read, nothing may be lost: formulas, defined names, dropdowns, conditional
   formatting, sheet links, Files Received links, typed answers and `Preparer:` comments.
   If you can't recalculate, ask the person to open and save it once in Excel or Google
   Sheets before sharing it. Status is right only for the
   day it was recalculated: a preview opened days later can still show an old Waiting or
   Late until the file is recalculated.

**An old converted Google Sheet.** Say: "I found two copies of your organizer: the Excel
file and a Google Sheet. I recommend keeping the Excel file as the one live copy. I won't
delete anything. I'll compare the answers in both and show you any differences first."
With their yes, compare typed cells, Have it?, Notes, Files Received, Helpers, Questions
from Preparer and comments. Carry over and list an answer only one copy has. Where both
have different answers, show both and ask; storage shows when a file changed, not a cell,
so never choose by date. Put the result in the `.xlsx` as above (if there is none, save
one with conversion off), and check who can open it. Leave the Google Sheet alone; rename
or delete it only if they ask, after they confirm their answers are in the `.xlsx`.
