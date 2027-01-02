# LLD-SBX-A01-000260 · Resource reservation and actual consumption

**Reserve against every applicable limit before consuming the resource.** Two callers can both see one exchange left. Only one can take it. A completed calculation may still hold the input, temporary space and a release obligation.

This proposed supervisor decision applies the [work accounting procedure](../../../03-How/01-Stratbox/05-Execution-and-evidence/17-Bounding-work-and-measuring-resource-use.md) to direct and application-managed execution. A planning estimate, a measured quantity and an enforceable maximum have different consequences.

[Direct dependencies](22-Execution-capacity-dependencies.md#lld-sbx-a01-000260) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000170#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m01) · [R02](#lld-sbx-a01-000260r02). Owns reservations, actual charges and admission of bounded physical work for each participating logical occurrence.
- Contributes [ARC-SBX-A01-000570#M02](../../../04-Architecture/06-Plugins/03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000570m02) · [R03](#lld-sbx-a01-000260r03). Enforces the supplier's joint capacity for a selected service reservation.
- Contributes [ARC-SBX-A01-000170#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m02) · [R04](#lld-sbx-a01-000260r04). Preserves outstanding obligations and release duties on a failed or withdrawn use.
- Contributes [ARC-SBX-A01-000170#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m03) · [R05](#lld-sbx-a01-000260r05). Derives attributable progress from the charged and qualified occurrences.

## Contents

1. Bind resource terms to their actual scope.
2. Check the joint occupancy and charge a physical attempt.
3. Reconcile return, cancellation and reporting.
4. Test capacity races and limits.

## 1. Bind the limits

### LLD-SBX-A01-000260#I01

**FIXED.** The execution supervisor controls admission of the physical step. Each actual resource owner enforces its own effective claim. A logical result can refer to shared work, while a physical exchange is incurred once at its actual boundary. Record both. The authorized charging rule determines attribution to individual callers.

### LLD-SBX-A01-000260#R01

For each limit bind owner, governed operation, consuming scope, unit, countable event, start, end, reset, amount, hard or advisory status and treatment of outstanding reservations. Keep provider, operation, caller and workspace budgets simultaneously. A narrower limit always applies within its own scope. Do not compare unlike units or replace one resource by another without an explicit exchange rule.

| Resource | Required account |
| --- | --- |
| Nonrenewable allowance | Charged effort including failures, unused outstanding reservations and remaining balance |
| Concurrent occupancy | Actual live holdings plus unconsumed reservations over overlapping lifetimes, per independent resource |
| Time-window allowance | Charged events and reservations in each applicable fixed or moving window under the agreed clock |
| Deadline | Original start, last acceptable event, equality rule, required downstream time and outstanding work |
| Storage and data | Compressed bytes, expanded bodies, temporary copies and retained material with their separately promised limits |

Classify each demand as known, safely bounded, estimated, growing or unknown. Include preparation, checks, nested work, retry, evidence, cleanup and settlement. A hard ceiling requires a proven upper bound or a safe incremental stop before exceeding it. Refuse an unsupported guarantee. A retry or reopening a view cannot restore already consumed allowance.

## 2. Establish that the next step fits

### LLD-SBX-A01-000260#R02

For each resource with ceiling C, charged or occupied amount U, outstanding **unused** reservations R and proposed additional demand D in the same scope, require U + R + D ≤ C. When converting a previously reserved part to actual use, move it from R to U once. Do not count it twice. Perform this check on every applicable interval. A retained input remains live until actual release. For adjacent half-open intervals an established release at time t precedes new occupancy starting at t. An unproved release still counts.

For a proposed schedule sweep acquisition, conversion, expiry and release boundaries in effective order, tracking peak use and every countable exchange. Check rate windows at each possible increase and governing reset. Require the complete eligible span of an indivisible operation. An individually oversized member cannot be fixed by waiting. A simultaneous excess can be resolved by sequencing only when all lifetimes, ordering and deadlines permit. Unknown expansion needs a proven bounded reader or refusal.

### LLD-SBX-A01-000260#R03

For execution require the [jointly eligible plan](19-LLD-SBX-A01-000250-Feasible-plan-selection.md#lld-sbx-a01-000250r02) where planning applies. Bind each reservation to the attempt, owner, scope, exact quantity and effective validity. Serialize comparison and reservation at the responsible resource. For several owners acquire provisional holds in a stable owner and resource order, bounded by the request. Start only with all holds valid for the needed operation. On failure release unused holds with evidence. Count an uncertain hold until confirmed release or enforceable expiry. If concerted validity is unavailable, refuse the affected joint guarantee.

Recheck the attempt and authority before actual consumption. Require that a revoked or expired reservation cannot be used by a delayed actor. Charge external contact according to the agreed event, including internal repeats. Before another potentially chargeable contact preserve capacity for any unresolved prior one. An operation without a safe stop or sufficient reservation cannot begin on a hard limit. A provisional hold does not attach a consumer. Keep it provisional through the supervisor's effective check. Only then may the bound attempt consume it. Admit each irreversible effect separately at its owner.

**BOUNDED_OPEN.** The operator may reserve a conservative maximum or use incremental admission with these same checks and a supported stopping point. A bounded read must account for temporary expansion before it occurs. Cancel or wait only within the reviewed terms. A lost state cannot be treated as zero use. Recovery needs the surviving reservation and charge history or a hold on dependent work.

## 3. Reconcile actual work

### LLD-SBX-A01-000260#R04

Associate each expected occurrence with the qualifying physical attempt or observed reason it was skipped, failed or remains open. For a late consumer require the [accepted attachment](11-LLD-SBX-A01-000190-Reuse-and-live-sharing.md#lld-sbx-a01-000190r05) before attributing any use to it. On withdrawal reconcile [remaining work and release duties](../06-Edition-commit-and-recovery/05-LLD-SBX-A01-000280-Withdrawal-and-surviving-work.md#lld-sbx-a01-000280r03) against the same generation. Count distinct requests, actual exchanges, responses, bytes, validations and local reuse separately. One denial reused by two dependents is still one refusal. A borrowed reader still needs release after its last use. Keep the promised order and disclosure limits of every dependent output.

Apply the appropriate subject decision for each selected operation. The [port role](01-LLD-SBX-A01-000120-Statistical-route-admission.md#lld-sbx-a01-000120r02) determines which return can serve a consumer. The subject owner decides its qualifications. Use the actual observation, supported contribution, admission or disposition for that step. A required independent act needs its own physical evidence. An attempted change with missing confirmation keeps its own history even if another output succeeds. A worker cannot publish an edition, change a forecast or mark a recipient reached by completing a calculation. Stop at an unresolved controlling requirement. Return actual, estimated, unobservable, restricted and outstanding work separately. A measured zero requires a completed observation of that quantity.

### LLD-SBX-A01-000260#R05

Use a stated denominator and unit for progress. Completing three named actions can leave an inventory of files unfinished. Keep admission, queue, running work, retention and recipient confirmation separate. For each timing record include the clock basis, inclusion of wait intervals, observed start, end and the promised milestone. Distinguish handler time, elapsed time, peaks and cumulative charge. A lifetime peak already attained before observation cannot measure this run's smaller peak.

Compare savings only under the same service, coverage, evidence, rights, initial conditions, environment and measurement boundary. Report previous expenditure, avoided work and concurrent use by others separately. A refusal cannot be priced as a faster completed answer.

For b occupancy boundaries, sorting costs O(b log(b + 2)) comparisons. An ordered sweep uses one visit per boundary for each applicable account. Charge evidence retrieval, moving-window evaluation and actual domain work separately. Bound the number of provisional attempts, elapsed waiting and outstanding holds. On exhaustion report the affected obligation and remaining custody. The limit can stop execution without resolving outside effects.

## 4. Distinguishing checks

### LLD-SBX-A01-000260#V01

At 128 MiB of simultaneous input bodies, 70 plus 58 fits, 70 plus 60 exceeds the ceiling and an indivisible 150 cannot fit alone. A first job ending while retaining its 70 does not free the space. With two calls spent under a limit of three, race two one-call reservations. Only one can succeed until its unused reservation is positively released. If it was consumed, neither can spend a fourth call.

### LLD-SBX-A01-000260#V02

Handlers occupying [0, 4) and [1, 5) seconds consume eight handler-seconds in five elapsed seconds. A third checking [2, 3) raises the effort to nine without changing the end. Recipient confirmation at 7 defines another elapsed measure. Collapse the three clocks into one and the account fails.
