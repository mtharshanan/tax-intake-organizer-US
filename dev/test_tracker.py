#!/usr/bin/env python3
"""Behavior tests for the forms tracker, the HSA Ledger, last year's forms, the folder
check and rebuilds. Not shipped. run_tests.py runs them; to run only these:

  python3 dev/test_tracker.py
  python3 dev/test_tracker.py --make-fixture OLD_CHECKOUT dev/fixtures/filled-vX.xlsx

The plugin has no scripts: Claude follows build-workbook.md and document-folder.md. The
rebuild and folder check here follow those same written rules, so a rule that can't work
on a real workbook fails here first. dev/fixtures/ holds filled-in organizers built by
older versions (fictional data), used to test rebuilding with this one.
"""
import argparse
import concurrent.futures as cf
import copy
import datetime as dt
import glob
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_test_workbook as B  # noqa: E402

from openpyxl import load_workbook  # noqa: E402
from openpyxl.comments import Comment  # noqa: E402

YEAR = 2026
INPUT = "FFF2CC"
FIXTURES = os.path.join(HERE, "fixtures")
BEFORE, MID, AFTER = "DATE(2027,1,10)", "DATE(2027,2,10)", "DATE(2027,7,1)"


# ---------------------------------------------------------------- helpers
def recalc(path):
    """Recalculate in LibreOffice with its own profile, so calls can run side by side."""
    out, prof = tempfile.mkdtemp(), tempfile.mkdtemp()
    try:
        r = subprocess.run(["soffice", f"-env:UserInstallation=file://{prof}", "--headless", "--calc",
                            "--convert-to", "xlsx", "--outdir", out, path],
                           capture_output=True, text=True, timeout=180)
        res = os.path.join(out, os.path.basename(path))
        if not os.path.exists(res):
            raise RuntimeError(f"recalc failed: {r.stderr[-300:]}")
        return load_workbook(res, data_only=True)
    finally:
        shutil.rmtree(prof, ignore_errors=True)
        shutil.rmtree(out, ignore_errors=True)


def is_input(c):
    return c.fill is not None and c.fill.fill_type == "solid" and str(c.fill.fgColor.rgb)[-6:] == INPUT


def header_cols(ws, row=4):
    return {c.value: c.column for c in ws[row] if c.value}


def rows_by_doc(ws):
    h = header_cols(ws)
    return {ws.cell(r, 1).value: {k: ws.cell(r, c).value for k, c in h.items()} | {"row": r}
            for r in range(5, ws.max_row + 1) if ws.cell(r, 1).value}


def progress(ws):
    return {str(r[0].value).strip(): r[1].value for r in ws.iter_rows(min_col=1, max_col=2) if r[0].value}


def set_have(wb, **have):
    """have: a word of the document name -> Have it? value."""
    ws = wb["Document Checklist"]
    for doc, v in have["docs"].items():
        ws.cell(rows_by_doc(ws)[doc]["row"], 5).value = v


def profile(**kw):
    p = copy.deepcopy(B.load("examples/sample-profile.json"))
    p.pop("last_year_forms", None)
    p["answers"].update(kw.pop("answers", {}))
    p.update(kw)
    return p


# ---------------------------------------------------------------- folder check (document-folder.md Step D)
def words_in(words, name):
    return [w for w in words if re.search(rf"(?<![a-z0-9]){re.escape(w)}(?![a-z0-9])", name.lower())]


