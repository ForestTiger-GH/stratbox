# Which provider remains responsible after a change?

**Selecting a provider determines who can accept new work. It does not by itself determine who can answer for the previous provider. Retain the old scope and obligations through replacement.**

Proposed architecture for Plugins. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

Discovery can have side effects and activation can acquire resources. Keep each choice scoped and explicit. At handover first identify the history custodian and remaining powers. Only then ask for disposition of prior effects. Requiring all prior dispositions before naming the custodian would block recovery precisely when a reply was lost.

**FIXED.** [Provider selection](#arc-sbx-a01-000560) · [Resource and succession manager](#arc-sbx-a01-000570). The [direct bindings](02-Provider-selection-and-retirement-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000560

**Provider selection.** Provider selection is scoped to an explicit use and lifetime. Keep package discovery, chosen generation, configuration and activation separate. A caller can use a direct library operation without selecting a provider. The resolver must avoid fixing a consequential choice during an ostensibly descriptive inquiry.

[Direct dependencies of provider selection](02-Provider-selection-and-retirement-dependencies.md#arc-sbx-a01-000560)

#### ARC-SBX-A01-000560#P01

[Physical assignment ARC-SBX-A01-000560#M01](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000560m01)

**Discover.** Identify eligible declarations and distinguish unavailable, incompatible, ambiguous and intentionally absent capabilities. Resolve an exclusive choice by actual selection terms. An unavailable preferred provider cannot grant priority to a competitor.

Read [PK-01](../../../02-What/06-Plugins/02-Compatibility-and-permissions/01-Discovering-and-selecting-an-offer.md#1-what-did-discovery-cover) with [Resolving competing offers](../../../03-How/06-Plugins/01-Discovery-and-activation/05-Resolving-competing-offers.md).

#### ARC-SBX-A01-000560#P02

[Physical assignment ARC-SBX-A01-000560#M02](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000560m02)

**Resolve placement.** Match supported installed, adjacent and extracted package combinations with the active definitions and resources. Reject incompatible mixed generations. The same public name can refer to distinct installations.

Read [PI-01](../../../02-What/06-Plugins/02-Compatibility-and-permissions/02-Versions-and-supported-combinations.md#1-which-versions-must-agree) with [Checking package placement and editions](../../../03-How/06-Plugins/01-Discovery-and-activation/06-Checking-package-placement-and-editions.md).

#### ARC-SBX-A01-000560#P03

[Physical assignment ARC-SBX-A01-000560#M03](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000560m03)

**Activate.** Resolve effective settings and authority, acquire a scoped service and preserve the exact selection. Failed startup must account for already acquired resources. A new selection cannot inherit an old provider's evidence by default.

Read [PA-01](../../../02-What/06-Plugins/02-Compatibility-and-permissions/03-Effective-settings-and-activation.md#1-which-value-governs) with [Applying settings and starting a provider](../../../03-How/06-Plugins/01-Discovery-and-activation/07-Applying-settings-and-starting-a-provider.md).

### ARC-SBX-A01-000570

**Resource and succession manager.** This manager owns the service binding, available capacity, resource obligations and cutover record. Provider replacement cannot transfer an exclusive right by copying settings. Keep a former participant reachable for authorized settlement when that duty remains.

[Direct dependencies of resource and succession manager](02-Provider-selection-and-retirement-dependencies.md#arc-sbx-a01-000570)

#### ARC-SBX-A01-000570#P01

[Physical assignment ARC-SBX-A01-000570#M01](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000570m01)

**Qualify replacement.** Check the proposed use against capacity, compatibility, effective switch, assigned custodians and original protection terms. Record who can still act, who may answer and which earlier duties remain unresolved. Never require prior effects to be settled merely to name the custodian.

Read [NV-01](../../../02-What/06-Plugins/02-Compatibility-and-permissions/13-Reporting-restored-service.md#1-which-use-became-possible) with [Changing the active service](../../../03-How/06-Plugins/03-Replacement-and-cleanup/03-Changing-the-active-service.md) · [Qualifying a replacement for one use](../../../03-How/06-Plugins/03-Replacement-and-cleanup/04-Qualifying-a-replacement-for-one-use.md).

#### ARC-SBX-A01-000570#P02

[Physical assignment ARC-SBX-A01-000570#M02](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000570m02)

**Reserve and account.** Track borrowed and owned resources, attempted calls, elapsed waits, capacity shared with other uses and remaining allowance. Reject commitments that would exceed the joint envelope. A stopped waiter can leave a call active. Multiple participants can inspect one reservation. Keep one charge per actual use under the agreed charging rule.

Read [CL-01](../../../02-What/06-Plugins/03-Resource-obligations/03-Calls-waits-and-limits.md#1-what-consumes-the-allowance) with [Counting calls and waits](../../../03-How/06-Plugins/02-Binding-and-use/21-Counting-calls-and-waits.md).

#### ARC-SBX-A01-000570#P03

[Physical assignment ARC-SBX-A01-000570#M03](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000570m03)

**Stop and release.** Detach one participant, settle any remaining use, restore borrowed state and release owned resources once. On uncertain closure preserve responsibility and quarantine affected capacity until evidence permits reuse.

Read [SO-01](../../../02-What/06-Plugins/03-Resource-obligations/04-Stopping-one-use.md#1-which-use-is-ending) with [Stopping one part of a service](../../../03-How/06-Plugins/03-Replacement-and-cleanup/05-Stopping-one-part-of-a-service.md) · [Closing a resource with work outstanding](../../../03-How/06-Plugins/03-Replacement-and-cleanup/06-Closing-a-resource-with-work-outstanding.md).

#### ARC-SBX-A01-000570#P04

[Physical assignment ARC-SBX-A01-000570#M04](../03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000570m04)

**Conclude a handover.** After custody is established, examine each earlier attempt with the original history. Attest only those consequences supported by evidence and effective exclusion for the remaining interval. Keep the others open under a named responsibility.

## 3. Failure and recovery test

At 10:02 an inquiry finds no write. Reed writes at 10:03 and loses further access at 10:04. Pine is selected at 10:05. Require evidence through the exclusion boundary, including the 10:03 write. A complete answer for placement still leaves any separate charge to settle.

## 4. Permitted variation

**BOUNDED_OPEN.** Service managers may replace an implementation or change resource pooling when the observable scope, prior protections, inquiry rights and remaining capacity are supported. Refuse an exclusive transfer while both parties can decide the same act.
