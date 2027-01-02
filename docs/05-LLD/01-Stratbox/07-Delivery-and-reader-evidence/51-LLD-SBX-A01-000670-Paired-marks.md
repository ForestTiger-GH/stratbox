# LLD-SBX-A01-000670 · Paired marks and conditional lines

**One location can stand for several pairs. A line through the view can answer a different question.** This proposed [paired reading](../../../02-What/01-Stratbox/01-Statistical-objects/61-Scatter-points-and-fitted-lines.md#1-which-observations-form-a-point) checks the [actual observations, supplied fit and displayed slice](../../../03-How/01-Stratbox/06-Edition-and-delivery/31-Checking-a-scatter-plot-and-its-line.md) independently.

[Direct dependencies](52-Paired-marks-dependencies.md#lld-sbx-a01-000670) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000210#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000210m01) · [R02](#lld-sbx-a01-000670r02). Preserves actual pair membership through overlap and grouping.
- Contributes [ARC-SBX-A01-000140#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01) · [R01](#lld-sbx-a01-000670r01). Determines the eligible pairs and actual observation intervals.
- Contributes [ARC-SBX-A01-000150#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000150m01) · [R03](#lld-sbx-a01-000670r03). Establishes the fitted terms, response and sample.
- Contributes [ARC-SBX-A01-000140#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m02) · [R04](#lld-sbx-a01-000670r04). Identifies inspection that has already influenced selection.

## Contents

1. Recover both sides of each pair.
2. Count observations before grouping marks.
3. Admit a compatible line.
4. Reverse axes or restrict the reading.

## 1. Bind the observations

### LLD-SBX-A01-000670#I01

**FIXED.** The pairing owner decides eligibility. The fit owner establishes the equation and its sample. The presenter decides whether both can be read on the named axes. Moving a marker cannot change either observation.

### LLD-SBX-A01-000670#R01

For each expected occurrence recover the selected X and Y identities, lag and sign convention, actual start and end on both sides, frequency, adjustments, units, transformations and eligible releases. Require the [supported time correspondence](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r02). For returns retain each original level and its denominator. A shared Wednesday close does not establish a common start if only one market traded on Tuesday.

Keep expected, eligible, drawn, filtered, grouped and fitted memberships separately, with actual exclusions and pending evidence. Reconcile represented occurrences against the [supplied table](45-LLD-SBX-A01-000640-Table-evidence.md#lld-sbx-a01-000640r02). Preserve the difference between pairs that cannot be formed and pairs omitted by the view. Seven pairs of returns and eleven price levels require different scopes. A currency-per-point slope on levels cannot describe a relationship between those returns.

## 2. Establish multiplicity

### LLD-SBX-A01-000670#R02

First group exact transformed coordinates by comparison basis, then map authorized marks to their actual display regions. Preserve both the equal pairs and distinct values colliding at device resolution. Store each authorized member in the declared result order. Provide deterministic next and previous access within the group and an ordered table route outside the drawing. A visual offset never alters the value returned on inspection. Where exact membership is restricted, qualify the allowed aggregate or suppress the revealing group, size and diagnostics together.

**BOUNDED_OPEN.** Draw individually, use a labelled count per group or apply a commissioned reduction. State its population, grouping, exclusions and support for recovery of the complete permitted pairs. A time-series reduction that keeps temporal extremes need not preserve a paired distribution. Withhold a distributional reading on unassessed reduction. For a finite set use a stable sort by basis, exact coordinates and occurrence followed by grouping. Bound work for the order and member map separately. If a collision group straddles a page, withhold a final count until its remaining members are reconciled.

## 3. Admit an overlay

### LLD-SBX-A01-000670#R03

For a single predictor require the estimated response, predictor, intercept convention, terms, units, transformations, actual fitted dates and fit statistic. Recover the supported domain and flag extrapolation. Distinguish a chronological path from fitted responses. Require independent support for the quantity and confidence convention of any band. If only a point estimate qualifies, withhold the band.

For several predictors require values or a specified path for the remaining factors. In a linear additive model with constant c and slopes b, form the conditional intercept by adding to c each fixed factor times its slope. Retain the whole expression for interactions or other varying terms and verify its projection at the requested coordinates. Never display a general straight line when the selected expression does not justify one. Identify the assumed slice, compatible observations and limits on joint support. Offer the dated fitted series if no slice supports the intended reading.

### LLD-SBX-A01-000670#R04

Swap displayed coordinates and their labels, units and return routes together. Keep the original estimate in its own direction. To show it geometrically map its points under the same swap and label the original response. A new estimation with reversed response requires its own eligible question, sample and fit. Remove an unsupported overlay.

Treat zoom, highlight and date inspection as view changes. Require explicit authority to refit a selected subset. Record the original eligible population, observed evidence that drove selection, influential exclusions and resulting inference limits. Keep the prior result and scope. On a changed input, requalify affected pairs, sample, mark groups and lines before showing them as current.

### LLD-SBX-A01-000670#V01

For the [eight-month fit](../../../03-How/01-Stratbox/04-Integration-and-calculation/51-Fitting-a-line-and-reconstructing-R-squared.md) of disbursements in millions, 10 + 2X + Z gives 25 at X = 7 with Z = 1 and 23 with Z = −1. Only the latter is July's fitted value. A single conditional line cannot stand for every fitted date. Two dates sharing a pair remain two members even when only one mark is visible.

### LLD-SBX-A01-000670#V02

The centered cross-product is 84 and the X and Y sums of squares are 42 and 176. With an intercept and equal weights the forward slope is 2. The reverse slope is 21/44. Inverting the first gives 1/2, which differs by 1/44. Symmetry of correlation does not remove this mismatch.
