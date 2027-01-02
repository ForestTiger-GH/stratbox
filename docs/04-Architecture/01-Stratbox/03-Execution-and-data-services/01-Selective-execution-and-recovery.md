# Who can reuse or stop a calculation?

**A plan describes work. An execution owns attempts. An independent check states which failures those attempts could reveal. These responsibilities can share a process and still require separate evidence.**

Proposed architecture for Stratbox. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

Three products may need one source read. The plan retains three result obligations and one proposed read. Execution records actual reads, material outputs, waits and charges. The assessor can require another acquisition if a shared input error is the very failure being tested. Counting logical requests as physical calls would overstate cost and independence.

**FIXED.** [Operation planner](#arc-sbx-a01-000160) · [Execution supervisor](#arc-sbx-a01-000170) · [Independent evaluation](#arc-sbx-a01-000180). The [direct bindings](02-Selective-execution-and-recovery-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000160

**Operation planner.** The planner owns the proposed physical work for a fixed logical request. Commands, scenarios and cascades identify intended outcomes. One read may serve several outcomes and one outcome may require several reads. The plan carries the mapping in both directions.

[Direct dependencies of operation planner](02-Selective-execution-and-recovery-dependencies.md#arc-sbx-a01-000160)

#### ARC-SBX-A01-000160#P01

[Physical assignment ARC-SBX-A01-000160#M01](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000160m01)

**Expand.** Resolve named inputs and outputs, mandatory and optional results, method constraints, alternatives, conditions and finite repeat bounds. Reject incompatible ports and unresolved prerequisites. An evidence output cannot silently occupy a primary slot.

Read [GP-01](../../../02-What/01-Stratbox/03-Operation-contracts/08-Combining-analytical-goals.md#1-what-must-finish) with [Combining goals and independent obligations](../../../03-How/01-Stratbox/05-Execution-and-evidence/15-Combining-goals-and-independent-obligations.md) · [Resolving conditions and bounded repeats](../../../03-How/01-Stratbox/05-Execution-and-evidence/16-Resolving-conditions-and-bounded-repeats.md).

#### ARC-SBX-A01-000160#P02

[Physical assignment ARC-SBX-A01-000160#M02](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000160m02)

**Select.** Compare feasible plans under the same authorization, time and resource envelope. Keep per-consumer qualification, retry allowance, loss boundary and terminal effects. A cheaper plan that changes the promised observation is ineligible.

Read [JR-01](../../../02-What/01-Stratbox/03-Operation-contracts/11-Choosing-compatible-routes.md#1-what-did-the-caller-require) with [Selecting a jointly feasible route](../../../03-How/01-Stratbox/01-Discovery-and-preparation/20-Selecting-a-jointly-feasible-route.md).

### ARC-SBX-A01-000170

**Execution supervisor.** The supervisor owns one execution and the resources it acquires. It can execute in a Python invocation or on behalf of an application worker. Its return cannot itself commit an application order or prove delivery. Track each physical attempt and the consumers still depending on it.

[Direct dependencies of execution supervisor](02-Selective-execution-and-recovery-dependencies.md#arc-sbx-a01-000170)

#### ARC-SBX-A01-000170#P01

[Physical assignment ARC-SBX-A01-000170#M01](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m01)

**Run.** Accept a feasible plan and effective budget. Charge shared work once physically and account for each logical result. Enforce deadline, capacity and stopping conditions at the work boundary. Return separate waiting, running and observed intervals.

Read [WC-01](../../../02-What/01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md#1-what-can-i-limit) with [Bounding work and measuring resource use](../../../03-How/01-Stratbox/05-Execution-and-evidence/17-Bounding-work-and-measuring-resource-use.md) · [Comparing service times and deadlines](../../../03-How/01-Stratbox/05-Execution-and-evidence/18-Comparing-service-times-and-deadlines.md).

#### ARC-SBX-A01-000170#P02

[Physical assignment ARC-SBX-A01-000170#M02](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m02)

**Withdraw or fail.** Detach a cancelled consumer before deciding whether a shared call can stop. Quarantine descendants of an invalid input. Preserve any other supported results and previously initiated effects. Record release duties for remaining participants.

Read [ST-01](../../../02-What/01-Stratbox/03-Operation-contracts/13-Partial-results-and-withdrawal.md#1-can-i-use-anything) with [Withdrawing work and recovering partial results](../../../03-How/01-Stratbox/05-Execution-and-evidence/19-Withdrawing-work-and-recovering-partial-results.md) · [Tracing the reach of a failed read](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/15-Tracing-the-reach-of-a-failed-read.md).

#### ARC-SBX-A01-000170#P03

[Physical assignment ARC-SBX-A01-000170#M03](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m03)

**Explain.** Return the permitted slice of the run, including input and output roles, observed limits and evidence gaps. Bound memory, elapsed time and disclosure independently. A missing diagnostic is an evidence limit.

Read [BE-01](../../../02-What/01-Stratbox/03-Operation-contracts/39-Supplying-evidence-for-an-investigation.md#1-which-question-can-be-answered) with [Returning evidence for a bounded inquiry](../../../03-How/01-Stratbox/05-Execution-and-evidence/20-Returning-evidence-for-a-bounded-inquiry.md).

### ARC-SBX-A01-000180

**Independent evaluation.** This assessor records what a second evaluation could actually challenge. Keep the two evaluation histories, shared dependencies and intended assurance claim together. Two front ends on one retained result add no second calculation.

[Direct dependencies of independent evaluation](02-Selective-execution-and-recovery-dependencies.md#arc-sbx-a01-000180)

#### ARC-SBX-A01-000180#P01

[Physical assignment ARC-SBX-A01-000180#M01](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000180m01)

**Commission a repeat.** Take the failure to be excluded, allowed shared premises, protected inputs and comparison precision. Require distinct evidence of the work that must be repeated. Reject reuse at a point the comparison was meant to test.

Read [RJ-01](../../../02-What/01-Stratbox/03-Operation-contracts/38-Requesting-an-independent-calculation.md#1-what-is-the-question) with [Repeating a calculation independently](../../../03-How/01-Stratbox/05-Execution-and-evidence/14-Repeating-a-calculation-independently.md).

#### ARC-SBX-A01-000180#P02

[Physical assignment ARC-SBX-A01-000180#M02](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000180m02)

**Report scope.** Compare the outputs, qualifications and histories. Separate different inputs, arithmetic differences and inability to compare. State the common failure the repeat could not detect.

Read [RZ-01](../../../02-What/01-Stratbox/05-Product-and-release-obligations/34-Reporting-a-reproduction-check.md#1-what-did-the-reader-compare) with [Reporting the scope and outcome of a reproduction check](../../../03-How/01-Stratbox/08-Recipient-verification/09-Reporting-a-reproduction-check.md).

## 3. Failure and recovery test

Cancel the first product. Discover a required missing mapping for the second. Preserve the third when its inputs and resource allowance remain valid. Return the reader only after its last valid use. If the third needs the same invalid mapping, invalidate it too.

## 4. Permitted variation

**BOUNDED_OPEN.** The planner may vary scheduling, batching and retained intermediates within consent and resource limits. Check contention, maximum indivisible group, cancellation and evidence cost before substituting a cheaper plan.