def unclear(files, docs, payers=()):
    """Step D.2 "Ask about unclear names". files: {relative path: size}; payers: documents with a
    `Last year:` list. Returns {path: set of "what", "who", "version"}."""
    cfg = B.load("structure/folders.json")
    lists, comb = cfg["unclear_names"], cfg["combined_forms"]["keywords"]
    folder = {f["id"]: f["name"] for f in cfg["folders"]}
    by_doc = {d["doc"]: d for d in docs}
    stem = {f: os.path.splitext(os.path.basename(f))[0] for f in files}
    got = {f: B.recognise(s, docs, comb) for f, s in stem.items()}
    out = {}

    def base(s):
        s = re.sub(r"(\s*\(\d+\)|[\s_-]*copy(\s*\d+)?)$", "", s.lower())
        for w in lists["corrected"][:-1] + lists["maybe_corrected"]:
            s = re.sub(rf"(?<![a-z0-9]){w}(?![a-z0-9])", "", s)
        return B.compact(s)

    for f, s in stem.items():
        ask = out.setdefault(f, set())
        hits = [(B.compact(k), d["doc"], k) for d in docs for k in d.get("match", []) if B.in_name(k, s)]
        combined = any(B.in_name(k, s) for k in comb)
        forms = [(k, d) for k, d, _ in hits if re.search(r"\d", k)]
        if not got[f]:
            ask.add("what")
        elif not combined:
            vague = all(raw in lists["vague_words"] for _, _, raw in hits)
            if vague and os.path.dirname(f) != folder[by_doc[got[f][0]]["folder"]]:
                ask.add("what")
            if any(d != e and k not in j and j not in k for k, d in forms for j, e in forms):
                ask.add("what")
        for d in got[f]:
            if any(base(s) == B.compact(k) for k in by_doc[d]["match"]) and \
                    (d in payers or any(d in got[g] and base(stem[g]) != base(s) for g in files if g != f)):
                ask.add("who")
        if not words_in(lists["corrected"], s) and (
                words_in(lists["maybe_corrected"], s)
                or any(base(stem[g]) == base(s) and files[g] != files[f] and got[f]
                       and not words_in(lists["corrected"], stem[g]) for g in files if g != f)):
            ask.add("version")
    return {f: a for f, a in out.items() if a}


def folder_check(wb, files, docs, today, said=None, replaced=None):
    """files: relative paths; said: {file: [documents]} the person answered; replaced: {older file:
    corrected file}. Returns {doc: [files]}, [unrecognised], {doc: "n of m"}."""
    said, replaced = said or {}, replaced or {}
    comb = B.load("structure/folders.json")["combined_forms"]["keywords"]
    ws, found, unknown, partial = wb["Document Checklist"], {}, [], {}
    for f in files:
        got = said.get(f) or B.recognise(os.path.splitext(os.path.basename(f))[0], docs, comb)
        for d in got:
            found.setdefault(d, []).append(f)
        if not got:
            unknown.append(f)
    for doc, row in rows_by_doc(ws).items():
        if doc not in found:
            continue
        n, notes = len([f for f in found[doc] if f not in replaced]), row["Notes"]
        payers = [p for p in (notes or "").removeprefix("Last year:").split(";") if p.strip()] \
            if (notes or "").startswith("Last year:") else []
        if n < len(payers):
            partial[doc] = f"{n} of {len(payers)}"
            continue
        if row["Have it?"] in (None, "No", "Requested"):
            ws.cell(row["row"], 5).value = "Yes"
            if not notes:
                ws.cell(row["row"], 6).value = f"Found {n} file(s) in Tax folder"
    fr = wb["Files Received"]
    fr["A3"] = f"Folder last checked: {today}"
    r = 5
    for f in files:
        for doc in [d for d, fs in found.items() if f in fs] or ["Not on checklist"]:
            for c, v in enumerate((doc, os.path.basename(f), os.path.dirname(f) or "(top of Tax folder)"), 1):
                fr.cell(r, c).value = v
            fr.cell(r, 2).hyperlink = f
            if f in replaced:
                fr.cell(r, 5).value = f"[Claude: replaced by {os.path.basename(replaced[f])}]"
            r += 1
    return found, unknown, partial


# ---------------------------------------------------------------- rebuild (build-workbook.md section 7)
def norm(t):
    t = re.sub(r"\$?\d[\d,.]*%?", " ", str(t).lower())
    return " ".join(re.sub(r"[^a-z ]", " ", t).split())


