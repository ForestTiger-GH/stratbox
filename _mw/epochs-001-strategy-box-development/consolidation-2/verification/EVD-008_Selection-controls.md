# Four comparisons that depend on the selected object

Analytical producer checks for SYN-030. The observations concern constructed populations. Numbers of cases are neither probabilities nor performance measurements. No application, test suite, workflow, notebook, solver or integration was run.

## 1. Calendar inversion

Take the tenth of each month on the Gregorian calendar. Add 28 days and replace the day by one. The resulting date is the first of the next month because day 38 is beyond every possible month length and no more than ten days into its successor. Subtracting one day from the result and replacing its day by ten recovers the original. This argument assumes an eligible regular issue. It cannot certify existence or select a revision.

Enumerate January 2000 through December 2399. At each step compare the calculated closing label, one day before the boundary, with the last day from the calendar's month length. Verify the inverse on the exact returned boundary. All 4,800 positions matched. The observed differences from the tenth to the boundary were 19 days in 303 cases, 20 in 97, 21 in 1,600 and 22 in 2,800. Independently there are 97 leap years in these 400 years and seven 31-day and four 30-day months per year. No constant shift implements the mapping. The calendar population is deliberately wider than the dated source.

For the narrower October 2016 through December 2026 boundaries there are 3 + 10 × 12 = 123 monthly positions. February 2021 through December 2026 contains 11 + 5 × 12 = 71. A first-of-August exceptional issue, the following regular September tenth and a December 2026 tenth illustrate three distinct cases of pairing in SYN-025. A published statement about file counts remains dependent on the original inspection.

## 2. Two group sizes

For each population size N from zero through eight, assign every labeled member one of four states, neither, only A, only B or both. Group the resulting 87,381 assignments by N and the two counts a and b. For each of 285 distinct triples, the observed intersections took every integer from max(0, a + b − N) through min(a, b) and no other values. Exactly 145 triples gave one answer. A share still requires a positive denominator.

Independently, choose a members and then k of them to also belong to B. The remaining b − k members of B have to fit in the N − a positions outside A. Every legal choice gives the required counts and the inequalities above are sufficient. Each multiplicity matched C(N, a) × C(a, k) × C(N − a, b − k). An interval collapses precisely when one size is zero or N. This gives one triple at N = 0 and 4N boundary pairs at each positive N.

Fix A with 14 members in a population of 20 and choose nine for B. For k from 3 to 9, the counts of possible B sets are 364, 6,006, 30,030, 60,060, 51,480, 18,018 and 2,002. Together these give C(20, 9) = 167,960. The bounds give a share of A among B between one third and one. They do not grade the plausibility of any arrangement.

At N = 22,134, a = 243 and b = 13,169 there are 244 possible intersections, including zero and all 243. For these margins 243 / 22,134 is about 1.098% and 243 / 13,169 about 1.845%. The first fraction can measure membership of A in the stipulated population. The second is only the upper bound on the share of A among B under the stated assumptions. The two real dates reported in SYN-025 do not justify assuming a common population.

## 3. Four comparisons of one request

Let L distinguish two equally populated source locations, C whether to supply a separate catalog, X the presence of one additional recognized but unrequested item at initial inspection, and R whether to include a report in a package. Use both choices of each Boolean. Hold selected data, requested family, intended edits and every other term constant. This is a reduced model suggested by SYN-024 §3, not an assertion of the exact on-disk equality of any particular execution.

| Question | Compare on the sixteen states | Matching unordered pairs of different states |
| --- | --- | --- |
| Q. Same logical options with the local path abstracted | C, R | 24 |
| B. Same review basis for the scoped edits and package choice | L, R | 24 |
| P. Same maintenance plan with its initial inventory | L, X | 24 |
| Z. Same package contents for this model | Empty report choice when R is off, otherwise the report names L and counts X | 32 |

Enumerate all 120 unordered pairs and compare each row separately. Q and B agree together in eight pairs, Q and P in zero, Q and Z in twelve, B and P in eight, B and Z in sixteen, P and Z in eight. All four differ in 56. Q and B together still omit X. Four of those eight matches have the same Z because neither package contains a report. A check of all three of Q, B and Z can therefore miss a different P.

Independent calculation gives four classes of size four for Q, B and P individually. Each has 4 × C(4, 2) matches. For Z the report-free class has size eight. The four remaining classes have size two, giving 28 + 4. For simultaneous Q and Z, R off leaves four states at each C, R on leaves no free dimension. For B and Z, R off gives the same twelve pairs by L, R on adds the four matches varying C. For P and Z, R must agree and only C is free. To differ on all four, the two states either have different R and different (L, X), giving 64 − 16 = 48 pairs, or both carry reports and differ on L and C with X free, giving eight more. Deleting the inventory dependence, changing report fields or comparing a different obligation changes these counts.

## 4. Two edits to a saved form

Start with two zeros. A and B each read both fields once and later replace the entire pair with their read result and their own field changed to one. Each replacement is indivisible. Preserve read before write per actor and serialize events. Enumerating six possible orders gives two final (1, 1), two (1, 0) and two (0, 1). The two serial histories avoid loss. In four histories both actors read before either writes. Each possible last writer then wins twice.

A check of the read version at the same instant as each write rejects one stale replacement in those four histories. Independently updating just the edited fields retains both in all six under an assumption of independent fields. Under a rule allowing at most one enabled option, (1, 1) is invalid. The same merging result now violates the joint rule. A single-writer client can also lose a distinction when a last seen value and an express startup preference have the same storage position. That requires no race at all.
