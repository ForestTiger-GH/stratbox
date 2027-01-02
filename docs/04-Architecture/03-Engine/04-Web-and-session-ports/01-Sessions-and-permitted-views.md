# Where is each session and disclosure checked?

**A session identifies who is acting now. A mandate determines what the person or machine may do. The disclosure decision covers what the audience could learn from several responses together.**

Proposed architecture for Engine. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

Apply visibility before ordering, paging and totals. Require a fresh grant at the effect, using the same effective order as a competing revocation. A browser can submit and recover work independently of Windows. A machine client can have narrower rights. Treating a remembered login as a standing publication grant would miss later restrictions.

**FIXED.** [Session and mandate authority](#arc-sbx-a01-000410) · [Disclosure authority](#arc-sbx-a01-000420) · [Browser interface](#arc-sbx-a01-000430). The [direct bindings](02-Sessions-and-permitted-views-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000410

**Session and mandate authority.** The application authority for identity and mandates resolves people, machine participants, role assignments and active session scope. Keep a grant's effective time and revocation boundary available wherever a consequential action can be decided. A platform login establishes no application permission by itself.

[Direct dependencies of session and mandate authority](02-Sessions-and-permitted-views-dependencies.md#arc-sbx-a01-000410)

#### ARC-SBX-A01-000410#P01

[Physical assignment ARC-SBX-A01-000410#M01](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000410m01)

**Establish a session.** Verify the responding authority, participant, acting capacity, workspace, client scope and term. Require a fresh context after role or workspace change. Bind separate sessions to the same person only on adequate evidence. An initial recovery operator must establish a separately verifiable recovery mandate before reading an isolated history. An unverified restored session cannot authorize its own recovery.

#### ARC-SBX-A01-000410#P02

[Physical assignment ARC-SBX-A01-000410#M02](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000410m02)

**Authorize at use.** Compare the proposed act, purpose, exact object, audience, acting chain, limits and current grant at the actual decision point. Return only sufficient permitted evidence. A client-side check cannot extend a grant across revocation. Accept caller-carried evidence only for the precise event it binds. If a separate destination can act after this check, require protection at that destination or decline the promise.

Read [DA-01](../../../02-What/03-Engine/02-Participant-authority/02-Delegation-and-machine-actions.md#1-authority-for-a-particular-act) with [Checking a delegated action](../../../03-How/03-Engine/02-Web-access-and-sessions/02-Checking-a-delegated-action.md).

#### ARC-SBX-A01-000410#P03

[Physical assignment ARC-SBX-A01-000410#M03](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000410m03)

**End or narrow.** Order the change against affected decisions. Cancel future use of the ended capacity, invalidate dependent views and preserve permitted evidence of earlier actions. Ending a session cannot recall an exported file.

### ARC-SBX-A01-000420

**Disclosure authority.** The disclosure authority owns the cumulative exposure decision for application responses. It treats counts, diagnostics, links, thumbnails and successive views as part of the same question. The information owner still establishes meaning and applicable restrictions.

[Direct dependencies of disclosure authority](02-Sessions-and-permitted-views-dependencies.md#arc-sbx-a01-000420)

#### ARC-SBX-A01-000420#P01

[Physical assignment ARC-SBX-A01-000420#M01](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m01)

**Select permitted material.** Take a current grant, intended purpose, query and required response form. Apply visibility before ranking, counting or paging. Omitted entries cannot leak through a total, continuation token or error text. For a visible reply, submit the actual page, count and continuation information together for exposure assessment.

Read [UM-01](../../../02-What/03-Engine/02-Participant-authority/05-Authorised-search-and-continuation.md#1-which-population-can-i-see) with [Searching the permitted catalogue](../../../03-How/03-Engine/02-Web-access-and-sessions/04-Searching-the-permitted-catalogue.md).

#### ARC-SBX-A01-000420#P02

[Physical assignment ARC-SBX-A01-000420#M02](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02)

**Release.** Check the proposed response against prior and concurrent disclosures to the applicable audience. Reserve the consequence before transmission. Retain possible exposure after lost confirmation. Distinguish a status indication from reading, export and change rights. For a prepared copy, validate the same reservation against the actual attempt at release. A recheck cannot allocate another exposure for the same protected act. A changed audience requires a new decision.

Read [AX-01](../../../02-What/03-Engine/02-Participant-authority/03-Access-to-results-and-shared-evidence.md#1-permitted-uses) with [Releasing results and failure evidence](../../../03-How/03-Engine/02-Web-access-and-sessions/03-Releasing-results-and-failure-evidence.md).

### ARC-SBX-A01-000430

**Browser interface.** The browser interface supplies the application interaction contract through a configured site. It keeps temporary view state apart from host authority. A tab can close without ending the session. Protected responses require a live context even if a cached page exists.

[Direct dependencies of browser interface](02-Sessions-and-permitted-views-dependencies.md#arc-sbx-a01-000430)

#### ARC-SBX-A01-000430#P01

[Physical assignment ARC-SBX-A01-000430#M01](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000430m01)

**Enter or refresh.** Establish site identity and current session before reconstructing permitted views. Detect a changed host or acting role. Conceal an old selection until the new context is established.

Read [WB-01](../../../02-What/03-Engine/01-Execution-profiles/03-Web-access-and-connected-clients.md#1-the-site) with [Working through a browser](../../../03-How/03-Engine/02-Web-access-and-sessions/01-Working-through-a-browser.md).

#### ARC-SBX-A01-000430#P02

[Physical assignment ARC-SBX-A01-000430#M02](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000430m02)

**Interact.** Submit an exact permitted command, follow activity, request withdrawal or inquire about the original disposition. Label the scope of any result. Reject late responses for a previous workspace at presentation.

#### ARC-SBX-A01-000430#P03

[Physical assignment ARC-SBX-A01-000430#M03](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000430m03)

**Leave.** Offer a clear choice between leaving the view and ending the applicable access. Preserve the fact that other sessions and admitted work may continue.

## 3. Failure and recovery test

Request a total of 200 million in one session and a component of 115.4 million in another. If 84.6 is protected, order the releases so that the combination cannot expose it. Retain possible exposure after an uncertain send. A different user opening the browser must not inherit the previous view.

## 4. Permitted variation

**BOUNDED_OPEN.** The operator may select session terms and compatible authentication services. Require a common application identity, accepted mandate evidence, cross-session disclosure control and a clear end-of-access boundary. Hide protected distinctions on failure.
