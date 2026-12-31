#!/usr/bin/env python3
"""Developer test harness: builds an organizer exactly as
plugins/tax-intake-organizer-us/skills/tax-intake-organizer/references/build-workbook.md describes.

The shipped plugin is script-free (Claude follows build-workbook.md). This file is
only for testing changes to the data files before release: it reads the same
structure/*.json and config/*.json files and draws the workbook by the same rules,
so a broken key, a missing Q_ name or a bad placeholder shows up here first.
It is not part of the skill and is never run for a taxpayer.

Usage:
  python3 dev/build_test_workbook.py --profile dev/profiles/all-states.json --out out.xlsx
  python3 dev/build_test_workbook.py --states PA,OH --out out.xlsx   (all answers Yes)
  python3 dev/build_test_workbook.py --blank --out "Blank Tax Organizer 2026.xlsx"

When this file and build-workbook.md disagree, build-workbook.md wins: fix this file.
"""
import argparse
import glob
import datetime as dt
import json
import os
import re
import sys

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.hyperlink import Hyperlink
from openpyxl.utils import get_column_letter as L

PLUGINS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugins")
ROOT = os.path.join(PLUGINS, "tax-intake-organizer-us", "skills", "tax-intake-organizer")
# Source of the regional state modules: state-modules/<region>/<ST>/<year>.json
# (dev/build_regions.py copies them into the regional plugins).
STATE_DIRS = sorted(glob.glob(os.path.join(PLUGINS, "..", "state-modules", "*")))


def find(rel):
    """Path of rel in the core skill, or for a state file in state-modules/ (core if none)."""
    if os.path.exists(os.path.join(ROOT, rel)) or not rel.startswith("config/states/"):
        return os.path.join(ROOT, rel)
    for d in STATE_DIRS:
        p = os.path.join(d, rel[len("config/states/"):])
        if os.path.exists(p):
            return p
    return os.path.join(ROOT, rel)

NAVY = "1F3864"
LATE = "Late — follow up"
thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
F_TITLE = Font(name="Calibri", size=16, bold=True, color=NAVY)
F_INTRO = Font(name="Calibri", size=9, italic=True, color="595959")
F_HEAD = Font(name="Calibri", size=12, bold=True, color=NAVY)
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_INPUT = Font(name="Calibri", color="0000FF")
F_BOLD = Font(name="Calibri", bold=True)
F_HELP = Font(name="Calibri", size=9, italic=True, color="595959")
F_LINK = Font(name="Calibri", color="0563C1", underline="single")
FILL_HDR = PatternFill("solid", fgColor=NAVY)
FILL_IN = PatternFill("solid", fgColor="FFF2CC")
FILL_FX = PatternFill("solid", fgColor="E2EFDA")
FILL_LBL = PatternFill("solid", fgColor="F2F2F2")
FILL_RED = PatternFill("solid", fgColor="F8CBAD")
FILL_GREEN = PatternFill("solid", fgColor="C6EFCE")
NUMFMT = {"currency": '"$"#,##0;[Red]-"$"#,##0', "percent": "0.0#%", "date": "mm/dd/yyyy", "number": "#,##0"}


def load(rel):
    with open(find(rel)) as f:
        return json.load(f)


# ---------------------------------------------------------------- 1. load and merge
def expand_std_docs(m):
    """build-workbook.md section 1 step 5: {"std": id, ...} takes the shared document's fields."""
    std = load("structure/state-documents.json")["documents"]
    docs = []
    for d in m.get("documents", []):
        if "std" in d:
            e = dict(std[d["std"]])
            e.update({k: v for k, v in d.items() if k != "std"})
            d = e
        docs.append(d)
    m["documents"] = docs
    return m


def load_modules(year, codes):
    nit = load(f"config/states/no_income_tax/{year}.json")
    mods, warnings = [], []
    for st in codes:
        p = find(f"config/states/{st}/{year}.json")
        if os.path.exists(p):
            mods.append(expand_std_docs(load(f"config/states/{st}/{year}.json")))
        elif st in nit["states"]:
            mods.append({"state": st, "name": nit["states"][st], "no_income_tax": True,
                         "notes": [nit["note"].replace("{state_name}", nit["states"][st])]})
        else:
            warnings.append(f"No state module for {st}; placeholder sheet added.")
            mods.append({"state": st, "name": st, "placeholder": True, "sheets": [{
                "id": f"state_{st}", "tab": f"State - {st}", "title": f"{st} State Information",
                "intro": "No state module exists yet for this state and year. Use this sheet for notes; "
                         "your preparer will ask for state-specific items.",
                "blocks": [{"type": "table", "id": f"state_notes_{st}", "rows": 10, "columns": [
                    {"name": "Item", "kind": "text", "width": 30},
                    {"name": "Details", "kind": "text", "width": 60}]}]}]})
    return mods, warnings


