# LLD-SBX-A01-000830 · Office snapshots and network change

**Select each day on its own evidence before calculating the change.** This proposed [snapshot rule](../../../02-What/01-Stratbox/02-Publisher-coverage/05-Bank-of-Russia-office-counts.md#5-a-nearby-observation) distinguishes the requested day, actual observation, display label and [network being compared](../../../02-What/01-Stratbox/01-Statistical-objects/02-Office-network-change-and-density.md#1-which-network). Use it for [office network changes](../../../03-How/01-Stratbox/04-Integration-and-calculation/11-Calculating-office-network-change-and-density.md) in a direct answer, notebook or application.

[Direct dependencies](24-Office-comparison-dependencies.md#lld-sbx-a01-000830) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R02](#lld-sbx-a01-000830r02). Selects the supported day under the stated directional preference.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-000830r01). Qualifies actual releases and surviving alternatives.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-000830r03). Tests comparability across the two selected populations.

## Contents

1. Filter observations at the correct cutoff.
2. Select by direction and distance.
3. Resolve the population on both sides.
4. Calculate the permitted difference.

## 1. Freeze the observation rule

### LLD-SBX-A01-000830#I01

**FIXED.** The banking source owner returns the selected day, rationale and qualifications for each endpoint. Keep a gap on the exact series even when a retrospective comparison succeeds. A date chosen here cannot supply the January observation required for [stationary density](25-LLD-SBX-A01-000840-Office-density.md#lld-sbx-a01-000840r01).

### LLD-SBX-A01-000830#R01

For each endpoint bind the requested day D, civil calendar, time zone for captures, assignment, institution or territorial population, quantity, class definition, eligible issues, revision order, required knowledge event and cutoff. Compare captures as captures and official dates as official dates. Require [the corresponding observation role](21-LLD-SBX-A01-000820-Office-counts.md#lld-sbx-a01-000820r01), a supported actual day and [a qualified count](21-LLD-SBX-A01-000820-Office-counts.md#lld-sbx-a01-000820r03). Keep excluded items with the grounds. A day label on a later supplied file cannot prove a historical capture.

Apply [the cutoff](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02) to candidate evidence, selection controls and comparison rules. Exclude events established too late. Keep open any uncertainty that could change the winner. A latest permitted reconstruction today answers a separate question.

## 2. Choose a day

### LLD-SBX-A01-000830#R02

**BOUNDED_OPEN.** Exact is the choice in the absence of agreed substitution terms. For retrospective use require a nonnegative maximum past age A in calendar days or an explicit unlimited past. Forbid forward selection unless authorized. If authorized set F to the smaller of seven calendar days and any tighter agreed limit. With forward selection forbidden use zero.

For every eligible actual day d take the signed calendar distance h = d − D. Compare the following ranks lexicographically with smaller first.

| Condition | Rank |
| --- | --- |
| h = 0 | (0, 0) |
| Retrospective and 0 < −h ≤ A | (1, −h) |
| Retrospective and 0 < h ≤ F | (2, h) |

Exclude every other offset. Keep all occurrences tied at the best rank. Apply the [authorized issue decision](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04) there. Preserve contested ties at that rank. Never bypass an unresolved first choice by picking an inferior date. If nothing qualifies distinguish a confirmed gap from incomplete coverage. Return D, d, direction, distance, limits, actual eligible reading, control extent and the reason for substitution.

Use one pass over the bounded candidate population with storage for the best bucket and evidence needed for exclusions. Bound issue comparisons separately. On interruption require proof that any remaining candidate cannot precede, tie or invalidate the selected reading. Otherwise withhold selection. Revalidate the basis before returning a current result.

## 3. Establish what changed

### LLD-SBX-A01-000830#R03

For both selected counts recover source issues, actual days, unit, material definition, method, population and [boundary history](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r04). Resolve identity through transfers, divisions and mergers on both sides. For a fixed group enumerate every predecessor, entrant, exit and overlap. Require complete disjoint membership in the stated common scope. For a changing roster label both memberships. A matching name or registration today cannot prove continuity. Keep usable published levels if the requested comparison fails.

Compare the actual endpoint order. For a time change require strictly ordered distinct actual days on a [compatible time basis](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r02). Coincident substituted readings can describe the same snapshot at both labels. They cannot establish zero movement between the requested days. For different issues at a single native day return a revision comparison on a qualified common basis. For reversed actual days hold the requested forward change.

### LLD-SBX-A01-000830#R04

For exact comparable integer counts x and y compute y − x in offices. With x positive use 100(y − x)/x percent and the [exact fraction and rounding rule](25-LLD-SBX-A01-000840-Office-density.md#lld-sbx-a01-000840r03). With x zero retain the absolute result and withhold the percent. A missing operand cannot establish either. Gross openings and closures require independent event histories that distinguish reclassification and transfer. On revised inputs [revisit dependent uses](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) while preserving the original comparison.

### LLD-SBX-A01-000830#V01

For 31 October choose 28 October over 1 November if both qualify and A is three. With A equal to two, only the latter can qualify from this pair. With no predecessor, 7 November qualifies at F equal to seven and 8 November fails. An unresolved contest on 28 October at A equal to three blocks a switch to 1 November.

### LLD-SBX-A01-000830#V02

One bank goes from 20 to 22 and another from 12 to 10 on a transfer of two offices. The first gains two or 10 percent. The group stays at 32. Without event evidence even the first bank's +2 fits two openings and no closures or five openings and three closures. If two requested dates select the same capture of 22, report one actual observation.
