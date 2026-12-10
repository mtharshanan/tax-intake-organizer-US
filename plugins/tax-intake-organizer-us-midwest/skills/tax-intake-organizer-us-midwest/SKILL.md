---
name: tax-intake-organizer-us-midwest
description: State data for the US tax intake organizer (Midwest and Kentucky states: Michigan, Indiana, Ohio, Illinois, Wisconsin, Minnesota, Missouri, Iowa and Kentucky). Use only together with the tax-intake-organizer skill, when it builds, rebuilds or checks a tax organizer for a household that lived or worked in one of these states.
---

# Tax Intake Organizer (US): Midwest States and Kentucky

Data only. This skill holds the state modules for Michigan, Indiana, Ohio, Illinois,
Wisconsin, Minnesota, Missouri, Iowa and Kentucky: one file per state per year,
`config/states/<ST>/<year>.json` in this skill's folder (codes: MI, IN, OH, IL, WI, MN,
MO, IA, KY).

When the tax-intake-organizer skill builds, rebuilds or checks an organizer and the
household's home state or one of its other states is in this list, read that state's
file from this skill's folder and use it exactly as the organizer's build reference
describes for a state module (the `std` documents it names are in the organizer's
`structure/state-documents.json`). If no file exists for the tax year, the organizer
adds a placeholder state sheet; say so.

Don't build anything from this skill alone. If the tax-intake-organizer skill isn't
available, tell the person it's needed (tax-intake-organizer-us in Claude's plugin
directory).
