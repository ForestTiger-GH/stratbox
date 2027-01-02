# How does Android return to the right question?

**The device can preserve an unfinished question across process loss. It needs a compatible Web host to settle an earlier submission or accept a new decision.**

Proposed physical architecture, edition 1. Apply the [composition rules](../../01-Stratbox/05-Repository-architecture/01-Repository-composition.md). Unless stated otherwise, module paths below start at `stratbox-android/app/src/main/`. A physical assignment identifies who realizes an operation. The linked port and its bindings govern use.

## Contents

1. Package boundary and material.
2. Modules and decision rights.
3. Isolation, recovery and change.

## 1. Package boundary and material

**FIXED for this allocation.** The `stratbox-android` project owns `settings.gradle.kts` for the single app module, `build.gradle.kts` for shared build declarations, `gradle/libs.versions.toml` for declared tool and dependency versions and `app/build.gradle.kts` for the application boundary and test source sets. This physical view selects a native Kotlin client to separate device lifecycle and storage from the Python release. A cross-platform runtime would require evidence of equivalent background, notification, cleanup and supported identity behavior. No local Python runtime, Windows coordinator or statistical store is part of this offer.

Under the stated main root, `AndroidManifest.xml` declares the application, main activity and permitted notification entry. `kotlin/strategybox/mobile/StrategyBoxApp.kt` creates the scoped device services. `kotlin/strategybox/mobile/MainActivity.kt` owns the interactive entry and resume check. `kotlin/strategybox/mobile/notice/NoticeReceiver.kt` accepts a constrained hint and asks for a permitted representation. No inbound hint can supply a grant or an authoritative deadline.

`assets/contracts/participant.json` and `assets/contracts/web.json` carry the compatible Engine projections. `assets/contracts/examples/participant.json` and `assets/contracts/examples/web.json` carry their versioned comparison cases. `assets/contracts/holdings.json` specifies local retention classes and allowed restoration. `res/values/strings.xml`, `res/values/themes.xml`, `res/drawable/application.xml` and `res/xml/backup_rules.xml` carry accessible labels, appearance, identity and allowed backup scope. Exclude live session state and unapproved local holdings from restoration. Platform credentials remain under separately granted device custody.

Inside `kotlin/strategybox/mobile/` the `connection/Network.kt` adapter reaches the supported Web offer. `holdings/Store.kt` supplies the local ordering boundary. `screen/Workspace.kt` presents only qualified view state. The connection, evidence, holdings and notice roles exchange typed decisions through application composition. Network callbacks never bypass the presentation check. No device action writes host records directly. Share the participant and example contracts with Windows, including request identity, result scope and late response cases. Copying an interactive controller would also import the wrong assumptions about focus, background time and storage lifetime.

Use separate app-private areas `drafts/`, `cache/` and `pending/` under the permitted profile, keyed by authority, account, purpose and workspace. Cache eviction may discard an eligible reading. It cannot settle an unresolved transmission. Suppress sending when durable retention of required contact evidence is unavailable. An exported copy has its own disposition.

## 2. Modules and decision rights

### Android connection