def add_tracking(docs):
    """build-workbook.md section 1 step 5: dates and next steps for state-listed documents."""
    extra = load("structure/state-documents.json").get("tracking", {})
    for d in docs:
        for k, v in extra.get(d["doc"], {}).items():
            d.setdefault(k, v)


def merge(fed, mods):
    questions = list(load("structure/screening.json")["questions"])
    sheets = list(load("structure/sheets.json")["sheets"])
    docs = [dict(d) for d in load("structure/documents.json")["documents"]]
    for m in mods:
        questions += m.get("screening", [])
    state_sheets = [s for m in mods for s in m.get("sheets", [])]
    i = next(k for k, s in enumerate(sheets) if s["id"] == "payments")
    sheets = sheets[:i] + state_sheets + sheets[i:]
    for m in mods:
        for d in m.get("documents", []):
            ex = next((x for x in docs if x["doc"] == d["doc"]), None)
            if ex is None:
                docs.append(dict(d))
            elif ex["needs"] != "always":
                if d["needs"] == "always":
                    ex["needs"] = "always"
                else:
                    ex["needs"] = list(ex["needs"]) + [n for n in d["needs"] if n not in ex["needs"]]
    add_tracking(docs)
    return questions, sheets, docs


# ---------------------------------------------------------------- file names (document-folder.md Step D.2)
def compact(t):
    return re.sub(r"[^a-z0-9&]", "", t.lower())


def in_name(kw, name):
    """Keyword in a file name (document-folder.md Step D.2), compared in compact form. One with
    a digit must stand alone, so "W-2 - Google" isn't a W-2G and "Oak 12" isn't a K-1."""
    return name_match(kw, name) is not None


def name_match(kw, name):
    k = compact(kw)
    rx = r"[^a-z0-9&]*".join(map(re.escape, k))
    if re.search(r"\d", k):
        rx = (r"(?<![a-z])" if k[0].isalpha() else r"(?<![a-z0-9])") + rx + \
            (r"(?![a-z])" if k[-1].isalpha() else r"(?!\d)")
    return re.search(rx, name.lower())


def recognise(name, docs, combined=None):
    """Names of the checklist documents a file name (or a typed form name) counts for."""
    out = next((list(names) for kw, names in (combined or {}).items() if in_name(kw, name)), [])
    head, hits = name.split(" - ")[0], []
    for i, d in enumerate(docs):
        for k in d.get("match", []):
            m = name_match(k, name)
            if not m:
                continue
            c = compact(k)
            plain = c.isdigit()  # 1098, 709: may be part of an address
            form = (compact(head) == c or re.search(r"form\W*$", name[:m.start()].lower()) is not None) \
                if plain else re.search(r"\d", c) is not None
            if form or not out:
                hits.append((form, not plain and m.start() < len(head), len(c), -i, d["doc"]) if not form
                            else (True, True, len(c), -i, d["doc"]))
    if hits and max(hits)[4] not in out:
        out.append(max(hits)[4])
    return out


def seed_last_year(docs, profile):
    """build-workbook.md section 5, "Last year's forms"."""
    for f in (profile or {}).get("last_year_forms", []):
        got = recognise(f["form"], docs)
        d = next((x for x in docs if got and x["doc"] == got[0]), None) or \
            next((x for x in docs if x["doc"] == f["form"]), None)
        if d is None:
            d = {"doc": f["form"], "what": "On last year's list", "from": "", "needs": "last_year",
                 "folder": "unsorted", "next": "own"}
            docs.append(d)
        d["last_year"] = True
        d["payers"] = d.get("payers", []) + [p for p in f.get("payers", []) if p not in d.get("payers", [])]
    return docs


def included(sheet, profile):
    if not profile or not sheet.get("applies_if"):
        return True
    ans = profile.get("answers", {})
    return not all(ans.get(q) == "No" for q in sheet["applies_if"])


# ---------------------------------------------------------------- 2. placeholders
def fmt_date(s):
    d = dt.date.fromisoformat(s)
    return d.strftime("%b ") + str(d.day) + d.strftime(", %Y")


def build_placeholders(fed, mods):
    ph = {"tax_year": str(fed["tax_year"])}
    for i, d in enumerate(fed["estimated_payment_due_dates"], 1):
        ph[f"due_{i}"] = fmt_date(d)
    ph["state_name"] = mods[0]["name"] if mods else ""
    for src in [fed] + mods:
        for v in src.get("values", []):
            val, f = v["value"], v.get("fmt")
            if f == "currency" and isinstance(val, (int, float)):
                s = f"${val:,.0f}"
            elif f == "percent" and isinstance(val, (int, float)):
                s = f"{val * 100:.2f}".rstrip("0").rstrip(".") + "%"
            else:
                s = str(val)
            ph[v["key"]] = s
    return ph


PH_RE = re.compile(r"\{([a-z0-9_]+)\}")


