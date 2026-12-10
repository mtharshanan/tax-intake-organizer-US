#!/usr/bin/env python3
"""Generate the regional editions of the Claude plugin from the core plugin and state-modules/.

Not shipped. The plugin directory refuses a plugin with too much text to check, so the
Claude plugin comes as:

  plugins/tax-intake-organizer-us/            core: federal, WA, no-income-tax states
  plugins/tax-intake-organizer-us-<region>/   core + that region's states (generated)

Edit the core plugin and state-modules/<region>/<ST>/<year>.json, then run this script.
Never edit a regional plugin by hand: run_tests.py fails when one is out of date.

  python3 dev/build_regions.py           # rewrite plugins/tax-intake-organizer-us-<region>/
  python3 dev/build_regions.py --check   # exit 1 if any regional plugin is out of date
"""
import argparse
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
CORE = os.path.join(ROOT, "plugins", "tax-intake-organizer-us")
CORE_SKILL_DIR = os.path.join("skills", "tax-intake-organizer")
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


def replace_once(text, old, new, where):
    if text.count(old) != 1:
        sys.exit(f"build_regions: expected one {old[:50]!r} in {where}")
    return text.replace(old, new)


def regional_state_sections(region):
    label, codes = REGIONS[region]
    others = "\n".join(f"  - **{plugin_name(r)}**: {', '.join(REGIONS[r][1])}"
                       for r in REGIONS if r != region)
    return f"""- **State sections** are one file per state per year, `config/states/<ST>/<year>.json`.
  This edition holds the {label} states, WA (capital gains tax only) and
  `config/states/no_income_tax/<year>.json` (no state sheet, only a note). Its
  regional states: {", ".join(codes)}.
  The other 2026 modules are in the other regional editions of this organizer:
{others}

  For a state with no file here (someone who moved or worked in another region), use the
  regional edition that has it if it's available; otherwise tell the person which one to
  add from Claude's plugin directory. If they'd rather go on now, build with a placeholder
  state sheet and offer a rebuild later. A state in no edition also gets a placeholder
  sheet; say so. PA, MI, IN, OH, MD, MO, KY, OR and AL sheets also collect local tax.

"""


def build(region):
    """Return {relative path: bytes} for one regional plugin."""
    label, codes = REGIONS[region]
    on_disk = state_codes_on_disk(region)
    if on_disk != sorted(codes):
        sys.exit(f"build_regions: state-modules/{region} has {on_disk}, expected {sorted(codes)}")
    name = plugin_name(region)
    skill_dir = os.path.join("skills", name)
    files = {}
    for dp, _, fs in os.walk(CORE):
        for f in sorted(fs):
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, CORE)
            if rel.startswith(CORE_SKILL_DIR + os.sep):
                rel = os.path.join(skill_dir, rel[len(CORE_SKILL_DIR) + 1:])
            with open(p, "rb") as fh:
                files[rel.replace(os.sep, "/")] = fh.read()
    for st in codes:
        for dp, _, fs in os.walk(os.path.join(STATES, region, st)):
            for f in sorted(fs):
                p = os.path.join(dp, f)
                rel = os.path.join(skill_dir, "config", "states",
                                   os.path.relpath(p, os.path.join(STATES, region)))
                with open(p, "rb") as fh:
                    files[rel.replace(os.sep, "/")] = fh.read()

    sk = f"{skill_dir}/SKILL.md".replace(os.sep, "/")
    s = files[sk].decode("utf-8")
    s = replace_once(s, "\nname: tax-intake-organizer\n", f"\nname: {name}\n", "SKILL")
    s = replace_once(s, "\ndescription: Build a personalized tax organizer",
                     f"\ndescription: {label} edition, with state sections for "
                     f"{', '.join(codes)}. Build a personalized tax organizer", "SKILL")
    s = replace_once(s, " against the checklist (received, missing, misplaced, duplicates),",
                     " against the checklist,", "SKILL")
    s = replace_once(s, "tax organizer (intake workbook) in Excel", "tax organizer in Excel", "SKILL")
    s = replace_once(s, "# Tax Intake Organizer\n",
                     f"# Tax Intake Organizer ({label} edition)\n", "SKILL")
    a, b = s.index("- **State sections**"), s.index("## Step 1")
    s = s[:a] + regional_state_sections(region) + s[b:]
    files[sk] = s.encode("utf-8")

    h = f"{skill_dir}/references/helpers.md".replace(os.sep, "/")
    files[h] = replace_once(files[h].decode("utf-8"), "add the tax-intake-organizer-us plugin",
                            f"add the {name} plugin", "helpers").encode("utf-8")

    r = f"{skill_dir}/config/states/README.md".replace(os.sep, "/")
    files[r] = (f"State modules for this edition: {', '.join(codes)}, and WA (capital gains tax\n"
                "only). no_income_tax/<year>.json lists states with no income tax (no sheet, only a\n"
                "note). See the SKILL file, \"State sections\", for the other regional editions.\n"
                ).encode("utf-8")

    pj = json.loads(files[".claude-plugin/plugin.json"])
    out = {}
    for k, v in pj.items():
        if k == "name":
            v = name
        elif k == "displayName":
            v = f"Tax Intake Organizer (US): {DISPLAY[region]}"
        elif k == "description":
            v = (f"{label} edition: the full Tax Intake Organizer (US) with the state sections "
                 f"for {words(codes)}. " + v)
        elif k == "keywords":
            v = v + [NAMES[c].replace("the ", "").lower().replace(" ", "-") for c in codes]
        out[k] = v
    files[".claude-plugin/plugin.json"] = (json.dumps(out, indent=2, ensure_ascii=False) + "\n").encode("utf-8")

    files["README.md"] = f"""# Tax Intake Organizer (US): {label} edition

Builds a personalized Excel tax organizer and document checklist for federal and state
returns, with the state sections for {words(codes)}, and optionally sets up and checks a
Tax folder in Google Drive, OneDrive, Dropbox, Box, iCloud Drive, or a local folder.

It is listed in Claude's plugin directory, with an edition for each region and a core
edition for states with no income tax. The full description, usage notes and privacy
policy are on the plugin's homepage, listed in its directory entry.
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
