# LLD-SBX-A01-000360 · Comparing search decisions

**A search can find more requested items and lead to more wrong actions.** Measure the selected outcome on the original tasks, keeping coverage, clarification, completion and refusal separate.

This proposed catalogue evaluation implements the [quality comparison](../../../02-What/01-Stratbox/05-Product-and-release-obligations/27-Claims-about-search-quality.md#1-what-counts-as-a-successful-task) and [scoring procedure](../../../03-How/01-Stratbox/08-Recipient-verification/23-Assessing-claims-about-search-quality.md) for an ordinary catalogue or an optional suggestion service. It compares specified alternatives under the same evidence boundary.

[Direct dependencies](16-Comparing-search-decisions-dependencies.md#lld-sbx-a01-000360) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000230#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000230m02) · [R03](#lld-sbx-a01-000360r03). Evaluates actual decisions on the original search population and separates coverage, refusal, clarification and completion.
- Contributes [ARC-SBX-A01-000230#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000230m01) · [R02](#lld-sbx-a01-000360r02). Supplies the visible ranked extent and disposition under the original catalogue.
- Contributes [ARC-SBX-A01-000180#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000180m01) · [R01](#lld-sbx-a01-000360r01). Qualifies an independent comparison where a fresh challenge is part of the assessment.

## Contents

1. Establish the questions and admissible responses.
2. Count outcomes without changing populations.
3. Compare costs and limits of reliance.
4. Distinguish the effect of a longer list.

## 1. Set the reference

### LLD-SBX-A01-000360#I01

**FIXED.** The evaluation owner establishes the question population, acceptance rules, action model, weights and losses before observing either ranking. A supplier's examples can inform development. A comparison requiring independent judgment needs separate evidence of actual separation.

### LLD-SBX-A01-000360#R01

Freeze catalogue, period, issue, language, audience, allowed sources, use, scope, known rights, list bound, ranking versions and shared context. Define a finite ordered roster of task occurrences with stratum, admissible complete answer sets of typed identities and roles, legitimate next steps and required clarifications. Include supported single and multiple targets, unsupported, ambiguous, exploratory, misspelled and filtered requests. Distinguish an unsupported question proven within the reference from a question whose truth is unknown. A withheld or unjudged position is retained as such.

Separate development and reserved questions. Record selection, judging party, exposure, shared training examples where known, repeated readers, order, version changes and missing trials. Guard the reserved set from influence on selection. A failed provider call remains in the assigned population. Loss of intended separation narrows the claim. Use a fixed common caller rule for a simulated comparison. A claim about actual readers requires observed actions under a suitable comparison design.

## 2. Score each occurrence

### LLD-SBX-A01-000360#R02

Retain the permitted [actual list and its extent](../01-Issue-and-revision-selection/09-LLD-SBX-A01-000320-Visible-catalogue.md#lld-sbx-a01-000320r04). For a bound k on distinct entries take the first k distinct scoped identities in order, preserving original positions and repeats as evidence. Verify the advertised bound separately. Resolve each proposed answer on the task's issue, restrictions and exact roles. For a positive reference with at least one allowed complete set, a hit requires one eligible requested member. Complete coverage requires at least one complete permitted set within the bound. Count a task once per measure regardless of how many answers satisfy it.

Record the actual selection and downstream action separately. Mark a selection qualified only if the approved answer satisfies the whole request under the effective conditions. Count an incorrect attempted action on any forbidden, unsupported or incomplete action. Count completed tasks once on evidence of the required supported outcome. An offered action, shown list or unanswered question alone cannot establish completion. Keep wrong attempts even for a subsequently recovered task.

### LLD-SBX-A01-000360#R03

For each metric retain numerator, denominator, unit, unresolved observations and exclusions. Use exact integer counts and compare ratios by cross multiplication on positive denominators. A zero denominator leaves the fraction undefined. For each fixed binary population of size n with s established successes and u unresolved outcomes the possible fraction lies from s/n to (s + u)/n. Expose that range separately from a fraction over decided cases. If population membership itself is unknown, withhold the exact population rate.

| Claim | Denominator |
| --- | --- |
| Any hit or complete set | Supported positive tasks |
| Completed work | All assigned tasks for which completion is defined |
| Wrong action | All actual attempts, including unsuccessful ones |
| Resolved clarification | Tasks needing a material distinction |
| Unsupported tasks correctly declined | Tasks established as unsupported |
| Justified refusals | All refusals |

Keep unresolved corrections, materially useful questions, repeated or unnecessary prompts, abandonments and time separately. An empty first page or inability to read a source supplies no exhaustive refusal. In an interaction count each attempt once, even when it violates several requirements.

## 3. Decide the permissible claim

### LLD-SBX-A01-000360#R04

**BOUNDED_OPEN.** Use paired controlled questions or a declared reader comparison with supported assignment and exposure evidence. Retain the paired transitions as well as marginal rates. Report stratum results and the agreed mixture. If stated task weights apply, use the same nonnegative weights on both sides and disclose unsupported strata. A service log reflecting one ranking cannot supply counterfactual reader actions under another.

Compare gains and losses in the same declared unit. Include eligible changes in maintenance, wait, review, recovery and authorized exposure costs. Reject any option that violates a required permission or disclosure boundary irrespective of its score. Preserve ties and sensitivity to uncertain inputs. Reopen after changed questions, action model, feature bundle, rights or catalogue.

For a finite roster use a keyed position index for each returned list and test each reference member once per allowed set. Bound list length, number of alternatives, retries and evidence retention. Count the total entries and reference memberships inspected, plus actual comparison and service expenses. On interruption retain unmatched tasks in the account. Release only the permitted evaluation, never a restricted prompt or result.

## 4. Distinguishing checks

### LLD-SBX-A01-000360#V01

Let the five reference sets be A, B, C, both A and D, and unsupported. A simulated reader acts only on a singleton. Compare lists A, B, empty, (A, D), empty against A, B, C, A, A. Hits rise from 3/4 to 4/4. Both offers cover 3/4 completely. The fourth task loses coverage while the third gains it. Wrong actions move from 0/2 to 2/5. With one unit for each correct act and cost c per error, the net change before other costs is 1 − 2c. A cost of one half gives a tie. Above one half the wider offer loses.

### LLD-SBX-A01-000360#V02

Decline all five tasks. Unsupported coverage by correct refusals is 1/1, justified refusals are 1/5 and the wrong-action rate has zero attempts. Change the single unsupported reference to unresolved. Withdraw both exact refusal fractions until the reference can be established. A newly returned C on the wrong issue cannot restore a valid hit.