def fill(text, ph):
    if not isinstance(text, str):
        return text
    return PH_RE.sub(lambda m: ph.get(m.group(1), m.group(0)), text)


# ---------------------------------------------------------------- 3. styles
def sheet_setup(ws):
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def title(ws, text, intro, year):
    ws["A1"] = f"{text}  |  Tax Year {year}"
    ws["A1"].font = F_TITLE
    ws["A2"] = intro
    ws["A2"].font = F_INTRO
    ws["A2"].alignment = Alignment(wrap_text=False)


def header_row(ws, r, names, start=1):
    long_ = any(len(str(n)) > 34 for n in names if n)
    for i, n in enumerate(names):
        c = ws.cell(r, start + i, n)
        c.font, c.fill = F_HDR, FILL_HDR
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[r].height = 45 if long_ else 30


def style_input(c, kind="text"):
    c.fill, c.font, c.border = FILL_IN, F_INPUT, BORDER
    c.alignment = Alignment(vertical="top", wrap_text=(kind == "text"))
    if kind in NUMFMT:
        c.number_format = NUMFMT[kind]


def style_formula(c):
    c.fill, c.font, c.border = FILL_FX, F_BOLD, BORDER


def style_label(c):
    c.fill, c.border = FILL_LBL, BORDER
    c.alignment = Alignment(wrap_text=True, vertical="top")


def internal_link(c, tab):
    target = "'" + tab.replace("'", "''") + "'!A1"
    c.value = tab
    c.hyperlink = Hyperlink(ref=c.coordinate, location=target, display=tab)
    c.font = F_LINK


class Validations:
    """One DataValidation per (sheet, kind, options); cells are added to it."""

    def __init__(self):
        self.cache = {}

    def add(self, ws, cell, kind, options=None):
        if kind in ("text", "percent", "label", "rowformula", "formula", None):
            return
        key = (ws.title, kind, tuple(options or []))
        dv = self.cache.get(key)
        if dv is None:
            if kind == "yesno":
                dv = DataValidation(type="list", formula1='"Yes,No"', allow_blank=True)
            elif kind == "choice":
                joined = ",".join(options)
                if len(joined) >= 255:
                    raise ValueError(f"{ws.title}: choice list over 255 chars: {joined[:60]}...")
                dv = DataValidation(type="list", formula1=f'"{joined}"', allow_blank=True)
            elif kind == "date":
                dv = DataValidation(type="date", operator="greaterThan", formula1="DATE(1900,1,1)",
                                    allow_blank=True, showErrorMessage=True,
                                    error="Enter a date like 04/15/2026")
            elif kind in ("currency", "number"):
                dv = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0",
                                    allow_blank=True, showErrorMessage=True,
                                    error="Enter a number (no $ sign needed)")
            else:
                raise ValueError(f"unknown kind {kind}")
            ws.add_data_validation(dv)
            self.cache[key] = dv
        dv.add(cell)


def set_widths(ws, widths):
    for col, w in widths.items():
        ws.column_dimensions[L(col)].width = w


def want(widths, col, w):
    widths[col] = max(widths.get(col, 0), w)


def add_name(wb, name, ref):
    wb.defined_names[name] = DefinedName(name, attr_text=ref)


def absref(ws, c1, r1, c2=None, r2=None):
    t = "'" + ws.title.replace("'", "''") + "'"
    if c2 is None:
        return f"{t}!${L(c1)}${r1}"
    return f"{t}!${L(c1)}${r1}:${L(c2)}${r2}"


