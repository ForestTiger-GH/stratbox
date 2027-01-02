# What travels with Forecast?

**The same Python package owns authored values and the meaning of decisions in either checkout. An authoritative collection, a connection to facts and a channel to recipients are three separate selections.**

Proposed physical architecture, edition 1. Apply the [composition rules](../../01-Stratbox/05-Repository-architecture/01-Repository-composition.md). Unless stated otherwise, module paths below start at `stratbox/src/stratbox_forecast/`. A physical assignment identifies who realizes an operation. The linked port and its bindings govern use.

## Contents

1. Package boundary and material.
2. Modules and decision rights.
3. Isolation, recovery and change.

## 1. Package boundary and material

**FIXED.** The sibling package `stratbox_forecast` has its own public entry in `__init__.py`. Its project material begins at `stratbox/packaging/forecast/` with `pyproject.toml`, `README.md`, `LICENSE` and `.gitignore`. It describes a standalone root with the unit under `src/stratbox_forecast/`. In the shared tree the packaging directory holds only these project files. Use the sibling source directly. For a separately supplied project, map those four files to `stratbox-forecast/`, move the package intact to `stratbox-forecast/src/stratbox_forecast/` and map `stratbox/tests/forecast/` to `stratbox-forecast/tests/`. Test paths below and the common test rules use this **Forecast** test root. This is a one-origin projection. No second working copy or installation is required. Separate metadata prevents the statistical finder from becoming responsible for Forecast.

The present nested forecast modules use shared library errors and the statistical SDK imports their models. An independent document reader would inherit a statistical startup dependency. Keep the useful separation of document and local repository, move their target contracts inside F and reject a shim that silently reopens a different collection. A local database can implement ordering only after demonstrating the selected retention and inquiry terms.

In `contracts/` include `document.json` for positions, assumptions, notes, original extent and versions, `evaluation.json` for forecast calculations, `review.json` for appointments and effective acts, `history.json` for conditional decisions, `exchange.json` for contributions and handover and `circulation.json` for authorized copies. `actuals.json` there defines the optional correspondence to the statistical selection. `service.json` is the F caller profile. `resources/columns.json` and `resources/conventions.json` define supported tabular profiles and calculations. `resources/review.json` defines review forms and no standing grants.

`entry/` selects and dispatches. `documents/` and `calculation/` work from document terms without importing the application or actuals. `assessment/` consumes qualified supplied observations. `combination/` produces proposals. `exchange/` maps bounded evidence and authority records. `review/`, `issue/` and `circulation/` use explicit decision, contact and channel interfaces. `history/` implements the local decision contract or delegates conditional operations to one selected authority. The caller side of supplier selection is `services/selection.py`, followed by `services/activation.py`. `services/contacts.py` resolves contact evidence and `services/channel.py` submits or inquires only on an explicit grant. Contacts cannot confer an appointment.

Use a separate granted Forecast root. `originals/` retains submitted material where required. `records/` retains recognized positions and authored inputs. `universe/` contains accepted integrated projections in their own role where that capability is selected. No mandatory intermediate representation or factual store. `history/` holds version, review, designation and attempt evidence with separate rights. The directory spelling supplies no authority. A shared application selects a single effective order, with local material acting only within its granted role. A document can remain editable after losing the right to decide a shared question.

## 2. Modules and decision rights

### Forecast package entry

