# Working in Gemini: what changes from the shared references

The shared references (`build-workbook.md`, `document-folder.md`,
`preparer-handoff.md`, `helpers.md`, `file-contract.md`) were first written for an
assistant that can create folders, update files in place and share them through
connectors. In this package the assistant's name in text written into files already
reads "Gemini". Where an instruction in a shared reference still names another
assistant, a "connector", a "plugin", "Cowork" or a "synced folder on this computer",
read it as "you" and use the Gemini steps below instead.

What you can do here: talk with the person, read the files of this skill, run code to
write files (`.xlsx`, `.txt`), give files to download or save to Google Drive, read files
the person attaches, and, when the person's Gemini has access to their Google Drive, find
files by name in it. What you can't do: create or move folders, update a file that is
already in their Drive or computer, share anything, send email, or reach a preparer's
portal. For those, give short, exact steps and let the person do them.

Never write the name of this skill, a link to it, or any other promotion into a file you
make for the person (organizer, READ ME, For your preparer, For helpers, upload list).

## Building

- "The built-in `xlsx` skill" means your code tool. Write the workbook with Python and
  openpyxl, reading this skill's JSON files as data. Never type questions, limits or due
  dates from memory; if a file can't be read, stop and say so.
- If your code tool can't write an `.xlsx` with openpyxl, tell the person and stop. Don't
  hand over a reduced workbook without the checklist formulas, names and validation.
- Everything in `build-workbook.md` sections 1 to 5 applies as written: sheet order,
  styles, defined names (`Q_`, `Y_`, `T_`, `DOC_NEEDED`, `DOC_HAVE`, `HELPERS`), data
  validation, conditional formatting, and the sheet-link form
  `Hyperlink(ref=..., location="'<tab>'!A1", display=<tab>)`.
- Build an `.xlsx`, not a native Google Sheet. The person converts it with File > Save as
  Google Sheets if they want; the sheet links work after that.
- File name as in section 6, or, when it will go in a Tax folder, the
  `start_files.workbook` name from `structure/folders.json`.

## Checking

There is no recalculation step here, so check the file you wrote by reopening it with
openpyxl:

- No `{...}` placeholder left except unknown keys.
- Every name used in a formula (`Q_...`, `Y_...`, `T_...`, `DOC_NEEDED`, `DOC_HAVE`) is a
  defined name in the workbook, and every sheet a formula names exists.
- Every formula starts with `=` and has balanced parentheses and quotes.
- The section 6 checks on sheet links, "not included" lines, counts, Limits values,
  Files Received and Helpers.

The formulas calculate when the person opens the file in Excel or Google Sheets. Ask them
to tell you if any cell shows an error such as `#NAME?`.

## Tax folder

Use `document-folder.md` for the layout plan (which subfolders this household needs),
the start-file names, the guide text and the crosscheck rules. Then:

1. **Make the start files.** Give the organizer under its `start_files.workbook` name and
   `00 READ ME FIRST - How to use this folder.txt` (from `guide_template`) as downloads.
   Offer to save them to their Google Drive. Skip the per-folder `What goes here.txt`
   files unless they ask: the checklist's "Save in folder" column says the same.
2. **Give the folder steps** for their storage, with the exact subfolder names, in order:
   - Google Drive: drive.google.com > New > New folder > `Tax-<year>`. Open it, and make
     each subfolder the same way. Upload the two start files into `Tax-<year>` itself.
   - OneDrive, Dropbox, Box, iCloud Drive or a folder on their computer: the same, with
     that service's "New folder" and "Upload".
   Ask them to tell you when it's done.
3. **Documents:** as Step C says, they save each document in the subfolder shown in the
   checklist, named by form and sender, unsure ones in `09 Unsorted`.

### Folder check ("check my tax folder")

