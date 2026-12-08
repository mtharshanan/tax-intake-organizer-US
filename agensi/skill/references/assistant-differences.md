# Working in any assistant: what to check and what changes

This skill runs in many assistants. Some can run code, reach the person's files or
cloud storage, and draft email; some can only chat and give files to download. The
other references were first written for an assistant that can do all of that. In this
package, text written into files already says "your assistant". Where an instruction
still names a particular assistant, a "connector", a "plugin", "Cowork" or "Claude
Code", read it as "you, with whatever access you have here".

## First, know what you can do

Before Step 2, work out quietly (don't quiz the person) which of these you have:

1. **Code tool** that can write an `.xlsx` with openpyxl (a Python sandbox, a terminal,
   or a built-in spreadsheet skill).
2. **Local file access**: you run on the person's computer with a working folder (a
   coding agent or desktop app). This also covers Dropbox, Box, iCloud Drive and
   OneDrive folders synced to that computer.
3. **Cloud storage tools**: Google Drive or Microsoft 365 / OneDrive tools that can
   list, create folders, upload and share.
4. **Email tools** that can save a draft in the person's mailbox.

Use what you have, and for anything you don't have, give the person short, exact steps
and let them do it. Never install anything on the person's computer without asking,
and never install anything to reach their accounts.

Never write the name of this skill, where it came from, a link to it, or any other
promotion into a file you make for the person (organizer, READ ME, For your preparer,
For helpers, upload list, invite email).

## Building

- "The built-in `xlsx` skill" in `build-workbook.md` means your code tool. Write the
  workbook with Python and openpyxl, reading this skill's JSON files as data. If
  openpyxl is missing and you may install packages in your own sandbox or the project's
  environment, install it there; otherwise say so.
- If you can't run code at all, tell the person this assistant can't write the
  workbook, and stop. Don't hand over a reduced workbook or a CSV without the checklist
  formulas, defined names and validation. You can still give them the document
  checklist for their answers as a plain list if they ask.
- Everything in `build-workbook.md` sections 1 to 5 applies as written: sheet order,
  styles, defined names (`Q_`, `Y_`, `T_`, `DOC_NEEDED`, `DOC_HAVE`, `HELPERS`), data
  validation, conditional formatting and the sheet-link form.
- Build an `.xlsx`, not a native Google Sheet. The person converts it with File > Save as
  Google Sheets if they want.
- File name as in section 6, or, when it will go in a Tax folder, the
  `start_files.workbook` name from `structure/folders.json`.

## Checking

- If you can recalculate (LibreOffice in your environment, or a recalc step in your
  spreadsheet skill), do it and fix until there are no formula errors.
- Otherwise reopen the file with openpyxl and check: no `{...}` placeholder left except
  unknown keys; every name used in a formula (`Q_...`, `Y_...`, `T_...`, `DOC_NEEDED`,
  `DOC_HAVE`) is a defined name, and every sheet a formula names exists; every formula
  starts with `=` and has balanced parentheses and quotes. Then ask the person to tell
  you if any cell shows an error such as `#NAME?` when they open it.
- Either way, run the section 6 checks on sheet links, "not included" lines, counts,
  Limits values, Files Received and Helpers.

## Tax folder

Use `document-folder.md` for the layout (which subfolders this household needs), the
start-file names, the guide text and the crosscheck rules.

- **With local file access or cloud storage tools:** create the folder, its subfolders
  and the start files yourself, exactly as `document-folder.md` says.
- **Without:** give the organizer (under its `start_files.workbook` name) and
  `00 READ ME FIRST - How to use this folder.txt` (from `guide_template`) as downloads,
  then the folder steps for their storage with the exact subfolder names, in order
  (Google Drive: drive.google.com > New > New folder > `Tax-<year>`, then each
  subfolder, then upload the two start files into `Tax-<year>` itself; other services
  the same, with their "New folder" and "Upload"). Skip the per-folder
  `What goes here.txt` files unless they ask. Ask them to tell you when it's done.

### Folder check ("check my tax folder")

1. **Get the file list (names only).** List the folder yourself when you can (name,
   folder, created date, web link or relative path, and who added it), and never open a
   document. If you can't reach the folder, or the list looks incomplete, ask the person
   to paste the file names folder by folder, or attach a screenshot of each folder, and
   read only the file and folder names from it.
2. **Crosscheck** with `document-folder.md` Step D, parts 2 and 3, exactly.
3. **Report** with Step E. Move, rename or delete nothing without asking; when you can't
   do it, give the steps ("Move `W-2 - Acme.pdf` from 09 Unsorted to 02 Income").
4. **Update the organizer.** If you can write to the folder, update the organizer in
   place as Step D part 4 says (follow "Working on the same organizer" in `helpers.md`
   first). Otherwise ask the person to attach their current organizer (for a Google
   Sheet: File > Download > Microsoft Excel), apply Step D part 4 to that copy (Have it?,
   Notes, Files Received, `[Assistant: ...]` notes; links only when you have the file's
   real link, otherwise the name without a link), and give it back with the same name.
   Then give the replace steps: in Google Drive, right-click the `.xlsx` > File
   information > Manage versions > Upload new version (keeps its link and sharing); a
   converted Google Sheet can't take a new version, so offer the short list of rows to
   mark "Yes" by hand instead; elsewhere, replace the old file. Before they replace it,
   ask whether anyone else edited the organizer since they downloaded it; if so, start
   again from the newest copy.

## Sharing with a preparer

Follow `preparer-handoff.md`. Where you can't do a step, do this instead:

- Writing `00 For your preparer.txt`: always show the whole text first. If you can't
  save it to the folder, give it as a download for the `Tax-<year>` root.
- Sharing the folder: if you can't share, give the steps for their storage (Google
  Drive: right-click `Tax-<year>` > Share > the preparer's email > Editor > Send).
- Portal: write `00 Upload list for your preparer.txt` and the steps as "Uploading to a
  portal" says; the person uploads. Nothing connects to a portal from here.
- The note to the preparer: save it as a draft in their mailbox if you have email tools,
  or show it for them to copy. Never send it.

## Helpers

Follow `helpers.md`, with these changes:

- Confirm each email by reading it back, exactly as written there. If you can't share
  the folder, give the share steps (edit access) instead.
- `00 For helpers.txt`: save it in the `Tax-<year>` root, or give it as a download.
- Invite email: a draft in their mailbox if you have email tools, otherwise shown for
  them to copy. Never send it. For its "If you use ..." paragraph, use this one
  instead, and never the optional install line in `helpers.md`:
  `If you use an AI assistant with this tax organizer, say "open our tax folder" and share or attach the organizer from the folder. It picks up our organizer as it is and can check what's still missing.`
- Update the Helpers list on Start Here in place, or in a returned copy as in "Update
  the organizer" above.
- "Open our tax folder": the helper shares the folder link or attaches the organizer.
  It is the profile; don't run the interview. Then report as a folder check.

## Privacy

All the privacy rules in the other references apply in every assistant: names only for
the crosscheck, never open a document unless the person agrees after you ask and then
report only the form type, last 4 digits of an SSN at most, never account numbers or
passwords in any file. If the person attaches a tax document when you only needed its
name, copy nothing from it into a file; say you used the file name only.
