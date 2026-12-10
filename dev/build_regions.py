#!/usr/bin/env python3
"""Generate the state-pack plugins from state-modules/.

Not shipped. The plugin directory refuses a plugin with too much text to check (a
302 kB core-plus-region edition was refused; the 175 kB core passed), so the Claude
plugin comes as:

  plugins/tax-intake-organizer-us/            core: federal, WA, no-income-tax states
  plugins/tax-intake-organizer-us-<region>/   data-only state pack (generated)

Edit state-modules/<region>/<ST>/<year>.json, then run this script. Never edit a pack by
hand: run_tests.py fails when one is out of date.

  python3 dev/build_regions.py           # rewrite plugins/tax-intake-organizer-us-<region>/
  python3 dev/build_regions.py --check   # exit 1 if any state pack is out of date
"""
import argparse
import json
import os
import shutil
import textwrap
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
CORE = os.path.join(ROOT, "plugins", "tax-intake-organizer-us")
STATES = os.path.join(ROOT, "state-modules")

NAMES = {
    "NY": "New York", "NJ": "New Jersey", "CT": "Connecticut", "PA": "Pennsylvania",
    "MA": "Massachusetts", "MD": "Maryland", "VA": "Virginia", "DC": "the District of Columbia",
    "MI": "Michigan", "IN": "Indiana", "OH": "Ohio", "IL": "Illinois", "WI": "Wisconsin",
    "MN": "Minnesota", "MO": "Missouri", "IA": "Iowa", "KY": "Kentucky",
    "CA": "California", "OR": "Oregon", "AZ": "Arizona", "CO": "Colorado", "UT": "Utah",
    "ID": "Idaho", "GA": "Georgia", "NC": "North Carolina", "SC": "South Carolina",
    "AL": "Alabama", "MS": "Mississippi", "LA": "Louisiana",
}
REGIONS = {
    "northeast": ("Northeast and Mid-Atlantic", ["NY", "NJ", "CT", "PA", "MA", "MD", "VA", "DC"]),
    "midwest": ("Midwest and Kentucky", ["MI", "IN", "OH", "IL", "WI", "MN", "MO", "IA", "KY"]),
    "south-and-west": ("South and West",
                       ["CA", "OR", "AZ", "CO", "UT", "ID", "GA", "NC", "SC", "AL", "MS", "LA"]),
}


DISPLAY = {"northeast": "Northeast and Mid-Atlantic States",
           "midwest": "Midwest States and Kentucky",
           "south-and-west": "South and West States"}


def plugin_name(region):
    return f"tax-intake-organizer-us-{region}"


def words(codes):
    n = [NAMES[c] for c in codes]
    return ", ".join(n[:-1]) + " and " + n[-1]


def state_codes_on_disk(region):
    d = os.path.join(STATES, region)
    return sorted(x for x in os.listdir(d) if os.path.isdir(os.path.join(d, x)))


def build(region):
    """Return {relative path: bytes} for one state pack: a data-only plugin whose skill
    holds the region's config/states/<ST>/<year>.json for the core organizer to read."""
    label, codes = REGIONS[region]
    on_disk = state_codes_on_disk(region)
    if on_disk != sorted(codes):
        sys.exit(f"build_regions: state-modules/{region} has {on_disk}, expected {sorted(codes)}")
    name = plugin_name(region)
    skill_dir = f"skills/{name}"
    states = words(codes)
    files = {}
    for st in codes:
        for dp, _, fs in os.walk(os.path.join(STATES, region, st)):
            for f in sorted(fs):
                p = os.path.join(dp, f)
                rel = f"{skill_dir}/config/states/" + os.path.relpath(
                    p, os.path.join(STATES, region)).replace(os.sep, "/")
                with open(p, "rb") as fh:
                    files[rel] = fh.read()
    with open(os.path.join(CORE, "LICENSE"), "rb") as fh:
        files["LICENSE"] = fh.read()
    with open(os.path.join(CORE, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
        core = json.load(fh)
    pj = {
        "name": name,
        "displayName": f"Tax Intake Organizer (US): {DISPLAY[region]}",
        "description": (f"State pack for the Tax Intake Organizer (US): adds the {label} state "
                        f"modules ({states}) so the organizer builds each state's sheet, screening "
                        "questions, document checklist and reference values. Use it together "
                        "with the tax-intake-organizer-us plugin."),
        "version": core["version"],
        "author": core["author"],
        "license": core["license"],
        "keywords": ["tax", "tax-organizer", "state-tax"]
                    + [NAMES[c].replace("the ", "").lower().replace(" ", "-") for c in codes],
    }
    files[".claude-plugin/plugin.json"] = (json.dumps(pj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    intro = textwrap.fill(f"State pack for the Tax Intake Organizer (US). It holds the state "
                          f"modules for {states}.", 88)
    files["README.md"] = (f"# Tax Intake Organizer (US): {DISPLAY[region]}\n\n{intro}\n\n"
                          "It does nothing on its own: use it with the tax-intake-organizer-us plugin, which builds\n"
                          "the organizer and reads these state files when the household lives or works in one of\n"
                          "these states. Both are listed in Claude's plugin directory.\n").encode("utf-8")
    body = textwrap.fill(f"Data only. This skill holds the state modules for {states}: one file per "
                         f"state per year, `config/states/<ST>/<year>.json` in this skill's folder "
                         f"(codes: {', '.join(codes)}).", 88)
    files[f"{skill_dir}/SKILL.md"] = f"""---
name: {name}
description: State data for the US tax intake organizer ({label} states: {states}). Use only together with the tax-intake-organizer skill, when it builds, rebuilds or checks a tax organizer for a household that lived or worked in one of these states.
---

# Tax Intake Organizer (US): {DISPLAY[region]}

{body}

When the tax-intake-organizer skill builds, rebuilds or checks an organizer and the
household's home state or one of its other states is in this list, read that state's
file from this skill's folder and use it exactly as the organizer's build reference
describes for a state module (the `std` documents it names are in the organizer's
`structure/state-documents.json`). If no file exists for the tax year, the organizer
adds a placeholder state sheet; say so.

Don't build anything from this skill alone. If the tax-intake-organizer skill isn't
available, tell the person it's needed (tax-intake-organizer-us in Claude's plugin
directory).
""".encode("utf-8")
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    stale = []
    for region in REGIONS:
        files = build(region)
        out = os.path.join(ROOT, "plugins", plugin_name(region))
        current = {}
        if os.path.isdir(out):
            for dp, _, fs in os.walk(out):
                for f in fs:
                    p = os.path.join(dp, f)
                    with open(p, "rb") as fh:
                        current[os.path.relpath(p, out).replace(os.sep, "/")] = fh.read()
        if current == files:
            continue
        if a.check:
            stale.append(plugin_name(region))
            continue
        shutil.rmtree(out, ignore_errors=True)
        for rel, data in files.items():
            p = os.path.join(out, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as fh:
                fh.write(data)
        print(f"  wrote plugins/{plugin_name(region)} ({len(files)} files)")
    if stale:
        print("  out of date (run dev/build_regions.py): " + ", ".join(stale))
        sys.exit(1)


if __name__ == "__main__":
    main()
