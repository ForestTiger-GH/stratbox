# Which decisions stay on Windows?

**The client owns the selected workspace, unfinished edits and what it can safely show. The selected application retains admission and recovery authority, including on a host-capable installation.**

Proposed physical architecture, edition 1. Apply the [composition rules](../../01-Stratbox/05-Repository-architecture/01-Repository-composition.md). Unless stated otherwise, module paths below start at `stratbox-windows/src/stratbox_windows/`. A physical assignment identifies who realizes an operation. The linked port and its bindings govern use.

## Contents

1. Package boundary and material.
2. Modules and decision rights.
3. Isolation, recovery and change.

## 1. Package boundary and material

**FIXED.** The `stratbox-windows` project owns `pyproject.toml` for the interactive unit and `appdock/manifest.json` for its managed surface. The standalone entry is `__main__.py`. The managed entry is `adapters/appdock/entry.py`. Both enter `startup/composition.py` after validation. The Engine project separately owns the managed host role. A host-capable installation can include both units without importing the interactive bootstrap into E. A connecting installation needs the compatible presentation and connection profile only.

In the existing Windows tree a declared statistical release differs from the currently examined library release. The activation declaration and the context checked by the adapter also have distinct version labels. These are separate compatibility questions. Matching the application name or comparing those labels alone cannot decide them. Preserve the existing early activation check. Require an effective combination of surface, context, chosen host and operation terms before the first command. Keep recent-history persistence useful for return without making it the host ledger.

`contracts/activation.json` specifies standalone and managed inputs. `contracts/participant.json`, `contracts/web.json` and `contracts/managed.json` are the compatible Engine projections with the corresponding examples under `contracts/examples/` using the same three filenames. `contracts/service.json` controls optional local capabilities. `contracts/journal.json` distinguishes drafts, received evidence and pending transmission. `resources/commands.json`, `resources/strings.json` and `resources/theme.json` provide keyboard semantics, labels and presentation choices. `resources/icons/application.svg` identifies the interactive surface. No resource can grant an operation.

`connections/foreground.py` may import the selected Engine public factory. `connections/web.py` and `connections/managed.py` use the respective contracts and require no local analytical package. `services/selection.py`, `services/placement.py` and `services/activation.py` select local offers. `adapters/appdock/components.py` binds compatible platform components, including graphical or file capabilities, to the same explicit presentation contract. `ui/window.py` and `ui/events.py` own toolkit lifetime and delivery to the interface thread. `interaction/`, `evidence/` and `editor/` consume current view state and typed results. They cannot import an Engine store, a supplier implementation or a domain's private objects.

`journal/store.py` holds permitted local material under a granted profile outside the installation. Separate `preferences/`, `drafts/`, `observations/` and `outbox/` by user, workspace and actual authority. The outbox records possible transmission and original inquiry scope. Never use a recovered queue as permission to resend. A different installation cannot inherit an old workspace grant by copying preferences.

## 2. Modules and decision rights

### Windows activation

