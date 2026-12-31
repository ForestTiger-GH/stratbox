# Quarterly flows from cumulative amounts

A March cumulative total of 100 and a June total of 260 give a second-quarter flow of 160 **if the June total includes the same first quarter on the same basis**. A June column in a quarterly table can legitimately contain 260. One figure answers “how much since January?” and the other answers “how much in April through June?”

This is a conditional accounting argument for additive quantities. The examples use invented values and a calendar year. They also show what remains knowable when coverage, dates, precision or source editions change.

## Contents

1. Identify the interval and the quantity before selecting a formula.
2. Isolate the effect of a restatement of the earlier period.
3. Decide whether two closes or a full monthly series are needed.
4. Calculate the uncertainty introduced by rounded observations.
5. Trace a correction to every affected interval.

## 1. The column date alone cannot identify the measure

Let C(t) be the total accrued from a known reset through the close of day t. Let F(a,b) cover all days from a through b, inclusive. For one stable measurement basis and disjoint, exhaustive intervals, additivity gives

```text
C(30 June) = C(31 March) + F(1 April, 30 June)
```

The left operand covers the full half year. The comparator ends on the day before the requested interval. A September-to-November difference covers October and November. It does not isolate November. For the first period following a confirmed reset the opening cumulative amount is zero by definition. An absent observation in the middle of the year has no such interpretation.

| Code | Source meaning | What the end of June can establish |
| --- | --- | --- |
| MEAS-01 | A flow reported specifically for April through June | A direct observation of the requested period, subject to its own coverage and precision. |
| MEAS-02 | An additive amount accumulated since 1 January | A half-year total. An eligible March comparator can isolate Q2. Summing March and June counts the first quarter twice. |
| MEAS-03 | An outstanding balance at the close | A stock. Its change can combine new business, repayment, valuation and reclassification. Gross new business cannot be recovered from the two balances alone. |
| MEAS-04 | A cumulative average, rate or index | The published statistic for its stated base. A quarter-only rate generally needs the contributing amounts or weights and the method. Subtracting averages has no general flow interpretation. |

A close labelled 30 June can still omit 30 June. If the true last covered day is the 29th, the difference leaves the final day's contribution unidentified. Converting a month label to a calendar end cannot supply evidence about that day. An explicitly incomplete period can still support a shorter interval if its actual boundaries are known. Compare that result only with an interval of compatible scope.

A year starting in April has a different reset. A lifetime cumulative series may never reset. A count of distinct participants since January is generally nonadditive across months because the same participant can recur. Its increase counts new entrants to that cumulative set under a stable definition. It does not count all participants active during the quarter.

## 2. A change to the earlier period enters the difference

Write A for the first-quarter amount originally reported, A′ for the first quarter on the basis of the half-year issue, and B for that issue's April–June flow. The observed half year is A′ + B. Then

```text
half year − A = B + (A′ − A)
```

A reader who attributes the whole change to April–June implicitly sets the adjustment A′ − A to zero. This assumption can fail even with identical currency and dates.

| Case | Earlier reported A | First quarter A′ inside the later total | Half year | Isolated B |
| --- | ---: | ---: | ---: | ---: |
| A | 100 | 100 | 260 | 160 |
| B | 100 | 130 | 260 | 130 |
| C | 100 | unknown | 260 | undetermined |

Both A and B fit the same two visible amounts. A footnote adding small firms to the later publication could explain the difference. A supported restatement of the first quarter, an independently reported Q2 or a measured adjustment can resolve it. A common name, a matched territory or a scale conversion alone cannot. A territorial total including a subordinate area also cannot be added to that area again.

There are two legitimate questions here. The change between two published totals is 160 even in case B. The flow for the quarter under the later definition is 130. Report which was calculated. If the adjustment can only be bounded between 20 and 30, the period flow lies between 130 and 140 before accounting for rounding. A bound on adjustments requires independent support.

## 3. Evidence for the total and for the path

Suppose these observations refer to one population, currency, classification, accounting convention and revision basis. The amounts are in millions.