[Logical element ARC-SBX-A01-000490](../01-Device-and-host-boundary/01-Android-actions-and-handover.md#arc-sbx-a01-000490)

#### ARC-SBX-A01-000490#M01

**Connect.** `kotlin/strategybox/mobile/connection/Context.kt`

Validate the Web offer, service, participant, capacity and workspace before revealing prior activity. Require a new context after eviction or a material switch.

[Contract ARC-SBX-A01-000490#P01](../01-Device-and-host-boundary/01-Android-actions-and-handover.md#arc-sbx-a01-000490p01)

#### ARC-SBX-A01-000490#M02

**Request or inspect.** `kotlin/strategybox/mobile/connection/Question.kt`

Submit a deliberate bounded request and retain the original reference. Distinguish a reported answer from evidence independently inspectable on the device.

[Contract ARC-SBX-A01-000490#P02](../01-Device-and-host-boundary/01-Android-actions-and-handover.md#arc-sbx-a01-000490p02)

#### ARC-SBX-A01-000490#M03

**Hand over.** `kotlin/strategybox/mobile/connection/Handover.kt`

Transfer the permitted reference to an eligible participant. Keep an unsent local reply on the originating device unless separately authorized.

[Contract ARC-SBX-A01-000490#P03](../01-Device-and-host-boundary/01-Android-actions-and-handover.md#arc-sbx-a01-000490p03)

### Android evidence and response

[Logical element ARC-SBX-A01-000500](../01-Device-and-host-boundary/01-Android-actions-and-handover.md#arc-sbx-a01-000500)

#### ARC-SBX-A01-000500#M01

**Read.** `kotlin/strategybox/mobile/evidence/Reading.kt`

Resolve range, dates, scale, gaps, role and revision against the small representation. Limit the claim to the evidence actually available.

[Contract ARC-SBX-A01-000500#P01](../01-Device-and-host-boundary/01-Android-actions-and-handover.md#arc-sbx-a01-000500p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000530#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/23-LLD-SBX-A01-000530-Editable-return.md#lld-sbx-a01-000530r04) · [LLD-SBX-A01-000620#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/41-LLD-SBX-A01-000620-Exact-and-displayed-values.md#lld-sbx-a01-000620r04) · [LLD-SBX-A01-001530#R03](../../../05-LLD/01-Stratbox/02-Source-methods/163-LLD-SBX-A01-001530-Population-revisions.md#lld-sbx-a01-001530r03) · [LLD-SBX-A01-002370#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/41-LLD-SBX-A01-002370-Adjusted-evidence.md#lld-sbx-a01-002370r01) · [LLD-SBX-A01-002780#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/89-LLD-SBX-A01-002780-Equivalent-readings.md#lld-sbx-a01-002780r02)

#### ARC-SBX-A01-000500#M02

**Respond.** `kotlin/strategybox/mobile/evidence/Response.kt`

Distinguish discussion, missing input and a binding act. Require the exact assignment and adequate evidence before offering the consequential response.

[Contract ARC-SBX-A01-000500#P02](../01-Device-and-host-boundary/01-Android-actions-and-handover.md#arc-sbx-a01-000500p02)

**Detailed decisions (derived).** [LLD-SBX-A01-002370#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/41-LLD-SBX-A01-002370-Adjusted-evidence.md#lld-sbx-a01-002370r02)

### Device retention

[Logical element ARC-SBX-A01-000510](../02-Client-state-and-background-services/01-Local-holdings-and-notices.md#arc-sbx-a01-000510)

#### ARC-SBX-A01-000510#M01

**Refresh or revoke.** `kotlin/strategybox/mobile/holdings/Eligibility.kt`

Apply ordered updates under the original context. Suspend stale and mismatched holdings and conceal prior-account material before a new login.

[Contract ARC-SBX-A01-000510#P01](../02-Client-state-and-background-services/01-Local-holdings-and-notices.md#arc-sbx-a01-000510p01)

#### ARC-SBX-A01-000510#M02

**Stage.** `kotlin/strategybox/mobile/holdings/Staging.kt`

Retain the base revision, draft and original intention. Preserve possible contact before transmission within the authorized durability term.

[Contract ARC-SBX-A01-000510#P02](../02-Client-state-and-background-services/01-Local-holdings-and-notices.md#arc-sbx-a01-000510p02)

#### ARC-SBX-A01-000510#M03

**Reconcile.** `kotlin/strategybox/mobile/holdings/Reconciliation.kt`

Inquire about the original attempt under current authority. Attribute late answers and preserve uncertainty across a later refusal.

[Contract ARC-SBX-A01-000510#P03](../02-Client-state-and-background-services/01-Local-holdings-and-notices.md#arc-sbx-a01-000510p03)

### Notice and return

[Logical element ARC-SBX-A01-000520](../02-Client-state-and-background-services/01-Local-holdings-and-notices.md#arc-sbx-a01-000520)

#### ARC-SBX-A01-000520#M01

**Expose a notice.** `kotlin/strategybox/mobile/notice/Visibility.kt`

Decide which hint can be shown to the actual audience. Suppress even existence when needed and require fresh access on opening.

[Contract ARC-SBX-A01-000520#P01](../02-Client-state-and-background-services/01-Local-holdings-and-notices.md#arc-sbx-a01-000520p01)

#### ARC-SBX-A01-000520#M02

**Reconstruct events.** `kotlin/strategybox/mobile/notice/Return.kt`

Recover event and correction order from the responsible history. Preserve intervening incidents and the actual deadline across delayed or reversed arrivals.

[Contract ARC-SBX-A01-000520#P02](../02-Client-state-and-background-services/01-Local-holdings-and-notices.md#arc-sbx-a01-000520p02)

## 3. Isolation, recovery and change

For every Kotlin file under `app/src/main/kotlin/` mirror its directories under `app/src/test/kotlin/` and replace the suffix `.kt` with `Test.kt`. The project also owns `app/src/test/resources/cases.json` for fixed device expectations. Compare the projected contracts against the Engine examples in `app/src/test/kotlin/strategybox/mobile/OfferTest.kt`. Reject managed-only attachment and an offer that allows status but lacks the evidence required for approval.

Use `app/src/androidTest/kotlin/strategybox/mobile/` with `ProcessLossTest.kt`, `AccountSwitchTest.kt`, `NoticeOrderTest.kt` and `SmallViewTest.kt`. Lose the process after possible transmission, change accounts before a late answer, receive a correction before the original hint and clip a material qualification. The user must be able to inquire safely or see a precise limit. No second submission or protected preview follows from a restart. Local storage and layout libraries may vary only within these isolation and accessibility requirements.
