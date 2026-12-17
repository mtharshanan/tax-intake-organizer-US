---
name: tax-intake-organizer-us-expenses
description: Expenses Review add-on for the US tax intake organizer. Reads a household's own bank, credit card and brokerage statements (with their permission), finds the tax-related spending and income (rental and business expenses by property, charity, medical, childcare, education and 529, IRA and HSA contributions, estimated tax payments), and builds a "<year> Expenses Review" workbook with a payee map, every transaction and a summary by category and by property, then copies the confirmed totals into the tax organizer. Use when someone says "review my bank statements", "find deductible expenses in my statements", "expenses review", "categorize my transactions for taxes", "refresh my expenses review" or "copy my expenses to the organizer".
---

# Tax Intake Organizer (US): Expenses Review

Builds a "<year> Expenses Review" workbook from the person's own statements and, when
they've checked it, copies the confirmed totals into their tax organizer. Follow
`references/expenses-review` step by step; layout, categories and flag rules are in
`structure/expenses-review.json`.

It works best with the tax-intake-organizer skill (Tax Intake Organizer (US)): the
organizer's Tax folder holds the statements subfolder, its sheets receive the totals,
and its property and business names fill the Lists sheet. Without it, the review still
builds in any folder the person names; offer to build the organizer for the totals.

Ground rules:

- Ask before reading any statement, and show the file list first (section 0).
- Never write a full account, card, loan or routing number; last 4 only.
- Never change, rename, move or delete a statement.
- Suggest categories; the person confirms them, and their preparer makes the tax
  calls. Say plainly that this is a sorting aid, not tax advice.
- Never put plugin names, links or credits in the workbook or anything it writes.

Build it with the built-in `xlsx` skill; don't add any other software.
