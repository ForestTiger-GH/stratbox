# Architecture of Strategy Box

The proposed system separates the authority to calculate, to approve, to keep a job alive and to send a result. One process may perform several of these roles. Each decision still has one effective owner. The [intended capabilities](../02-What/) and [working procedures](../03-How/README.md#target-procedures) define the protected outcomes. This edition assigns responsibilities for them.

## Find a target repository

Start with [repository composition](01-Stratbox/05-Repository-architecture/01-Repository-composition.md). Choose an origin, operating profile and owner of outstanding work. Follow a physical member to its logical contract for the permitted interactions. A full `#M` address identifies a physical responsibility under its element. Search the same address in the [detailed design](../05-LLD/README.md) for realizing decisions as they are assigned. The detailed decisions listed at a physical member are derived from the realization declarations. Follow each to the relevant rule, then inspect the complete mechanism. If the list is missing or stale, search for the full physical address at the declarations. A missing assignment provides no design evidence.

## Choose a boundary

| Decision | View |
| --- | --- |
| Is the number supported, and which edition contains it? | [Stratbox](01-Stratbox/README.md) |
| What did an author change, a reviewer accept or a sender distribute? | [Forecast](02-Forecast/README.md) |
| Who owes the work after the initiating client leaves? | [Engine](03-Engine/README.md) |
| Which workspace or draft does a Windows command affect? | [Desktop](04-Desktop/README.md) |
| Can a phone present this answer or offer this decision now? | [Mobile](05-Mobile/README.md) |
| Who can supply, settle or release an optional service? | [Plugins](06-Plugins/README.md) |

## Select the applicable profile

Choose the responsible authority for a particular action. A user can have several contexts open. Re-establish the profile on a switch. Keep unrelated work under its own original authority.

| Context | Minimum composition | Lifetime and allowed reach |
| --- | --- | --- |
| Direct statistical use | Library contract and the selected calculation | Caller holds the return. The supplied quarter needs no network, application, database, Forecast or provider. |
| Independent forecast | Selected forecast entry, document owners and storage appropriate to the requested retention | A contribution and its comparison can stand alone. Actuals and distribution are separately selected. |
| Combined library use | Both entries with an explicit exchange of eligible positions | Neither installation gains the other's authority. A failed transfer can leave both original selections intact. |
| Foreground application | Application authority, local participants, required domain owners and compatible local storage | The application declares what can end at exit. An effect commissioned elsewhere has its own lifetime. |
| Web-accessible host | Independently available application, persistent decision history and a browser entry | A compatible Windows, Android or machine participant uses its own supported capabilities and grant. A disconnected browser need not stop accepted work. |
| Managed Windows host | Host-capable installation and a distinct compatible connecting installation through AppDock | Interactive windows can close without ending the host's work. Browser and Android use additionally require the Web offer. |

An optional provider can serve one selected operation in any eligible composition. Identify the active package generation, resource ownership, delivery authority and evidence terms. Combine host offers only under the same authoritative history for a shared scope or an explicit transfer. Two independent applications can answer different questions but cannot both decide the same exclusive change.

## Read the contracts

A view identifies an element by a permanent `ARC-SBX` address. A suffix such as `#P02` identifies a port of that element. Use the complete address in the selected edition. The local reading numbers and the labels of the articles can change. A port names a responsibility at a boundary. A supporting port can be required from the surrounding environment, as in storage for an integrated edition. Only its specified guarantee may be assumed.

The architecture views give the **FIXED** allocation. A **BOUNDED_OPEN** choice belongs to the named selector and must pass the stated test. A choice changing an outcome, right, cost commitment, timing boundary or recoverability is outside that freedom. An **UNRESOLVED_BLOCKING** decision would hold the affected use pending resolution. Unsupported capabilities in a concrete installation require a refusal or a narrower use even when the design is settled.

For each element follow its direct bindings. Each row describes a dependency in this edition, including the actual condition of use. The left side consumes or is constrained by the right side. A binding can require evidence carried by a trusted caller. It does not require the consumer to import or directly invoke the supplying package. In particular a portable domain can require an application grant for a hosted change without depending on application startup for its independent use.

| Relation | Consequence |
| --- | --- |
| requires | Obtain the specified result, check or guarantee from the identified participant before relying on the consuming action. |
| permits | The indicated alternative is available within its declared limits and the current grant. |
| prohibits | Reject the stated dependency or action under the given condition. An indirect path cannot bypass this limit. |
| verifies | Apply the indicated check against the actual supplied answer or evidence. A failed check limits the claim being made. |

Evaluate each row whose action and condition hold, including overlapping conditions. A missing premise cannot excuse a required check or authorize an effect. Hold the disputed act if conditions conflict. Unlisted edges confer no permission. A linked procedure explains the use. It never grants a right.

For reverse lookup search the consumer dependency files ending in `-dependencies.md` under this role for the full target address in the To column. Include every port when changing a whole element. Read the corresponding From declaration and retain its condition. Repeat upstream with those conditions, retaining the edge that closes any cycle. Stop expanding a repeated member under identical conditions. If a partition is missing, the impact list is incomplete.

## Trace one loss of contact

A Windows user asks a host for the second-quarter increment and a delivered workbook. Admission binds the original intention before dispatch. The analytical operation checks that the two reported totals of 100 and 260 million are comparable. The calculated 160 million belongs to the chosen selection. Publication identifies a particular book. A provider can place that book before its reply reaches the application.

Close Windows after the possible write. From an eligible second client, locate the accepted request, then the actual version, then the delivery attempt. Each inquiry answers a different question. If the reader can see status alone, suppress amounts and workbook detail. If the old service can still act, preserve the possible placement through recovery. No inference from job completion alone settles the delivery.
