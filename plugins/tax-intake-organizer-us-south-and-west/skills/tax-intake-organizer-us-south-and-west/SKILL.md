---
name: tax-intake-organizer-us-south-and-west
description: State data for the US tax intake organizer (South and West states: California, Oregon, Arizona, Colorado, Utah, Idaho, Georgia, North Carolina, South Carolina, Alabama, Mississippi and Louisiana). Use only together with the tax-intake-organizer skill, when it builds, rebuilds or checks a tax organizer for a household that lived or worked in one of these states.
---

# Tax Intake Organizer (US): South and West States

Data only. This skill holds the state modules for California, Oregon, Arizona, Colorado,
Utah, Idaho, Georgia, North Carolina, South Carolina, Alabama, Mississippi and
Louisiana: one JSON file per state per year in this skill's config/states folder, in a
subfolder named by the state code (CA, OR, AZ, CO, UT, ID, GA, NC, SC, AL, MS, LA).

When the tax-intake-organizer skill builds, rebuilds or checks an organizer and the
household's home state or one of its other states is in this list, read that state's
file for the tax year from this skill's folder and use it exactly as that skill's build
reference describes for a state module. If no file exists for the tax year, the
organizer adds a placeholder state sheet; say so.

Don't build anything from this skill alone. If the tax-intake-organizer skill isn't
available, tell the person this pack only works together with Tax Intake Organizer (US).
