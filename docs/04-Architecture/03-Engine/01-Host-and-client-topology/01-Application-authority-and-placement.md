# Which application answers for the request?

**A user can run an application locally, serve work through a Web-accessible host or connect one managed Windows installation to another. The active authority determines what survives departure.**

Proposed architecture for Engine. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

The operator establishes the role, workspace, prior history and availability before enabling clients. North can run the managed host role through AppDock. South is a separate Windows installation. For Web access the configured application also supports the designated site and compatible clients. Combining the host with the last open window would destroy the promised separation.

**FIXED.** [Application composition](#arc-sbx-a01-000350). The [direct bindings](02-Application-authority-and-placement-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000350

**Application composition.** The composition owner selects the responsible application, lifetime and capability offer at startup. The foreground profile can share the caller's lifetime. Both host profiles must answer without a Desktop coordinator, a Windows interface or a Qt runtime. The application owns the engagement with the participant. It delegates the subject matter to the installed analytical or forecast owner.

[Direct dependencies of application composition](02-Application-authority-and-placement-dependencies.md#arc-sbx-a01-000350)

#### ARC-SBX-A01-000350#P01

[Physical assignment ARC-SBX-A01-000350#M01](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000350m01)

**Open an authority.** Take installation role, workspace, prior authority, continuity evidence and declared limits. Establish the eligible modes and owner for each scope. An old writer with unresolved reach prevents an exclusive replacement from acting in that scope.

Read [EA-01](../../../02-What/03-Engine/01-Execution-profiles/01-Application-work-and-host-authority.md#1-who-answers) with [Choosing the application authority](../../../03-How/03-Engine/01-Host-startup-and-attachment/01-Choosing-the-application-authority.md).

#### ARC-SBX-A01-000350#P02

[Physical assignment ARC-SBX-A01-000350#M02](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000350m02)

**Attach.** Offer the selected application identity, compatibility, scope and supported inquiries to an eligible participant. A managed AppDock installation acting as host accepts a distinct Windows client. A Web-accessible host can serve a browser and compatible Windows and Android clients. One offer cannot imply the other.

#### ARC-SBX-A01-000350#P03

[Physical assignment ARC-SBX-A01-000350#M03](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000350m03)

**Close.** Quiesce new work, establish the final local boundary and account for accepted obligations, outstanding resources, active writers and future inquiries. Closing a connected client is a different event.

## 3. Failure and recovery test

Close South after acceptance but before dispatch. North must retain the order for its promised lifetime. Remove the Web offer. The managed use can survive, but the phone cannot infer an endpoint. End the sole foreground process before its unfinished local calculation completes and preserve only established effects.

## 4. Permitted variation

**BOUNDED_OPEN.** The operator may colocate services or separate processes. Require a supported lifetime, explicit resource and recovery terms and an enforceable authority boundary. The platform may activate the role without deciding membership or an analytical result.
