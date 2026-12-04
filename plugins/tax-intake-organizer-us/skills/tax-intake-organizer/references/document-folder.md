# Tax Folder Setup and Document Crosscheck

An optional step after the workbook is built. Claude creates a `Tax-<year>` folder with
one subfolder per document category, puts the organizer and a short "how to use this
folder" guide at the top of it, asks the person to drop
their documents into the right subfolders, and then checks the folder against the
Document Checklist.

The folder layout, start-file names, guide text and file-name keywords live in
`structure/folders.json` and on each document in `structure/documents.json` (`folder`,
`match`). Claude does the layout, folder creation and crosscheck itself with the rules
below. The same crosscheck rules apply to every storage target; only how Claude lists
the files differs.

## Folder layout

```
Tax-2026/
  00 READ ME FIRST - How to use this folder.txt   four numbered steps, folder list
  00 START HERE - Tax Organizer 2026 (Name).xlsx  the workbook
  00 For helpers.txt                              only once a helper is added
  01 Personal & Prior Year/     ID, last year's return, IRS letters, estimated payments
  02 Income/                    W-2, 1099-INT / DIV / R / G, SSA-1099, K-1
  03 Investments/               1099-B, 1099-DA, stock plan statements
  04 Business/                  1099-NEC / K / MISC, business records, entity returns
  05 Home & Property/           1098, property tax, rentals, home sale, DMV, car loan
  06 Deductions & Health/       charity, medical, 1095-A, IRA and HSA forms
  07 Education & Childcare/     1098-T, 1098-E, 529, childcare
  08 Gifts/                     Form 709, gift records
  09 Unsorted/                  anything the person isn't sure about
```

The workbook and the guide sit in the `Tax-<year>` root, not in a subfolder, so they're
the first thing the person sees when they open the folder. Their "00 " prefix sorts them
above the numbered subfolders in a name-sorted list. (Google Drive and OneDrive show
folders before files, so there they appear just below the subfolders; point the person
to them when you share the folder link.)

Only the subfolders this household needs are created (plus Unsorted). Work out the plan
like this:

1. **Needed documents**: the checklist rows (federal plus state, merged as in
   `build-workbook.md` step 1.5) whose `needs` is `always`, or where any listed screening
   answer is `Yes`, `Not sure`, or unanswered.
2. **Subfolders**: every `folders.json` folder that holds at least one needed document
   (by the document's `folder` id), plus `unsorted`, in `folders.json` order.
3. **Start files**: the workbook name is `start_files.workbook` with `{year}` and
   `{household_name}` filled in (remove `\ / : * ? " < > |` from the name), or
   `start_files.workbook_no_name` if there's no household name. The guide is
   `start_files.guide`; its text is `guide_template.lines` joined with newlines, with
   `{year}`, `{household_name}`, `{workbook}` filled in, the "Prepared for" line dropped
   when there's no name, and `{folder_lines}` replaced by one line per subfolder:
   `  <name>: <holds>`.
4. **Folder readme**: each subfolder's `What goes here.txt` is `folder_readme_template`
   with `{year}`, `{folder_name}`, `{folder_holds}` filled in and `{document_lines}` as
   `  - <doc>` per needed document in that folder (drop the "Documents for this folder:"
   block when there are none).

Folders made by version 0.2-0.5.0 may have a `00 Organizer` subfolder; the crosscheck
ignores it, and Claude can offer to move the workbook up to the root.

## Privacy rules (always)

- **Names only by default.** Match documents by file name and folder. Do not open, read,
  download or preview any document the person uploads.
- **Content check is opt-in.** Only if a file can't be recognised from its name, offer
  to look inside. Ask first, in plain words: "I can open the unrecognised files to read
  the form number on the first page. I won't copy any numbers or names from them. OK?"
  Only a clear yes counts.
  - Reading a file means its content passes through Claude. Prefer asking the person to
    rename the file. If they still want Claude to look, read only the first page of one
    file at a time, look for a form number from the documents' `match` keywords (for
    example "1099-DIV" or "1098-T"), report only the form type, and never repeat, store
    or write down any amount, name, SSN or account number from it.
- Never ask for, store, or put in a file name a full SSN, bank or brokerage account
  number, or password. The organizer keeps last-4 SSN only.
