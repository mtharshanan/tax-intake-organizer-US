#!/usr/bin/env python3
"""Build a tax organizer (intake) workbook for one taxpayer household.

Usage:
    python3 build_workbook.py --year 2026 [--state CA] [--other-states NV,TX] [--profile profile.json]
                              [--all-sheets] --out "Tax Organizer 2026.xlsx"

Structure comes from sections.py. Every year-specific number comes from
config/federal/<year>.json (and config/states/<ST>/<year>.json when --state is given),
so a new tax year needs a new JSON file, not code changes.
"""
import argparse
import copy
import datetime as dt
import json
import re
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sections  # noqa: E402

SKILL_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = SKILL_DIR / "config"

# ---- styles ---------------------------------------------------------------------------
NAVY = "1F3864"
F_TITLE = Font(name="Calibri", size=16, bold=True, color=NAVY)
F_H = Font(name="Calibri", size=12, bold=True, color=NAVY)
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_INPUT = Font(name="Calibri", size=11, color="0000FF")
F_HELP = Font(name="Calibri", size=9, italic=True, color="595959")
F_BOLD = Font(name="Calibri", size=11, bold=True)
F_LINK = Font(name="Calibri", size=11, color="0563C1", underline="single")
FILL_HDR = PatternFill("solid", fgColor=NAVY)
FILL_INPUT = PatternFill("solid", fgColor="FFF2CC")
FILL_CALC = PatternFill("solid", fgColor="E2EFDA")
FILL_LABEL = PatternFill("solid", fgColor="F2F2F2")
FILL_RED = PatternFill("solid", fgColor="F8CBAD")
FILL_GREEN = PatternFill("solid", fgColor="C6EFCE")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
MAX_REPEAT = 12  # most properties / businesses given their own column
FMT = {"currency": '"$"#,##0;[Red]-"$"#,##0', "percent": "0.0%", "date": "mm/dd/yyyy", "number": "#,##0"}


# ---- config ---------------------------------------------------------------------------
def load_state_module(year, code):
    code = code.upper()
    st_path = CONFIG_DIR / "states" / code / f"{year}.json"
    if st_path.exists():
        return json.loads(st_path.read_text())
    empty = {"state": code, "values": [], "screening": [], "sheets": [], "documents": []}
    none_path = CONFIG_DIR / "states" / "no_income_tax" / f"{year}.json"
    no_tax = json.loads(none_path.read_text()) if none_path.exists() else {"states": {}}
    if code in no_tax["states"]:
        name = no_tax["states"][code]
        return empty | {"name": name, "no_income_tax": True,
                        "notes": [no_tax["note"].replace("{state_name}", name)]}
    print(f"WARNING: no state module at {st_path}; the workbook will only have a placeholder sheet for {code}.")
    return empty | {"name": code, "_placeholder": True}


def load_config(year, states):
    """states: list of two-letter codes, home state first, then other states lived or worked in."""
    fed_path = CONFIG_DIR / "federal" / f"{year}.json"
    if not fed_path.exists():
        sys.exit(f"No federal config for {year}: create {fed_path} (copy the latest year and update it).")
    fed = json.loads(fed_path.read_text())
    seen, mods = set(), []
    for code in states:
        if code and code.upper() not in seen:
            seen.add(code.upper())
            mods.append(load_state_module(year, code))
    return fed, mods


def fmt_value(v, kind):
    if kind == "currency" and isinstance(v, (int, float)):
        return f"${v:,.0f}"
    if kind == "percent" and isinstance(v, (int, float)):
        return f"{v * 100:g}%"
    return str(v)


def placeholders(fed, states):
    ph = {"tax_year": str(fed["tax_year"])}
    for i, d in enumerate(fed["estimated_payment_due_dates"], 1):
        ph[f"due_{i}"] = dt.date.fromisoformat(d).strftime("%b %-d, %Y")
    for v in fed["values"] + [x for st in states for x in st["values"]]:
        ph[v["key"]] = fmt_value(v["value"], v.get("fmt"))
    if states:
        ph["state_name"] = states[0].get("name", states[0]["state"])
    return ph


