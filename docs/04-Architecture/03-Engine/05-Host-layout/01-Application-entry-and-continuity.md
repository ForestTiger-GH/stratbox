# Where can the host run without a desktop?

**An Engine installation can accept an obligation and answer for it after every client has left. The authority must be recoverable independently of the user interface.**

Proposed physical architecture, edition 1. Apply the [composition rules](../../01-Stratbox/05-Repository-architecture/01-Repository-composition.md). Unless stated otherwise, module paths below start at `stratbox-engine/src/stratbox_engine/`. A physical assignment identifies who realizes an operation. The linked port and its bindings govern use.

## Contents

1. Package boundary and material.
2. Modules and decision rights.
3. Isolation, recovery and change.

## 1. Package boundary and material

**FIXED.** The `stratbox-engine` project owns `src/stratbox_engine/` and its independent `pyproject.toml`. `composition/foreground.py` is the public foreground factory exported at the package entry. `__main__.py` is the independent Web host entry. `appdock/manifest.json` at the project root names `composition/managed.py` for the managed host role. Each entry passes through `composition/authority.py`. `composition/worker.py` is the supervised worker entry for an already admitted obligation. It has no authority to open intake. The current Windows composition binds local stores and execution services within an application bootstrap. Reusing that bootstrap for a host would make a user's runtime a prerequisite for another client's recovery.

Under `contracts/` the Engine owns `participant.json` for common application requests, responses, inquiry and continuity, `managed.json` for managed activation and attachment, `web.json` for browser and machine participation, `worker.json` for attempts and reports, `continuity.json` for the ordered store, `mandate.json` for grants and `exposure.json` for cumulative release. `service.json` is the caller profile. `contracts/examples/` contains `participant.json`, `managed.json` and `web.json` with accepted and rejected examples for each respective channel. The examples are versioned with their contracts. W and A take bounded projections. A machine participant uses the published Web profile and the common participant terms.

`resources/profiles/foreground.json`, `resources/profiles/web.json` and `resources/profiles/managed.json` declare required capabilities, supported lifetimes and absence cases. `resources/site/index.html`, `resources/site/client.js` and `resources/site/style.css` provide the browser surface. Site resources can present a result only through the current session. A static copy cannot act for the host. `transport/network.py` binds the authorized network endpoint for Web clients. `transport/managed.py` binds the second managed installation. `transport/local.py` is a local call adapter. Each reaches the same admission, inquiry, session and disclosure decisions.

`composition/` wires the selected scope and grants. `cases/`, `investigation/` and `watches/` use explicit decision and time contracts. `workers/` asks `participants/statistics.py` or `participants/forecast.py` to bind selected public entries. `participants/review.py` supplies the conditional history interface required by an attached Forecast authority. `services/selection.py`, `services/placement.py` and `services/activation.py` select an optional provider. `continuity/` cannot import a UI or a task implementation. `identity/` and `disclosure/` supply current guards at each effect point. `browser/` and `transport/` can ask for authorized observations and actions. They cannot write decision records directly.

The operational root is granted outside the repository. Its `decisions/` retains the authoritative order, `attempts/` and `reservations/` retain recoverable obligations, `evidence/` holds protected references and `recovery/` receives isolated candidate restores. These are storage roles under one decision boundary. A transactional deployment maps them to corresponding partitions. Independent file writes cannot satisfy a joint decision. Attachments, domain selections and external effects retain their own custodians. Reject durable operations when the selected store lacks a required guarantee.

## 2. Modules and decision rights

### Application composition

