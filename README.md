# Tax Intake Organizer (US)

> **Preview release.** This plugin is in preview while the 2026 filing season takes shape.
> - **2026 numbers:** most limits are checked against IRS releases, and each one shows its
>   source and status on the workbook's Limits sheet. Values marked "verify" will be
>   confirmed as final IRS and California FTB forms and instructions are published.
> - **States:** California support is coming soon. Other states get a placeholder sheet.
> - **Found a problem or a missing situation?** Please
>   [open an issue](https://github.com/mtharshanan/tax-intake-organizer-US/issues). Fixes
>   ship as new versions.
> - **Not tax advice.** The organizer collects information for your tax preparer. It does
>   not calculate tax or tell you how to file.

A Claude plugin that builds a personalized **tax organizer**: an Excel workbook that
collects everything your tax preparer needs, plus a checklist of the documents to gather.

## What it does

Ask Claude for a tax organizer and it will:

1. Ask a short set of screening questions (W-2? 1099s? own a home? kids? HSA? LLCs? ...)
   and how many rental properties and businesses you have
2. Build a workbook with only the sheets that apply to you
3. Generate a document checklist that updates as you change your answers
4. Show the year's key limits (IRA, HSA, 401(k), SALT cap, and more) with sources

Sheets cover: taxpayer info and filing status, dependents (including college students and adult children), W-2 wages (with the new tips
and overtime deductions), interest and dividends, investment sales and crypto, retirement
income and Social Security, self-employment, LLCs, partnerships and S corps, rental and investment property (mortgage, property tax, HOA, expenses), other income (1099-G, K-1,
foreign accounts), home and mortgage, DMV vehicle registration, car loan interest, charitable giving, gifts to family (Form 709), health
coverage and medical, IRA/HSA/Trump accounts, education, 529 plans and childcare, estimated payments
and prior-year details, and questions for your preparer.

It collects information. It does not calculate your tax or replace your preparer.

## Supported years and states

- Federal: tax year 2026
- States: California (in progress). Other states get a placeholder sheet.

Each year's numbers live in one JSON file (`skills/tax-intake-organizer/config/federal/<year>.json`),
so a new year is a data update, not a code change. See
`skills/tax-intake-organizer/references/annual-update.md`.

## Installation

```
/plugin marketplace add mtharshanan/tax-intake-organizer-US
/plugin install tax-intake-organizer-us@tax-intake-organizer-us
```

## Usage

> "Make me a tax organizer for 2026. We're married, live in California, have two kids,
> a mortgage, and I sold some stock."

Or build one directly:

```
python3 skills/tax-intake-organizer/scripts/build_workbook.py --year 2026 --state CA \
  --profile skills/tax-intake-organizer/examples/sample-profile.json --out organizer.xlsx
```

Requires Python 3 with `openpyxl`.

## What this plugin runs

- **One local Python script**, `skills/tax-intake-organizer/scripts/build_workbook.py`
  (with its data module `sections.py`). Claude runs it to write the `.xlsx` file. It uses
  the `openpyxl` library and reads only the plugin's own config files and the profile
  JSON Claude writes from your answers.
- **No network access.** The script never sends, uploads, or fetches anything.
- **No hooks, MCP servers, or background processes.** Nothing runs unless you ask Claude
  for an organizer.
- **No installs.** The plugin does not install packages. If Python or `openpyxl` isn't
  available, Claude builds the same workbook with its built-in spreadsheet skill instead.
- **No compiled or binary files.** Everything in the plugin is readable text.

## Privacy and data handling

- The organizer collects personal tax information (names, income, deductions). It stays
  in the workbook file on your computer. The plugin keeps no copy and sends it nowhere.
- It never asks for full Social Security numbers, bank account numbers, or passwords.
  Give those to your preparer through their secure portal.
- It is not intended for people under 18.
- It collects information for your preparer; it does not calculate tax or give tax
  advice.

## License

MIT — see [LICENSE](LICENSE).
