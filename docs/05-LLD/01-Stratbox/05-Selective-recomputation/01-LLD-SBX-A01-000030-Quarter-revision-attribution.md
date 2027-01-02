# LLD-SBX-A01-000030 · Attributing a changed quarterly result

**The same ten-million revision can come from different changes to the evidence.** The proposed comparison takes two supported answers for the same calendar quarter, tracks the signed contributions and distinguishes a revised observation from a changed selection. An arithmetic identity alone cannot choose the explanation.

Use the [cumulative correction rules](../../../02-What/01-Stratbox/01-Statistical-objects/64-A-correction-inside-a-cumulative-series.md#1-which-period-absorbs-the-change), the [conditions for an explanation](../../../02-What/01-Stratbox/01-Statistical-objects/65-Why-a-quarterly-amount-changed.md#1-what-changed-by-ten-million) and the [comparison procedure](../../../03-How/01-Stratbox/04-Integration-and-calculation/06-Explaining-a-revised-quarter.md). Neither identifying the change nor checking its impact authorizes a new publication.

[Direct dependencies](02-Quarter-revision-attribution-dependencies.md#lld-sbx-a01-000030) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000030#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000030m02) · [R02](#lld-sbx-a01-000030r02). Assigns the signed change to supported boundaries, or keeps the two readings separate when attribution fails.
- Contributes [ARC-SBX-A01-000030#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000030m01) · [R01](#lld-sbx-a01-000030r01). Evaluates each supplied quarter independently before comparison.

## Contents

1. Re-establish the two answers and their common scope.
2. Propagate signed changes without cancelling evidence.
3. Distinguish explanations under a limited inquiry.
4. Check the result and the limits of reuse.

## 1. Re-establish the two answers

### LLD-SBX-A01-000030#I01

**FIXED within this design.** The quarter evaluator owns a comparison of ordered selections old and new. The direction is new less old. Preserve both records, including the requested perimeter, issue, precision, availability and cutoff on each side. Freeze the intended elapsed period and use. A claim about what was known at an earlier date cannot use a later issue merely because it covers that period.

### LLD-SBX-A01-000030#R01

For each supplied QI-1 selection independently apply the [admission order](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r02) and the [complete-return requirement](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r05). A prefix assertion about one pair cannot qualify another. For a comparison expressly about disbursements also require [eligible months](../02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r03) and the supported period result on each side. A period sum alone supplies no endpoint decomposition. Check any claimed reconciliation with the corresponding cumulative amounts. If they differ, retain that discrepancy and withhold the asserted equality.

1. With an unusable calculation, return its authorized obstacle and the standing of the other selection. Release no inferred missing term.
2. For two reported answers require the same target interval and a lossless common unit before reporting their arithmetic difference. When the population or measurement definition differs, label the difference as between the two selections. Without that common interval and unit return separate readings.
3. Test the scope, measurement and revision bases for an economic comparison. Require equality or an explicit accepted bridge with its source and target perimeters, time validity, coverage, conversions, exclusions and evidence. Apply a bridge only to its supported subset and recompute there. Show any remainder separately. Without this support, hold economic attribution even if the arithmetic difference is available.

## 2. Propagate signs and evidence

### LLD-SBX-A01-000030#R02

Let O and C be the opening and closing amounts on one supported basis. Write ΔX = Xnew − Xold. Compute in exact base units with the [quarter count convention](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r03) when using QI-1. Compare ΔC − ΔO with the difference of the independently computed quarters. A confirmed reset has ΔO = 0. Hold a mismatch for reconciliation. Report +ΔC and −ΔO separately even when they sum to zero. Never subtract the same apparent March label across changed populations as evidence of a publisher revision.

Keep the bounds of both original readings. A conservative change interval is [new lower − old upper, new upper − old lower] when both bounds exist. A missing bound leaves the corresponding change qualification unknown. This enclosure does not assume independent reporting errors. It may be wider than a calculation with demonstrated identical terms. Preserve the exact nominal movement even when display rounding hides it.

### LLD-SBX-A01-000030#R03

For each changed cumulative boundary visit the period ending there and the next period starting after it, stopping at a reset. Test each side's coverage, effective population, sign and monthly support again. For a window W, a change δ at a month end t contributes δ times the difference between membership of month t and membership of its same-year successor in W. Treat a missing successor after December as outside. Sum over changed boundaries only for an additive window with valid support. Track visits separately from these coefficients.

For A less B apply weights +1 and −1 to the two revised quarters. For forecast less actual the actual carries −1. A fixed-vintage assessment retains its earlier inputs until its own terms require restatement. Recheck nonadditive consumers, including growth denominators, ranks and coverage, on their actual admissible members. A regional withdrawal can remove a rank while leaving two amounts comparable and an independently supported national total available. Never infer the missing composition from that total.

## 3. Distinguish explanations

### LLD-SBX-A01-000030#R04

**BOUNDED_OPEN.** The analyst may inspect all authorized supporting evidence or spend a finite inquiry allowance on an explicit set of alternatives. For selective inquiry retain the versioned universe of explanations, its completeness premise, the allowed questions, cost per attempt and a reply of yes, no or unresolved for each. Test only scoped propositions. The March question is about the original group. Failed, refused or ambiguous replies do not eliminate any candidate.

After each reliable reply remove only explanations that contradict it. Retain all candidates compatible with an unresolved reply. Stop on exhausted permission, missing budget, no remaining discriminating question or a resolved set. Zero candidates contradicts the premise. One supports identification only if the set is established as exhaustive and the necessary answers are reliable. Otherwise list remaining alternatives and the missing test. A newly plausible simultaneous change reopens the set.

For the [four disjoint explanations](../../../02-What/01-Stratbox/01-Statistical-objects/65-Why-a-quarterly-amount-changed.md#1-what-changed-by-ten-million) assume old (100, 260) and new quarter 170 million. Under exactly one change, ask whether the publisher issue changed. If yes, ask whether March for the original group changed. If no, ask whether territory changed.

| New selection | Issue changed | Original March revised | Territory changed | Contribution to the extra 10 |
| --- | --- | --- | --- | --- |
| 90, 260 | Yes | Yes | No | −(−10) |
| 100, 270 | Yes | No | No | +10 |
| 120, 290 | No | No | Yes | +30 − 20 on expanded scope |
| 140, 310 | No | No | No | +50 − 40 on expanded class |
| 105, 275 under a wider hypothesis | Yes | Yes | No | +15 − 5 |

A fixed issue and original-March questionnaire merges the two selection changes. The conditional two-question strategy separates the first four cases. Once the fifth becomes possible, the first and fifth share all three replies. Obtain the actual endpoints and their scope or leave the cause open. No result here establishes an economic cause or a movement between two different quarters.

## 4. Check the intervention

### LLD-SBX-A01-000030#V01

Hold June at 260 billion and change March from 100 to 130 on a proven restatement. Expect +30 on Q1 and −30 on Q2. A fixed comparison of 150 gives a change from +10 to −20 for actual less comparator. Forecast 150 less actual moves from −10 to +20. The three-month windows ending in March, April, May and June move by +30, 0, 0 and −30. Set April's cumulative close to 125. The implied −5 defeats a required nonnegative monthly path even for a window with zero numerical change.

### LLD-SBX-A01-000030#V02

Move (130, 260) to (131, 261). The difference stays 130. Both observed closes and the first-half quotation require review. Remove proof for the new prefix and expect the comparison to stop. Independently expand the four-case inquiry above by the fifth row and require the former unique cause to be withdrawn.

The supervisor of a larger calculation owns the finite resource allowance. For b changed boundaries visit at most 2b adjacent months before deduplication. Use the actual reverse references to find affected windows. On a finite list of n explanations and q single-use questions, filtering takes at most n × q consistency tests. Charge failed inquiries as attempts. On interruption retain only separately authorized evidence. A partial inquiry cannot support a completed attribution. Return the ordered inputs, signed changes, remaining alternatives and affected claims to the caller. Reopen on a changed membership, cutoff, source claim or alternative set.
