# File Contract v1

`tax-intake-organizer-us` and `tax-intake-organizer-ca` (the client's plugins, for US
and Canadian returns) and `tax-preparer-assistant` (the preparer's plugin) are
**independent**. None needs the others. They work together only through files in
the client's `Tax-<year>` folder, described here. All three repositories keep an
identical copy of this file. A change to anything below bumps the contract version in
all of them. "The organizer" below means either client plugin.

Contract version: **1** (tax year 2026 onward).

## 1. Client folder

`Tax-<year>/` holds:

- `00 READ ME FIRST - How to use this folder.txt`: written by the organizer
- `00 START HERE - Tax Organizer <year> (<Name>).xlsx`: the organizer workbook
- `00 TO-DO from your preparer.xlsx`: written by the preparer plugin
- `00 For your preparer.txt`: written by the organizer's share step
- `00 For helpers.txt`: written by the organizer's add-a-helper step
- `00 Upload list for your preparer.txt`: written by the share step, portal only
- `01 Personal & Prior Year/` ... `09 Unsorted/`: document subfolders

- Subfolder names and the documents that belong in each come from the organizer's
  `structure/folders.json` and `structure/documents.json`. The preparer plugin reads
  them by the leading two-digit number, so a renamed folder still matches if its number
  is kept.
- A folder made by organizer 0.2 to 0.5 may have a `00 Organizer/` subfolder holding
  the workbook. Readers look there too.
- A client without the organizer plugin may have only a workbook (from the preparer)
  and loose files. Readers treat that as a folder with no subfolders.
- **Folder made by the preparer** (addition within contract version 1, preparer plugin
  0.3). For clients who email their documents, the preparer plugin may create the
  `Tax-<year>` folder itself, in the preparer's storage, and share it with the client.
  It uses the subfolder names above, creates only the subfolders that receive a file,
  writes none of the `00` files except `00 TO-DO from your preparer.xlsx`, and may
  have no organizer workbook. If the client later sets up the organizer on that folder,
  the organizer reuses the existing folder and subfolders and adds its own files, as it
  does for any existing `Tax-<year>` folder.
- **Helpers** (addition within contract version 1, organizer 0.11). The client may
  share the folder with family members who help gather documents. The organizer then
  writes `00 For helpers.txt` in the root: a short guide for them, with no names,
  emails, amounts or identifiers. It is not a tax document; readers skip it, as they
  skip the other `00` files. Files in the subfolders may have been added by a helper
  rather than the client.
- **Portal uploads** (addition within contract version 1, organizer 0.18). When the
  preparer uses a client portal, the client uploads files there themselves; nothing
  connects to the portal. The organizer writes `00 Upload list for your preparer.txt`:
  the files to upload, grouped by subfolder name without its number (`Income`,
  `Investments` ...), and an `Uploaded earlier:` part with each confirmed upload's date
  and files, so later uploads hold only new files. File names only, no amounts or
  identifiers. Uploaded files usually arrive without their subfolders, so readers
  identify them by name; readers skip this file as a document.
- **Files the preparer plugin saves** are named `<Form> - <Payer> - <Person>.<ext>`
  (any unknown part dropped), the same pattern the organizer suggests to clients. A
  corrected or amended slip saved next to the original adds ` - corrected`
  (` - corrected 2` ...); the original is never replaced or deleted. Two different
  files that would share a name add ` - 2`. These names never contain dates, amounts,
  SSNs, SINs or account numbers, so the organizer's copy-marker and wrong-year checks
  don't misfire. Canadian slips (T4, T5, T3, T2202 ...) are not on the US organizer's
  checklist; its folder check lists them as not on the checklist, which is expected.
- **Canadian organizer** (addition within contract version 1, `tax-intake-organizer-ca`
  0.1). Same root files and subfolder names, except that there is no `08 Gifts`
  folder; Canadian slips go in the folders the preparer plugin's email intake already
  uses (T4 and T4A slips in `02 Income`, T5, T3 and T5008 in `03 Investments`, rent
  receipts and rentals in `05 Home & Property`, RRSP, FHSA and donation receipts in
  `06 Deductions & Health`, T2202 and childcare in `07 Education & Childcare`).
- **One live workbook** (addition within contract version 1, 2027-01). Each workbook in
  this contract is an `.xlsx` file and the only live copy. It is edited in place and
  updated by replacing the contents of the same file, so its link, sharing and history
  stay. It is never converted to a Google Sheet, and never replaced by a new file with the
  original deleted. If a tool can't replace the contents, the person uploads the new
  version themselves. A converted copy is not live; no one deletes it without the person's
  clear yes. A `(before rebuild)` copy of the organizer is a backup; readers skip it.

## 2. Organizer workbook (read by the preparer plugin)

The preparer plugin reads these **by defined name**, never by cell address, so the
organizer can move cells freely:

| Name | Meaning |
|---|---|
| `Q_<id>` | Screening answer: `Yes`, `No`, `Not sure` or blank. Ids are in the organizer's `structure/screening.json` (US: `Q_w2`, `Q_crypto`, `Q_foreign`; Canada: `Q_employment`, `Q_rrsp`, `Q_foreign`). State and province ids carry a prefix (`Q_ca_renter`, `Q_on_rent`). |
| `T_<table>_<col#>` | Total of a currency column in a table that has a total row. |
| `Y_<key>` | A year value from the Limits sheet. |

Sheets read by **name**: `Taxpayer Info`, `Screening`, `Document Checklist`,
`Payments & Prior Year`, `Questions for Preparer`, and any table sheet listed in the
organizer's workbook layout reference. Both organizers use these five names. The
Canadian organizer's dates are written `yyyy-mm-dd`, and its Limits sheet holds CRA
values (`Y_rrsp_limit`, `Y_tfsa_limit` ...) instead of IRS ones.

The `Document Checklist` sheet has a header row (row 4 in organizer 0.9) with, in
order: Document, What it covers, Who sends it, Needed?, Have it?, Notes, Save in folder.
Organizer 0.10 adds an eighth column, `Files` (a formula: how many files the folder check
found for that document). Readers that look columns up by header text need no change.
US organizer 0.23 adds `Expected by` (text), `Status` (`Not needed`, `Waiting`, `Received`,
`Late — follow up`, `Waived / not coming`, or `Answer screening`), `Next step` and `Source`
(`Screening` or `Last year`) after it. This is an addition within contract version 1:
`Have it?` still holds the client's own answer (`N/A` = waived), and Status is a formula that
depends on today's date, so recalculate before reading it. Read these four columns only
when present: older US organizers and the Canadian organizer don't have them.
Readers find the header row and each column by header text, not position. `Needed?` is
a formula: read the saved value (`Needed`, `Not needed`, `Answer screening`); if it is
empty, recalculate first. `Save in folder` gives each document's subfolder, including
state documents.

**Writing to the organizer.** The preparer plugin may add or replace exactly one sheet,
`Questions from Preparer`, and may add cell comments that start with `Preparer:`. It
never changes a client's answer or any other sheet. The organizer leaves that sheet and
those comments alone when it rebuilds or updates the workbook, and copies them over if
it rebuilds the file.

From organizer 0.10 there is also a `Files Received` sheet (header row 4): `Checklist
document`, `File` (the file name, linked to the file's Drive or OneDrive web URL),
`Folder`, `Date added`, `Notes`, and from organizer 0.11 `Added by` (the name of who
added the file, when the storage shows it; never an email). Written only by the
organizer's folder check; the
preparer plugin may read it and never writes to it. This is an addition within contract
version 1.

From US organizer 0.23 an `HSA Ledger` sheet may be present (when `Q_hsa` isn't `No`): the
client's medical receipts and what the HSA has reimbursed. US only; the Canadian organizer
has none. Readers may ignore it.

`Questions from Preparer` columns: `#`, `Sheet`, `Item`, `Question`, `Why it matters`,
`What to send`, `Your answer` (yellow, client fills), `Status` (Open / Answered / Done).

## 3. `00 TO-DO from your preparer.xlsx`

Written and updated only by the preparer plugin. One sheet, `To-Do`:

| Column | Notes |
|---|---|
| `#` | 1, 2, 3 ... |
| `What we need` | Plain words, no jargon, no amounts or SSNs |
| `Why` | One line |
| `Where to put it` | A subfolder name, or "Answer on the Questions from Preparer sheet" |
| `Due` | Date |
| `Status` | `Open`, `Sent`, `Done` (client may set `Sent`) |

Cell `B1` holds the line `Open items: <n>` and the workbook defines the name
`TODO_open_count` on the number. The organizer reads that name when the client opens
their folder and says "Your preparer has <n> open items."

## 4. `00 For your preparer.txt` (written by the organizer's share step)

Plain text, under 60 lines, readable by a preparer **without** either plugin:

Lines, in order:

1. `FOR YOUR PREPARER: <Name>, tax year <year>`
2. `Contract: 1`
3. `Organizer: 00 START HERE - Tax Organizer <year> (<Name>).xlsx`
4. `Folder last checked: <date>`
5. A blank line, then `Received: <n> of <m> needed documents`
6. `Still missing:`, then one `  - <document>` line each. US organizer 0.23 adds the date and
   status after the name, as in `  - Form W-2 (By Feb 1, 2027; late)`, leaves waived
   documents out of the counts, and drops this part when nothing is missing
7. `Client questions for you: <n> (see the Questions for Preparer sheet)`

The file holds only the client's own summary. It never names or links either plugin.

## 5. Privacy rules both plugins keep

- Last 4 digits of an SSN, or last 3 digits of a SIN, at most. No bank or brokerage
  account numbers or passwords in any file in this contract.
- No amounts, SSNs or account numbers in a file name or in an email.
- Neither plugin opens a client's uploaded documents without that client's consent.