- Don't share, move to trash, or change permissions on any file. Create folders and
  upload the organizer only. The only exceptions are sharing the `Tax-<year>` folder
  when the person asks to share with their preparer (`preparer-handoff.md`) or to add
  or remove a helper (`helpers.md`), each after the person confirms the email.
- Folder names, the organizer, and the `00` guide and summary files are the only
  things Claude writes.

## Step A: Ask where

Ask once: "Want me to set up a Tax-2026 folder for your documents? I can put it in
Google Drive, OneDrive, Dropbox, Box or iCloud Drive (on this computer), or another folder
on your computer. Which one, and which parent folder should it go in?" Then check what is
available:

| Target | Needs | If missing |
|---|---|---|
| Google Drive | Google Drive connector | Offer to install it, or offer the local option. A Drive-synced folder on the computer works as a local folder too. |
| OneDrive | Microsoft 365 connector | Offer to install it, or offer the local option. A OneDrive-synced folder on the computer works as a local folder too. |
| Dropbox, Box, iCloud Drive | The service's synced folder on this computer, with Claude running there (desktop app or Claude Code) and file access to it. No connector is used. | Not on this computer, or Claude on the web or a phone: say the folder must be synced to the computer Claude runs on (the service's desktop app), or offer another target. |
| Local folder | File access to that folder (Cowork folder access, or Claude Code's working directory) | Ask the person to grant access to the parent folder. If no file access at all, give them the folder list to create by hand, and crosscheck from a list of file names they paste. |

If the person isn't sure, recommend whatever they already use for documents. Never
install a connector or tool yourself; point them to it and continue with another option.

## Step B: Create the folders and save the organizer

Work out the plan as described under "Folder layout" above.

**Local folder** (file access to the parent folder; also a Dropbox, Box or iCloud Drive folder)

For a synced service, find its folder: Dropbox in `~/Dropbox` or
`~/Library/CloudStorage/Dropbox*`; Box in `~/Box` or `~/Library/CloudStorage/Box-Box`;
iCloud Drive in `~/Library/Mobile Documents/com~apple~CloudDocs` (Mac) or
`~/iCloudDrive` (Windows). Ask if none or several match, then ask for access to that
folder. Tell them files they add from the phone app or website sync here, and to keep
`Tax-<year>` downloaded (Dropbox "Make available offline", Box "Make available offline",
iCloud "Keep Downloaded"), or the organizer can't be updated after a check.

Create `Tax-<year>` under the parent, then each planned subfolder. Write the guide file
and save the organizer in the `Tax-<year>` root under the START HERE name, and a
`What goes here.txt` in each subfolder. Leave any folder or file that already exists
alone; never overwrite.

**Google Drive** (Google Drive connector)

1. Find the parent folder by name (search with `mimeType = 'application/vnd.google-apps.folder'`
   and `title contains '<name>'`), or use My Drive (`root`). Confirm with the person if
   there's more than one match.
2. Check whether `Tax-<year>` already exists under that parent; reuse it if so.
3. Create `Tax-<year>` and each subfolder with mime type
   `application/vnd.google-apps.folder` and the right parent id. Skip ones that exist.
4. Upload the organizer `.xlsx` into the `Tax-<year>` folder itself, named
   the START HERE workbook name (content mime type
   `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`). Keep it as
   Excel by default (`disableConversionToGoogleType: true`). If the person prefers a
   Google Sheet, upload with conversion on and tell them that conditional colors and
   some data validation may look different. Either way, tell them the Start Here and
   Screening sheet links jump to tabs only in Excel or in a converted Google Sheet, not in
   the `.xlsx` opened directly in Google Sheets (`build-workbook.md`, "Internal links").
   The Files Received links (web addresses) work in both.
5. Upload the guide into the `Tax-<year>` folder as `start_files.guide` with the
   guide text as content (`text/plain`,
   `disableConversionToGoogleType: true`, so it stays a .txt file).
6. Optionally upload each folder's "What goes here" text as a small text file.

**OneDrive** (Microsoft 365 connector)

1. Find the parent folder by name (folder search), or use the OneDrive root. Note its
   drive id and item id.
2. Create `Tax-<year>`, then each subfolder, one level per call, with conflict behavior
   `fail`; if one already exists, look it up and reuse it.
3. Upload the organizer `.xlsx` into the `Tax-<year>` folder itself, named
   the START HERE workbook name, as base64 (it is well under the 1 MB upload limit), and the
   guide as `start_files.guide` with the guide text as content. Never use `replace` on
   an existing file without asking.

Give the person a link to the new folder and tell them to open the READ ME FIRST guide
and the START HERE workbook at the top of it.

## Step C: Ask them to add documents

Tell the person, briefly:

- Which subfolders to use (the Document Checklist's "Save in folder" column says it
  for every document).
- To name files by form and sender, for example `W-2 - Employer - You.pdf`,
  `1099-INT - Bank.pdf`, `1098 - Lender.pdf`. A consolidated brokerage 1099 can be
  named `Consolidated 1099 - Broker.pdf` and counts for 1099-INT, 1099-DIV and 1099-B.
- Anything they're unsure about goes in `09 Unsorted`.
- To tell you when they're done (or partway) and you'll check.

## Step D: Crosscheck

**1. List the files** (names, folders, sizes, created dates, web links and who added
each file, only; never download or read content):

- Local folder (synced ones too): list every file under `Tax-<year>`, as paths relative
  to it. An online-only placeholder still counts as received.
- Google Drive: list each subfolder (search `parentId = '<subfolder id>'`, content
  snippets excluded) and the root. Keep each file's id (link:
  `https://drive.google.com/file/d/<id>/view`), created time, and owner display name
  and email when the listing has them (a file a helper uploads is owned by the helper).
