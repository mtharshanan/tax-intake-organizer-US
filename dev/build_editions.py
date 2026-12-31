#!/usr/bin/env python3
"""Package the Gemini, Copilot and Agensi editions of the tax organizer as .zip files to upload.

Not shipped with any edition. Each edition is its own instructions in <edition>/skill/
plus the shared data and references copied from the Claude plugin at build time, so one
yearly update covers every edition. Nothing under plugins/ is changed.

  python3 dev/build_editions.py                  # writes dist/tax-intake-organizer-<edition>-<version>.zip for each
  python3 dev/build_editions.py copilot          # one edition
  python3 dev/build_editions.py gemini --out x.zip
  python3 dev/build_editions.py agensi           # any assistant that loads skills from agensi.io
  python3 dev/build_editions.py --check          # build in memory and run the checks only

In the copied structure/ and references/ files, "Claude" becomes the edition's assistant
name (text the skill writes into the organizer and folder files), except "Claude Code"
and "Claude's plugin directory", which only appear in steps <edition>-differences.md
replaces. The Agensi edition runs in many assistants, so there "Claude" becomes "your
assistant" ("Your assistant" at the start of a sentence) and "[Claude: ...]" notes become
"[Assistant: ...]".
"""
import argparse
import glob
import io
import json
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
PLUGIN = os.path.join(ROOT, "plugins", "tax-intake-organizer-us")
SKILL = os.path.join(PLUGIN, "skills", "tax-intake-organizer")
SHARED_DIRS = ["structure", "config", "examples", "references"]
# The Expenses Review add-on (a separate Claude plugin) goes into every edition's one skill.
EXPENSES = os.path.join(ROOT, "plugins", "tax-expenses-review-us", "skills",
                        "tax-expenses-review-us")
EXPENSES_DIRS = ["structure", "references"]
# The core Claude plugin holds only WA and the no-income-tax states; the regional
# modules live in state-modules/<region>/ (the directory's text limit). The editions have
# no such limit, so they get every state in one skill, in config/states/.
STATE_DIRS = sorted(glob.glob(os.path.join(ROOT, "state-modules", "*")))
# Text in the shared references about states the edition doesn't hold.
PACK_TEXT = [(" exists in this skill's folder, or in the state\n     pack's skill folder for that state (SKILL file, \"State sections\"): use it.",
              " exists: use it.")]
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MB = 1024 * 1024

# What each assistant's skill upload accepts.
EDITIONS = {
    # Gemini app > Customize > Skills: SKILL.md in the zip's main folder, 100 MB a skill.
    "gemini": {
        "assistant": "Gemini",
        "top": "tax-intake-organizer/",
        "license": "LICENSE",
        "size_limit": 100 * MB,
    },
    # Microsoft Copilot (Agents > Upload skill, and Cowork's skill install): SKILL.md at
    # the zip's root (no main folder), listed file types only, paths at most 3 levels
    # deep counting the file itself, and for a personal skill at most 20 files besides
    # SKILL.md. So the state files are merged into one config/states-<year>.json per
    # year, keyed by state code (and "no_income_tax"), and the copied text says so.
    "copilot": {
        "assistant": "Copilot",
        "top": "",
        "license": "LICENSE.txt",
        "size_limit": 50 * MB,
        "file_limit": 25 * MB,
        "max_files": 21,
        "max_depth": 3,
        "merge_states": True,
        "move": [("`config/states/<ST>/<year>.json`", "`config/states-<year>.json` (its `<ST>` entry)"),
                 ("`config/states/no_income_tax/<year>.json`",
                  "`config/states-<year>.json` (its `no_income_tax` entry)")],
        "extensions": (".json", ".md", ".txt"),
    },
    # Agensi.io marketplace (agensi.io/docs/packaging): one zip, SKILL.md at the top of
    # its folder (one wrapping folder is fine), name in the front matter, text files
    # only, no executables or bundled dependencies, 50 MB by website upload. The
    # buyer's assistant receives SKILL.md plus up to 200 other text files, within
    # 6 million characters per listing. Buyers use Claude, ChatGPT, Claude Code, Codex,
    # Cursor, Muse and others, so text written into files names no assistant.
    "agensi": {
        "assistant": "your assistant",
        "note_tag": "Assistant",
        "fixes": [("IF YOU USE YOUR ASSISTANT", "IF YOU USE AN AI ASSISTANT"),
                  ("With the same tax organizer in your assistant,",
                   "With the same tax organizer in your AI assistant,")],
        "top": "tax-intake-organizer/",
        "license": "LICENSE.txt",
        "size_limit": 50 * MB,
        "max_files": 201,
        "max_chars": 6_000_000,
        "extensions": (".json", ".md", ".txt"),
    },
}


