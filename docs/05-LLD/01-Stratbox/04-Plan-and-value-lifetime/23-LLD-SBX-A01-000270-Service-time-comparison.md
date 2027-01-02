# LLD-SBX-A01-000270 · Service time and deadline evidence

**A lower median can coincide with a longer wait for most of the same users.** The proposed service comparison fixes the requested event, the population and any pairing before making a claim. A lost observation can leave a bounded answer about a deadline.

Use the [service-time procedure](../../../03-How/01-Stratbox/05-Execution-and-evidence/18-Comparing-service-times-and-deadlines.md) with the [actual work account](21-LLD-SBX-A01-000260-Execution-capacity.md#lld-sbx-a01-000260r05). Separate evidence of execution from a display that happened to remain unchanged.

[Direct dependencies](24-Service-time-comparison-dependencies.md#lld-sbx-a01-000270) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000170#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m03) · [R04](#lld-sbx-a01-000270r04). Decides what event and deadline claims the observed sample supports, including paired waits and unobserved completions.
- Contributes [ARC-SBX-A01-000170#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m01) · [R03](#lld-sbx-a01-000270r03). Captures actual attempt intervals and observation conditions when this supervisor executes the work.

## Contents

1. Recover the original request and endpoints.
2. Compare distributions and matched cases.
3. Bound deadline attainment under incomplete observation.
4. Challenge the conclusions.

## 1. Identify the measured event

### LLD-SBX-A01-000270#I01

**FIXED.** The supervisor records the actual timeline of the governed work. The analyst declares the comparison property in advance. A request, an attempt, a provider exchange and a confirmed delivery can have different populations and endpoints. Preserve each origin and time basis in the evidence.

### LLD-SBX-A01-000270#R01

Freeze eligible requests, actual members, versions, initial conditions, method, settings, observation process, time unit, start, endpoint, inclusion of waits and statistic. Verify the qualifying action occurred. If inspection changes a table from five applied changes to seven, record the two additional changes. Seven establishes readiness only after inspection. A final unchanged table does not prove a repeat started.

Use one original start per request-level deadline. Preserve warmup, setup, retries, repeated measurement, verification and confirmation where relevant. Match a qualifying finish to its actual request. Use elapsed time on a common duration clock or qualified time relation. For uncertain start in [a, b] and end in [c, d], the enclosing duration lies from c − b to d − a before applying known causal order. Intersect with nonnegative duration. Hold an empty intersection as inconsistent evidence. A timestamp first observed after delivery is not automatically the delivery instant.

## 2. Compare like quantities

### LLD-SBX-A01-000270#R02

**BOUNDED_OPEN.** The reader can request a distribution, a comparison of matched requests or a bound justified by partial evidence. In each case require the declared population. For a median of exact durations order the durations and take the middle one for odd size or the exact mean of the two middle values for even size under this convention. Identify any different agreed convention. Report an empty set separately. Exclude missing times only for an explicitly conditional statistic with its own denominator.

For a matched claim establish correspondence by original request and equivalent work. Compute candidate wait less reference wait per eligible pair before aggregation. Count decreases, increases, ties and unresolved pairs separately. A strict majority of n requires more than n/2 confirmed improvements unless the claim can be decided on bounds. If the pairing is lost, test every supported matching within the agreed allowance or present only the supported marginal facts. Do not select the pairing that most favors the claim.

### LLD-SBX-A01-000270#R03

For each original request inspect evidence of **the specified usable result** by its own cutoff. For an inclusive deadline D, an established event wholly at or before D passes. A proven first qualifying result strictly after D, a confirmed inability to deliver by D or adequate evidence of no qualifying delivery through D is a miss. If the evidence stops early or the event interval overlaps the boundary without deciding it, record unknown. For an exclusive cutoff use the strict test for success. A timely refusal qualifies only under a separate response contract.

With n established eligible requests, p proven successes, m proven misses and u unresolved, require p + m + u = n. For positive n return the exact enclosing range [p/n, (p + u)/n]. If the denominator itself is uncertain, withhold this population fraction unless a separate bound accounts for every possible membership. With zero requests return no applicable fraction. Keep the known qualifying responses distinct from timing observed only on successes.

### LLD-SBX-A01-000270#R04

A late record can settle a past decision only with evidence of the original event and its time. Preserve prior evidence and the changed classification. Return the declared property, scope, statistic, pairing evidence, limits and allowed interpretation. Suppress identifiers and combinations that reveal restricted activity. On interruption retain supported observations and the unexamined remainder, without changing the observation endpoint to the end of the session.

For n durations sorting takes O(n log(n + 2)) comparisons. An indexed deadline classification takes one pass over the requests and attributable evidence. Unknown pairing may require up to n! unrestricted assignments. Bound that inquiry independently. Failure to examine all relevant alternatives restricts a paired claim. Reopen on changed observation coverage, event definition or mapping.

## 4. Distinguishing checks

### LLD-SBX-A01-000270#V01

Reference waits in seconds are 10, 20, 30. Candidate waits of 11, 21, 5 and 5, 11, 21 have the same median 11, below the reference median 20. The first ordering has one improvement, the second has three. Remove the pairing and withhold the majority claim.

### LLD-SBX-A01-000270#V02

For delivery by second 12 inclusive, two of five requests qualify, two are confirmed pending at second 12 and one was last seen pending at second 8. The range is 40% to 60%. Establish delivery of the fifth at second 12 and the inclusive result is 60%. A first observation at 15 without a reliable event time cannot on its own resolve the earlier uncertainty. A retry leaves the original deadline in force.