| Close | Cumulative | Monthly increment |
| --- | ---: | ---: |
| 31 March | 100 | Outside the requested quarter |
| 30 April | 140 | 40 |
| 31 May | 200 | 60 |
| 30 June | 260 | 60 |

The three increments sum to 160 because the two intermediate amounts appear once with each sign. If May is absent, April is still 40. The combined May–June amount is 120, but 60 plus 60 and 50 plus 70 are equally consistent. The direct quarter remains 160 under the original assumptions. An assertion that all three monthly results were checked has lost its basis.

An observed May total of 140 instead means a zero May increment and a June increment of 120. An observed decline requires the quantity's sign convention. A signed fiscal balance can fall. A decline in an amount defined as gross nonnegative issuance calls for checking revisions, adjustments and source meaning before use.

### 3.1 Equal counts can describe different evidence

Assume one possible closing amount per month, a known January reset, and no uncertainty except the presence of each amount. There are 2¹² = 4,096 presence patterns. Fixing k required positions leaves 2^(12 − k) patterns.

| Claim | Required closes | Patterns |
| --- | --- | ---: |
| Annual cumulative amount | December | 2,048 |
| All four quarter increments by endpoints | March, June, September, December | 256 |
| Q2 by endpoints | March and June | 1,024 |
| All three monthly increments of Q2 | March, April, May, June | 256 |
| Both the four quarter increments and the Q2 monthly path | March, April, May, June, September, December | 64 |

A series with only the four quarter closes supports the first 256-pattern claim and cannot explain May. A series with only March through June supports the other 256-pattern claim and cannot establish Q4. The table counts possible inputs. Probabilities would require a model of which observations are absent. One arithmetic recheck using the same source interpretation cannot expose a mistake shared by both calculations.

## 4. Precision belongs to both operands

Convert 0.26 million and 100 thousand to one unit before subtracting. The nominal result is 260 − 100 = 160 thousand. If the amounts were rounded to the nearest 0.01 million and 1 thousand respectively, the uncertainties are at most 5 and 0.5 thousand. The conservative range for their difference is 154.5 to 165.5 thousand. The tie convention determines which endpoints can actually occur. Shared rounding constraints may narrow this range. Truncation or undocumented precision requires different evidence.

A directly reported quarter of 15,347.8 and monthly amounts summing to 15,347.9 have a signed discrepancy of −0.1 in the same unit, calculated as reported less derived. For three independently rounded monthly displays and one rounded quarterly display, each to the nearest 0.1, the largest absolute discrepancy from rounding alone is bounded by 0.2. The example is compatible with rounding. It cannot establish that rounding caused it. Different vintages or scope can also explain the residual. Keep both observations.

## 5. A correction can disappear in a longer total

With March 100, June 260 and September 400, Q2 is 160 and Q3 is 140. Revise June alone to 270 on a compatible basis. Q2 becomes 170 and Q3 becomes 130. Their sum remains 300. A check of the nine-month amount misses both changes.

Revise March alone to 105 with June still 260 and Q2 falls to 155. A lookup keyed only by June misses that change. If March becomes 110 and June 270, the original 160 returns with different evidence. A new interpretation of a note can require reconsideration even when all numbers remain unchanged.

To explain an earlier edition, retain the two selected occurrences, actual covered dates, evidence of comparability and conversion rule. To explain a monthly breakdown, retain the interior positions too. A correction calls for a new comparison with the earlier result still identifiable.

If an interrupted calculation has left cumulative totals and monthly amounts in the same row, [check which intervals can still be recovered](../05-Reproducibility-and-cost/09-Recovery-after-a-partial-conversion.md#3-one-interval-without-the-whole-year) before taking another difference.

## Related reading

[Identify the issue available at the time](../02-Publication-and-vintage-evidence/01-Information-available-at-a-cutoff.md) · [Check a delivered figure](../06-Release-and-receipt-evidence/01-Verifying-a-delivered-edition.md)