- OneDrive: read each folder's listing. Keep each item's web URL, created time and
  `createdBy` display name and email.

Skip: files in `ignore_files` (`folders.json`), names starting with `.` or `~$`, the
START HERE workbook, the READ ME FIRST guide, `00 For helpers.txt`,
`00 For your preparer.txt` and `00 TO-DO from your preparer.xlsx` in the root, and anything inside an old
`00 Organizer` subfolder.

**2. Recognise each file by its name.** Make a compact form of a text: lower-case it and
keep only a-z, 0-9 and `&`. For each file, take the compact form of its name without the
extension, then:

- If it contains a `combined_forms` keyword (e.g. `consolidated`), the file also counts
  for every document listed for that keyword.
- Find every document `match` keyword whose compact form appears in the name. The
  **longest** such keyword wins, and the file is that document. If none matches but a
  combined keyword did, the file is the last document in that combined list.
- No match: **not recognised**.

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
  and the same size when sizes are known.
- **Dated a different year**: for documents not in the `personal` folder, the file name
  contains 4-digit years (20xx) and none of them is the tax year or the year after.
- **Not on this household's checklist**: a recognised document that isn't needed (a
  Screening answer may be wrong).

**4. Update the organizer (ask first if they've been editing it).** On the Document
Checklist, for each Received document set Have it? to `Yes` when it is blank, `No` or
`Requested` (never change any other value, so a Have it? the person set by hand stays),
and if Notes is blank write `Found <n> file(s) in Tax folder`. Never overwrite the
person's own Notes.

Then refresh the **Files Received** sheet (`build-workbook.md` section 5), matching
existing rows by link (Drive file id, OneDrive item URL, or local path), not by row:

- A file already listed: update Checklist document, File name, Folder and the link if
  the file was renamed or moved; keep the person's Notes. Fill Added by if it's blank.
- Added by (column F, `build-workbook.md` section 5): the name of who added the file,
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

For a cloud folder, download the workbook, update it, and upload it back as a new
version of the same file. Others may have the folder too (a preparer or helpers): note
the workbook's modified time when downloading, check it again just before uploading,
and if it changed, download the newer copy and redo the update on it. Never upload over
a newer version (`helpers.md`, "Working on the same organizer").

## Step E: Report

If the root has a `00 TO-DO from your preparer.xlsx` with open items, start with
those (`preparer-handoff.md`). Then lead with the count ("19 of 26 documents are in; 7 are missing"), then:

- **Missing**: each document and which subfolder it goes in.
- **In the wrong folder**: offer to move them (local: move the file; Drive/OneDrive: ask
  first, and skip any file the connector says can't be moved).
- **Possible duplicates**: list them; let the person decide. Never delete.
- **Dated a different year**: probably last year's form.
- **Not on the checklist**: the file suggests a Screening answer may be wrong (for
  example a 1099-R when they said no retirement withdrawals). Offer to update the answer
  and rebuild.
- **Not recognised**: ask them to rename the file or tell you what it is. Offer the
  opt-in content check described above.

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
too ("check our tax folder"); see `helpers.md`.
