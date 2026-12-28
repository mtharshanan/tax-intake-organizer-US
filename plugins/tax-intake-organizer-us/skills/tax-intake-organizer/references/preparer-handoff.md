# Sharing with a preparer, and the preparer's To-Do list

Optional. Works with any preparer. A preparer who uses the
`tax-preparer-assistant` plugin gets a few extras (a To-Do file and questions in the
organizer), but nothing here needs it. The files involved are defined in
`references/file-contract`; follow it exactly.

## "Share with my preparer"

1. **Run a fresh folder check first** (`document-folder` Step D) so the summary is
   current. If there's no Tax folder yet, offer to make one (Step 5 in SKILL file), or skip
   to step 4 and share just the organizer.
2. **Ask who and how**, in one message: the preparer's name and email (skip what the
   profile or the Start Here sheet already has; just confirm it), and how they want the
   files (shared folder, their secure portal, or a zip file). A portal named in the
   profile, on Start Here (`Portal:`) or in an existing upload list answers "how".
3. **Write `00 For your preparer.txt`** in the `Tax-<year>` root using the template in
   `structure/folders.json` (`for_preparer_template`). Fill in the household name, year,
   contract version, organizer file name, today's date, received and needed counts (waived
   documents left out of both), the
   missing documents with their Expected by and whether each is late or waiting (as in
   `(By Feb 1, 2027; late)`), and how many questions are on Questions for Preparer.
   - Show the person the whole text before saving. Don't add plugin names, links or
     any other promotion to it.
   - No amounts, SSNs or account numbers. Document names only.
   - With more than 30 missing documents, list them by subfolder on one line each
     (`  05 Home & Property: Form 1098, Property tax bills`) to stay under 60 lines.
   - Replace the file if it exists (it's a summary, not the person's own work).
4. **Share**, depending on the answer to step 2:
   - **Google Drive, shared folder**: with the person's go-ahead, share the `Tax-<year>`
     folder with the preparer's email as **editor**, so they can leave a To-Do list. If
     the person prefers, use **commenter**: the preparer can still read everything but
     will send their To-Do list by email instead. If the share fails, give the person the
     two-click steps to share it themselves.
   - **OneDrive, shared folder**: give the steps (right-click `Tax-<year>` > Share >
     enter the preparer's email > "Can edit" > Send). Don't change permissions through a
     connector unless the connector has a share tool and the person says yes.
   - **Dropbox, Box or iCloud Drive, shared folder**: give that service's steps (as in
     `helpers` step 4) with the preparer's email and edit access, and ask them to say
     when it's done. Nothing is shared from here.
   - **Portal**: follow "Uploading to a portal" below.
   - **Zip**: on a computer, right-click `Tax-<year>` > Compress (Mac) or Send to >
     Compressed folder (Windows). Remind them not to email a zip of tax documents
     unless the preparer says email is their secure channel.
   - The Files Received links won't open from a zip or portal upload; the preparer uses
     the files themselves.
   - With a shared folder, the Files Received links open each file for the preparer.
     They don't work for anyone the folder isn't shared with.
5. **Offer a short note to the preparer** (shown, never sent automatically): who they
   are, the folder link or "uploaded <n> files to your portal", and "see 00 For your preparer.txt
   at the top of the folder". No document details in the email.
6. **Helpers** (`helpers`) can run this step too. A helper who isn't the folder's
   owner may not be able to share it; if the share fails, give the steps for the owner
   to do it, and still write the summary and the note. Helpers are never shared with
   here, and the preparer is never added to the Helpers list.
7. Remember the preparer's name and email for this conversation only; don't write them
   anywhere except the For your preparer file and the note.

## Uploading to a portal

For a preparer with a client portal. Nothing connects to the portal from here: Claude
prepares the list and the steps, and the person uploads.

1. **Tidy names first.** Uploads usually lose their folders, so from the fresh folder
   check flag: unrecognised names (`scan001.pdf`), the same name in two folders, and
   names with an amount, SSN or account number. Offer new names in the
   `<Form> - <Sender> - <Person>` pattern (`document-folder` Step C). With a yes,
   rename local files; for a cloud folder, give the names to change. Never rename
   without a yes.
2. **Write `00 Upload list for your preparer.txt`** in the `Tax-<year>` root, show it,
   then save (replace the old one but keep its "Uploaded earlier" lines):
   - `UPLOAD LIST FOR YOUR PREPARER: <Name>, tax year <year>`, then `Portal: <portal>
     <link if given>` and `Made: <date>`.
   - `To upload (<n> files, new since <last date>)`, or `all files` the first time. Under it,
     `Summary and organizer` with `00 For your preparer.txt` and the organizer file name, then
     each subfolder name (`Income` ...) with its file names, indented.
   - `Uploaded earlier:` with one `<date>: <n> files` line per upload and its files as
     `Income/W-2 - Acme - Alex.pdf`, indented.
   Group by subfolder name without its number, in folder order. List one copy of a
   possible duplicate. Leave out files already under "Uploaded earlier" (same folder and
   name), but always list the summary and organizer: they change. File names only, never
   amounts or numbers.
3. **Steps** (short; skip the portal lines that don't apply):
   - Any portal: open the preparer's link or invite email, sign in, go to Documents
     (or Files, or their open request), choose Upload, add the files on the list.
   - TaxDome: Documents > Upload (or the TaxDome app's Documents); if the preparer sent
     a request or organizer there, upload into it.
   - SmartVault: open the folder or document request the preparer shared > Upload.
   - ShareFile: open the preparer's request link, or sign in > shared folder > Upload.
   - Canopy: client portal > Files > Upload, or answer the file request.
   - Tax-software portal (Drake, Intuit Link, Onvio and similar): sign in from the
     preparer's invite and use its upload or document request page.
4. **Record it.** When the person says the upload is done, move the "To upload" lines
   under "Uploaded earlier" with today's date and save. Not confirmed: leave it; the
   next share lists those files again.
5. **Next time**, "share with my preparer" lists only files not uploaded yet. Nothing
   new: say "Nothing new since <date>; upload just the updated summary and organizer."

## Preparer's To-Do and questions

When the person opens or checks their Tax folder ("check my tax folder", "what's
left?"), look for these in the `Tax-<year>` root and the organizer:

- **`00 TO-DO from your preparer.xlsx`**: read the defined name `TODO_open_count` (or
  count rows whose Status is `Open`). If it's above zero, lead the report with: "Your
  preparer has <n> open items," then list each open row's What we need, Where to put it
  and Due, earliest due first. Don't edit this file, except: when the person says they've
  sent or added something, offer to set that row's Status to `Sent`.
- **`Questions from Preparer` sheet** in the organizer: list unanswered rows (Your answer
  blank, Status Open) and help the person answer them in the yellow Your answer cells.
  Never change the preparer's columns.
- After a folder check, if a To-Do row asks for a document that is now Received, say so
  ("Your 1099-DIV is in the folder now; your preparer will mark it done"). Don't mark it
  Done yourself.

## Rebuilding the organizer

The preparer's `Questions from Preparer` sheet and any cell comments starting
`Preparer:` belong to the preparer. When the organizer is rebuilt or updated, copy that
sheet and those comments into the new workbook unchanged. If a commented cell no longer
exists, put the comment text on the Questions from Preparer sheet as a new row and say so.
