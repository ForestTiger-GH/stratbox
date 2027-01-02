# Separating price and volume

**Divide compatible value and price factors before interpreting a volume change.** Subtracting the two percentages allocates an interaction that the reader may have meant to leave separate.

**Target Stratbox procedure.** For an analyst comparing expenditure across periods and assessing the use of an approximate price measure.

## Contents

1. Match the price measure to the activity.
2. Deflate the value and compare volume.
3. Reconcile growth and aggregation.
4. Limit an approximation and handle revisions.

## 1. Which prices apply?

**A1 · Under [YJ-01](../../../02-What/01-Stratbox/01-Statistical-objects/34-Price-and-volume-comparisons.md#1-which-price-basis-applies) identify nominal value, goods or activity, quantity concept, geography, currency, dates, basket, reference prices and valuation.** Check taxes, quality adjustment, revisions and weighting where material. A broad consumer basket requires justification before use for a particular portfolio.

For [YJ-02](../../../02-What/01-Stratbox/01-Statistical-objects/34-Price-and-volume-comparisons.md#1-which-price-basis-applies) match the price period to the actual observations. A month-end price can miss changes affecting expenditure throughout the month. Record the [native index base and comparator](34-Comparing-rates-spreads-and-index-readings.md). Distinguish a publisher's volume estimate from a local deflation.

## 2. What would the value be at reference prices?

**A2 · Under [YJ-03](../../../02-What/01-Stratbox/01-Statistical-objects/34-Price-and-volume-comparisons.md#2-how-is-the-change-in-volume-measured) divide each compatible nominal value by its price factor relative to the chosen reference.** Require a positive supported factor for each period. A zero, negative, missing or unsupported price factor leaves the result unproved.

For [YJ-04](../../../02-What/01-Stratbox/01-Statistical-objects/34-Price-and-volume-comparisons.md#2-how-is-the-change-in-volume-measured) obtain the value relative V and compatible price relative P. The implied volume relative is V / P. With nominal amounts 100 and 112 and price readings 100 and 105, the ratio is 112/105 = 16/15. Under [the growth conditions](29-Calculating-movement-and-growth.md) report 100 × (V / P − 1) = 6⅔%. Retain nominal growth of 12% and price growth of 5%.

## 3. Where did the other third of a point go?

**A3 · For [YJ-05](../../../02-What/01-Stratbox/01-Statistical-objects/34-Price-and-volume-comparisons.md#3-what-can-be-attributed-to-each-factor) expand the product of one plus each fractional growth rate.** The sum in percentage points is 5 + 6⅔ + ⅓ = 12. The last term is 100 × 0.05 × (1/15). Assigning it to volume after changing price gives a seven-point contribution under that order. The underlying volume growth remains 6⅔%.

Apply [YJ-06](../../../02-What/01-Stratbox/01-Statistical-objects/34-Price-and-volume-comparisons.md#3-what-can-be-attributed-to-each-factor) before aggregating. Verify weights and approved construction. A chain of volume relatives may establish movement without additive component values at common prices. Require separate grounds for [additive contributions](38-Measuring-contributions-to-growth.md) and report a [residual](../08-Recipient-verification/15-Reconciling-a-total-with-reported-components.md) against any independent control.

## 4. How strong is a proxy result?

**A4 · Under [YJ-07](../../../02-What/01-Stratbox/01-Statistical-objects/34-Price-and-volume-comparisons.md#4-what-if-only-a-proxy-is-available) label a proxy as an estimate and explain its grounds, coverage differences and limits.** Holding V at 1.12 with P from 1.04 through 1.06, divide by the largest factor for the lower bound and the smallest for the upper. The conditional increases run from 300/53 percent to 100/13 percent, approximately 5.66% to 7.69%. The range depends on both compatibility and the stated bounds.

For [YJ-08](../../../02-What/01-Stratbox/01-Statistical-objects/34-Price-and-volume-comparisons.md#4-what-if-only-a-proxy-is-available) double both price readings. Their ratio stays fixed. A changed reference year involving new weights, basket, seasonal treatment or valuation requires a fresh check of affected periods and [explanations](42-Attributing-a-change-between-issues.md). Keep the prior calculation within its [information boundary](../01-Discovery-and-preparation/15-Selecting-an-issue-at-a-cutoff.md).

**FIXED.** Deflation requires a compatible price basis. The volume rate and its contribution answer separate questions.

**BOUNDED_OPEN.** Use a qualified index or a separately justified proxy. Change only the scale, then the basket.
