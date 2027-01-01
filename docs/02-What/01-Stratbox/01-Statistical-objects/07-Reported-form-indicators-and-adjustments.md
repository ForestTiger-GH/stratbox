# Reported form indicators and adjustments

A group reports 100 on its total assets line and a positive consolidation adjustment of 20. The form 802 model reads 100. Adding 20 again would answer another question. On form 803 the user can request a separate signed adjustment for a particular section, row and interval.

**Target definition RI-1.** This proposed Stratbox reading identifies 106 direct indicator positions in three reference models and two limited adjustment families. Its field meanings apply to qualified editions of the [specified reporting forms](../02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md). It establishes no full financial model for forms 134 or 803.

## Contents

1. Read the actual percentage for a bank or group.
2. Select a group balance and follow its hierarchy.
3. Identify the eligible adjustment pair.
4. Calculate the net adjustment and preserve its limits.

## 1. Actual percentages

**RI-01 · Direct observation.** For a direct position, require a unique subject, form, occurrence, source revision, dataset, code and measure. Keep the actual reporting date, basis, source evidence and original value status. A direct model row identifies an observation under a named definition. The source remains independently identifiable. Neither a missing row nor a blank field can be assigned a reported zero.

**RI-02 · Percentage sets.** For form 135 use the bank's section 3 actual percentage. For form 805 use the appropriate bank or group under [BF-04 through BF-06](../02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md). These are percentage levels at a point in time. Keep the actual field and any normalization. In this reading allow the reviewed Cyrillic counterpart of H, case and spacing variations. H20.2 and H20.4 can correspond to H20_2 and H20_4 respectively. Resolve a collision before relying on a number.

| Form | Positions in RI-1 | Count |
| --- | --- | ---: |
| 135 | H1.0, H1.1, H1.2, H1.4, H2, H3, H4, H6, H7, H12, H18, H27, H29 | 13 |
| 805 | H20.0, H20.1, H20.2, H20.4, H22, H26, H28 | 7 |

An actual value of 11.45 means 11.45% on the stated basis. Preserve a reported zero. A change from 11.45% to 11.95% is 0.50 percentage points for comparable observations. The same code on two dates still requires a check of the underlying definition. No regulatory compliance conclusion follows.

## 2. Group balance on form 802

**RI-03 · Amount.** Use the reporting group's REGN_GKO and STR line. Read the VSEGO stock in thousands of rubles. Keep optional positive, negative and intragroup adjustments separate. Missing optional fields do not invalidate an otherwise qualified total. If the total itself is blank, the adjustments cannot supply it. Neither this group stock nor a difference of two stocks establishes [new loans during a quarter](03-Loan-disbursements-across-periods.md).

**RI-04 · Reference hierarchy.** The 34 roots, 44 children and eight grandchildren below define the 86 direct positions. Each listed descendant has the root in its row. Each grandchild belongs to the listed child sharing its first two code components. The dash in this directory means no defined descendants at that level. It says nothing about a balance. Use these explicit relationships for this edition only. Require the corresponding published meaning and retain its full label. The short root descriptions are navigation aids.