[Logical element ARC-SBX-A01-000260](../01-Portable-package/01-Forecast-entry-and-portability.md#arc-sbx-a01-000260)

#### ARC-SBX-A01-000260#M01

**Open a contribution.** `entry/opening.py` and `documents/tables.py`

Open supplied tables, direct inputs and earlier editions under their actual profile. Separate received bytes from recognized entries and show missing parts.

[Contract ARC-SBX-A01-000260#P01](../01-Portable-package/01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p01)

#### ARC-SBX-A01-000260#M02

**Resolve a package.** `entry/origin.py`

Verify the active package, definitions and collection independently. Refuse mixed origins and expose the supported subset without acquiring an optional service.

[Contract ARC-SBX-A01-000260#P02](../01-Portable-package/01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p02)

#### ARC-SBX-A01-000260#M03

**Dispatch a document action.** `entry/dispatch.py`

Bind operation, actor, right and exact document before routing. A local edit cannot accidentally enter a shared decision channel.

[Contract ARC-SBX-A01-000260#P03](../01-Portable-package/01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03)

### Forecast exchange

[Logical element ARC-SBX-A01-000270](../01-Portable-package/01-Forecast-entry-and-portability.md#arc-sbx-a01-000270)

#### ARC-SBX-A01-000270#M01

**Offer a selection.** `exchange/selection.py`

Qualify a factual link or offer an identified forecast position to the receiving owner. Record acceptance for this role and destination only.

[Contract ARC-SBX-A01-000270#P01](../01-Portable-package/01-Forecast-entry-and-portability.md#arc-sbx-a01-000270p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000150#R02](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/01-LLD-SBX-A01-000150-Universe-admission.md#lld-sbx-a01-000150r02)

#### ARC-SBX-A01-000270#M02

**Transfer a collection.** `exchange/collection.py`

Inventory transferred evidence, missing obligations and attributable versions. Compare with what a fresh recipient can actually recover.

[Contract ARC-SBX-A01-000270#P02](../01-Portable-package/01-Forecast-entry-and-portability.md#arc-sbx-a01-000270p02)

#### ARC-SBX-A01-000270#M03

**Transfer control.** `exchange/custody.py`

Fence competing decision holders at an explicit boundary. Carry prior inquiry terms and identify any interval lacking a custodian.

[Contract ARC-SBX-A01-000270#P03](../01-Portable-package/01-Forecast-entry-and-portability.md#arc-sbx-a01-000270p03)

### Document and position register

[Logical element ARC-SBX-A01-000280](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280)

#### ARC-SBX-A01-000280#M01

**Recognize.** `documents/recognition.py`

Resolve scenario, period, units, locale and source coordinates. Keep ambiguous matches and unsupported cached formulas outside accepted input.

[Contract ARC-SBX-A01-000280#P01](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p01)

#### ARC-SBX-A01-000280#M02

**Compare versions.** `documents/comparison.py`

Compare stable positions, notes, evidence and visibility across moves. Distinguish correction from a competing contribution.

[Contract ARC-SBX-A01-000280#P02](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p02)

#### ARC-SBX-A01-000280#M03

**Apply a change.** `documents/revision.py`

Condition a complete replacement on the effective predecessor and authority. Record attribution and the disposition together. Treat undo as another proposal.

[Contract ARC-SBX-A01-000280#P03](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p03)

#### ARC-SBX-A01-000280#M04

**Retain a reviewed view.** `documents/evidence.py`

Return permitted original, revision and shown representation independently. Preserve the decision record after authorized material expiry.

[Contract ARC-SBX-A01-000280#P04](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p04)

**Detailed decisions (derived).** [LLD-SBX-A01-000730#R05](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/63-LLD-SBX-A01-000730-Issued-treatment.md#lld-sbx-a01-000730r05)

### Projection calculator

[Logical element ARC-SBX-A01-000290](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000290)

#### ARC-SBX-A01-000290#M01

**Evaluate.** `calculation/expression.py`

Resolve dependency, entered value, formula and authorized adjustment under one basis. Reassess overrides on revision and preserve discrepancies.

[Contract ARC-SBX-A01-000290#P01](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000290p01)

#### ARC-SBX-A01-000290#M02

**Combine quantities.** `calculation/quantities.py`

Check quantity role, reset, period coverage and weights before combination. Report residual and the smaller supported extent.

[Contract ARC-SBX-A01-000290#P02](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000290p02)

### Forecast assessment

[Logical element ARC-SBX-A01-000300](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000300)

#### ARC-SBX-A01-000300#M01

**Admit evidence.** `assessment/actuals.py`

Test the observed issue and availability for its intended role. Keep information available to the author distinct from a later outcome.

[Contract ARC-SBX-A01-000300#P01](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000300p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000590#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/35-LLD-SBX-A01-000590-Country-correspondence.md#lld-sbx-a01-000590r04) · [LLD-SBX-A01-000760#R04](../../../05-LLD/01-Stratbox/02-Source-methods/09-LLD-SBX-A01-000760-Retail-election.md#lld-sbx-a01-000760r04) · [LLD-SBX-A01-001530#R02](../../../05-LLD/01-Stratbox/02-Source-methods/163-LLD-SBX-A01-001530-Population-revisions.md#lld-sbx-a01-001530r02) · [LLD-SBX-A01-002370#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/41-LLD-SBX-A01-002370-Adjusted-evidence.md#lld-sbx-a01-002370r03)

#### ARC-SBX-A01-000300#M02

**Score.** `assessment/scoring.py`

Match outcome and forecast, freeze loss direction and horizon, and account for unevaluated members. Preserve the earlier assessment when an outcome changes.

[Contract ARC-SBX-A01-000300#P02](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000300p02)

**Detailed decisions (derived).** [LLD-SBX-A01-001780#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/51-LLD-SBX-A01-001780-Panel-reassessment.md#lld-sbx-a01-001780r03) · [LLD-SBX-A01-002090#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/45-LLD-SBX-A01-002090-Statement-support.md#lld-sbx-a01-002090r04) · [LLD-SBX-A01-002370#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/41-LLD-SBX-A01-002370-Adjusted-evidence.md#lld-sbx-a01-002370r04) · [LLD-SBX-A01-002710#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/75-LLD-SBX-A01-002710-Missed-decision.md#lld-sbx-a01-002710r01) · [LLD-SBX-A01-002720#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/77-LLD-SBX-A01-002720-Predictive-gain.md#lld-sbx-a01-002720r03)

#### ARC-SBX-A01-000300#M03

**Select at a deadline.** `assessment/deadline.py`

Rebuild the usable comparison history at the decision time. Exclude an error that became known later.

[Contract ARC-SBX-A01-000300#P03](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000300p03)

**Detailed decisions (derived).** [LLD-SBX-A01-002700#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/73-LLD-SBX-A01-002700-Origin-evidence.md#lld-sbx-a01-002700r02)

### Contributor combination

[Logical element ARC-SBX-A01-000310](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000310)

#### ARC-SBX-A01-000310#M01

**Assemble.** `combination/panel.py`

Resolve invited and actual contributors by scenario and position. Report absences and changed weights with the proposal.

[Contract ARC-SBX-A01-000310#P01](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000310p01)

#### ARC-SBX-A01-000310#M02

**Reconcile.** `combination/reconciliation.py`

Compare totals and personal identities on common support. Separate changes caused by participation from calculation failures.

[Contract ARC-SBX-A01-000310#P02](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000310p02)

### Review authority

[Logical element ARC-SBX-A01-000320](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000320)

#### ARC-SBX-A01-000320#M01

**Open and assign.** `review/assignment.py`

Bind the exact reviewed body, evidence, act, participant and time terms. Separate advice and assisted drafting from a binding response.

[Contract ARC-SBX-A01-000320#P01](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000320p01)

#### ARC-SBX-A01-000320#M02

**Delegate.** `review/delegation.py`

Order required opinions and delegated responsibilities. Preserve the effective deciding position and every outstanding subordinate response.

[Contract ARC-SBX-A01-000320#P02](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000320p02)

#### ARC-SBX-A01-000320#M03

**Decide.** `review/decision.py`

Check the current mandate, appointment, version and conflicting answers at acceptance. Record answer and standing together. Leave a disconnected attempt open.

[Contract ARC-SBX-A01-000320#P03](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000320p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000540#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/25-LLD-SBX-A01-000540-Returned-file-remedy.md#lld-sbx-a01-000540r02)

#### ARC-SBX-A01-000320#M04

**Require a decision history.** `history/ordering.py` and `history/local.py`

Require one conditional order with current evidence and inquiry by original act. Bind it to the authorized local or hosted history for the selected scope.

[Contract ARC-SBX-A01-000320#P04](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000320p04)

### Forecast issue register

[Logical element ARC-SBX-A01-000330](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000330)

#### ARC-SBX-A01-000330#M01

**Designate or withdraw.** `issue/designation.py`

Order approval-linked issue, withdrawal and inquiry against the intended predecessor. Preserve uncertainty when the answer is lost.

[Contract ARC-SBX-A01-000330#P01](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000330p01)

#### ARC-SBX-A01-000330#M02

**Start another round.** `issue/round.py`

Select the actual starting version and comparison baseline. Carry supported entries with lineage while renewing appointments independently.

[Contract ARC-SBX-A01-000330#P02](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000330p02)

#### ARC-SBX-A01-000330#M03

**Recover standing.** `issue/standing.py`

Recover the effective decision chain and unresolved earlier work. A repeated amount in a new round cannot discharge an old assignment.

[Contract ARC-SBX-A01-000330#P03](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000330p03)

**Detailed decisions (derived).** [LLD-SBX-A01-002720#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/77-LLD-SBX-A01-002720-Predictive-gain.md#lld-sbx-a01-002720r03)

### Circulation manager

[Logical element ARC-SBX-A01-000340](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000340)

#### ARC-SBX-A01-000340#M01

**Authorize copies.** `circulation/audience.py`

Resolve actual recipients, overlaps and copy contents. Check combined disclosure and any authority to proceed with a partial roster.

[Contract ARC-SBX-A01-000340#P01](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000340p01)

#### ARC-SBX-A01-000340#M02

**Submit and reconcile.** `circulation/submission.py`

Revalidate every submission at its governing events. Record possible contact before dispatch and reconcile lost replies by actual attempt.

[Contract ARC-SBX-A01-000340#P02](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000340p02)

#### ARC-SBX-A01-000340#M03

**Stop or correct.** `circulation/correction.py`

Stop future submissions, preserve earlier exposure and address the affected audience. Require a separate grant for corrective delivery.

[Contract ARC-SBX-A01-000340#P03](../03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000340p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000540#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/25-LLD-SBX-A01-000540-Returned-file-remedy.md#lld-sbx-a01-000540r02)

## 3. Isolation, recovery and change

Use `tests/test_combinations.py` for every F row of the origin matrix. Include the same supported workbook and a delimited table in `tests/fixtures/contribution.xlsx` and `tests/fixtures/contribution.csv`, with independently specified outcomes at `tests/fixtures/expectations.json`. In `tests/exchange/test_fresh_reader.py` move the collection, remove C, user defaults and services, open and compare a submission, calculate, retain a note and prepare a reply. Repeat with a missing definition. A matching import must still fail the affected interpretation.

In `tests/review/test_effective_holder.py` race a reassignment against an offline answer. In `tests/circulation/test_changed_destination.py` change one recipient after review and lose another reply after possible contact. Neither a known contact nor a repeated group submission can settle the earlier exposure. Local storage technology is bounded by these obligations. Any second exclusive history or hidden factual dependency reopens the package boundary.
