# State Modules

Available: California 2026 (`config/states/CA/2026.json`). It is a good template for the
next state.

A state module is one JSON file per state per year: `config/states/<ST>/<year>.json`.
It uses the same schema as `scripts/sections.py`, so adding a state needs no code.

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
     "intro": "...", "blocks": [ ...same block types as sections.py... ]}
  ],
  "documents": [
    {"doc": "Rent receipts / landlord name and address", "what": "...", "from": "Landlord",
     "needs": ["ca_renter"]}
  ]
}
```

Rules:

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