def version():
    """The newest of the core and Expenses Review plugin versions: an edition holds both."""
    vs = []
    for p in (PLUGIN, os.path.join(EXPENSES, "..", "..")):
        with open(os.path.join(p, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            vs.append(json.load(f)["version"])
    return max(vs, key=lambda v: tuple(int(x) for x in v.split(".")))


def years():
    fed = os.path.join(SKILL, "config", "federal")
    return sorted(f[:-5] for f in os.listdir(fed) if re.fullmatch(r"\d{4}\.json", f))


def rename(text, name, note_tag=None):
    if note_tag:
        text = text.replace("[Claude:", f"[{note_tag}:")
    cap = name[0].upper() + name[1:]

    def sub(m):
        before = m.string[:m.start()].rstrip()
        return cap if not before or before[-1] in '.!?:"(`-|#*' else name

    text = re.sub(r"\bClaude\b(?! Code)(?!'s plugin)", sub, text)
    return re.sub(r"\bCLAUDE\b", name.upper(), text)


def move(text, ed):
    for old, new in ed.get("fixes", []):
        text = text.replace(old, new)
    for old, new in ed.get("move", []):
        text = text.replace(old, new)
    return text


def collect(edition):
    """Return {path in zip: bytes}."""
    ed = EDITIONS[edition]
    top, own = ed["top"], os.path.join(ROOT, edition, "skill")
    files = {}
    for base, d, prefix in ([(SKILL, d, "") for d in SHARED_DIRS]
                            + [(EXPENSES, d, "") for d in EXPENSES_DIRS]
                            + [(s, "", "config/states/") for s in STATE_DIRS]):
        for dp, _, fs in os.walk(os.path.join(base, d)):
            for f in sorted(fs):
                p = os.path.join(dp, f)
                rel = prefix + os.path.relpath(p, base).replace(os.sep, "/")
                if top + rel in files:
                    sys.exit(f"{rel} is in the core skill and state-modules/")
                with open(p, encoding="utf-8") as fh:
                    text = fh.read()
                if d in ("structure", "references"):
                    for a, b in PACK_TEXT:
                        text = text.replace(a, b)
                    text = move(rename(text, ed["assistant"], ed.get("note_tag")), ed)
                files[top + rel] = text.encode("utf-8")
    for dp, _, fs in os.walk(own):
        for f in sorted(fs):
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, own).replace(os.sep, "/")
            if top + rel in files:
                sys.exit(f"{edition}/skill/{rel} would replace a shared file; give it another name")
            with open(p, encoding="utf-8") as fh:
                text = fh.read()
            if rel == "SKILL.md":
                text = text.replace("{{VERSION}}", version()).replace("{{YEARS}}", ", ".join(years()))
            text = move(text, ed)
            files[top + rel] = text.encode("utf-8")
    if ed.get("merge_states"):
        merged = {}
        for key in [k for k in files if k.startswith(top + "config/states/")]:
            if not key.endswith(".json"):
                files.pop(key)  # the folder's README; says what each state file is
                continue
            code, year = key[len(top + "config/states/"):].split("/")
            merged.setdefault(year[:-5], {})[code] = json.loads(files.pop(key))
        for year, states in merged.items():
            files[f"{top}config/states-{year}.json"] = (
                json.dumps(states, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
    with open(os.path.join(ROOT, "LICENSE"), "rb") as fh:
        files[top + ed["license"]] = fh.read()
    return files


def check(edition, files):
    """Problems with the package, as a list of strings."""
    ed = EDITIONS[edition]
    top, who = ed["top"], ed["assistant"]
    bad = []
    skill = files.get(top + "SKILL.md", b"").decode("utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", skill, re.S)
    if not m:
        return ["SKILL.md has no front matter"]
    front = dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
    name = front.get("name", "").strip()
    desc = front.get("description", "").strip()
    if not NAME_RE.match(name) or len(name) > 64:
        bad.append(f"SKILL.md name {name!r} must be lowercase words joined by hyphens, at most 64")
    if not desc or len(desc) > 1024 or "<" in desc or ">" in desc:
        bad.append("SKILL.md description must be 1-1024 characters without angle brackets")
    if "{{" in skill:
        bad.append("SKILL.md has an unfilled {{...}}")
    if len(skill) > 20000:
        bad.append(f"SKILL.md is {len(skill)} characters; keep it under 20,000")
    # Every file path the edition's own instructions name must be in the package.
    own = os.path.join(ROOT, edition, "skill")
    own_keys = {top + os.path.relpath(os.path.join(dp, f), own).replace(os.sep, "/")
                for dp, _, fs in os.walk(own) for f in fs}
    for key in [k for k in files if k.endswith(".md") and k in own_keys]:
        text = files[key].decode("utf-8")
        for ref in set(re.findall(r"`((?:references|structure|examples)/[\w./-]+?\.(?:md|json))`", text)):
            if top + ref not in files:
                bad.append(f"{key[len(top):]} names {ref}, which isn't in the package")
    # Text the skill writes into files must not name another assistant.
    for key, data in files.items():
        if "/structure/" in "/" + key and re.search(rb"Claude|CLAUDE", data):
            bad.append(f"{key[len(top):]} still names Claude")
    if "Claude" in files[top + "references/build-workbook.md"].decode("utf-8"):
        bad.append("references/build-workbook.md still names Claude")
    for other in EDITIONS.values():
        if other["assistant"] != who and other["assistant"][0].isupper() and re.search(rf"\b{other['assistant']}\b", skill):
            bad.append(f"SKILL.md names {other['assistant']}")
    for key, data in files.items():
        rel = key[len(top):]
        if key.endswith(".json"):
            try:
                json.loads(data)
            except ValueError as e:
                bad.append(f"{rel}: {e}")
        if data.startswith(b"#!") or key.endswith((".py", ".sh")):
            bad.append(f"{rel}: no scripts in the {who} skill")
        if "extensions" in ed and not key.endswith(ed["extensions"]):
            bad.append(f"{rel}: {who} doesn't take this file type")
        if "file_limit" in ed and len(data) > ed["file_limit"]:
            bad.append(f"{rel} is over {ed['file_limit'] // MB} MB")
        if "max_depth" in ed and rel.count("/") + 1 > ed["max_depth"]:
            bad.append(f"{rel} is nested more than {ed['max_depth']} levels deep")
        if ed.get("merge_states") and (rel.startswith("config/states/") or (
                key.endswith(".md") and "config/states/" in data.decode("utf-8"))):
            bad.append(f"{rel} still uses config/states/")
    chars = sum(len(v.decode("utf-8")) for v in files.values())
    if chars > ed.get("max_chars", chars):
        bad.append(f"{chars:,} characters, over {who}'s {ed['max_chars']:,}")
    if len(files) > ed.get("max_files", len(files)):
        bad.append(f"{len(files)} files, over {who}'s {ed['max_files']}")
    total = sum(len(v) for v in files.values())
    if total > ed["size_limit"]:
        bad.append(f"package is {total / MB:.1f} MB, over {who}'s {ed['size_limit'] // MB} MB")
    return bad


def zip_bytes(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for key in sorted(files):
            info = zipfile.ZipInfo(key, date_time=(2026, 1, 1, 0, 0, 0))  # same bytes every build
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, files[key])
    return buf.getvalue()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("editions", nargs="*", help="gemini, copilot, agensi (default: all)")
    ap.add_argument("--out", help="zip path (one edition only)")
    ap.add_argument("--check", action="store_true", help="check only, write nothing")
    a = ap.parse_args()
    editions = a.editions or list(EDITIONS)
    for e in editions:
        if e not in EDITIONS:
            ap.error(f"unknown edition {e!r}; use {', '.join(EDITIONS)}")
    if a.out and len(editions) != 1:
        ap.error("--out needs exactly one edition")
    failed = False
    for edition in editions:
        files = collect(edition)
        bad = check(edition, files)
        for b in bad:
            print(f"{edition}:", b)
        total = sum(len(v) for v in files.values())
        print(f"  {edition} skill: {len(files)} files, {total / 1024:.1f} KiB, version {version()}")
        if bad:
            failed = True
            continue
        if a.check:
            continue
        out = a.out or os.path.join(ROOT, "dist", f"tax-intake-organizer-{edition}{'-US' if edition == 'agensi' else ''}-{version()}.zip")
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "wb") as f:
            f.write(zip_bytes(files))
        print(f"  wrote {os.path.relpath(out)}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