# ---------------------------------------------------------------- 4. each sheet
def draw_sheet(wb, sheet, ph, profile, year, dvs):
    ws = wb.create_sheet(fill(sheet["tab"], ph))
    sheet_setup(ws)
    title(ws, fill(sheet["title"], ph), fill(sheet.get("intro", ""), ph), year)
    ws.freeze_panes = "A4"
    widths = {}
    counts = (profile or {}).get("counts", {})
    rows_over = (profile or {}).get("rows", {})
    prefill = (profile or {}).get("prefill", {})
    r = 4
    for b in sheet["blocks"]:
        t = b["type"]
        if t == "heading":
            ws.cell(r, 1, fill(b["text"], ph)).font = F_HEAD
            r += 1
        elif t == "note":
            c = ws.cell(r, 1, "Note: " + fill(b["text"], ph))
            c.font = F_HELP
            r += 2
        elif t == "fields":
            both = b.get("both")
            header_row(ws, r, ["Question", "You", "Spouse", "Notes / help"] if both
                       else ["Question", "Answer", "", "Notes / help"])
            if not both:
                ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
            r += 1
            cells = {}
            rows = b["rows"]
            first = r
            for i, f in enumerate(rows):
                if f.get("id"):
                    cells[f["id"]] = first + i
            for f in rows:
                style_label(ws.cell(r, 1, fill(f["label"], ph)))
                cols = [2, 3] if both else [2]
                kind = f.get("kind", "text")
                for ci, col in enumerate(cols):
                    c = ws.cell(r, col)
                    if kind == "formula":
                        expr = f["formula"]
                        expr = PH_RE.sub(lambda m: f"N({L(col)}{cells[m.group(1)]})" if m.group(1) in cells
                                         else m.group(0), expr)
                        c.value = expr
                        style_formula(c)
                        if f.get("fmt") in NUMFMT:
                            c.number_format = NUMFMT[f["fmt"]]
                    else:
                        style_input(c, kind)
                        dvs.add(ws, c.coordinate, kind, f.get("options"))
                        if f.get("id") in prefill:
                            v = prefill[f["id"]]
                            if isinstance(v, list):
                                if ci < len(v):
                                    c.value = v[ci]
                            elif ci == 0:
                                c.value = v
                if not both:
                    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
                if f.get("help"):
                    h = ws.cell(r, 4, fill(f["help"], ph))
                    h.font = F_HELP
                    h.alignment = Alignment(wrap_text=True, vertical="top")
                r += 1
            for col, w in enumerate(b.get("widths", (52, 18, 18, 50)), 1):
                want(widths, col, w)
            r += 1
        elif t == "table":
            cols = []
            for col in b["columns"]:
                if col.get("repeat"):
                    n = counts.get(col["repeat"], col.get("default", 1))
                    n = max(1, min(12, int(n)))
                    for k in range(1, n + 1):
                        cc = dict(col)
                        cc["name"] = col["name"].replace("{n}", str(k))
                        cols.append(cc)
                else:
                    cols.append(col)
            if b.get("labels"):
                nrows = len(b["labels"])
            else:
                nrows = rows_over.get(b.get("id"), b.get("rows", 5))
                if b.get("rows_count") and b.get("id") not in rows_over:
                    nrows = max(nrows, int(counts.get(b["rows_count"], 0)))
            header_row(ws, r, [fill(c["name"], ph) for c in cols])
            r += 1
            r0, r1 = r, r + nrows - 1
            for i in range(nrows):
                for k, col in enumerate(cols, 1):
                    c = ws.cell(r + i, k)
                    kind = col.get("kind", "text")
                    if kind == "label":
                        c.value = fill(b["labels"][i], ph) if b.get("labels") else None
                        style_label(c)
                    elif kind == "rowformula":
                        expr = col["formula"]
                        expr = re.sub(r"\{c(\d+)\}", lambda m: f"{L(int(m.group(1)))}{r + i}", expr)
                        expr = re.sub(r"\{r(\d+)\}", lambda m: f"${L(int(m.group(1)))}${r0}:${L(int(m.group(1)))}${r1}", expr)
                        c.value = expr
                        c.font = F_HELP
                        c.border = BORDER
                        c.alignment = Alignment(wrap_text=True, vertical="top")
                    else:
                        style_input(c, kind)
                        dvs.add(ws, c.coordinate, kind, col.get("options"))
            r += nrows
            if b.get("names"):
                for k in range(1, len(cols) + 1):
                    add_name(wb, f"R_{b['id']}_{k}", absref(ws, k, r0, k, r1))
            if b.get("total"):
                ws.cell(r, 1, "Total").font = F_BOLD
                for k, col in enumerate(cols, 1):
                    if col.get("kind") == "currency":
                        c = ws.cell(r, k, f"=SUM({L(k)}{r0}:{L(k)}{r1})")
                        style_formula(c)
                        c.number_format = NUMFMT["currency"]
                        add_name(wb, f"T_{b['id']}_{k}", absref(ws, k, r))
                r += 1
            for k, col in enumerate(cols, 1):
                want(widths, k, col.get("width", 15))
            r += 1
        else:
            raise ValueError(f"{sheet['id']}: unknown block type {t}")
    set_widths(ws, widths)
    return ws


