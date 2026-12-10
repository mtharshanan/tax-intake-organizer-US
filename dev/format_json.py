#!/usr/bin/env python3
"""Reformat the plugin's JSON data files to the compact layout (one leaf object per line,
no indentation) that keeps the plugin under the directory's 500 KiB limit.

    python3 dev/format_json.py           # rewrite every file
    python3 dev/format_json.py --check   # list files that need it, exit 1 if any
"""
import glob
import json
import os
import sys

SKILL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugins",
                     "tax-intake-organizer-us", "skills", "tax-intake-organizer")


def _c(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":"))


def _leaf(o):
    vals = o.values() if isinstance(o, dict) else o
    return all(not isinstance(v, dict) and not (isinstance(v, list) and any(isinstance(x, (dict, list)) for x in v))
               for v in vals)


def _f(o):
    if not isinstance(o, (dict, list)) or _leaf(o):
        return _c(o)
    if isinstance(o, dict):
        return "{\n" + ",\n".join(json.dumps(k, ensure_ascii=False) + ":" + _f(v) for k, v in o.items()) + "\n}"
    return "[\n" + ",\n".join(_f(v) for v in o) + "\n]"


def fmt(o):
    return _f(o) + "\n"


def files():
    packs = glob.glob(os.path.join(SKILL, "..", "..", "..", "tax-intake-organizer-us-*", "skills", "*"))
    return sorted(p for root in [SKILL] + packs
                  for p in glob.glob(os.path.join(root, "**", "*.json"), recursive=True))


def main():
    check = "--check" in sys.argv
    bad = []
    for p in files():
        with open(p, encoding="utf-8") as fh:
            s = fh.read()
        out = fmt(json.loads(s))
        if s != out:
            bad.append(os.path.relpath(p, SKILL))
            if not check:
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(out)
    for b in bad:
        print(("needs formatting: " if check else "reformatted: ") + b)
    sys.exit(1 if check and bad else 0)


if __name__ == "__main__":
    main()
