# X-11 and SEATS estimates

Two analysts use the same raw amounts and the same preliminary time-series model. One applies moving averages, the other estimates components from a fitted model. **Agreement on the preliminary model leaves the adjusted endpoint open.**

**Target definition ZE-1.** Proposed comparison of two X-13ARIMA-SEATS treatments for eligible flows. The choice of reference for an investigation grants no authority to publish that result.

## Contents

1. What is shared?
2. Which decomposition produced the level?
3. Which values support the endpoint?
4. Which difference matters?

## 1. What is shared?

**ZE-01 · Common basis.** Require the same [economic history](39-History-for-a-seasonal-estimate.md), information cutoff, intended output, valuation, units and [calendar](40-Calendar-exposure-and-seasonal-effects.md) for a like-for-like comparison. Identify the transformation, preprocessing, regression terms, ARIMA orders and estimation sample. A change to intervention search on only one side makes the result a joint comparison.

**ZE-02 · Reference.** Offer X-11 as a transparent initial reference for investigation of eligible monthly flows and SEATS as a competing estimate where available. Require a reviewed, purpose-specific choice for recurrent use. Preserve alternatives and limitations when comparison is unavailable. A missing method cannot be represented by another method under its name.

## 2. Which decomposition produced the level?

**ZE-03 · X-11.** Require the effective moving-average filters and span, seasonal treatment, treatment of extreme values, choices at the ends and the selected mode. Identify final estimates separately from preliminary iterations. Make the seasonal and trend choices, sensitivity to extensions and applicable M and Q diagnostics available for challenge.

**ZE-04 · SEATS.** Require the estimated model actually decomposed, admissibility of its component allocation, approximations or model substitutions, signal extraction assumptions, component evidence and available uncertainty. Distinguish inability to decompose from a numerical failure to fit the preliminary model. A replacement model requires its own qualification.

## 3. Which values support the endpoint?

**ZE-05 · Actual extensions.** Identify the requested and actual history, forward and backward extensions, their generating models, relevant future assumptions and points affected by their use. If the requested twelve months become 36, disclose the extra 24 and check the permitted horizon and support before reliance. Keep all 36 outside observations and [forecast issues](../../02-Forecast/01-Documents-and-scenarios/01-Forecast-ownership-and-independent-use.md).

**ZE-06 · Reconstruction.** Require the component identities, units, preadjustment effects, retransformation rules and numerical tolerance appropriate to the method. In a simple multiplicative example with no other effects, a trend of 100, irregular factor of 0.96 and seasonal factor of 1.25 give an adjusted level of 96 and observed 120. An additive account of 100, −4 and 24 gives the same levels. The numbers alone cannot identify the model.

## 4. Which difference matters?

**ZE-07 · Comparison.** Compare adjusted amounts, changes from both levels in each fit, component behaviour, warnings, diagnostic availability and [revisions over matched spans](../04-Data-identity-and-reuse/23-Revisions-at-a-common-horizon.md). Earlier and later estimates of 100 and 99 under one method and 95 and 96 under another give −1% and about +1.05%. The smaller final level belongs to the method showing growth.

**ZE-08 · Choice.** Apply [statistical review](../05-Product-and-release-obligations/20-Statistical-review-of-an-adjustment.md) against a declared purpose, including the cost of revising past decisions. A material difference requires an explanation, restricted claim or competing labelled results. Withhold a single preferred estimate if decisive evidence is missing. Averaging rival fits creates a new method with its own assumptions, performance evidence and review.
