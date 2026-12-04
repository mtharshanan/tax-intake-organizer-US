# Workbook Layout

| Sheet | Always? | Collects |
|---|---|---|
| Start Here | yes | Steps, privacy note, Helpers list (who else can edit the Tax folder), color key, progress counters, key dates, sheet links |
| Screening | yes | Yes / No / Not sure questions. Each answer cell is named `Q_<id>` |
| Document Checklist | yes | Documents with a Needed? formula driven by `Q_` names, a Have it? column, the Tax-<year> subfolder to save each one in, and a Files count from Files Received |
| Files Received | yes | One row per file found in the Tax folder: checklist document, a link to the file, its folder, created date, the person's notes, and who added it. Filled by the folder check |
| Taxpayer Info | yes | Names, DOB, last-4 SSN, filing status, address, state of residence, refund preference |
| Dependents | if `dependents` / `college_student` | Dependents table, plus college students and adult children (school, enrollment, own income) |
| W-2 Wages | if `w2` / `tips_overtime` | One row per W-2 (boxes 1-5, 12, 14-17), tips and overtime premium |
| Interest & Dividends | if `interest_div` | 1099-INT and 1099-DIV tables |
| Investments | if `sold_investments` / `crypto` / `stock_comp` | 1099-B / 1099-DA summary, crypto, RSU/ESPP/ISO, loss carryover |
| Retirement Income | if `retirement_dist` / `social_security` | 1099-R table, QCDs, rollovers, IRA basis, SSA-1099 |
| Self-Employment | if `self_employed` | One column per Schedule C business (sole prop / single-member LLC): info, income, 1099s, expense categories, vehicle, home office |
| Business Entities | if `business_entity` | One row per LLC, partnership, S/C corp: type, ownership %, EIN, how it is reported, K-1 status, state LLC fee |
| Rental & Investment Prop | if `rental` | One column per property (`counts.rental_properties`). Schedule E: details, income, mortgage, property tax, HOA, operating expenses, improvements, depreciation; one column per property |
| Other Income | if `k1`, `unemployment`, `other_income`, `foreign`, `household_employee` | 1099-G, K-1s, misc income, gambling, FBAR, household employee |
| Home & Vehicles | if `home`, `home_sale`, `car_loan`, `vehicle_reg`, `energy` | 1098 table, property tax, DMV registration per vehicle, home sale, solar credit carryforward, energy rebates and SREC income, car loan interest |
| Charitable Giving | if `charity` | Cash and non-cash gift tables, mileage, carryover |
| Gifts Given | if `gifts` | One row per gift with value, basis, gift splitting and a per-recipient Form 709 check; direct tuition/medical payments; prior 709s; foreign gifts received |
| Health & Medical | if `medical` / `marketplace` | 1095-A totals, out-of-pocket medical categories |
| Retirement & HSA | if `ira_contrib` / `hsa` / `trump_account` | IRA contributions with limit check, HSA with limit check, Trump accounts |
| Education & Childcare | if `childcare`, `education`, `educator`, `college_student`, `plan_529` | Childcare providers, dependent care FSA, 1098-T college costs, 529 accounts, 1098-E, educator expenses |
| California | if state is CA | Residency and CA-source income, income CA treats differently, renter's credit, CA credits, SDI and CA withholding, CA property/home equity rules, deductions CA still allows, health coverage, use tax |
| CA Entities | if CA and `business_entity` | One row per entity: CA return type, $800 annual tax, LLC fee, CA total income, PTE election and credit, 592-B withholding |
| New York | if NY is set | Residency and statutory resident test, NYC and Yonkers, income NY treats differently, NY credits and college tuition table, STAR, MCTMT and NYC UBT, use tax |
| NY Workdays | if NY and `ny_residency` / `ny_remote` | One row per job: days in NY, at home, elsewhere, employer-required home office, NY share estimate; other NY-source income |
| New Jersey / Connecticut | if that state is set | Residency, credit table for tax paid to NY or another state, income the state treats differently, property tax (NJ deduction / credit, CT credit incl. car tax), credits, NJ health coverage, CT Paid Leave, use tax |
| Arizona / Colorado / Georgia / Illinois / North Carolina | if that state is set | Residency, income the state treats differently, state credits (AZ donation credits, IL K-12 table, GA and CO credits), use tax, estimate notes |
| Virginia | if VA is set | Residency, locality and reciprocity, income VA treats differently (age deduction, military benefits, disability), Virginia529 / ABLEnow table, credits (EITC, low-income, educator, credit certificates), pass-through entity tax, use tax |
| Pennsylvania | if PA is set | Residency and reciprocity, local earned income tax (home municipality, PSD code, moves, Philadelphia), local W-2 table (Boxes 18-20), Local Services Tax, Philadelphia Wage Tax refund and School Income Tax, income PA treats differently (401(k) deferrals, retirement, 529), Schedule UE table, tax forgiveness, Working Pennsylvanians and childcare credits, Property Tax/Rent Rebate, use tax |
| Michigan | if MI is set | Residency and reciprocity, city income tax (home and work city, days outside the city), city W-2 table, income MI treats differently (retirement subtraction, 529, tips/overtime), exemptions, homestead and home heating credits, EITC, use tax |
| Massachusetts | if MA is set | Residency and days worked in MA, 4% surtax planning (expected income, one-time gains, estimates, filing separately), Schedule HC coverage table, income and deductions MA treats differently (rent, commuter, student loan, 529), credits (child and family, circuit breaker, septic, lead paint, solar), use tax |
| Indiana | if IN is set | Residency and reciprocity, county on January 1, county W-2 table, deductions (renter's, homeowner's, military), exemptions, 529 credit, EITC, use tax |
| Ohio | if OH is set | Residency and domicile affidavit, city income tax (home and work city, collector, days outside the work city), local W-2 table for city and school district lines, net profit and JEDD, school district income tax (SD 100), income OH treats differently (retirement, military, medical), Ohio 529 / STABLE table, credits, pass-through entity tax, use tax |
| Maryland | if MD is set | Residency and reciprocity, county on December 31 (county tax) and nonresident special tax, income MD treats differently (pension exclusion, military, childcare), capital gains surtax, Maryland 529 / ABLE table, credits (EITC, child, student loan, senior), pass-through entity tax, use tax |
| Minnesota | if MN is set | Residency and reciprocity, renter's credit table (one row per CRP), homeowner property tax refund, income MN treats differently (Social Security, public pension, military, 529), credits (Child Tax Credit, Working Family, K-12 education, childcare), use tax |
| Wisconsin | if WI is set | Residency and reciprocity, school district, retirement income (age 67 subtraction, $5,000 subtraction, exempt pensions), homestead credit and school property tax / rent credit, Edvest 529 table, credits and subtractions, use tax |
| Missouri | if MO is set | Residency, Kansas City and St. Louis earnings tax (home and work city, days outside the city, withholding), city W-2 table, income MO treats differently (Social Security, public and private pensions, military, capital gains), MOST 529 / ABLE table, credits (property tax credit, Working Family), use tax |
| Utah | if UT is set | Residency and domicile tests, retirement and Social Security credits, my529 / ABLE table, credits (child, earned income, at-home parent, carryforwards), use tax |
| Kentucky | if KY is set | Residency and reciprocity, local occupational license tax (home and work location, days elsewhere, withholding, net profits), local W-2 table, income KY treats differently (pension exclusion, pre-1998 government service, military), credits (personal, childcare, tuition, family size), use tax |
| Idaho | if ID is set | Residency, grocery credit (months in Idaho, SNAP months), retirement benefits deduction and other income differences, IDeal 529 / ABLE table, credits and deductions (child, energy, education donations), use tax |
| Mississippi | if MS is set | Residency and extra exemptions, retirement income exemption (vs early distributions), other income differences, MACS / MPACT 529 table, credits (charitable, foster care, childcare, adoption), use tax |
| Iowa | if IA is set | Residency and Illinois reciprocity, school district surtax (district on December 31), retirement income exclusion at 55, other income differences, ISave 529 / IAble table, credits (tuition and textbook, childcare, earned income), use tax |
| Oregon | if OR is set | Residency and Washington commuters (days worked in Oregon), Portland Metro SHS, Multnomah PFA and Arts Tax, local and transit tax W-2 table, income OR treats differently (pre-1991 federal pensions, kicker 1099-G), 529 / ABLE table, credits (Kids Credit, childcare, retirement income, Cultural Trust) |
| South Carolina | if SC is set | Residency, retirement and age 65 deductions, military, income SC treats differently (capital gains, tips and overtime), Future Scholar 529 table, credits (tuition, two-wage earner, childcare, solar), use tax |
| Alabama | if AL is set | Residency, city occupational tax (work location, withholding, self-employment), local W-2 table, retirement and income AL treats differently (exempt pensions, $6,000 at 65, overtime), CollegeCounts 529 table, credits (Accountability Act, Schedule OC), use tax |
| Louisiana | if LA is set | Residency, retirement and income LA treats differently (exempt government and military pensions, exclusion at 65), START 529 table, credits and deductions (childcare, K-12 tuition, school tuition organization), use tax |
| District of Columbia | if DC is set | Residency (domicile, 183-day home, commuter refund), Schedule H property tax credit, child care and family credits, income DC treats differently, DC 529 table, unincorporated business franchise tax |
| Washington | if WA and `wa_cap_gains` | Capital gains tax: taxable and exempt long-term gains, charity, payments |
| (none) | no-income-tax state | Start Here shows the state as having no income tax return; a note is on the Limits sheet |
| State - XX | if a state without a module is set | Placeholder notes table |
| Payments & Prior Year | yes | Federal and state estimated payments by quarter, prior-year AGI, refunds, carryovers, notices |
| Questions for Preparer | yes | Free-form questions table |
| <year> Limits | yes | Every config value with status and source. Numeric values are named `Y_<key>` |

## Formula links

- Columns marked `repeat` in `structure/sheets.json` are copied once per item using the profile's
  `counts` (e.g. "Property {n}"). Tables with `rows_count` get at least that many rows.
- Screening answer cells → `Q_<id>` → Document Checklist `Needed?` and Start Here progress.
- Limits sheet values → `Y_<key>` → limit checks on Retirement & HSA.
- Currency columns in tables with `total: true` get a SUM row named `T_<tableid>_<col#>`
  so later sheets (or a state module) can reference them.

## Conventions

Yellow fill + blue text = input. Green = formula. Grey = label. Data validation on yes/no,
choices, dates and amounts. Fit-to-width landscape printing on every sheet.
