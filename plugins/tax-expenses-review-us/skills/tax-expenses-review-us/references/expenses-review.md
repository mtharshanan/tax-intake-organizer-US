# Expenses Review ("review my bank statements")

Works on its own or with the tax organizer; sections 1, 2 and 8 say what changes.

Reads the person's own bank, credit card and brokerage statements and builds one
workbook, the "<year> Expenses Review", that finds the tax-related spending and income
in them: rental and business expenses by property or business, charity, medical,
childcare and education, 529, IRA and HSA contributions, estimated tax payments and
more. The person confirms each payee once; the totals they confirm go into the tax
organizer.

It suggests; the person decides, and their preparer makes the tax calls. A category is
never a conclusion that something is deductible.

Layout, categories and flag rules: `structure/expenses-review.json`.

## 0. Before reading anything

This is the one step that reads amounts out of the person's documents, so ask first,
every time a new set of statements is read:

1. Say what happens: "I'll read the statements in 10 Bank Statements, list every
   transaction with a suggested category, and build a working file you check. I copy
   no full account numbers. Your statements aren't changed or moved. OK?"
2. Find the statements (section 1) and show the list: file name, and the account if
   the name shows it. Read only after they say yes to that list.

A helper (someone the folder owner shared the folder with) can run this only if the
owner agreed; ask the helper to confirm that.

## 1. Where the statements go

The statements live in the `Tax-<year>` folder, in a subfolder named by `folder` in
`structure/expenses-review.json` ("10 Bank Statements"). If it doesn't exist, offer to
create it with a "What goes here.txt" that says `folder_holds`, and ask the person to
add their statements there:

- **Best:** the bank's or card's transaction export for the whole year (CSV, OFX, QFX
  or QBO). Most banks offer one under account activity.
- **Also fine:** monthly PDF statements, or a year-end summary from a card or
  brokerage. A scanned page works but may be read less reliably.
- Brokerage accounts: the monthly or year-end statements; the 1099s still go in
  `03 Investments`.

No organizer folder? Use any folder the person names, or statements they attach, and
save the workbook next to them; the rest is the same. Without the organizer, ask for
the rental property and business names (section 2) and stop after section 7: the
Summary is the result to hand to a preparer.

When the organizer's folder check runs, files in this subfolder are statements for this
review, not checklist documents: don't list them as unrecognised.

## 2. Ask about the accounts (once per year)

From the file names, or after a first look, list each account in one short table and
ask the person to fix it:

- **Account:** institution, type, last 4 (never more).
- **Whose:** you, spouse, joint, a business or a trust; for a card with several card
  numbers, whose card each last 4 is.
- **Use:** personal, a rental property, a business, or mixed.

Fill guesses from the organizer if there is one: rental property names or addresses,
business names, entity names. These names go on the Lists sheet.

## 3. Read each statement

Work account by account, in date order. Prefer an export over a PDF of the same period.
For each line keep date, description, amount (money in positive, money out negative; on
a card, purchases negative and payments to the card positive), account and source file.

**Masking, before anything is written:** accounts are named by institution, type and
last 4 only. In descriptions, any run of 6 or more digits (card, account, loan, policy,
reference numbers) is removed or cut to its last 4. Keep payee names. Never write SSNs,
dates of birth, addresses printed on the statement header, or user names.

**While reading:**

- **Tax year only:** lines dated outside the tax year are left out and counted on Read
  Me ("12 lines from Dec 2025 left out").
- **Duplicates:** the same account and period twice (a PDF and an export) is read once.
  Overlapping exports: a line with the same account, date, amount and description is
  kept once.
- **Missing months:** say which months an account doesn't cover.

## 4. Payees and categories

1. **Payee:** turn each description into a short payee name: drop store numbers, dates,
   reference numbers, city and card words ("POS", "ACH", "DEBIT"). Lines from the same
   business share one payee.
2. **Exclude first:** money moving between the person's own accounts (same amount out of
   one and into another within `transfer_match_days`), payments to their own cards, and
   payroll deposits are categories whose `per` is "exclude". They show on Transactions
   but never count in a total, so nothing is counted twice.
3. **Suggest a category** for each payee from the category `hints`, the account's use,
   and what the organizer says (a payee near a rental address goes to that property).
   Anything unclear is "Ask me", with one plain question in the Payee Map note.
4. **Property or business:** for categories whose `per` is property or business, fill
   it when the account or payee makes it clear; otherwise leave it blank for the person.
