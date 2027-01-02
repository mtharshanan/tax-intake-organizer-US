# Tax Intake Organizer for Agensi

The same tax organizer as the Claude plugin, packaged as a free skill for the
[Agensi](https://www.agensi.io) marketplace. People connect their AI assistant (Claude,
ChatGPT, Claude Code, Codex, Cursor, Muse and others) to Agensi once, and the skill loads
from there in its latest version.

**Muse:** tested 2026-12-28 with v0.23.0, connected to Agensi's MCP server with OAuth
sign-in: it loaded the skill and rebuilt an organizer in Google Drive.

This folder is separate from the Claude plugin. Nothing here is read by the Claude plugin
directory, which only reads `plugins/tax-intake-organizer-us/`.

## What's in this folder, and what's shared

| Where | What |
|---|---|
| `agensi/skill/SKILL.md` | Instructions for any assistant: interview, build, check, hand off |
| `agensi/skill/references/assistant-differences.md` | How to match each step to what the assistant can do (run code, reach files or cloud storage, draft email), and the steps to give the person when it can't |
| `plugins/tax-intake-organizer-us/skills/tax-intake-organizer/structure/`, `config/`, `examples/`, `references/` | Shared with the Claude plugin and the other editions |

In the copied text, "Claude" becomes "your assistant" (text the skill writes into the
organizer and folder files) and `[Claude: ...]` notes become `[Assistant: ...]`.

## Build the package

```
python3 dev/build_editions.py agensi
```

