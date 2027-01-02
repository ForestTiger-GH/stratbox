# LLD-SBX-A01-002690 · Feasible rivals for a prediction

**A forecast can beat a simple baseline without showing that one extra indicator helped.** This proposed [prediction comparison](../../../02-What/01-Stratbox/01-Statistical-objects/50-Predictive-value-against-a-baseline.md#1-which-decision-is-being-evaluated) fixes [the attainable alternatives](../../../03-How/01-Stratbox/04-Integration-and-calculation/50-Comparing-predictions-with-a-feasible-baseline.md) before inspecting the outcomes.

[Direct dependencies](72-Feasible-rival-dependencies.md#lld-sbx-a01-002690) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m03) · [R02](#lld-sbx-a01-002690r02). Determines which available rival can support the proposed interpretation.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-002690r01). Supplies the identified release and historical cut for the comparison.
- Contributes [ARC-SBX-A01-000150#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000150m02) · [R03](#lld-sbx-a01-002690r03). Establishes the fitted procedures and their qualified evaluation populations.

## Contents

1. Specify a decision.
2. Identify the feasible baseline.
3. Isolate the additional information.
4. Change the rival.

## 1. Specify a decision

### LLD-SBX-A01-002690#I01

**FIXED.** The comparison owner defines the decision and the supported interpretation. The projection owner establishes each fitted prediction and its eligible evidence. An analytical comparison neither creates an issued forecast nor substitutes for approval.

### LLD-SBX-A01-002690#R01

Bind the decision population, participant, target definition, economic perimeter, unit and scale, reference time or interval, release to predict, outcome selection policy, information cutoff at each origin, decision deadline and horizon measured on its declared calendar. Identify a strict or inclusive deadline and the event by which the output must be usable. Anticipation additionally requires actual precedence over the intended release.

Freeze before inspection the comparison arms, permitted inputs and refits, history, weighting, loss function and its unit, direction, missing result and fallback policy, assessment dates and material improvement required. Distinguish the first published value, a specified later vintage and an eventually revised reading. If finality has no observable definition, name an actual evaluation cut. An unanswered choice leaves dependent ranking unavailable.

## 2. Identify the feasible baseline

### LLD-SBX-A01-002690#R02

For a persistence reference choose the latest earlier eligible target satisfying the same definition and [specified age and availability rules](../03-Period-and-unit-rules/05-LLD-SBX-A01-001550-Close-evidence.md#lld-sbx-a01-001550r02) at each decision. Verify the reference could be produced and used by that deadline. Evidence of a later release for an earlier period cannot fill an origin. An unobservable reference is an outstanding comparison position.

For a seasonal reference choose the corresponding eligible earlier period under the declared calendar. For another procedure identify its actual computation, fitting, input rights, readiness and history. Preserve a specified simple reference even when a more sophisticated rival is the primary one. A perfect hindsight series cannot serve as the operational alternative.

## 3. Isolate the additional information

### LLD-SBX-A01-002690#R03

For incremental value compare a specified procedure on its permitted information with the same procedure after adding the nominated indicator and its necessary treatment. Retain the same target, horizon, coverage requirements, method family, adjustment, evaluation policy, information rules and selection policy. Permit coefficients and estimates to respond as required by the agreed refit. State any change to training support caused by the new input.

Where possible add a matched training comparison to isolate that support change. If another model, audience, cutoff or decision basis changes, report the comparison of the actual strategies and restrict attribution accordingly. A more accurate procedure on different dates alone does not establish a gain due to the extra indicator.

### LLD-SBX-A01-002690#R04

**BOUNDED_OPEN.** Use the specified reference and one or more eligible rivals under prior authorization. Bound origins, alternatives, history, refits and retained evidence. If references, settings or timing change after seeing results preserve the original specification and mark selection on the observed period. Reopen only on an identified new comparison. No inspection authorizes issue, contact or a changed reviewed forecast.

## 4. Change the rival

### LLD-SBX-A01-002690#V01

A target value of 100 was available on 1 March. A newer observation of 108 appeared on 7 March and the decision was due on 5 March. On a valid latest-available rule use 100. Using 108 tests a different information basis.

### LLD-SBX-A01-002690#V02

A procedure adding one factor and changing the training window from five years to two beats the earlier reference. A two-year fit without the factor is needed for a direct contrast within that shorter window. The observed strategy gain alone cannot allocate the effect.
