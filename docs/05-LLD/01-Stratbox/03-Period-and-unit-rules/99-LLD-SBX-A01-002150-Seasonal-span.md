# LLD-SBX-A01-002150 · Complete cycles and the effective span

**Count the uninterrupted observations that end at the required close.** This proposed [history screen](../../../02-What/01-Stratbox/01-Statistical-objects/39-History-for-a-seasonal-estimate.md#3-how-much-history-counts) determines [which initial review route is available](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/25-Qualifying-history-for-seasonal-adjustment.md). Passing the screen leaves the seasonal interpretation and estimator evidence for separate decisions.

[Direct dependencies](100-Seasonal-span-dependencies.md#lld-sbx-a01-002150) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000130#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m01) · [R02](#lld-sbx-a01-002150r02). Determines complete observed cycles and the initial review route.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002150r01). Verifies continuity of economic scope across the effective span.

## Contents

1. Establish continuity through the required end.
2. Count actual cycles.
3. Apply the review requirements.
4. Return the decision for each member.

## 1. Recover the comparable span

### LLD-SBX-A01-002150#I01

**FIXED.** The seasonal analysis owner measures usable history in distinct successive periods of the eligible flow. The observed end and requested scope stay fixed during screening. A shorter fit changes the proposed estimation span.

### LLD-SBX-A01-002150#R01

For each [expected calendar](97-LLD-SBX-A01-002140-Seasonal-roster.md#lld-sbx-a01-002140r03) mark all positions within the declared estimation limits by actual availability, status, exclusions and comparability. Record each boundary at which continuity is unsupported under the [measurement decision](105-LLD-SBX-A01-002180-Seasonal-break.md#lld-sbx-a01-002180r02). From the required last position move backwards while the current position is eligible and any traversed boundary is supported. Stop at the first missing, excluded or incompatible position, unbridged boundary or the requested start. With an unusable last position the eligible ending length is zero.

This is the longest admissible uninterrupted suffix. Any longer suffix would have to contain the same failed position or boundary. Keep the specific earlier losses and their impact on the requested use. An open gap prevents the complete-history route on its original span. Only a separate approved scope can use the shorter suffix as its estimation span. A documented comparable bridge can instead restore continuity within its stated extent.

## 2. Establish complete cycles

### LLD-SBX-A01-002150#R02

Let n be the number of consecutive supported calendar periods and p the number per cycle, 12 for monthly and 4 for quarterly. Divide n by p for the integer quotient c and remainder h. Count c complete cycles starting in any season. Each seasonal position occurs c or c + 1 times. Exactly h positions have the additional occurrence. Preserve which ones, including the endpoint season. Auxiliary predictions, duplicated terms and rolling intervals add no observed cycle.

| Initial route | Complete cycles | Monthly positions | Quarterly positions |
| --- | ---: | ---: | ---: |
| Decline under this profile | Below 3 | 0–35 | 0–11 |
| Require short-history review | 3 through 6 | 36–83 | 12–27 |
| Ordinary review | 7 or more | At least 84 | At least 28 |

These are proposed screening conditions for these regular flows. A stricter applicable minimum still governs. An adjusted estimate with a gap under a different profile needs its own support rule.

## 3. Establish what still needs review

### LLD-SBX-A01-002150#R03

For each required method check its own frequency, minimum length, applicable restrictions, candidate terms, losses from transformations and effective support remaining after estimation. Record how many distinct seasonal repetitions and event contrasts remain. A short-history review must address unusual observations, repetition, calendar variation, complexity, estimation loss and endpoint sensitivity. A stronger condition can preclude a specific fit while another candidate remains open.

The screen establishes neither material seasonality nor adequate diagnostics. Preserve the difference between inadequate history, insufficient evidence of an effect after review, unavailable estimation capability and a stopped decision. A longer history with a change of measurement may provide less useful support than the shorter comparable one.

### LLD-SBX-A01-002150#R04

**BOUNDED_OPEN.** Use the supported original interval or an explicitly qualified narrower one. Return per series the intended and actual extent, series basis, exclusions, reason for each stopping boundary, distinct count, cycles, extra positions, applicable minimum, route, remaining statistical checks and any supported unadjusted answer. Reassess after a changed break, endpoint, inclusion decision or method restriction.

A single backward scan over n expected positions suffices after classification. Bound histories, bridge evidence, alternatives and contact with any separate evaluator. An interrupted scan can establish a lower limit on witnessed consecutive positions but cannot certify the longest span unless a decisive boundary was reached.

## 4. Test boundary crossings

### LLD-SBX-A01-002150#V01

At 82 months there are six complete cycles and ten further months. No month appears more than seven times. At 27 quarters there are six complete cycles and three further quarters. Both require short-history review. Adding two months to the first or one quarter to the second reaches ordinary review.

### LLD-SBX-A01-002150#V02

After a break before month 63 of 96, only 34 months remain. Decline even the shorter initial route. Moving the first comparable month to 61 gives 36 and a possible short review on a separately accepted span. Removing the required last month cannot be repaired by an earlier start.
