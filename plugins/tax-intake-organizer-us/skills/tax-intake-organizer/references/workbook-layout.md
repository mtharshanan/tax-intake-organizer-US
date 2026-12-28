# Workbook Layout

| Sheet | Always? | Collects |
|---|---|---|
| Start Here | yes | Steps, privacy note, Helpers list (who else can edit the Tax folder), color key, progress counters, key dates, sheet links |
| Screening | yes | Yes / No / Not sure questions. Each answer cell is named `Q_<id>` |
| Document Checklist | yes | Documents with a Needed? formula driven by `Q_` names, a Have it? column, the Tax-<year> subfolder to save each one in, a Files count from Files Received, and the tracker: Expected by, Status, Next step and Source |
| Files Received | yes | One row per file found in the Tax folder: checklist document, a link to the file, its folder, created date, the person's notes, and who added it. Filled by the folder check |
| Topic sheets | if any of the sheet's `applies_if` answers isn't No | One entry each in `structure/sheets.json`: tab, title, intro and blocks say exactly what it collects. Taxpayer Info, Payments & Prior Year and Questions for Preparer are always there |
| HSA Ledger | if `hsa` | One row per medical expense: provider, date, amount, paid from, reimbursed, receipt in folder; totals on top. Its own sheet so that Retirement & HSA keeps its layout and rebuilds carry it |
| State sheets | if that state is set | Residency, income the state treats differently, state credits, use tax, and local tax where the state has it. Defined in the state's module for the tax year. CA adds CA Entities (with `business_entity`) and NY adds NY Workdays |
| (none) | no-income-tax state | Start Here shows the state as having no income tax return; a note is on the Limits sheet |
| State - XX | if a state without a module is set | Placeholder notes table |
| <year> Limits | yes | Every config value with status and source. Numeric values are named `Y_<key>` |

## Formula links

- Columns marked `repeat` in `structure/sheets.json` are copied once per item using the profile's
  `counts` (e.g. "Property {n}"). Tables with `rows_count` get at least that many rows.
- Screening answer cells → `Q_<id>` → Document Checklist `Needed?` and Start Here progress.
- Limits sheet values → `Y_<key>` → limit checks on Retirement & HSA.
- Form dates on the Limits sheet → `Y_due_<id>` → checklist Expected by and Status → Start Here
  counts.
- Currency columns in tables with `total: true` get a SUM row named `T_<tableid>_<col#>`
  so later sheets (or a state module) can reference them.

## Conventions

Yellow fill + blue text = input. Green = formula. Grey = label. Data validation on yes/no,
choices, dates and amounts. Fit-to-width landscape printing on every sheet.
