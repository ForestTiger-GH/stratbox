# Lead, lag and release time

January's X is published on 20 March. February's Y appeared on 5 March. **X comes first in economic time and arrives too late to predict that release of Y.**

**Target definition XF-1.** Proposed timing evidence for contemporaneous and shifted comparisons. A lead in the observation labels, a lead in availability and useful advance information are distinct claims.

## Contents

1. What does the sign of a lag mean?
2. Which values were available?
3. Does the preferred lag survive challenge?
4. What may be called a lead?

## 1. What does the sign of a lag mean?

**XF-01 · Convention.** For target Y at period t and candidate X, define lag k by pairing X at t − k with Y at t. Positive k places X earlier. Zero gives the same period. Negative k uses a later period of X. State the time unit and the actual [intervals on both sides](../04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md). Keep the sign of the coefficient separate from the sign of k.

**XF-02 · Reversal.** Swapping X and Y requires reversing k to describe the same pairs. With identical support a symmetric coefficient is unchanged. Reapplying positive k after the swap asks a new question. A January-to-February association does not measure February X against January Y.

## 2. Which values were available?

**XF-03 · Two clocks.** Identify publication, actual access, revision, computational availability and the decision instant for each observation and its inputs. Before 5 March, January X in the example cannot support the claim. On 21 March the two numbers can support a retrospective comparison if otherwise eligible. A calendar of expected dates cannot establish their actual availability.

**XF-04 · Full support.** Check [information at origin](../../02-Forecast/02-Facts-and-calculations/15-Information-at-the-forecast-origin.md) for every value used in transformations, adjustments, fitted parameters, population selection and any imputation. A contemporaneous release may precede the target even when k is zero. A filter centred on a later observation can destroy a nominal lead. Preserve uncertainty when intra-day order is unknown.

## 3. Does the preferred lag survive challenge?

**XF-05 · Comparable ends.** With 144 observations numbered 1 to 144 and lags 0 to 6, common target ends start at 7. A first block of targets 7–96 admits 90 pairs at each lag. A second block 103–144 admits 42. The earliest second-block X is at 97. Require the actual paired dates and missing mask at each lag. A fixed number of positions cannot guarantee equal evidence after exclusions.

**XF-06 · Persistence.** Compare neighbouring lags, shared seasonality, persistence, release conventions, overlap and plausible mechanisms. The blocks above share no listed pair or underlying level when using the levels directly. Persistence can still cross the boundary. Differencing or smoothing may also reach into the earlier block. Reassess separation for the actual transformation.

## 4. What may be called a lead?

**XF-07 · Filtering.** If the question calls for prewhitening, identify the input model, evidence used to fit it, effective filter, terms applied to the response and positions lost. For cross-correlation with the input's innovations, apply the same justified input filter to the response. Independently removing two fitted patterns answers a different question. Retain the original comparison and uncertainty about estimated filters.

**XF-08 · Label.** State whether the timing was specified in advance or chosen by a [search](../03-Operation-contracts/25-Searching-for-related-indicators.md). A selected maximum can be described with its actual lag and support. Require later [confirmation](../03-Operation-contracts/26-Confirming-a-selected-relationship.md) for a claim of stability and a [feasible baseline comparison](50-Predictive-value-against-a-baseline.md) for prediction. Withhold directional language when nearby lags or release timing leave direction unresolved.
