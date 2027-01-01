# Calls, waits and limits

A caller permits two rounds over four sources. A provider allows three attempts per source visit. **One request can consume 24 calls.** If the provider instead allows three retries after the initial call, the upper bound becomes 32 under the same search terms.

**Target definition CL-1.** Proposed resource limits under [PS-05](../01-Provider-capabilities/01-Optional-services-and-effect-evidence.md). Applies to calls, waiting, repetition and recovery under the analytical limits in [WC-01 through WC-08](../../01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md).

## Contents

1. What consumes the allowance?
2. Which limit binds first?
3. What can another caller spend?
4. Which costs remain after a stop?

## 1. What consumes the allowance?

**CL-01 · Unit.** Specify the limited resource and the event that counts, such as a started external call, completed visit, transferred byte, unit of concurrency, elapsed interval, retained object or charge. Identify the participating callers, interval, any prior consumption and the authority for renewal. A request received by the application is a different unit from a call begun by its provider.

**CL-02 · Composition.** Respect the caller's and supplier's applicable limits together, including inner repetitions, changes of route and work under another participant. Distinguish an initial attempt from a retry. A limit applying to the original undertaking cannot be reset by a change of supplier or session.

## 2. Which limit binds first?

**CL-03 · Search scope.** In the opening example, a definitive miss ends that visit, a temporary failure permits another call up to the visit limit and the first success ends the search. With three calls per visit and no other work charged, the caller can distinguish these cases.

| Evidence | Calls spent | What it establishes |
| --- | ---: | --- |
| Eight immediate misses | 8 | All visits exhausted |
| Four immediate misses then success | 5 | First call of the second round succeeded |
| Three temporary failures then two more under a total cap of five | 5 | Only the first visit exhausted. The second stopped early. |
| Three temporary failures on each visit | 24 | All visits exhausted if the common allowance permits it |

**CL-04 · Result at the limit.** A success on the last allowed call can satisfy the search. A definitive miss on the last required visit can establish exhaustion. Spending the last call with eligible alternatives outstanding cannot establish absence there. Preserve the reason for stopping, work left unexamined and usable evidence already obtained under [OG-05 and OG-06](../../01-Stratbox/02-Publisher-coverage/02-Publication-calendars-and-observation-gaps.md).

## 3. What can another caller spend?

**CL-05 · Shared allowance.** Where a common ceiling permits one more call, two participants observing that balance cannot each start a separate call against it. Identify any reservation, consumption and release. A single physical retrieval serving two requests counts once under a limit on external calls. Separate caller charges can apply under their own stated rules.

**CL-06 · Time.** Identify the governing clock, start, deadline, treatment of equality, waiting and the event constrained by the deadline. A limit on starting calls permits different outcomes from a limit on accepting replies or committing effects. Approval before a wait cannot settle eligibility after it.

## 4. Which costs remain after a stop?

**CL-07 · Incomplete account.** Distinguish confirmed spending, possible additional spending and known remaining capacity. If four of five calls are confirmed and a fifth may have begun, the guaranteed available balance is zero. Another call needs evidence that capacity remains or a valid additional allowance.

**CL-08 · Recovery cost.** State which limits also govern inspection, inquiry, cleanup and restoration. Preserve a safe route within the promised terms or identify the dependency before reliance. A right to ask for a decision does not itself enlarge a call limit. A blocked inquiry leaves its [effect question](06-Inquiry-and-repetition.md) open.
