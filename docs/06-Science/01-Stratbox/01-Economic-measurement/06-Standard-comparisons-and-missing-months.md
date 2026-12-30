# Standard comparisons and missing months

**A quarterly share of 14% can be known exactly while the average monthly share remains in doubt.** Both answers use division. What matters is which numbers enter the division, which periods they represent and which evidence survived.

Consider an analyst checking a quarterly report against compact monthly tables. The figures below are invented and exact. Each amount is in millions of one currency, on one valuation basis for one unchanged population. We will first use the whole collection and then remove parts of it. These are tests of the economic meaning of a calculation.

## Contents

1. Recover four different quarterly figures from one set of readings.
2. Determine how much the lost monthly split can change a share.
3. Check what the previous observation actually represents.
4. Distinguish a rate, an index and the movement of a stock.
5. Establish whether another calculation answers the same request.

## 1. Four answers from the same three files

A lender reports new advances, the subset made through one channel, cumulative advances since 1 January and principal outstanding at each close. The channel is defined the same way throughout. The opening balance was 70.

| Month | Advances | Through the channel | Cumulative advances | Closing balance |
| --- | ---: | ---: | ---: | ---: |
| January | 2 | 1 | 2 | 71 |
| February | 8 | 4 | 10 | 75 |
| March | 90 | 9 | 100 | 85 |

- **Turnover** is 2 + 8 + 90 = 100. The March cumulative amount also gives 100 because the quarter starts at the reset. Adding the cumulative column gives 112. January would be counted three times and February twice.
- **Outstanding principal** at the quarter close is 85. The net increase is 15. Either figure can be established without the February balance.
- **Share of quarterly turnover** is (1 + 4 + 9) / (2 + 8 + 90) = 14%. Equivalently, weight the monthly shares by 2%, 8% and 90% of turnover.
- **Mean share in a month** gives each month one vote. It is (50% + 50% + 10%) / 3, about 36.67%. It answers a question about a uniformly chosen month. A uniformly chosen unit of lending belongs to March nine times out of ten.

Time aggregation requires disjoint contributions. One borrower can receive advances in all three months. The amounts can add even when monthly counts of distinct borrowers cannot.

## 2. What the quarter alone cannot recover

Suppose the first two files disappear. Independently issued quarter totals of 100 and 14 survive, as do the March readings. The definitions and common edition are confirmed. The first two months together must account for 10 of lending and 5 through the channel. The quarterly share is still identified.

Even restoring the two monthly lending totals, 2 and 8, leaves a choice. Let x be the amount through the channel in January. February must supply 5 − x. Inclusion and nonnegative amounts imply 0 ≤ x ≤ 2. Every value in this interval is feasible for divisible amounts.

| January part | February part | January share | February share | March share | Equally weighted mean |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 5 | 0% | 62.5% | 10% | 24.17% |
| 1 | 4 | 50% | 50% | 10% | 36.67% |
| 2 | 3 | 100% | 37.5% | 10% | 49.17% |

The exact mean in percent is `(50x + 12.5(5 − x) + 10) / 3`. One million moved from February to January raises it by 12.5 percentage points. The end rows attain the bounds. Those bounds use the **restored monthly totals**. If only the combined ten survives, even the weights are unresolved. For instance, a split of 5 and 5 forces a mean of (100% + 10%) / 3 for the three months, whatever the split of the five channel units between those two months.

Restore just the January channel observation as well and the February part follows by subtraction. That is a derived amount. It cannot certify what a missing file printed. A rounded total, a change in scope, restrictions on reconstructing suppressed values or independent restatements can invalidate this use. A genuine month of zero lending makes its own share undefined. Its weight in an otherwise positive quarter is zero. Omitting that month from an equally weighted mean changes the population of months.

## 3. The previous observation

Return to the first table and remove February alone. March's preceding *available* balance is January's 71. The increase of 14 spans two months. The March monthly change needs February's close. With that file restored the increase is 10. A lag measured by position would silently change its meaning between these two collections.

The period printed on an extract can name a whole month, its last day, the following reporting day or the date of the issue. A filename can carry a date common to the table. Establish its meaning before turning dates into an ordered series. Retain the original bounds when mapping a flow to a month. The interval from 1 January to 31 March and the month from 1 to 31 March share a closing day. A projection keeping only that day cannot distinguish 100 from 90 on economic grounds.

A February-to-February comparison of complete calendar months can be valid across a leap year even when their last day numbers differ. An anniversary of a single observation on 29 February needs a specific convention. Likewise a fiscal reset, an exceptional close or a 53rd week requires a mapping relevant to that measure.

## 4. Same digits, different units of change

Suppose an annual lending rate falls from 12% to 11.5%. Its change is −0.5 percentage points, or −50 basis points. Relative to the earlier rate it has fallen by 1/24, about 4.17%. A closing rate, a mean over applicable days and a mean weighted by newly issued amounts can all differ. The relevant exposure determines which average answers the question.

An index of 105 relative to the same month last year on a base of 100 already encodes 5% growth. A factor of 1.05 encodes the same change. Dividing two such annual comparisons compares their growth factors. Chaining successive monthly factors requires successive, compatible bases. A 2% quarterly rise repeated for four quarters would compound to 8.243216%. This hypothetical annual pace says nothing about the three missing quarters of an actual year.

For an ordinary relative increase with a positive base, a reported current zero gives −100%. A zero base leaves the percentage undefined. For a signed deficit changing from −10 to −5, the balance improves by 5 while the magnitude halves. Specify the quantity before calling either movement growth. A small positive denominator can make a percentage highly sensitive to rounding.

Finally, 100 in advances and a balance increase of 15 might suggest repayments of 85. Suppose the only other movement is revaluation. Repayments of 95 and a positive revaluation of 10 also give 70 + 100 − 95 + 10 = 85. The two closes and the turnover cannot identify repayments. Exchange-rate effects, write-offs and reclassifications need their own evidence. A published rate excluding revaluation may legitimately differ from division of two reported balances.

## 5. What the second analyst needs

| Question | Evidence for this example |
| --- | --- |
| What does the method calculate? | A share of a whole. Name numerator and denominator, their units and the positive-base condition. |
| Which economic profile applies? | A channel included in the whole, compatible valuation, calendar quarter and turnover weights. An equal-month profile answers a different question. |
| What did the reader request? | The first quarter, this population and issue, under the stated access and cutoff. A chart may show only March. |
| How was it calculated? | Sum the two eligible flow columns separately, or use qualified quarter totals. Establish completeness before accepting either route. Record what actually ran and the precision used. |
| What can be quoted? | The 14% share with its basis. A previously displayed monthly mean needs its own support. A revised issue can call for a new answer without changing an old quotation. |

A table reader that skips missing cells can produce a plausible percentage for the surviving month. An independent expectation of the quarter's membership exposes that substitution. A separate complete quarter total can answer the original question even after that route fails. Success of one calculation leaves the status of the other visible.

## Related reading

- [Quarterly flows from cumulative amounts](01-Quarterly-flows-from-cumulative-amounts.md)
- [Changes in weighted rates](../03-Comparability-and-geography/04-Changes-in-weighted-rates.md)
- [Compact records and table identity](../07-Data-roles-and-transformations/07-Compact-records-and-table-identity.md)
- [Seasonal adjustment and endpoint revisions](../09-Time-series-analysis/01-Seasonal-adjustment-and-endpoint-revisions.md)