[Logical element ARC-SBX-A01-000440](../01-Startup-and-platform-adapters/01-Windows-activation-and-attachment.md#arc-sbx-a01-000440)

#### ARC-SBX-A01-000440#M01

**Activate.** `startup/activation.py` and `adapters/appdock/context.py`

Validate the chosen role, declared contract and effective inputs before constructing a workspace. Reject a failed managed launch without substituting a local invocation.

[Contract ARC-SBX-A01-000440#P01](../01-Startup-and-platform-adapters/01-Windows-activation-and-attachment.md#arc-sbx-a01-000440p01)

#### ARC-SBX-A01-000440#M02

**Attach or depart.** `connections/session.py`

Establish foreground or connected authority and actual scope. On departure separate retained edits, possible contact and known acceptance. Reattach by original identity.

[Contract ARC-SBX-A01-000440#P02](../01-Startup-and-platform-adapters/01-Windows-activation-and-attachment.md#arc-sbx-a01-000440p02)

### Windows interaction controller

[Logical element ARC-SBX-A01-000450](../02-Presentation-and-application-ports/01-Windows-interaction-and-evidence.md#arc-sbx-a01-000450)

#### ARC-SBX-A01-000450#M01

**Prepare.** `interaction/preparation.py`

Resolve accessible commands, choice, input and consequence. Invalidate confirmation when effective terms change. Focus alone cannot submit.

[Contract ARC-SBX-A01-000450#P01](../02-Presentation-and-application-ports/01-Windows-interaction-and-evidence.md#arc-sbx-a01-000450p01)

**Detailed decisions (derived).** [LLD-SBX-A01-002770#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/87-LLD-SBX-A01-002770-Inspection-intent.md#lld-sbx-a01-002770r01)

#### ARC-SBX-A01-000450#M02

**Dispatch.** `interaction/dispatch.py`

Bind the confirmed intent to one active session. Check user, workspace, case, input and view before applying any response on the interface thread.

[Contract ARC-SBX-A01-000450#P02](../02-Presentation-and-application-ports/01-Windows-interaction-and-evidence.md#arc-sbx-a01-000450p02)

**Detailed decisions (derived).** [LLD-SBX-A01-002770#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/87-LLD-SBX-A01-002770-Inspection-intent.md#lld-sbx-a01-002770r03)

#### ARC-SBX-A01-000450#M03

**Observe or act.** `interaction/activity.py`

Relate progress, notices and available actions to their authoritative requests. Recheck authority before cancellation, review or diagnostic sharing.

[Contract ARC-SBX-A01-000450#P03](../02-Presentation-and-application-ports/01-Windows-interaction-and-evidence.md#arc-sbx-a01-000450p03)

### Windows evidence view

[Logical element ARC-SBX-A01-000460](../02-Presentation-and-application-ports/01-Windows-interaction-and-evidence.md#arc-sbx-a01-000460)

#### ARC-SBX-A01-000460#M01

**Inspect.** `evidence/inspection.py`

Compare returned selection, support, exclusions and independent checks. Preserve a decisive missing premise across a device handover.

[Contract ARC-SBX-A01-000460#P01](../02-Presentation-and-application-ports/01-Windows-interaction-and-evidence.md#arc-sbx-a01-000460p01)

**Detailed decisions (derived).** [LLD-SBX-A01-001530#R03](../../../05-LLD/01-Stratbox/02-Source-methods/163-LLD-SBX-A01-001530-Population-revisions.md#lld-sbx-a01-001530r03) · [LLD-SBX-A01-002370#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/41-LLD-SBX-A01-002370-Adjusted-evidence.md#lld-sbx-a01-002370r01)

#### ARC-SBX-A01-000460#M02

**Explore.** `evidence/charts.py`

Relate marks and reduced intervals to original dates, fitted positions and gaps. Treat a refit as a separately confirmed analytical request.

[Contract ARC-SBX-A01-000460#P02](../02-Presentation-and-application-ports/01-Windows-interaction-and-evidence.md#arc-sbx-a01-000460p02)

#### ARC-SBX-A01-000460#M03

**Preserve accessibility.** `evidence/accessibility.py`

Preserve selected row, unit, warning, focus and next action under changes of size, contrast, input mode or motion.

[Contract ARC-SBX-A01-000460#P03](../02-Presentation-and-application-ports/01-Windows-interaction-and-evidence.md#arc-sbx-a01-000460p03)

**Detailed decisions (derived).** [LLD-SBX-A01-002780#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/89-LLD-SBX-A01-002780-Equivalent-readings.md#lld-sbx-a01-002780r02)

### Windows document editor

[Logical element ARC-SBX-A01-000470](../02-Presentation-and-application-ports/01-Windows-interaction-and-evidence.md#arc-sbx-a01-000470)

#### ARC-SBX-A01-000470#M01

**Edit.** `editor/draft.py`

Bind a paste or revision to the active scenario, coordinates and locale. Preserve an unfinished change across redraw and reconcile a failed reload by actual version.

[Contract ARC-SBX-A01-000470#P01](../02-Presentation-and-application-ports/01-Windows-interaction-and-evidence.md#arc-sbx-a01-000470p01)

#### ARC-SBX-A01-000470#M02

**Qualify a file.** `editor/file.py`

Qualify the selected file and required retained features. Preserve original material on lossy conversion and distinguish a current file from a historical delivery.

[Contract ARC-SBX-A01-000470#P02](../02-Presentation-and-application-ports/01-Windows-interaction-and-evidence.md#arc-sbx-a01-000470p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000530#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/23-LLD-SBX-A01-000530-Editable-return.md#lld-sbx-a01-000530r04)

#### ARC-SBX-A01-000470#M03

**Render or export.** `editor/output.py`

Compare the approved reading with actual preview, delivered copy and print extent. Require a new decision when shortening alters what is supported.

[Contract ARC-SBX-A01-000470#P03](../02-Presentation-and-application-ports/01-Windows-interaction-and-evidence.md#arc-sbx-a01-000470p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000620#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/41-LLD-SBX-A01-000620-Exact-and-displayed-values.md#lld-sbx-a01-000620r04)

### Local case journal

[Logical element ARC-SBX-A01-000480](../03-Local-state-ownership/01-Local-recovery-and-history.md#arc-sbx-a01-000480)

#### ARC-SBX-A01-000480#M01

**Checkpoint.** `journal/checkpoint.py`

Capture permitted unsent content and last observations with their owner, volatile extent and possible transmission. Distinguish an observed status from a saved receipt.

[Contract ARC-SBX-A01-000480#P01](../03-Local-state-ownership/01-Local-recovery-and-history.md#arc-sbx-a01-000480p01)

#### ARC-SBX-A01-000480#M02

**Reopen.** `journal/reopening.py`

Check active rights, intervening changes and original decisions before restoring a working position. Preserve gaps and unresolved service outcomes.

[Contract ARC-SBX-A01-000480#P02](../03-Local-state-ownership/01-Local-recovery-and-history.md#arc-sbx-a01-000480p02)

## 3. Isolation, recovery and change

At `tests/contracts/test_activation_pair.py` vary the surface contract, context edition and effective host independently. At `tests/contracts/test_remote_only.py` remove domain packages and the local Engine, attach to a compatible host and fetch the permitted answer. Add the foreground factory and repeat locally within its narrower lifetime. Compare only the supported scope.

Use `tests/interaction/test_workspace_switch.py` for a late reply after changing account and a keyboard action after focus moves. `tests/journal/test_save_then_disconnect.py` separates a committed save from a failed reload and a possible submission. `tests/evidence/test_reduced_view.py` challenges a clipped minus sign and missing warning. A toolkit change is bounded by these outcomes, the activation boundary and accessible input behavior.
