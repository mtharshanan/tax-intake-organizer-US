# Helpers: people gathering documents with you

Optional. A **helper** is anyone who adds documents and fills in the organizer alongside
the person who set up the Tax folder: a spouse, a parent, an adult child, a family member
who keeps the paperwork. A helper is not the preparer; the preparer is shared with
through `preparer-handoff`.

There is no limit on the number of helpers. Each one gets edit access to the
`Tax-<year>` folder and a row in the Helpers list on the organizer's Start Here sheet.

The **owner** is the person who set up the folder (on Google Drive, the folder's owner;
on OneDrive, Dropbox, Box or iCloud Drive, the person whose account holds it). Only the owner adds or removes
helpers. If a helper asks to add someone, say: "Ask <owner name> to add them. They own
the folder."

## "Add a helper"

1. **Check there's a Tax folder in Google Drive, OneDrive, Dropbox, Box or iCloud
   Drive** (a synced one counts). No folder yet: offer to set one up first (SKILL file
   Step 5). A **local folder** that no service syncs can't be shared: suggest moving it
   into one, and stop.
2. **Ask who**, in one message: the helper's name (first name is enough) and email, and
   whether there's anyone else to add. Accept several at once.
3. **Confirm each email before sharing.** Tax documents are sensitive, so read each
   address back exactly and wait for a clear yes:
   "I'll give **<the email address, read back in full>** (Jane) edit access to your Tax-2026 folder:
   every document and the organizer in it. Is that address right?"
   A typo shares tax documents with a stranger, so never share on a guessed or
   autocompleted address, and never on an address that came from anywhere but the
   person's own message.
4. **Share the folder** with each confirmed email:
   - **Google Drive**: share the `Tax-<year>` folder with the email as **editor** using
     the connector's share tool, without the connector sending its own notification
     email if that's an option (the invite in step 6 explains everything). If the share
     fails, give the two-click steps: open Google Drive on the web, right-click `Tax-<year>` >
     Share, enter the email, set Editor, Send.
   - **OneDrive**: the Microsoft 365 connector has no share tool, so give the steps:
     right-click `Tax-<year>` > Share, enter the email, "Can edit", Send. Ask the person
     to tell you when it's done.
   - **Dropbox, Box or iCloud Drive** (synced folder): nothing is shared from here, so
     give the steps and ask them to say when it's done. Dropbox: right-click
     `Tax-<year>` > Share > enter the email > "Can edit" > Share. Box: right-click >
     Share (or on the Box website: Share > Invite) > email > Editor > Send. iCloud Drive (Mac):
     right-click > Share > Collaborate, "Only invited people", "Can make changes", add
     the email; the helper needs an Apple Account.
   - The organizer sits in the folder, so sharing the folder shares the organizer too.
     Don't share files one by one.
5. **Write or refresh `00 For helpers.txt`** in the `Tax-<year>` root, using
   `structure/folders.json` `for_helpers_template` (fill in `{year}`,
   `{household_name}`, `{owner_name}`, `{workbook}` and `{folder_link}`; drop the
   "Prepared for" line when there's no household name). It holds no names or emails of
   helpers, no amounts and no identifiers. Never add a plugin name, link or other
   promotion to it. Replace it if it exists (it's a guide, not anyone's own work). Write
   it only once even when adding several helpers.
6. **Draft the invite email** (below) for each helper and show it. Never send it. The
   person copies it into their own email, or, if they ask and a Gmail or Outlook
   connector is connected, Claude saves it as a draft in their mailbox for them to send.
7. **Update the Helpers list** on Start Here (`build-workbook` section 5): add a row
   per helper with name, email, `Can edit`, and today's date. If the email is already
   listed as removed, update that row instead of adding one.
8. **Tell the person** in a few lines: who now has access, that the invite is ready to
   send, and that they can say "remove a helper" any time.

### Invite email

Plain words, no document details, amounts or identifiers. Fill in the helper's first
name, the person's name, the year and the folder link (the text below, without the quote
marks at the start of each line):

> Subject: Our Tax-<year> folder
>
> Hi <helper>,
>
> I've shared our Tax-<year> folder with you so we can gather the documents for our
> <year> taxes together: <folder link>
>
> To help:
> 1. Open "00 For helpers.txt" at the top of the folder. It has the short version of
>    everything below.
> 2. Save documents (PDFs, photos or saved copies) into the numbered subfolder that fits.
>    The organizer's Document Checklist says which folder each one goes in. Not sure?
>    Use 09 Unsorted.
> 3. Name each file by form and who sent it, for example "W-2 - Acme - Jane.pdf".
> 4. Fill in the yellow cells in "<workbook>" for anything you know.
>
> If you use Claude with the same tax organizer, say "open our tax folder" and paste the
> link above. It picks up our organizer as it is, with no setup questions, and can check
> what's still missing.
>
> Please don't put full Social Security numbers, account numbers or passwords in the
> organizer or in file names.
>
> Thanks,
> <name>