# ---------------------------------------------------------------- 5. fixed sheets
def build_screening(wb, questions, sheet_tab, inc_ids, profile, ph, year):
    ws = wb.create_sheet("Screening")
    sheet_setup(ws)
    title(ws, "Screening Questions",
          "Answer every question. 'Yes' or 'Not sure' tells you which sheets to fill in and which documents "
          "to gather. 'How many?' set the number of columns when this file was built; if it changes, ask for "
          "a rebuild.", year)
    header_row(ws, 4, ["#", "Question", "Answer", "How many?", "Fill in sheet", "Why it matters"])
    answers = (profile or {}).get("answers", {})
    counts = (profile or {}).get("counts", {})
    r = 5
    dv_num = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True,
                            showErrorMessage=True, error="Enter a number (no $ sign needed)")
    ws.add_data_validation(dv_num)
    seen = set()
    for i, q in enumerate(questions, 1):
        if q["id"] in seen:
            raise ValueError(f"duplicate screening id {q['id']}")
        seen.add(q["id"])
        a = ws.cell(r, 1, i)
        a.alignment = Alignment(horizontal="center", vertical="top")
        b = ws.cell(r, 2, fill(q["q"], ph))
        b.alignment = Alignment(wrap_text=True, vertical="top")
        b.border = BORDER
        c = ws.cell(r, 3, answers.get(q["id"]))
        style_input(c, "choice")
        add_name(wb, f"Q_{q['id']}", absref(ws, 3, r))
        d = ws.cell(r, 4)
        if q.get("count"):
            d.value = counts.get(q["count"])
            style_input(d, "number")
            dv_num.add(d.coordinate)
        else:
            d.fill, d.border = FILL_LBL, BORDER
        if q["sheet"] not in sheet_tab:
            raise ValueError(f"screening {q['id']} points to unknown sheet {q['sheet']}")
        tab = sheet_tab[q["sheet"]]
        e = ws.cell(r, 5)
        if q["sheet"] in inc_ids:
            internal_link(e, tab)
        else:
            e.value = f"({tab}: not included)"
            e.font = F_HELP
        f = ws.cell(r, 6, " ".join(x for x in (fill(q.get("count_q", ""), ph), fill(q.get("help", ""), ph)) if x))
        f.font = F_HELP
        f.alignment = Alignment(wrap_text=True, vertical="top")
        r += 1
    dv = DataValidation(type="list", formula1='"Yes,No,Not sure"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"C5:C{r - 1}")
    set_widths(ws, {1: 5, 2: 70, 3: 12, 4: 11, 5: 30, 6: 55})
    ws.freeze_panes = "A5"
    return ws, (5, r - 1)


def expected_text(e):
    """Formula piece for a form date: "By <date>", or "Usually ..." when it isn't verified."""
    when = f'TEXT(Y_{e["key"]},"mmm d, yyyy")'
    if e.get("start"):
        return f'"Usually {fmt_date(e["start"]).split(",")[0]} to "&{when}'
    return ('"By "&' if e.get("status") == "verified" else '"Usually by "&') + when


def next_step(d, steps):
    if d.get("next"):
        return steps[d["next"]]
    frm = d.get("from", "")
    return steps["own"] if not frm or frm.startswith("You") else f"Request a copy from: {frm}"


def build_checklist(wb, docs, folders, qids, ph, year, fed, today="TODAY()"):
    ws = wb.create_sheet("Document Checklist")
    sheet_setup(ws)
    title(ws, "Document Checklist",
          "Built from your Screening answers. Mark each needed document when you have it. If you keep scans in "
          "a Tax folder, save each one in the folder shown under Save in folder. Status follows Have it?: pick "
          "Requested to stop a late reminder, or N/A if a form isn't coming.", year)
    header_row(ws, 4, ["Document", "What it covers", "Who sends it", "Needed?", "Have it?", "Notes",
                       "Save in folder", "Files", "Expected by", "Status", "Next step", "Source"])
    steps = load("structure/documents.json")["next_steps"]
    dates = {e["key"][4:]: e for e in fed.get("form_dates", [])}
    fmap = {f["id"]: f["name"] for f in folders["folders"]}
    dv = DataValidation(type="list", formula1='"Yes,No,Requested,N/A"', allow_blank=True)
    ws.add_data_validation(dv)
    r = 5
    for d in docs:
        a = ws.cell(r, 1, fill(d["doc"], ph))
        a.border = BORDER
        a.alignment = Alignment(wrap_text=True, vertical="top")
        for col, key in ((2, "what"), (3, "from")):
            c = ws.cell(r, col, fill(d.get(key, ""), ph))
            c.font = F_HELP
            c.alignment = Alignment(wrap_text=True, vertical="top")
        if d["needs"] in ("always", "last_year"):
            fx = '="Needed"'
        else:
            for n in d["needs"]:
                if n not in qids:
                    raise ValueError(f"document {d['doc']!r} needs unknown screening id {n}")
            names = [f"Q_{n}" for n in d["needs"]]
            yes = ",".join(f'{q}="Yes",{q}="Not sure"' for q in names)
            no = ",".join(f'{q}="No"' for q in names)
            fx = f'=IF(OR($L{r}="Last year",{yes}),"Needed",IF(AND({no}),"Not needed","Answer screening"))'
        style_formula(ws.cell(r, 4, fx))
        style_input(ws.cell(r, 5), "choice")
        dv.add(f"E{r}")
        style_input(ws.cell(r, 6), "text")
        if d.get("payers"):
            ws.cell(r, 6).value = "Last year: " + "; ".join(d["payers"])
        g = ws.cell(r, 7, f"Tax-{year}/{fmap[d['folder']]}" if d.get("folder") in fmap else None)
        g.font = F_HELP
        h = ws.cell(r, 8, f"=COUNTIF('Files Received'!$A:$A,A{r})")
        style_formula(h)
        h.number_format = NUMFMT["number"]
        h.alignment = Alignment(horizontal="center")
        due = dates[d["due"]] if d.get("due") else None
        x = expected_text(due) if due else '"No set date"'
        ws.cell(r, 9, f'=IF(D{r}="Needed",{x},"")')
        late = f'IF(Y_{due["key"]}<{today},"{LATE}","Waiting")' if due else '"Waiting"'
        ws.cell(r, 10, f'=IF(D{r}<>"Needed",D{r},IF(E{r}="Yes","Received",IF(E{r}="N/A","Waived / not coming",'
                       f'IF(E{r}="Requested","Waiting",{late}))))')
        ws.cell(r, 11, fill(next_step(d, steps), ph))
        ws.cell(r, 12, "Last year" if d.get("last_year") else "Screening")
        style_formula(ws.cell(r, 9))
        style_formula(ws.cell(r, 10))
        for col in (9, 10, 11, 12):
            ws.cell(r, col).alignment = Alignment(wrap_text=True, vertical="top")
        for col in (11, 12):
            ws.cell(r, col).font = F_HELP
        r += 1
    last = r - 1
    rng = f"A5:G{last}"
    ws.conditional_formatting.add(f"J5:J{last}", FormulaRule(
        formula=['LEFT($J5,4)="Late"'], fill=PatternFill("solid", bgColor="C00000"), font=Font(color="FFFFFF", bold=True)))
    ws.conditional_formatting.add(rng, FormulaRule(formula=['AND($D5="Needed",$E5<>"Yes",$E5<>"N/A")'], fill=FILL_RED))
    ws.conditional_formatting.add(rng, FormulaRule(formula=['AND($D5="Needed",$E5="Yes")'], fill=FILL_GREEN))
    ws.conditional_formatting.add(f"A5:L{last}", FormulaRule(
        formula=['OR($D5="Not needed",AND($D5="Needed",$E5="N/A"))'], font=Font(color="A6A6A6")))
    add_name(wb, "DOC_NEEDED", absref(ws, 4, 5, 4, last))
    add_name(wb, "DOC_HAVE", absref(ws, 5, 5, 5, last))
    add_name(wb, "DOC_STATUS", absref(ws, 10, 5, 10, last))
    set_widths(ws, {1: 42, 2: 48, 3: 26, 4: 16, 5: 12, 6: 30, 7: 34, 8: 8, 9: 24, 10: 20, 11: 48, 12: 12})
    ws.freeze_panes = "B5"
    return ws


def build_files_received(wb, year):
    ws = wb.create_sheet("Files Received")
    sheet_setup(ws)
    title(ws, "Files Received", "One row per file found in your Tax folder, with a link to open it. Updated each "
          "time Claude checks the folder. The Notes column is yours.", year)
    header_row(ws, 4, ["Checklist document", "File", "Folder", "Date added", "Notes", "Added by"])
    ws.cell(5, 1, "No files checked yet. Ask Claude to check your Tax folder.").font = F_HELP
    set_widths(ws, {1: 42, 2: 50, 3: 28, 4: 12, 5: 40, 6: 18})
    ws.freeze_panes = "A5"
    return ws


def build_limits(wb, fed, mods, ph, year):
    ws = wb.create_sheet(f"{year} Limits")
    sheet_setup(ws)
    title(ws, "Tax Year Limits & Key Numbers", "Reference values used in this organizer. Your preparer applies "
          "the actual rules.", year)
    header_row(ws, 4, ["Item", "Value", "Status", "Source"])
    r = 5

    def group(name, values):
        nonlocal r
        ws.cell(r, 1, name).font = F_HEAD
        r += 1
        for v in values:
            style_label(ws.cell(r, 1, fill(v["label"], ph)))
            c = ws.cell(r, 2, v["value"])
            c.font = F_BOLD
            if v.get("fmt") in NUMFMT:
                c.number_format = NUMFMT[v["fmt"]]
            if isinstance(v["value"], (int, float)) and not isinstance(v["value"], bool):
                add_name(wb, f"Y_{v['key']}", absref(ws, 2, r))
            s = ws.cell(r, 3, v.get("status"))
            if v.get("status") == "verify":
                s.fill = FILL_RED
            src = ws.cell(r, 4, v.get("source"))
            src.font = F_HELP
            src.alignment = Alignment(wrap_text=True, vertical="top")
            r += 1

    group("Federal", fed["values"])
    ws.cell(r, 1, "When forms usually arrive").font = F_HEAD
    r += 1
    for e in fed.get("form_dates", []):
        style_label(ws.cell(r, 1, e["label"]))
        c = ws.cell(r, 2, dt.date.fromisoformat(e["value"]))
        c.font, c.number_format, c.alignment = F_BOLD, "mmm d, yyyy", Alignment(horizontal="left")
        add_name(wb, f"Y_{e['key']}", absref(ws, 2, r))
        s = ws.cell(r, 3, e.get("status"))
        if e.get("status") == "verify":
            s.fill = FILL_RED
        src = ws.cell(r, 4, e.get("source"))
        src.font, src.alignment = F_HELP, Alignment(wrap_text=True, vertical="top")
        r += 1
    for m in mods:
        if m.get("values"):
            group(m["name"], m["values"])
    ws.cell(r, 1, "Notes for this year").font = F_HEAD
    r += 1
    for n in fed.get("notes", []) + [n for m in mods for n in m.get("notes", [])]:
        c = ws.cell(r, 1, "• " + fill(n, ph))
        c.font = F_HELP
        r += 1
    ws.cell(r + 1, 1, "Status key: " + fed["_status_legend"]).font = F_HELP
    set_widths(ws, {1: 58, 2: 22, 3: 11, 4: 70})
    return ws


def build_start(wb, ws, fed, mods, profile, year, scr_rng, order_tabs, not_inc_tabs, blank):
    sheet_setup(ws)
    ws["A1"] = f"{year} Tax Organizer"
    ws["A1"].font = Font(name="Calibri", size=20, bold=True, color=NAVY)
    hh = (profile or {}).get("household_name") or "Your household"
    a2 = f"Prepared for: {hh}"
    if (profile or {}).get("preparer"):
        a2 += f"   |   Preparer: {profile['preparer']}"
    if (profile or {}).get("preparer_portal"):
        a2 += f"   |   Portal: {profile['preparer_portal']}"
    ws["A2"] = a2
    ws["A2"].font = F_BOLD
    if mods:
        parts = []
        for i, m in enumerate(mods):
            s = m["name"]
            if m.get("start_label"):
                s += f" ({m['start_label']})"
            elif m.get("no_income_tax"):
                s += " (no state income tax return)"
            elif i > 0:
                s += " (other state)"
            parts.append(s)
        ws["A3"] = "States: " + "; ".join(parts)
        ws["A3"].font = F_HELP
    r = 5

    def head(t):
        nonlocal r
        ws.cell(r, 1, t).font = F_HEAD
        r += 1

    def line(t, font=None, indent=0):
        nonlocal r
        c = ws.cell(r, 1, t)
        c.alignment = Alignment(wrap_text=True, vertical="top", indent=indent)
        if font:
            c.font = font
        r += 1

    head("How to use this workbook")
    line("1. Answer every question on the Screening sheet (Yes / No / Not sure).")
    line("2. Fill in the yellow cells on each sheet the Screening sheet points you to. Leave anything that doesn't apply blank.")
    line("3. Gather the documents marked Needed on the Document Checklist, and mark them as you get them.")
    line("Using a Tax folder? Save each document in the numbered folder shown under Save in folder, then ask Claude to \"check my tax folder\" to see what's received and what's still missing.", F_HELP, 2)
    line("Status on the checklist follows Have it?. Yes = received, Requested = keep waiting with no late reminder, N/A = not coming this year.", F_HELP, 2)
    line("4. Write anything you're unsure about on Questions for Preparer.")
    line("5. When you're done, say \"share with my preparer\" in Claude. Claude writes a one-page summary for your preparer and helps you share the Tax folder or upload it to their secure portal.")
    line("Someone helping you gather documents? Say \"add a helper\" in Claude to share the Tax folder with them.", F_HELP, 2)
    r += 1
    head("Privacy")
    line("Don't type full Social Security numbers, bank account numbers, or passwords into this file. Give those to your preparer through a secure channel.")
    r += 1
    head("Helpers")
    for col, t in ((1, "Name"), (2, "Email, access and date")):
        ws.cell(r, col, t).font = F_BOLD
    r += 1
    c = ws.cell(r, 1, "Nobody yet. Say \"add a helper\" in Claude to share your Tax folder with someone helping you gather documents.")
    c.font, c.border = F_HELP, BORDER
    ws.cell(r, 2).border = BORDER
    add_name(wb, "HELPERS", absref(ws, 1, r, 2, r))
    r += 2
    head("Color key")
    for fl, t in ((FILL_IN, "Yellow: type your answers here"), (FILL_FX, "Green: calculated for you"),
                  (FILL_LBL, "Grey: labels")):
        ws.cell(r, 1).fill = fl
        ws.cell(r, 1).border = BORDER
        ws.cell(r, 2, t)
        r += 1
    r += 1
    head("Progress")
    crng = f"Screening!$C${scr_rng[0]}:$C${scr_rng[1]}"
    prog = [("Screening questions answered", f'=COUNTA({crng})&" of "&ROWS({crng})'),
            ("Documents needed", '=COUNTIF(DOC_NEEDED,"Needed")'),
            ("Documents received", '=COUNTIFS(DOC_NEEDED,"Needed",DOC_HAVE,"Yes")')]
    for lbl, fx in prog:
        style_label(ws.cell(r, 1, lbl))
        style_formula(ws.cell(r, 2, fx))
        r += 1
    style_label(ws.cell(r, 1, "Documents still missing"))
    style_formula(ws.cell(r, 2, f"=B{r + 1}+B{r + 2}"))
    r += 1
    for lbl, crit in (("    Waiting", "Waiting"), ("    Late, follow up", "Late*"), ("Waived / not coming", "Waived*")):
        style_label(ws.cell(r, 1, lbl))
        style_formula(ws.cell(r, 2, f'=COUNTIF(DOC_STATUS,"{crit}")'))
        r += 1
    r += 1
    head("Key dates")
    dates = [(f"Q{i} estimated payment", d) for i, d in enumerate(fed["estimated_payment_due_dates"], 1)]
    dates += [("Filing deadline", fed["filing_deadline"]), ("Extended deadline", fed["extension_deadline"])]
    for lbl, d in dates:
        style_label(ws.cell(r, 1, lbl))
        c = ws.cell(r, 2, dt.date.fromisoformat(d))
        c.number_format = "mmm d, yyyy"
        c.alignment = Alignment(horizontal="left")
        r += 1
    r += 1
    head("Sheets in this workbook")
    for tab in order_tabs:
        internal_link(ws.cell(r, 1), tab)
        r += 1
    for tab in not_inc_tabs:
        ws.cell(r, 1, f"({tab}: not included)").font = F_HELP
        r += 1
    if not_inc_tabs:
        line("Sheets marked not included were left out because every screening answer for them is No. Change the "
             "answer to Yes or Not sure and ask for a rebuild to add them.", F_HELP)
    r += 1
    line("This organizer collects information for your preparer. It does not calculate your tax.", F_HELP)
    set_widths(ws, {1: 60, 2: 50})


# ---------------------------------------------------------------- build
def build(profile, year, out, blank=False, today="TODAY()"):
    fed = load(f"config/federal/{year}.json")
    codes = []
    if profile:
        for st in [profile.get("state")] + list(profile.get("other_states", [])):
            if st and st not in codes:
                codes.append(st)
    mods, warnings = load_modules(year, codes)
    questions, sheets, docs = merge(fed, mods)
    docs = seed_last_year(docs, None if blank else profile)
    ph = build_placeholders(fed, mods)
    folders = load("structure/folders.json")
    prof = None if blank else profile
    inc = [s for s in sheets if included(s, prof)]
    asked = {q["sheet"] for q in questions}
    # A left-out sheet no screening question points to (HSA Ledger) isn't listed.
    not_inc = [s for s in sheets if not included(s, prof) and s["id"] in asked]
    inc_ids = {s["id"] for s in inc}
    sheet_tab = {s["id"]: fill(s["tab"], ph) for s in sheets}
    tabs = [sheet_tab[s["id"]] for s in inc]
    if len(set(tabs)) != len(tabs):
        raise ValueError(f"duplicate tab names: {tabs}")
    for t in tabs:
        if len(t) > 31 or any(ch in t for ch in "[]:*?/\\"):
            raise ValueError(f"bad tab name {t!r}")

    wb = Workbook()
    start = wb.active
    start.title = "Start Here"
    dvs = Validations()
    scr, scr_rng = build_screening(wb, questions, sheet_tab, inc_ids, prof, ph, year)
    build_checklist(wb, docs, folders, {q["id"] for q in questions}, ph, year, fed, today)
    build_files_received(wb, year)
    build_limits_later = []
    for s in inc:
        draw_sheet(wb, s, ph, prof, year, dvs)
    build_limits(wb, fed, mods, ph, year)
    order = [ws.title for ws in wb.worksheets if ws.title != "Start Here"]
    build_start(wb, start, fed, mods, prof, year, scr_rng, order, [sheet_tab[s["id"]] for s in not_inc], blank)
    wb.save(out)
    return {"warnings": warnings, "states": codes, "sheets": [ws.title for ws in wb.worksheets],
            "questions": len(questions), "documents": len(docs)}


def all_yes_profile(states, year):
    fed_q = load("structure/screening.json")["questions"]
    mods, _ = load_modules(year, states)
    qs = fed_q + [q for m in mods for q in m.get("screening", [])]
    return {"household_name": "Test Household", "state": states[0] if states else None,
            "other_states": states[1:], "answers": {q["id"]: "Yes" for q in qs},
            "counts": {"rental_properties": 2, "business_entities": 2, "businesses": 2}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile")
    ap.add_argument("--states", help="comma list; builds an all-Yes profile")
    ap.add_argument("--blank", action="store_true")
    ap.add_argument("--year", type=int, default=2026)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.profile:
        with open(a.profile) as f:
            prof = json.load(f)
    elif a.states:
        prof = all_yes_profile(a.states.split(","), a.year)
    else:
        prof = None
    info = build(prof, a.year, a.out, blank=a.blank or prof is None)
    print(json.dumps(info, indent=1))
    sys.exit(0)