class SafeDict(dict):
    def __missing__(self, k):
        return "{" + k + "}"


def fill(text, ph):
    return text.format_map(SafeDict(ph)) if text else text


# ---- workbook helpers -----------------------------------------------------------------
class Builder:
    def __init__(self, fed, states, profile, all_sheets):
        self.fed, self.states, self.profile, self.all_sheets = fed, states, profile, all_sheets
        self.ph = placeholders(fed, states)
        self.wb = Workbook()
        self.answers = profile.get("answers", {})
        self.prefill = profile.get("prefill", {})
        self.row_overrides = profile.get("rows", {})
        self.counts = profile.get("counts", {})
        self.screening = copy.deepcopy(sections.SCREENING)
        self.sheets = copy.deepcopy(sections.SHEETS)
        self.documents = copy.deepcopy(sections.DOCUMENTS)
        self.folder_names = {f["id"]: f["name"] for f in sections.FOLDERS}
        idx = next(i for i, s in enumerate(self.sheets) if s["id"] == "payments")
        for st in states:
            self.screening += st.get("screening", [])
            state_sheets = st.get("sheets", [])
            if st.get("_placeholder"):
                state_sheets = [{"id": f"state_{st['state']}", "tab": f"State - {st['state']}", "title": f"{st['state']} State Information",
                                 "intro": "No state module exists yet for this state and year. Use this sheet for notes; "
                                          "your preparer will ask for state-specific items.",
                                 "blocks": [{"type": "table", "id": f"state_notes_{st['state']}", "rows": 10,
                                             "columns": [{"name": "Item", "kind": "text", "width": 30},
                                                         {"name": "Details", "kind": "text", "width": 60}]}]}]
            self.sheets[idx:idx] = state_sheets
            idx += len(state_sheets)
            self._add_documents(st.get("documents", []))
        self.sheet_tab = {s["id"]: s["tab"] for s in self.sheets}
        self.included = {s["id"] for s in self.sheets if self._include(s)}

    def _add_documents(self, docs):
        """Add state documents; one that is already listed (e.g. "Other state's tax return")
        gets the new screening questions added to its needs instead of a second row."""
        by_name = {d["doc"]: d for d in self.documents}
        for d in docs:
            if d["doc"] in by_name:
                old = by_name[d["doc"]]
                if old["needs"] != "always":
                    old["needs"] = "always" if d["needs"] == "always" else old["needs"] + [q for q in d["needs"] if q not in old["needs"]]
            else:
                d = copy.deepcopy(d)
                self.documents.append(d)
                by_name[d["doc"]] = d

    # A sheet is left out only when every screening question that triggers it is "No".
    def _include(self, sheet):
        if self.all_sheets or not sheet.get("applies_if"):
            return True
        return any(self.answers.get(q, "") != "No" for q in sheet["applies_if"])

    def name(self, nm, ws, ref):
        abs_ref = re.sub(r"([A-Z]+)(\d+)", r"$\1$\2", ref)
        dn = DefinedName(nm, attr_text=f"'{ws.title}'!{abs_ref}")
        self.wb.defined_names[nm] = dn

    def dv(self, ws, kind, cells, options=None):
        if kind == "yesno":
            options = sections.YESNO
        if kind in ("yesno", "choice"):
            v = DataValidation(type="list", formula1='"' + ",".join(options) + '"', allow_blank=True)
        elif kind == "date":
            v = DataValidation(type="date", operator="greaterThan", formula1="DATE(1900,1,1)", allow_blank=True,
                               error="Enter a date like 04/15/2026", showErrorMessage=True)
        elif kind in ("currency", "number"):
            v = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True,
                               error="Enter a number (no $ sign needed)", showErrorMessage=True)
        else:
            return
        ws.add_data_validation(v)
        v.add(cells)

    def input_cell(self, c, kind):
        c.fill, c.font, c.border = FILL_INPUT, F_INPUT, BOX
        c.alignment = Alignment(vertical="top", wrap_text=kind == "text")
        if kind in FMT:
            c.number_format = FMT[kind]

    def widths(self, ws, widths):
        for col, w in widths.items():
            ws.column_dimensions[col].width = max(ws.column_dimensions[col].width or 0, w)

    def header_row(self, ws, r, labels, start_col=1):
        for i, lab in enumerate(labels):
            c = ws.cell(r, start_col + i, lab)
            c.font, c.fill, c.border, c.alignment = F_HDR, FILL_HDR, BOX, Alignment(wrap_text=True, vertical="center")
        ws.row_dimensions[r].height = 45 if max(len(str(x or "")) for x in labels) > 34 else 30

    def sheet_title(self, ws, title, intro):
        ws["A1"] = fill(title, self.ph) + f"  |  Tax Year {self.fed['tax_year']}"
        ws["A1"].font = F_TITLE
        ws["A2"] = fill(intro or "", self.ph)
        ws["A2"].font = F_HELP
        ws["A2"].alignment = Alignment(wrap_text=False)
        ws.sheet_view.showGridLines = False
        return 4

    # ---- blocks -----------------------------------------------------------------------
    def block_fields(self, ws, r, blk):
        both = blk.get("both")
        self.header_row(ws, r, ["Question", "You" if both else "Answer", "Spouse" if both else "", "Notes / help"])
        if not both:
            ws.cell(r, 3).value = None
            ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        r += 1
        ids, formulas = {}, []
        rows = blk["rows"]
        for f in rows:
            a = ws.cell(r, 1, fill(f["label"], self.ph))
            a.alignment, a.border, a.fill = WRAP, BOX, FILL_LABEL
            cols = [2, 3] if both else [2]
            if f.get("id"):
                ids[f["id"]] = {col: f"{get_column_letter(col)}{r}" for col in cols}
            for col in cols:
                c = ws.cell(r, col)
                if f["kind"] == "formula":
                    c.fill, c.border, c.font = FILL_CALC, BOX, F_BOLD
                    formulas.append((c, f["formula"]))  # resolved below
                else:
                    self.input_cell(c, f["kind"])
                    self.dv(ws, f["kind"], c.coordinate, f.get("options"))
            if not both:
                ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
            h = ws.cell(r, 4, fill(f.get("help", ""), self.ph))
            h.font, h.alignment = F_HELP, WRAP
            pre = self.prefill.get(f.get("id")) if f.get("id") else None
            if pre is not None:
                vals = pre if isinstance(pre, list) else [pre]
                for col, val in zip(cols, vals):
                    ws.cell(r, col).value = val
            r += 1
        # resolve formulas now that all ids in the block are known
        for c, tpl in formulas:
            col = c.column
            c.value = re.sub(r"\{(\w+)\}", lambda m: f"N({ids[m.group(1)][col]})", tpl)
        self.widths(ws, {"A": 52, "B": 18, "C": 18, "D": 50})
        return r + 1

    def count(self, key, default):
        n = self.counts.get(key)
        return max(1, min(int(n), MAX_REPEAT)) if isinstance(n, (int, float)) and n > 0 else default

    def expand_columns(self, cols):
        out = []
        for c in cols:
            if "repeat" in c:
                for i in range(1, self.count(c["repeat"], c.get("default", 1)) + 1):
                    out.append({k: v for k, v in c.items() if k not in ("repeat", "default")} | {"name": c["name"].replace("{n}", str(i))})
            else:
                out.append(c)
        return out

    def block_table(self, ws, r, blk):
        cols = self.expand_columns(blk["columns"])
        labels = [fill(x, self.ph) for x in blk.get("labels", [])]
        n = len(labels) if labels else self.row_overrides.get(blk["id"], blk.get("rows", 5))
        if not labels and blk.get("rows_count") and blk["id"] not in self.row_overrides:
            n = max(n, self.count(blk["rows_count"], n))
        self.header_row(ws, r, [fill(c["name"], self.ph) for c in cols])
        first = r + 1
        for i in range(n):
            rr = first + i
            for j, col in enumerate(cols, 1):
                c = ws.cell(rr, j)
                if col["kind"] == "label":
                    c.value = labels[i]
                    c.fill, c.border, c.alignment = FILL_LABEL, BOX, WRAP
                elif col["kind"] == "rowformula":
                    pass  # filled once the row range is known
                else:
                    self.input_cell(c, col["kind"])
        last = first + n - 1
        # rowformula: {c3} = this row's cell in column 3, {r3} = column 3's whole data range
        for j, col in enumerate(cols, 1):
            if col["kind"] == "rowformula":
                for rr in range(first, last + 1):
                    f = re.sub(r"\{c(\d+)\}", lambda m: f"{get_column_letter(int(m.group(1)))}{rr}", col["formula"])
                    f = re.sub(r"\{r(\d+)\}", lambda m: f"${get_column_letter(int(m.group(1)))}${first}:${get_column_letter(int(m.group(1)))}${last}", f)
                    c = ws.cell(rr, j, f)
                    c.fill, c.border, c.font, c.alignment = FILL_CALC, BOX, F_HELP, WRAP
        for j, col in enumerate(cols, 1):
            L = get_column_letter(j)
            if col["kind"] not in ("label", "rowformula"):
                self.dv(ws, col["kind"], f"{L}{first}:{L}{last}", col.get("options"))
            self.widths(ws, {L: col.get("width", 15)})
        r = last + 1
        if blk.get("total"):
            ws.cell(r, 1, "Total").font = F_BOLD
            for j, col in enumerate(cols, 1):
                if col["kind"] == "currency":
                    L = get_column_letter(j)
                    c = ws.cell(r, j, f"=SUM({L}{first}:{L}{last})")
                    c.font, c.fill, c.border, c.number_format = F_BOLD, FILL_CALC, BOX, FMT["currency"]
                    self.name(f"T_{blk['id']}_{j}", ws, f"{L}{r}")
            r += 1
        return r + 1

    def block_heading(self, ws, r, blk):
        ws.cell(r, 1, fill(blk["text"], self.ph)).font = F_H
        return r + 1

    def block_note(self, ws, r, blk):
        c = ws.cell(r, 1, "Note: " + fill(blk["text"], self.ph))
        c.font = F_HELP
        return r + 2

    def build_sheet(self, s):
        ws = self.wb.create_sheet(s["tab"][:31])
        r = self.sheet_title(ws, s["title"], s.get("intro"))
        for blk in s["blocks"]:
            r = getattr(self, "block_" + blk["type"])(ws, r, blk)
        ws.freeze_panes = "A4"
        return ws

    # ---- fixed sheets ------------------------------------------------------------------
    def build_screening(self):
        ws = self.wb.create_sheet("Screening")
        r = self.sheet_title(ws, "Screening Questions",
                             "Answer every question. 'Yes' or 'Not sure' tells you which sheets to fill in and which documents to gather. "
                             "'How many?' set the number of columns when this file was built; if it changes, ask for a rebuild.")
        self.header_row(ws, r, ["#", "Question", "Answer", "How many?", "Fill in sheet", "Why it matters"])
        r += 1
        first = r
        for i, q in enumerate(self.screening, 1):
            ws.cell(r, 1, i).alignment = Alignment(horizontal="center", vertical="top")
            qc = ws.cell(r, 2, fill(q["q"], self.ph))
            qc.alignment, qc.border = WRAP, BOX
            a = ws.cell(r, 3, self.answers.get(q["id"]))
            self.input_cell(a, "choice")
            self.name(f"Q_{q['id']}", ws, f"C{r}")
            if q.get("count"):
                k = ws.cell(r, 4, self.counts.get(q["count"]))
                self.input_cell(k, "number")
                k.comment = None
                self.dv(ws, "number", k.coordinate)
            else:
                ws.cell(r, 4).fill = FILL_LABEL
            ws.cell(r, 4).border = BOX
            tab = self.sheet_tab.get(q["sheet"], "")
            g = ws.cell(r, 5)
            if q["sheet"] in self.included:
                g.value = tab
                g.hyperlink = f"#'{tab}'!A1"
                g.font = F_LINK
            else:
                g.value = f"({tab}: not included)"
                g.font = F_HELP
            g.alignment = WRAP
            h = ws.cell(r, 6, fill(" ".join(x for x in [q.get("count_q", ""), q.get("help", "")] if x), self.ph))
            h.font, h.alignment = F_HELP, WRAP
            r += 1
        last = r - 1
        v = DataValidation(type="list", formula1='"Yes,No,Not sure"', allow_blank=True)
        ws.add_data_validation(v)
        v.add(f"C{first}:C{last}")
        self.screen_range = (ws.title, first, last)
        self.widths(ws, {"A": 5, "B": 70, "C": 12, "D": 11, "E": 30, "F": 55})
        ws.freeze_panes = "A5"
        return ws

    def build_checklist(self):
        ws = self.wb.create_sheet("Document Checklist")
        r = self.sheet_title(ws, "Document Checklist",
                             "Built from your Screening answers. Mark each needed document when you have it. "
                             "If you keep scans in a Tax folder, save each one in the folder shown in the last column.")
        self.header_row(ws, r, ["Document", "What it covers", "Who sends it", "Needed?", "Have it?", "Notes", "Save in folder"])
        r += 1
        first = r
        for d in self.documents:
            ws.cell(r, 1, d["doc"]).border = BOX
            ws.cell(r, 2, fill(d["what"], self.ph)).font = F_HELP
            ws.cell(r, 3, d["from"]).font = F_HELP
            if d["needs"] == "always":
                f = '="Needed"'
            else:
                qs = [f"Q_{q}" for q in d["needs"]]
                yes = ",".join(f'{q}="Yes",{q}="Not sure"' for q in qs)
                allno = ",".join(f'{q}="No"' for q in qs)
                f = f'=IF(OR({yes}),"Needed",IF(AND({allno}),"Not needed","Answer screening"))'
            n = ws.cell(r, 4, f)
            n.fill, n.border, n.font = FILL_CALC, BOX, F_BOLD
            self.input_cell(ws.cell(r, 5), "choice")
            self.input_cell(ws.cell(r, 6), "text")
            folder = self.folder_names.get(d.get("folder"), "")
            ws.cell(r, 7, f"Tax-{self.fed['tax_year']}/{folder}" if folder else "").font = F_HELP
            r += 1
        last = r - 1
        v = DataValidation(type="list", formula1='"Yes,No,Requested,N/A"', allow_blank=True)
        ws.add_data_validation(v)
        v.add(f"E{first}:E{last}")
        rng = f"A{first}:G{last}"
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'AND($D{first}="Needed",$E{first}<>"Yes")'], fill=FILL_RED))
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'AND($D{first}="Needed",$E{first}="Yes")'], fill=FILL_GREEN))
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'$D{first}="Not needed"'], font=Font(color="A6A6A6")))
        self.wb.defined_names["DOC_NEEDED"] = DefinedName("DOC_NEEDED", attr_text=f"'{ws.title}'!$D${first}:$D${last}")
        self.wb.defined_names["DOC_HAVE"] = DefinedName("DOC_HAVE", attr_text=f"'{ws.title}'!$E${first}:$E${last}")
        self.widths(ws, {"A": 42, "B": 48, "C": 26, "D": 16, "E": 12, "F": 30, "G": 34})
        ws.freeze_panes = "A5"
        return ws

    def build_reference(self):
        ws = self.wb.create_sheet(f"{self.fed['tax_year']} Limits")
        r = self.sheet_title(ws, "Tax Year Limits & Key Numbers",
                             "Reference values used in this organizer. Your preparer applies the actual rules.")
        self.header_row(ws, r, ["Item", "Value", "Status", "Source"])
        r += 1
        groups = [("Federal", self.fed["values"])]
        for st in self.states:
            if st.get("values"):
                groups.append((st.get("name", st["state"]), st["values"]))
        for gname, vals in groups:
            ws.cell(r, 1, gname).font = F_H
            r += 1
            for v in vals:
                ws.cell(r, 1, v["label"]).border = BOX
                c = ws.cell(r, 2, v["value"])
                c.border, c.font = BOX, F_BOLD
                if v.get("fmt") in FMT:
                    c.number_format = FMT[v["fmt"]]
                s = ws.cell(r, 3, v.get("status", ""))
                s.border = BOX
                if v.get("status") == "verify":
                    s.fill = FILL_RED
                ws.cell(r, 4, v.get("source", "")).font = F_HELP
                if isinstance(v["value"], (int, float)):
                    self.name(f"Y_{v['key']}", ws, f"B{r}")
                r += 1
            r += 1
        notes = self.fed.get("notes", []) + [fill(n, self.ph) for st in self.states for n in st.get("notes", [])]
        if notes:
            ws.cell(r, 1, "Notes for this year").font = F_H
            r += 1
            for n in notes:
                ws.cell(r, 1, "• " + n).font = F_HELP
                r += 1
        ws.cell(r + 1, 1, "Status key: " + self.fed.get("_status_legend", "")).font = F_HELP
        self.widths(ws, {"A": 58, "B": 22, "C": 11, "D": 70})
        return ws

    def build_start(self, ws):
        fed, p = self.fed, self.profile
        ws.title = "Start Here"
        ws.sheet_view.showGridLines = False
        who = p.get("household_name") or "Your household"
        ws["A1"] = f"{fed['tax_year']} Tax Organizer"
        ws["A1"].font = Font(size=20, bold=True, color=NAVY)
        ws["A2"] = f"Prepared for: {who}" + (f"   |   Preparer: {p['preparer']}" if p.get("preparer") else "")
        ws["A2"].font = F_BOLD
        if self.states:
            def label(st, i):
                nm = st.get("name", st["state"])
                if st.get("start_label"):
                    return f"{nm} ({st['start_label']})"
                if st.get("no_income_tax"):
                    return f"{nm} (no state income tax return)"
                return nm + ("" if i == 0 else " (other state)")
            ws["A3"] = "States: " + "; ".join(label(st, i) for i, st in enumerate(self.states))
            ws["A3"].font = F_HELP
        r = 4
        ws.cell(r, 1, "How to use this workbook").font = F_H
        steps = [
            "1. Answer every question on the Screening sheet (Yes / No / Not sure).",
            "2. Fill in the yellow cells on each sheet the Screening sheet points you to. Leave anything that doesn't apply blank.",
            "3. Gather the documents marked Needed on the Document Checklist, and mark them as you get them.",
            "   Using a Tax folder? Save each document in the numbered folder shown in the checklist's last column,",
            "   then ask Claude to \"check my tax folder\" to see what's received and what's still missing.",
            "4. Write anything you're unsure about on Questions for Preparer.",
            "5. Send this file and your documents (or the whole Tax folder) to your preparer through their secure portal.",
        ]
        for s in steps:
            r += 1
            ws.cell(r, 1, s)
        r += 2
        ws.cell(r, 1, "Privacy").font = F_H
        r += 1
        ws.cell(r, 1, "Don't type full Social Security numbers, bank account numbers, or passwords into this file. "
                      "Give those to your preparer through a secure channel.").font = F_HELP
        r += 2
        ws.cell(r, 1, "Color key").font = F_H
        for label, fl in [("Yellow cell with blue text: you fill this in", FILL_INPUT),
                          ("Green cell: calculated for you, don't type here", FILL_CALC),
                          ("Grey cell: question or label", FILL_LABEL)]:
            r += 1
            ws.cell(r, 1, "").fill = fl
            ws.cell(r, 2, label)
        r += 2
        ws.cell(r, 1, "Progress").font = F_H
        sname, a, b = self.screen_range
        rng = f"'{sname}'!C{a}:C{b}"
        prog = [
            ("Screening questions answered", f'=COUNTA({rng})&" of "&ROWS({rng})'),
            ("Documents needed", '=COUNTIF(DOC_NEEDED,"Needed")'),
            ("Documents received", '=COUNTIFS(DOC_NEEDED,"Needed",DOC_HAVE,"Yes")'),
            ("Documents still missing", '=COUNTIF(DOC_NEEDED,"Needed")-COUNTIFS(DOC_NEEDED,"Needed",DOC_HAVE,"Yes")'),
        ]
        for label, f in prog:
            r += 1
            ws.cell(r, 1, label)
            c = ws.cell(r, 2, f)
            c.fill, c.font, c.border = FILL_CALC, F_BOLD, BOX
        r += 2
        ws.cell(r, 1, "Key dates").font = F_H
        dates = [(f"Q{i} estimated payment", d) for i, d in enumerate(fed["estimated_payment_due_dates"], 1)]
        dates += [("Filing deadline", fed["filing_deadline"]), ("Extended deadline (if you file an extension)", fed["extension_deadline"])]
        for label, d in dates:
            r += 1
            ws.cell(r, 1, label)
            c = ws.cell(r, 2, dt.date.fromisoformat(d))
            c.number_format = "mmm d, yyyy"
        r += 2
        ws.cell(r, 1, "Sheets in this workbook").font = F_H
        for name in self.wb.sheetnames[1:]:
            r += 1
            c = ws.cell(r, 1, name)
            c.hyperlink, c.font = f"#'{name}'!A1", F_LINK
        r += 2
        ws.cell(r, 1, "This organizer collects information for your preparer. It does not calculate your tax.").font = F_HELP
        self.widths(ws, {"A": 60, "B": 50})

    def build(self):
        start = self.wb.active
        self.build_screening()
        for s in self.sheets:
            if s["id"] in self.included:
                self.build_sheet(s)
        self.build_checklist()
        self.build_reference()
        for ws in self.wb.worksheets:
            ws.page_setup.orientation = "landscape"
            ws.page_setup.fitToWidth = 1
            ws.page_setup.fitToHeight = 0
            ws.sheet_properties.pageSetUpPr.fitToPage = True
        # Move checklist right after Screening
        order = self.wb._sheets
        cl = self.wb["Document Checklist"]
        order.remove(cl)
        order.insert(2, cl)
        self.build_start(start)
        return self.wb


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--state", help="Two-letter home state code, e.g. CA")
    ap.add_argument("--other-states", help="Comma-separated states also lived or worked in this year, e.g. CA")
    ap.add_argument("--profile", help="JSON with household_name, preparer, answers, prefill, rows")
    ap.add_argument("--all-sheets", action="store_true", help="Include every sheet regardless of screening answers")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    profile = json.loads(Path(a.profile).read_text()) if a.profile else {}
    others = a.other_states.split(",") if a.other_states else profile.get("other_states", [])
    fed, states = load_config(a.year, [a.state or profile.get("state")] + [x.strip() for x in others])
    unknown = set(profile.get("answers", {})) - {q["id"] for q in sections.SCREENING + [x for st in states for x in st.get("screening", [])]}
    if unknown:
        print(f"WARNING: profile answers for unknown screening ids: {sorted(unknown)}")
    wb = Builder(fed, states, profile, a.all_sheets).build()
    wb.save(a.out)
    print(f"Wrote {a.out} with sheets: {', '.join(wb.sheetnames)}")


if __name__ == "__main__":
    main()
