# Tax Folder Setup and Document Crosscheck

Optional, after the workbook is built: create a `Tax-<year>` folder with a subfolder per
document category and the organizer and a guide at the top, have the person add their
documents, then check the folder against the Document Checklist.

Layout, start-file names, guide text and keywords live in
`structure/folders.json` and on each document in `structure/documents.json` (`folder`,
`match`). The same crosscheck rules apply to every storage target; only how Claude lists
the files differs.

## Folder layout

`Tax-2026/` holds:

- `00 READ ME FIRST - How to use this folder.txt`: four numbered steps, folder list
- `00 START HERE - Tax Organizer 2026 (Name).xlsx`: the workbook
- `00 For helpers.txt`: only once a helper is added
- `01 Personal & Prior Year/` to `09 Unsorted/`: the document subfolders. `folders.json`
  `holds` says what goes in each.

The workbook and the guide sit in the `Tax-<year>` root, not in a subfolder, so the person
sees them first. (Google Drive and OneDrive show folders before files, so there they
appear just below the subfolders; point the person to them when you share the folder link.)

Only the subfolders this household needs are created (plus Unsorted). Work out the plan
like this:

1. **Needed documents**: the checklist rows (federal plus state, merged as in
   `build-workbook` step 1.5) whose `needs` is `always`, or where any listed screening
   answer is `Yes`, `Not sure`, or unanswered.
