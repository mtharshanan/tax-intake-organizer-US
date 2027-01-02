# Tax Intake Organizer (US)

> **Preview release.** This plugin is in preview while the 2026 filing season takes shape.
> - **2026 numbers:** most limits are checked against IRS releases, and each one shows its
>   source and status on the workbook's Limits sheet. Values marked "verify" will be
>   confirmed as final IRS and California FTB forms and instructions are published.
> - **States:** California is supported (residency, CA income differences, renter's credit and
>   other CA credits, SDI, LLC fee / Form 568 and PTE tax, use tax, health coverage).
>   New York (NYC and Yonkers taxes, a workday log for commuters and remote workers),
>   New Jersey and Connecticut have fuller sheets for the tri-state commute.
>   Arizona, Colorado, Illinois, Georgia and North Carolina have short state sheets.
>   Pennsylvania (local earned income tax, Local Services Tax, Philadelphia Wage Tax),
>   Michigan (city income tax such as Detroit's), Massachusetts (4% surtax, health
>   coverage), Indiana (county tax), Ohio (city and school district income tax), Maryland
>   (county tax) and Missouri (Kansas City and St. Louis earnings tax) have state sheets
>   with their local taxes, and so does Kentucky (city and county occupational license
>   tax). Virginia has a short state sheet; Minnesota (renter's credit)
>   and Wisconsin (homestead credit, retirement subtraction) have state sheets too.
>   Utah (taxpayer, retirement and my529 credits), Idaho (grocery credit, IDeal 529),
>   Mississippi (retirement income exemption) and Iowa (retirement income exclusion,
>   school district surtax) have short state sheets.
>   Oregon (Portland Metro and Multnomah County taxes, Washington commuters) and Alabama
>   (city occupational tax) have state sheets with their local taxes. South Carolina (the
>   new 2026 rates and deduction), Louisiana (3% flat tax, retirement exclusion) and the
>   District of Columbia (residency, property tax and child care credits) have short sheets.
>   States with no income tax (AK, FL, NV, NH, SD, TN, TX, WY) need no state sheet;
>   Washington gets a capital gains tax sheet only when it applies. If you moved during the
>   year, the organizer includes each state. Other states get a placeholder sheet.
> - **Found a problem or a missing situation?** Please
>   [open an issue](https://github.com/mtharshanan/tax-intake-organizer-US/issues). Fixes
>   ship as new versions.
> - **Not tax advice.** The organizer collects information for your tax preparer. It does
>   not calculate tax or tell you how to file.

A Claude plugin that builds a personalized **tax organizer**: an Excel workbook that
collects everything your tax preparer needs, plus a checklist of the documents to gather.

## What it does

Ask Claude for a tax organizer and it will:

1. Ask a few short rounds of screening questions (W-2? 1099s? own a home? kids? HSA?
   LLCs? ...), with tap-to-select choices where your app has them, and how many rental
   properties and businesses you have. Prefer one list? Say "just give me all the questions."
2. Build a workbook with only the sheets that apply to you
3. Generate a document checklist that updates as you change your answers, with a **forms
   tracker**: when each form usually arrives, what's received, waiting or late, and the next
   step. List last year's forms and they're added too
4. Show the year's key limits (IRA, HSA, 401(k), SALT cap, and more) with sources
5. Optionally, set up a **Tax-2026 folder** in Google Drive, OneDrive, Dropbox, Box,
   iCloud Drive, or a folder on your computer, with subfolders for each kind of document (Income, Investments,
   Business, Home & Property, Deductions & Health, Education & Childcare, Gifts, ...),
   save your organizer there, and **crosscheck** the documents you add: what's received,
   what's missing, what's in the wrong folder, and what looks like a duplicate
6. When you're done, say **"share with my preparer"**: write a one-page summary for them (what's
   in, what's missing, your questions) and help you share the folder or upload it to
   their portal. If your preparer leaves a To-Do list in the folder, Claude reads it
   and tells you what's still needed
7. Working on it with someone? Say **"add a helper"** to share the folder with a spouse,
   parent or anyone else gathering documents with you

Sheets cover: taxpayer info and filing status, dependents (including college students and adult children), W-2 wages (with the new tips
and overtime deductions), interest and dividends, investment sales and crypto, retirement
income and Social Security, self-employment, LLCs, partnerships and S corps, rental and investment property (mortgage, property tax, HOA, expenses), other income (1099-G, K-1,
foreign accounts), home and mortgage, solar and energy credits carried forward and energy rebates, DMV vehicle registration, car loan interest, charitable giving, gifts to family (Form 709), health
coverage and medical, IRA/HSA/Trump accounts, an HSA receipts ledger, education, 529 plans and childcare, estimated payments
and prior-year details, questions for your preparer, and a California section (see below).

It collects information. It does not calculate your tax or replace your preparer.

**Solar and clean energy.** The federal home energy credits (25C, 25D) ended for work
finished after 2025, and the EV credits for vehicles bought after September 30, 2025.
The organizer still asks about unused solar credit carried forward from an earlier
year (with last year's Form 5695 on the checklist), utility and government energy
rebates (which can lower your home's cost basis), SREC income, and solar leases. State
notes cover the credits that still exist: Arizona's solar credit (Form 310), New York's
solar and geothermal credit (Form IT-255), and Colorado's heat pump and EV credits.

## Tax Expenses Review (US)

`tax-expenses-review-us` is a separate, optional plugin that also works on its own. Put your bank, credit
card and brokerage statements (CSV exports are best) in `Tax-<year>/10 Bank Statements`
and say "review my bank statements". After you agree and see the file list, Claude
builds a `<year> Expenses Review` workbook in that folder:

- **Payee Map:** one row per payee with a suggested category and rental property or
  business; you confirm each payee once and every transaction follows.
- **Transactions:** every statement line, account numbers cut to the last 4, transfers
  between your own accounts and card payments marked Exclude.
- **Summary:** totals by category and by property or business, with a check that
  nothing is left out.

Say "copy my expenses to the organizer" when the Payee Map is done, and the confirmed
totals go into the organizer's sheets (Rental, Self-Employment, Charity, Education,
Retirement & HSA, Payments). Statements are never changed or moved. The Gemini, Copilot
and Agensi editions include it. A fictional sample is built by
`dev/build_expenses_sample.py`.

## Supported years and states

State modules come in three **state packs**, separate plugins you add next to the
organizer (the plugin directory limits how much text one plugin can hold):

| State pack | States |
|---|---|
| `tax-intake-organizer-us-northeast` | NY, NJ, CT, PA, MA, MD, VA, DC |
| `tax-intake-organizer-us-midwest` | MI, IN, OH, IL, WI, MN, MO, IA, KY |
| `tax-intake-organizer-us-south-and-west` | CA, OR, AZ, CO, UT, ID, GA, NC, SC, AL, MS, LA |

Washington (capital gains tax) and the no-income-tax states are in the main plugin. If
your state's pack isn't added, Claude says which one to add and can build with a
placeholder state sheet in the meantime. The Gemini, Copilot and Agensi editions include
every state.

- Federal: tax year 2026
- States: California; New York, New Jersey and Connecticut (see below); Arizona, Colorado, Georgia, Illinois, North Carolina and Virginia (short
  sheets: residency, income the state treats differently, state credits, use tax);
  Pennsylvania, Michigan, Massachusetts, Indiana and Ohio (the same, plus PA local earned income
  tax, Local Services Tax and Philadelphia Wage Tax; Michigan city income tax; the
  Massachusetts 4% surtax and health coverage; Indiana county tax by January 1 residence;
  Ohio city income tax (RITA, CCA or the city) and school district income tax, SD 100);
  Maryland (county tax by December 31 county, nonresident special tax, capital gains
  surtax), Minnesota (renter's credit with the Certificate of Rent Paid, Social Security
  and public pension subtractions, Child Tax Credit), Wisconsin (homestead credit, age 67
  retirement subtraction) and Missouri (Kansas City and St. Louis earnings tax, pension and
  Social Security subtractions, property tax credit);
  Utah (taxpayer tax credit, retirement and Social Security credits, my529 credit),
  Kentucky (city and county occupational license tax with a local W-2 table, pension
  exclusion with pre-1998 government service, family size credit), Idaho (grocery credit,
  IDeal 529, retirement benefits deduction, child tax credit), Mississippi (retirement
  income exemption, 529, charitable credits) and Iowa (retirement income exclusion at 55,
  school district surtax, ISave 529, tuition and textbook credit);
  Oregon (Portland Metro SHS and Multnomah County Preschool for All taxes, Portland Arts
  Tax, statewide transit tax, Washington residents working in Oregon, kicker note, 529
  credit, Oregon Kids Credit), South Carolina (the 2026 H. 4216 rates and SC Income
  Adjusted Deduction, retirement, age 65 and military deductions, Future Scholar 529,
  solar credit), Alabama (city occupational tax with a local W-2 table, government and
  defined-benefit pension exemption, $6,000 exclusion at 65, overtime deduction,
  CollegeCounts 529), Louisiana (3% flat tax, retirement exclusion at 65, START 529, May 15
  due date) and the District of Columbia (residency and the commuter rule, Schedule H
  property tax credit, Keeping Child Care Affordable credit, DC EITC, DC 529, business
  franchise tax);
  Washington (capital gains tax); no-income-tax states Alaska,
  Florida, Nevada, New Hampshire, South Dakota, Tennessee, Texas and Wyoming (no state
  sheet, just a note). Other states get a placeholder sheet.
- Moved during the year, or earned income in another state? Give the home state as
  `state` and the others as `other_states` (or `--other-states CA`). For example, a
  Texas resident who moved from California gets the California sheet for the
  part-year California return and a note that Texas needs no return.

The California module (`config/states/CA/2026.json` in the South and West pack) adds a **California** sheet
(part-year / nonresident status and CA-source income; income CA treats differently from
federal such as HSA earnings, Treasury interest, other states' muni bonds, K-12 529
withdrawals and QSBS; renter's credit; Young Child Tax Credit, CalEITC, dependent care
and other CA credits; SDI and Forms 593 / 592-B withholding; supplemental property tax and
home equity interest; deductions CA still allows; health coverage and use tax), a
**CA Entities** sheet when you own an LLC, partnership or S corp ($800 annual tax,
LLC fee, Form 568 / 565 / 100S, PTE elective tax), CA screening questions, CA documents
on the checklist, and CA values on the Limits sheet.

The **New York** module adds a New York sheet (residency, including the statutory
resident test; New York City and Yonkers taxes; income NY treats differently such as the
pension exclusion, 414(h), other states' muni bonds and NY 529 contributions; Empire
State Child Credit, college tuition, long-term care and EITC; STAR; MCTMT and the NYC
unincorporated business tax for the self-employed) and an **NY Workdays** sheet for
nonresidents: one row per job with days worked in New York, at home and elsewhere, the
convenience of the employer rule, and other New York-source income. **New Jersey** and
**Connecticut** sheets cover residency, a credit table for tax paid to New York or another
state, income each treats differently (pensions and IRAs, Treasury interest, NJBEST /
CHET 529), property tax (NJ deduction or credit for owners and renters; CT credit
including car tax), state credits, NJ health coverage, CT Paid Leave and use tax. A New
Jersey or Connecticut resident who works in New York gives `state: NJ` (or CT) and
`other_states: ["NY"]` to get both sheets.

Each year's numbers live in one JSON file (`plugins/tax-intake-organizer-us/skills/tax-intake-organizer/config/federal/<year>.json`),
so a new year is a data update, not a code change. See
[docs/annual-update.md](docs/annual-update.md).

## Installation

The plugin is in `plugins/tax-intake-organizer-us/`, Tax Expenses Review in
`plugins/tax-expenses-review-us/`, and the state packs in
`plugins/tax-intake-organizer-us-<region>/` (generated by `dev/build_regions.py` from
`state-modules/`; never edit the pack folders).

```
/plugin marketplace add mtharshanan/tax-intake-organizer-US
/plugin install tax-intake-organizer-us@tax-intake-organizer-us
/plugin install tax-intake-organizer-us-northeast@tax-intake-organizer-us   # your state's pack: -northeast, -midwest or -south-and-west
/plugin install tax-expenses-review-us@tax-intake-organizer-us     # optional: Expenses Review
```

## Usage

> "Make me a tax organizer for 2026. We're married, live in California, have two kids,
> a mortgage, and I sold some stock."

Claude asks three or four short rounds of questions (basics, income, then home, family
and savings, then your preparer) and builds the workbook with its built-in
spreadsheet skill. Nothing to install. The workbook is an Excel file. In
Google Drive it opens in Google Sheets and saves to the same file, so there is no need to
convert it. Sheet links jump in Excel; in Google Sheets, use the tabs along the bottom.

### Rebuild after a change

> "Rebuild my organizer. We bought a second rental."

Claude rebuilds the workbook and carries over what you already typed: screening answers
and counts (matched by question, so new questions don't shift your answers), entries on
every sheet whose layout didn't change, and the checklist's "Have it?" and "Notes". It
tells you which sheets changed and need re-entry, and lists any new questions to answer.
Your old file is kept.

### Tax folder and document crosscheck

> "Set up a Tax-2026 folder in my Google Drive and tell me which documents I'm still missing."

Claude asks where (Google Drive, OneDrive, Dropbox, Box, iCloud Drive, or a local
folder), creates the folders, and
puts two files at the top of `Tax-2026`: **00 READ ME FIRST - How to use this folder**
(four steps: fill in the organizer, add documents to the numbered folders, ask Claude to
check, send to your preparer) and **00 START HERE - Tax Organizer 2026**, the workbook.
It checks the folder whenever you ask. If a file name is unclear (`scan001.pdf`, or two
W-2s with the same name), Claude asks what it is, who sent it and whether it's a corrected
version instead of guessing. It lists every file it finds on a **Files
Received** sheet with a link to open it (links work only for people who have access to
the folder). Google Drive needs the
Google Drive connector and OneDrive needs the Microsoft 365 connector; without them,
use a local folder (a Drive- or OneDrive-synced folder on your computer works too).
**Dropbox, Box and iCloud Drive** work through their synced folder on your computer, so
they need Claude on that computer (the desktop app or Claude Code), not on the web or a
phone. Documents you add from the phone app or website sync to the folder and get
checked like any other. Claude gives you the short steps to share these folders
yourself.

### Share with your preparer

> "Share with my preparer."

Claude refreshes the folder check, writes **00 For your preparer.txt** (shown to you
first), and helps you share the folder or upload it to your preparer's portal. Any
preparer can use it.

**Preparer uses a client portal?** Tell Claude which one when it asks about your
preparer (TaxDome, SmartVault, ShareFile, Canopy, your preparer's tax software portal,
or another). At "share with my preparer", Claude suggests tidy names for files a portal
would show badly, writes **00 Upload list for your preparer.txt** (the files to upload,
grouped by category) and gives short upload steps for that portal. When you say the
upload is done, it records it, so the next share lists only the new files. Nothing
connects to the portal; you upload the files yourself. Preparers who use the companion
[tax-preparer-assistant](https://github.com/mtharshanan/tax-preparer-assistant)
plugin can leave a **00 TO-DO from your preparer** file and questions in your
organizer; Claude reads them when you check your folder. The two plugins are separate
and share only the files described in
[file-contract.md](plugins/tax-intake-organizer-us/skills/tax-intake-organizer/references/file-contract.md).


### Helpers: gather documents together

> "Add a helper: my wife Priya."

Claude reads the email address back for you to confirm, shares your `Tax-<year>` folder
with edit access (Google Drive; for OneDrive, Dropbox, Box and iCloud Drive it gives
you the short steps), adds a
**00 For helpers.txt** guide to the folder, and drafts an invite email for you to send
yourself. Your helper can add documents and fill in the organizer, and if they use
Claude with this organizer, say **"open our tax folder"** with the link: no setup
questions, it picks up your organizer as it is. Folder checks show who added each file,
and helpers can say "share with my preparer" too. There's no limit on helpers. The
Start Here sheet lists who has access; say **"remove a helper"** to take it away.

*Disclosure:* the invite email doesn't name this plugin unless you agree. If your
helper doesn't have it yet, Claude asks whether to add one line telling them how to
install **tax-intake-organizer-us**. It is never added on its own, and the
`00 For helpers.txt` file never names the plugin.

## What this plugin runs

- **No scripts or programs.** The plugin is instructions and data only: a skill
  (`SKILL.md` and reference guides in Markdown) plus JSON files for the questions,
  sheets, document checklist, folder layout, and each tax year's limits.
- **Claude builds the workbook** with its built-in spreadsheet (xlsx) skill, following
  the plugin's instructions. Nothing is downloaded or installed.
- **Folder check by file names.** If you ask for a Tax folder, Claude creates the
  `Tax-<year>` folder and subfolders, a "How to use this folder" guide and your
  organizer in its root, and a "What goes here.txt" in each subfolder. When you ask it
  to check, it compares the file **names** in that folder with the Document Checklist.
  It reads names and file sizes, not file contents, unless you agree first (see below).
  It can mark received documents "Yes" on the checklist.
- **Your own connectors, only when you ask.** For a Tax folder in Google Drive or
  OneDrive, Claude uses the Google Drive or Microsoft 365 connector you have already
  connected, to find the parent folder, create folders, upload the organizer, and list
  file names. It does not delete files, asks before moving any, and shares the Tax
  folder only when you ask to share with your preparer or add a helper, after you
  confirm the email address. The plugin does not include or install connectors.
- **No hooks, MCP servers, or background processes.** Nothing runs unless you ask
  Claude for an organizer or a folder check.
- **The plugin itself is only Markdown and JSON.** It lives in
  `plugins/tax-intake-organizer-us/`. The `dev/` and `docs/` folders at the repository
  root are for maintainers (a test harness and how-to notes for new years and states);
  they are not part of the installed plugin, and the skill never reads or runs them.
- **No network access of its own.** The plugin sends, uploads, or fetches nothing
  except through the connectors above when you ask.

## Privacy and data handling

Full policy: [Privacy](PRIVACY.md).

- The organizer collects personal tax information (names, income, deductions). It stays
  in the workbook file on your computer. The plugin keeps no copy and sends it nowhere.
- It never asks for full Social Security numbers, bank account numbers, or passwords.
  Give those to your preparer through their secure portal.
- **Tax folder documents are matched by file and folder name only.** Claude does not
  open, download, or read your uploaded documents. If a file can't be recognised from
  its name, Claude may offer to look at its first page for the form number, and does
  so only if you say yes. Because the content would pass through Claude, renaming the
  file is suggested first. Claude reports only which checklist item the file looks like
  and never copies amounts, names, SSNs, or account numbers out of a document.
- Documents you upload stay in your own Google Drive, OneDrive, Dropbox, Box, iCloud
  Drive or local folder, under
  that service's own privacy terms. The plugin keeps no copy.
- **Sharing with a preparer happens only when you ask.** Claude shows you the summary
  file before saving it and asks before sharing a folder. It never emails documents.
- **Helpers are added only when you ask**, and only after you confirm each email
  address. Their names and emails go on your organizer's Start Here sheet; Files
  Received shows the name (never the email) of who added each file. Claude never sends
  the invite email; you do.
- It is not intended for people under 18.
- It collects information for your preparer; it does not calculate tax or give tax
  advice.

## Gemini, Copilot and Agensi editions

The same organizer is also packaged as a skill for the Gemini app, for Microsoft
Copilot, and for the Agensi skills marketplace (for Claude, ChatGPT, Claude Code, Codex,
Cursor, Muse and other assistants), from the same data files. The assistant must be able
to run code (Python) to create the Excel file. See [gemini/README.md](gemini/README.md),
[copilot/README.md](copilot/README.md) and [agensi/README.md](agensi/README.md). They live outside the plugin folder and don't
change the Claude plugin.

## License

MIT — see [LICENSE](LICENSE).
