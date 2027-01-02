# LLD-SBX-A01-001940 · Peer eligibility and attainable rank

**One missing peer can leave first place certain and sole leadership uncertain.** This proposed [rank decision](../../../02-What/01-Stratbox/01-Statistical-objects/36-Peer-ranks-and-historical-context.md#1-who-belongs-in-the-comparison) reconstructs [the reference population and exact ties](../../../03-How/01-Stratbox/04-Integration-and-calculation/41-Checking-rank-and-historical-context.md) before allowing a statement about position.

[Direct dependencies](84-Peer-rank-dependencies.md#lld-sbx-a01-001940) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m04) · [R02](#lld-sbx-a01-001940r02). Establishes competition ranks and complete tie sets on the applicable direction.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001940r01). Supplies the applicable peer observations at the common information cutoff.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001940r01). Determines correspondence of actual periods, transformations and peer units.
- Contributes [ARC-SBX-A01-000420#M01](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m01) · [R01](#lld-sbx-a01-001940r01). Assesses the permitted ranking population before ordering.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-001940r04). Controls release of order, ties and recoverable exclusions across responses.

## Contents

1. Establish the eligible peers.
2. Rank supported values.
3. Bound the effect of absent readings.
4. Reopen a changed ranking.

## 1. Identify the comparison

### LLD-SBX-A01-001940#I01

**FIXED.** The context evaluator attaches every rank to its population, direction, time and evidence. The target's own inclusion and the meaning of an omitted peer remain explicit. A rank among eligible observations is a separate assertion from a rank across all intended members.

### LLD-SBX-A01-001940#R01

Freeze the target, period, [selection and information cutoff](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04), revision policy, geographic or business definition, transformation, unit, precision, permitted scope, direction, minimum supporting count and target inclusion. Distinguish the nation, a member, a benchmark and a statistic of the peers. Establish the [membership rule](37-LLD-SBX-A01-001710-Panel-roster.md#lld-sbx-a01-001710r02) independently of supplied values. Resolve effective definitions across changes. Check for duplicate identities and conflicting readings before counting.

For each intended member decide eligibility, confirmed exclusion or unresolved status. Apply the same economic, information and treatment rules. Keep unobserved, invalid, undisclosable and outside the intended set distinct. Resolve the population a reader may use before ranking. Compare the eligible count with the stated minimum. Report insufficient reference size separately from a missing target. An authorized comparison with an external target is an insertion position, with that convention stated.

## 2. Compare the unrounded quantities

### LLD-SBX-A01-001940#R02

For descending rank take one plus the count of eligible values strictly greater than the target. For ascending rank count strictly smaller instead. Use exact supported comparison in the common unit. If the target belongs to the reference set, its self-comparison contributes zero. Preserve all exact equals. No secondary display order can split their rank.

For a complete listing sort from best to worst, grouping equal values. Assign each group one plus the number of members of preceding groups. Use the specified stable order within ties. For the highest k ranks select all members whose rank is at most the positive integer k. A hard row limit that cuts a tie needs an expressly restricted view with its permitted omission account. A complete order costs O(n log(n + 1)) comparisons. A single target needs one pass over the supported peers.

## 3. Bound the missing comparisons

### LLD-SBX-A01-001940#R03

For each feasible joint assignment of membership and measured values enforce eligibility and the minimum size first. Count strict predecessors and retain the equal group separately. With fixed target and independent qualifying ranges a lower rank number is one plus the count necessarily ahead. The upper is one plus the count possibly ahead. Attainment of both bounds needs joint realizability of the respective choices. With a variable target or linked peer values preserve the same target and shared terms in every comparison. Use [joint evidence](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) before asserting an attainable place.

Prove the claimed rank only if every admitted case qualifies and gives it. For sole leadership exclude all ties too. A loose bound can suffice to rule out an unseen rival. Without sufficient grounds keep a named eligible-only result. A display tie, a possible tie and a verified equality have different implications.

### LLD-SBX-A01-001940#R04

**BOUNDED_OPEN.** Use a fixed published reference, the explicitly eligible subset or a separate all-member assessment. Retain the original and revised comparison when a member, price basis, definition, observation, seasonal endpoint, grant or cutoff changes. Recompute affected ranks and ties even if the target stays fixed. Review any exposure through counts, names, order and exclusions across releases before returning the selection.

Bound the roster, comparisons, alternative assignments and tie storage. On interruption retain the inspected scope and any proved bound. Withhold an unrestricted leader until its evidence is complete. A favourite or rank is descriptive and supplies no independent evidence of association.

## 4. Distinguish ranks

### LLD-SBX-A01-001940#V01

For 8%, 5%, 5% and 2% the descending ranks are 1, 2, 2 and 4. The highest two ranks contain three members. At exact readings 5.004% and 4.996%, both can display 5.00% while ranking second and third.

### LLD-SBX-A01-001940#V02

A fifth eligible value bounded strictly below 8% preserves the sole leader. A bound at most 8% preserves first place for the original 8% but permits a tie. A possible 9% leaves overall first place open. The earlier four-member comparison remains reproducible under its own scope.
