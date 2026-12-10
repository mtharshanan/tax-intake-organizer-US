# State Modules

Available for 2026: California (`CA/2026.json`), New York, New Jersey,
Connecticut (`NY`, `NJ`, `CT`), Arizona, Colorado, Georgia, Illinois,
North Carolina (`AZ`, `CO`, `GA`, `IL`, `NC`), Pennsylvania, Michigan, Massachusetts,
Indiana, Ohio (`PA`, `MI`, `MA`, `IN`, `OH`), Virginia (`VA`), Maryland, Minnesota, Wisconsin,
Missouri (`MD`, `MN`, `WI`, `MO`), Utah, Kentucky, Idaho, Mississippi, Iowa (`UT`, `KY`,
`ID`, `MS`, `IA`), Oregon, South Carolina, Alabama, Louisiana, District of Columbia (`OR`,
`SC`, `AL`, `LA`, `DC`), and Washington capital gains tax
(`WA/2026.json`). States with no income tax are listed in `no_income_tax/<year>.json`
(code → name, plus one note); they get no sheet. The organizer takes a home `state`
plus `other_states`, and adds each one's module in that order (see `build-workbook.md`).

A state module is one JSON file per state per year: `config/states/<ST>/<year>.json`.
Where the files live: WA and `no_income_tax` in the core plugin,
`plugins/tax-intake-organizer-us/skills/tax-intake-organizer/config/states/`; every other
state in `state-modules/<region>/<ST>/<year>.json` (northeast: NY NJ CT PA MA MD VA DC;
midwest: MI IN OH IL WI MN MO IA KY; south-and-west: CA OR AZ CO UT ID GA NC SC AL MS LA).
`dev/build_regions.py` turns each region into a data-only state-pack plugin,
`plugins/tax-intake-organizer-us-<region>/`; run it after any change, and add a new state
to a region in `REGIONS` there. Keep each pack well under 175 KiB.
It uses the same schema as the files in `structure/`, so adding a state is a data change only.

```json
{
  "state": "CA",
  "name": "California",
  "values": [
    {"key": "ca_renters_credit_single", "label": "...", "value": 60, "fmt": "currency",
     "status": "verified", "source": "FTB ..."}
  ],
  "notes": ["Free-text notes shown on the Limits sheet"],
  "screening": [
    {"id": "ca_renter", "q": "Did you rent your main home in California for over half the year?",
     "sheet": "state", "help": "..."}
  ],
  "sheets": [
    {"id": "state", "tab": "California", "title": "California Information",
     "intro": "...", "blocks": [ ...same block types as structure/sheets.json... ]}
  ],
  "documents": [
    {"doc": "Rent receipts / landlord name and address", "what": "...", "from": "Landlord",
     "needs": ["ca_renter"]}
  ]
}
```

Rules:

- A document many states share (other state's return, use tax receipts, 529 statements,
  military retirement, rent receipts, tax-exempt interest by state, city work-location
  record) is written as `{"std": "<id>", "needs": ["xx_..."]}`, with the fields from
  `structure/state-documents.json`. Use it instead of repeating the document.
- Size budget: the plugin directory refuses a plugin whose non-image files total over
  500 KiB (`run_tests.py` checks this). JSON files keep one leaf object per line with no
  indentation; reformat with `python3 dev/format_json.py` after editing. A field or column
  with no `kind` is `text`, so leave `"kind": "text"` out.
- A document with the same `doc` name as one already on the checklist (e.g. "Other state's
  tax return") isn't repeated; its `needs` are added to the existing row.

- Set `"no_income_tax": true` for a state whose module covers only a narrow tax (like
  Washington's capital gains tax); Start Here then says no income tax return is needed (or shows `start_label` if set).

- Prefix every key and screening id with the state code (`ca_...`) so states can't collide
  with federal ids.
- A screening question's `sheet` must be the `id` of a sheet in this module (or a federal
  sheet id).
- State sheets are inserted just before "Payments & Prior Year". State screening questions
  are added after the federal ones, and state documents after the federal checklist.
- State values appear in their own group on the Limits sheet and get `Y_<key>` names.
- `{placeholders}` in text can use any federal or state value key, plus `{tax_year}` and
  `{state_name}`.
- Local income taxes (PA local EIT, Michigan cities, Indiana counties, Ohio cities and
  school districts, Maryland counties, Kansas City and St. Louis, Kentucky cities and
  counties, Portland Metro and Multnomah County, Alabama cities, NYC and Yonkers) go
  on the state's own sheet. The W-2 sheet has no local boxes, so a state with a local wage
  tax adds a table for W-2 Boxes 18 to 20 (see `pa_local_w2`, `mi_city_w2`, `in_county_w2`, `oh_local_w2`, `mo_local_w2`, `ky_local_w2`, `or_local_w2`, `al_local_w2`). Maryland
  county tax is withheld together with state tax in Box 17, so Maryland asks only for the
  county on December 31, and Iowa's school district surtax (a share of the state tax) asks
  only for the school district on December 31.
- Idaho's sheet id is `idaho`, not `id`, so it can't be confused with the `id` field.
- The District of Columbia is a module like a state (`DC`). Its 529 table id is
  `dc_529_table`, because `dc_529` is a screening id.
- A `choice` list's options, joined with commas, must stay under 255 characters (Excel's
  limit for a list validation). For a longer list, offer the common answers plus
  "Another ...", and list the rest in `help`.
- Federal sheets already collect state wages and withholding (W-2 boxes 15-17), state
  estimated payments, and state of residence, so the state module should only add what is
  state-specific.

## What each state sheet collects

Moved here from the plugin's `references/workbook-layout.md` (v0.18.0) to keep the plugin under the directory size cap. California, New York and Washington stay listed there.

| Sheet | Included | Collects |
|---|---|---|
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