This writes `dist/tax-intake-organizer-agensi-US-<version>.zip`. Its main folder,
`tax-intake-organizer/`, holds `SKILL.md`. `--check` runs the checks only;
`dev/run_tests.py` runs them too. The checks follow Agensi's packaging rules
(agensi.io/docs/packaging): text files only, no scripts, at most 200 files besides
`SKILL.md` and 6 million characters (the most a buyer's assistant receives), 50 MB.

## List it on Agensi

1. Sign in at agensi.io and choose Sell (or the creator dashboard) > new listing.
2. Upload the `.zip`. Agensi finds `SKILL.md` and fills in the name, summary, version
   and tags from its front matter.
3. Fill in the listing:
   - **Title:** Tax Organizer & Document Checklist (US) (the live title; don't rename it)
   - **Category:** Finance & Accounting
   - **Price:** Free
   - **Description:** use the text below. Agensi doesn't allow links to other sites
     (GitHub, other versions) in a listing, so it has none. Tags, use cases and the
     changelog are below it.
4. Submit. Every new listing gets Agensi's security scan and a review by a person.
5. Before announcing it, test it: connect Claude to Agensi (agensi.io/docs/mcp-setup),
   ask for a tax organizer, and check that the assistant reads the state and federal
   files (for example, a California household gets the California sheet and the
   correct Limits values).

To update it, rebuild the `.zip` and upload it as a new version of the same listing.

### Listing description

> Build a tax organizer for your tax preparer, and see which forms you're still waiting for.
> Free. Federal plus 29 states and DC, tax year 2026.
>
> Your assistant asks a few short rounds of questions and builds an Excel workbook with only
> the sheets that apply to you, plus a document checklist tailored to your answers.
>
> **Forms tracker (new).** For each document you need, the checklist shows when it usually
> arrives, whether it's received, waiting or late, and the next step. List the forms you
> got last year and they're added too, so nothing is forgotten.
>
> **What it covers.** W-2s and 1099s, self-employed and Schedule C income and expenses,
> rental properties, LLCs, partnerships and K-1s, investments and crypto, mortgage and
> property tax, charity, medical, retirement income, IRAs and backdoor Roth, an HSA with a
> receipts ledger (new), 529 plans, education, childcare, foreign accounts, estimated
> payments and gifts. State sheets include local taxes in PA, MI, IN, OH, MD, MO, KY, OR and
> AL, WA capital gains, and people who moved or worked in more than one state.
>
> **Tax folder (optional).** Set up a folder in Google Drive, OneDrive, Dropbox, Box, iCloud
> Drive or on your computer. Your assistant checks it against the checklist by file name,
> and asks when a name isn't clear or a form might be a corrected version.
> Invite a family member to help, and send your preparer a one-page summary.
>
> **Expenses Review (optional, new).** If you ask for it, your assistant reads the bank, card
> and brokerage statements you choose and totals the tax-related spending by category, and by
> rental property or business. You confirm the totals before any go into your organizer.
>
> **Privacy.** Tax documents are matched by file name and never opened unless you agree. Bank
> statements are read only when you ask for an Expenses Review. The organizer asks for the
> last 4 digits of an SSN at most, and never full account numbers or passwords.
>
> It organizes information for your preparer. It doesn't calculate your tax or give tax
> advice, and it doesn't scan your inbox. Works best in an assistant that can run code to
> create Excel files.

### Compatibility

> Works with Claude, ChatGPT, Claude Code, Codex, Cursor and Muse. Your assistant must be
> able to run code (Python) to create the Excel file. The Tax folder also needs access to
> your files, or to cloud storage such as Google Drive or OneDrive.

### Tags

tax organizer, tax checklist, tax documents, self-employed, Schedule C, rental property,
1099, W-2, HSA, 529, multi-state

### Use cases

- **Freelancer with a rental:** "Build my 2026 tax organizer. I freelance, own a rental condo
  and moved from New York to New Jersey. Last year I got two 1099-NECs, a 1098 and a 1099-INT."
- **Helping a parent:** "I'm helping my mom with her taxes. She has Social Security, a pension
  and a brokerage account. Set up a tax folder we can share and tell me what's still missing."
- **Mid-season check:** "Check my tax folder. Which forms are late, and what do I do next?"

### Changelog for 0.24.2

> - One live organizer: the Excel file opens in Google Sheets from Google Drive without
>   converting it. Updates go into the same file, so its link and sharing stay. If your
>   assistant can't update a file in Drive, it gives you a short list or an updated file to
>   upload as a new version, and never makes a second copy.
> - A rebuild keeps the same file and saves a backup copy first.

### Changelog for 0.24.1

> - Folder check: a form is no longer mistaken for something else because of the sender's name
>   (a W-2 from a hospital was read as a medical receipt).

### Changelog for 0.24.0

> - Folder check: when a file name isn't clear, your assistant asks what the form is, who sent
>   it and whether it's a corrected version, then remembers the answer. A corrected form and
>   the one it replaces count as one.

### Changelog for 0.23.0 (the live listing was 0.19.0)

> - Forms tracker: the Document Checklist now shows when each form usually arrives, its status
>   (waiting, received, late, not coming) and the next step. Start Here counts them.
> - Last year's forms: list them, or point to last year's folder, and they're added to the
>   checklist. File names only.
> - HSA Ledger: a new sheet for medical receipts, with totals reimbursed and not reimbursed.
>   It appears only if you have an HSA.
> - Preparer summary: missing forms now show their expected date and whether they're late.
> - Expenses Review (added in 0.22.0): optional. Reads the bank, card and brokerage statements
>   you choose, only when you ask, and totals tax-related spending for you to confirm.
> - Folder check: a W-2 from an employer starting with G is no longer mistaken for a W-2G.
> - Rebuilding an organizer you already filled in keeps your answers, entries and waived forms.
> - Still free and still organization only: no tax calculation, no tax advice, no inbox
>   scanning.

## What's different from the Claude plugin

The organizer is the same: the same sheets, checklist, formulas, Limits values and
privacy rules. What changes is how each step happens, because Agensi buyers use many
assistants. In an assistant that can run code and reach the person's files or cloud
storage, the skill does everything the Claude plugin does. In one that can only chat and
give downloads, it builds the workbook and gives the person short steps for creating the
folder, sharing it and replacing the organizer, like the Gemini edition. An assistant
that can't run code can't build the workbook, and the skill says so.
