#!/usr/bin/env python3
"""Build a fictional Expenses Review workbook from the add-on's structure file.

Not shipped. Shows the layout references/expenses-review describes and checks that its
formulas work: fictional statements for a made-up household (two rentals, one small
business, a college student), categorized the way the skill would, then written with
openpyxl and recalculated with LibreOffice.

  python3 dev/build_expenses_sample.py out.xlsx            # build only
  python3 dev/build_expenses_sample.py out.xlsx --check    # build, recalc, check Summary
"""
import json
import os
import random
import subprocess
import sys
import tempfile
from datetime import date, timedelta

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

HERE = os.path.dirname(os.path.abspath(__file__))
ADDON = os.path.join(HERE, "..", "plugins", "tax-intake-organizer-us-expenses", "skills",
                     "tax-intake-organizer-us-expenses")
S = json.load(open(os.path.join(ADDON, "structure", "expenses-review.json"), encoding="utf-8"))
YEAR = 2026
CATS = {c["id"]: c for c in S["categories"]}
LABEL = {c["label"]: c for c in S["categories"]}
NT, NP = S["rows"]["transactions"], S["rows"]["payees"]
LAST_T, LAST_P = NT + 4, NP + 4  # header on row 4

YELLOW = PatternFill("solid", fgColor="FFF2CC")
GREEN = PatternFill("solid", fgColor="E2EFDA")
GREY = PatternFill("solid", fgColor="EDEDED")
HEAD = PatternFill("solid", fgColor="1F4E78")
BLUE = Font(color="0000FF")
BOLD = Font(bold=True)
WHITE = Font(bold=True, color="FFFFFF")
MONEY = '#,##0.00;[Red]-#,##0.00'

PROPS = ["12 Maple St (Springfield)", "48 Oak Ave (Riverton)", "Sample Design LLC"]
LISTS = PROPS + ["Home", "Personal"]

# payee -> (category id, property or business, note, typical amount, times a year, account)
PAYEES = {
    "Acme Corp Payroll": ("wages", "", "", 4200, 24, "chk"),
    "Transfer to Savings 5521": ("transfer", "", "", -500, 12, "chk"),
    "Transfer from Checking 1043": ("transfer", "", "", 500, 12, "sav"),
    "Card Payment Thank You": ("card_payment", "", "", 1800, 12, "card"),
    "Card Autopay": ("card_payment", "", "", -1800, 12, "chk"),
    "Maple St Tenant Rent": ("rent_received", PROPS[0], "", 2100, 12, "chk"),
    "Riverton Property Mgmt Owner Draw": ("rent_pm_payout", PROPS[1], "", 1650, 12, "chk"),
    "Hometown Mortgage Co": ("rent_mortgage", PROPS[0], "", -1450, 12, "chk"),
    "First Lending Mortgage": ("home_mortgage", "", "", -2600, 12, "chk"),
    "Springfield County Treasurer": ("rent_property_tax", PROPS[0], "", -2300, 2, "chk"),
    "Maple Grove HOA": ("rent_hoa", PROPS[0], "", -95, 12, "chk"),
    "City Water and Sewer": ("rent_utilities", PROPS[0], "", -70, 12, "chk"),
    "Greenleaf Landscaping": ("rent_cleaning", PROPS[0], "", -120, 10, "card"),
    "QuickFix Plumbing": ("rent_repairs", PROPS[0], "Paid from the checking account used for the Maple St rental", -380, 2, "card"),
    "Summit Roofing": ("rent_improvement", "", "Was this a repair, or an improvement (new roof, remodel, replacement)?", -9800, 1, "chk"),
    "Shield Insurance": ("rent_insurance", PROPS[0], "", -88, 12, "chk"),
    "Pixel Software Subscriptions": ("se_office", PROPS[2], "", -55, 12, "card"),
    "Client Payment Stripe": ("se_income", PROPS[2], "", 1900, 10, "chk"),
    "Secretary of State Annual Report": ("entity_fee", PROPS[2], "", -60, 1, "card"),
    "Hope Food Bank": ("charity", "", "", -100, 6, "card"),
    "School Gala Tickets": ("charity_maybe", "", "Only the part above the value of the dinner counts; check the receipt", -400, 1, "card"),
    "Corner Pharmacy": ("medical", "", "", -35, 10, "card"),
    "Little Sprouts Daycare": ("childcare", "", "", -850, 12, "chk"),
    "State University Bursar": ("tuition", "", "", -6200, 2, "chk"),
    "Campus Bookstore": ("plan_529_expense", "", "Books count only if required for courses", -180, 2, "card"),
    "State 529 Plan": ("plan_529_contribution", "", "", -250, 12, "chk"),
    "Brokerage IRA Contribution": ("ira_contribution", "", "Which year is this for?", -3500, 2, "chk"),
    "IRS USATAXPYMT": ("est_tax_federal", "", "Which year and quarter was this payment for?", -1500, 4, "chk"),
    "State Dept of Revenue": ("est_tax_state", "", "Which year and quarter was this payment for?", -400, 4, "chk"),
    "IRS TREAS 310 Tax Ref": ("refund_federal", "", "", 820, 1, "chk"),
    "County DMV Renewal": ("vehicle_registration", "", "", -310, 1, "card"),
    "Interest Paid": ("interest_earned", "", "", 14, 12, "sav"),
    "Zelle to J Smith": ("ask_me", "", "What was this payment for? (rent, contractor, family, other)", -600, 3, "chk"),
    "Fresh Market Grocery": ("personal", "Personal", "", -140, 40, "card"),
    "Main St Diner": ("personal", "Personal", "", -45, 25, "card"),
    "Online Retailer": ("personal", "Personal", "", -60, 30, "card"),
}
ACCOUNTS = {"chk": "Sample Bank checking 1043", "sav": "Sample Bank savings 5521",
            "card": "Sample Card credit card 7788"}


