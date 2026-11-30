# Tax Folder Setup and Document Crosscheck

An optional step after the workbook is built. Claude creates a `Tax-<year>` folder with
one subfolder per document category, puts the organizer and a short "how to use this
folder" guide at the top of it, asks the person to drop
their documents into the right subfolders, and then checks the folder against the
Document Checklist.

The folder layout and the file-name keywords live in `scripts/sections.py` (`FOLDERS`,
and `folder` / `match` on each `DOCUMENTS` entry). `scripts/crosscheck_folder.py` does
the layout (`plan`), local folder creation (`setup`) and the crosscheck (`check`). The
same `check` logic runs for every storage target: for cloud folders Claude passes it a
file listing instead of a local path.

## Folder layout

```
Tax-2026/
  00 READ ME FIRST - How to use this folder.txt   four numbered steps, folder list
  00 START HERE - Tax Organizer 2026 (Name).xlsx  the workbook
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

Only the subfolders this household needs are created (plus Unsorted). Run
`crosscheck_folder.py plan` to get the exact list, the documents for each, and the start
file names and guide text (`start_files`). Folders made by version 0.2-0.5.0 may have a
`00 Organizer` subfolder; the crosscheck ignores it, and Claude can offer to move the
workbook up to the root.

## Privacy rules (always)

- **Names only by default.** Match documents by file name and folder. Do not open, read,
  download or preview any document the person uploads.
- **Content check is opt-in.** Only if a file can't be recognised from its name, offer
  to look inside. Ask first, in plain words: "I can open the unrecognised files to read
  the form number on the first page. I won't copy any numbers or names from them. OK?"
  Only a clear yes counts.
  - Local folder: run `check --peek`. The script reads the first page and returns only
    which checklist document it looks like. It never returns document text.
  - Cloud folder: there is no local script to do this, so reading a file means its
    content passes through Claude. Prefer asking the person to rename the file. If they
    still want Claude to look, read one file at a time, report only the form type, and
    never repeat, store or write down any amount, name, SSN or account number from it.
- Never ask for, store, or put in a file name a full SSN, bank or brokerage account
  number, or password. The organizer keeps last-4 SSN only.
- Don't share, move to trash, or change permissions on any file. Create folders and
  upload the organizer only.
- Folder names and the organizer are the only things Claude writes.

## Step A: Ask where

Ask once: "Want me to set up a Tax-2026 folder for your documents? I can put it in
Google Drive, OneDrive, or a folder on your computer. Which one, and which parent folder
should it go in?" Then check what is available:

| Target | Needs | If missing |
|---|---|---|
| Google Drive | Google Drive connector | Offer to install it, or offer the local option. A Drive-synced folder on the computer works as a local folder too. |
| OneDrive | Microsoft 365 connector | Offer to install it, or offer the local option. A OneDrive-synced folder on the computer works as a local folder too. |
| Local folder | File access to that folder (Cowork folder access, or Claude Code's working directory) | Ask the person to grant access to the parent folder. If no file access at all, give them the folder list to create by hand, and crosscheck from a list of file names they paste. |

If the person isn't sure, recommend whatever they already use for documents. Never
install a connector or tool yourself; point them to it and continue with another option.

## Step B: Create the folders and save the organizer

Get the layout: `python3 scripts/crosscheck_folder.py plan --year <year> --profile profile.json`.
If Python isn't available, use `FOLDERS` and the `folder` field on each document in
`sections.py` directly.

**Local folder**

```
python3 scripts/crosscheck_folder.py setup --year <year> --profile profile.json \
  --parent "<parent folder>" --workbook "<organizer>.xlsx"
```

This writes the guide and a copy of the organizer (renamed to the START HERE name) into
the `Tax-<year>` root. Existing folders and files are left alone. Each subfolder gets a
"What goes here.txt" listing its documents.

**Google Drive** (Google Drive connector)

1. Find the parent folder by name (search with `mimeType = 'application/vnd.google-apps.folder'`
   and `title contains '<name>'`), or use My Drive (`root`). Confirm with the person if
   there's more than one match.
2. Check whether `Tax-<year>` already exists under that parent; reuse it if so.
3. Create `Tax-<year>` and each subfolder with mime type
   `application/vnd.google-apps.folder` and the right parent id. Skip ones that exist.
4. Upload the organizer `.xlsx` into the `Tax-<year>` folder itself, named
   `start_files.workbook` from `plan` (content mime type
   `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`). Keep it as
   Excel by default (`disableConversionToGoogleType: true`). If the person prefers a
   Google Sheet, upload with conversion on and tell them that conditional colors and
   some data validation may look different.
5. Upload the guide into the `Tax-<year>` folder as `start_files.guide` with
   `start_files.guide_text` as text content (`text/plain`,
   `disableConversionToGoogleType: true`, so it stays a .txt file).
6. Optionally upload each folder's "What goes here" text as a small text file.

**OneDrive** (Microsoft 365 connector)

1. Find the parent folder by name (folder search), or use the OneDrive root. Note its
   drive id and item id.
2. Create `Tax-<year>`, then each subfolder, one level per call, with conflict behavior
   `fail`; if one already exists, look it up and reuse it.
3. Upload the organizer `.xlsx` into the `Tax-<year>` folder itself, named
   `start_files.workbook`, as base64 (it is well under the 1 MB upload limit), and the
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

**Local folder**

```
python3 scripts/crosscheck_folder.py check --year <year> --profile profile.json \
  --folder "<parent>/Tax-<year>" --workbook "<parent>/Tax-<year>/00 START HERE - Tax Organizer <year> (<Name>).xlsx"
```

`--workbook` marks received documents "Yes" in the Have it? column (it never changes a
"Yes" back). Ask before updating the workbook if the person has been editing it.

**Google Drive / OneDrive**

1. List the files in each subfolder (Drive: search `parentId = '<subfolder id>'`, with
   content snippets excluded; OneDrive: read each folder's resource listing). Use names
   and sizes only. Do not download or read any document.
2. Write a listing JSON of relative paths, for example
   `[{"path": "02 Income/W-2 - Acme.pdf", "size": 48211}, "09 Unsorted/scan1.pdf"]`.
3. Run `check --listing listing.json`. If the organizer should be updated, download it,
   run `check` again with `--workbook` on the local copy, and upload it back as a new
   version (ask first).

**No Python:** apply the same rules by hand: a needed document is Received if any file
name contains one of its `match` keywords (longest keyword wins; ignore case, spaces,
dashes and underscores).

## Step E: Report

Lead with the count ("19 of 26 documents are in; 7 are missing"), then:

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

The person can re-run the check any time ("check my tax folder again").
