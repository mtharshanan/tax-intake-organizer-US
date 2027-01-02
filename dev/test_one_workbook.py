#!/usr/bin/env python3
"""Tests for the one-live-workbook rules (build-workbook.md section 8). Not shipped.
run_tests.py runs them; to run only these: python3 dev/test_one_workbook.py

1. Text: no package or plugin tells anyone to convert the organizer to a Google Sheet.
   Lines are joined first, because a phrase can be split across two lines.
2. Workbook: an update and a rebuild, done by the written steps on a local file, keep the
   same file, lose nothing, and never write over a newer version.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_editions as E  # noqa: E402
import build_test_workbook as B  # noqa: E402

from openpyxl import load_workbook  # noqa: E402
from openpyxl.comments import Comment  # noqa: E402

YEAR = 2026
STATE = "CA"
SAVE_AS = re.compile(r"Save as Google Sheets?", re.I)
NEVER = [re.compile(p, re.I) for p in (
    r"works as a Google Sheet", r"converts? to a Google Sheet", r"in a converted Google Sheet",
    r"needs a converted", r"use the new copy", r"conversion on\b", r"prefers a Google Sheet",
    r"rename the old one first", r"Give the new file a new name")]


def text_problems(name, text):
    flat = re.sub(r"\s+", " ", text.replace("*", ""))
    bad = [f"{name}: {m.group(0)!r}" for p in NEVER for m in p.finditer(flat)]
    for m in SAVE_AS.finditer(flat):
        if "Please don't use File > " not in flat[max(0, m.start() - 30):m.start()]:
            bad.append(f"{name}: tells people to {m.group(0)!r}")
    return bad


def all_texts():
    for ed in E.EDITIONS:
        for k, v in E.collect(ed).items():
            yield f"{ed}: {k}", v.decode("utf-8")
    for top in ("plugins", "README.md", *E.EDITIONS):
        p = os.path.join(E.ROOT, top)
        found = [p] if os.path.isfile(p) else [os.path.join(d, f) for d, _, fs in os.walk(p) for f in fs]
        for f in found:
            if f.endswith((".md", ".json", ".txt")):
                with open(f, encoding="utf-8") as fh:
                    yield os.path.relpath(f, E.ROOT), fh.read()


def recalc(path):
    """Recalculate a working copy, with the output in the same folder (section 8 part 5)."""
    d, prof = os.path.dirname(path), tempfile.mkdtemp()
    src = os.path.join(d, "recalc.in.xlsx")
    out = tempfile.mkdtemp(dir=os.path.dirname(d))  # a folder at the same depth keeps relative links
    shutil.copyfile(path, src)
    try:
        subprocess.run(["soffice", f"-env:UserInstallation=file://{prof}", "--headless", "--calc",
                        "--convert-to", "xlsx", "--outdir", out, src],
                       capture_output=True, text=True, timeout=180, check=True)
        os.replace(os.path.join(out, "recalc.in.xlsx"), path)
    finally:
        for p in (prof, out):
            shutil.rmtree(p, ignore_errors=True)
        os.remove(src)


def snapshot(path):
    wb, val = load_workbook(path), load_workbook(path, data_only=True)
    cells = [c for ws in wb for row in ws.iter_rows() for c in row]
    formulas = {(c.parent.title, c.coordinate): c.value for c in cells
                if isinstance(c.value, str) and c.value.startswith("=")}
    return {
        "formulas": formulas,
        "typed": {(c.parent.title, c.coordinate): c.value for c in cells
                  if c.value is not None and (c.parent.title, c.coordinate) not in formulas},
        "results": {k: val[k[0]][k[1]].value for k in formulas},
        "names": {k: v.attr_text for k, v in wb.defined_names.items()},
        "dropdowns": {(ws.title, str(d.sqref), d.formula1) for ws in wb for d in ws.data_validations.dataValidation},
        "colors": {(ws.title, str(r.sqref), len(r.rules)) for ws in wb for r in ws.conditional_formatting},
        "links": {(c.parent.title, c.coordinate): (c.hyperlink.location, c.hyperlink.target) for c in cells if c.hyperlink},
        "comments": {(c.parent.title, c.coordinate): c.comment.text for c in cells if c.comment},
    }


def write_live(live, new, marker):
    """Section 8 part 3: same path, and never over a newer version."""
    if os.stat(live).st_mtime_ns != marker:
        return False
    with open(new, "rb") as src, open(live, "r+b") as dst:
        dst.write(src.read())
        dst.truncate()
    return True


def update(live, work, change):
    """Change a working copy, recalculate it, and return the marker it was read at."""
    marker = os.stat(live).st_mtime_ns
    wb = load_workbook(live)
    change(wb)
    wb.save(work)
    blanks = sum(v is None for v in snapshot(work)["results"].values())
    recalc(work)
    return marker, blanks


def run(fail):
    texts = list(all_texts())
    for name, text in texts:
        for b in text_problems(name, text):
            fail("one workbook: " + b)
    for ed in E.EDITIONS:
        bw = next(t for n, t in texts if n.startswith(f"{ed}: ") and n.endswith("references/build-workbook.md"))
        if "## 8. Updating the live organizer" not in bw:
            fail(f"one workbook: the {ed} package has no section 8")
    # the check itself must catch a phrase split over two lines
    if not text_problems("x", "choose File > Save as\n  Google Sheets, then") or not text_problems("x", "**File > Save as Google\n  Sheets**"):
        fail("one workbook: the text check misses a split phrase")

    root = tempfile.mkdtemp()
    try:
        folder = os.path.join(root, "Tax-2026")
        os.makedirs(folder)
        live = os.path.join(folder, "00 START HERE - Tax Organizer 2026 (Test).xlsx")
        work = os.path.join(folder, "working copy.xlsx")
        B.build(B.all_yes_profile([STATE], YEAR), YEAR, live)
        wb = load_workbook(live)
        fr, ck = wb["Files Received"], wb["Document Checklist"]
        fr["A5"], fr["B5"] = ck["A5"].value, "slip.pdf"
        fr["B5"].hyperlink = "02 Income/slip.pdf"
        ck["F5"] = "my own note"
        wb["Screening"]["C6"].comment = Comment("Preparer: test note", "Preparer")
        wb.save(live)
        recalc(live)
        before, inode = snapshot(live), os.stat(live).st_ino

        # an update
        def tick(w):
            w["Document Checklist"]["E5"] = "Yes"
        marker, blanks = update(live, work, tick)
        if blanks != len(before["formulas"]):
            fail("one workbook: openpyxl kept saved results; section 8 part 5 says it clears them")
        if not write_live(live, work, marker):
            fail("one workbook: update refused with no newer version")
        os.remove(work)
        after = snapshot(live)
        for k in ("formulas", "names", "dropdowns", "colors", "links", "comments"):
            if before[k] != after[k]:
                fail(f"one workbook: an update changed the {k}")
        want = {**before["typed"], ("Document Checklist", "E5"): "Yes"}
        if after["typed"] != want:
            fail("one workbook: an update changed typed cells it shouldn't")
        gone = [k for k, v in before["results"].items() if v is not None and after["results"][k] is None]
        errs = [k for k, v in after["results"].items() if isinstance(v, str) and v.startswith("#")]
        if gone or errs:
            fail(f"one workbook: after an update, results missing {gone[:3]} errors {errs[:3]}")
        if os.stat(live).st_ino != inode or os.listdir(folder) != [os.path.basename(live)]:
            fail("one workbook: an update left a different or an extra file")

        # a helper saves between the read and the write
        def note(w):
            w["Document Checklist"]["F6"] = "assistant"
        marker, _ = update(live, work, note)
        wb = load_workbook(live)
        wb["Document Checklist"]["F7"] = "helper"
        wb.save(live)
        if write_live(live, work, marker):
            fail("one workbook: wrote over a helper's newer version")
        marker, _ = update(live, work, note)
        write_live(live, work, marker)
        os.remove(work)
        ck = load_workbook(live)["Document Checklist"]
        if (ck["F6"].value, ck["F7"].value) != ("assistant", "helper"):
            fail("one workbook: redoing the change lost an entry")

        # a rebuild: backup copy first, new contents into the same file
        backup = live[:-5] + " (before rebuild).xlsx"
        with open(live, "rb") as f:
            old = f.read()
        marker = os.stat(live).st_mtime_ns
        B.build(B.all_yes_profile([STATE], YEAR), YEAR, work)
        shutil.copyfile(live, backup)
        write_live(live, work, marker)
        with open(backup, "rb") as f:
            if f.read() != old:
                fail("one workbook: the rebuild backup isn't the old file")
        if os.stat(live).st_ino != inode:
            fail("one workbook: a rebuild replaced the live file")
    finally:
        shutil.rmtree(root, ignore_errors=True)
    print(f"  one workbook: {len(texts)} texts, update, newer version and rebuild checked")


if __name__ == "__main__":
    problems = []
    run(problems.append)
    for p in problems:
        print("FAIL", p)
    print("All checks passed" if not problems else f"{len(problems)} problem(s)")
    sys.exit(1 if problems else 0)