def table_rows(ws, names):
    """(header row, first row, last row) of the table with these headers, or None."""
    for r in range(1, ws.max_row + 1):
        if [ws.cell(r, k).value for k in range(1, len(names) + 1)] == names:
            last = r
            while last < ws.max_row and any(is_input(ws.cell(last + 1, k)) for k in range(1, len(names) + 1)):
                last += 1
            return r, r + 1, last
    return None


def layout(ws):
    """Column A labels (not what the person typed) and used size."""
    return ([None if is_input(c) else c.value for c in ws["A"]], ws.max_row, ws.max_column)


def same_layout(a, b):
    """Same size, and the same labels in the same rows. A label that was only reworded
    (most of its words shared) counts as the same."""
    (la, *sa), (lb, *sb) = a, b
    if sa != sb or len(la) != len(lb):
        return False
    for x, y in zip(la, lb):
        if x == y:
            continue
        if not x or not y:
            return False
        wx, wy = set(norm(x).split()), set(norm(y).split())
        if len(wx & wy) < 0.7 * min(len(wx), len(wy)):
            return False
    return True


def rebuild(old_path, base, out, today="TODAY()"):
    old = load_workbook(old_path)
    p = {k: base[k] for k in ("household_name", "state", "other_states") if k in base}
    mods, _ = B.load_modules(YEAR, [s for s in [p.get("state")] + p.get("other_states", []) if s])
    qs, sheets, _ = B.merge(B.load(f"config/federal/{YEAR}.json"), mods)
    ph = B.build_placeholders(B.load(f"config/federal/{YEAR}.json"), mods)
    byq = {norm(B.fill(q["q"], ph)): q for q in qs}
    p["answers"], p["counts"], p["rows"] = {}, {}, {}
    scr = old["Screening"]
    h = header_cols(scr)
    # Each answer cell is named Q_<id>; question text is only the fallback.
    named = {}
    for n, dn in old.defined_names.items():
        if n.startswith("Q_"):
            named[int(dn.attr_text.rsplit("$", 1)[1])] = n[2:]
    byid = {q["id"]: q for q in qs}
    for r in range(5, scr.max_row + 1):
        q = byid.get(named.get(r)) or byq.get(norm(scr.cell(r, h["Question"]).value or ""))
        if q is None:
            continue
        if scr.cell(r, h["Answer"]).value in ("Yes", "No", "Not sure"):
            p["answers"][q["id"]] = scr.cell(r, h["Answer"]).value
        if q.get("count") and scr.cell(r, h["How many?"]).value:
            p["counts"][q["count"]] = int(scr.cell(r, h["How many?"]).value)
    # each table keeps the row count it has in the old workbook
    for s in sheets:
        if s["tab"] not in old.sheetnames:
            continue
        for b in s["blocks"]:
            if b["type"] == "table" and not b.get("labels") and not any(c.get("repeat") for c in b["columns"]):
                t = table_rows(old[s["tab"]], [B.fill(c["name"], ph) for c in b["columns"]])
                if t:
                    p["rows"][b["id"]] = t[2] - t[1] + 1
    ck = rows_by_doc(old["Document Checklist"])
    p["last_year_forms"] = [{"form": d} for d, v in ck.items() if v.get("Source") == "Last year"]
    B.build(p, YEAR, out, today=today)
    new = load_workbook(out)
    typed = {ws.title: [(c.coordinate, c.value) for row in ws.iter_rows() for c in row
                        if is_input(c) and c.value is not None] for ws in old.worksheets}
    carried, skipped = {}, {}
    for name, cells in typed.items():
        if name in ("Screening", "Document Checklist", "Files Received", "Start Here",
                    "Questions from Preparer") or not cells:
            continue
        if name not in new.sheetnames or not same_layout(layout(old[name]), layout(new[name])):
            skipped[name] = len(cells)
            continue
        for at, v in cells:
            if is_input(new[name][at]):
                new[name][at].value = v
                carried[name] = carried.get(name, 0) + 1
        for row in old[name].iter_rows():
            for c in row:
                if c.comment and c.comment.text.startswith("Preparer:"):
                    new[name][c.coordinate].comment = Comment(c.comment.text, c.comment.author)
    nck, lost = rows_by_doc(new["Document Checklist"]), []
    for d, v in ck.items():
        if d in nck:
            new["Document Checklist"].cell(nck[d]["row"], 5).value = v["Have it?"]
            new["Document Checklist"].cell(nck[d]["row"], 6).value = v["Notes"]
        elif v["Have it?"] or v["Notes"]:
            lost.append(d)
    of, nf = old["Files Received"], new["Files Received"]
    for r in range(5, of.max_row + 1):
        for c in range(1, 7):
            if of.cell(r, c).value is not None:
                nf.cell(r, c).value = of.cell(r, c).value
                if of.cell(r, c).hyperlink:
                    nf.cell(r, c).hyperlink = of.cell(r, c).hyperlink.target
    if "Questions from Preparer" in old.sheetnames:
        q = new.create_sheet("Questions from Preparer")
        for row in old["Questions from Preparer"].iter_rows():
            for c in row:
                q[c.coordinate].value = c.value
    new.save(out)
    return {"typed": typed, "carried": carried, "skipped": skipped, "lost": lost, "profile": p}


