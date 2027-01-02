# LLD-SBX-A01-002620 · Repeating the selection under a null model

**A reference search must give its alternatives the same opportunities to win.** This proposed [selection experiment](../../../02-What/01-Stratbox/01-Statistical-objects/49-Uncertainty-after-a-search.md#2-which-dependence-matters) establishes [what to repeat](../../../03-How/01-Stratbox/08-Recipient-verification/19-Checking-uncertainty-after-a-search.md) under a stated absence of the tested relationship.

[Direct dependencies](58-Reference-selection-dependencies.md#lld-sbx-a01-002620) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M06](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m06) · [R03](#lld-sbx-a01-002620r03). Resolves the reference population and the mass attributable to each possible outcome.
- Contributes [ARC-SBX-A01-000140#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m02) · [R02](#lld-sbx-a01-002620r02). Replays the eligible choices within the reference panel only.
- Contributes [ARC-SBX-A01-000140#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m04) · [R02](#lld-sbx-a01-002620r02). Supplies the statistic on each effective panel support.

## Contents

1. Specify a reference population.
2. Repeat the decisions in order.
3. Account for possible outcomes.
4. Retain dependence where it matters.

## 1. Specify a reference population

### LLD-SBX-A01-002620#I01

**FIXED.** The uncertainty owner establishes the reference law and which claims it can support. The selection owner supplies the actual choice procedure and its dispositions. A reference search produces evidence about an observation. It cannot change the observed winner, consume a live confirmation or send a result to a recipient.

### LLD-SBX-A01-002620#R01

Bind the [reviewed null event](53-LLD-SBX-A01-002600-Inference-purpose.md#lld-sbx-a01-002600r03), observation, conditional inputs, joint population of dates and candidates, dependence to preserve and relation to remove. Specify treatment of shared factors, trend, time dependence, breaks, common inputs, missingness, release histories and estimation. Identify which features are conditioned upon and which must be regenerated. Preserve assumptions and challenge their consequences before comparison.

For example, one question may condition on the complete target history and declare the exact joint law of independent balanced alternatives. This permits a finite calculation within that model. A question with correlated peers or overlapping changes needs a different justified law. Shuffling individual months can destroy persistence. Resampling paired histories together can preserve the tested relation.

## 2. Repeat the decisions in order

### LLD-SBX-A01-002620#R02

For each eligible joint panel create a separate reference identity. Recreate precisely the [actual decision procedure](47-LLD-SBX-A01-002570-Search-positions.md#lld-sbx-a01-002570r01) on it. Recompute any data-dependent candidate filter, normalization, cutoff, control choice, model selection, lag family, support, rank, eligibility and stopping choice that the comparison treats as variable. Use the same chronology and feasible information at each selection. Preserve the causal order of adaptive decisions. For fixed choices retain evidence that fixing them is legitimate for this event.

Apply the same [ordering and tail statistic](49-LLD-SBX-A01-002580-Association-order.md#lld-sbx-a01-002580r02) and handling of ties, failures and absence of a winner. Retain the winning statistic, applicable peer, lag, direction and eligibility account as separate outputs. A condition on a particular winner needs the corresponding conditional reference. A test of the panel maximum alone cannot identify that conditional distribution.

## 3. Account for possible outcomes

### LLD-SBX-A01-002620#R03

Distinguish a valid reference state with no eligible winner from a missing result of designated work. For a prespecified test of whether any score reaches a positive observed threshold, a legitimate no-winner case contributes to the population with no exceedance. A failed computation has unknown contribution. Redrawing that panel to guarantee a winner changes the comparison.

Require a complete finite assignment of nonnegative masses summing to one for exact enumeration or qualified, reproducible panel generation for simulation. Count a compressed panel class with its full multiplicity only if every member gives the same answer to the tested event. Preserve any information lost for a different question. Check that the observed statistic is feasible under the representation being compared.

### LLD-SBX-A01-002620#R04

**BOUNDED_OPEN.** Use full enumeration for a small joint support or an admissible simulation on that same question. Bound total panels, within-panel branches, fit evaluations, processing and evidence retention. On a stop keep unfinished panel identities and their possible mass. Retain a descriptive result if the history or null comparison cannot be justified. A changed rule requires a new comparison of observed and reference panels.

## 4. Retain dependence where it matters

### LLD-SBX-A01-002620#V01

Two labelled peers always copy one another. Each has a one-in-ten chance of a perfect absolute match to a fixed target in the stated example. The family probability is one tenth. Treating the two as independent gives 1 − 0.9² = 0.19.

### LLD-SBX-A01-002620#V02

Suppose a rule adds a second lag only when the first magnitude is below 0.8. For a panel beginning at 0.9 the second lag cannot win under that rule. A fixed grid of both lags throughout admits an extra chance. A reference using only the observed winning lag also changes the experiment.
