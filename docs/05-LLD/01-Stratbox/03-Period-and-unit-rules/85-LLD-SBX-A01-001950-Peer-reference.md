# LLD-SBX-A01-001950 · Percentiles, medians and benchmarks

**At the same observation the empirical percentile can be 75 or 25 depending on the inclusion of ties.** This proposed [reference decision](../../../02-What/01-Stratbox/01-Statistical-objects/36-Peer-ranks-and-historical-context.md#2-how-are-ties-and-percentiles-handled) gives [percentiles, medians and distances](../../../03-How/01-Stratbox/04-Integration-and-calculation/41-Checking-rank-and-historical-context.md) their own stated denominator and comparison.

[Direct dependencies](86-Peer-reference-dependencies.md#lld-sbx-a01-001950) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m04) · [R03](#lld-sbx-a01-001950r03). Decides the reference statistic and actual location of the target.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001950r01). Supplies the dated reference distribution and benchmark selection.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001950r01). Establishes economic compatibility and the exposure basis.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R04](#lld-sbx-a01-001950r04). Establishes the unit and applicability of the benchmark difference.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-001950r04). Reviews disclosure through related percentile and benchmark readings.

## Contents

1. Recover the eligible distribution.
2. Count the requested tail.
3. Establish location and spread.
4. Compare a benchmark.

## 1. Bind the reference

### LLD-SBX-A01-001950#I01

**FIXED.** The context evaluator preserves the original reference distribution independently of the displayed subset. A named benchmark, the median peer and the national aggregate have separate economic definitions.

### LLD-SBX-A01-001950#R01

Resolve the [dated reference set](83-LLD-SBX-A01-001940-Peer-rank.md#lld-sbx-a01-001940r01), target inclusion, eligible members, actual values, scope, units, transformation, minimum size and comparison precision. Freeze the count convention, optional weights, exposure basis and target. Require a positive reference size for an empirical distribution and meet the requested minimum. One known target outside an empty set supplies no percentile.

For ordinary peer comparisons give each distinct eligible member one vote, retaining distinct identities at the same value. For exposure-weighted comparisons require a separately requested rule. Check complete compatible nonnegative exposures and positive total. Keep zero-weight members visible within rights while excluding them from weighted mass. Unknown weights cannot be replaced by equal ones.

## 2. Count the tail

### LLD-SBX-A01-001950#R02

Let n be the eligible size, l the number strictly below the target, e the equal count and g the number above. Verify l + e + g = n. Return 100(l + e)/n under the inclusive empirical convention and 100l/n under an explicit strict-below convention. The gap is exactly 100e/n. Record which result was requested. In a weighted empirical distribution replace counts by sums of the corresponding exposures, using the same normalized basis in all three groups.

Check the range from zero to 100. Increasing a fixed target cannot lower the inclusive result on an unchanged distribution. Use exact comparisons even when printed values coincide. If peers or the target are uncertain, recompute the grouped counts jointly with membership on each supported case. An observed percentile is descriptive. It cannot give the chance of a future observation without a predictive model.

## 3. Establish location

### LLD-SBX-A01-001950#R03

Sort the complete unrounded ordinary reference from low to high. For n = 2m + 1 take position m + 1 counting from one. For n = 2m take the arithmetic mean of positions m and m + 1 in an admissible scale. Return the minimum, maximum, median, unit and coverage. For the specifically requested lower weighted median use the first distinct value whose cumulative positive mass is at least half the total, combining ties before testing. This separate convention need not return the even-sample average.

A constant sample supports a median and a zero range. Any standardized distance requiring division by zero dispersion is undefined. Require a separately qualified dispersion method and its minimum count for such a score. A restricted sample can establish its own location without establishing the location of all intended peers.

## 4. Compare and qualify

### LLD-SBX-A01-001950#R04

**BOUNDED_OPEN.** Use the supported median, an eligible named observation or an independently qualified aggregate as the reference. Resolve its own issue, period and role. Subtract the reference from the target in common units. Use [point differences](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r02) for percentages. A ratio needs an independently eligible base and its own interpretation. Retain the selected population, denominator, target and precision with the answer.

Account for linear comparison work for a fixed percentile and sorting for a general ordered distribution. Bound retained groups, precision and case work. On incomplete traversal keep open any unproved count or extreme. Reassess the full distribution on an input or permission change. Review the inferable number of tied peers when exposing both percentile conventions.

### LLD-SBX-A01-001950#V01

At 5 in the group 8, 5, 5, 2 the counts are one below, two equal and one above. The inclusive result is 75 and the strict result 25. The unweighted median is 5, the range is 2 through 8 and 8% exceeds 5% by three points.

### LLD-SBX-A01-001950#V02

For 1 and 9 with equal positive exposure the ordinary median is 5. The lower weighted median is 1. With weights 1 and 3 it becomes 9. Repeating the value 5 four times gives an inclusive result of 100 at 5 and a strict result of zero, with no defined distance in units of zero dispersion.