2. **Subfolders**: every `folders.json` folder that holds at least one needed document
   (by the document's `folder` id), plus `unsorted`, in `folders.json` order.
3. **Start files**: the workbook name is the `workbook` entry of `start_files` with `{year}` and
   `{household_name}` filled in (remove characters that file names can't hold: slashes, colon, asterisk, question mark, quotes, angle brackets, vertical bar), or
   the `workbook_no_name` entry of `start_files` if there's no household name. The guide is
   the `guide` entry of `start_files`; its text is the `lines` of `guide_template` joined with newlines, with
   `{year}`, `{household_name}`, `{workbook}` filled in, the "Prepared for" line dropped
   when there's no name, and `{folder_lines}` replaced by one line per subfolder:
   `  <name>: <holds>`.
4. **Folder readme**: each subfolder's `What goes here.txt` is `folder_readme_template`
   with `{year}`, `{folder_name}`, `{folder_holds}` filled in and `{document_lines}` as
   `  - <doc>` per needed document in that folder (drop the "Documents for this folder:"
   block when there are none).

An old `00 Organizer` subfolder (before 0.5.1) is ignored; offer to move its workbook up.

## Privacy rules (always)

- **Names only by default.** Match documents by file name and folder. Do not open, read,
  copy or preview any document the person uploads.
- **Content check is opt-in.** Ask the person about an unclear name first (Step D.2).
  Only if they can't say, offer to look inside: "I can open the unclear files to read
  the form number on the first page. I won't copy any numbers or names from them. OK?"
  Only a clear yes counts. Then read only the first page of one file at a time, look for a
  form number from the `match` keywords and a "Corrected" mark, report only those, and
  never repeat, store or write down any amount, name, SSN or account number from it.
- Never ask for, store, or put in a file name a full SSN, bank or brokerage account
  number, or password. The organizer keeps last-4 SSN only.
- Don't share, move to trash, or change permissions on any file. Create folders and
  upload the organizer only. The only exceptions are sharing the `Tax-<year>` folder
  when the person asks to share with their preparer (`preparer-handoff`) or to add
  or remove a helper (`helpers`), each after the person confirms the email.
- Folder names, the organizer, and the `00` guide and summary files are the only
  things Claude writes.

## Step A: Ask where

Ask once: "Want me to set up a Tax-2026 folder for your documents? I can put it in
Google Drive, OneDrive, Dropbox, Box or iCloud Drive (on this computer), or another folder
on your computer. Which one, and which parent folder should it go in?" Then check what is
available:

| Target | Needs | If missing |
|---|---|---|
| Google Drive | Google Drive connector | Suggest connecting it, or offer the local option. A Drive-synced folder on the computer works as a local folder too. |
| OneDrive | Microsoft 365 connector | Suggest connecting it, or offer the local option. A OneDrive-synced folder on the computer works as a local folder too. |
| Dropbox, Box, iCloud Drive | The service's synced folder on this computer, with Claude running there (desktop app or Claude Code) and file access to it. No connector is used. | Not on this computer, or Claude on the web or a phone: say the folder must be synced to the computer Claude runs on (the service's desktop app), or offer another target. |
| Local folder | File access to that folder (Cowork folder access, or Claude Code's working directory) | Ask the person to grant access to the parent folder. If no file access at all, give them the folder list to create by hand, and crosscheck from a list of file names they paste. |

If the person isn't sure, recommend whatever they already use for documents. Never
add a connector or tool yourself; point them to it and continue with another option.

## Step B: Create the folders and save the organizer

Work out the plan as described under "Folder layout" above.

**Local folder** (file access to the parent folder; also a Dropbox, Box or iCloud Drive folder)

For a synced service, find its folder: the Dropbox, Box or iCloud Drive folder in the
person's home folder, or under the Mac's cloud storage folder in the user Library
(iCloud Drive on a Mac is under Mobile Documents). Ask if none or several match, then ask for access to that
folder. Tell them files they add from the phone app or website sync here, and to keep
`Tax-<year>` stored on the computer (Dropbox "Make available offline", Box "Make available offline",
iCloud "Keep on this device"), or the organizer can't be updated after a check.

Create `Tax-<year>` under the parent, then each planned subfolder. Write the guide file
and save the organizer in the `Tax-<year>` root under the START HERE name, and a
`What goes here.txt` in each subfolder. Leave any folder or file that already exists
alone; never overwrite.

**Google Drive or OneDrive** (Google Drive or Microsoft 365 connector)

1. Find the parent folder by name with the connector's search, limited to folders (on
   OneDrive, note the drive and item ids), or use the top of their Drive or OneDrive.
   Confirm with the person if there's more than one match.
2. Create `Tax-<year>`, then each subfolder inside it, reusing any that already exist
   (OneDrive creates one level per call; if a folder exists, look it up and reuse it).
3. Save into the `Tax-<year>` folder itself: the organizer under the START HERE name,
   and the guide (named by the `guide` entry of `start_files`) with the guide text as its content (and
   optionally each "What goes here" text). On Drive, turn Google conversion off so the
   organizer stays an Excel file and the guide stays a plain text file. On OneDrive,
   send the file content encoded as the connector asks (the organizer is well under its
   size limit). Never replace an existing file without asking.
4. Drive only: if the person prefers a Google Sheet, save the organizer with conversion
   on and tell them conditional colors and some data validation may look different.
   Either way, the Start Here and Screening sheet names jump to their tabs only in Excel
   or a converted Google Sheet, not in an Excel file opened directly in Google Sheets
   (`build-workbook`, "Internal links"); the Files Received entries work in both.

Give the person a link to the new folder and tell them to open the READ ME FIRST guide
and the START HERE workbook at the top of it.

## Step C: Ask them to add documents

Tell the person, briefly:

- Which subfolders to use (the Document Checklist's "Save in folder" column says it
  for every document).
- To name files by form and sender, for example `W-2 - Employer - You.pdf`,
  `1099-INT - Bank.pdf`, `1098 - Lender.pdf`. A consolidated brokerage 1099 can be
  named `Consolidated 1099 - Broker.pdf` and counts for 1099-INT, 1099-DIV and 1099-B.
  A corrected form adds ` - corrected`: `W-2 - Employer - You - corrected.pdf`. Keep the
  first one too.
- Anything they're unsure about goes in `09 Unsorted`.
- To tell you when they're done (or partway) and you'll check.

## Step D: Crosscheck

**1. List the files** (names, folders, sizes, created dates, web links and who added
each file, only; never copy or read content):

- Local folder (synced ones too): list every file under `Tax-<year>`, as paths relative
  to it. An online-only placeholder still counts as received.
- Google Drive: list the files inside each subfolder and the root, without
  content snippets. Keep each file's id and its web view link, created time, and owner
  display name and email when the listing has them (a file a helper uploads is owned by the helper).
- OneDrive: read each folder's listing. Keep each item's web link, created time and
  the creator's display name and email.

Skip: files in `ignore_files` (`folders.json`), names starting with a dot, Office lock files (tilde-dollar prefix), the
START HERE workbook, the READ ME FIRST guide, `00 For helpers.txt`,
`00 For your preparer.txt`, `00 Upload list for your preparer.txt` and
`00 TO-DO from your preparer.xlsx` in the root, and anything inside an old
`00 Organizer` subfolder.

**2. Recognise each file by its name.** Make a compact form of a text: lower-case it and
keep only a-z, 0-9 and `&`. For each file, take the compact form of its name without the
extension, then:

- If it contains a `combined_forms` keyword (e.g. `consolidated`), the file also counts
  for every document listed for that keyword.
- Find every document `match` keyword whose compact form appears in the name. One with a
  digit must stand alone: no letter before it, no digit after it, and a last letter must
  end a word. `W-2 - Google` is a W-2, not a W-2G; `Oak 12` isn't a K-1.
- **A form number beats words**: use the longest keyword with a digit. `W-2 - Mercy Hospital`
  is a W-2, not a medical receipt. A plain number (`1098`, `709`) beats words only after
  "Form" or alone before the first ` - `; elsewhere it may be an address.
- Otherwise a word that starts before the first ` - ` beats a plain number or a word after
  it (`Donation - Mercy Hospital` is a donation); then the longest wins.
- With a `combined_forms` keyword, ignore words: only a form number adds another document.
- No match: **not recognised**.

**Ask about unclear names** before sorting or updating anything. Never guess. `unclear_names`
in `folders.json` has the word lists; its words match whole words only. A file is unclear when:

- **What is it?** It isn't recognised (`scan001`, `IMG_2041`); or its only match is a
  `vague_words` entry and it isn't in that document's folder (`Interest.pdf` in Home &
  Property); or it matches form numbers of two different documents, neither inside the
  other (`W-2 and 1099-INT`): one form, or several scanned together?
- **Who is it from?** The name is only the form (`W-2.pdf`) and another file counts for the
  same document, or `Last year:` lists payers for it.
- **Which version?** It has a `maybe_corrected` word (`v2`, `updated`); or two files have
  the same name once copy markers and version words are removed, but different sizes. A
  `corrected` word is clear: don't ask, unless it could replace more than one file.

Ask only what the name leaves open, at most five files a round (a run like `IMG_2041` to
`IMG_2046` together). Use tap-to-select where the app has it, else a numbered list:

1. "What is `scan001.pdf`?" Offer two or three still-missing documents that fit its folder,
   then "Something else" and "Not sure".
2. "Who sent it?", and "Yours or <spouse>'s?" only on a joint return.
3. "Is it the original, a corrected version, another copy, or a separate form?" Ask this
   too when question 1's answer is a form someone sends (W-2, 1099, 1098, K-1). For
   corrected, ask which file it replaces.

Their answer beats the file name. On "Skip" or "Not sure", leave the file as its name
reads and go on. Then:

- **Offer a clearer name**, `<Form> - <Sender> - <Person>`, plus ` - corrected` for a
  corrected form. Rename only with a yes; if the storage refuses, give them the names.
- **Remember it** in that file's Files Received Notes: `[Claude: you said <document>,
  <sender>, <version>]`, or `[Claude: asked, not sure]`. On later checks use the note and
  don't ask again unless the file was renamed or the person brings it up.
- **Corrected form**: it counts, and the one it replaces stays. Add `[Claude: replaced by
  <file>]` to the older file's row. The two count as one form and are never duplicates.
- **Several forms in one file**: it counts for each, one Files Received row per document.

**3. Sort the results.**

- **Received / Missing**: a needed document is Received if at least one file counts for
  it (including through a combined keyword); otherwise Missing.
- **In the wrong folder**: a recognised file whose top-level subfolder (matched to a
  `folders.json` name, ignoring case) isn't the document's `folder`. A file counted
  through a `combined_forms` keyword is in the right place if it sits in the folder of
  any document it counts for (a consolidated 1099 is fine in Income or Investments). Files sitting in
  the root count as "top of Tax folder". Say where it should move.
- **Possible duplicates**: files with the same extension, the same compact name after
  removing copy markers at the end of the name (` (1)`, ` - Copy`, ` copy 2`, `_copy`),
  and the same size when sizes are known, or any file they said is another copy.
- **Dated a different year**: for documents not in the `personal` folder, the file name
  contains 4-digit years (20xx) and none of them is the tax year or the year after.
- **Not on this household's checklist**: a recognised document that isn't needed (a
  Screening answer may be wrong).

**4. Update the organizer (ask first if they've been editing it).** On the Document
Checklist, for each Received document set Have it? to `Yes` when it is blank, `No` or
`Requested` (never change any other value, so a Have it? the person set by hand stays),
and if Notes is blank write `Found <n> file(s) in Tax folder`. Never overwrite the
person's own Notes. Status follows Have it? by itself; never write in it.

A row whose Notes start with `Last year:` lists the payers to expect. Set Yes only when at
least that many files count for it (a corrected form and the one it replaces are one). With fewer, leave Have it? as it is and report "1 of 2
W-2s in" with the payers no file name mentions. If the person says a payer isn't coming, take
it off that note.

Then refresh the **Files Received** sheet (`build-workbook` section 5) and its "Folder last
checked" date, matching
existing rows by link (Drive file id, OneDrive item link, or local path), not by row:

- A file already listed: update Checklist document, File name, Folder and the link if
  the file was renamed or moved; keep the person's Notes. Fill Added by if it's blank.
- Added by (column F, `build-workbook` section 5): the name of who added the file,
  from the listing, using the Start Here Helpers list name when the email matches.
  Blank when the listing doesn't say. Never write an email address there.
- A new file: add a row (keep rows grouped in Document Checklist order, then `Not on
  checklist` last).
- A listed file that is no longer in the folder: don't delete the row; append
  `[Claude: not in folder as of <date>]` to Notes and remove the link.
- A file in a different folder from the checklist's suggestion: append
  `[Claude: checklist suggests <folder>]` (once).

Report how many files were added and how many disappeared, by name. The first time the
sheet gets links, tell the person: "The links in Files Received open each file for
anyone who already has access to your Tax folder. Your preparer can use them once you
share the folder with them; nobody else can."

For a cloud folder, open the workbook, update it, and upload it back as a new
version of the same file. Others may have the folder too (a preparer or helpers): note
the workbook's modified time when opening it, check it again just before uploading,
and if it changed, open the newer copy and redo the update on it. Never upload over
a newer version (`helpers`, "Working on the same organizer").

## Step E: Report

If the root has a `00 TO-DO from your preparer.xlsx` with open items, start with
those (`preparer-handoff`). Then lead with the count ("19 of 26 documents are in; 7 are missing"), then:

- **Late**, then **waiting**: each missing document with its Expected by, Next step and
  subfolder. Recalculate first, since Status depends on today's date. A date that says
  "Usually" is typical, not a deadline; say it that way.
- **In the wrong folder**: offer to move them (local: move the file; Drive/OneDrive: ask
  first, and skip any file the connector says can't be moved).
- **Possible duplicates**: list them; let the person decide. Never delete.
- **Dated a different year**: probably last year's form.
- **Not on the checklist**: the file suggests a Screening answer may be wrong (for
  example a 1099-R when they said no retirement withdrawals). Offer to update the answer
  and rebuild.
- **Corrected forms**: name each with the file it replaces, and say the preparer needs the
  corrected one. If this year's return was already filed, say to tell the preparer now.
- **Still unclear**: files they skipped or weren't sure of. Offer the opt-in content check.

**Always end with the next step.** If needed documents are still missing, end with one
line: "When the rest are in, say *share with my preparer*" (with the preparer's name if
the profile or Start Here has one). If nothing needed is missing, lead the whole report
with it instead: "Everything on your checklist is in. Say *share with my preparer* and
I'll write them a summary and help you send it." Skip this line if they already shared
in this conversation.

**Who added what.** When the folder has helpers and the listing shows who added
files, add one line after the count: "Since the last check, Jane added 3 files and you
added 2." Use names, not emails. Skip it when everyone's files are the person's own or
the listing doesn't say.

The person can re-run the check any time ("check my tax folder again"). A helper can
too ("check our tax folder"); see `helpers`.