def transactions():
    rnd = random.Random(7)
    rows = []
    for payee, (cid, _prop, _n, amt, times, acct) in PAYEES.items():
        for i in range(times):
            d = date(YEAR, 1, 3) + timedelta(days=int(i * 360 / times) + rnd.randint(0, 5))
            a = round(amt * (1 if times <= 12 and cid not in ("personal", "rent_cleaning", "medical") else rnd.uniform(0.6, 1.4)), 2)
            desc = f"{payee.upper()} REF {rnd.randint(100000, 999999) % 10000:04d}"
            rows.append((d, ACCOUNTS[acct], desc, a, payee, f"{acct}-{YEAR}.csv"))
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    return rows


def head(ws, row, cols, widths):
    for i, (c, w) in enumerate(zip(cols, widths), 1):
        cell = ws.cell(row=row, column=i, value=c)
        cell.fill, cell.font = HEAD, WHITE
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions[cell.column_letter].width = w


def title(ws, t, sub):
    ws["A1"], ws["A2"] = t, sub
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"].font = Font(italic=True)


def build(path):
    wb = Workbook()
    rows = transactions()
    used = sorted({PAYEES[p][0] for p in PAYEES}, key=lambda i: S["categories"].index(CATS[i]))
    # Read Me
    rm = wb.active
    rm.title = "Read Me"
    lines = [f"{YEAR} Expenses Review",
             "Tax-related spending pulled from your bank, card and brokerage statements. "
             "Working file: your organizer gets only the totals you confirm.", "", "How to use",
             "1. Payee Map: check each payee's Category and Property or business, and answer any question. Every transaction for that payee follows.",
             "2. Transactions: for a single line that's different, use the override columns.",
             "3. Summary: totals by category and by property or business. A brand-new category needs \"refresh my expenses review\".",
             "4. When the Payee Map is done, say \"copy my expenses to the organizer\".", "", "Color key",
             "Yellow = yours to fill in", "Green = calculated", "Grey = from the statement or Claude's suggestion", "",
             "Statements included"]
    for key, name in ACCOUNTS.items():
        n = sum(1 for r in rows if r[1] == name)
        lines.append(f"{name}: 01/01/{YEAR} to 12/31/{YEAR} ({n} lines)")
    lines += ["Card payments from checking and transfers between your own accounts are marked Exclude so nothing counts twice.",
              "", "Important"]
    for cid in ["rent_mortgage", "home_mortgage", "rent_pm_payout", "rent_improvement"]:
        lines.append(f"{CATS[cid]['label']}: {CATS[cid]['note']}.")
    lines += ["Account numbers and reference numbers were removed from the descriptions.",
              "This is a sorting aid for you and your preparer. It is not tax advice.",
              "", "Sample built from fictional statements for a made-up household."]
    for i, t in enumerate(lines, 1):
        rm.cell(row=i, column=1, value=t)
    rm["A1"].font = Font(bold=True, size=14)
    for r in (4, 10, 15):
        rm.cell(row=r, column=1).font = BOLD
    rm.cell(row=11, column=1).fill, rm.cell(row=12, column=1).fill, rm.cell(row=13, column=1).fill = YELLOW, GREEN, GREY
    rm.column_dimensions["A"].width = 120

    # Payee Map
    pm = wb.create_sheet("Payee Map")
    title(pm, "Payee Map", "Check the yellow Category and Property or business for each payee, and answer any question. Every transaction for that payee follows.")
    head(pm, 4, S["sheets"][1]["columns"], [34, 34, 24, 9, 14, 28, 28, 50])
    payees = sorted(PAYEES, key=lambda p: (S["categories"].index(CATS[PAYEES[p][0]]), p))
    for i, p in enumerate(payees, 5):
        cid, prop, note, *_ = PAYEES[p]
        pm.cell(row=i, column=1, value=p).fill = GREY
        c = pm.cell(row=i, column=2, value=CATS[cid]["label"])
        c.fill, c.font = YELLOW, BLUE
        pm.cell(row=i, column=3, value=f'=IFERROR(INDEX(Categories!$C:$C,MATCH(B{i},Categories!$A:$A,0))&"","")').fill = GREEN
        pm.cell(row=i, column=4, value=f"=COUNTIF(Transactions!$F$5:$F${LAST_T},A{i})").fill = GREEN
        c = pm.cell(row=i, column=5, value=f"=SUMIF(Transactions!$F$5:$F${LAST_T},A{i},Transactions!$D$5:$D${LAST_T})")
        c.fill, c.number_format = GREEN, MONEY
        for col, v in ((6, prop or None), (7, None)):
            c = pm.cell(row=i, column=col, value=v)
            c.fill, c.font = YELLOW, BLUE
        pm.cell(row=i, column=8, value=note or CATS[cid].get("note", "") or None).fill = GREY
    # Transactions
    tr = wb.create_sheet("Transactions")
    title(tr, "Transactions", "Every statement line, sorted by date. Category and Property or business come from the Payee Map unless you type an override. Transfers and card payments are Exclude.")
    head(tr, 4, S["sheets"][2]["columns"], [11, 28, 40, 12, 30, 30, 26, 22, 22, 22, 30, 24, 16])
    for i, (d, acct, desc, amt, payee, src) in enumerate(rows, 5):
        for col, v in ((1, d), (2, acct), (3, desc), (4, amt), (6, payee), (13, src)):
            c = tr.cell(row=i, column=col, value=v)
            c.fill = GREY
        tr.cell(row=i, column=1).number_format = "mm/dd/yyyy"
        tr.cell(row=i, column=4).number_format = MONEY
        tr.cell(row=i, column=5, value=f'=IF(H{i}<>"",H{i},IFERROR(INDEX(\'Payee Map\'!$B$5:$B${LAST_P},MATCH(F{i},\'Payee Map\'!$A$5:$A${LAST_P},0))&"",""))').fill = GREEN
        tr.cell(row=i, column=7, value=f'=IF(I{i}<>"",I{i},IFERROR(INDEX(\'Payee Map\'!$F$5:$F${LAST_P},MATCH(F{i},\'Payee Map\'!$A$5:$A${LAST_P},0))&"",""))').fill = GREEN
        tr.cell(row=i, column=10, value=f'=IFERROR(INDEX(Categories!$C:$C,MATCH(E{i},Categories!$A:$A,0))&"","")').fill = GREEN
        for col in (8, 9, 12):
            c = tr.cell(row=i, column=col)
            c.fill, c.font = YELLOW, BLUE
    # Categories
    ca = wb.create_sheet("Categories")
    title(ca, "Categories", "Source of the Category dropdowns. You can add rows; then say \"refresh my expenses review\".")
    head(ca, 4, S["sheets"][4]["columns"], [44, 16, 26, 10, 70])
    for i, c in enumerate(S["categories"], 5):
        for col, v in enumerate((c["label"], c["group"], c["goes_to"] or None, c.get("per"), c.get("note")), 1):
            ca.cell(row=i, column=col, value=v).fill = GREY
    last_c = 4 + len(S["categories"]) + 30
    # Lists
    li = wb.create_sheet("Lists")
    for i, n in enumerate(LISTS, 1):
        c = li.cell(row=i, column=1, value=n)
        c.fill, c.font = YELLOW, BLUE
    li.column_dimensions["A"].width = 34
    last_l = S["rows"]["properties"] + 2
    # Summary
    su = wb.create_sheet("Summary", 2)
    title(su, "Summary", "Recalculated from Transactions. Negative = money out. Transfers between your own accounts and card payments are left out.")
    head(su, 4, ["Category", "Goes to", "# lines", "Total", "Copied to organizer?"], [44, 26, 9, 15, 20])
    r = 5
    part1 = []
    for grp in dict.fromkeys(CATS[c]["group"] for c in used):
        if grp == "Exclude":
            continue
        su.cell(row=r, column=1, value=grp).font = BOLD
        r += 1
        first = r
        for cid in [c for c in used if CATS[c]["group"] == grp]:
            lab = CATS[cid]["label"]
            su.cell(row=r, column=1, value=lab).fill = GREY
            su.cell(row=r, column=2, value=CATS[cid]["goes_to"] or None).fill = GREY
            su.cell(row=r, column=3, value=f"=COUNTIF(Transactions!$E$5:$E${LAST_T},A{r})").fill = GREEN
            c = su.cell(row=r, column=4, value=f"=SUMIF(Transactions!$E$5:$E${LAST_T},A{r},Transactions!$D$5:$D${LAST_T})")
            c.fill, c.number_format = GREEN, MONEY
            c = su.cell(row=r, column=5)
            c.fill, c.font = YELLOW, BLUE
            part1.append(r)
            r += 1
        su.cell(row=r, column=1, value=f"{grp} subtotal").font = BOLD
        c = su.cell(row=r, column=4, value=f"=SUM(D{first}:D{r - 1})")
        c.fill, c.number_format, c.font = GREEN, MONEY, BOLD
        r += 2
    dv_copy = DataValidation(type="list", formula1='"Yes,No,Not needed"', allow_blank=True)
    su.add_data_validation(dv_copy)
    for pr in part1:
        dv_copy.add(f"E{pr}")
    # Part 2
    r += 1
    su.cell(row=r, column=1, value="By property or business").font = Font(bold=True, size=12)
    r += 1
    hdr = ["Category"] + PROPS + ["Not assigned yet"]
    for i, h in enumerate(hdr, 1):
        c = su.cell(row=r, column=i, value=h)
        c.fill, c.font = HEAD, WHITE
        c.alignment = Alignment(wrap_text=True)
    for col in range(2, len(hdr) + 1):
        su.column_dimensions[su.cell(row=r, column=col).column_letter].width = max(
            su.column_dimensions[su.cell(row=r, column=col).column_letter].width or 0, 18)
    r += 1
    for cid in [c for c in used if CATS[c].get("per") in ("property", "business")]:
        su.cell(row=r, column=1, value=CATS[cid]["label"]).fill = GREY
        for j in range(len(PROPS)):
            col = 2 + j
            L = su.cell(row=r - 1, column=col).column_letter
            c = su.cell(row=r, column=col)
            c.value = (f"=SUMIFS(Transactions!$D$5:$D${LAST_T},Transactions!$E$5:$E${LAST_T},$A{r},"
                       f"Transactions!$G$5:$G${LAST_T},{L}${part2_header(su, r)})")
            c.fill, c.number_format = GREEN, MONEY
        lastL = su.cell(row=r, column=1 + len(PROPS)).column_letter
        c = su.cell(row=r, column=2 + len(PROPS),
                    value=f"=SUMIF(Transactions!$E$5:$E${LAST_T},$A{r},Transactions!$D$5:$D${LAST_T})-SUM(B{r}:{lastL}{r})")
        c.fill, c.number_format = GREEN, MONEY
        r += 1
    # Part 3
    r += 1
    su.cell(row=r, column=1, value="Check (must be 0)").font = BOLD
    ex = [CATS[c]["label"] for c in used if CATS[c].get("per") == "exclude"]
    ex_terms = "".join(f"-SUMIF(Transactions!$E$5:$E${LAST_T},\"{e}\",Transactions!$D$5:$D${LAST_T})" for e in ex)
    c = su.cell(row=r, column=4, value=f"=SUM(Transactions!$D$5:$D${LAST_T}){ex_terms}-(" + "+".join(f"D{x}" for x in part1) + ")")
    c.fill, c.number_format, c.font = GREEN, MONEY, BOLD
    su.cell(row=r, column=5, value="Not 0? A category is missing above: refresh the Summary.").fill = GREY
    check_row = r
    # Dropdowns
    dv_cat = DataValidation(type="list", formula1=f"=Categories!$A$5:$A${last_c}", allow_blank=True)
    dv_prop = DataValidation(type="list", formula1=f"=Lists!$A$1:$A${last_l}", allow_blank=True)
    pm.add_data_validation(dv_cat)
    pm.add_data_validation(dv_prop)
    dv_cat.add(f"B5:B{LAST_P}")
    dv_prop.add(f"F5:F{LAST_P}")
    dv_cat2 = DataValidation(type="list", formula1=f"=Categories!$A$5:$A${last_c}", allow_blank=True)
    dv_prop2 = DataValidation(type="list", formula1=f"=Lists!$A$1:$A${last_l}", allow_blank=True)
    tr.add_data_validation(dv_cat2)
    tr.add_data_validation(dv_prop2)
    dv_cat2.add(f"H5:H{LAST_T}")
    dv_prop2.add(f"I5:I{LAST_T}")
    for ws, ref in ((pm, f"A4:H{4 + len(payees)}"), (tr, f"A4:M{4 + len(rows)}"), (ca, f"A4:E{4 + len(S['categories'])}")):
        ws.freeze_panes = "A5"
        ws.auto_filter.ref = ref
    for ws in wb.worksheets:
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.save(path)
    return check_row, len(rows), len(payees)