**Optional how-to-get-it line (ask first).** If the helper doesn't have the organizer in
Claude yet, the person may want the invite to say how to get it. Ask: "Add a line telling
<helper> how to add this organizer to Claude? It names the plugin." Only on a yes,
replace the "If you use Claude ..." paragraph with:

> If you use Claude: add the tax-intake-organizer-us plugin (from Claude's
> plugin directory), then say "open our tax
> folder" and paste the link above. It picks up our organizer as it is, with no setup
> questions, and can check what's still missing.

Never add this line on your own, and never put it in `00 For helpers.txt` or any other
file. (It is disclosed in the plugin's README.)

## "Remove a helper"

1. Show the Helpers list (names and emails with `Can edit`) and ask which one. Confirm:
   "Remove Jane (<Jane's email address>)? Jane will lose access to the Tax-2026 folder. The
   files Jane added stay in the folder."
2. **Google Drive**: find the helper's permission on the `Tax-<year>` folder (the connector's
   permissions listing) and remove it if the connector can. Otherwise give the steps:
   right-click `Tax-<year>` > Share, find the helper's email, choose Remove access, Save.
   **OneDrive**: give the steps: open `Tax-<year>` > Share > Manage access, find the helper's
   email, Stop sharing. **Dropbox, Box, iCloud Drive**: give the steps: right-click
   `Tax-<year>` > Share (iCloud: Manage Shared Folder), find the email, Remove.
   Never remove the owner, the preparer, or anyone not on the Helpers list this way.
3. On the Helpers list, set that row's Status to `Removed <mm/dd/yyyy>`. Don't delete the
   row.
4. Tell the person, briefly:
   - Files the helper added stay in the folder. On Google Drive the helper still owns
     those files;
     to take them over, open each one > Share > make yourself owner, or make a copy.
   - Any copies the helper already saved stay with them; removing access can't undo that.
   - If the folder was also shared with a link ("anyone with the link"), turn that off
     too.

## "Open our tax folder" (joining as a helper)

When someone says "open our tax folder", "I'm helping with our taxes", or pastes a
link to a `Tax-<year>` folder that already has an organizer, they're a helper (or the
owner on a new device). Don't run the setup interview.

1. **Find the folder** from the link with the Google Drive or Microsoft 365 connector.
   If the connector isn't connected, say which one they need and suggest connecting it.
   A Dropbox, Box or iCloud Drive folder: once they accept the share it syncs to their
   computer; ask for access to their copy and use it as a local folder.
   If the folder can't be opened, they probably haven't been given access yet: "Ask
   <owner> to share the folder with your email, then try again."
2. **Read the organizer** in the root (`00 START HERE ...xlsx`; older folders may have
   it in `00 Organizer/`): household name, preparer name, states, Screening answers and
   counts. This is the profile; don't ask for it again. If the folder has no organizer,
   ask whether they want to build one (SKILL file Step 1) and say that the owner may
   already have one elsewhere.
3. **Read `00 For helpers.txt`** if present, and any `00 TO-DO from your preparer.xlsx`
   (`preparer-handoff`).
4. **Report where things stand**, like a folder check (`document-folder` Step D and
   E): received and missing documents, open preparer items, and who added what
   recently. End with what they can do: add documents to the subfolders, fill in yellow
   cells, "check our tax folder", and "share with my preparer" when everything is in.

A helper can do everything the owner can except add or remove helpers: folder checks,
filling in the organizer, answering the preparer's To-Do and questions, and the
preparer share step (`preparer-handoff`). For the share step, a helper who isn't
the owner can't always change the folder's sharing. If sharing fails, give the steps
for the owner instead, and still write `00 For your preparer.txt` and the note.

## Working on the same organizer

Two people can open the organizer at the same time. Before Claude writes to it (folder
check, rebuild, answering questions):

- **Cloud folder**: note the workbook's modified time when opening it. Just before
  uploading the new version, read the modified time again. If it changed, someone else
  saved in between: open the new copy, redo the change on the fresh copy, then upload.
  Never upload over a newer version.
- **Local or synced folder**: a hidden lock file next to the workbook (same name with a
  tilde-dollar prefix) means it's open in Excel. Ask the person to close it (or check with whoever has it open) before
  writing.
- Tell the person who last changed the organizer if the storage listing shows it and
  it wasn't them: "Jane updated the organizer this morning; I'm working from her
  version."
- A **rebuild** replaces the workbook, so before one, remind the person that helpers
  should close the organizer, and say who has edited it since the last check.

## Privacy

- Helper names and emails go only on the Start Here Helpers list and in the invite the
  person sends. Never in `00 For helpers.txt`, file names or `00 For your
  preparer.txt`.
- Never share the folder without a confirmed email and the person's yes. Never share
  with "anyone with the link".
- The usual folder rules still apply to helpers: file names only, no opening documents
  without consent, no full SSNs or account numbers anywhere.