[Logical element ARC-SBX-A01-000350](../01-Host-and-client-topology/01-Application-authority-and-placement.md#arc-sbx-a01-000350)

#### ARC-SBX-A01-000350#M01

**Open an authority.** `composition/authority.py` and `composition/profiles.py`

Select effective scope, profile, history and fencing evidence at startup. Hold overlapping exclusive work when an earlier writer may still act.

[Contract ARC-SBX-A01-000350#P01](../01-Host-and-client-topology/01-Application-authority-and-placement.md#arc-sbx-a01-000350p01)

#### ARC-SBX-A01-000350#M02

**Attach.** `composition/attachment.py`

Offer the actual authority, compatibility and inquiry scope on the selected channel. Verify a separate installation for managed attachment.

[Contract ARC-SBX-A01-000350#P02](../01-Host-and-client-topology/01-Application-authority-and-placement.md#arc-sbx-a01-000350p02)

#### ARC-SBX-A01-000350#M03

**Close.** `composition/shutdown.py`

Quiesce intake and inventory accepted obligations, outstanding writers and recovery points before ending this authority. Treat client departure separately.

[Contract ARC-SBX-A01-000350#P03](../01-Host-and-client-topology/01-Application-authority-and-placement.md#arc-sbx-a01-000350p03)

### Request authority

[Logical element ARC-SBX-A01-000360](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360)

#### ARC-SBX-A01-000360#M01

**Admit.** `cases/admission.py`

Bind one disposition to reviewed terms and the effective mandate. Preserve the dispatch obligation in the same durable decision as acceptance.

[Contract ARC-SBX-A01-000360#P01](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000140#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/05-LLD-SBX-A01-000140-Analytical-invocation.md#lld-sbx-a01-000140r03) · [LLD-SBX-A01-002770#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/87-LLD-SBX-A01-002770-Inspection-intent.md#lld-sbx-a01-002770r02)

#### ARC-SBX-A01-000360#M02

**Inquire.** `cases/inquiry.py`

Resolve an original intention across attempts and report the supported interval and gaps. Reading an unknown reference cannot submit it.

[Contract ARC-SBX-A01-000360#P02](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000180#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/09-LLD-SBX-A01-000180-Notebook-custody.md#lld-sbx-a01-000180r03) · [LLD-SBX-A01-002260#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/19-LLD-SBX-A01-002260-Seasonal-attempt.md#lld-sbx-a01-002260r04) · [LLD-SBX-A01-002370#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/41-LLD-SBX-A01-002370-Adjusted-evidence.md#lld-sbx-a01-002370r01) · [LLD-SBX-A01-002770#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/87-LLD-SBX-A01-002770-Inspection-intent.md#lld-sbx-a01-002770r02)

#### ARC-SBX-A01-000360#M03

**Resume a case.** `cases/resumption.py`

Rebuild the authorized conversation, individual cursor and pending decisions. Apply the disclosure decision to the resumed view.

[Contract ARC-SBX-A01-000360#P03](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p03)

#### ARC-SBX-A01-000360#M04

**Close intake for an intention.** `cases/exclusion.py`

Order an authorized intake closure against admission of that intention. Preserve the undertaking if it already won.

[Contract ARC-SBX-A01-000360#P04](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p04)

### Investigation controller

[Logical element ARC-SBX-A01-000370](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000370)

#### ARC-SBX-A01-000370#M01

**Bind discretion.** `investigation/scope.py`

Bind permitted inquiry steps, cost, consequences and stop conditions. Require fresh authority to widen the objective.

[Contract ARC-SBX-A01-000370#P01](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000370p01)

#### ARC-SBX-A01-000370#M02

**Request input.** `investigation/questions.py`

Record the exact outstanding question and eligible respondent. Resume only the branch supported by the returned answer.

[Contract ARC-SBX-A01-000370#P02](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000370p02)

#### ARC-SBX-A01-000370#M03

**Close or derive.** `investigation/closure.py`

End the discretionary scope, retain prior obligations and bound any reusable procedure by demonstrated evidence.

[Contract ARC-SBX-A01-000370#P03](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000370p03)

### Watch coordinator

[Logical element ARC-SBX-A01-000380](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000380)

#### ARC-SBX-A01-000380#M01

**Register or move.** `watches/schedule.py`

Assign clock, windows, subscribers and responsibility across transfer. Preserve uncovered periods when a schedule moves.

[Contract ARC-SBX-A01-000380#P01](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000380p01)

#### ARC-SBX-A01-000380#M02

**Classify a visit.** `watches/coverage.py`

Compare visit and return times against the due interval. Carry late, missed and unobservable portions through later success.

[Contract ARC-SBX-A01-000380#P02](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000380p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000080#R04](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/05-LLD-SBX-A01-000080-Observation-windows.md#lld-sbx-a01-000080r04)

#### ARC-SBX-A01-000380#M03

**Order follow-up.** `watches/followup.py`

Order subscriber-specific consequences against an attributed observation. Retain the observation through notice failure or a changed destination.

[Contract ARC-SBX-A01-000380#P03](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000380p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000090#R03](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/07-LLD-SBX-A01-000090-Publication-notices.md#lld-sbx-a01-000090r03)

### Worker supervisor

[Logical element ARC-SBX-A01-000390](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000390)

#### ARC-SBX-A01-000390#M01

**Dispatch.** `workers/dispatch.py` and `workers/capacity.py`

Claim an admitted obligation under current authority. Reserve shared capacity, check remaining limits and bind an attempt before dispatch.

[Contract ARC-SBX-A01-000390#P01](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000390p01)

#### ARC-SBX-A01-000390#M02

**Stop and settle.** `workers/withdrawal.py`

Order a scoped stop against completion and outstanding obligations. Keep effects open and preserve work still owed to another consumer.

[Contract ARC-SBX-A01-000390#P02](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000390p02)

#### ARC-SBX-A01-000390#M03

**Contain blocked work.** `workers/containment.py`

Retain the first failed prerequisite, protected partial results, remaining budget and conditions for continuation.

[Contract ARC-SBX-A01-000390#P03](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000390p03)

#### ARC-SBX-A01-000390#M04

**Return an outcome.** `workers/report.py`

Validate attribution and active attempt before accepting a result. Record late effects separately from job completion.

[Contract ARC-SBX-A01-000390#P04](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000390p04)

### Application continuity store

[Logical element ARC-SBX-A01-000400](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400)

#### ARC-SBX-A01-000400#M01

**Order a change.** `continuity/order.py` and `continuity/store.py`

Condition decision, state, grant, reservation and required follow-up on one effective order. Recover an existing disposition on an eligible repeat.

[Contract ARC-SBX-A01-000400#P01](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p01)

#### ARC-SBX-A01-000400#M02

**Restore or transfer.** `continuity/recovery.py`

Verify independent recovery authority, restore a consistent isolated interval and establish exclusion of old actors before enabling conflicting work.

[Contract ARC-SBX-A01-000400#P02](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p02)

#### ARC-SBX-A01-000400#M03

**Read or import history.** `continuity/history.py`

Return permitted records, missing intervals and remaining references. Identify imported user history separately from effective decisions.

[Contract ARC-SBX-A01-000400#P03](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p03)

#### ARC-SBX-A01-000400#M04

**Retire.** `continuity/retirement.py`

Order the end of intake, assign surviving duties and record inquiry terms. Preserve missing history across a successful transfer.

[Contract ARC-SBX-A01-000400#P04](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p04)

### Session and mandate authority

[Logical element ARC-SBX-A01-000410](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410)

#### ARC-SBX-A01-000410#M01

**Establish a session.** `identity/session.py`

Verify authority, participant, capacity, workspace, applicable client and term. Require a separately established mandate for recovery.

[Contract ARC-SBX-A01-000410#P01](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p01)

#### ARC-SBX-A01-000410#M02

**Authorize at use.** `identity/authorization.py`

Test the exact act, object, purpose, audience and acting chain against the current grant at the deciding event. Decline an unsupported downstream guarantee.

[Contract ARC-SBX-A01-000410#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000380#R04](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/19-LLD-SBX-A01-000380-Methodology-edition.md#lld-sbx-a01-000380r04) · [LLD-SBX-A01-000740#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/65-LLD-SBX-A01-000740-Service-at-invocation.md#lld-sbx-a01-000740r02) · [LLD-SBX-A01-000810#R03](../../../05-LLD/01-Stratbox/02-Source-methods/19-LLD-SBX-A01-000810-Retail-custody.md#lld-sbx-a01-000810r03) · [LLD-SBX-A01-001770#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/49-LLD-SBX-A01-001770-Panel-traversal.md#lld-sbx-a01-001770r02) · [LLD-SBX-A01-002050#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/37-LLD-SBX-A01-002050-Indicator-transfer.md#lld-sbx-a01-002050r02) · [LLD-SBX-A01-002070#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/41-LLD-SBX-A01-002070-Candidate-method.md#lld-sbx-a01-002070r01) · [LLD-SBX-A01-002080#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/43-LLD-SBX-A01-002080-Method-decision.md#lld-sbx-a01-002080r02) · [LLD-SBX-A01-002260#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/19-LLD-SBX-A01-002260-Seasonal-attempt.md#lld-sbx-a01-002260r01) · [LLD-SBX-A01-002290#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/25-LLD-SBX-A01-002290-Seasonal-diagnostics.md#lld-sbx-a01-002290r01) · [LLD-SBX-A01-002300#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/27-LLD-SBX-A01-002300-Seasonal-verdict.md#lld-sbx-a01-002300r04) · [LLD-SBX-A01-002560#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/45-LLD-SBX-A01-002560-Search-family.md#lld-sbx-a01-002560r01) · [LLD-SBX-A01-002590#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/51-LLD-SBX-A01-002590-Search-interruption.md#lld-sbx-a01-002590r03) · [LLD-SBX-A01-002660#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/65-LLD-SBX-A01-002660-Reserved-observations.md#lld-sbx-a01-002660r03) · [LLD-SBX-A01-002750#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/83-LLD-SBX-A01-002750-Permitted-order.md#lld-sbx-a01-002750r01) · [LLD-SBX-A01-002770#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/87-LLD-SBX-A01-002770-Inspection-intent.md#lld-sbx-a01-002770r04)

#### ARC-SBX-A01-000410#M03

**End or narrow.** `identity/revocation.py`

Order changes of right against uses and invalidate affected contexts. Preserve authorized evidence of earlier disclosures.

[Contract ARC-SBX-A01-000410#P03](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p03)

### Disclosure authority

[Logical element ARC-SBX-A01-000420](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420)

#### ARC-SBX-A01-000420#M01

**Select permitted material.** `disclosure/selection.py`

Apply visibility before counts, rank or pagination. Present the actual candidate response, including indirect signals, to the exposure check.

[Contract ARC-SBX-A01-000420#P01](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000320#R01](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/09-LLD-SBX-A01-000320-Visible-catalogue.md#lld-sbx-a01-000320r01) · [LLD-SBX-A01-001880#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/71-LLD-SBX-A01-001880-Contribution-selection.md#lld-sbx-a01-001880r01) · [LLD-SBX-A01-001940#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/83-LLD-SBX-A01-001940-Peer-rank.md#lld-sbx-a01-001940r01) · [LLD-SBX-A01-002100#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/47-LLD-SBX-A01-002100-Correction-disclosure.md#lld-sbx-a01-002100r01) · [LLD-SBX-A01-002390#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/119-LLD-SBX-A01-002390-Equivalent-quantities.md#lld-sbx-a01-002390r01) · [LLD-SBX-A01-002410#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/123-LLD-SBX-A01-002410-Connection-scope.md#lld-sbx-a01-002410r03) · [LLD-SBX-A01-002560#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/45-LLD-SBX-A01-002560-Search-family.md#lld-sbx-a01-002560r01) · [LLD-SBX-A01-002750#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/83-LLD-SBX-A01-002750-Permitted-order.md#lld-sbx-a01-002750r01)

#### ARC-SBX-A01-000420#M02

**Release.** `disclosure/release.py`

Reserve cumulative exposure against prior and concurrent answers. Revalidate that reservation at the actual release and preserve possible exposure after loss.

[Contract ARC-SBX-A01-000420#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000310#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/13-LLD-SBX-A01-000310-Evidence-for-a-bounded-question.md#lld-sbx-a01-000310r04) · [LLD-SBX-A01-000320#R04](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/09-LLD-SBX-A01-000320-Visible-catalogue.md#lld-sbx-a01-000320r04) · [LLD-SBX-A01-000410#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/05-LLD-SBX-A01-000410-Explanation-replies.md#lld-sbx-a01-000410r04) · [LLD-SBX-A01-000430#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/09-LLD-SBX-A01-000430-Delivered-explanation-corrections.md#lld-sbx-a01-000430r04) · [LLD-SBX-A01-000490#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/15-LLD-SBX-A01-000490-Reader-corrections.md#lld-sbx-a01-000490r03) · [LLD-SBX-A01-000630#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/43-LLD-SBX-A01-000630-Economic-reading-assurance.md#lld-sbx-a01-000630r03) · [LLD-SBX-A01-000690#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/55-LLD-SBX-A01-000690-Numeric-copy.md#lld-sbx-a01-000690r03) · [LLD-SBX-A01-000700#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/57-LLD-SBX-A01-000700-Detached-conclusion.md#lld-sbx-a01-000700r04) · [LLD-SBX-A01-000730#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/63-LLD-SBX-A01-000730-Issued-treatment.md#lld-sbx-a01-000730r04) · [LLD-SBX-A01-000780#R03](../../../05-LLD/01-Stratbox/02-Source-methods/13-LLD-SBX-A01-000780-Retail-positions.md#lld-sbx-a01-000780r03) · [LLD-SBX-A01-000840#R04](../../../05-LLD/01-Stratbox/02-Source-methods/25-LLD-SBX-A01-000840-Office-density.md#lld-sbx-a01-000840r04) · [LLD-SBX-A01-000900#R04](../../../05-LLD/01-Stratbox/02-Source-methods/37-LLD-SBX-A01-000900-Overdue-share.md#lld-sbx-a01-000900r04) · [LLD-SBX-A01-000930#R03](../../../05-LLD/01-Stratbox/02-Source-methods/43-LLD-SBX-A01-000930-Industry-history.md#lld-sbx-a01-000930r03) · [LLD-SBX-A01-000980#R04](../../../05-LLD/01-Stratbox/02-Source-methods/53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980r04) · [LLD-SBX-A01-000990#R05](../../../05-LLD/01-Stratbox/02-Source-methods/55-LLD-SBX-A01-000990-Statement-expressions.md#lld-sbx-a01-000990r05) · [LLD-SBX-A01-001000#R04](../../../05-LLD/01-Stratbox/02-Source-methods/57-LLD-SBX-A01-001000-Reported-indicators.md#lld-sbx-a01-001000r04) · [LLD-SBX-A01-001010#R04](../../../05-LLD/01-Stratbox/02-Source-methods/59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010r04) · [LLD-SBX-A01-001030#R04](../../../05-LLD/01-Stratbox/02-Source-methods/63-LLD-SBX-A01-001030-Form-handover.md#lld-sbx-a01-001030r04) · [LLD-SBX-A01-001080#R03](../../../05-LLD/01-Stratbox/02-Source-methods/73-LLD-SBX-A01-001080-Survey-handover.md#lld-sbx-a01-001080r03) · [LLD-SBX-A01-001160#R04](../../../05-LLD/01-Stratbox/02-Source-methods/89-LLD-SBX-A01-001160-Credit-edition.md#lld-sbx-a01-001160r04) · [LLD-SBX-A01-001240#R03](../../../05-LLD/01-Stratbox/02-Source-methods/105-LLD-SBX-A01-001240-Register-disclosure.md#lld-sbx-a01-001240r03) · [LLD-SBX-A01-001300#R04](../../../05-LLD/01-Stratbox/02-Source-methods/117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r04) · [LLD-SBX-A01-001530#R03](../../../05-LLD/01-Stratbox/02-Source-methods/163-LLD-SBX-A01-001530-Population-revisions.md#lld-sbx-a01-001530r03) · [LLD-SBX-A01-001620#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/19-LLD-SBX-A01-001620-Window-differences.md#lld-sbx-a01-001620r03) · [LLD-SBX-A01-001750#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/45-LLD-SBX-A01-001750-Panel-outcomes.md#lld-sbx-a01-001750r04) · [LLD-SBX-A01-001770#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/49-LLD-SBX-A01-001770-Panel-traversal.md#lld-sbx-a01-001770r04) · [LLD-SBX-A01-001800#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/55-LLD-SBX-A01-001800-Per-unit-change.md#lld-sbx-a01-001800r04) · [LLD-SBX-A01-001830#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r04) · [LLD-SBX-A01-001840#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840r04) · [LLD-SBX-A01-001850#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r04) · [LLD-SBX-A01-001860#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/67-LLD-SBX-A01-001860-Residual-feasibility.md#lld-sbx-a01-001860r04) · [LLD-SBX-A01-001880#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/71-LLD-SBX-A01-001880-Contribution-selection.md#lld-sbx-a01-001880r03) · [LLD-SBX-A01-001940#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/83-LLD-SBX-A01-001940-Peer-rank.md#lld-sbx-a01-001940r04) · [LLD-SBX-A01-001950#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/85-LLD-SBX-A01-001950-Peer-reference.md#lld-sbx-a01-001950r04) · [LLD-SBX-A01-001960#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/87-LLD-SBX-A01-001960-Historical-run.md#lld-sbx-a01-001960r04) · [LLD-SBX-A01-001980#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/91-LLD-SBX-A01-001980-Explanation-support.md#lld-sbx-a01-001980r04) · [LLD-SBX-A01-002100#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/47-LLD-SBX-A01-002100-Correction-disclosure.md#lld-sbx-a01-002100r04) · [LLD-SBX-A01-002110#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/49-LLD-SBX-A01-002110-Interpretation-repair.md#lld-sbx-a01-002110r03) · [LLD-SBX-A01-002360#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/39-LLD-SBX-A01-002360-Adjusted-issue.md#lld-sbx-a01-002360r04) · [LLD-SBX-A01-002370#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/41-LLD-SBX-A01-002370-Adjusted-evidence.md#lld-sbx-a01-002370r02) · [LLD-SBX-A01-002400#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/121-LLD-SBX-A01-002400-Counterpart-roles.md#lld-sbx-a01-002400r03) · [LLD-SBX-A01-002410#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/123-LLD-SBX-A01-002410-Connection-scope.md#lld-sbx-a01-002410r03) · [LLD-SBX-A01-002430#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/127-LLD-SBX-A01-002430-Eligible-remainder.md#lld-sbx-a01-002430r03) · [LLD-SBX-A01-002590#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/51-LLD-SBX-A01-002590-Search-interruption.md#lld-sbx-a01-002590r04) · [LLD-SBX-A01-002660#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/65-LLD-SBX-A01-002660-Reserved-observations.md#lld-sbx-a01-002660r03) · [LLD-SBX-A01-002750#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/83-LLD-SBX-A01-002750-Permitted-order.md#lld-sbx-a01-002750r03) · [LLD-SBX-A01-002800#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/93-LLD-SBX-A01-002800-Detached-association.md#lld-sbx-a01-002800r03)

### Browser interface

[Logical element ARC-SBX-A01-000430](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000430)

#### ARC-SBX-A01-000430#M01

**Enter or refresh.** `browser/context.py`

Bind site and session on access or refresh. Conceal a prior view through an unresolved change of host or capacity.

[Contract ARC-SBX-A01-000430#P01](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000430p01)

#### ARC-SBX-A01-000430#M02

**Interact.** `browser/actions.py`

Submit an eligible interaction or ask about the original disposition. Preserve request identity through activity, withdrawal and late responses.

[Contract ARC-SBX-A01-000430#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000430p02)

**Detailed decisions (derived).** [LLD-SBX-A01-002770#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/87-LLD-SBX-A01-002770-Inspection-intent.md#lld-sbx-a01-002770r03)

#### ARC-SBX-A01-000430#M03

**Leave.** `browser/departure.py`

Distinguish closing a tab from ending a session. Explain surviving work and the scope of any remaining access.

[Contract ARC-SBX-A01-000430#P03](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000430p03)

## 3. Isolation, recovery and change

Use `tests/contracts/test_without_desktop.py` to remove W and the UI runtime entirely. Submit in a browser, withdraw where supported, inquire from a machine participant, close the browser and reconnect with a restricted grant. In `tests/contracts/test_managed_pair.py` distinguish two installations from two surfaces of one installation. Remove the Web offer and require Android refusal. Use `tests/contracts/test_shared_history.py` to race both offers on one intention. Reconnecting cannot double dispatch.

In `tests/continuity/test_fenced_restore.py` interrupt acceptance before dispatch and restore a decision interval with an old writer still active. In `tests/disclosure/test_parallel_views.py` combine two individually innocuous replies. Release requires the combined authorization even across different clients. A different scheduler or durable store is bounded by the promised inquiry horizon, ordering, exclusion and recovery cases. A host without those capabilities must publish a narrower offer.
