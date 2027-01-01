# Stopping one use

A user closes a window during a delivery. The host can still be waiting for the supplier. The supplier may already have placed the file. **The caller can tell which activity was asked to stop and which actions are still possible.**

**Target definition SO-1.** Proposed service obligations under [PS-04 through PS-06](../01-Provider-capabilities/01-Optional-services-and-effect-evidence.md). A user request to withdraw work belongs to [WD-01 through WD-08](../../03-Engine/03-Case-and-job-outcomes/09-Withdrawal-and-remaining-obligations.md). This definition concerns what the service can establish about its part.

## Contents

1. Which use is ending?
2. What did the stop prevent?
3. Who else still needs the result?
4. How can the caller return?

## 1. Which use is ending?

**SO-01 · Scope.** Identify the caller, intended order, service, attempt or ongoing activity, any affected members and the requested limit on further work. Distinguish stopping a wait, withdrawing one consumer, barring new attempts, interrupting an active call, preventing a change and closing a service. Name unsupported guarantees before the caller relies on them.

**SO-02 · Acknowledgement.** Distinguish a stop requested, received, rejected, accepted, effective, overtaken by completion and still uncertain. If a repeat asks about the same stop, preserve the original disposition and scope. A later stop covering more work is a separate choice.

## 2. What did the stop prevent?

**SO-03 · Boundary.** An effective stop must exclude precisely the subsequent activity it promised to prevent. State when it took effect and any uncertainty in ordering. A ban on further calls can leave an earlier attempt able to commit. A guarantee that no later change can occur needs evidence covering that attempt too.

| Stop bars starting further calls | What still needs an answer? |
| --- | --- |
| Takes effect before the first call | Any preparation cost or retained resource |
| During the wait after call two | The first two calls and any outstanding effects |
| After call three started | The third call as well, even with no visible reply |
| After the destination accepted a write | Whether acceptance includes commitment and whether other work remains |

**SO-04 · Residue.** Account for incomplete material, committed changes, pending returns, capacity consumed, retained evidence and release duties. Stopping cannot silently reverse a completed change. A corrective change requires current authority, an identified target and its own outcome under [OF-07](../../01-Stratbox/03-Operation-contracts/14-Writes-and-repeated-attempts.md).

## 3. Who else still needs the result?

**SO-05 · Independent demand.** Establish the impact of a departing consumer under [SH-08](02-Shared-use-and-competition.md). Continuing a shared read for another entitled user cannot authorize a copy for the departing one. If the remaining delivery loses access, the service must distinguish that from an absence of demand.

**SO-06 · Loss of contact.** A dropped connection or closed client supplies no general stop instruction. Identify any term that ends a use on loss of contact and what establishes that it applied. Even an established worker exit can leave material or obligations with another authority.

## 4. How can the caller return?

**SO-07 · Late evidence.** An authorized reader can relate an answer received after withdrawal to the exact earlier attempt, its decision point and remaining consequences. A late reply can confirm a timely change. It cannot grant a new right to proceed or prove that a later request was accepted.

**SO-08 · Continuation.** State which service, if any, can still be consulted and for how long. Distinguish resuming permitted unfinished work, initiating a new order and reconciling uncertainty under [IQ-01 through IQ-08](06-Inquiry-and-repetition.md). If the attempt can still change the destination, preserve that possibility when presenting an apparent stop.
