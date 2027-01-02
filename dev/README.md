# Developer tests (not part of the plugin)

The plugin is script-free: Claude builds each organizer by following
`plugins/tax-intake-organizer-us/skills/tax-intake-organizer/references/build-workbook.md` and the JSON data files.
This folder holds a test harness for people changing those files. Nothing in the skill
reads or runs it, and it is never used for a taxpayer's organizer.

- `build_test_workbook.py` draws a workbook by the rules in `build-workbook.md`
  (sections 1 to 5) from the same `structure/` and `config/` files. When the two
  disagree, `build-workbook.md` is right: update the harness in the same change.
- `run_tests.py` lints every state file, builds a blank organizer, one all-Yes
  organizer per state, one with every state at once and the example profile, then
  recalculates each in LibreOffice and checks the `build-workbook.md` section 6 rules.
- `test_one_workbook.py` checks the one-live-workbook rules: no text tells people to convert
  to a Google Sheet, and updates and rebuilds keep the same file and lose nothing.
- `test_tracker.py` checks the forms tracker, last year's forms, the folder check, the HSA
  Ledger and rebuilding organizers filled in with v0.19 and v0.22 (`fixtures/`, fictional).
  `run_tests.py` runs it too.

```
python3 dev/run_tests.py                    # everything (about 20 seconds)
python3 dev/run_tests.py --states VA,OH     # only these states
python3 dev/run_tests.py --keep out/        # keep the built workbooks to open them
python3 dev/run_tests.py --no-recalc        # skip LibreOffice
python3 dev/build_test_workbook.py --states PA,MI --out "Test PA MI.xlsx"
python3 dev/build_regions.py               # regenerate the state-pack plugins from state-modules/
python3 dev/build_editions.py              # package the Gemini, Copilot and Agensi editions (see each folder's README.md)
```

Needs Python 3 with openpyxl, and LibreOffice (`soffice`) for the recalc step.

Run it before every release, and whenever a state module is added or changed. A new
check in section 6 of `build-workbook.md` belongs in `run_tests.py` too.

The installed plugin is only `plugins/tax-intake-organizer-us/`. The plugin directory
refuses scripts from non-verified organizations and caps the plugin's non-image files at
500 KiB, so this folder and `docs/` stay outside it. `run_tests.py` checks both rules and
the JSON layout; after editing JSON, run `python3 dev/format_json.py`.
