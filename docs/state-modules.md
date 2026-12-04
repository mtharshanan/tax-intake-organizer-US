# State Modules

Available for 2026: California (`CA/2026.json`), New York, New Jersey,
Connecticut (`NY`, `NJ`, `CT`), Arizona, Colorado, Georgia, Illinois,
North Carolina (`AZ`, `CO`, `GA`, `IL`, `NC`), Pennsylvania, Michigan, Massachusetts,
Indiana, Ohio (`PA`, `MI`, `MA`, `IN`, `OH`), Virginia (`VA`), Maryland, Minnesota, Wisconsin,
Missouri (`MD`, `MN`, `WI`, `MO`), Utah, Kentucky, Idaho, Mississippi, Iowa (`UT`, `KY`,
`ID`, `MS`, `IA`), Oregon, South Carolina, Alabama, Louisiana, District of Columbia (`OR`,
`SC`, `AL`, `LA`, `DC`), and Washington capital gains tax
(`WA/2026.json`). States with no income tax are listed in `no_income_tax/<year>.json`
(code → name, plus one note); they get no sheet. The organizer takes a home `state`
plus `other_states`, and adds each one's module in that order (see `build-workbook.md`).

A state module is one JSON file per state per year: `config/states/<ST>/<year>.json`.
Paths here are relative to `plugins/tax-intake-organizer-us/skills/tax-intake-organizer/`.
It uses the same schema as the files in `structure/`, so adding a state is a data change only.

```json
{
  "state": "CA",
  "name": "California",
  "values": [
    {"key": "ca_renters_credit_single", "label": "...", "value": 60, "fmt": "currency",
     "status": "verified", "source": "FTB ..."}
  ],
  "notes": ["Free-text notes shown on the Limits sheet"],
  "screening": [
    {"id": "ca_renter", "q": "Did you rent your main home in California for over half the year?",
     "sheet": "state", "help": "..."}
  ],
  "sheets": [
    {"id": "state", "tab": "California", "title": "California Information",
     "intro": "...", "blocks": [ ...same block types as structure/sheets.json... ]}
  ],
  "documents": [
    {"doc": "Rent receipts / landlord name and address", "what": "...", "from": "Landlord",
     "needs": ["ca_renter"]}
  ]
}
```

Rules:

- A document many states share (other state's return, use tax receipts, 529 statements,
  military retirement, rent receipts, tax-exempt interest by state, city work-location
  record) is written as `{"std": "<id>", "needs": ["xx_..."]}`, with the fields from
  `structure/state-documents.json`. Use it instead of repeating the document.
- Size budget: the plugin directory refuses a plugin whose non-image files total over
  500 KiB (`run_tests.py` checks this). JSON files keep one leaf object per line with no
  indentation; reformat with `python3 dev/format_json.py` after editing. A field or column
  with no `kind` is `text`, so leave `"kind": "text"` out.
- A document with the same `doc` name as one already on the checklist (e.g. "Other state's
  tax return") isn't repeated; its `needs` are added to the existing row.

- Set `"no_income_tax": true` for a state whose module covers only a narrow tax (like
  Washington's capital gains tax); Start Here then says no income tax return is needed (or shows `start_label` if set).

- Prefix every key and screening id with the state code (`ca_...`) so states can't collide
  with federal ids.
- A screening question's `sheet` must be the `id` of a sheet in this module (or a federal
  sheet id).
- State sheets are inserted just before "Payments & Prior Year". State screening questions
  are added after the federal ones, and state documents after the federal checklist.
- State values appear in their own group on the Limits sheet and get `Y_<key>` names.
- `{placeholders}` in text can use any federal or state value key, plus `{tax_year}` and
  `{state_name}`.
- Local income taxes (PA local EIT, Michigan cities, Indiana counties, Ohio cities and
  school districts, Maryland counties, Kansas City and St. Louis, Kentucky cities and
  counties, Portland Metro and Multnomah County, Alabama cities, NYC and Yonkers) go
  on the state's own sheet. The W-2 sheet has no local boxes, so a state with a local wage
  tax adds a table for W-2 Boxes 18 to 20 (see `pa_local_w2`, `mi_city_w2`, `in_county_w2`, `oh_local_w2`, `mo_local_w2`, `ky_local_w2`, `or_local_w2`, `al_local_w2`). Maryland
  county tax is withheld together with state tax in Box 17, so Maryland asks only for the
  county on December 31, and Iowa's school district surtax (a share of the state tax) asks
  only for the school district on December 31.
- Idaho's sheet id is `idaho`, not `id`, so it can't be confused with the `id` field.
- The District of Columbia is a module like a state (`DC`). Its 529 table id is
  `dc_529_table`, because `dc_529` is a screening id.
- A `choice` list's options, joined with commas, must stay under 255 characters (Excel's
  limit for a list validation). For a longer list, offer the common answers plus
  "Another ...", and list the rest in `help`.
- Federal sheets already collect state wages and withholding (W-2 boxes 15-17), state
  estimated payments, and state of residence, so the state module should only add what is
  state-specific.
