# LLD-SBX-A01-002490 · From two series to a statistic

**A request to compare levels stays a level question even when their changes tell a different story.** This proposed [statistic order](../../../02-What/01-Stratbox/01-Statistical-objects/46-Correlation-of-levels-changes-and-ranks.md#1-which-two-quantities-move) prepares [a descriptive comparison](../../../03-How/01-Stratbox/04-Integration-and-calculation/47-Calculating-linear-and-rank-correlations.md) on eligible pairs before either coefficient is evaluated.

[Direct dependencies](140-Association-request-dependencies.md#lld-sbx-a01-002490) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m04) · [R03](#lld-sbx-a01-002490r03). Decides which population and measured values define each requested statistic.
- Contributes [ARC-SBX-A01-000010#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000010m02) · [R01](#lld-sbx-a01-002490r01). Supplies the effective measurement and any permitted alternatives.
- Contributes [ARC-SBX-A01-000140#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01) · [R02](#lld-sbx-a01-002490r02). Determines the paired observations available under the chosen transformation.
- Contributes [ARC-SBX-A01-000130#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m02) · [R02](#lld-sbx-a01-002490r02). Establishes the eligible adjustment and its scope.
- Contributes [ARC-SBX-A01-000130#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m03) · [R02](#lld-sbx-a01-002490r02). Qualifies the comparison of adjusted vintages.

## Contents

1. Identify the variables.
2. Materialize one support.
3. Preserve the comparison question.
4. Change only the transformation.

## 1. Identify the variables

### LLD-SBX-A01-002490#I01

**FIXED.** The coefficient owner takes a typed order and a qualified paired population. The selection, use of each period and economic meaning of the inputs remain visible. Successful arithmetic does not authorize an independent confirmation or a predictive claim.

### LLD-SBX-A01-002490#R01

Bind the two quantities and roles, period, scope and frequency, revisions, effective issue cutoff, lag and sign convention, transformation on each side, method, controls, treatment of ties and missing values, minimum usable count, variation requirements, precision, intended claim and audience. Retain whether the question was named in advance, suggested by a plot, selected among tested methods or of unknown provenance.

Assign a distinct comparison identity to each requested statistic and contrast. If both linear and rank results are commissioned, each is due. Identify the primary one only on an applicable prior rule. For this descriptive profile all used occurrences have equal positive weight. A duration-weighted analysis needs its own declared target.

## 2. Materialize one support

### LLD-SBX-A01-002490#R02

Take the [pair dispositions](133-LLD-SBX-A01-002460-Paired-support.md#lld-sbx-a01-002460r02) on the intended measurement basis. For levels keep eligible values as measured in the stated units. For short-term movement require the selected absolute or relative changes on eligible bases. For rates distinguish points from proportional change. For natural log differences require strictly positive endpoint levels and supported ratio evidence on both sides. A failed transformation excludes the whole affected pair. Never subtract one row from the next after dropping missing periods.

Preserve each original target key, both signed values, precision, supporting endpoints, transformation and any unresolved evidence. For an adjusted series require [use-specific review](../05-Selective-recomputation/27-LLD-SBX-A01-002300-Seasonal-verdict.md#lld-sbx-a01-002300r03). For vintage comparison retain the actual revision pair and refit basis. A later fit on the full sample cannot stand for a historically available adjustment.

## 3. Preserve the comparison question

### LLD-SBX-A01-002490#R03

For a comparison of treatments or methods retain both individual populations and any [common target set](133-LLD-SBX-A01-002460-Paired-support.md#lld-sbx-a01-002460r03). Rebuild sample-dependent estimates according to the agreed estimand. Use identical input values and membership for a pure linear versus rank comparison. A separately treated series needs its own exposure and interpretation. Do not select the sample by which statistic looks stronger.

Return the final ordered positions and exclusion account for the admitted scope. If a possible additional pair can change the commissioned complete comparison, leave that answer open. A deliberately narrower result needs a separate scope. Enforce the applicable minimum independently of whether a number can be calculated.

### LLD-SBX-A01-002490#R04

**BOUNDED_OPEN.** The analyst chooses explicit levels or supported changes and one or both descriptive methods. Bound intended arms, prehistory, arithmetic extent and retained evidence. On a changed input, method, right or publication date requalify the affected arms and any joint set. Keep a completed comparison on its own evidence even when another arm fails. Invoking a named coefficient alone grants no permission to screen other indicators.

## 4. Change only the transformation

### LLD-SBX-A01-002490#V01

X = (1, 2, 3, 4) and Y = (2, 4, 6, 8) have a linear coefficient of +1 in levels. Their first differences are constant on both sides, so the change coefficient is undefined. Calling the second result zero loses the distinction.

### LLD-SBX-A01-002490#V02

A rate rises from 2% to 3%. The movement is one percentage point and the relative increase is 50%. The same one-point change from 4% to 5% gives 25%. A series of identical point moves can have varying proportional changes.
