---
name: tax-intake-organizer-us-south-and-west
description: State data for the US tax intake organizer (South and West states: California, Oregon, Arizona, Colorado, Utah, Idaho, Georgia, North Carolina, South Carolina, Alabama, Mississippi and Louisiana). Use only together with the tax-intake-organizer skill, when it builds, rebuilds or checks a tax organizer for a household that lived or worked in one of these states.
---

# Tax Intake Organizer (US): South and West states

Data only. This skill holds the state modules for California, Oregon, Arizona, Colorado,
Utah, Idaho, Georgia, North Carolina, South Carolina, Alabama, Mississippi and
Louisiana: one file per state per year, `config/states/<ST>/<year>.json` in this skill's
folder (codes: CA, OR, AZ, CO, UT, ID, GA, NC, SC, AL, MS, LA).

When the tax-intake-organizer skill builds, rebuilds or checks an organizer and the
household's home state or one of its other states is in this list, read that state's
file from this skill's folder and use it exactly as the organizer's build reference
describes for a state module (the `std` documents it names are in the organizer's
`structure/state-documents.json`). If no file exists for the tax year, the organizer
adds a placeholder state sheet; say so.

Don't build anything from this skill alone. If the tax-intake-organizer skill isn't
available, tell the person it's needed (tax-intake-organizer-us in Claude's plugin
directory).
