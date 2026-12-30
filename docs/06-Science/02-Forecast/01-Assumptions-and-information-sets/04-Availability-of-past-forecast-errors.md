# Availability of past forecast errors

**A calculation can use only earlier periods and still look into the future.** An error from the previous period becomes usable when the forecast and an eligible outturn can be compared. The period label alone cannot establish that time. A suspiciously good score is an unreliable way to find the mistake.

Consider a forecaster choosing between two methods before each of eight successive forecasts. All predictions and final outturns survive. The only difference between the two reconstructions below is when the forecaster learns the earlier errors. This is a timing experiment with constructed outcomes, independent of the way the forecasts are stored.

## Contents

1. Establish which information was available at each decision.
2. Reconstruct the choices under two feedback delays.
3. Show why the error distribution can hide premature use.
4. Reassess a historical comparison after a correction or a late review.

## 1. Three questions about Monday

A release appears on Friday and a reader obtains it on Sunday. The first checked table prepared from it is ready on Tuesday. The forecast was due on Monday.

| Question | Evidence needed |
| --- | --- |
| Could a calculation have been made from information available on Monday? | Eligible source material, the definitions then available, a feasible permitted interpretation and the inputs it needs. A later reconstruction can test the arithmetic. |
| Could this reader have opened the checked table on Monday? | A qualified copy and effective access by Monday. The Tuesday table cannot establish its own earlier existence. |
| Did the forecaster use the result? | Evidence connecting the particular selection, method and decision to the issued forecast. Possession alone leaves other choices possible. |

Suppose the Tuesday calculation uses a mapping first invented on Tuesday. It can still answer a retrospective question about the Friday figures. It cannot show that the same mapped information was available on Monday. Conversely, a forecaster with a valid direct reading on Sunday could have used the number without ever opening the Tuesday table.

Check the same questions for model choice. A forecast may use only valid inputs while the choice of method uses an error that could not yet be measured.

## 2. A two-origin delay

Number the decision times, called origins, from 1 to 8. At each origin A predicts 100 units and B predicts 110 for that case. The exact outturn is one of those values. Write A or B for the method that was exact. At the start of origin t the latest eligible outturn is the one for t − 2. Earlier outturns remain eligible. All forecasts are issued, no outturn is revised and all eight are known by final scoring.

Choose the method that was exact on the most recent eligible case. Choose A until one exists. Compare a premature reconstruction that uses the immediately preceding case. If the first outturn is B, the premature reconstruction chooses B at origin 2 even though that result becomes available only at origin 3.

To reproduce the table, put AA before the outturn string for the eligible choices, or A for the premature choices. Keep the first eight letters. Count mismatches with the outturns in the same positions.

| Exact method for each case | Eligible choices | Mistakes | Premature choices | Mistakes |
| --- | --- | ---: | --- | ---: |
| AABBAABB | AAAABBAA | 6 | AAABBAAB | 3 |
| ABABABAB | AAABABAB | 1 | AABABABA | 7 |
| AAAAAAAA | AAAAAAAA | 0 | AAAAAAAA | 0 |
| BBAABBAA | AABBAABB | 8 | ABBAABBA | 4 |

Each mismatch costs ten units of absolute error. In the first row the mean absolute error falls from 7.5 to 3.75. In the second it rises from 1.25 to 8.75. In the third even the choices are identical. The eligibility test has the same answer in all three cases.

## 3. Identical error counts across different information sets

List the 256 binary outturn strings of length eight. Apply both rules to each string. The premature rule makes fewer mistakes in 113 histories, more in 89 and the same number in 54. Repeating the comparison with a correct delay of three origins instead of two gives 95, 103 and 58. These counts describe the constructed possibilities without assigning probabilities.

There is a second check that needs no assumption about the delay beyond the rule using only earlier letters. For any proposed sequence of hits and misses, reconstruct the outturns from left to right. At each step the earlier letters already determine the choice. A hit forces the same letter and a miss forces the other. Thus each hit-and-miss string corresponds to exactly one outturn history for either rule.

| Mistakes | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Histories for either rule | 1 | 8 | 28 | 56 | 70 | 56 | 28 | 8 | 1 |

The entries are C(8,k), the choices of k mistake positions. The two distributions agree exactly while individual histories can differ sharply. An audit that compares only these totals cannot establish the date of the evidence used.

## 4. A correction at a later origin

Suppose an eligible first outturn of 100 for case 1 was used at origin 3. A correction to 110 becomes available at origin 4. With the original delay, a replay at origin 3 still chooses A. A recalculation using the correction there would choose B and should be identified as a restatement. At origin 4 the most recent eligible case is already case 2. This rule therefore need not change its choice at 4. A rule using the mean error over every eligible case would have to revisit that mean.

With irregular arrivals, reconstruct the eligible cases at each origin from the actual publication, receipt, qualification and access conditions. Define whether an event exactly on the boundary counts and which revision is eligible. A missing comparison cannot establish a zero error. A late opinion on a previous forecast belongs to its own revision and decision time. Its arrival alone supplies neither an earlier outturn nor evidence of its use.

A small dated record of the issued forecasts, eligible feedback, chosen method and decision can suffice for this exercise. An integrated statistical database is optional. If the record omits the first eligible time, retain the possible choices and say which historical claim is undecidable.

## Related reading

[Forecast claims and revisions](01-Forecast-claims-and-revisions.md) separates replay from restatement. [Rankings with missing forecasts](03-Rankings-with-missing-forecasts.md) changes the set of submissions instead of the delay.
