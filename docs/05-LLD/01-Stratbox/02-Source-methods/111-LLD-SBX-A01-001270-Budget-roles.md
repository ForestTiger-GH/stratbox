# LLD-SBX-A01-001270 · Budget line identity and annual eligibility

**Line 4 can be a financing flow in one annex and a stock in another.** This proposed [matrix interpretation](../../../02-What/01-Stratbox/02-Publisher-coverage/16-Budget-execution-lines-and-history.md#1-one-figure-in-a-matrix) resolves [the dated line and parent](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/14-Matching-budget-execution-lines.md) before testing any fiscal arithmetic. It covers the nine execution publications.

[Direct dependencies](112-Budget-roles-dependencies.md#lld-sbx-a01-001270) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000080#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m01) · [R02](#lld-sbx-a01-001270r02). Determines the economic meaning of the complete line within the selected perimeter.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001270r01). Binds the eligible statement to the actual period band.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-001270r02). Qualifies the component scope of the own revenue check.

## Contents

1. Locate the actual period band.
2. Resolve a line in its perimeter.
3. Apply annual exceptions.
4. Establish matrix coverage.

## 1. Bind the actual sheet

### LLD-SBX-A01-001270#I01

**FIXED.** The fiscal interpreter owns the economic identity and status of each source position. Keep F federal, C consolidated with state extra-budgetary funds and S constituent consolidated budgets in aggregate distinct. Summing F and S supplies no consolidation rule for C.

### LLD-SBX-A01-001270#R01

Resolve the [requested publication](109-LLD-SBX-A01-001260-Fiscal-selection.md#lld-sbx-a01-001260r01) and [actual attachment](109-LLD-SBX-A01-001260-Fiscal-selection.md#lld-sbx-a01-001260r02). Require a unique applicable sheet by perimeter, annex, cadence, title, scale, line anchors and ordered periods. Match .3 to M, .2 to Q and .1 to Y. Require equivalent positive support for any missing heading. Resolve an extra candidate, conflicting suffix, date or perimeter before selecting it. Preserve native code as text, complete parent path and effective label, notes, sheet, row, column, period, measuring basis, raw token, sign and scale for each [actual position](../01-Issue-and-revision-selection/03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r03).

Require exact signed decimal amounts in billions of rubles. Preserve source precision and signs including redemptions. For M and Q flows require an evidenced 1 January reset and continuous coverage through the actual month or quarter end. A Q column ending in June describes January through June. A calendar year in Y requires its independent annual publication. For C line 4 use the stock rule below. Retain the source day or interval separately from the publication clock.

## 2. Resolve the economic address

### LLD-SBX-A01-001270#R02

Expand the [revenue](../../../02-What/01-Stratbox/02-Publisher-coverage/16-Budget-execution-lines-and-history.md#2-revenue-expenditure-and-balance), [expenditure and balance](../../../02-What/01-Stratbox/02-Publisher-coverage/16-Budget-execution-lines-and-history.md#2-revenue-expenditure-and-balance) and [financing](../../../02-What/01-Stratbox/02-Publisher-coverage/16-Budget-execution-lines-and-history.md#3-financing-or-a-position) tables for the chosen perimeter. Resolve the member forward by parent and printed code, then back by complete label and scope. Require agreement. For example, 1.2.1 gives domestic production related revenue in F, VAT in C and profit tax in S. In S compare revenue less nonrepayable receipts with own revenue on matching terms. Preserve the reported 1.2 and separate discrepancy.

Preserve 2.10 social policy separately from 2.1 general public services. Check the recipient scope of transfers at 2.14. Line 3 is the signed balance with deficit negative. Keep 3.1 separate where present. Parentage never establishes an exhaustive partition. In F line 4.1.1 already excludes account changes. In S that same code gives securities issuance. Keep the actual borrowing or repayment definition on each financing line.

For C the only role of this group is 4, unallocated Unified Tax Account funds. Require a stock day through a consistent explicit date or established closing convention. An explicit date can override a generic default only when consistent with the source role. Hold an unresolved date conflict. Never apply the cumulative reset to this position.

## 3. Establish annual applicability

### LLD-SBX-A01-001270#R03

For Y use the [annual table](../../../02-What/01-Stratbox/02-Publisher-coverage/16-Budget-execution-lines-and-history.md#4-annual-lines-across-2010-and-2011) by measurement year. Add continuation roles to the directory even where the sheet carries no separate printed number. Require the precise parent and heading. Retain absence of a printed code as evidence. Through 2010 include 2.1 debt service detail within its parent, combined culture and media at 2.8 and combined health and sport at 2.9. Only F and S use the early transfer role at 2.14. Mark the corresponding later detail positions inapplicable.

From 2011 exclude the included debt detail and the early combined roles. Select the culture and health details and, only in F and S, the general transfer detail. C retains its ordinary transfer line throughout. Require a separate bridge across definitions and assess later changes, including 2023, independently. Never add included debt service back to its parent.

## 4. Count applicable positions

### LLD-SBX-A01-001270#R04

**BOUNDED_OPEN.** Check an explicit restricted roster, headlines 1, 2 and 3 or the full matrix. Before matching readings generate every requested year, period and role. Use these independent counts per perimeter. The middle column includes signed balance roles.

| Perimeter | Revenue | Expenditure and balances | Financing or position | M or Q | Y before exclusions | Y through 2010 | Y from 2011 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F | 13 | 17 | 17 | 47 | 51 | 48 | 47 |
| C | 10 | 17 | 1 | 28 | 31 | 29 | 28 |
| S | 6 | 16 | 11 | 33 | 37 | 34 | 33 |

Compare identities and occurrence counts. A blank applicable slot is a gap. A number in an excluded slot conflicts with the profile. A new measured role, duplicate, contradictory mapping or unexplained amount outside the headers prevents a full verdict. Keep independent accepted positions and report omitted controls. Bound inspected sheets, actual cells, numeric widths, reference versions and time. Preserve the verified subset on interruption. Revisit affected uses when a heading or date changes even if the amount survives.

### LLD-SBX-A01-001270#V01

For 2006 through 2025 count 119 × 20 candidates and remove 5 × 8 and 15 × 11 inapplicable roles. This leaves 945 F, 565 C and 665 S. Swapping the two culture spans preserves the combined count and changes the applicability test. Verify each member separately.

### LLD-SBX-A01-001270#V02

F 4.1.1 of 50 and F 4.1.6 of seven leave the reported first figure at 50. Subtracting seven again gives an unsupported 43. Comparable C line 4 positions of seven and nine support a change of two with no financing-flow implication. An empty 3 alongside a filled 3.1 cannot complete the required headlines.
