# Comparison periods and index weights

Two November indices for the same territory both read 99.2. One compares November with October, the other with November a year earlier. **The two values answer different questions even when every digit agrees.** A series of changes needs the period measured and the period against which it is measured. A comparison of cumulative levels can require the weights of the individual periods as well.

The first example concerns a fixed set of table cells. The arithmetic that follows assumes exact ratios of positive additive levels until rounding is introduced explicitly. Applying it to a particular index requires separate evidence about its construction.

## Contents

1. Recover the comparison from the heading.
2. Count the observations lost under three candidate keys.
3. Derive the weights in a two-month comparison.
4. Test when a third index recovers the missing information.
5. Check what survives publication rounding.

## 1. Which change was measured?

An index of 100 means equality on the stated comparison basis. A value of 99.2 on that scale represents a decline of 0.8 percent relative to the chosen base. It does not by itself identify the base. Consider three sheets of industrial indices. The issue is dated June 2026 and contains historical periods. These are selected readings for one February and one November.

| Period and row | Same month a year earlier | January through this month against the same span a year earlier | Previous month |
| --- | --- | --- | --- |
| February 2016, first row | 102 | 100.5 | 100.1 |
| November 2016, second row | 99.2 | 93.1 | 99.2 |

The first February number compares February 2016 with February 2015. The second refers to January and February in each year. The third compares February 2016 with January 2016. The 1.5 percentage point difference between the first two rates cannot be assigned to January as its growth rate. At the second row, losing the November headings could make a year-on-year decline appear to confirm a monthly decline when only one comparison was actually retained.

In January the first two spans coincide on the calendar. Treating their values as interchangeable additionally assumes a common series, base, adjustment, weights, revision and method. Even then a reader verifying the completeness of both sheets needs evidence of **both occurrences**. An identical value copied from the first would satisfy a numerical check and leave the second occurrence unverified.

## 2. A count of collisions

Hold the indicator, issue and row identities fixed. Take four territory rows, twelve monthly columns of one year and the first six of another. Each of the three sheets supplies all 72 of these positions. This gives 216 numeric occurrences. A key groups together the occurrences a reader would treat as one observation.

| Key within this example | Groups of three | Groups of two | Singletons | Unique keys | Lost if one value survives per key |
| --- | --- | --- | --- | --- | --- |
| Territory and ending month including year | 72 | 0 | 0 | 72 | 144 |
| Also the starting month | 8 | 64 | 64 | 136 | 80 |
| Also the comparison basis | 0 | 0 | 216 | 216 | 0 |

The four rows cover January through December 2016 and January through June 2026. Outside January the cumulative cell separates from the other two when the start is added. In each of eight January groups all three spans still start together. Renumbering the sheets can preserve every count while interchanging two meanings. Recovering a basis requires the headings or an equally reliable account of them.

For a separate check, count groups with at least one pair of identical numeric strings. Here is the full list of equalities within the 72 triples. The four rows are numbered locally in the same order as in the excerpt.

| Equal comparisons | Positions |
| --- | --- |
| Year-on-year and cumulative | January in both years on all four rows, May 2016 on row one and October 2016 on row two |
| Cumulative and previous month | July and November 2016 on row one |
| Year-on-year and previous month | November 2016 on row two |

There are thirteen such groups. Adding the start leaves nine, the eight January groups and the last November pair. Thus checking for differing values alone misses a loss of meaning. A second check concerns the denominator. Selecting two **full** years for the four rows and three sheets would define 288 positions. The extra 72 positions are July through December of the second year. This selection establishes no omission in the June issue.

## 3. What determines a two-month index?

Consider a different quantity, such as a count of pieces with the same definition in each period. Assume strictly positive levels, disjoint months, additive counts and common coverage. Write the prior January and February levels as P and Q, the current ones as J and F. Use ratios before scaling by 100. Let j = J/P, a = F/Q and c = (J + F)/(P + Q). Then

**c = wj + (1 − w)a, where w = P/(P + Q).**

Substituting J = Pj and F = Qa proves the identity. Subtracting a from c gives w times the difference between the two monthly relatives. Recovering j from that difference requires w unless the two relatives coincide. With both base months positive, c = a implies j = a.

Hold Q at 100, F at 120 and the cumulative index at 110. Both histories below fit.

| P | J | Prior January weight | January index | February against current January |
| --- | --- | --- | --- | --- |
| 100 | 100 | 1/2 | 100 | 120 |
| 200 | 210 | 2/3 | 105 | 400/7 |

The weight concerns the earlier months. Weighting by the current levels would change the equation. For a quantity already expressed as an index, even the assumption that the levels underlying the two months can be added needs evidence.

## 4. Can a third comparison recover the weight?

Suppose d = F/J is available on exactly the same basis. Taking Q as one unit gives F = a and J = a/d in those units. Solve for the missing base month.

**P/Q = a(1 + 1/d)/c − 1.**

For positive a, c and d the right side must be positive. If it is zero or negative, no strictly positive pair of base levels satisfies these exact equations. Otherwise call the result x. The weight is x/(1 + x) and the January relative is (a/d)/x. Multiplying all four levels by the same positive constant leaves the three ratios unchanged. The relative scale is identified while the level in pieces remains open.

For the two rows above, d is 1.2 or 4/7. Substitution gives x equal to one or two respectively. This recovery fails if, for example, the monthly series is seasonally adjusted and the other comparisons use unrevised raw levels with different ratios. A chain of changes over changing baskets also needs a rule connecting the baskets.

## 5. Even the sign can be lost

Let P = Q = 100 and F = 120. Publish indices to the nearest whole unit. Compare two values of J.

| J | February year-on-year | Cumulative | February against January | Published triple |
| --- | --- | --- | --- | --- |
| 99.9 | 120 | 109.95 | 12000/99.9 ≈ 120.12 | 120, 110, 120 |
| 100.1 | 120 | 110.05 | 12000/100.1 ≈ 119.88 | 120, 110, 120 |

January falls in the first case and rises in the second. Treating the printed triple as exact would give a flat January. Any justified assertion of direction must hold across the possible pre-rounding triples consistent with the measurement rules. Here two witnesses already disprove a unique direction.

## Related articles

- [Quarterly flows from cumulative amounts](01-Quarterly-flows-from-cumulative-amounts.md) explains when subtraction recovers an amount.
- [Identification from rounded values](../04-Inference-and-reconstruction/01-Identification-from-rounded-values.md) develops the use of intervals in place of exact printed values.