_P2 = {}
ERR = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "#NULL!")


def part2_header(ws, r):
    """Row of the By property header: the first row above r whose column A is 'Category'
    and column B is the first property."""
    if id(ws) not in _P2:
        rr = r - 1
        while not (ws.cell(row=rr, column=1).value == "Category" and ws.cell(row=rr, column=2).value == PROPS[0]):
            rr -= 1
        _P2[id(ws)] = rr
    return _P2[id(ws)]


def main():
    out = sys.argv[1]
    check_row, n, p = build(out)
    print(f"built {out}: {n} transactions, {p} payees")
    if "--check" in sys.argv:
        d = tempfile.mkdtemp()
        subprocess.run(["soffice", "--headless", "--calc", "--convert-to", "xlsx", "--outdir", d, out],
                       capture_output=True, timeout=180)
        wb = load_workbook(os.path.join(d, os.path.basename(out)), data_only=True)
        errs = [f"{ws.title}!{c.coordinate}" for ws in wb for row in ws.iter_rows() for c in row
                if isinstance(c.value, str) and c.value.startswith("#") and c.value.rstrip("!?0/ANULMDIVREFNMEA") == "#"]
        chk = wb["Summary"].cell(row=check_row, column=4).value
        print(f"formula errors: {len(errs)} {errs[:5]}; Summary check = {chk}")
        if errs or abs(chk or 0) > 0.005:
            sys.exit(1)


if __name__ == "__main__":
    main()