def make_fixture(checkout, out):
    """Build the example household with an older checkout's own harness and fill it in."""
    spec = importlib.util.spec_from_file_location("old_b", os.path.join(checkout, "dev", "build_test_workbook.py"))
    O = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(O)
    O.build(O.load("examples/sample-profile.json"), YEAR, out)
    wb = load_workbook(out)
    n = 0
    for ws in wb.worksheets:
        if ws.title in ("Screening", "Document Checklist", "Files Received", "Start Here"):
            continue
        for row in ws.iter_rows():
            for c in row:
                if is_input(c) and c.value is None and type(c).__name__ != "MergedCell":
                    n += 1
                    c.value = (dt.date(2026, 1 + n % 12, 1 + n % 28) if "yy" in c.number_format
                               else n if "#" in c.number_format or "%" in c.number_format else f"typed {n}")
    set_have(wb, docs={"Form W-2": "Yes", "Form 1099-INT": "Requested", "Form 5498 / IRA contribution receipts": "N/A"})
    ws = wb["Document Checklist"]
    ws.cell(rows_by_doc(ws)["Form 1099-DIV"]["row"], 6).value = "Two brokers"
    fr = wb["Files Received"]
    for c, v in enumerate(("Form W-2", "W-2 - Acme - Alex.pdf", "02 Income"), 1):
        fr.cell(5, c).value = v
    fr.cell(5, 2).hyperlink = "02 Income/W-2 - Acme - Alex.pdf"
    wb["Taxpayer Info"]["B6"].comment = Comment("Preparer: please confirm", "Preparer")
    wb.create_sheet("Questions from Preparer")["A5"] = "Is the condo still rented?"
    wb.save(out)
    print(f"wrote {out}: {n} typed cells")


