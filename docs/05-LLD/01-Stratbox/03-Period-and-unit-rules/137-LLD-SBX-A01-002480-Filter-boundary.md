# LLD-SBX-A01-002480 · Filter support across a time split

**A split between dates 96 and 97 can still share date 96.** This proposed [support check](../../../02-What/01-Stratbox/01-Statistical-objects/48-Lead-lag-and-release-time.md#3-does-the-preferred-lag-survive-challenge) follows every transformation in a [shifted comparison](../../../03-How/01-Stratbox/04-Integration-and-calculation/49-Checking-lags-against-release-time.md) to its actual source observations and fitting decisions.

[Direct dependencies](138-Filter-boundary-dependencies.md#lld-sbx-a01-002480) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01) · [R02](#lld-sbx-a01-002480r02). Resolves the history, operator and losses behind each filtered pair.
- Contributes [ARC-SBX-A01-000150#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000150m01) · [R02](#lld-sbx-a01-002480r02). Identifies fitted input terms and their training evidence.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-002480r02). Qualifies the compared time grid and transformation scope.

## Contents

1. Expand both histories.
2. Apply an input filter.
3. Assess separation and changes.
4. Inspect the two sides of a boundary.

## 1. Expand both histories

### LLD-SBX-A01-002480#I01

**FIXED.** The pair owner establishes what each comparison consumed. The fit owner establishes estimated filter terms. A repetition validates an unused-period claim only under the separate confirmation conditions for that claim. Nonoverlapping printed ranges are insufficient.

### LLD-SBX-A01-002480#R01

Take the target blocks, series, chosen transformation in each block, calendar and [lag rule](135-LLD-SBX-A01-002470-Effective-lead.md#lld-sbx-a01-002470r01). For each target identify the exact observations on each side including preceding bases, centred smoothing terms, imputations, seasonal estimation, parameter selection, tuning and carried state. Associate every learned choice with its evidence period and issue. Include earlier material consulted to choose a lag. Trace shared inputs beyond distinct column labels.

Keep support for original measurements, transformed values, learned choices and outcomes as separate sets. Resolve aliases before testing intersection. If a necessary history is unavailable, mark the separation assessment open. A known positive overlap can already refute a claim of disjoint inputs.

## 2. Apply an input filter

### LLD-SBX-A01-002480#R02

For prewhitening identify the input series, input model, training material, terms actually retained, filter direction, common time grid, treatment of deterministic terms and startup rule. Qualify estimated terms at the intended decision date. Under a finite linear filter with coefficients b at offsets j, output at t is the sum of b(j) times the eligible value at t − j. Apply that same operator to the response on its corresponding timeline before shifting the two filtered histories. A missing required position loses that output.

For a supported recurrence additionally require its prescribed initial state, history, order and verified finite evaluation range. Carry the history behind that state. Without a supported initialization or restart, keep later dependent output unresolved. Removing a different estimated pattern from the response creates another question. Retain the unfiltered comparison on its own support.

## 3. Assess separation and changes

### LLD-SBX-A01-002480#R03

Compare blocks using the actual dependencies and [origin evidence](135-LLD-SBX-A01-002470-Effective-lead.md#lld-sbx-a01-002470r02). Identify direct measurement overlap, overlapping innovations or intervals, shared parameter estimates, choices informed by both blocks and known persistence. To exclude cross-boundary use before evaluating a reserved block, trim the affected positions by the prespecified rule or use a genuinely eligible training and evaluation procedure. Recompute the roster and control support afterward. Never relabel a used selection period as unseen.

A predeclared model fixed on the training block can be appropriate for a forward test with independent outcomes. Report its common estimation evidence even when using it is permissible. Disjoint raw measurements alone cannot resolve dependence across time.

### LLD-SBX-A01-002480#R04

**BOUNDED_OPEN.** Keep original histories or add a specified filter with its evidence and limitations. Bound training, coefficients, prehistory, evaluations and state size. A change of operator, cutoff or fitted edition invalidates derived uses even when the displayed lag survives. On interruption preserve only complete positions and known losses. Recheck assumptions before describing timing, stability or prediction.

## 4. Inspect the two sides of a boundary

### LLD-SBX-A01-002480#V01

With target ends 7–96 and 103–144 and lags 0–6, the earliest later X is 97. Its first difference needs 96. To exclude that base with all seven lags, start the later targets at 104. A two-period difference needs 95 at the original boundary and moves the earliest eligible common target to 105.

### LLD-SBX-A01-002480#V02

For X = (1, 3, 6) and Y = (2, 5, 9), first differences give (2, 3) and (3, 4). Filtering Y as current less twice previous gives (1, −1). The coefficient changes from +1 to −1 on the same two dates. Both magnitudes are forced by two varying pairs.
