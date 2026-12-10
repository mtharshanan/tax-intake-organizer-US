---
name: tax-intake-organizer-us-northeast
description: State data for the US tax intake organizer (Northeast and Mid-Atlantic states: New York, New Jersey, Connecticut, Pennsylvania, Massachusetts, Maryland, Virginia and the District of Columbia). Use only together with the tax-intake-organizer skill, when it builds, rebuilds or checks a tax organizer for a household that lived or worked in one of these states.
---

# Tax Intake Organizer (US): Northeast and Mid-Atlantic States

Data only. This skill holds the state modules for New York, New Jersey, Connecticut,
Pennsylvania, Massachusetts, Maryland, Virginia and the District of Columbia: one file
per state per year, `config/states/<ST>/<year>.json` in this skill's folder (codes: NY,
NJ, CT, PA, MA, MD, VA, DC).

When the tax-intake-organizer skill builds, rebuilds or checks an organizer and the
household's home state or one of its other states is in this list, read that state's
file from this skill's folder and use it exactly as the organizer's build reference
describes for a state module (the `std` documents it names are in the organizer's
`structure/state-documents.json`). If no file exists for the tax year, the organizer
adds a placeholder state sheet; say so.

Don't build anything from this skill alone. If the tax-intake-organizer skill isn't
available, tell the person it's needed (tax-intake-organizer-us in Claude's plugin
directory).
