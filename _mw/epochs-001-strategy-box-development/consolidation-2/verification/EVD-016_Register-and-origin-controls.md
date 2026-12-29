# Which omissions can change the register answer?

Work 10, sensitivity of the comparison in SYN-059 §§2–4 at ee5d7dfc. Use RI17–19 of SRC-060 and SYN-060 §4 for the two legal forms and three sizes, EVD-013 §3 for country roles. This checks how those comparisons depend on actual zeros and on the unit of account. It introduces no new observations. Keep exact, mutually exclusive integer classes separate from rounded amounts, unknown membership or different editions.

## 1. Complete enumeration at total six

For a fixed table define a mask as a choice of which of its six detail cells to reveal. Count a mask if the full table is uniquely determined by the visible cells and the designated exact sums. Use all ordered nonnegative six-tuples with total six. Placing five separators among eleven slots gives 462. For each of three choices of sums and each mask, group those tuples by the sums and the visible entries at their given positions. Count each singleton group for the table in it. The comparison therefore covers 462 × 64 × 3 = 88,704 readings. The number of uniquely identifying masks varies even with total and dimensions fixed.

| Information | Masks yielding uniqueness → number of tables with that count |
| --- | --- |
| Grand total | 7 → 31, 8 → 150, 11 → 200, 18 → 75, 33 → 6 |
| Row sums | 16 → 121, 20 → 240, 25 → 45, 32 → 50, 40 → 6 |
| Row and column sums | 54 → 91, 57 → 120, 60 → 180, 64 → 71 |

Reverse the argument without enumerating alternative tables. For a single sum over d nonnegative counts, z of them zero, the hidden entries are forced if their residual is zero or only one positive entry is hidden with no other entry. These cases are disjoint. They give 2^z + d − z masks. Any positive residual with two or more hidden positions can be placed in either of two positions. With two separate row sums multiply the answers for the rows.

With both margins, a change must involve at least two columns with both cells hidden. One column loses in the first row and another in the second. Conversely a pair with positive counts on either opposite diagonal allows a unit transfer around the rectangle. Call such a pair eligible. If none of the three pairs is eligible, even revealing nothing identifies the table. Otherwise for p eligible pairs there are 3p + 1 ambiguous masks. For exactly two fully hidden columns choose their eligible pair and any of three patterns on the other column. Hiding all six cells adds one. These counts give the last row, including 54 for all ones. The 71 tables with no eligible pair admit a separate count. All six units can lie in one row (2 × 28) or one column (3 × 7), with the six single-cell tables counted twice.

I checked the criterion against each individual mask and the resulting counts against all three distributions. A zero in a component may make a pattern more informative than in the all-ones case. A different margin, a forbidden class, a signed adjustment, an incomplete partition or an altered disclosure rule requires a new argument. Uniqueness alone can neither establish actual reporting nor authorize publication. A deliberately concealed cell can be inferable even in a table whose full completion is ambiguous.

## 2. Monthly and total counts under the two selection orders

For each of the 78 national identifiers in IN-0069 317–466 use its three numeric counts and three origin codes. On each row count a number toward the report column only when its role is populated and marked as observed. The earlier totals of EVD-013 are across all frequencies. Reconstruct the monthly question in ENDO-016 separately.

| Series predicate applied to the three roles | Reported M | Reported Q | Reported Y | Reports | Calculated M | Calculated Q | Calculated Y |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Any number | 5,295 | 1,389 | 353 | 7,037 | 747 | 590 | 147 |
| Monthly number | 5,295 | 1,389 | 346 | 7,030 | 747 | 590 | 147 |
| All three sheets | 5,133 | 1,389 | 346 | 6,868 | 747 | 590 | 147 |
| All three populated | 5,115 | 1,386 | 346 | 6,847 | 747 | 588 | 147 |
| All three contain reports | 4,119 | 1,386 | 346 | 5,851 | 0 | 0 | 0 |

Check against the four sets of removed rows. Seven reports belong to one annual-only series. Two monthly-only measures account for 162. Three missing annual numbers remove one series with ten monthly and three quarterly reports and two with four monthly reports and one quarter calculated each. In the last step, among previously qualified keys, discard nine wholly calculated series and the twelve mixed ones with 83 monthly reports apiece. The same 996 is lost from both the total and the monthly report column. Reclassifying one origin, losing a sheet, or mixing origins within a role changes the problem. A reporting code does not establish independent measurement.

The two sections concern distinct data populations. The register comparison tests what an aggregate can disclose and the country comparison tests selection given origin labels. Neither authorizes adding a missing enterprise register series to the national selection.
