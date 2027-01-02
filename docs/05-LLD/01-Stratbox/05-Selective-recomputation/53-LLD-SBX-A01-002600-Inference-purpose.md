# LLD-SBX-A01-002600 · Which error does a comparison measure

**Detecting a relationship somewhere in a panel can leave the chosen peer, lag and sign in doubt.** This proposed [error decision](../../../02-What/01-Stratbox/01-Statistical-objects/49-Uncertainty-after-a-search.md#1-which-event-needs-a-probability) fixes [the event under assessment](../../../03-How/01-Stratbox/08-Recipient-verification/19-Checking-uncertainty-after-a-search.md) before choosing an experiment or reading a probability.

[Direct dependencies](54-Inference-purpose-dependencies.md#lld-sbx-a01-002600) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M06](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m06) · [R03](#lld-sbx-a01-002600r03). Determines which uncertainty statement the available assumptions can support.
- Contributes [ARC-SBX-A01-000140#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m04) · [R01](#lld-sbx-a01-002600r01). Supplies the observed statistic and its declared scope.
- Contributes [ARC-SBX-A01-000140#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m02) · [R02](#lld-sbx-a01-002600r02). Establishes the choices and attempted alternatives under selection.

## Contents

1. Specify the event.
2. Recover the effective alternatives.
3. Decide which evidence applies.
4. Keep detection separate from attribution.

## 1. Specify the event

### LLD-SBX-A01-002600#I01

**FIXED.** The uncertainty owner establishes the precise claim, admissible assumptions and scope of each assessment. The selection owner supplies what actually influenced the choice. A numerical coefficient or an interval on one prespecified pair cannot discharge an assessment of an inspected family.

### LLD-SBX-A01-002600#R01

Take the target population and period, actual measurement, statistic, selection history, support, one-sided or two-sided alternative, comparison order, decision threshold and inclusions, intended audience, evidence date and intended repetition. Identify the random inputs, what is conditioned upon, the applicable dependence and missingness assumptions and the basis for using the proposed reference.

| Requested protection | Event or quantity to assess |
| --- | --- |
| Precision of a fixed estimate | Coverage of a named parameter by the specified interval procedure |
| Test for one fixed pair | A statistic at least as adverse under its stated null |
| Search across alternative peers and lags | The outcome after all choices under the agreed absence of a relationship |
| Any false statement | At least one rejection of a true null among the stated decisions |
| Expected false share | Expectation of the false fraction under the full discovery procedure |

Define an error of identity, timing or direction separately if that is the intended claim. State when no result is reported and whether that is scored.

## 2. Recover the effective alternatives

### LLD-SBX-A01-002600#R02

Recover [the effective family](47-LLD-SBX-A01-002570-Search-positions.md#lld-sbx-a01-002570r01) including visible and discarded trials, transformation choices, support, earlier plots, windows, eligibility decisions, failures, reinspection, stopping and tie preferences. Match the retained statistic and actual support to it. An inspection that changed the announced question belongs in this history. If a necessary choice cannot be recovered, withhold any assessment that depends upon it.

For a positive-only prespecified question the signed upper tail may apply. If either sign could have won by absolute magnitude, keep that same comparison in the reference experiment. A positive realized sign supplies no grounds to halve the tail.

## 3. Decide which evidence applies

### LLD-SBX-A01-002600#R03

Require a reviewable mapping from each random choice to its allowed states, joint law or justified sampling procedure and resulting comparison. Identify the data owner for actual evidence and the analyst responsible for the model assumptions. Document what would invalidate the comparison, including changes in control selection, shared variation, publication timing and stopping.

Return one disposition per commissioned event. Distinguish supported conditional assessment, sensitivity only, unassessed premise, invalid reference and incomplete execution. Keep any qualified [descriptive statistic](../03-Period-and-unit-rules/141-LLD-SBX-A01-002500-Linear-association.md#lld-sbx-a01-002500r03) separate. A failed assessment does not change the observed input history.

### LLD-SBX-A01-002600#R04

**BOUNDED_OPEN.** Use a specified exact experiment or an admissible simulation when it addresses the same event. Limit model variants, corroborating reads, draws, storage and inspection time. Record any alternatives tried after seeing probabilities. An exhausted or unreviewable comparison supplies no favourable default. Reopen when the decision or evidence population changes.

## 4. Keep detection separate from attribution

### LLD-SBX-A01-002600#V01

Two possible peers compete. The first carries a real effect but a larger observed value occurs on the second, unaffected peer. A correct statement that some relationship exists can coincide with a wrong identification. Reject transferring an all-null decision to the truth of the selected name.

### LLD-SBX-A01-002600#V02

A reader first compares both signs across seven offsets then retains the largest positive entry by absolute value. A reference built on that single positive offset misses six competing positions and the other sign. A signed test remains possible for a separately specified prior question.
