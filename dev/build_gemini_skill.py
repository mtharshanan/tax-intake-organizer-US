#!/usr/bin/env python3
"""Package the Gemini edition of the tax organizer as a .zip to upload to Gemini.

Not shipped with either edition. The Gemini skill is its own instructions in gemini/skill/
plus the shared data and references copied from the Claude plugin at build time, so one
yearly update covers both. Nothing under plugins/ is changed.

  python3 dev/build_gemini_skill.py              # writes dist/tax-intake-organizer-gemini-<version>.zip
  python3 dev/build_gemini_skill.py --out x.zip
  python3 dev/build_gemini_skill.py --check      # build in memory and run the checks only

In the copied structure/ and references/ files, "Claude" becomes "Gemini" (text the
skill writes into the organizer and folder files), except "Claude Code" and "Claude's
plugin directory", which only appear in steps gemini-differences.md replaces.
"""
import argparse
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
GEMINI = os.path.join(ROOT, "gemini", "skill")
TOP = "tax-intake-organizer"          # the zip's main folder; Gemini wants SKILL.md in it
SHARED_DIRS = ["structure", "config", "examples", "references"]
SIZE_LIMIT = 100 * 1024 * 1024        # Gemini: 100 MB for all files of one skill
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
RENAME = [(re.compile(r"\bClaude\b(?! Code)(?!'s plugin)"), "Gemini"),
          (re.compile(r"\bCLAUDE\b"), "GEMINI")]


def version():
    with open(os.path.join(PLUGIN, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
        return json.load(f)["version"]


def years():
    fed = os.path.join(SKILL, "config", "federal")
    return sorted(f[:-5] for f in os.listdir(fed) if re.fullmatch(r"\d{4}\.json", f))


def rename(text):
    for rx, new in RENAME:
        text = rx.sub(new, text)
    return text


def collect():
    """Return {path in zip: bytes}."""
    files = {}
    for d in SHARED_DIRS:
        for dp, _, fs in os.walk(os.path.join(SKILL, d)):
            for f in sorted(fs):
                p = os.path.join(dp, f)
                rel = os.path.relpath(p, SKILL).replace(os.sep, "/")
                with open(p, encoding="utf-8") as fh:
                    text = fh.read()
                if d in ("structure", "references"):
                    text = rename(text)
                files[f"{TOP}/{rel}"] = text.encode("utf-8")
    for dp, _, fs in os.walk(GEMINI):
        for f in sorted(fs):
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, GEMINI).replace(os.sep, "/")
            key = f"{TOP}/{rel}"
            if key in files:
                sys.exit(f"gemini/skill/{rel} would replace a shared file; give it another name")
            with open(p, encoding="utf-8") as fh:
                text = fh.read()
            if rel == "SKILL.md":
                text = text.replace("{{VERSION}}", version()).replace("{{YEARS}}", ", ".join(years()))
            files[key] = text.encode("utf-8")
    with open(os.path.join(ROOT, "LICENSE"), "rb") as fh:
        files[f"{TOP}/LICENSE"] = fh.read()
    return files


def check(files):
    """Problems with the package, as a list of strings."""
    bad = []
    skill = files.get(f"{TOP}/SKILL.md", b"").decode("utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", skill, re.S)
    if not m:
        return ["SKILL.md has no front matter"]
    front = dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
    name = front.get("name", "").strip()
    desc = front.get("description", "").strip()
    if not NAME_RE.match(name):
        bad.append(f"SKILL.md name {name!r} must be lowercase words joined by hyphens")
    if not desc or len(desc) > 1024 or "<" in desc or ">" in desc:
        bad.append("SKILL.md description must be 1-1024 characters without angle brackets")
    if "{{" in skill:
        bad.append("SKILL.md has an unfilled {{...}}")
    # Every file path the Gemini instructions name must be in the package.
    for key in [k for k in files if k.endswith(".md") and k.startswith(f"{TOP}/") and
                (k == f"{TOP}/SKILL.md" or "/gemini-" in k)]:
        text = files[key].decode("utf-8")
        for ref in set(re.findall(r"`((?:references|structure|examples)/[\w./-]+?\.(?:md|json))`", text)):
            if f"{TOP}/{ref}" not in files:
                bad.append(f"{key[len(TOP) + 1:]} names {ref}, which isn't in the package")
    # Text the skill writes into files must not name another assistant.
    for key, data in files.items():
        if "/structure/" in key and re.search(rb"Claude|CLAUDE", data):
            bad.append(f"{key[len(TOP) + 1:]} still names Claude")
    bw = files[f"{TOP}/references/build-workbook.md"].decode("utf-8")
    if "Claude" in bw:
        bad.append("references/build-workbook.md still names Claude")
    for key, data in files.items():
        if key.endswith(".json"):
            try:
                json.loads(data)
            except ValueError as e:
                bad.append(f"{key[len(TOP) + 1:]}: {e}")
        if data.startswith(b"#!") or key.endswith((".py", ".sh")):
            bad.append(f"{key[len(TOP) + 1:]}: no scripts in the Gemini skill")
    total = sum(len(v) for v in files.values())
    if total > SIZE_LIMIT:
        bad.append(f"package is {total / 1e6:.1f} MB, over Gemini's 100 MB")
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
    ap.add_argument("--out")
    ap.add_argument("--check", action="store_true", help="check only, write nothing")
    a = ap.parse_args()
    files = collect()
    bad = check(files)
    for b in bad:
        print("gemini:", b)
    total = sum(len(v) for v in files.values())
    print(f"  gemini skill: {len(files)} files, {total / 1024:.1f} KiB, version {version()}")
    if bad:
        sys.exit(1)
    if a.check:
        return
    out = a.out or os.path.join(ROOT, "dist", f"tax-intake-organizer-gemini-{version()}.zip")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "wb") as f:
        f.write(zip_bytes(files))
    print(f"  wrote {os.path.relpath(out)}")


if __name__ == "__main__":
    main()
