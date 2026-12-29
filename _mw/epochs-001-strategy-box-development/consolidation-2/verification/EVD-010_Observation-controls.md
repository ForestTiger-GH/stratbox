# Controls for a result that still looks the same

Work 10 evidence for SYN-041. Use the same cutoff, versions and limitations. The first count uses a public test excerpt only. The other models are synthetic constructions. All counts concern finite mathematical sets without empirical frequency claims. No product, publisher or service was exercised.

## 1. Three ways to name a rate

At S read `tests/fixtures/rosstat/reviewed_editions/regional-industrial-2026-06.json`, blob `e8d7c596c8b1f1d59b7fe7d53ee7d8abc4febbb0`. Use the three sheets in order. Check headings as in SYN-038 §2. Keep the cells in rows 5, 6, 7 and 94 and columns 2–13 and 122–127 inclusive. Record the numeric strings and give the month the column index minus 1 or 121 respectively. Under these fixed headings the sheet distinguishes same month a year earlier, cumulative to the same month a year earlier and immediately preceding month. The second basis alone starts in January throughout.

Grouping the 216 cells by row and column gives 72 triples. Add the month of the start to get eight triples, 64 pairs and 64 singles. Add the comparison basis to get 216 singles. The first grouping has thirteen groups with a repeated string and the second nine. At L6 the strings are 99.2, 93.1 and 99.2. At C5 they are 102, 100.5 and 100.1. Year, column meaning and the four local row identities are fixed in the check. This says nothing about identifying entities in other files. The expected 288 positions in the separate full-year assertion include 72 positions outside these supplied cells.

An additive example separates the information in two ratios from the information in three. Let the previous February level be 100, current February 120, and let the January through February index equal 110 on a base of 100. At prior January 100 the new January is 100. At prior January 200 it is 210. The two January indices are 100 and 105. The two current February to January indices are 120 and 400/7. In general with ratios a = current February divided by prior February, c = current sum divided by prior sum and d = current February divided by current January, the ratio of previous January to previous February is a(1 + 1/d)/c − 1. Substitute to check. This needs positive levels, exact ratios, matching membership and additive sums. Scale is still free. No external index is presumed additive.

For a second denominator check hold the previous pair at (100, 100) and February at 120. Current January 99.9 or 100.1 gives respectively 109.95 or 110.05 for the two-month index and approximately 120.12 or 119.88 for the month-on-month index. All three printed indices (120, 110, 120) match under unit rounding, while one January falls and the other rises.

## 2. A control on the complement

Take a stock B, its subcategory A, and the respective overdue amounts b and a. Count integers 0 ≤ B ≤ n, 0 ≤ A ≤ B, 0 ≤ b ≤ B and 0 ≤ a ≤ min(A, b). Even then b − a can exceed B − A. An additional component common to both totals, with the same stock and overdue amount, does not repair the inequality.

| n | Passing the complement | Failing it | All locally eligible |
| --- | --- | --- | --- |
| 1 | 5 | 1 | 6 |
| 2 | 15 | 5 | 20 |
| 3 | 35 | 15 | 50 |
| 4 | 70 | 35 | 105 |
| 5 | 126 | 70 | 196 |
| 10 | 1,001 | 715 | 1,716 |

Recount by summing the predicate over the four ranges. Independently, for a pass use the four nonnegative parts a, A − a, b − a, B − A − b + a. They sum to B. Recover B from the sum and A and b by adding the first part to the second and third respectively. The number of quadruples with sum at most n is (n + 4) choose 4, using slack up to n. For a failure take a, b − a − 1 − (B − A), B − A and B − b instead. These sum to B − 1 and are nonnegative exactly under the local and failure conditions. Recover B by adding one to the sum, then A and b by subtracting the third and fourth parts from B. Every such quadruple is allowed, giving (n + 3) choose 4. In a failed case the local bounds on a imply no valid joint table of overdue and current amounts. In particular this is a failure of a proposed interpretation even before any broader total is tested.

## 3. What stayed at yesterday's date?

A repeated observation has three ordered occasions. Each can result in N for no attempt, F for a failed attempt without an observation, O for a successful view of the old edition, C for a successful view of its same-day correction or A for a later day. Start with O. Retain the highest rank O < C < A ever observed. A subsequent lower-ranked observation counts as a successful view without replacing the retained edition. Assume a fixed authority for the order. The stability of that assumption is material.

| Retained after three occasions | Zero successes | One | Two | Three | Total |
| --- | --- | --- | --- | --- | --- |
| O | 8 | 12 | 6 | 1 | 27 |
| C | 0 | 12 | 18 | 7 | 37 |
| A | 0 | 12 | 30 | 19 | 61 |

Enumerate all 125 strings. For k successful views choose k positions and fill the other three minus k positions with N or F. Multiply by 1 for O, (2^k − 1) for C, or the difference of the kth powers of 3 and 2 for A. At k = 0 the two differences are zero. The end date alone merges 64 histories, 37 of them with the correction. Eight have no successful view, including one with no attempts at all. The other seven contain a failure. No count establishes whether a specific real service owed or performed any check.

## 4. A retained switch and a duty

Hold fixed an earlier notice that a person enabled a preference and a panel showing yesterday's accepted date. Across restart allow the preference to be restored or reset, independently of a separately governed obligation already due. Take one such occasion with no out-of-band attempt. Let e indicate the present preference, h acceptance of that obligation by a host, t an attempt for it and s a successful view. Impose s ≤ t ≤ h and allow a successful view to return O. For either e, the only triples (h,t,s) are 000, 100, 110 and 111. Eight possible histories give two panels if only e is visible in addition to the fixed facts. Even with e and h visible there are three histories for each enabled or disabled panel with h true. The same panel can be compatible with a current identical observation or a failure.

Stronger premises change the question. A confirmed operation coupling the preference to acceptance for a named occasion, with no later change, could fix h. A record of a view with its time and outcome fixes more. A new accepted obligation can survive a disconnected client even with the switch reset. If authorization ends on disconnect, that last alternative needs another ground. This exercise cannot prove a particular implementation supports the construction.
