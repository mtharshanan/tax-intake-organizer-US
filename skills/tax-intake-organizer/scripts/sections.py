"""Federal intake structure: screening questions, sheets, and the document checklist.

This file holds the *structure* of the organizer, which rarely changes from year to
year. Dollar limits, thresholds and dates live in config/federal/<year>.json and are
pulled in through {placeholders} such as {ira_limit} or by Excel defined names such as
Y_ira_limit. State sections live in config/states/<ST>/<year>.json and use the same
schema (see references/state-modules.md).

Schema
------
SCREENING: list of {id, q, sheet, help}. Each answer cell gets the defined name Q_<id>.

SHEETS: list of sheet dicts:
  id, tab (sheet name, <=31 chars), title, intro,
  applies_if: list of screening ids. The sheet is left out only if *every* one of
              them is answered "No" in the profile. Omit for always-included sheets.
  blocks: list of
    {"type": "heading", "text": ...}
    {"type": "note", "text": ...}
    {"type": "fields", "both": bool, "rows": [field, ...]}
        field = {id?, label, kind, options?, help?, formula?}
        kind: text | currency | number | date | yesno | choice | percent | formula
        both=True gives separate "You" and "Spouse" answer columns.
        kind=formula uses `formula` (an Excel formula with defined names).
    {"type": "table", "id": ..., "rows": N, "columns": [col, ...], "total": bool}
        col = {name, kind, options?, width?}; currency columns get a total row and
        the defined name T_<tableid>_<n> for the n-th column (1-based) total.

DOCUMENTS: list of {doc, what, from, needs, folder, match}. `needs` is a list of
screening ids (the document is needed if any is Yes or Not sure) or "always".
`folder` is a FOLDERS id: the Tax-<year> subfolder the document is saved in.
`match` is a list of file-name keywords used by scripts/crosscheck_folder.py to
recognise the document from its file name (case, spaces, dashes and underscores are
ignored). The longest matching keyword wins, so put specific forms before generic words.

FOLDERS: the Tax-<year> subfolders, in order. The organizer workbook and a short
"how to use this folder" guide sit in the Tax-<year> root itself (START_FILES), named
with "00 " so they sort above the numbered subfolders. COMBINED_FORMS: file-name keywords for a
single file that covers several checklist documents (a consolidated brokerage 1099).
"""

FOLDERS = [
    {"id": "personal", "name": "01 Personal & Prior Year", "holds": "ID, last year's return, IRS letters, estimated payment confirmations"},
    {"id": "income", "name": "02 Income", "holds": "W-2s, 1099-INT / DIV / R / G, SSA-1099, K-1s, other income forms"},
    {"id": "investments", "name": "03 Investments", "holds": "Brokerage 1099-B, crypto 1099-DA, stock plan statements"},
    {"id": "business", "name": "04 Business", "holds": "1099-NEC / K / MISC, business records, entity returns and fees"},
    {"id": "property", "name": "05 Home & Property", "holds": "Mortgage 1098s, property tax, rentals, home sale, vehicles"},
    {"id": "deductions", "name": "06 Deductions & Health", "holds": "Charity, medical, 1095-A, IRA and HSA forms"},
    {"id": "education", "name": "07 Education & Childcare", "holds": "1098-T, 1098-E, 529, college bills, childcare"},
    {"id": "gifts", "name": "08 Gifts", "holds": "Form 709s, gift records, tuition or medical paid for others"},
    {"id": "unsorted", "name": "09 Unsorted", "holds": "Anything you're not sure about. Claude will suggest where it goes"},
]

START_FILES = {
    "guide": "00 READ ME FIRST - How to use this folder.txt",
    "workbook": "00 START HERE - Tax Organizer {year}{household}.xlsx",
}

COMBINED_FORMS = {
    "consolidated": ["Form 1099-INT", "Form 1099-DIV", "Form 1099-B / consolidated brokerage 1099"],
    "composite": ["Form 1099-INT", "Form 1099-DIV", "Form 1099-B / consolidated brokerage 1099"],
}

WHO = ["You", "Spouse", "Joint"]
YESNO = ["Yes", "No"]

# --------------------------------------------------------------------------------------
# Screening questions. Order here is the order on the Screening sheet.
# --------------------------------------------------------------------------------------
SCREENING = [
    # Household
    {"id": "life_events", "q": "Did you marry, divorce, separate, or lose a spouse in {tax_year}?", "sheet": "taxpayer"},
    {"id": "dependents", "q": "Do you have children or other dependents you support?", "sheet": "dependents"},
    {"id": "moved", "q": "Did you move to a different state, or live/work in more than one state?", "sheet": "taxpayer"},
    # Income
    {"id": "w2", "q": "Did you (or your spouse) work as an employee and get a W-2?", "sheet": "w2"},
    {"id": "tips_overtime", "q": "Did you receive tips, or get paid overtime at time-and-a-half?", "sheet": "w2",
     "help": "New deductions for qualified tips and overtime apply for 2025-2028."},
    {"id": "interest_div", "q": "Did you earn bank interest or dividends (1099-INT / 1099-DIV)?", "sheet": "interest"},
    {"id": "sold_investments", "q": "Did you sell stocks, funds, bonds, or other investments (1099-B)?", "sheet": "investments"},
    {"id": "crypto", "q": "Did you sell, trade, earn, or receive any cryptocurrency or digital assets?", "sheet": "investments",
     "help": "The federal return asks this question directly. Brokers now issue Form 1099-DA."},
    {"id": "stock_comp", "q": "Did you have RSUs, stock options, or an employee stock purchase plan (ESPP)?", "sheet": "investments"},
    {"id": "retirement_dist", "q": "Did you take money out of a 401(k), IRA, pension, or annuity (1099-R)?", "sheet": "retirement_income"},
    {"id": "social_security", "q": "Did you receive Social Security benefits (SSA-1099)?", "sheet": "retirement_income"},
    {"id": "self_employed", "q": "Did you do freelance, gig, or contract work, or run a business reported on your own return (sole proprietor or single-member LLC)?", "sheet": "self_employment",
     "count": "businesses", "count_q": "How many businesses?"},
    {"id": "business_entity", "q": "Do you own all or part of an LLC, partnership, S corporation, or other business entity?", "sheet": "entities",
     "count": "business_entities", "count_q": "How many entities?",
     "help": "Include single-member LLCs (even ones that hold a rental), multi-member LLCs, partnerships, and S or C corporations."},
    {"id": "rental", "q": "Do you own a rental or investment property, or rent out part of your home?", "sheet": "rental",
     "help": "Includes property held for investment, vacation rentals, and short-term rentals.",
     "count": "rental_properties", "count_q": "How many properties?"},
    {"id": "k1", "q": "Did you receive a Schedule K-1 from a partnership, S corporation, trust, or estate?", "sheet": "other_income"},
    {"id": "unemployment", "q": "Did you receive unemployment benefits or a state tax refund (1099-G)?", "sheet": "other_income"},
    {"id": "other_income", "q": "Any other income: gambling, prizes, jury duty, alimony, royalties, 1099-MISC?", "sheet": "other_income"},
    {"id": "foreign", "q": "Did you have foreign bank accounts, foreign income, or foreign assets?", "sheet": "other_income",
     "help": "Foreign accounts over $10,000 combined at any time may need an FBAR."},
    {"id": "household_employee", "q": "Did you pay a household employee (nanny, caregiver, housekeeper) over the threshold?", "sheet": "other_income"},
    # Home and deductions
    {"id": "home", "q": "Do you own your home (mortgage interest, property tax)?", "sheet": "home"},
    {"id": "home_sale", "q": "Did you buy, sell, or refinance a home?", "sheet": "home"},
    {"id": "car_loan", "q": "Did you buy a new car (2025 or later) with a loan?", "sheet": "home",
     "help": "Interest on a loan for a new, US-assembled personal vehicle can be deductible for 2025-2028."},
    {"id": "vehicle_reg", "q": "Did you pay vehicle registration fees to the DMV?", "sheet": "home",
     "help": "In some states (California, for example) part of the fee is based on the car's value and is deductible if you itemize."},
    {"id": "charity", "q": "Did you give money or goods to charity?", "sheet": "charity"},
    {"id": "gifts", "q": "Did you give any one person more than {gift_exclusion} in cash or property, or pay someone's tuition or medical bills directly?", "sheet": "gifts",
     "help": "Gifts to family count, including 529 contributions, help with a down payment, and forgiven loans. Receiving a gift is not taxable income."},
    {"id": "medical", "q": "Did you have large medical or dental bills not covered by insurance?", "sheet": "health"},
    {"id": "marketplace", "q": "Did you have health insurance through the Marketplace (HealthCare.gov or a state exchange, Form 1095-A)?", "sheet": "health"},
    # Savings
    {"id": "ira_contrib", "q": "Did you contribute to a traditional or Roth IRA, or convert to a Roth?", "sheet": "retirement_hsa"},
    {"id": "hsa", "q": "Did you have a Health Savings Account (HSA) or a high-deductible health plan?", "sheet": "retirement_hsa"},
    {"id": "trump_account", "q": "Do you have a child born 2025-2028, or want to open a Trump account for a child?", "sheet": "retirement_hsa"},
    # Family
    {"id": "childcare", "q": "Did you pay for daycare, preschool, after-school care, or summer day camp?", "sheet": "education"},
    {"id": "college_student", "q": "Do you have a child in college, or an adult child (19 or older) you still support?", "sheet": "dependents",
     "help": "A full-time student under 24 can still be your qualifying child. Other adult dependents may qualify for a $500 credit."},
    {"id": "education", "q": "Did you pay college tuition or student loan interest?", "sheet": "education"},
    {"id": "plan_529", "q": "Did you put money into, or take money out of, a 529 college savings plan?", "sheet": "education"},
    {"id": "educator", "q": "Are you (or your spouse) a K-12 teacher who bought classroom supplies?", "sheet": "education"},
    # Payments
    {"id": "estimated", "q": "Did you make estimated tax payments, or apply last year's refund to this year?", "sheet": "payments"},
    {"id": "irs_letters", "q": "Did you get any letters from the IRS or state tax agency this year?", "sheet": "payments"},
]

