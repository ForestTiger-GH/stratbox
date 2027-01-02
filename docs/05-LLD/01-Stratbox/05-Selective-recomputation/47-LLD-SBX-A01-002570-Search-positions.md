# LLD-SBX-A01-002570 · Positions, attempts and consumed evidence

**One position can take several attempts. A single completed calculation can also serve more than one position.** This proposed [choice account](../../../02-What/01-Stratbox/03-Operation-contracts/25-Searching-for-related-indicators.md#2-which-choices-count-as-a-search) reconciles [the scope actually examined](../../../03-How/01-Stratbox/01-Discovery-and-preparation/33-Searching-for-related-indicators.md) before any claim of coverage.

[Direct dependencies](48-Search-positions-dependencies.md#lld-sbx-a01-002570) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m02) · [R03](#lld-sbx-a01-002570r03). Determines the status of each comparison and the reconciled population.
- Contributes [ARC-SBX-A01-000160#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000160m01) · [R01](#lld-sbx-a01-002570r01). Establishes the finite position and branch expansion.
- Contributes [ARC-SBX-A01-000140#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01) · [R02](#lld-sbx-a01-002570r02). Supplies actual pair membership and exclusions.
- Contributes [ARC-SBX-A01-000140#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m04) · [R02](#lld-sbx-a01-002570r02). Supplies the measured result or a specific numerical limit.
- Contributes [ARC-SBX-A01-000170#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m01) · [R02](#lld-sbx-a01-002570r02). Accounts for each attempt and any work shared among positions.

## Contents

1. Define a trial position.
2. Account for each attempt.
3. Reconcile the search.
4. Interrupt after four hundred results.

## 1. Define a trial position

### LLD-SBX-A01-002570#I01

**FIXED.** The selection owner identifies the population of statistical choices and tracks which evidence influenced them. The execution owner separately accounts for resources, held attempts and actual work. Repeating an unchanged calculation cannot supply a new independent observation.

### LLD-SBX-A01-002570#R01

Start from the [authorized alternatives](45-LLD-SBX-A01-002560-Search-family.md#lld-sbx-a01-002560r03). Name a position by the target and candidate including issues, direction, transformation on both sides, lag convention and value, window, support policy, control specification, statistic and effective method. Represent the family rule separately with eligibility, ordering, tie, stopping, confirmation and budget terms. Record earlier considered options and data-dependent restrictions, including a plot that motivated a single nominated pair.

For a fixed grid enumerate the Cartesian product only over valid combinations. For an adaptive rule bind a finite decision structure, branch inputs, visit bounds, decisive order and the actual path. Preserve unrealized alternatives apart from the eligible choices on the path actually taken. If the prior search cannot be recovered, mark that limitation before treating a later request as a fixed test.

## 2. Account for each attempt

### LLD-SBX-A01-002570#R02

Create one logical entry per intended position and one actual attempt identity per invocation. Resolve eligible, excluded and unresolved eligibility separately from attempt state. Bind a start or reuse to the exact position and current input revision. At completion check the returned population, settings, numerical evidence and exclusions before accepting it. Preserve an attempt that failed or returned after a stop. A retry does not remove its earlier resource consumption.

At a competing completion apply the predeclared rule for equivalent results. Accept one qualified logical answer. A contradictory second answer reopens agreement if both purport to meet the same deterministic terms. Never keep whichever magnitude is larger. Distinguish a fully evaluated undefined coefficient from an interrupted or failed evaluation.

## 3. Reconcile the search

### LLD-SBX-A01-002570#R03

At the selected cutoff partition by eligibility, then count each known eligible position once as usable, completed without an eligible statistic, failed without a qualifying replacement, running or awaiting work. Keep unresolved custody alongside this disposition. Count attempted positions by the union of logical keys actually attempted. Record all individual attempts, including shared work. Identify updated positions and opportunities from earlier searches separately.

Return the original count, visible exclusion reasons, unresolved eligibility, eligible population, attempted extent, evaluated results and unexamined alternatives with their intersections. Check the partition sums. A comparable-result count cannot stand in for every attempted operation.

### LLD-SBX-A01-002570#R04

**BOUNDED_OPEN.** Use batches or individual evaluation. Bound histories, control fits, candidate grid, simulations, attempts, elapsed time and retained evidence before dispatch. Preserve decisions through interruption within the agreed lifetime. If storage was never commissioned, a lost session can leave the extent unknown. An unsupported reconstruction cannot justify a complete search.

## 4. Interrupt after four hundred results

### LLD-SBX-A01-002570#V01

Eighty candidates at seven offsets give 560 positions. Exclude 35, leave 30 unresolved, evaluate 400 successfully, fail 12 and await 83. The eligible 495 account for the last three groups. The 412 distinct attempted positions leave 125 unresolved decisions or results across the family. Retrying four failures once gives 416 attempts if every other attempt was single and separate.

### LLD-SBX-A01-002570#V02

Adding a second transformation throughout gives 1,120 positions. Obtaining further evidence for the same unchanged calculation is work but does not add a transformation. Choosing the second transformation only for early favourites instead requires the actual adaptive rule and history.
