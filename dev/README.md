# Developer tests (not part of the skill)

The plugin is script-free: Claude builds each organizer by following
`skills/tax-intake-organizer/references/build-workbook.md` and the JSON data files.
This folder holds a test harness for people changing those files. Nothing in the skill
reads or runs it, and it is never used for a taxpayer's organizer.

- `build_test_workbook.py` draws a workbook by the rules in `build-workbook.md`
  (sections 1 to 5) from the same `structure/` and `config/` files. When the two
  disagree, `build-workbook.md` is right: update the harness in the same change.
- `run_tests.py` lints every state file, builds a blank organizer, one all-Yes
  organizer per state, one with every state at once and the example profile, then
  recalculates each in LibreOffice and checks the `build-workbook.md` section 6 rules.

```
python3 dev/run_tests.py                    # everything (about 20 seconds)
python3 dev/run_tests.py --states VA,OH     # only these states
python3 dev/run_tests.py --keep out/        # keep the built workbooks to open them
python3 dev/run_tests.py --no-recalc        # skip LibreOffice
python3 dev/build_test_workbook.py --states PA,MI --out "Test PA MI.xlsx"
```

Needs Python 3 with openpyxl, and LibreOffice (`soffice`) for the recalc step.

Run it before every release, and whenever a state module is added or changed. A new
check in section 6 of `build-workbook.md` belongs in `run_tests.py` too.