| Root | Subject | Children | Grandchildren |
| --- | --- | --- | --- |
| 1 | Cash and equivalents | — | — |
| 2 | Funds at central banks | 2.1 | 2.1.1 |
| 3 | Funds at credit institutions | — | — |
| 4 | Financial assets at amortised cost | 4.1, 4.2, 4.3 | 4.1.1, 4.1.2 |
| 5 | Financial assets at fair value through other comprehensive income | 5.1, 5.2, 5.3, 5.4 | 5.1.1 |
| 6 | Financial assets at fair value through profit or loss | 6.1, 6.2, 6.3, 6.4, 6.5, 6.6 | 6.1.1, 6.2.1 |
| 7 | Investments in entities participating in the group | — | — |
| 8 | Equity-accounted investments | — | — |
| 9 | Fixed assets, right-of-use assets and inventories | 9.1 | — |
| 10 | Goodwill and intangible assets | 10.1, 10.2, 10.3 | — |
| 11 | Tax assets | 11.1 | 11.1.1, 11.1.2 |
| 12 | Other assets | — | — |
| 13 | Assets of disposal groups held for sale | — | — |
| 14 | Total assets | — | — |
| 15 | Financial liabilities at amortised cost | 15.1, 15.2, 15.3, 15.4, 15.5, 15.6, 15.7 | — |
| 16 | Financial liabilities at fair value through profit or loss | 16.1, 16.2, 16.3, 16.4, 16.5, 16.6, 16.7 | — |
| 17 | Tax liabilities | 17.1, 17.2, 17.3, 17.4 | — |
| 18 | Liabilities linked to disposal groups held for sale | — | — |
| 19 | Other liabilities | 19.1 | — |
| 20 | Provisions for contingent credit obligations and other potential losses | — | — |
| 21 | Total liabilities | — | — |
| 22 | Shareholders’ contributions | 22.1, 22.2 | — |
| 23 | Share premium | — | — |
| 24 | Repurchased shares or interests | — | — |
| 25 | Revaluation of financial assets through other comprehensive income | — | — |
| 26 | Revaluation of fixed and intangible assets | — | — |
| 27 | Revaluation of nonresident members’ assets and liabilities | — | — |
| 28 | Revaluation of assets held for sale | — | — |
| 29 | Change due to credit risk on fair-valued liabilities | — | — |
| 30 | Revaluation of cash flow hedges | — | — |
| 31 | Other equity components | 31.1, 31.2, 31.3 | — |
| 32 | Profit or loss | 32.1 | — |
| 33 | Non-controlling interests | — | — |
| 34 | Total equity including non-controlling interests | — | — |

A child can be a disclosed part of its parent. The listed children need not exhaust that parent. Code 14 is its own observation. Rows 4.3, 5.4, 6.6, 15.7 and 16.7 can all have the same title for digital financial assets. They keep separate identities and valuation or balance contexts. The [overview and full statement under BW-02](../05-Product-and-release-obligations/01-Banking-form-workbooks.md) must preserve that distinction.

## 3. Limited pairs

**RI-05 · Form 134.** For a bank at the reporting date select one of the roots 104.2.2, 106.1.2, 111.1.2, 112.2.2, 203.2.2 or 207.1.2. The C1 codes are U followed by the root and suffix .1 for the positive amount and .2 for the negative amount. For example, pair U104.2.2.1 with U104.2.2.2. Both amounts come from C3. Preserve a stock basis, unit and positive scale explicitly supported by this issue. A nearby code with a different root cannot supply the sibling.

**RI-06 · Form 803.** For a group use the same section RAZDEL, line STR and inclusive interval for the positive KORR_P and negative KORR_M. Preserve the actual row code including leading zeros. Require a supported start no later than the end, with both preceding the reporting date, the stated unit and positive scale. VSEGO remains independently reported. The year-to-date calendar of form 102 grants no default interval here.

## 4. Signed result

**RI-07 · Field arithmetic.** For either family the caller needs one verified pair from the selected occurrence and revision, with identical subject, measurement, perimeter and scale. The reference offer covers integer amounts of absolute value below ten to the sixteenth in the stated reporting unit. Require an evidenced sign convention. The positive member is nonnegative. Under a magnitude convention the negative member is nonnegative. Under a signed convention it is nonpositive.

Return the positive amount less the absolute magnitude of the negative amount, exactly in the stated unit and scale. For a positive amount of 28, a magnitude of 10 and a signed amount of −10 give the same result of 18 under their respective conventions. For 3 and a magnitude of 9 the result is −6. Preserve both fields, the convention, period and evidence. The result is a field adjustment alone.

An absent pair leaves no selected calculation. One absent or blank sibling leaves the affected result missing. Contradictory signs, mismatched axes or duplicate operands block the calculation. An unknown convention leaves the use unproved, even if the second field is zero. Keep restrictions on indirect disclosure in force. A changed source, rule or selection triggers [IS-07 and IS-08](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md) before renewed reliance.
