# LLD-SBX-A01-001680 · Index readings, rebasing and chaining

**Two rising year-on-year indices can describe a fall in the latest month.** This proposed [index decision](../../../02-What/01-Stratbox/01-Statistical-objects/27-Rate-movements-spreads-and-indices.md#3-is-the-growth-rate-already-known) resolves the [actual comparator](../../../03-How/01-Stratbox/04-Integration-and-calculation/34-Comparing-rates-spreads-and-index-readings.md), a new reference and a chain of movements before inferring any change in the underlying quantity.

[Direct dependencies](32-Index-reference-dependencies.md#lld-sbx-a01-001680) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R04](#lld-sbx-a01-001680r04). Resolves the index interpretation and complete chain.
- Contributes [ARC-SBX-A01-000090#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m01) · [R01](#lld-sbx-a01-001680r01). Supplies the applicable published index, period and weights.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-001680r02). Resolves the required relationship of the underlying economic levels.

## Contents

1. Recover the comparison already supplied.
2. Decide whether a different movement follows.
3. Rebase qualified levels.
4. Compose consecutive links.

## 1. Identify the native role

### LLD-SBX-A01-001680#I01

**FIXED.** The comparison evaluator preserves the original reference of each reading. The source interpreter qualifies the published base and economic definition. A local reconstruction has its own support even when it yields a published number.

### LLD-SBX-A01-001680#R01

For each reading establish measure, population, actual measured and reference intervals, equality base, quantity and unit, weighting, price basis, adjustment, methodology, issue, release boundary and authorized use. Check the [actual statistical index role](../02-Source-methods/139-LLD-SBX-A01-001410-Index-arithmetic.md#lld-sbx-a01-001410r01) for the applicable Rosstat readings. Require a defined ratio interpretation. A point score, interest rate, survey balance or chain volume measure requires its own reference and interpretation.

For an index I with equality at 100 on a ratio basis, take factor F = I/100 and growth I − 100 percent. For a multiplicative factor F with equality at one take 100(F − 1) percent. Keep the reported scale and comparable base. A rate quoted as 1.05% belongs to the [rate convention](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r01).

## 2. Establish what follows

### LLD-SBX-A01-001680#R02

If the reference is the corresponding month of the prior year the supplied ratio directly describes that year-on-year relation. Two such successive figures can support the point difference of eligible growth rates. For current monthly levels X₁ and X₂ and their respective prior-year levels B₁ and B₂, X₂/X₁ equals (F₂/F₁) × (B₂/B₁) on a qualified positive basis. A missing ratio of prior-year levels leaves the new movement unidentified unless independent evidence supplies it.

Keep any reconstruction separate. Require the [matched economic pair](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r01) and the original basis of each supporting term. A single growth rate cannot supply the actual level without scale evidence. A changed classification or weighting can break the reconstruction even with four numbers.

## 3. Establish a common base

### LLD-SBX-A01-001680#R03

For this positive-level rebasing profile require a chosen base date, comparable positive level B and positive qualified level X at each included date. Compute 100X/B in exact common units. Keep the original series and reference. Verify the base returns 100 and for any two positive occurrences the ratio survives the common scaling. A missing required base blocks the whole dependent rebase. A missing ordinary member stays open. For several series require the commissioned common period and qualify each distinct base separately.

Do not rebase a sequence of ratios with changing denominators as though it were a level series. A comparison of the ratios themselves must be named separately. A separately authorized display admitting a later zero on a valid positive base preserves that zero under its own domain.

## 4. Check every link

### LLD-SBX-A01-001680#R04

**BOUNDED_OPEN.** Use a qualified endpoint comparison or a specifically supported chain. For a chain require the ordered intended transitions in full. Resolve both ends, definitions and revision of every link. The end role of each factor must coincide with the start of its successor on the actual positive level basis. Require the declared coverage, ordering and adjustment, without unjustified gaps, overlaps or method changes. Annual comparisons a month apart fail this adjacency test.

Multiply all qualified factors exactly. The endpoint index equals 100 times the product. Growth is 100 times the product less 100 in percent units. Intermediate levels cancel only with established identity. Keep each link for inspection. Use the [qualified rounded-link limits](../02-Source-methods/139-LLD-SBX-A01-001410-Index-arithmetic.md#lld-sbx-a01-001410r04) for applicable source indices and the [joint decision](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) for measured claims. A rounded chain can justify a range while leaving an exact result unsupported.

Bound factor counts, exponent and rational widths, evidence and time. On interruption withhold an unfinished chain. Evaluate a separately requested endpoint ratio on its own evidence. Revisit all affected transitions after a changed comparison period or revision.

### LLD-SBX-A01-001680#V01

Year-on-year indices 105 and 106 imply growth of 5% and 6%. With earlier levels 100 and 100 the current levels are 105 and 106. With 100 and 90 the current levels are 105 and 95.4. The point difference is identical and the direction of the monthly movement reverses.

### LLD-SBX-A01-001680#V02

The levels 80, 100, 120 become 100, 125, 150 at the first base and 80, 100, 120 at the second. Both preserve 120/80. Consecutive exact factors 1.10 and 0.90 produce 0.99 or −1%. Losing one link defeats that chain even if independently known endpoints still support −1%.
