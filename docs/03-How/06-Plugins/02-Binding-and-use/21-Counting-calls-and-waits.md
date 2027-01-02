# Counting calls and waits

**Two rounds over four sources can cost 24 or 32 calls.** The difference is whether the first call counts toward three attempts or precedes three retries. Determine the unit at every participating service before authorizing work.

**Target Plugins procedure.** For a caller bounding search, shared use and recovery. The result states what was established, which limits stopped progress and what can still be spent.

## Contents

1. Compose the allowances.
2. Read the final permitted call.
3. Resolve competition and waiting.
4. Calculate the safe remaining balance.
5. Keep inquiry possible on the stated terms.

## 1. Which event consumes a unit?

**A1 · Set the terms before dispatch.** Under [CL-01](../../../02-What/06-Plugins/03-Resource-obligations/03-Calls-waits-and-limits.md#1-what-consumes-the-allowance) identify the resource, counting event, contributing parties, interval, prior use, existing reservations and authority to renew. Distinguish application requests, started external calls, bytes, occupied slots, elapsed time, holdings and charges. Determine whether refused attempts and waits count in each.

Apply [CL-02](../../../02-What/06-Plugins/03-Resource-obligations/03-Calls-waits-and-limits.md#1-what-consumes-the-allowance) to every nested call, route change and continuation. For two rounds of four visits, three total attempts per visit allow at most 2 × 4 × 3 = 24 starts. Three retries after the first allow 2 × 4 × 4 = 32. These bounds assume one counted call per attempt, no other starts and enough common capacity. If an inner service can issue two calls per outer attempt, re-evaluate the bound before starting. A new session cannot renew the original allowance.

## 2. What did call five establish?

**A2 · Track progress by visit.** Under [CL-03](../../../02-What/06-Plugins/03-Resource-obligations/03-Calls-waits-and-limits.md#2-which-limit-binds-first) visit sources in order. A definitive miss closes that visit. A temporary failure permits another attempt up to three in total. Close the visit at that limit. Stop at first success. Keep the eight-visit scope even when a separate ceiling binds.

| Observations | Starts | Finding |
| --- | ---: | --- |
| Four immediate misses, then success | 5 | Second round began with a success |
| Five temporary failures | 5 | One visit ended, the next still has an unused attempt |
| Five immediate misses | 5 | Five visits closed, three untouched |
| Eight immediate misses | 8 | All visits closed with definitive misses |
| Three temporary failures at every visit | 24 | Schedule exhausted with no definitive miss |

Under [CL-04](../../../02-What/06-Plugins/03-Resource-obligations/03-Calls-waits-and-limits.md#2-which-limit-binds-first) apply the observation before drawing the conclusion at an inclusive limit. Call five can settle the search under a five-call ceiling. A last required definitive miss completes a fully observed negative search only if earlier required evidence is sufficient too. Preserve unresolved visits and [observation gaps](07-Reporting-what-changed-at-a-source.md) when the allowance runs out.

## 3. May a waiting caller start now?

**A3 · Assign the remaining right once.** For [CL-05](../../../02-What/06-Plugins/03-Resource-obligations/03-Calls-waits-and-limits.md#3-what-can-another-caller-spend) check and commit the reservation against the same authoritative balance for all spenders. Two callers observing one free unit can compete for it. Only one can take it. Account for a reserved start once as it becomes consumed or is conclusively released unused. A [single pooled visit](20-Sharing-one-retrieval-between-reports.md) counts once against a start ceiling even if each user owes a charge.

For [CL-06](../../../02-What/06-Plugins/03-Resource-obligations/03-Calls-waits-and-limits.md#3-what-can-another-caller-spend) name the clock, origin, deadline, equality rule and constrained event. A call starting at 09:59 with a reply at 10:01 can meet a start deadline of 10:00 and miss a reply deadline of 10:00. An effect at exactly 10:00 satisfies an inclusive effect deadline on that clock. Recheck time, rights and capacity after every wait.

## 4. How much capacity is certainly free?

**A4 · Bound unresolved consumption.** Under [CL-07](../../../02-What/06-Plugins/03-Resource-obligations/03-Calls-waits-and-limits.md#4-which-costs-remain-after-a-stop) subtract the most units that could already be spent or committed together from the ceiling, allowing for overlap. With four confirmed starts and an unanswered possible fifth, both four and five are plausible. The guaranteed uncommitted balance under five is zero. Proof that the fifth never began frees the unit only when no reservation or late start can still claim it. If the upper bound exceeds the ceiling, stop and investigate possible excess.

## 5. Who pays for recovery?

**A5 · Protect the required inquiry.** Under [CL-08](../../../02-What/06-Plugins/03-Resource-obligations/03-Calls-waits-and-limits.md#4-which-costs-remain-after-a-stop) determine whether inspection, [inquiry](../03-Replacement-and-cleanup/01-Settling-an-uncertain-effect.md), cleanup and restoration draw on the same budget. If one inquiry is mandatory and costs one of five starts, reserve that capacity before permitting four ordinary starts, provided one inquiry can suffice under the promise. Otherwise obtain a sufficient independent route or identify the unmet condition before reliance. A blocked inquiry leaves the underlying effect open.

**FIXED.** Limits apply together at the events they govern. An exhausted budget cannot supply missing evidence.

**BOUNDED_OPEN.** Use a common allowance with protected recovery capacity or separately authorized limits. Compare a temporary failure and a success on the same final start.
