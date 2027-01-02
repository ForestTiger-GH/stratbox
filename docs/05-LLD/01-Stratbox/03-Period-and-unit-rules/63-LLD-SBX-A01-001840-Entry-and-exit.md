# LLD-SBX-A01-001840 · Entry, exit and missing rates

**An entrant can have a measured effect on the final mean without an observed earlier rate.** This proposed [entry and exit decision](../../../02-What/01-Stratbox/01-Statistical-objects/31-Changes-in-a-weighted-mean.md#4-what-if-the-groups-changed) follows the [continuing population](../../../03-How/01-Stratbox/04-Integration-and-calculation/37-Separating-rate-and-composition-effects.md) and distinguishes that calculation from a hypothetical all-group substitution.

[Direct dependencies](64-Entry-and-exit-dependencies.md#lld-sbx-a01-001840) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R03](#lld-sbx-a01-001840r03). Isolates entry, exit and continuing movement on the supported sets.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001840r01). Matches actual dated membership and economic grouping.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-001840r04). Reviews exposure across the proposed conditional statements.

## Contents

1. Resolve continuing business.
2. Isolate exits and entries.
3. Limit a hypothetical rate.
4. Test dependence on a missing value.

## 1. Identify who remains

### LLD-SBX-A01-001840#I01

**FIXED.** The contribution evaluator treats a measured absence of exposure, unknown participation and a missing rate as different facts. A group can enter the positive-weight population even when its label has always been present.

### LLD-SBX-A01-001840#R01

Freeze both inventories, eligible economic activity, assignment rule, grouping resolution, issue, cutoff and the authorized comparison. Match true positions across the two dates. Resolve any splits or mergers to a common disjoint basis only with evidence for the exposures and sufficient rate totals. If that cannot be done, retain the separate populations and restrict the attribution.

For each matched identity check each [exposure state](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r02). Put positive on both sides in C, positive only earlier with proved later zero in X, positive only later with proved earlier zero in E. Keep proved double zeros separately. For a structural absence require the effective roster and evidence of exclusion from the actual business at that date. A blank cell, omission from a short list or absent report supplies no zero. Unknown membership leaves affected sets unresolved.

## 2. Compare the continuing groups

### LLD-SBX-A01-001840#R02

Reconstruct the full earlier and later means A and B on their respective qualified positive totals. On C alone calculate C0 and C1 using rates and exposures on their own dates, normalizing each by its own strictly positive continuing total. Verify coverage of earlier positives by C and X and later positives by C and E. If there are no continuing positives, retain the full endpoints where available and return no continuing comparison or bridge through an empty mean.

### LLD-SBX-A01-001840#R03

On supported terms assign C0 − A to exit, C1 − C0 to continuing movement and B − C1 to entry. Check their sum against B − A. Resolve any [requested split of continuing movement](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r03) on the two normalized continuing portfolios alone. Use either that movement or its components in the grand sum. With no exits the first step is exactly zero. With no entries the final step is zero. Show changes of membership even when the corresponding effect is zero.

## 3. Bound a different question

### LLD-SBX-A01-001840#R04

**BOUNDED_OPEN.** A separate all-group calculation can admit a stated hypothetical earlier entrant rate z. Require an admissible convention, group, units, range or fixed value, dependence on other assumptions and authority to use the hypothetical. An entrant's actual later rate remains a different operand. Check missing later rates of exiting groups in the same way. Leave each unsupported substitution open.

At fixed exact weights each crossed mean is affine in the assumed rates. Collect repeated uses of each unknown into one coefficient. For a closed interval and one unknown evaluate both endpoints. For an independent box use the minimizing and maximizing endpoints by coefficient sign. For dependent alternatives require their actual joint support. Keep the weight effect paired with the same choices as the rate effect. Opposite endpoints of two separate ranges can describe incompatible portfolios.

Bound roster, partitions, arithmetic and assumptions. Return actual endpoints, continuing support, separate effects, any conditional function and its limits. A stop or a newly missing weight leaves the dependent allocation open. Preserve assumptions on replay and reassess disclosure before revealing results from which an assumed or protected rate can be recovered.

## 4. Change only the evidence

### LLD-SBX-A01-001840#V01

An earlier portfolio at 4.6% retains both groups. Their later mean is 8.4%. Add a group at 6% with one fifth of final exposure. The full mean is 7.92%. Continuing movement contributes +3.8 points and entry −0.48. Replace proved earlier absence by an unresolved earlier report. The later mean survives while the entry classification loses its basis.

### LLD-SBX-A01-001840#V02

For the same example let later rates at original weights give 3.6% and earlier continuing rates at later continuing weights give 9.4%. Under the all-group hypothesis the other intermediate mean is 7.52 + 0.2z percent. Equal orders give rate −0.3 − 0.1z points. At z = 4 the paired effects are (−0.7, +4.02). At z = 10 they are (−1.3, +4.62). Pairing −1.3 with +4.02 fails the measured +3.32.
