# Evaluating bank statement formulas

**Expand the exact statement definition before looking for values.** One missing account can block a portfolio while an independent calculation on the same form remains usable.

**Target Stratbox procedure.** For the 22 BM-1 reference results on forms 101, 102 and 123. Their use as official economic aggregates or alongside another publisher requires separate comparability evidence.

## Contents

1. Bind the definition to the issue.
2. Evaluate the eleven form 101 balances.
3. Preserve signs in the eight income calculations.
4. Calculate the three capital measures.
5. Test completeness and reopen a changed definition.

## 1. Which observations belong to the formula?

**A1 · Start from the named definition.** For [BM-01](../../../02-What/01-Stratbox/01-Statistical-objects/06-Bank-statement-formulas.md#1-one-basis) fix the definition edition, [bank, form, occurrence](../01-Discovery-and-preparation/23-Selecting-reporting-forms-banks-and-groups.md), reporting date, actual time basis, perimeter, unit and applicable layout. Establish the account-plan correspondence on that issue. For each requested expression open the indicated definition table below. Read each code as text. Associate it with the coefficient +1 or −1 on its left, taking +1 for an unsigned first term. Preserve decimal-looking codes, punctuation and meaningful zeros.

Build the expected terms independently of the reported rows. Bind each to its source position and qualification before summing. The same eligible observation may contribute to several different definitions. Preserve the complete contribution list for each.

## 2. Which closing stocks enter form 101?

**A2 · Use the [BM-02](../../../02-What/01-Stratbox/01-Statistical-objects/06-Bank-statement-formulas.md#2-form-101) table of eleven expressions.** Select the [chapter A monetary close](../03-Interpretation-and-alignment/08-Reading-account-windows-on-form-101.md) at the stated side. On side 1 verify individual loans, company loans, securities and central bank deposits and interbank loans. On side 2 verify household, corporate and government funds, corporate accounts including escrow, corporate deposits, escrow and central bank loans before revaluation. Look up 45.0 exactly. Neither 45 nor an opening stock supplies that term.

A complete expansion has 129 term uses and 90 distinct side and code pairs. For [BM-03](../../../02-What/01-Stratbox/01-Statistical-objects/06-Bank-statement-formulas.md#2-form-101) compare the actual corporate funds terms with the union of government funds, accounts including escrow and corporate deposits. Establish the same twelve, four and twenty-two positions respectively, each once. Counting alone would miss a substitution.

Set every required corporate amount to one thousand rubles. The total is 38 thousand. Account 408 contributes within the four accounts and supplies the separate escrow row. Changing only 408 to three raises corporate accounts from four to six and corporate funds from 38 to 40. Adding the new escrow again would give 43. Require independent alignment before comparing with [published client balances](../02-Collection-and-decoding/08-Selecting-lending-and-funding-tables.md).

## 3. What is the sign on form 102?

**A3 · Use the [BM-04](../../../02-What/01-Stratbox/01-Statistical-objects/06-Bank-statement-formulas.md#3-form-102) table of eight expressions.** Bind the admitted statement total over the actual year-to-date interval. For the numeric layout preserve five-place codes, padding leading zeros where supported. Confirm 39 signed uses of 38 distinct codes across the eight definitions. Keep the sign of the reported amount before applying its coefficient.

| Requested result | Discriminating check |
| --- | --- |
| Net interest income and other income | With only 24000 equal to one and all remaining terms reported zero, both results equal one |
| Net fee income | A reported −19 at 27000 stays −19 |
| Operating expenses | A reported 12 at 48000 contributes −12 |
| Reserves | A value at 15000 adds, one at 37000 subtracts |
| Profit before tax | Subtract 02000 from 01000 |
| Taxes | Subtract 04000 from 03000 |
| Net profit | Subtract 61102 from 61101 |

The two positive uses of 24000 prevent treating those two lines as a disjoint decomposition. Use the specified profit expression. For a separate [signed quarterly increment](02-Selected-quarter-calculation.md) establish additivity, the included earlier subtotal and precision first. That signed income calculation cannot establish gross disbursements.

## 4. Which capital fields are needed?

**A4 · Use the [BM-05](../../../02-What/01-Stratbox/01-Statistical-objects/06-Bank-statement-formulas.md#4-form-123) table of three expressions.** Match C1 to the numeric layout and C3 to a stock at the reporting date. Preserve the observed token even where integer equivalence is supported. A blank is distinct from 000. Two equivalent spellings for one position require resolution.

With code 102 equal to 8 and 105 equal to 3, base capital is 8 and main capital 11 in thousands of rubles. These are nested. Require 000 separately for total capital. The three expressions have four uses of three fields.

## 5. What can be released?

**A5 · Check one eligible observation per required term.** Under [BM-06](../../../02-What/01-Stratbox/01-Statistical-objects/06-Bank-statement-formulas.md#5-evidence-and-limits) stop the affected expression on duplicate assignment, incompatible scope, absence, unreadable evidence or nondisclosure. Preserve genuine zeros. Limit explanations, components and combinations that could expose restricted values. Where all terms qualify, sum signed finite decimals exactly in thousands of rubles without intermediate rounding. Keep reporting precision and specify any presentation conversion and rounding.

Under [BM-07](../../../02-What/01-Stratbox/01-Statistical-objects/06-Bank-statement-formulas.md#5-evidence-and-limits) return the definition, signed operands and locations, qualifications, period, scope and value or reason. Separate the reported field, calculation and rendered view. On a rule or observation change locate every dependent expression even if its display is unchanged. For example, changing 102 on form 123 reopens base and main capital. Keep the prior selection for an authorized quotation. Check [workbook custody](../06-Edition-and-delivery/12-Producing-and-checking-a-bank-form-workbook.md) before any replacement.

**FIXED.** The exact expression, code rules and selected occurrence determine the result. Shared terms can create overlap between valid rows.

**BOUNDED_OPEN.** Evaluate a named expression or the complete set on its own evidence. Change one shared term, move a value to the wrong side and replace a required zero with a blank.