5. Most spending is Personal. That's expected: say so, and that it's listed so they can
   check nothing tax-related is hiding there.

Never mark a guess as certain. Put the reason in the Payee Map note when it isn't
obvious ("Paid from the rental property account").

**Flags:** for each `flag_rules` entry that fires, put its question in the Payee Map
note of that payee (or the Transactions Claude note for a single line). They are
questions, not findings.

## 5. Build the workbook

With the `xlsx` skill, following the sheets in `structure/expenses-review.json`, and the
organizer's style: yellow input cells with blue text, green formulas, grey labels,
frozen header rows and filters on every table, dropdowns from the Categories and Lists
sheets, and landscape fit-to-width printing. Sheet order: Read Me, Payee Map, Summary,
Transactions, Categories, Lists.

- Formulas, not typed totals, so the person's changes flow through: Transactions looks
  up each payee's Category and Property or business in the Payee Map (INDEX and MATCH),
  unless an override is typed; the Summary uses COUNTIF, SUMIF and SUMIFS over
  Transactions with fixed ranges sized by `rows`.
- Leave out Exclude lines in every Summary total by category, not by sign.
- Save it as `file_name` ("2026 Expenses Review.xlsx") in the statements subfolder.
  It stays an `.xlsx`: never convert it to a Google Sheet. For a later change, replace the
  contents of that same file, after checking for a newer version; if your tools can only
  create files, list the changes or give the updated file to upload as a new version.
  Never save a second copy and delete the first.
  Check for a newer copy before saving over an earlier build, as for the organizer.
- Recalculate until there are no formula errors, and check the Summary's Part 3 is 0.

Tell the person in a few lines: accounts and lines read, lines left out and why, how
many payees, how many are Ask me, and the three or four largest tax-related totals.

## 6. What the person does (Read Me "How to use")

1. **Payee Map:** check each payee's Category and Property or business, and answer any
   question. Every transaction for that payee follows.
2. **Transactions:** for a single line that's different, use the override columns.
3. **Summary:** totals by category and by property or business. A brand-new category
   typed on Categories needs "refresh my expenses review".
4. When the Payee Map is done, say "copy my expenses to the organizer".

## 7. Refresh and rebuild

"Refresh my expenses review" or new statements added: read only new files, add their
lines, add new payees, and keep everything the person typed (Payee Map Category,
Property or business and Your answer, matched by payee name; overrides and notes on
Transactions, matched by date, account, amount and description; Copied to organizer?
by category). Add Summary rows for categories now in use. Never wipe their work; say how
many lines and payees were added.

## 8. Copy the totals to the organizer

When the person says the Payee Map is done ("copy my expenses to the organizer"):

1. Show a short table from the Summary: category, property or business, total, and the
   organizer sheet and row it would go to (Goes to). Leave out Personal, Exclude, Ask me
   and categories marked Copied or Not needed.
2. Point out what doesn't copy as a number: mortgage payments (the 1098 has the
   interest), property manager payouts (their owner statement has the detail),
   improvements (listed with dates, not deducted), wages, refunds and transfers.
3. On their yes, write each total into the matching yellow cell of the organizer (the
   property's or business's column where there is one). If a cell already has a value,
   show both and ask which to keep; never overwrite silently. Add "From Expenses Review"
   in the row's notes cell where the sheet has one. Follow the organizer's rule for
   working on a shared organizer.
4. Mark those categories Copied to organizer? = Yes, and say which sheets changed.

No organizer? Say the Summary is ready to hand to their preparer as it is, and mention
once that the Tax Intake Organizer (US) can take the totals.

## 9. Privacy and sharing

- The statements and this workbook hold every purchase the person made. They stay in
  the statements subfolder. When the person says "share with my preparer", remind them
  that sharing the Tax folder shares this subfolder too, and ask whether to keep it out
  (the preparer usually needs only the organizer and the forms). Moving it takes their
  yes.
- Never put amounts, payees or account digits in an email or in the "For your preparer"
  summary; say only that an Expenses Review exists if the person wants that.
- Never change, rename, move or delete a statement.

## Limits to say plainly

- It doesn't replace receipts, the mileage log, the 1098, 1099 and 1098-T forms, or a
  property manager's owner statement.
- Totals are only as complete as the statements; missing months show on Read Me.
- Cash and checks show only as amounts; the person says what they were for.
