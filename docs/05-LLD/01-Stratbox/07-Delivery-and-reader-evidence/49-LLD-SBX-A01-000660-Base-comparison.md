# LLD-SBX-A01-000660 · Magnitude and base comparisons

**Equal heights on different axes do not establish equal quantities.** This proposed [comparison design](../../../02-What/01-Stratbox/01-Statistical-objects/60-Common-scale-and-index-comparisons.md#1-which-magnitudes-can-share-a-scale) distinguishes direct amounts, separately scaled panels and a [common base of 100](../../../03-How/01-Stratbox/06-Edition-and-delivery/30-Drawing-dated-amounts-and-index-comparisons.md). It preserves the original units of calculations.

[Direct dependencies](50-Base-comparison-dependencies.md#lld-sbx-a01-000660) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000210#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000210m01) · [R04](#lld-sbx-a01-000660r04). Keeps the chosen comparison basis through a crop or explicit rebase.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-000660r01). Resolves compatibility of amounts for direct comparison.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R03](#lld-sbx-a01-000660r03). Supplies the eligible index and its own exact reference for each series.

## Contents

1. Decide whether direct comparison is meaningful.
2. Select a common supported base.
3. Derive and verify indexed positions.
4. Distinguish a crop, rebase and new analysis.

## 1. Resolve the intended comparison

### LLD-SBX-A01-000660#I01

**FIXED.** The presenter selects the permitted encoding of a supplied comparison and checks its interpretation. The comparison owner supplies eligible quantities and any required numerical transformation. Each view records the original series, exact representation and transformed reading separately.

### LLD-SBX-A01-000660#R01

For an absolute difference establish [operand identity](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r01), frequency, time support, scope, economic roles, common unit, compatible prices, valuation and currency. Preserve the supported conversion and original amounts. Use a single scale for direct comparisons of magnitude. An amount and a rate cannot become comparable by sharing a numeric range.

**BOUNDED_OPEN.** Prefer aligned panels with separate named scales for unlike units. Under an explicit multi-axis request attach each mark and legend entry to its actual scale, limits, direction and timing. Require an unambiguous reading without color alone. A crossing under different maps cannot support equality, contribution or a common turning date. Restrict the claim or use panels when the assignment is unclear.

## 2. Establish the base

### LLD-SBX-A01-000660#R02

Fix membership before testing the base. For each included series require a meaningful ratio, one named common period, corresponding qualified quantities on a stable definition and a positive supported denominator. Check perimeter, revisions, seasonal or other adjustment, date assignment and authority to expose the transformation. A survey balance whose zero describes opposing responses may fail the ratio test even at a positive starting value.

If a required base is missing, zero, ineligible or unresolved, withhold that joint comparison. Preserve eligible levels. For an alternative compute the intersection of valid base periods across the commissioned series on their common schedule. Present allowed candidates in schedule order and wait for an authorized selection before changing the comparison. A narrower comparison requires its own identified scope.

## 3. Check every transformed value

### LLD-SBX-A01-000660#R03

For each eligible quantity v at date t and its own base u on the common date, require the comparison owner to supply I(t) = 100v/u. Preserve the exact coefficients, units, supported precision and method. Reconcile I(t)u = 100v before preview rounding. Every admitted base must yield exactly 100. A missing later amount leaves that position open under the [run rule](47-LLD-SBX-A01-000650-Dated-marks.md#lld-sbx-a01-000650r02). An index of 800 means eight times the base, an increase of 700 percent. It assigns no monetary contribution or cause.

Record the basis separately for the table, display, fitted terms, labels and any numerical export. A level equation on the underlying data retains its units. An indexed overlay needs an explicit compatible transformation of the actual quantities on the plotted axes. An estimation request on indexed values returns to the fit owner.

### LLD-SBX-A01-000660#R04

A crop changes only the visible subset. Carry the base date, meaning and qualification beyond the left boundary. An accepted rebase creates a new projection with the selected period, values, unavailable members, comparison scope and changed support. A revised base reopens all dependent values even on dates with unchanged numerators. A revised nonbase value reopens its affected comparisons and marks. Do not divide by rounded labels to rebase.

Inspect each required series at the base, then traverse each expected reading once. Retain the current base terms and separate evidence per series. Bound alternative search by the admitted calendar and membership. Incomplete traversal supports only the examined extent. Recheck scope and effective rights before returning the comparison.

### LLD-SBX-A01-000660#V01

January to August lending rises from 13 to 27 million and a ratio-capable activity series from one to eight points. On January = 100 the August values are 2,700/13 and 800. The increases are about 107.69% and 700%. Cropping to August retains January. Rebasing both to August gives 100 and 100 without equalizing either original amount.

### LLD-SBX-A01-000660#V02

The first series qualifies in January and March. The second has a January zero and a March value of two. January cannot support their common index. Offer March for agreement if both roles are eligible then. Setting only the second to March would hide a different comparison interval.
