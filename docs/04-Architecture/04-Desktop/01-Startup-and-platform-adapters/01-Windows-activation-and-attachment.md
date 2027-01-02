# What is bound before the Windows view opens?

**The Windows entry establishes the client context before an editable view appears. The user must be able to tell which installation will act and which history will answer after departure.**

Proposed architecture for Desktop. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

Resolve standalone or managed launch and the intended workspace at the actual consumer. Confirm the application role, working directory selection and access independently. A platform launch is insufficient evidence of task compatibility. Automatically opening a local workspace after a failed attachment would create a second history.

**FIXED.** [Windows activation](#arc-sbx-a01-000440). The [direct bindings](02-Windows-activation-and-attachment-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000440

**Windows activation.** Windows activation owns the local choice of installation, profile and destination. Treat platform activation data as proposed context until its consumer validates it. The standalone entry and the managed entry may legitimately have different prerequisites.

[Direct dependencies of windows activation](02-Windows-activation-and-attachment-dependencies.md#arc-sbx-a01-000440)

#### ARC-SBX-A01-000440#P01

[Physical assignment ARC-SBX-A01-000440#M01](../04-Client-layout/01-Windows-activation-and-local-state.md#arc-sbx-a01-000440m01)

**Activate.** Resolve the supported activation contract, chosen workspace, effective settings, role and availability. Keep client preferences separate from authoritative task settings. A failed managed check cannot quietly open the same request under a different local authority.

Read [PF-01](../../../02-What/04-Desktop/01-Local-and-connected-workspaces/03-Personal-settings-and-effective-choices.md#1-four-kinds-of-remembered-state) with [Resolving personal and workspace settings](../../../03-How/04-Desktop/01-Application-activation/01-Resolving-personal-and-workspace-settings.md).

#### ARC-SBX-A01-000440#P02

[Physical assignment ARC-SBX-A01-000440#M02](../04-Client-layout/01-Windows-activation-and-local-state.md#arc-sbx-a01-000440m02)

**Attach or depart.** Establish the foreground or actual host identity, supported connection, access term and pending work. Before leaving, preserve permitted local changes separately from any confirmed undertaking. Reconnect by original identity and inquiry scope.

Read [DW-01](../../../02-What/04-Desktop/01-Local-and-connected-workspaces/01-Windows-work-and-client-exit.md#1-a-local-window-or-a-connected-client) with [Leaving and rejoining a host](../../../03-How/04-Desktop/05-Host-attachment/01-Leaving-and-rejoining-a-host.md).

## 3. Failure and recovery test

Give a valid launch envelope to an installation with the wrong workspace. Stop protected startup there. Restore the right workspace but deny the chosen action. Allow only the supported uses. Close a successful connection with an unsent local change and recover the original host decision separately.

## 4. Permitted variation

**BOUNDED_OPEN.** The Windows owner may select startup and configuration adapters. Preserve the effective role, identity, lifetime and explainable refusal across both standalone and managed entry. Check compatibility at the consumer before use.
