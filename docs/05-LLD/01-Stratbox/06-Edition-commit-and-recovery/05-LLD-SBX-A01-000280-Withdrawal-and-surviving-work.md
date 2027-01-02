# LLD-SBX-A01-000280 · Withdrawal and surviving work

**A stop applies to the named use.** Ending one reader's interest can leave a second reader active, a write undecided and a resource still on loan. Report all four outcomes independently.

This proposed execution decision implements the [partial result contract](../../../02-What/01-Stratbox/03-Operation-contracts/13-Partial-results-and-withdrawal.md#1-can-i-use-anything) and [withdrawal procedure](../../../03-How/01-Stratbox/05-Execution-and-evidence/19-Withdrawing-work-and-recovering-partial-results.md). It covers the supervisor's work on a direct invocation or a host's instruction. A lasting application order has its own acceptance and withdrawal history.

[Direct dependencies](06-Withdrawal-and-surviving-work-dependencies.md#lld-sbx-a01-000280) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000170#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m02) · [R02](#lld-sbx-a01-000280r02). Orders withdrawal against active work and retains the obligations still owed to others.
- Contributes [ARC-SBX-A01-000160#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000160m01) · [R01](#lld-sbx-a01-000280r01). Provides the original obligation roster for a composed undertaking before detachment.
- Contributes [ARC-SBX-A01-000570#M03](../../../04-Architecture/06-Plugins/03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000570m03) · [R03](#lld-sbx-a01-000280r03). Accounts for borrowed and owned supplier resources still outstanding at the stop boundary.
- Contributes [ARC-SBX-A01-000220#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000220m03) · [R03](#lld-sbx-a01-000280r03). Reconciles earlier external consequences when withdrawal outlives a delivery attempt.

## Contents

1. Preserve the expected work and actual coverage.
2. Order cancellation against dispatch.
3. Settle outstanding uses and recover results.
4. Challenge the order with concurrent events.

## 1. Keep each obligation visible

### LLD-SBX-A01-000280#I01

**FIXED.** The supervisor owns the attachment of authorized consumers to physical attempts. The original owner of each effect still decides whether it occurred. A failed combination cannot invalidate a separately qualified use solely because both were requested together.

### LLD-SBX-A01-000280#R01

For each [logical occurrence](../04-Plan-and-value-lifetime/15-LLD-SBX-A01-000230-Obligation-expansion.md#lld-sbx-a01-000230r01) retain the request revision, stable position, condition, necessity, permitted use, common requirements, assigned attempts and any fixed ordering. Keep the unenumerated remainder explicit. For each attempt record admission, last reached step, first unsupported fact, actual results and effects, any outstanding interest and return obligations. Preserve the difference between a condition that excluded a position and a position with no result.

Reconcile each use with its prerequisites, current rights and term. For a required group treat its complete predicate as a separate obligation. Keep four independent observations.

| Question | Decision |
| --- | --- |
| Was work accepted? | Only an accountable acceptance starts the corresponding undertaking. |
| What did execution achieve? | Return terminal failure for a definitively failed required duty with no eligible recovery in this attempt. Keep open work and withdrawal separately visible. Success needs all applicable required duties established and the roster closed. |
| What was covered? | Give fulfilled, failed, excluded, stopped and still open positions. Preserve all requested optional omissions and any unresolved scope. |
| What can be used? | Release a qualified independent part only under its own terms. Partial delivery needs at least one usable contribution and permission for partial use. |

A proven empty set can fulfill an inquiry about emptiness. A missing required table defeats a full set even if two independent tables remain useful. Unknown transfer status always remains visible to its authorized custodian, even after terminal calculation failure.

## 2. Establish the effective stop

### LLD-SBX-A01-000280#R02

Accept a withdrawal identity, requesting principal, exact consumer, request revision and scope including whether future repetitions are covered. Check the effective mandate at the supervisor and any controlling host. Refuse an invalid scope. Treat a repeated identical request as inquiry on the original decision, and reject conflicting reuse. A view closing requests a stop only under the agreed lifetime rule.

Serialize attachment, withdrawal, dispatch and completion per affected undertaking. For a group use a shared admission guard over its covered members. At acceptance close admission under the withdrawn scope, advance its generation and detach the consumer. Each dispatch must establish a current live attachment and matching generation at its last preventable step. A stale queued task cannot act. When the dispatcher wins first, record the outstanding act before handing over control. A running calculation may still reach its safe stopping point. External prevention requires an enforceable guard at that boundary.

### LLD-SBX-A01-000280#R03

Return requested until a deciding answer arrives, refused on a denial, overtaken for work already completed, accepted for the closed grant with cessation still pending and effective for the named stop once its promised prevention is established. Distinguish prevention of new starts from termination of running acts. For a mixed group report each member and any remaining scope. A lost decision reply is unconfirmed to the caller. Inquire by original identity while evidence remains available.

Recompute the live attachment set under the same guard. Continue shared work only with sufficient independent authority, terms and capacity for its remaining consumers. On the last detachment order safe cessation, protect borrowed state, and settle owned resources once. Require [actual release evidence](../04-Plan-and-value-lifetime/21-LLD-SBX-A01-000260-Execution-capacity.md#lld-sbx-a01-000260r03) before returning uncertain capacity to use. Permit only independently authorized settlement, required cleanup and evidence retention after withdrawal. A dispatched write follows its [own inquiry](07-LLD-SBX-A01-000290-Repeating-an-uncertain-change.md#lld-sbx-a01-000290r03). Reversal requires a new decision.

## 3. Recover the supported subset

### LLD-SBX-A01-000280#R04

Reopen by request, revision, attempt, occurrence and qualified content. Check custody, issue, surviving rights, lifetime and unresolved changes before reuse. A lost receipt, replaced file or lost process cannot prove an earlier act absent. Quarantine an unsupported result and all [dependent uses](../05-Selective-recomputation/11-LLD-SBX-A01-000300-Reach-of-an-unsuccessful-read.md#lld-sbx-a01-000300r02). Keep separate finding identities through propagation. Return permitted reasons, known counts and diagnostic limits under the [disclosure rule](../05-Selective-recomputation/13-LLD-SBX-A01-000310-Evidence-for-a-bounded-question.md#lld-sbx-a01-000310r04). Preserve the disposition for its agreed term even when details expire.

**BOUNDED_OPEN.** The caller may continue under the original choice with verified retained evidence, or ask a newly resolved question. Label any new attempts, check remaining limits and renew admission for any withdrawn work. Never substitute a later issue under the earlier fixed choice. If recovery is unsupported, report that gap and offer a narrower inquiry. Scanning c attachments and e dependency links takes O(c + e) visits in addition to result qualification and settlement. Bound settlement time and inquiry volume separately. Leave a named custodian for each unsettled obligation.

## 4. Distinguishing checks

### LLD-SBX-A01-000280#V01

A and B use one reader. A withdraws while B remains entitled. Reject A's queued dispatch and permit B's qualified use. Revoke the sole underlying reading grant instead. Neither use can start. Stop B last and lose the release reply. Keep the reader unavailable until settlement, even though no consumer remains.

### LLD-SBX-A01-000280#V02

Race one withdrawal against dispatch of a save. Withdrawal first prevents dispatch. Dispatch first leaves an attempt to reconcile. In both orders an earlier valid return keeps its own terms. Drop the withdrawal reply after acceptance. A retry of that withdrawal cannot create a fresh save or release the reader a second time.
