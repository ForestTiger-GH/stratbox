# LLD-SBX-A01-001610 · Complete windows and moving averages

**A twelve-month window still contains March when March is missing.** This proposed [window decision](../../../02-What/01-Stratbox/01-Statistical-objects/25-Rolling-totals-and-moving-averages.md#1-which-observations-belong-to-the-window) identifies the [required observations and exposures](../../../03-How/01-Stratbox/04-Integration-and-calculation/32-Comparing-rolling-totals-and-means.md) before any summation, average or smoothing.

[Direct dependencies](18-Window-membership-dependencies.md#lld-sbx-a01-001610) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R03](#lld-sbx-a01-001610r03). Calculates the requested mean using its own actual membership and denominator.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001610r01). Matches the expected period and treatment of each window member.

## Contents

1. Generate every expected role.
2. Resolve a complete total.
3. Compute a mean on its actual support.
4. Identify a narrower estimate.

## 1. Construct the window

### LLD-SBX-A01-001610#I01

**FIXED.** The statistical evaluator owns window membership, calculation and coverage. The observation matcher resolves each member on the commissioned basis. The denominator of a complete window is independent of observed availability.

### LLD-SBX-A01-001610#R01

Freeze calendar, frequency, anchor ordinal t, positive integer length n, anchor position k in 1 through n, exact coverage rule, quantity definition, treatment, revision basis, information boundary and evidence requirements. Use the [calendar order](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r02). Role i in 1 through n requires position t + i − k. A trailing window has k = n. Centred odd n uses k = (n + 1)/2. Require an explicit rule for even n, such as the earlier middle k = n/2 or later middle k = n/2 + 1. A distinct midpoint between observations needs an agreed time interpretation.

Check the range and work limit before expanding. For each expected position require its [actual coverage](05-LLD-SBX-A01-001550-Close-evidence.md#lld-sbx-a01-001550r01), eligible issue, units and [unique qualified contribution](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r03). Preserve zero, missing, withheld, contested, outside definition and work outstanding as separate outcomes. No earlier position can replace a missing member of an ordinary complete window. A last-n-reports inquiry needs a different order with actual dates.

## 2. Establish the total

### LLD-SBX-A01-001610#R02

For a total require a time-additive amount over the exact disjoint spans under the [coverage test](09-LLD-SBX-A01-001570-Cycle-coverage.md#lld-sbx-a01-001570r03) applied to the window's first included boundary. Within a cycle an anchor must start at that boundary or be reduced to the proper span. For cumulative inputs obtain the [qualified increments](11-LLD-SBX-A01-001580-Cumulative-reduction.md#lld-sbx-a01-001580r02) under their governing contracts. Across resets partition by actual cycles first. Add one contribution per required interval in exact common units. Never sum successive cumulative values or stocks for turnover.

An independently permitted equivalent amount must establish the same complete interval, definition and version. Keep its origin and the status of each required monthly decision. A separate total leaves a missing mandatory monthly term open. Any unknown essential input leaves the ordinary full sum unsupported.

## 3. Establish the denominator

### LLD-SBX-A01-001610#R03

For an arithmetic mean require each of the n comparable observations and divide their exact sum by n. A mean of closing levels uses these observations as samples. It cannot establish the mean over all intervening days. For an exposure-weighted mean bind one eligible nonnegative weight to each required observation and its own period. Require compatible exposure units, population and time basis. Retain the original pairings. Reject a missing required exposure or unresolved exclusion.

Compute the sum of value times exposure and divide by the strictly positive sum of exposures in exact rational form. An all-zero exposure gives no weighted mean. A confirmed zero exposure contributes zero weight. It cannot excuse a missing required observation unless the commissioned coverage policy explicitly excludes that role. Distinguish such an exclusion from a measured zero. A signed linear filter requires a separate formula.

## 4. Name any relaxation

### LLD-SBX-A01-001610#R04

**BOUNDED_OPEN.** Under an explicit minimum-coverage profile fix the allowed omission classes, threshold and equality rule before inspection. Evaluate them over the original roster. A count fraction p/q inclusive requires q times the eligible count at least pn with q positive and 0 ≤ p ≤ q. For an exposure threshold require even the excluded exposures needed to establish the target total. Report the actual retained members, exclusions and denominator, requiring it positive. Keep an unmet complete measure distinct.

For an endpoint or asymmetric smoother require its own weights, anchor, permitted shortened support and replacement policy. Check each observation against the actual information boundary, including every later input behind a centred label. Preserve the earlier estimate separately after revision. Bound ordered positions, arithmetic digits, exposure matching and time. A stopped scan is not an allowed missing observation. Return unresolved extent.

### LLD-SBX-A01-001610#V01

A trailing twelve through November starts the preceding December. Losing March defeats the complete total. A named mean requiring at least eleven of twelve may use the remaining eleven if the reason is permitted. Removing a known zero instead of counting it changes both membership and denominator.

### LLD-SBX-A01-001610#V02

Closes 10 and 30 give mean 20. With exposures 1 and 3 the mean is 25. Swapping the exposures gives 15. A centred four-month mean for January through April at the earlier middle is labelled February. Even complete February evidence cannot establish March and April availability.
