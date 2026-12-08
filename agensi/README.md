# Tax Intake Organizer for Agensi

The same tax organizer as the Claude plugin, packaged as a free skill for the
[Agensi](https://www.agensi.io) marketplace. People connect their AI assistant (Claude,
ChatGPT, Codex, Cursor and others) to Agensi once, and the skill loads from there in its
latest version.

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

This writes `dist/tax-intake-organizer-agensi-<version>.zip`. Its main folder,
`tax-intake-organizer/`, holds `SKILL.md`. `--check` runs the checks only;
`dev/run_tests.py` runs them too. The checks follow Agensi's packaging rules
(agensi.io/docs/packaging): text files only, no scripts, at most 200 files besides
`SKILL.md` and 6 million characters (the most a buyer's assistant receives), 50 MB.

## List it on Agensi

1. Sign in at agensi.io and choose Sell (or the creator dashboard) > new listing.
2. Upload the `.zip`. Agensi finds `SKILL.md` and fills in the name, summary, version
   and tags from its front matter.
3. Fill in the listing:
   - **Title:** Tax Intake Organizer (US)
   - **Category:** Finance & Accounting
   - **Price:** Free
   - **Description:** use the text below. Agensi doesn't allow links to other sites
     (GitHub, other versions) in a listing, so it has none.
4. Submit. Every new listing gets Agensi's security scan and a review by a person.
5. Before announcing it, test it: connect Claude to Agensi (agensi.io/docs/mcp-setup),
   ask for a tax organizer, and check that the assistant reads the state and federal
   files (for example, a California household gets the California sheet and the
   correct Limits values).

To update it, rebuild the `.zip` and upload it as a new version of the same listing.

### Listing description

> Build a personalized tax organizer for your tax preparer. Your assistant asks a short
> set of questions (filing status, income, home, family, savings, states) and builds an
> Excel workbook with only the sheets that apply to you: W-2s, 1099s, self-employment,
> rentals, LLCs and partnerships, mortgage and property tax, charity, investments,
> retirement and HSA, education, childcare, estimated payments and more, plus a document
> checklist tailored to your answers.
>
> Covers federal and 29 states plus DC (including local taxes in PA, MI, IN, OH, MD,
> MO, KY, OR and AL), WA capital gains tax, states with no income tax, and people who
> moved or worked in more than one state. Tax year 2026.
>
> Optional: set up a Tax folder (Google Drive, OneDrive, Dropbox, Box, iCloud Drive or
> your computer), check your documents against the checklist by file name, invite a
> family member to help, and write a one-page summary for your preparer.
>
> Privacy first: documents are matched by file name only and never opened without your
> permission; the organizer asks for the last 4 digits of an SSN at most and never
> account numbers or passwords. It collects information for your preparer; it is not
> tax advice and doesn't calculate your tax.
>
> Works best in an assistant that can run code to create Excel files.

## What's different from the Claude plugin

The organizer is the same: the same sheets, checklist, formulas, Limits values and
privacy rules. What changes is how each step happens, because Agensi buyers use many
assistants. In an assistant that can run code and reach the person's files or cloud
storage, the skill does everything the Claude plugin does. In one that can only chat and
give downloads, it builds the workbook and gives the person short steps for creating the
folder, sharing it and replacing the organizer, like the Gemini edition. An assistant
that can't run code can't build the workbook, and the skill says so.