# ---------------------------------------------------------------- tests
def run(fail):
    tmp = tempfile.mkdtemp()
    n = [0]

    def eq(got, want, what):
        n[0] += 1
        if got != want:
            fail(f"tracker: {what}: got {got!r}, expected {want!r}")

    def path(name):
        return os.path.join(tmp, name + ".xlsx")

    def docs_for(p):
        mods, _ = B.load_modules(YEAR, [p["state"]] if p.get("state") else [])
        return B.seed_last_year(B.merge(B.load(f"config/federal/{YEAR}.json"), mods)[2], p)

    W2, INT, DIV, BRK, IRA = ("Form W-2", "Form 1099-INT", "Form 1099-DIV",
                              "Form 1099-B / consolidated brokerage 1099", "Form 5498 / IRA contribution receipts")
    # --- build every workbook first, then recalculate them side by side
    base = profile()
    for name, today in (("early", BEFORE), ("feb10", MID), ("july", AFTER)):
        B.build(base, YEAR, path(name), today=today)
    B.build(base, YEAR, path("status"), today=AFTER)
    wb = load_workbook(path("status"))
    set_have(wb, docs={W2: "Yes", INT: "Requested", DIV: "N/A", BRK: "No"})
    wb.save(path("status"))

    seeded = profile(last_year_forms=[{"form": "W-2", "payers": ["Acme", "Globex"]}, {"form": "1099-G"},
                                      {"form": "Form 2439", "payers": ["Some Fund"]}])
    B.build(seeded, YEAR, path("seeded"), today=MID)
    one = load_workbook(path("seeded"))
    _, unknown, part = folder_check(one, ["02 Income/W-2 - Acme - Alex.pdf", "09 Unsorted/scan001.pdf"],
                                    docs_for(seeded), "Feb 10, 2027")
    one.save(path("check1"))
    both = load_workbook(path("seeded"))
    _, _, part2 = folder_check(both, ["02 Income/W-2 - Acme - Alex.pdf", "02 Income/W-2 - Globex - Jordan.pdf",
                                      "03 Investments/Consolidated 1099 - Fidelity.pdf"],
                               docs_for(seeded), "Feb 10, 2027")
    both.save(path("check2"))
    fixed = load_workbook(path("seeded"))
    acme, acme_c, scan = ("02 Income/W-2 - Acme - Alex.pdf", "02 Income/W-2 - Acme - Alex - corrected.pdf",
                          "09 Unsorted/scan001.pdf")
    _, _, part3 = folder_check(fixed, [acme, acme_c], docs_for(seeded), "Feb 10, 2027", replaced={acme: acme_c})
    _, unk4, part4 = folder_check(fixed, [acme, acme_c, scan], docs_for(seeded), "Feb 10, 2027",
                                  said={scan: [W2]}, replaced={acme: acme_c})
    fixed.save(path("check3"))

    B.build(base, YEAR, path("ledger"))
    wb = load_workbook(path("ledger"))
    ws = wb["HSA Ledger"]
    _, r0, _ = table_rows(ws, ["Provider / description", "Date", "Amount", "Paid from", "Reimbursed?",
                               "Receipt in folder?", "Notes"])
    for i, row in enumerate((("Dentist", dt.date(2026, 2, 3), 200, "Out of pocket", "Yes", "Yes"),
                             ("Eye exam", dt.date(2026, 5, 9), 150, "Out of pocket", "No", "Yes"),
                             ("Pharmacy", dt.date(2026, 8, 1), 40, "HSA", None, None))):
        for c, v in enumerate(row, 1):
            ws.cell(r0 + i, c).value = v
    wb.save(path("ledger"))
    nohsa = profile(answers={"hsa": "No"})
    B.build(nohsa, YEAR, path("nohsa"))

    # rebuilds: this version's own seeded, waived, 30-row ledger workbook, and the older fixtures
    again = profile(last_year_forms=seeded["last_year_forms"], rows={"hsa_ledger": 30, "w2": 4})
    B.build(again, YEAR, path("before"), today=MID)
    wb = load_workbook(path("before"))
    set_have(wb, docs={W2: "Requested", "Form 1099-G": "N/A"})
    ws = wb["HSA Ledger"]
    ws.cell(r0 + 29, 1).value, ws.cell(r0 + 29, 3).value = "Row 30", 75
    wb.save(path("before"))
    own = rebuild(path("before"), again, path("after"), today=MID)
    fixtures = sorted(glob.glob(os.path.join(FIXTURES, "*.xlsx")))
    eq(len(fixtures) >= 2, True, "older-version fixtures present")
    reb = {f: rebuild(f, base, path("rebuilt-" + os.path.basename(f)[:-5]), today=AFTER) for f in fixtures}

    names = [os.path.basename(p)[:-5] for p in glob.glob(os.path.join(tmp, "*.xlsx"))]
    with cf.ThreadPoolExecutor(min(4, os.cpu_count() or 2)) as ex:
        V = dict(zip(names, ex.map(lambda x: recalc(path(x)), names)))
        OLD = dict(zip(fixtures, ex.map(recalc, fixtures)))
    errs = sum(isinstance(c.value, str) and c.value.startswith("#") and c.value.rstrip("!?").isupper()
               for w in V.values() for ws in w.worksheets for row in ws.iter_rows() for c in row)
    eq(errs, 0, "formula errors")
    ck = {k: rows_by_doc(w["Document Checklist"]) for k, w in V.items()}
    pr = {k: progress(w["Start Here"]) for k, w in V.items()}

    # dates and status
    eq({ck["early"][d]["Status"] for d in (W2, INT, BRK, IRA)}, {"Waiting"}, "nothing late on Jan 10")
    eq([ck["feb10"][d]["Status"] for d in (W2, BRK, IRA)], [B.LATE, "Waiting", "Waiting"], "status on Feb 10")
    eq(ck["july"][IRA]["Status"], B.LATE, "5498 late only after its June date")
    eq([ck["feb10"][d]["Expected by"] for d in (W2, BRK)], ["By Feb 1, 2027", "By Feb 16, 2027"], "verified dates")
    eq(ck["feb10"]["Entity tax returns and K-1s"]["Expected by"], "Usually Mar 15 to Apr 15, 2027", "K-1 window")
    eq(ck["july"]["Photo ID (you and spouse)"]["Status"], "Waiting", "own records are never late")
    for doc, v in ck["feb10"].items():
        if v["Needed?"] == "Needed" and not (v["Expected by"] and v["Status"] and v["Next step"]):
            fail(f"tracker: {doc} has a blank tracker cell")
        if v["Needed?"] == "Not needed" and (v["Expected by"] or v["Status"] != "Not needed"):
            fail(f"tracker: {doc} isn't needed but shows a date or status")
    eq([ck["status"][d]["Status"] for d in (W2, INT, DIV, BRK)],
       ["Received", "Waiting", "Waived / not coming", B.LATE], "Have it? drives Status")
    p, q = pr["july"], pr["status"]
    eq(q["Late, follow up"], p["Late, follow up"] - 3, "received, requested and waived each clear a late form")
    eq(q["Documents still missing"], q["Documents needed"] - 2, "missing leaves out received and waived")
    eq(q["Waived / not coming"], 1, "waived count")

    # same answers as the older versions: same documents, same Needed answers, same sheets
    for f, w in OLD.items():
        k = os.path.basename(f)[:-5]
        eq({d: v["Needed?"] for d, v in ck["feb10"].items()},
           {d: v["Needed?"] for d, v in rows_by_doc(w["Document Checklist"]).items()}, f"{k}: checklist unchanged")
        eq(V["nohsa"].sheetnames, [s for s in w.sheetnames if s != "Questions from Preparer"],
           f"{k}: no-HSA sheet list unchanged")

    # last year's forms
    eq([ck["seeded"][d]["Source"] for d in (W2, "Form 1099-G", "Form 2439", INT)],
       ["Last year", "Last year", "Last year", "Screening"], "Source")
    eq([ck["seeded"][d]["Needed?"] for d in ("Form 1099-G", "Form 2439")], ["Needed"] * 2, "seeded forms are Needed")
    eq({k: v["Needed?"] for k, v in ck["seeded"].items() if k not in ("Form 1099-G", "Form 2439")},
       {k: v["Needed?"] for k, v in ck["feb10"].items() if k != "Form 1099-G"}, "seeding changes nothing else")
    eq((part, unknown), ({W2: "1 of 2"}, ["09 Unsorted/scan001.pdf"]), "one of two W-2s, one unknown file")
    eq([ck["check1"][W2]["Status"], ck["check1"][W2]["Files"]], [B.LATE, 1], "one of two W-2s stays open")
    eq(V["check1"]["Files Received"]["A6"].value, "Not on checklist", "unknown file listed")
    eq((part2, [ck["check2"][d]["Status"] for d in (W2, INT, DIV, BRK)]), ({}, ["Received"] * 4),
       "all W-2s in, consolidated 1099 covers three forms")

    # file names: a form letter only counts at the end of a word
    dl = docs_for(base)
    for name, want in (("W-2 - Google", [W2]), ("W-2G - Casino", ["Form W-2G and gambling records"]),
                       ("1099-G - EDD", ["Form 1099-G"]), ("1099 - Goldman", []), ("1099INT Chase", [INT]),
                       ("Form 1098 - Edison Bank", ["Form 1098 Mortgage interest"]),
                       # a form number beats words in the sender's name; plain numbers may be addresses
                       ("W-2 - Mercy Hospital", [W2]), ("W-2 - Coinbase", [W2]), ("Mercy Hospital W2 2026", [W2]),
                       ("W-2 - Charity Navigator", [W2]), ("1099-INT - Marketplace Bank", [INT]),
                       ("1099-NEC - Camp Pine", ["Form 1099-NEC / 1099-K / 1099-MISC"]),
                       ("1098 - Hospital Credit Union", ["Form 1098 Mortgage interest"]),
                       ("Donation - Mercy Hospital", ["Charity receipts"]),
                       ("Property tax - 709 Oak 12", ["Property tax bills / receipts"]),
                       ("1040 Elm St - property tax", ["Property tax bills / receipts"]),
                       ("Property tax - Law 2026", ["Property tax bills / receipts"]), ("Bank 1 letter", ["IRS / state notices"]),
                       ("K-1 - Oak Partners", ["Schedule K-1"])):
        eq(B.recognise(name, dl), want, f"file name {name!r}")

    comb = B.load("structure/folders.json")["combined_forms"]["keywords"]
    eq(B.recognise("Consolidated 1099 - Coinbase", dl, comb), [INT, DIV, BRK], "a broker's name adds nothing")
    # every keyword, in every state, still finds its own document or one that shares the keyword
    codes = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(
        os.path.join(HERE, "..", "state-modules", "*", "*", f"{YEAR}.json")))
    every = B.merge(B.load(f"config/federal/{YEAR}.json"), B.load_modules(YEAR, codes)[0])[2]
    lost = [k for d in every for k in d.get("match", []) if not set(B.recognise(k, every)) &
            {x["doc"] for x in every if B.compact(k) in map(B.compact, x.get("match", []))}]
    eq((len(codes) > 25, lost), (True, []), "keywords that no longer find their document")

    # unclear names: what gets asked, and what doesn't
    I, P, U = "02 Income/", "05 Home & Property/", "09 Unsorted/"
    for files, payers, want in (
            ({U + "scan001.pdf": 1, U + "IMG_2041.jpg": 1}, (), {U + "scan001.pdf": {"what"}, U + "IMG_2041.jpg": {"what"}}),
            ({P + "Interest.pdf": 1}, (), {P + "Interest.pdf": {"what"}}),
            ({I + "Interest.pdf": 1}, (), {}),
            ({I + "W-2 and 1099-INT.pdf": 1}, (), {I + "W-2 and 1099-INT.pdf": {"what"}}),
            ({I + "W-2.pdf": 1}, (), {}),
            ({I + "W-2.pdf": 1}, (W2,), {I + "W-2.pdf": {"who"}}),
            ({I + "W-2.pdf": 1, I + "W-2 - Acme.pdf": 2}, (), {I + "W-2.pdf": {"who"}}),
            ({I + "W-2 - Acme.pdf": 1, I + "W-2 - Acme (1).pdf": 2}, (),
             {I + "W-2 - Acme.pdf": {"version"}, I + "W-2 - Acme (1).pdf": {"version"}}),
            ({I + "W-2 - Acme.pdf": 1, I + "W-2 - Acme (1).pdf": 1}, (), {}),
            ({I + "W-2 - Acme v2.pdf": 1}, (), {I + "W-2 - Acme v2.pdf": {"version"}}),
            ({acme: 1, acme_c: 2, I + "W-2c - Globex.pdf": 1}, (), {}),
            ({"03 Investments/Consolidated 1099 - Fidelity.pdf": 1, I + "1099-INT - Chase.pdf": 1,
              P + "1098 - Wells Fargo.pdf": 1, P + "Property tax 2026 - County.pdf": 1,
              "07 Education & Childcare/1098-T - State U.pdf": 1}, (), {})):
        eq(unclear(files, dl, payers), want, f"questions for {sorted(files)}")
    eq((part3, part4, unk4), ({W2: "1 of 2"}, {}, []), "corrected W-2 and its original count as one; an answer counts")
    eq([V["check3"]["Files Received"].cell(r, 1).value for r in (5, 6, 7)], [W2] * 3, "answered file listed under its form")
    eq(V["check3"]["Files Received"]["E5"].value, "[Claude: replaced by W-2 - Acme - Alex - corrected.pdf]", "replaced note")

    # HSA Ledger
    led = progress(V["ledger"]["HSA Ledger"])
    eq([led[k] for k in ("Total expenses listed", "Reimbursed to you from the HSA",
                         "Paid out of pocket, not reimbursed yet", "Expenses with no receipt in the folder",
                         "Expenses with Paid from left blank")], [390, 200, 150, 1, 0], "ledger totals")
    blank = progress(V["early"]["HSA Ledger"])
    eq([blank[k] for k in led if k.startswith(("Total", "Reimbursed to", "Paid out", "Expenses"))], [0] * 5,
       "blank ledger totals")
    w = load_workbook(path("nohsa"))
    eq("HSA Ledger" in w.sheetnames, False, "no ledger when hsa is No")
    eq([x for x in w.defined_names if "hsa_ledger" in x], [], "no ledger names when hsa is No")
    eq(any("HSA Ledger" in str(c.value) for c in w["Start Here"]["A"]), False, "ledger not named on Start Here")

    # wording: nothing new asks for a full SSN or account number, or gives tax advice
    text = " ".join([*B.load("structure/documents.json")["next_steps"].values(),
                     str(next(s for s in B.load("structure/sheets.json")["sheets"] if s["id"] == "hsa_ledger"))])
    eq(re.findall(r"SSN|social security number|account number|password|deduct|eligib|qualif|you should|you owe", text, re.I),
       [], "privacy and advice wording")

    # rebuilds
    eq((own["skipped"], own["lost"]), ({}, []), "own rebuild: nothing skipped")
    eq([ck["after"][W2]["Status"], ck["after"]["Form 1099-G"]["Status"], ck["after"]["Form 2439"]["Source"],
        ck["after"][W2]["Notes"]],
       ["Waiting", "Waived / not coming", "Last year", "Last year: Acme; Globex"], "own rebuild: choices kept")
    eq(progress(V["after"]["HSA Ledger"])["Total expenses listed"], 75, "own rebuild: ledger row 30 kept")
    total = {}
    for f, info in reb.items():
        k = "rebuilt-" + os.path.basename(f)[:-5]
        t = sum(len(v) for s, v in info["typed"].items()
                if s not in ("Screening", "Document Checklist", "Files Received", "Start Here", "Questions from Preparer"))
        eq((info["skipped"], info["lost"], sum(info["carried"].values())), ({}, [], t), f"{k}: every typed cell carried")
        eq(info["profile"]["answers"], base["answers"], f"{k}: every answer carried")
        eq([ck[k][d]["Status"] for d in (W2, INT, IRA)], ["Received", "Waiting", "Waived / not coming"],
           f"{k}: Have it? values")
        eq(ck[k][DIV]["Notes"], "Two brokers", f"{k}: notes")
        eq(ck[k][W2]["Files"], 1, f"{k}: Files Received")
        eq(V[k]["Questions from Preparer"]["A5"].value, "Is the condo still rented?", f"{k}: preparer sheet")
        total[os.path.basename(f)] = t
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"  tracker, ledger, folder check and rebuilds: {n[0]} checks, {len(V)} workbooks, formula errors {errs}")
    print("  typed cells carried from older versions: " + ", ".join(f"{k} {v}" for k, v in total.items()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--make-fixture", nargs=2, metavar=("CHECKOUT", "OUT"))
    a = ap.parse_args()
    if a.make_fixture:
        make_fixture(*a.make_fixture)
        sys.exit(0)
    bad = []
    run(lambda m: (bad.append(m), print("  FAIL", m)))
    sys.exit(1 if bad else 0)
