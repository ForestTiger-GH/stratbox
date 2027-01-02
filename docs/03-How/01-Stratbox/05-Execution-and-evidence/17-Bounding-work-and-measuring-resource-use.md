# Bounding work and measuring resource use

**Count the work needed for the promised result, including checks whose values never appear in the answer.** One visible attempt can consume several external calls.

**Target Stratbox procedure.** For managed operations and direct requests with resource or measurement commitments. A calculation on supplied amounts needs only the applicable limits and evidence for its own purpose.

## Contents

1. Establish the allowances.
2. Check indivisible work and simultaneous use.
3. Reconcile requests with actual work.
4. Calculate time on the stated basis.
5. Explain any claimed saving.

## 1. Which limits apply?

**A1 · Name the quantity before assessing it.** For [WC-01](../../../02-What/01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md#1-what-can-i-limit) identify the unit, owner, scope, period, start and reset rule. Distinguish an enforceable maximum, planning estimate and warning. Record known, estimated, growing and unknown amounts for support, validation, retries, retention, delivery and recovery. Refuse an unenforceable hard bound or obtain authority for narrower work.

For [WC-02](../../../02-What/01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md#1-what-can-i-limit) apply caller, workspace, provider and operation restrictions together. Include previous consumption, outstanding reservations, unsuccessful attempts, shared work and [nested expansion](16-Resolving-conditions-and-bounded-repeats.md). A direct caller can tighten a supported ceiling. Check each commitment against the actual remaining resource before incurring it. If two provider calls count against a maximum of three, only one remains before considering other commitments. Reopening a window cannot restore the two.

## 2. Can the next member start?

**A2 · Test independent constraints.** Under [WC-03](../../../02-What/01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md#2-why-is-the-next-item-waiting) distinguish admission, queue, running work and retained results. Check simultaneous transfers, worker occupancy, memory, stored material and rate limits separately. Work can consume preparation time before starting and retain a borrowed object after execution.

Under [WC-04](../../../02-What/01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md#2-why-is-the-next-item-waiting) identify whether size means compressed input, expanded bodies, individual members, temporary copies or their simultaneous total. Under a hard 128 MiB limit on simultaneous input bodies, assuming no other charges, use these decisions.

| Proposed occupancy | Decision |
| --- | --- |
| 70 and 58 MiB | Fits exactly |
| 70 and 60 MiB | Wait or separate if order and lifetimes permit |
| One indivisible 150 MiB body | Cannot fit |
| Unknown expanded body | Establish a bound or use an eligible bounded read |

A grouping preference may permit an explicit exception within every hard limit. A temporary wait cannot cure an oversized indivisible input or an exhausted nonrenewable allowance.

## 3. What work actually occurred?

**A3 · Reconcile the original positions.** Under [WC-05](../../../02-What/01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md#3-what-did-this-request-consume) record agreed members, discovered work, actual attempts, checks, sharing, reuse, completed obligations, skipped positions and unresolved extent. Link each logical result to the work serving it. Give the progress unit and denominator. Three known tasks can contain an unfinished inventory of files.

For [WC-06](../../../02-What/01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md#3-what-did-this-request-consume) distinguish access requests, actual exchanges, responses, transferred amounts, internal repeats and local reuse. One earlier denial can explain several failures with zero fresh exchanges. Report occupancy, cumulative consumption and lifetime peak with observation scope. If an earlier run established the peak, identify the resulting limit on this measurement. Separate unknown, invalid, restricted and unsupported readings from measured zero where permitted.

## 4. Which clock was used?

**A4 · Name start, end and included waits.** Under [WC-07](../../../02-What/01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md#4-did-the-second-run-save-work) two handlers working from second 0 to 4 and 1 to 5 contribute eight handler-seconds within five elapsed seconds. Another handler checking from 2 to 3 adds one handler-second and leaves elapsed time unchanged. A recipient waiting until 7 for confirmation has a different endpoint.

## 5. What did reuse save?

**A5 · Compare the promised service.** For [WC-08](../../../02-What/01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md#4-did-the-second-run-save-work) hold purpose, evidence, coverage, rights, environment, starting state and observation scope together. Distinguish avoided work from a prior caller's expense, work still running for others and omitted work. An early refusal cannot count as a faster complete calculation. A recovered answer may lack its original timing. [Limit the comparison](18-Comparing-service-times-and-deadlines.md) while preserving the usable answer.

**FIXED.** Every enforced ceiling and measured claim identifies exactly what counts, when and against whose allowance.

**BOUNDED_OPEN.** Use enforceable reservations or checked incremental admission within the undertaking. Interleave two consumers of one remaining call and retain a completed result during the next read.
