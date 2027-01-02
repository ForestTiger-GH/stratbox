# Qualifying the SORS credit populations

**Start with the exact source positions for one reporting day.** A request to view one region can still depend on national totals, the other regions and two smaller portfolios.

**Target Stratbox procedure.** For qualifying the stock evidence behind SORS, the regional corporate credit reconstruction. Use this profile only where the chosen geographic and activity editions apply.

## Contents

1. Establish the stock selection.
2. Check each reporting area.
3. Reconcile activity populations.
4. Verify each amount and shared condition.
5. Count the distinct restrictions.

## 1. Which source observations are due?

**A1 · Freeze the common basis.** For [SV-01](../../../02-What/01-Stratbox/02-Publisher-coverage/11-SORS-credit-source-populations.md#1-stock-selection) identify native reporting date, [availability cutoff](../01-Discovery-and-preparation/15-Selecting-an-issue-at-a-cutoff.md), source and reference editions, selected interpretations, reporting step and unit in millions of rubles. Check borrower, residence, allocation and currency boundaries. Extract the applicable date from a rolling history. Verify each dated publication independently.

Expand the [SV-02](../../../02-What/01-Stratbox/02-Publisher-coverage/11-SORS-credit-source-populations.md#1-stock-selection) source list by the actual [publication roles](../02-Collection-and-decoding/08-Selecting-lending-and-funding-tables.md). Six groups require outstanding and overdue debt each for rubles, the foreign category including precious metals and the total. For two groups require just the two totals.

| Book | Required positions per group | Groups | All positions |
| --- | --- | --- | --- |
| C07 | 96 reporting areas × 26 traditional headings | 6 | 14,976 |
| C09 | 26 national traditional headings | 6 | 156 |
| C11 | 81 national corporate activity categories | 6 | 486 |
| C17 | 8 districts × 16 corporate sections or residuals | 2 | 256 |
| C13 | National SME total and its individual entrepreneurs | 6 | 12 |
| C14 and C15 | 81 national categories for each respective population | 6 each | 972 |
| C18 | 8 districts × 16 SME sections or residuals | 2 | 256 |
| C03 and C05 | 96 geographic totals for each respective population | 6 each | 1,152 |

Require all 52 groups and 18,266 positions. Preserve all six industry sheets in C07. Identify whether the other readings cover a stock slice or the whole book. Exclude district issuance from the stock set.

Under [SV-03](../../../02-What/01-Stratbox/02-Publisher-coverage/11-SORS-credit-source-populations.md#1-stock-selection) an explicitly included C01 history adds six groups and 576 positions. Match all selected corporate totals by area, measure and date. Hold affected comparisons on disagreement. It neither replaces C07 nor adds an independent restriction on that same stock. Its absence alone leaves the ten mandatory inputs unchanged.

## 2. Which rows may be added?

**A2 · Recover the dated roster.** For [SV-04](../../../02-What/01-Stratbox/02-Publisher-coverage/11-SORS-credit-source-populations.md#2-reporting-areas-and-activities) identify 85 disjoint regional units, two inclusive parents, eight federal districts and the national total. Assign each basic unit to one district. For Arkhangelsk verify Nenets and the remainder. For Tyumen verify Khanty-Mansi, Yamalo-Nenets and the remainder. Never add an inclusive parent to its own contributors. [Check the perimeter](03-Resolving-territories-and-reporting-rows.md) independently of agreement in the reported figures.

## 3. What is inside Other?

**A3 · Expand the [SV-05](../../../02-What/01-Stratbox/02-Publisher-coverage/11-SORS-credit-source-populations.md#2-reporting-areas-and-activities) section table.** Preserve all 88 two-digit OKVED2 classes and leading zeros. Keep subclasses, traditional headings and translations distinct from these keys. Under [SV-06](../../../02-What/01-Stratbox/02-Publisher-coverage/11-SORS-credit-source-populations.md#3-two-meanings-of-other) build the expected partitions separately.

| Scope | Individually reported | Other |
| --- | --- | --- |
| National | 80 classes | 80, 84, 87, 88, 96, 97, 98, 99 |
| Each district | Sections A through M, P and R | Sections N, O, Q, S, T and U |

Check every district and measure independently. After expanding the sections, the district residual adds classes 77, 78, 79, 81, 82, 86, 94 and 95 to national Other. Compare the sum of district residuals to national Other plus those eight national amounts only on common, complete and disjoint coverage, allowing for rounding.

Replacing P by Q in the named list preserves its size. It adds 85 to the residual and removes 86, 87 and 88. Hold use of the old correspondence. Even exact agreement of totals cannot reconstruct a lost heading.

## 4. Which amounts qualify?

**A4 · Match coordinates, then amounts.** Under [SV-07](../../../02-What/01-Stratbox/02-Publisher-coverage/11-SORS-credit-source-populations.md#4-agreement-and-repetitions) require each expected position exactly once per role with occurrence, sheet, row, column, value, interpretation and unit. Reject a duplicate replacing a missing row, a swapped caption, an unresolved amount, a negative stock or reconstructed activity offered as a native observation. Preserve disputed evidence.

Check currency sums, overdue within outstanding, geographic partitions, agreements and nesting under the [applicable reporting intervals](../04-Integration-and-calculation/18-Reconstructing-regional-corporate-credit.md). Intersect, retaining endpoint inclusion. Contact solely at an excluded endpoint is empty. Success of individual checks still requires a common assignment.

## 5. What enters the strict comparison?

**A5 · Count by two routes.** Under [SV-08](../../../02-What/01-Stratbox/02-Publisher-coverage/11-SORS-credit-source-populations.md#4-agreement-and-repetitions) take only total headings from C07 and C09 for strict corporate totals. Retain the other 97 × 25 × 6 = 14,550 observations for traditional and [conditional readings](../04-Integration-and-calculation/19-Testing-industry-correspondences.md). Of the 3,716 remaining observations, eighteen national totals repeat, six per portfolio. Keep both supports and intersect their conditions. A disagreement can block use. A repetition cannot double the weight of an agreed centre.

Independently count (96 + 81) × 6 = 1,062 for each portfolio. Add 128 × 2 to each of corporate and SME. The distinct aggregate count is 1,318 + 1,318 + 1,062 = 3,698. Investigate any membership difference even if both counts agree.

**FIXED.** Source position, aggregate support and counted economic quantity are distinct.

**BOUNDED_OPEN.** Check the mandatory selection alone or include the qualified history. Test the wrong residual, a swapped district heading and a history conflicting at one date.