# --------------------------------------------------------------------------------------
# Sheets
# --------------------------------------------------------------------------------------
SHEETS = [
    {
        "id": "taxpayer", "tab": "Taxpayer Info", "title": "Taxpayer & Household Information",
        "intro": "Basic details for you and your spouse. Leave the Spouse column empty if you are single.",
        "blocks": [
            {"type": "heading", "text": "Personal details"},
            {"type": "fields", "both": True, "rows": [
                {"id": "first_name", "label": "First name and middle initial", "kind": "text"},
                {"id": "last_name", "label": "Last name", "kind": "text"},
                {"label": "SSN or ITIN (last 4 digits only)", "kind": "text",
                 "help": "Give the full number to your preparer through their secure portal, not in this file."},
                {"label": "Date of birth", "kind": "date"},
                {"label": "Occupation", "kind": "text"},
                {"label": "Phone", "kind": "text"},
                {"label": "Email", "kind": "text"},
                {"label": "Legally blind?", "kind": "yesno"},
                {"label": "Can someone else claim you as a dependent?", "kind": "yesno"},
                {"label": "US citizen or resident for the whole year?", "kind": "yesno"},
                {"label": "Identity Protection PIN from the IRS? (have the 6-digit letter ready)", "kind": "yesno"},
                {"label": "Driver's license / state ID state and expiry", "kind": "text",
                 "help": "Many preparers and states ask for this to help verify identity."},
            ]},
            {"type": "heading", "text": "Filing status and address"},
            {"type": "fields", "rows": [
                {"id": "filing_status", "label": "Filing status (your best guess is fine)", "kind": "choice",
                 "options": ["Single", "Married filing jointly", "Married filing separately",
                             "Head of household", "Qualifying surviving spouse", "Not sure"],
                 "help": "Your preparer will confirm. Head of household generally needs a qualifying person and paying over half the home's costs."},
                {"label": "Marital status on Dec 31, {tax_year}", "kind": "choice",
                 "options": ["Single", "Married", "Divorced", "Legally separated", "Widowed"]},
                {"label": "Date of marriage, divorce, separation, or spouse's death (if in {tax_year})", "kind": "date"},
                {"label": "Street address", "kind": "text"},
                {"label": "City, state, ZIP", "kind": "text"},
                {"label": "Did your address change this year?", "kind": "yesno"},
                {"id": "resident_state", "label": "State of residence on Dec 31", "kind": "text"},
                {"label": "Other states lived or worked in (with dates)", "kind": "text"},
                {"label": "Refund preference", "kind": "choice",
                 "options": ["Direct deposit", "Apply to next year", "Paper check", "Not sure"],
                 "help": "Give bank routing/account numbers to your preparer securely, not in this file."},
                {"label": "Want $3 to go to the Presidential Election Campaign Fund?", "kind": "yesno"},
            ]},
        ],
    },
    {
        "id": "dependents", "tab": "Dependents", "title": "Dependents", "applies_if": ["dependents", "college_student"],
        "intro": "List each child or relative you support. The child tax credit is up to {ctc_per_child} per child under 17 at year end.",
        "blocks": [
            {"type": "table", "id": "deps", "rows": 6, "columns": [
                {"name": "First and last name", "kind": "text", "width": 24},
                {"name": "Relationship", "kind": "text", "width": 14},
                {"name": "Date of birth", "kind": "date"},
                {"name": "SSN last 4", "kind": "text", "width": 10},
                {"name": "Months lived with you", "kind": "number"},
                {"name": "Full-time student?", "kind": "yesno"},
                {"name": "Disabled?", "kind": "yesno"},
                {"name": "Their own income", "kind": "currency"},
                {"name": "You paid over half their support?", "kind": "yesno"},
                {"name": "Lives with other parent / custody notes", "kind": "text", "width": 28},
            ]},
            {"type": "note", "text": "If a parent who doesn't live with the child will claim them, note it above. Form 8332 may be needed."},
            {"type": "heading", "text": "College students and adult children"},
            {"type": "table", "id": "students", "rows": 3, "columns": [
                {"name": "Name", "kind": "text", "width": 24},
                {"name": "School", "kind": "text", "width": 22},
                {"name": "Enrolled at least half-time?", "kind": "yesno"},
                {"name": "Months enrolled full-time in {tax_year}", "kind": "number"},
                {"name": "Lived at home or away at school?", "kind": "choice", "options": ["Home", "Away at school", "Own place"], "width": 14},
                {"name": "Student's own earned income (W-2)", "kind": "currency"},
                {"name": "Scholarships / grants", "kind": "currency"},
                {"name": "Who paid tuition?", "kind": "choice", "options": ["You", "Student", "Split", "529 plan", "Other"]},
                {"name": "Will the student file their own return?", "kind": "yesno"},
            ]},
            {"type": "note", "text": "Away at school counts as living with you. Tuition and 529 details go on the Education & Childcare sheet."},
        ],
    },
    {
        "id": "w2", "tab": "W-2 Wages", "title": "W-2 Wages", "applies_if": ["w2", "tips_overtime"],
        "intro": "One row per W-2. Copy the box numbers straight from the form. Include W-2s from every job, even short ones.",
        "blocks": [
            {"type": "table", "id": "w2", "rows": 5, "total": True, "columns": [
                {"name": "Whose?", "kind": "choice", "options": WHO[:2], "width": 9},
                {"name": "Employer name", "kind": "text", "width": 22},
                {"name": "Box 1 Wages", "kind": "currency"},
                {"name": "Box 2 Federal tax withheld", "kind": "currency"},
                {"name": "Box 3 Social Security wages", "kind": "currency"},
                {"name": "Box 5 Medicare wages", "kind": "currency"},
                {"name": "Box 12 codes and amounts (e.g. D 24500)", "kind": "text", "width": 22},
                {"name": "Box 14 items", "kind": "text", "width": 16},
                {"name": "Box 16 State wages", "kind": "currency"},
                {"name": "Box 17 State tax withheld", "kind": "currency"},
                {"name": "Box 15 State", "kind": "text", "width": 8},
            ]},
            {"type": "heading", "text": "Tips and overtime (new deductions, 2025-2028)"},
            {"type": "fields", "both": True, "rows": [
                {"label": "Cash and card tips received (qualified tips)", "kind": "currency",
                 "help": "Deduction up to {tips_max}. Check whether your W-2 reports tips separately."},
                {"label": "Overtime premium pay (the 'half' in time-and-a-half)", "kind": "currency",
                 "help": "Only the premium portion counts. Max {overtime_max_single} single / {overtime_max_mfj} joint."},
                {"label": "Did you have any job that withheld too little or too much?", "kind": "text"},
            ]},
        ],
    },
    {
        "id": "interest", "tab": "Interest & Dividends", "title": "Interest & Dividends (1099-INT, 1099-DIV)",
        "applies_if": ["interest_div"],
        "intro": "One row per form. Brokerage accounts often combine these into one 'consolidated 1099'.",
        "blocks": [
            {"type": "heading", "text": "1099-INT: interest"},
            {"type": "table", "id": "int", "rows": 5, "total": True, "columns": [
                {"name": "Whose?", "kind": "choice", "options": WHO, "width": 9},
                {"name": "Bank / payer", "kind": "text", "width": 24},
                {"name": "Box 1 Interest", "kind": "currency"},
                {"name": "Box 3 US Savings Bond / Treasury interest", "kind": "currency"},
                {"name": "Box 4 Federal tax withheld", "kind": "currency"},
                {"name": "Box 8 Tax-exempt interest", "kind": "currency"},
                {"name": "Box 6 Foreign tax paid", "kind": "currency"},
            ]},
            {"type": "heading", "text": "1099-DIV: dividends"},
            {"type": "table", "id": "div", "rows": 5, "total": True, "columns": [
                {"name": "Whose?", "kind": "choice", "options": WHO, "width": 9},
                {"name": "Payer / brokerage", "kind": "text", "width": 24},
                {"name": "Box 1a Ordinary dividends", "kind": "currency"},
                {"name": "Box 1b Qualified dividends", "kind": "currency"},
                {"name": "Box 2a Capital gain distributions", "kind": "currency"},
                {"name": "Box 4 Federal tax withheld", "kind": "currency"},
                {"name": "Box 5 Section 199A dividends", "kind": "currency"},
                {"name": "Box 7 Foreign tax paid", "kind": "currency"},
                {"name": "Box 12 Exempt-interest dividends", "kind": "currency"},
            ]},
        ],
    },
    {
        "id": "investments", "tab": "Investments", "title": "Investment Sales, Crypto & Stock Compensation",
        "applies_if": ["sold_investments", "crypto", "stock_comp"],
        "intro": "Summarize each 1099-B / 1099-DA. Your preparer will want the full PDF, so this is a summary, not a replacement.",
        "blocks": [
            {"type": "heading", "text": "1099-B / 1099-DA summary"},
            {"type": "table", "id": "b", "rows": 5, "total": True, "columns": [
                {"name": "Whose?", "kind": "choice", "options": WHO, "width": 9},
                {"name": "Broker / exchange", "kind": "text", "width": 22},
                {"name": "Short-term proceeds", "kind": "currency"},
                {"name": "Short-term cost basis", "kind": "currency"},
                {"name": "Long-term proceeds", "kind": "currency"},
                {"name": "Long-term cost basis", "kind": "currency"},
                {"name": "Wash sale loss disallowed", "kind": "currency"},
                {"name": "Federal tax withheld", "kind": "currency"},
                {"name": "Any sales with basis NOT reported to IRS?", "kind": "yesno"},
            ]},
            {"type": "heading", "text": "Other investment questions"},
            {"type": "fields", "rows": [
                {"label": "Did you sell, trade, receive, or earn any digital assets (crypto, NFTs)?", "kind": "yesno"},
                {"label": "Crypto exchanges / wallets used", "kind": "text"},
                {"label": "RSUs vested or ESPP / option shares sold? (bring supplemental basis statements)", "kind": "yesno",
                 "help": "Brokers often report $0 basis for RSU and ESPP shares. The supplemental statement prevents double tax."},
                {"label": "Incentive stock options (ISOs) exercised and held at year end?", "kind": "yesno",
                 "help": "Can trigger alternative minimum tax (AMT)."},
                {"label": "Sold anything else of value (collectibles, land, business interest)?", "kind": "text"},
                {"label": "Capital loss carryover from last year (from your prior-year return)", "kind": "currency"},
            ]},
        ],
    },
    {
        "id": "retirement_income", "tab": "Retirement Income", "title": "Retirement Income (1099-R, SSA-1099)",
        "applies_if": ["retirement_dist", "social_security"],
        "intro": "Distributions from retirement accounts, pensions, annuities, and Social Security.",
        "blocks": [
            {"type": "heading", "text": "1099-R distributions"},
            {"type": "table", "id": "r", "rows": 5, "total": True, "columns": [
                {"name": "Whose?", "kind": "choice", "options": WHO[:2], "width": 9},
                {"name": "Payer", "kind": "text", "width": 22},
                {"name": "Box 1 Gross distribution", "kind": "currency"},
                {"name": "Box 2a Taxable amount", "kind": "currency"},
                {"name": "Box 4 Federal tax withheld", "kind": "currency"},
                {"name": "Box 7 Distribution code", "kind": "text", "width": 10},
                {"name": "IRA/SEP/SIMPLE box checked?", "kind": "yesno"},
                {"name": "Box 14 State tax withheld", "kind": "currency"},
                {"name": "What happened (rollover, conversion, RMD, cash-out)?", "kind": "text", "width": 26},
            ]},
            {"type": "fields", "rows": [
                {"label": "Any of this given straight to charity as a QCD (age 70½+)?", "kind": "currency",
                 "help": "Qualified charitable distributions up to {qcd_limit} are excluded from income."},
                {"label": "Rolled over within 60 days? Which ones?", "kind": "text"},
                {"label": "Basis in traditional IRA from nondeductible contributions (Form 8606)", "kind": "currency"},
            ]},
            {"type": "heading", "text": "SSA-1099 Social Security"},
            {"type": "fields", "both": True, "rows": [
                {"label": "Box 5 Net benefits", "kind": "currency"},
                {"label": "Box 6 Federal tax withheld", "kind": "currency"},
                {"label": "Medicare premiums deducted (Part B/D)", "kind": "currency"},
            ]},
        ],
    },
    {
        "id": "self_employment", "tab": "Self-Employment", "title": "Self-Employment / Business (Schedule C)",
        "applies_if": ["self_employed"],
        "intro": "One column per business you report on your own return (sole proprietorships and single-member LLCs). Partnerships and S corps go on the Business Entities sheet.",
        "blocks": [
            {"type": "heading", "text": "Business information"},
            {"type": "table", "id": "biz_info", "rows": 0, "columns": [
                {"name": "Item", "kind": "label", "width": 44}, {"repeat": "businesses", "default": 1, "name": "Business {n}", "kind": "text", "width": 18}], "labels": [
                "Business name (or your name if none)", "Whose business? (You / Spouse / Both)",
                "Set up as (sole proprietor, single-member LLC, spouses-only LLC)",
                "What the business does", "EIN (if any)", "Started, ended, or changed in {tax_year}?",
                "Accounting method (cash / accrual)",
                "Paid any contractor $2,000+? (1099-NEC filed?)"]},
            {"type": "heading", "text": "Income"},
            {"type": "table", "id": "biz_inc", "rows": 0, "total": True, "columns": [
                {"name": "Item", "kind": "label", "width": 44}, {"repeat": "businesses", "default": 1, "name": "Business {n}", "kind": "currency", "width": 18}], "labels": [
                "Gross receipts / sales (all income, with or without a 1099)", "Returns and refunds given",
                "Other business income"]},
            {"type": "table", "id": "nec", "rows": 5, "total": True, "columns": [
                {"name": "Business #", "kind": "number", "width": 10},
                {"name": "Form", "kind": "choice", "options": ["1099-NEC", "1099-K", "1099-MISC", "No form"], "width": 12},
                {"name": "Payer / platform", "kind": "text", "width": 24},
                {"name": "Amount on form", "kind": "currency"},
                {"name": "Federal tax withheld", "kind": "currency"},
            ]},
            {"type": "note", "text": "1099-K is issued above {form_1099k_threshold}. Report all business income even without a form."},
            {"type": "heading", "text": "Expenses"},
            {"type": "table", "id": "sched_c", "rows": 0, "total": True, "columns": [
                {"name": "Expense category", "kind": "label", "width": 44}, {"repeat": "businesses", "default": 1, "name": "Business {n}", "kind": "currency", "width": 18}], "labels": [
                "Advertising", "Car and truck (if using actual expenses)", "Commissions and fees",
                "Contract labor", "Insurance (not health)", "Interest (business loans, cards)",
                "Legal and professional fees", "Office expense and software", "Rent or lease",
                "Repairs and maintenance", "Supplies", "Taxes and licenses (incl. state LLC fee)", "Travel",
                "Business meals (50% deductible, enter full amount)", "Utilities and phone (business share)",
                "Wages paid to employees", "Equipment and computers bought", "Cost of goods sold / inventory",
                "Other (describe on Questions sheet)"]},
            {"type": "heading", "text": "Vehicle and home office"},
            {"type": "table", "id": "biz_vh", "rows": 0, "columns": [
                {"name": "Item", "kind": "label", "width": 44}, {"repeat": "businesses", "default": 1, "name": "Business {n}", "kind": "text", "width": 18}], "labels": [
                "Business miles driven", "Total miles driven on that vehicle",
                "Vehicle make/model and date placed in service",
                "Home office square feet (used regularly and only for business)", "Total square feet of home"]},
            {"type": "heading", "text": "Health insurance and retirement"},
            {"type": "fields", "rows": [
                {"label": "Self-employed health insurance premiums paid", "kind": "currency"},
                {"label": "SEP-IRA / solo 401(k) contributions for your businesses", "kind": "currency",
                 "help": "Total employer + employee limit is {dc_415c_limit}."},
            ]},
        ],
    },
    {
        "id": "entities", "tab": "Business Entities", "title": "LLCs, Partnerships & Other Business Entities",
        "applies_if": ["business_entity"],
        "intro": "One row per entity you own all or part of, including single-member LLCs. This tells your preparer which returns and K-1s to expect.",
        "blocks": [
            {"type": "table", "id": "entities", "rows": 3, "rows_count": "business_entities", "total": True, "columns": [
                {"name": "Entity name", "kind": "text", "width": 24},
                {"name": "Entity type", "kind": "choice", "width": 22, "options": [
                    "Single-member LLC", "Spouses-only LLC", "Multi-member LLC", "Partnership (GP/LP)",
                    "LLC taxed as S corp", "S corporation", "C corporation", "Not sure"]},
                {"name": "Owner", "kind": "choice", "options": WHO, "width": 9},
                {"name": "Your ownership %", "kind": "percent"},
                {"name": "EIN", "kind": "text", "width": 12},
                {"name": "State formed / registered", "kind": "text", "width": 12},
                {"name": "What it does or holds", "kind": "text", "width": 24},
                {"name": "How it is reported", "kind": "choice", "width": 20, "options": [
                    "My Schedule C", "My Schedule E (rental)", "Form 1065 + K-1", "Form 1120-S + K-1", "Form 1120", "Not sure"]},
                {"name": "Who prepares the entity return?", "kind": "text", "width": 18},
                {"name": "K-1 received?", "kind": "choice", "options": ["Yes", "No", "Not yet", "N/A"]},
                {"name": "State LLC fee / franchise tax paid", "kind": "currency"},
                {"name": "Formed, closed, or ownership changed in {tax_year}?", "kind": "text", "width": 20},
            ]},
            {"type": "note", "text": "A single-member LLC is usually reported on your own return: Schedule C for a business, Schedule E for a rental. Enter those numbers on the Self-Employment or Rental sheet."},
            {"type": "note", "text": "Multi-member LLCs, partnerships and S corps file their own return and send each owner a K-1. In community property states such as California, an LLC owned only by a married couple can sometimes be treated as single-member. Ask your preparer."},
            {"type": "heading", "text": "Entity questions"},
            {"type": "table", "id": "entity_qs", "rows": 0, "columns": [
                {"name": "Question", "kind": "label", "width": 24},
                {"name": "Answer", "kind": "text", "width": 22},
            ], "labels": [
                "Do you need the entity returns (1065 / 1120-S) prepared too?",
                "Did any entity pay you a salary (W-2) or guaranteed payments?",
                "Money you put into or took out of each entity this year (contributions / distributions)",
                "Loans between you and any entity"]},
        ],
    },
    {
        "id": "rental", "tab": "Rental & Investment Prop", "title": "Rental & Investment Property (Schedule E)",
        "applies_if": ["rental"],
        "intro": "One column per property. Use this sheet, not Home & Vehicles, for mortgages and property tax on rental or investment property.",
        "blocks": [
            {"type": "heading", "text": "Property details and income"},
            {"type": "table", "id": "rent_info", "rows": 0, "columns": [
                {"name": "Item", "kind": "label", "width": 44},
                {"repeat": "rental_properties", "default": 3, "name": "Property {n}", "kind": "text", "width": 18},
            ], "labels": [
                "Address", "Held in an LLC? (entity name from Business Entities sheet)", "Type (single family, condo, multi-unit, room in home, short-term rental, land held for investment)",
                "Whose / ownership %", "Date bought and purchase price", "Days rented at fair rent",
                "Days of personal use (you or family)", "Rent received", "Other income (late fees, deposits kept)"]},
            {"type": "heading", "text": "Mortgage, property tax and HOA"},
            {"type": "table", "id": "rent_mort", "rows": 0, "columns": [
                {"name": "Item", "kind": "label", "width": 44},
                {"repeat": "rental_properties", "default": 3, "name": "Property {n}", "kind": "text", "width": 18},
            ], "labels": [
                "Lender", "Mortgage interest paid (Form 1098 Box 1)", "Mortgage balance on Jan 1 (Form 1098 Box 2)",
                "Points or refinance costs paid this year", "Mortgage insurance (PMI)", "Property taxes paid",
                "HOA dues", "HOA special assessments"]},
            {"type": "heading", "text": "Operating and other business expenses"},
            {"type": "table", "id": "rent_exp", "rows": 0, "columns": [
                {"name": "Item", "kind": "label", "width": 44},
                {"repeat": "rental_properties", "default": 3, "name": "Property {n}", "kind": "text", "width": 18},
            ], "labels": [
                "Insurance (landlord / hazard / umbrella share)", "Property management fees", "Advertising and tenant screening",
                "Cleaning and maintenance", "Repairs", "Landscaping, pest control, pool", "Utilities you paid",
                "Supplies and small appliances", "Legal and professional fees (incl. tax prep share)",
                "Miles driven to the property (enter miles)", "Commissions (e.g. leasing agent)",
                "Short-term rental platform fees", "Other business expenses (describe)"]},
            {"type": "heading", "text": "Improvements and history"},
            {"type": "table", "id": "rent_hist", "rows": 0, "columns": [
                {"name": "Item", "kind": "label", "width": 44},
                {"repeat": "rental_properties", "default": 3, "name": "Property {n}", "kind": "text", "width": 18},
            ], "labels": [
                "Improvements this year (what, date, cost): new roof, appliances, remodel",
                "Depreciation from last year's return (bring Form 4562)",
                "Passive losses carried over from last year", "Sold this year? (date and price)",
                "Do you actively manage it (approve tenants, set rent)?"]},
        ],
    },
    {
        "id": "other_income", "tab": "Other Income", "title": "Other Income (1099-G, 1099-MISC, K-1, foreign)",
        "applies_if": ["k1", "unemployment", "other_income", "foreign", "household_employee"],
        "intro": "Anything that doesn't fit elsewhere.",
        "blocks": [
            {"type": "heading", "text": "1099-G"},
            {"type": "fields", "both": True, "rows": [
                {"label": "Unemployment compensation (Box 1)", "kind": "currency"},
                {"label": "Federal tax withheld on unemployment (Box 4)", "kind": "currency"},
                {"label": "State/local tax refund received (Box 2)", "kind": "currency",
                 "help": "Only taxable if you itemized last year."},
            ]},
            {"type": "heading", "text": "Schedule K-1s"},
            {"type": "table", "id": "k1", "rows": 4, "columns": [
                {"name": "Entity name", "kind": "text", "width": 26},
                {"name": "Type", "kind": "choice", "options": ["Partnership (1065)", "S corp (1120-S)", "Trust/estate (1041)"], "width": 18},
                {"name": "EIN", "kind": "text", "width": 12},
                {"name": "Received yet?", "kind": "yesno"},
                {"name": "Notes", "kind": "text", "width": 28},
            ]},
            {"type": "heading", "text": "Other income"},
            {"type": "table", "id": "misc", "rows": 5, "total": True, "columns": [
                {"name": "Type", "kind": "choice", "options": ["1099-MISC rents/royalties", "1099-MISC other", "Gambling (W-2G)",
                                                               "Prizes/awards", "Jury duty", "Alimony (divorce before 2019)",
                                                               "Cancelled debt (1099-C)", "Other"], "width": 24},
                {"name": "Whose?", "kind": "choice", "options": WHO, "width": 9},
                {"name": "Payer / description", "kind": "text", "width": 24},
                {"name": "Amount", "kind": "currency"},
                {"name": "Tax withheld", "kind": "currency"},
            ]},
            {"type": "fields", "rows": [
                {"label": "Gambling losses (only deductible if you itemize, up to winnings)", "kind": "currency"},
            ]},
            {"type": "heading", "text": "Foreign and household employees"},
            {"type": "fields", "rows": [
                {"label": "Foreign bank/brokerage accounts: highest combined balance during the year (USD)", "kind": "currency",
                 "help": "Over $10,000 combined usually means an FBAR (FinCEN 114) is due."},
                {"label": "Countries and institutions", "kind": "text"},
                {"label": "Foreign income earned or foreign taxes paid", "kind": "text"},
                {"label": "Household employee name and total wages paid", "kind": "text"},
            ]},
        ],
    },
    {
        "id": "home", "tab": "Home & Vehicles", "title": "Home, Vehicles & Taxes Paid",
        "applies_if": ["home", "home_sale", "car_loan", "vehicle_reg"],
        "intro": "Mortgage interest and property tax count only if you itemize. Your preparer will compare itemizing to the standard deduction.",
        "blocks": [
            {"type": "heading", "text": "Mortgage (Form 1098), one row per loan"},
            {"type": "table", "id": "mort", "rows": 3, "total": True, "columns": [
                {"name": "Lender", "kind": "text", "width": 22},
                {"name": "Property (main home / second home)", "kind": "choice", "options": ["Main home", "Second home"], "width": 14},
                {"name": "Box 1 Mortgage interest", "kind": "currency"},
                {"name": "Box 2 Principal balance (Jan 1)", "kind": "currency"},
                {"name": "Box 3 Loan origination date", "kind": "date"},
                {"name": "Box 6 Points paid", "kind": "currency"},
                {"name": "Mortgage insurance (PMI)", "kind": "currency"},
                {"name": "Box 10 Property tax paid via escrow", "kind": "currency"},
            ]},
            {"type": "note", "text": "Rental or investment property mortgages go on the Rental & Investment Prop sheet. Interest on up to {mortgage_debt_limit} of acquisition debt is deductible (lower for older loans). PMI is deductible again starting 2026."},
            {"type": "heading", "text": "Taxes paid"},
            {"type": "fields", "rows": [
                {"label": "Property tax paid directly (not through escrow)", "kind": "currency"},
                {"label": "State estimated tax payments made in {tax_year} (enter on Payments sheet)", "kind": "text"},
                {"label": "Large purchases with sales tax (car, boat) if you might deduct sales tax", "kind": "currency"},
            ]},
            {"type": "note", "text": "State and local taxes deduction is capped at {salt_cap} (half if married filing separately), lower for high incomes."},
            {"type": "heading", "text": "Vehicle registration (DMV), one row per vehicle"},
            {"type": "table", "id": "dmv", "rows": 3, "total": True, "columns": [
                {"name": "Vehicle (year, make, model)", "kind": "text", "width": 24},
                {"name": "Whose?", "kind": "choice", "options": WHO, "width": 9},
                {"name": "Use", "kind": "choice", "options": ["Personal", "Business", "Mixed"], "width": 10},
                {"name": "Date paid", "kind": "date"},
                {"name": "Total registration paid", "kind": "currency"},
                {"name": "Value-based fee (CA: Vehicle License Fee)", "kind": "currency"},
            ]},
            {"type": "note", "text": "The DMV renewal notice or receipt itemizes the fees. Only the value-based part is deductible, and only if you itemize."},
            {"type": "heading", "text": "Home purchase, sale, or refinance"},
            {"type": "fields", "rows": [
                {"label": "Bought, sold, or refinanced? Which and when?", "kind": "text"},
                {"label": "Sale price and sale date (bring closing statement / 1099-S)", "kind": "text"},
                {"label": "Original purchase price and date", "kind": "text"},
                {"label": "Cost of improvements over the years (approx.)", "kind": "currency"},
                {"label": "Lived in it 2 of the last 5 years?", "kind": "yesno"},
                {"label": "Home energy improvements or solar this year (credits mostly ended after 2025)", "kind": "text"},
            ]},
            {"type": "heading", "text": "Car loan interest (new vehicle, 2025-2028)"},
            {"type": "fields", "rows": [
                {"label": "Vehicle year, make, model and VIN", "kind": "text",
                 "help": "Must be new, for personal use, with final assembly in the US. Loan taken after Dec 31, 2024."},
                {"label": "Interest paid in {tax_year} (lender statement)", "kind": "currency",
                 "help": "Deduction up to {car_loan_interest_max}, even without itemizing."},
            ]},
        ],
    },
    {
        "id": "charity", "tab": "Charitable Giving", "title": "Charitable Giving", "applies_if": ["charity"],
        "intro": "New for 2026: if you don't itemize you can still deduct up to {charity_nonitemizer_single} ({charity_nonitemizer_mfj} joint) of cash gifts. If you itemize, only gifts above 0.5% of income count.",
        "blocks": [
            {"type": "heading", "text": "Cash, check, and card donations"},
            {"type": "table", "id": "cash_gifts", "rows": 8, "total": True, "columns": [
                {"name": "Charity name", "kind": "text", "width": 28},
                {"name": "Date", "kind": "date"},
                {"name": "Amount", "kind": "currency"},
                {"name": "Written receipt? (needed for $250+)", "kind": "yesno"},
                {"name": "Via donor-advised fund?", "kind": "yesno"},
            ]},
            {"type": "heading", "text": "Non-cash donations (clothing, household goods, stock)"},
            {"type": "table", "id": "noncash", "rows": 5, "total": True, "columns": [
                {"name": "Charity name", "kind": "text", "width": 28},
                {"name": "Date", "kind": "date"},
                {"name": "What was given", "kind": "text", "width": 26},
                {"name": "Fair market value", "kind": "currency"},
                {"name": "Your cost / basis (for stock)", "kind": "currency"},
            ]},
            {"type": "fields", "rows": [
                {"label": "Miles driven for charity work", "kind": "number"},
                {"label": "Charitable contribution carryover from last year", "kind": "currency"},
            ]},
        ],
    },
    {
        "id": "gifts", "tab": "Gifts Given", "title": "Gifts to Individuals (Form 709)", "applies_if": ["gifts"],
        "intro": "You can give up to {gift_exclusion} per person per year ({tax_year}) with nothing to file. Above that, a gift tax return (Form 709) is usually due, but tax is owed only after your lifetime exemption ({lifetime_exemption}) is used up.",
        "blocks": [
            {"type": "heading", "text": "Gifts of cash or property, one row per gift"},
            {"type": "table", "id": "gift_list", "rows": 8, "total": True, "columns": [
                {"name": "Recipient", "kind": "text", "width": 20},
                {"name": "Relationship", "kind": "text", "width": 13},
                {"name": "Given by", "kind": "choice", "options": WHO, "width": 9},
                {"name": "Date", "kind": "date"},
                {"name": "What was given", "kind": "choice", "width": 16, "options": [
                    "Cash / check", "Stock or funds", "Real estate", "529 plan contribution", "Business interest",
                    "Forgiven loan", "Other property"]},
                {"name": "Value on date of gift", "kind": "currency"},
                {"name": "Your cost basis (property only)", "kind": "currency"},
                {"name": "Split with spouse? (both consent on 709)", "kind": "yesno"},
                {"name": "Check (per recipient, all gifts this year)", "kind": "rowformula", "width": 24,
                 "formula": '=IF({c1}="","",IF(SUMIFS({r6},{r1},{c1})>Y_gift_exclusion*IF({c8}="Yes",2,1),"Over exclusion: Form 709 likely","Under exclusion"))'},
            ]},
            {"type": "note", "text": "Gifts to a spouse who is a US citizen are unlimited and don't count here (limit {gift_exclusion_noncitizen_spouse} if your spouse isn't a citizen). With gift splitting, a married couple can give 2 x {gift_exclusion} per recipient, but then both spouses file a 709. Gifts from joint or community funds usually count half to each spouse; mark Split = Yes for those."},
            {"type": "note", "text": "529 plans: you can elect to spread a large contribution over 5 years (up to 5 x {gift_exclusion}) on Form 709. The recipient keeps your cost basis on gifted property, so record it."},
            {"type": "heading", "text": "Tuition or medical bills paid directly to the school or provider"},
            {"type": "table", "id": "gift_direct", "rows": 3, "total": True, "columns": [
                {"name": "Paid for (person)", "kind": "text", "width": 20},
                {"name": "Paid to (school / provider)", "kind": "text", "width": 24},
                {"name": "Tuition or medical", "kind": "choice", "options": ["Tuition", "Medical"], "width": 12},
                {"name": "Date", "kind": "date"},
                {"name": "Amount", "kind": "currency"},
            ]},
            {"type": "note", "text": "Payments made straight to a school (tuition only) or a medical provider are unlimited and don't count toward the annual exclusion. Money given to the person to pay the bill does count."},
            {"type": "heading", "text": "Gift history and gifts received"},
            {"type": "fields", "rows": [
                {"label": "Filed a gift tax return (Form 709) in any earlier year? Bring copies.", "kind": "yesno"},
                {"label": "Lifetime exemption used so far (from your last 709)", "kind": "currency"},
                {"label": "Gifts made through a trust this year? (name of trust)", "kind": "text"},
                {"label": "Received gifts or inheritances from a non-US person over {foreign_gift_threshold}?", "kind": "yesno",
                 "help": "Not taxable, but must be reported on Form 3520. Penalties for missing it are large."},
            ]},
        ],
    },
    {
        "id": "health", "tab": "Health & Medical", "title": "Health Coverage & Medical Expenses",
        "applies_if": ["medical", "marketplace"],
        "intro": "Marketplace coverage (1095-A) must be reconciled on the return. Medical costs count only above 7.5% of income and if you itemize.",
        "blocks": [
            {"type": "heading", "text": "Marketplace coverage (Form 1095-A)"},
            {"type": "fields", "rows": [
                {"label": "Months covered through the Marketplace", "kind": "number"},
                {"label": "Annual premium (Column A total)", "kind": "currency"},
                {"label": "Annual second-lowest silver plan (Column B total)", "kind": "currency"},
                {"label": "Advance premium tax credit (Column C total)", "kind": "currency"},
                {"label": "Anyone on the policy who is not in your tax household?", "kind": "yesno"},
            ]},
            {"type": "heading", "text": "Out-of-pocket medical and dental"},
            {"type": "table", "id": "medical", "rows": 0, "total": True, "columns": [
                {"name": "Category", "kind": "label", "width": 40},
                {"name": "Amount", "kind": "currency"},
                {"name": "Notes", "kind": "text", "width": 30},
            ], "labels": ["Health insurance premiums paid with after-tax money", "Long-term care insurance premiums",
                          "Doctors, dentists, hospitals", "Prescriptions", "Glasses, contacts, hearing aids",
                          "Medical miles driven (enter miles in Notes)", "Other medical"]},
            {"type": "note", "text": "Don't include anything paid from an HSA/FSA or reimbursed by insurance."},
        ],
    },
    {
        "id": "retirement_hsa", "tab": "Retirement & HSA", "title": "Retirement Contributions, HSA & Trump Accounts",
        "applies_if": ["ira_contrib", "hsa", "trump_account"],
        "intro": "Workplace 401(k) contributions are already on your W-2 (Box 12). List IRA and HSA activity here.",
        "blocks": [
            {"type": "heading", "text": "IRA contributions for {tax_year} (can be made until the filing deadline)"},
            {"type": "fields", "both": True, "rows": [
                {"id": "ira_trad", "label": "Traditional IRA contributions", "kind": "currency"},
                {"id": "ira_roth", "label": "Roth IRA contributions", "kind": "currency"},
                {"id": "ira_check", "label": "Check against limit", "kind": "formula",
                 "formula": '=IF({ira_trad}+{ira_roth}>Y_ira_limit+Y_ira_catchup,"Over the limit, ask preparer",IF({ira_trad}+{ira_roth}>Y_ira_limit,"OK only if age 50+","OK"))',
                 "help": "Limit {ira_limit}, plus {ira_catchup} catch-up at 50+. Roth phases out at {roth_phaseout_single} single, {roth_phaseout_mfj} joint."},
                {"label": "Covered by a workplace retirement plan?", "kind": "yesno"},
                {"label": "Roth conversion amount this year", "kind": "currency"},
                {"label": "Backdoor Roth (nondeductible contribution then conversion)?", "kind": "yesno"},
            ]},
            {"type": "heading", "text": "Health Savings Account (Forms 5498-SA, 1099-SA)"},
            {"type": "fields", "both": True, "rows": [
                {"label": "HDHP coverage type", "kind": "choice", "options": ["Self-only", "Family", "None"]},
                {"label": "Months covered by the HDHP", "kind": "number"},
                {"id": "hsa_personal", "label": "Contributions you made directly (not through payroll)", "kind": "currency"},
                {"id": "hsa_employer", "label": "Employer + payroll contributions (W-2 Box 12 code W)", "kind": "currency"},
                {"label": "Check against limit", "kind": "formula",
                 "formula": '=IF({hsa_personal}+{hsa_employer}>Y_hsa_family+Y_hsa_catchup,"Over the family limit, ask preparer","Compare to your limit")',
                 "help": "Limit {hsa_self} self-only, {hsa_family} family, +{hsa_catchup} if 55+."},
                {"label": "HSA distributions (1099-SA Box 1)", "kind": "currency"},
                {"label": "All distributions used for medical costs?", "kind": "yesno"},
            ]},
            {"type": "heading", "text": "Trump accounts for children"},
            {"type": "fields", "rows": [
                {"label": "Child born 2025-2028 eligible for the $1,000 pilot deposit (Form 4547)?", "kind": "yesno"},
                {"label": "Contributions made to a child's Trump account", "kind": "currency"},
            ]},
            {"type": "heading", "text": "Saver's credit"},
            {"type": "fields", "rows": [
                {"label": "Any full-time students in the household age 18+?", "kind": "yesno"},
            ]},
        ],
    },
    {
        "id": "education", "tab": "Education & Childcare", "title": "Education, Childcare & Educator Expenses",
        "applies_if": ["childcare", "education", "educator", "college_student", "plan_529"],
        "intro": "Childcare for kids under 13 (so you can work) may qualify for a credit. Tuition may qualify for education credits.",
        "blocks": [
            {"type": "heading", "text": "Childcare providers"},
            {"type": "table", "id": "care", "rows": 4, "total": True, "columns": [
                {"name": "Provider name", "kind": "text", "width": 24},
                {"name": "Address", "kind": "text", "width": 26},
                {"name": "EIN or SSN of provider", "kind": "text", "width": 14},
                {"name": "Child", "kind": "text", "width": 14},
                {"name": "Amount paid", "kind": "currency"},
            ]},
            {"type": "fields", "rows": [
                {"label": "Dependent care FSA amount (W-2 Box 10)", "kind": "currency",
                 "help": "Limit is {dep_care_fsa} for 2026."},
            ]},
            {"type": "heading", "text": "College costs (Form 1098-T), one row per student"},
            {"type": "table", "id": "t1098", "rows": 3, "total": True, "columns": [
                {"name": "Student", "kind": "text", "width": 18},
                {"name": "School", "kind": "text", "width": 22},
                {"name": "Box 1 Payments for tuition", "kind": "currency"},
                {"name": "Box 5 Scholarships/grants", "kind": "currency"},
                {"name": "Books & required supplies paid", "kind": "currency"},
                {"name": "Room and board paid", "kind": "currency"},
                {"name": "Computer / internet for school", "kind": "currency"},
                {"name": "Year in college (1st-4th, grad)", "kind": "text", "width": 12},
            ]},
            {"type": "fields", "both": True, "rows": [
                {"label": "Student loan interest paid (Form 1098-E)", "kind": "currency",
                 "help": "Deduction up to {student_loan_interest_max}."},
                {"label": "K-12 educator classroom expenses", "kind": "currency",
                 "help": "Up to {educator_expense_max} per educator."},
            ]},
            {"type": "heading", "text": "529 college savings plans, one row per account"},
            {"type": "table", "id": "p529", "rows": 3, "total": True, "columns": [
                {"name": "Account owner", "kind": "text", "width": 16},
                {"name": "Beneficiary (student)", "kind": "text", "width": 16},
                {"name": "Plan name and state", "kind": "text", "width": 20},
                {"name": "Contributions in {tax_year}", "kind": "currency"},
                {"name": "Withdrawals (1099-Q Box 1)", "kind": "currency"},
                {"name": "Earnings part (1099-Q Box 2)", "kind": "currency"},
                {"name": "Qualified costs paid with it (tuition, room & board, books)", "kind": "currency"},
                {"name": "Used for K-12 tuition, loans, or rolled to a Roth IRA?", "kind": "text", "width": 20},
            ]},
            {"type": "note", "text": "Some states give a deduction for 529 contributions. A withdrawal is tax-free when it is no more than the qualified costs, after costs used for education credits are set aside."},
        ],
    },
    {
        "id": "payments", "tab": "Payments & Prior Year", "title": "Estimated Payments & Prior-Year Information",
        "intro": "Payments you made toward {tax_year} tax, plus a few items from last year's return.",
        "blocks": [
            {"type": "heading", "text": "Estimated tax payments for {tax_year}"},
            {"type": "table", "id": "est", "rows": 0, "total": True, "columns": [
                {"name": "Installment (due date)", "kind": "label", "width": 30},
                {"name": "Federal date paid", "kind": "date"},
                {"name": "Federal amount", "kind": "currency"},
                {"name": "State date paid", "kind": "date"},
                {"name": "State amount", "kind": "currency"},
            ], "labels": ["Q1 ({due_1})", "Q2 ({due_2})", "Q3 ({due_3})", "Q4 ({due_4})",
                          "Prior-year refund applied to {tax_year}", "Extension payment / other"]},
            {"type": "heading", "text": "From last year's return"},
            {"type": "fields", "rows": [
                {"label": "Prior-year adjusted gross income (AGI)", "kind": "currency",
                 "help": "Needed to e-file if you changed preparers."},
                {"label": "Prior-year federal refund (or amount owed)", "kind": "currency"},
                {"label": "Prior-year state refund (or amount owed)", "kind": "currency"},
                {"label": "Did you itemize last year?", "kind": "yesno"},
                {"label": "Carryovers (capital loss, charity, NOL, passive loss)", "kind": "text"},
                {"label": "New preparer this year? (bring last year's full return)", "kind": "yesno"},
            ]},
            {"type": "heading", "text": "Notices and other questions"},
            {"type": "fields", "rows": [
                {"label": "IRS or state letters received (describe, bring copies)", "kind": "text"},
                {"label": "Was any return from a prior year not filed?", "kind": "yesno"},
                {"label": "Any identity theft or fraud issues?", "kind": "yesno"},
            ]},
        ],
    },
    {
        "id": "questions", "tab": "Questions for Preparer", "title": "Questions & Notes for Your Preparer",
        "intro": "Anything you're unsure about, big life changes, or plans for next year.",
        "blocks": [
            {"type": "table", "id": "qs", "rows": 12, "columns": [
                {"name": "Topic", "kind": "text", "width": 22},
                {"name": "Question or note", "kind": "text", "width": 70},
                {"name": "Answer (preparer)", "kind": "text", "width": 40},
            ]},
        ],
    },
]

