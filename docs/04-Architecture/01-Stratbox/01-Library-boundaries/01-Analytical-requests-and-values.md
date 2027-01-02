# What can a library caller ask for?

**A quarterly calculation can finish entirely inside a caller's process. The library separates the task someone asked for, the meaning of its statistical inputs and the arithmetic that answers it.**

Proposed architecture for Stratbox. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

A direct QI-1 call consumes supplied values. A catalogue command can introduce discovery and planning, but cannot select a newer release during the subtraction. Requiring a shared database would move the choice of evidence into an external lifetime and rule out the independent caller.

**FIXED.** [Analytical request boundary](#arc-sbx-a01-000010) · [Statistical position contract](#arc-sbx-a01-000020) · [Quarter evaluator](#arc-sbx-a01-000030). The [direct bindings](02-Analytical-requests-and-values-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000010

**Analytical request boundary.** A library invocation has one immutable description of the analytical question. This boundary translates a supported operation into that description and returns one result per caller. Callers retain control of the lifetime of a direct result. The request boundary owns neither a chat nor a durable job.

[Direct dependencies of analytical request boundary](02-Analytical-requests-and-values-dependencies.md#arc-sbx-a01-000010)

#### ARC-SBX-A01-000010#P01

[Physical assignment ARC-SBX-A01-000010#M01](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000010m01)

**Discover.** Accept a catalogue edition, available capabilities and a caller's scope. Return the eligible action, named input and output contracts and outstanding conditions. A discoverable family can still lack a callable member.

Read [SI-01](../../../02-What/01-Stratbox/03-Operation-contracts/06-Finding-an-analytical-action.md#1-what-can-i-ask-for) with [Discovering a callable analytical action](../../../03-How/01-Stratbox/01-Discovery-and-preparation/17-Discovering-a-callable-analytical-action.md) · [Matching named inputs and outputs](../../../03-How/01-Stratbox/01-Discovery-and-preparation/18-Matching-named-inputs-and-outputs.md).

#### ARC-SBX-A01-000010#P02

[Physical assignment ARC-SBX-A01-000010#M02](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000010m02)

**Prepare.** Bind the selected operation, input roles, release choices, precision, destinations, cost ceiling and permitted variation. Return the reviewed description or a scoped refusal. Include the difference if the effective terms change. A preview grants no effect.

Read [AR-01](../../../02-What/01-Stratbox/03-Operation-contracts/01-Analytical-requests-and-result-scope.md#1-three-ways-to-ask) with [Preparing an analytical request](../../../03-How/01-Stratbox/01-Discovery-and-preparation/09-Preparing-an-analytical-request.md) · [Reviewing a request before work](../../../03-How/01-Stratbox/01-Discovery-and-preparation/19-Reviewing-a-request-before-work.md).

#### ARC-SBX-A01-000010#P03

[Physical assignment ARC-SBX-A01-000010#M03](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000010m03)

**Invoke.** Accept the prepared description and effective authority. Recheck all bound conditions at use. Return the corresponding typed answer, failure or unresolved extent. A direct, supplied-value operation can finish here without acquiring a workspace.

### ARC-SBX-A01-000020

**Statistical position contract.** This is the value contract shared by statistical operations. A position describes the assertion a reader can rely on. A storage location, file name or database row alone cannot qualify it. The contract is evaluated without retaining mutable handles to source tables.

[Direct dependencies of statistical position contract](02-Analytical-requests-and-values-dependencies.md#arc-sbx-a01-000020)

#### ARC-SBX-A01-000020#P01

[Physical assignment ARC-SBX-A01-000020#M01](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m01)

**Admit a route.** Take input and requested output positions, transformation and any same-position change. Return the admissible steps and missing qualifications. Taking a shorter route never erases a required interpretation.

Read [SP-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/01-Statistical-positions-and-permitted-routes.md#1-what-the-reader-has) with [Choosing a statistical route](../../../03-How/01-Stratbox/01-Discovery-and-preparation/16-Choosing-a-statistical-route.md).

#### ARC-SBX-A01-000020#P02

[Physical assignment ARC-SBX-A01-000020#M02](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02)

**Qualify a row.** Resolve a table's common descriptors and each row's changing dimensions, period, release, territory and coverage against dated references. Reject an ambiguous split. Keep unallocated source observations available within their own scope.

Read [CR-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md#1-two-tables-one-family) with [Preparing compact records](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/02-Preparing-compact-records.md) · [Resolving territories and reporting rows](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/03-Resolving-territories-and-reporting-rows.md).

#### ARC-SBX-A01-000020#P03

[Physical assignment ARC-SBX-A01-000020#M03](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03)

**Match operands.** Compare economic meaning, time support, revision basis, unit, scale, precision, population and permitted use. Return an explicit correspondence with conversions and remaining gaps. Equal amounts cannot establish a match.

Read [YC-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/21-Matching-observations-across-sources.md#1-which-roles-need-counterparts) with [Matching statistical operands](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/04-Matching-statistical-operands.md).

### ARC-SBX-A01-000030

**Quarter evaluator.** The evaluator is a pure calculation on a closed selection. For the direct profile the caller supplies the qualified evidence. The evaluator checks the premises it can observe and cannot certify external truth. Keep each result and every diagnostic confined to its call.

[Direct dependencies of quarter evaluator](02-Analytical-requests-and-values-dependencies.md#arc-sbx-a01-000030)

#### ARC-SBX-A01-000030#P01

[Physical assignment ARC-SBX-A01-000030#M01](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000030m01)

**Calculate an increment.** Take the fixed QI-1 period, series, two required positions or first-quarter reset, and sign rule. Establish disclosure restrictions before describing errors. Return the exact difference in base units, qualification and selected evidence, or one non-numeric disposition. No network, publication or implicit latest query.

Read [QI-01](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#1-one-series-one-year-one-quarter) with [Calculating one quarter from a fixed selection](../../../03-How/01-Stratbox/04-Integration-and-calculation/02-Selected-quarter-calculation.md).

#### ARC-SBX-A01-000030#P02

[Physical assignment ARC-SBX-A01-000030#M02](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000030m02)

**Explain a revision.** Take two independently qualified calculations and their selection histories. Separate changes to the earlier close, later close and basis. Without a bridge, return two labeled readings and the limit on attribution.

Read [BD-01](../../../02-What/01-Stratbox/01-Statistical-objects/65-Why-a-quarterly-amount-changed.md#1-what-changed-by-ten-million) with [Explaining a revised quarter](../../../03-How/01-Stratbox/04-Integration-and-calculation/06-Explaining-a-revised-quarter.md).

## 3. Failure and recovery test

Give one caller 100 and 260 million and a second 100 and 270. Expect two qualified answers of 160 and 170. Mark the first March amount withheld while still supplying a number. The first call must suppress the conflicting value even in the error. The second answer remains unchanged.

## 4. Permitted variation

**BOUNDED_OPEN.** The adapter author may choose a value representation only if exact unit conversions, reporting steps and isolation survive the largest supported operands. Compare the direct and named task on the same closed selection.
