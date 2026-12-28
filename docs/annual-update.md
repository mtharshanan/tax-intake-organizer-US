# Updating for a New Tax Year

Paths below are relative to `plugins/tax-intake-organizer-us/skills/tax-intake-organizer/` unless they start with `dev/` or `docs/`.

Each tax year is one JSON file. A routine update needs no code changes.

1. Copy `config/federal/<last year>.json` to `config/federal/<new year>.json`.
2. Update `tax_year`, `filing_deadline`, `extension_deadline`, and
   `estimated_payment_due_dates` (Q4 falls in January of the following year; weekend
   and holiday dates roll forward).
3. Update every entry in `values` from the IRS sources and set `status`:
   - `verified`: checked against the named IRS document
   - `statutory`: fixed by law, not indexed (check whether a new law changed it)
   - `verify`: not yet confirmed. These show red on the Limits sheet.
   Main sources: the IRS inflation-adjustments news release and Rev. Proc. (October),
   the retirement plan limits notice (November), the HSA Rev. Proc. (spring), and the
   SSA wage base announcement (October).
   Then update `form_dates` (when forms usually arrive). Keep the keys. `value` is the date
   a form counts as late after; `start` opens a window. Move weekend and holiday dates to the
   next business day here, never in a workbook formula. `verified` shows as "By", `verify`
   as "Usually by". Main sources: IRS Publication 1099, the W-2 and 1095-C instructions, SSA
   and HealthCare.gov.
4. Review `notes` for provisions that started or expired. Watch especially the
   2025-2028 provisions (senior deduction, tips, overtime, car loan interest), which
   end after tax year 2028. Also check the energy credit notes: unused 25D credit
   carries forward until it is used up, and each state's energy note (AZ Form 310, NY
   IT-255, CO heat pump / EV credits) can change.
5. If a law adds a new situation (a new credit, a new form), add a screening question,
   fields, and a checklist row in `structure/` (`screening.json`, `sheets.json`,
   `documents.json` with its `folder` and `match` keywords).
6. Repeat for each state module (`config/states/<ST>/<new year>.json`, in the core plugin for WA and no-income-tax states, otherwise in `state-modules/<region>/`; then run `dev/build_regions.py`; see `docs/state-modules.md`). For California,
   FTB's October Tax News has the indexed amounts (standard deduction, exemption credits,
   renter's credit AGI limits); EDD announces the SDI rate in the fall; LLC fee tiers and
   the $800 annual tax are statutory. For New York, check the
   Empire State Child Credit amounts, the MCTMT rates and the STAR income limits; New
   Jersey's Child Tax Credit; Connecticut's retirement-income AGI limits and property tax
   credit. Also review `no_income_tax/<year>.json`
   (states that add or repeal an income tax), and the flat-tax states' rates: Colorado's
   can drop when TABOR triggers, Georgia's steps down each January, North Carolina's
   follows a statutory schedule, Indiana's steps down by statute (2.95% for 2026, 2.90% for
   2027) and Michigan's is set each spring by Treasury. Also check Michigan's indexed
   personal exemption, retirement subtraction and homestead credit limits; the
   Massachusetts surtax threshold (DOR, indexed) and circuit breaker maximum; the
   Philadelphia Wage Tax rates (change each July 1) and PA 529 deduction (follows the
   federal gift exclusion); Virginia's standard deduction (set in the budget each
   session) and 529 deduction; Ohio's rate, zero bracket and personal exemptions (HB 96
   froze indexing for 2025-2026) and the example city rates; Maryland's county rate table
   (Withholding Tax Facts, each January), pension exclusion maximum and 529 subtraction;
   Minnesota's indexed amounts (DOR "inflation-adjusted amounts" each December: brackets,
   Social Security and public pension thresholds, Child Tax Credit, renter's credit);
   Wisconsin's indexed brackets, Edvest subtraction and homestead income limit; Missouri's
   rate (steps down by revenue trigger), public pension maximum (follows the maximum Social
   Security benefit) and the Kansas City and St. Louis earnings tax rates; Utah's rate
   (set by the legislature most sessions), indexed personal exemption and taxpayer credit
   phase-out amounts, Social Security credit thresholds, and the my529 credit limits (my529
   posts them each fall); Kentucky's rate (steps down by revenue trigger under HB 1) and
   standard deduction (DOR announces it each fall), family size credit thresholds, and the
   Louisville and Lexington occupational tax rates; Idaho's rate, indexed zero-rate amount
   and grocery credit, and the retirement benefits deduction maximum (Form 39R);
   Mississippi's rate (H.B. 1 schedule: 3.75% for 2027), 529 limit and charitable credits;
   Iowa's 529 deduction (Treasurer announces it each January) and the school district
   surtax table; Oregon's indexed brackets, standard deduction, exemption credit and
   federal tax subtraction (OR-ESTIMATE each fall), the 529 credit, the Metro SHS
   thresholds (indexed from 2026; PFA thresholds are not) and whether an odd-year kicker
   applies; South Carolina's rate (the 5.21% top rate steps down when the Board of Economic
   Advisors projects 5% revenue growth, set by February 15), the SC Income Adjusted
   Deduction and phase-outs, and the dependent exemption; Alabama's overtime deduction
   (2026 to 2028) and city occupational tax rates; Louisiana's indexed standard deduction
   and retirement exclusion; DC's standard deduction (set by DC for 2026 to 2029), EITC
   share, Schedule H and Keeping Child Care Affordable credit amounts (OTR notices each
   fall); and Washington's capital gains standard
   deduction (DOR, indexed yearly; its 9.9% income tax on income over $1M starts 2028).
7. Build a blank organizer with every sheet (following `build-workbook.md`), recalculate,
   and check `total_errors: 0`. Maintainers working from the repository can run
   `python3 dev/run_tests.py`, which lints every state file and builds and checks a
   workbook for each state (the `dev/` folder is a test harness, not part of the skill).
8. Bump the plugin version in `.claude-plugin/plugin.json`.
9. Rebuild the Gemini, Copilot and Agensi editions with `python3 dev/build_editions.py`
   and upload the new `.zip` files (see `gemini/README.md`, `copilot/README.md` and
   `agensi/README.md`). They copy the
   same year files, so there is nothing else to update for them.

If a value is referenced in a help text placeholder (`{key}`) or a formula (`Y_key`),
keep the same `key` from year to year. Renaming a key breaks those references; an
unresolved `{key}` shows up literally in the workbook, which makes it easy to spot.
