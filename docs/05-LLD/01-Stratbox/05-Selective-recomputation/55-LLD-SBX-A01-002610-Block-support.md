# LLD-SBX-A01-002610 · Dependence within a fixed comparison

**Reusing a block of paired observations preserves their association inside that block.** This proposed [fixed-pair assessment](../../../02-What/01-Stratbox/01-Statistical-objects/49-Uncertainty-after-a-search.md#2-which-dependence-matters) uses [the actual time structure](../../../03-How/01-Stratbox/08-Recipient-verification/19-Checking-uncertainty-after-a-search.md) to qualify an interval or a more limited sensitivity description.

[Direct dependencies](56-Block-support-dependencies.md#lld-sbx-a01-002610) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M06](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m06) · [R03](#lld-sbx-a01-002610r03). Determines the supported reading of the block distribution and any limitations.
- Contributes [ARC-SBX-A01-000140#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01) · [R01](#lld-sbx-a01-002610r01). Provides the eligible ordered observations with their gaps.
- Contributes [ARC-SBX-A01-000140#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m04) · [R02](#lld-sbx-a01-002610r02). Evaluates the requested statistic on each ordered replicate.

## Contents

1. Define the sampling question.
2. Enumerate the admissible blocks.
3. Form and qualify the empirical comparison.
4. Test gaps and common bases.

## 1. Define the sampling question

### LLD-SBX-A01-002610#I01

**FIXED.** The uncertainty owner evaluates a prespecified statistic under an explicit sampling approximation. The original measurements, estimated relation and exposure to regime changes stay fixed as evidence. This paired exercise cannot by itself simulate the absence of the very relation retained within each block.

### LLD-SBX-A01-002610#R01

Take the [fixed parameter and confidence objective](53-LLD-SBX-A01-002600-Inference-purpose.md#lld-sbx-a01-002600r01), the eligible ordered pairs, scheduled times, gaps, treatment of earlier transformations and fitting, effective regime, requested lengths and evaluation limits. Establish why comparable blocks within that regime represent the dependence relevant to that statistic. Expand overlapping annual changes to identify their shared monthly terms. Record any dependence stretching beyond a proposed length.

For the following noncircular moving-block profile require a regularly spaced complete segment and a statistic defined on the transformed pairs without cross-block reconstruction. An explicitly restricted segment changes the target. For several segments require a specified combination and gap rule or assess each separately. Never silently close a gap or wrap the end of one regime into the start of another.

## 2. Enumerate the admissible blocks

### LLD-SBX-A01-002610#R02

For a segment of n included positions and integer length l with 1 ≤ l ≤ n, form n − l + 1 eligible starts in chronological order. Each start supplies l successive pairs in original order. Retain the joint vector at every date. For a replicate select ceil(n/l) starts independently with replacement under the stated uniform rule, concatenate their complete blocks, then truncate only the final block to reach n. Keep multiplicity by replicate position with a route back to the original occurrence.

Recompute the statistic, including ranks on the replicate where requested. When the intended method requires fitting, imputation or learning across boundaries, this simple construction is insufficient without separate terms. Keep an undefined replicate on record. Redrawing until definition succeeds changes the law.

## 3. Form and qualify the empirical comparison

### LLD-SBX-A01-002610#R03

For an agreed descriptive percentile summary with B defined draws and no lost or undefined draws, sort the statistics, then use position max(1, ceil(Bp)) for probabilities p in [0,1]. For nominal central mass 1 − α examine α/2 and 1 − α/2. Keep the requested count and actual support. A simulated percentile range acquires a confidence interpretation only when the interval procedure, approximation, sample size and regime support that coverage. Otherwise give a sensitivity range. Failed or degenerate draws need their predeclared handling or limit the summary.

Repeat over the specified plausible lengths and report the full range of conclusions, number of starts and overlap. Many overlapping starts need not supply many independent blocks. A single possible start reproduces the observed path and gives no evidence of precision.

### LLD-SBX-A01-002610#R04

**BOUNDED_OPEN.** Use a supported block profile or retain the fixed-pair description alone. Bound lengths, draws, evaluations, evidence and precision. Preserve the exact starts and order or a reproducible equivalent. After interruption restore the same replicate identities. A change to a calendar, regime, transformation or candidate chosen by this analysis reopens its use.

## 4. Test gaps and common bases

### LLD-SBX-A01-002610#V01

Nine consecutive eligible positions admit six starts of length four and use three selected blocks per draw. Starts 2, 1, 6 give positions (2, 3, 4, 5), (1, 2, 3, 4), (6). The first two blocks overlap on three observations. Keeping only distinct positions changes the statistic.

### LLD-SBX-A01-002610#V02

If position 5 is absent there are two complete natural four-position blocks, 1–4 and 6–9, across the two segments. Compressing eight observations would yield five apparent starts. Three cross the gap. A whole-segment fixed-pair experiment now requires a new justification.