# --------------------------------------------------------------------------------------
# Document checklist
# --------------------------------------------------------------------------------------
DOCUMENTS = [
    {"doc": "Photo ID (you and spouse)", "what": "Driver's license or state ID", "from": "You", "needs": "always", "folder": "personal", "match": ["photo id", "drivers license", "driver license", "state id", "passport"]},
    {"doc": "Last year's tax return", "what": "Federal and state, all schedules", "from": "You / prior preparer", "needs": "always", "folder": "personal", "match": ["prior year return", "last year return", "tax return", "form 1040", "1040"]},
    {"doc": "IRS Identity Protection PIN letter (CP01A)", "what": "Only if you have an IP PIN", "from": "IRS", "needs": "always", "folder": "personal", "match": ["ip pin", "cp01a", "identity protection"]},
    {"doc": "Social Security cards / ITIN letters", "what": "For anyone new on the return", "from": "SSA / IRS", "needs": ["dependents", "life_events"], "folder": "personal", "match": ["social security card", "ss card", "itin"]},
    {"doc": "Divorce decree or separation agreement", "what": "If marital status changed", "from": "Court", "needs": ["life_events"], "folder": "personal", "match": ["divorce", "separation agreement"]},
    {"doc": "Dependent care and custody papers (Form 8332)", "what": "Only if a parent outside the household is involved", "from": "Other parent", "needs": ["dependents"], "folder": "personal", "match": ["8332", "custody"]},
    {"doc": "Form W-2", "what": "Wages from each employer", "from": "Employers", "needs": ["w2"], "folder": "income", "match": ["w-2", "w2"]},
    {"doc": "Tip / overtime records", "what": "Pay stubs or employer statement of qualified tips and overtime", "from": "Employer", "needs": ["tips_overtime"], "folder": "income", "match": ["overtime", "tips", "tip record"]},
    {"doc": "Form 1099-INT", "what": "Bank and Treasury interest", "from": "Banks, brokerages", "needs": ["interest_div"], "folder": "income", "match": ["1099-int", "1099int", "interest"]},
    {"doc": "Form 1099-DIV", "what": "Dividends", "from": "Brokerages, funds", "needs": ["interest_div"], "folder": "income", "match": ["1099-div", "1099div", "dividend"]},
    {"doc": "Form 1099-B / consolidated brokerage 1099", "what": "Investment sales (full PDF)", "from": "Brokerages", "needs": ["sold_investments"], "folder": "investments", "match": ["1099-b", "1099b", "consolidated", "brokerage 1099", "composite 1099"]},
    {"doc": "Form 1099-DA and exchange reports", "what": "Digital asset sales", "from": "Crypto exchanges", "needs": ["crypto"], "folder": "investments", "match": ["1099-da", "1099da", "crypto", "coinbase", "digital asset"]},
    {"doc": "RSU / ESPP / stock option statements", "what": "Supplemental cost basis, Forms 3921 / 3922", "from": "Employer stock plan", "needs": ["stock_comp"], "folder": "investments", "match": ["rsu", "espp", "3921", "3922", "stock option", "supplemental"]},
    {"doc": "Form 1099-R", "what": "Retirement plan, IRA, pension, annuity distributions", "from": "Plan custodians", "needs": ["retirement_dist"], "folder": "income", "match": ["1099-r", "1099r"]},
    {"doc": "Form SSA-1099", "what": "Social Security benefits", "from": "Social Security Administration", "needs": ["social_security"], "folder": "income", "match": ["ssa-1099", "ssa1099", "social security benefit"]},
    {"doc": "Form 1099-NEC / 1099-K / 1099-MISC", "what": "Freelance, gig, platform income", "from": "Clients, platforms", "needs": ["self_employed", "other_income"], "folder": "business", "match": ["1099-nec", "1099nec", "1099-k", "1099k", "1099-misc", "1099misc"]},
    {"doc": "Business income and expense records", "what": "Profit & loss, bank and card statements, mileage log, home office details", "from": "You / bookkeeper", "needs": ["self_employed", "business_entity"], "folder": "business", "match": ["profit and loss", "p&l", "pnl", "mileage log", "business expense", "bookkeeping", "home office"]},
    {"doc": "Entity tax returns and K-1s", "what": "Form 1065 / 1120-S and each owner's K-1", "from": "Entity / its preparer", "needs": ["business_entity"], "folder": "business", "match": ["1065", "1120-s", "1120s", "entity return"]},
    {"doc": "New entity paperwork", "what": "EIN letter, formation filing, operating agreement (new or changed entities only)", "from": "You / state", "needs": ["business_entity"], "folder": "business", "match": ["ein letter", "cp575", "operating agreement", "articles of organization", "formation"]},
    {"doc": "State LLC fee / franchise tax receipts", "what": "For example California Form 3522 annual tax and Form 3536 fee", "from": "State tax agency", "needs": ["business_entity"], "folder": "business", "match": ["3522", "3536", "franchise tax", "llc fee"]},
    {"doc": "Rental income and expense records", "what": "Rent ledger, receipts, property manager year-end statement", "from": "You / property manager", "needs": ["rental"], "folder": "property", "match": ["rent ledger", "rental income", "rental expense", "property manager", "rent roll"]},
    {"doc": "Form 1098 for each rental / investment property", "what": "Mortgage interest and balance", "from": "Lender", "needs": ["rental"], "folder": "property", "match": ["rental 1098", "1098 rental", "investment property 1098"]},
    {"doc": "Property tax bills for rental / investment property", "what": "Amounts and dates paid", "from": "County", "needs": ["rental"], "folder": "property", "match": ["rental property tax", "property tax rental"]},
    {"doc": "HOA statements for rental / investment property", "what": "Annual dues and special assessments", "from": "HOA", "needs": ["rental"], "folder": "property", "match": ["hoa"]},
    {"doc": "Prior-year depreciation schedule (Form 4562)", "what": "So depreciation continues correctly", "from": "Last year's return", "needs": ["rental"], "folder": "property", "match": ["4562", "depreciation"]},
    {"doc": "Schedule K-1", "what": "Partnership, S corp, trust, estate", "from": "Entity", "needs": ["k1"], "folder": "income", "match": ["k-1", "k1"]},
    {"doc": "Form 1099-G", "what": "Unemployment, state refund", "from": "State agency", "needs": ["unemployment"], "folder": "income", "match": ["1099-g", "1099g", "unemployment"]},
    {"doc": "Form W-2G and gambling records", "what": "Gambling winnings and losses", "from": "Casinos, apps", "needs": ["other_income"], "folder": "income", "match": ["w-2g", "w2g", "gambling"]},
    {"doc": "Form 1099-C", "what": "Cancelled debt", "from": "Lender", "needs": ["other_income"], "folder": "income", "match": ["1099-c", "1099c", "cancelled debt", "canceled debt"]},
    {"doc": "Foreign account statements", "what": "Highest balance per account", "from": "Foreign banks", "needs": ["foreign"], "folder": "income", "match": ["foreign", "fbar"]},
    {"doc": "Household employee payroll records", "what": "Wages paid, W-2 issued", "from": "You / payroll service", "needs": ["household_employee"], "folder": "business", "match": ["household employee", "nanny", "payroll"]},
    {"doc": "Form 1098 Mortgage interest", "what": "Each mortgage", "from": "Lender", "needs": ["home"], "folder": "property", "match": ["1098 mortgage", "mortgage interest", "form 1098", "1098"]},
    {"doc": "Property tax bills / receipts", "what": "Amounts and dates paid", "from": "County", "needs": ["home"], "folder": "property", "match": ["property tax", "secured tax"]},
    {"doc": "Closing statements and Form 1099-S", "what": "Home purchase, sale, or refinance", "from": "Escrow / title company", "needs": ["home_sale"], "folder": "property", "match": ["1099-s", "1099s", "closing statement", "closing disclosure", "settlement statement", "hud-1", "escrow"]},
    {"doc": "Car loan interest statement", "what": "Interest paid; purchase contract with VIN", "from": "Auto lender", "needs": ["car_loan"], "folder": "property", "match": ["car loan", "auto loan", "vehicle loan"]},
    {"doc": "Vehicle registration renewal", "what": "Renewal notice or receipt showing the fee breakdown, each vehicle", "from": "DMV", "needs": ["vehicle_reg"], "folder": "property", "match": ["registration", "dmv"]},
    {"doc": "Charity receipts", "what": "Written acknowledgement for gifts of $250+", "from": "Charities", "needs": ["charity"], "folder": "deductions", "match": ["charity", "donation", "charitable", "acknowledgement", "acknowledgment"]},
    {"doc": "Prior gift tax returns (Form 709)", "what": "Every 709 ever filed, to track the lifetime exemption", "from": "You / prior preparer", "needs": ["gifts"], "folder": "gifts", "match": ["709"]},
    {"doc": "Gift records", "what": "Checks or transfer confirmations; statements valuing stock on the gift date; appraisals for real estate or business interests; original cost basis", "from": "You / broker / appraiser", "needs": ["gifts"], "folder": "gifts", "match": ["gift record", "gift letter", "gift transfer", "gift"]},
    {"doc": "Tuition or medical bills paid for someone else", "what": "Shows payment went directly to the school or provider", "from": "School / provider", "needs": ["gifts"], "folder": "gifts", "match": ["paid for", "tuition paid", "medical paid"]},
    {"doc": "Form 8283 support / appraisals", "what": "Non-cash gifts over $500 (appraisal over $5,000)", "from": "You / appraiser", "needs": ["charity"], "folder": "deductions", "match": ["8283", "appraisal"]},
    {"doc": "Form 1095-A", "what": "Health Insurance Marketplace coverage", "from": "Marketplace", "needs": ["marketplace"], "folder": "deductions", "match": ["1095-a", "1095a", "marketplace"]},
    {"doc": "Medical and dental receipts", "what": "Out-of-pocket costs", "from": "Providers, pharmacy", "needs": ["medical"], "folder": "deductions", "match": ["medical", "dental", "pharmacy", "hospital", "doctor"]},
    {"doc": "Form 5498 / IRA contribution receipts", "what": "IRA contributions and conversions", "from": "IRA custodian", "needs": ["ira_contrib"], "folder": "deductions", "match": ["5498", "ira contribution", "roth contribution", "roth conversion"]},
    {"doc": "Forms 5498-SA and 1099-SA", "what": "HSA contributions and distributions", "from": "HSA custodian", "needs": ["hsa"], "folder": "deductions", "match": ["5498-sa", "5498sa", "1099-sa", "1099sa", "hsa"]},
    {"doc": "Trump account / Form 4547 records", "what": "Pilot election and contributions", "from": "You / custodian", "needs": ["trump_account"], "folder": "deductions", "match": ["4547", "trump account"]},
    {"doc": "Childcare provider statements", "what": "Provider name, address, tax ID, amount", "from": "Daycare / camp", "needs": ["childcare"], "folder": "education", "match": ["childcare", "child care", "daycare", "day care", "preschool", "camp", "after school"]},
    {"doc": "Form 1098-T", "what": "College tuition, each student", "from": "School", "needs": ["education", "college_student"], "folder": "education", "match": ["1098-t", "1098t"]},
    {"doc": "College bills and receipts", "what": "Tuition, room and board, books, computer", "from": "School / you", "needs": ["college_student", "plan_529"], "folder": "education", "match": ["tuition", "college bill", "room and board", "bursar"]},
    {"doc": "Student's own W-2s and scholarship letters", "what": "For the dependency and credit checks", "from": "Student", "needs": ["college_student"], "folder": "education", "match": ["scholarship", "student w-2", "student w2"]},
    {"doc": "Form 1098-E", "what": "Student loan interest", "from": "Loan servicer", "needs": ["education"], "folder": "education", "match": ["1098-e", "1098e", "student loan"]},
    {"doc": "Form 1099-Q", "what": "529 / Coverdell withdrawals", "from": "Plan administrator", "needs": ["plan_529"], "folder": "education", "match": ["1099-q", "1099q"]},
    {"doc": "529 plan year-end statements", "what": "Contributions and withdrawals by account", "from": "Plan administrator", "needs": ["plan_529"], "folder": "education", "match": ["529"]},
    {"doc": "Classroom supply receipts", "what": "K-12 educator expenses", "from": "You", "needs": ["educator"], "folder": "education", "match": ["classroom", "educator", "school supplies"]},
    {"doc": "Estimated payment confirmations", "what": "Federal and state, with dates", "from": "IRS / state / bank", "needs": ["estimated"], "folder": "personal", "match": ["estimated", "1040-es", "1040es", "540-es", "540es", "eftps", "direct pay", "quarterly"]},
    {"doc": "IRS / state notices", "what": "Copies of any letters", "from": "IRS / state", "needs": ["irs_letters"], "folder": "personal", "match": ["notice", "irs letter", "ftb letter", "cp2000", "letter"]},
]