1. **Get the file list (names only).**
   - Google Drive, when you have access to it: find the `Tax-<year>` folder and list the
     files in it and in each subfolder, with each file's name, folder, created date, web
     link and owner name. Use names and those details only; never open a document.
     If the list looks incomplete (a subfolder seems empty that shouldn't be, or the
     tool can't list a folder), say so and use the next way.
   - Otherwise, or for any other storage: ask the person to paste the file names, folder
     by folder, or attach a screenshot of each folder. From a screenshot, read only the
     file names and folder names.
2. **Crosscheck** with `document-folder.md` Step D, parts 2 and 3, exactly.
3. **Report** with Step E. You can't move, rename or delete files; give the steps
   instead ("Move `W-2 - Acme.pdf` from 09 Unsorted to 02 Income").
4. **Update the organizer, if they want.** Ask them to attach their current organizer:
   the `.xlsx`, or, for a Google Sheet, File > Download > Microsoft Excel. Apply Step D
   part 4 to that copy (Have it?, Notes, Files Received, `[Gemini: ...]` notes; links
   only when you have the file's Drive link, otherwise the file name without a link)
   and give back the updated `.xlsx` with the same name. Then give the replace steps:
   - Organizer kept as `.xlsx` in Google Drive: right-click it > File information >
     Manage versions > Upload new version. This keeps the same link and sharing.
   - Organizer converted to a Google Sheet: a Google Sheet can't take a new version.
     Offer instead the short list of checklist rows to mark "Yes" by hand, or a new file
     for them to Save as Google Sheets again (the old one's link will change).
   - Elsewhere: replace the old file with the new one.
   Before they replace it, ask whether anyone else (a helper) edited the organizer since
   they downloaded it; if so, start again from the newest copy so nobody's entries are
   lost.

## Sharing with a preparer

Follow `preparer-handoff.md` with these changes:

- Step 1: run the folder check above first, or skip it if they'd rather not.
- Step 3: write `00 For your preparer.txt` from `for_preparer_template`, show the whole
  text, then give it as a download (or save to their Drive) for them to put in the
  `Tax-<year>` root.
- Step 4: give the sharing steps for their storage; you share nothing yourself.
  Google Drive: right-click `Tax-<year>` > Share > enter the preparer's email >
  Editor > Send. Other services: as in `preparer-handoff.md` and `helpers.md` step 4.
- Portal: write `00 Upload list for your preparer.txt` and the steps as "Uploading to a
  portal" says; the person uploads.
- Step 5: show the note to the preparer for them to copy into their own email. Never
  send it.
- `00 TO-DO from your preparer.xlsx`: read it only when the person attaches it or asks
  you to find it in their Drive, and lead with its open items.

## Helpers

Follow `helpers.md` with these changes:

- Steps 3 and 4: confirm each email by reading it back, exactly as written there, then
  give the share steps for the folder (edit access); you share nothing yourself.
- Step 5: write `00 For helpers.txt` from `for_helpers_template` and give it as a
  download for the `Tax-<year>` root.
- Step 6: show the invite email for the person to copy. Use the invite text in
  `helpers.md`; for its "If you use ..." paragraph, use this one instead, and never the
  optional install line there:
  `If you use Gemini, I can share this tax organizer skill with you. Add it, then say "open our tax folder" and attach the organizer from the folder. It picks up our organizer as it is and can check what's still missing.`
  To share the skill itself, the person uses Gemini's Skills page on the web (share,
  then Viewer). Mention this only if they want the helper to use Gemini too.
- Step 7: update the Helpers list on Start Here in a new copy of the organizer (as in
  "Update the organizer" above).
- "Remove a helper": give the steps from `helpers.md` and update the list the same way.
- "Open our tax folder": the helper attaches the organizer (or you find it by name in
  their Drive). It is the profile; don't run the interview. Then report as a folder
  check.

## Privacy, in Gemini

All the shared privacy rules apply: names only for the crosscheck, never open a
document unless the person agrees after you ask and then report only the form type,
last 4 digits of an SSN at most, never account numbers or passwords in any file. If
the person attaches a tax document by mistake when you only needed its name, don't
copy anything from it into a file; say you used the file name only.
