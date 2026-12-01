# State Modules

Available for 2026: California (`CA/2026.json`), New York, New Jersey,
Connecticut (`NY`, `NJ`, `CT`), Arizona, Colorado, Georgia, Illinois,
North Carolina (`AZ`, `CO`, `GA`, `IL`, `NC`), and Washington capital gains tax
(`WA/2026.json`). States with no income tax are listed in `no_income_tax/<year>.json`
(code → name, plus one note); they get no sheet. The organizer takes a home `state`
plus `other_states`, and adds each one's module in that order (see `build-workbook.md`).

A state module is one JSON file per state per year: `config/states/<ST>/<year>.json`.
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
- Federal sheets already collect state wages and withholding (W-2 boxes 15-17), state
  estimated payments, and state of residence, so the state module should only add what is
  state-specific.
