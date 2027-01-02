# Which files can select and replace a service?

**The caller must be able to decline a supplier before executing its code. The provider can attest its own actions, while the actual destination decides what happened there.**

Proposed physical architecture, edition 1. Apply the [composition rules](../../01-Stratbox/05-Repository-architecture/01-Repository-composition.md). Unless stated otherwise, module paths below start at `stratbox-sample/src/stratbox_sample/`. A physical assignment identifies who realizes an operation. The linked port and its bindings govern use.

## Contents

1. Package boundary and material.
2. Modules and decision rights.
3. Isolation, recovery and change.

## 1. Package boundary and material

**FIXED.** Use the neutral `stratbox-sample` project to specify an independently governed conforming unit. Its `src/stratbox_sample/` is the portable set, including the complete required material. The [three source arrangements](../../../02-What/06-Plugins/02-Compatibility-and-permissions/02-Versions-and-supported-combinations.md) and an eligible installed origin use identical package-relative paths. Project metadata and tests stay with the owner when only the package moves. A nested checkout retains its own project files. A direct package cannot assume they are present. Each real offer states its supported subset. The sample describes required boundaries for a full offer without granting any service.

The P entry is `__init__.py` with activation isolated in `binding/activation.py`. `contracts/offer.json` declares operations and generations, `contracts/material.json` declares extent and custody, `contracts/consequence.json` defines attributable effects and supported inquiry, and `contracts/lease.json` specifies acquisition and return. `resources/capabilities.json` binds required data by operation. `resources/representations.json` and `resources/catalogue.json` carry the neutral presentation and source definitions. The provider owns its actual resource and evidence declarations. A caller owns the acceptable set and validates the intersection. No provider directory is imported to list alternatives.

The current candidate discovery uses a runtime marker, an installed declaration and source-layout checks. A marker can identify a candidate but cannot attest that a required table survived a move. Select from inert package declarations and independently expected material. Never promote discovery into activation. Caller validation must survive the supplier's absence.

**Caller files.** For the three selection assignments below the first listed path starts at the P root. The second is a caller-relative file in **each** applicable composition. For C use `adapters/selection.py`, `adapters/placement.py` and `adapters/activation.py`. For F, E and W use `services/selection.py`, `services/placement.py` and `services/activation.py` relative to their own package roots. These implement the same caller obligations in their own releases. Each consumes its own `contracts/service.json`, a versioned expectation against the public offer. An Android or browser participant asks its host for an eligible capability. It does not select a local Python provider. The P-side files supply declaration, placement evidence and actual acquisition after selection. No P-side answer may certify its own eligibility.

`contract/` checks provider-side scope. `material/` controls handles and movement. `consequences/` controls contact history and inquiry. `binding/` supplies offer and activation evidence. `lifetime/` owns charges and retirement. Only activation may compose these capabilities. Each external effect or reader is reached by an explicitly granted endpoint. Keep writable contact history, capacity records and retained receipts under distinct granted stores outside the portable package. Replacing the project directory cannot erase or transfer those obligations.

## 2. Modules and decision rights

### Service contract boundary

[Logical element ARC-SBX-A01-000530](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530)

#### ARC-SBX-A01-000530#M01

**Qualify.** `contract/qualification.py`

Check interface generation, operation terms, grant and budget on the actual service side. Identify shared evidence that defeats a claim of independent evaluation.

[Contract ARC-SBX-A01-000530#P01](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000740#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/65-LLD-SBX-A01-000740-Service-at-invocation.md#lld-sbx-a01-000740r01) · [LLD-SBX-A01-002250#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/17-LLD-SBX-A01-002250-Seasonal-order.md#lld-sbx-a01-002250r03)

#### ARC-SBX-A01-000530#M02

**Resolve material.** `contract/extent.py`

Relate a catalogue result to the object, vintage and requested extent. State the portion actually available.

[Contract ARC-SBX-A01-000530#P02](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p02)

#### ARC-SBX-A01-000530#M03

**Present and exchange.** `contract/representation.py`

Resolve supported display, file, print or transfer features and the treatment actually used. Expose losses for caller inspection.

[Contract ARC-SBX-A01-000530#P03](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000640#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/45-LLD-SBX-A01-000640-Table-evidence.md#lld-sbx-a01-000640r03) · [LLD-SBX-A01-000710#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/59-LLD-SBX-A01-000710-Treatment-precedence.md#lld-sbx-a01-000710r03) · [LLD-SBX-A01-000730#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/63-LLD-SBX-A01-000730-Issued-treatment.md#lld-sbx-a01-000730r04) · [LLD-SBX-A01-000740#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/65-LLD-SBX-A01-000740-Service-at-invocation.md#lld-sbx-a01-000740r03)

#### ARC-SBX-A01-000530#M04

**Suggest.** `contract/suggestion.py`

Bound the suggestion to the current question. Retain the evaluated population and failures without granting execution rights.

[Contract ARC-SBX-A01-000530#P04](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p04)

#### ARC-SBX-A01-000530#M05

**Qualify a historical inquiry.** `contract/inquiry.py`

Qualify a historical read against the effective custodian, evidence interval, current inspection rights and cost. Reject an inquiry that can initiate work on a miss.

[Contract ARC-SBX-A01-000530#P05](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p05)

### Object and source service

[Logical element ARC-SBX-A01-000540](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540)

#### ARC-SBX-A01-000540#M01

**Observe.** `material/observation.py`

Observe the named occurrence and report time, retained extent and interruptions. A monitoring answer conveys no inferred amount.

[Contract ARC-SBX-A01-000540#P01](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000080#R02](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/05-LLD-SBX-A01-000080-Observation-windows.md#lld-sbx-a01-000080r02)

#### ARC-SBX-A01-000540#M02

**Move material.** `material/movement.py`

Resolve source condition, destination and retained copy. Require attributable placement and separate permission before source removal.

[Contract ARC-SBX-A01-000540#P02](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000810#R03](../../../05-LLD/01-Stratbox/02-Source-methods/19-LLD-SBX-A01-000810-Retail-custody.md#lld-sbx-a01-000810r03)

#### ARC-SBX-A01-000540#M03

**Lend a reader.** `material/reader.py`

Bind reader position, ownership and permitted use. Isolate incompatible reuse and preserve the return obligation on all exits.

[Contract ARC-SBX-A01-000540#P03](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000510#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r02)

### Effect and inquiry service

[Logical element ARC-SBX-A01-000550](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550)

#### ARC-SBX-A01-000550#M01

**Prepare and place.** `consequences/contact.py`

Register possible contact before the first or repeated attempt. Record each destination answer, partial consequence, charge and notification against its own unit.

[Contract ARC-SBX-A01-000550#P01](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000090#R04](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/07-LLD-SBX-A01-000090-Publication-notices.md#lld-sbx-a01-000090r04) · [LLD-SBX-A01-000290#R02](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/07-LLD-SBX-A01-000290-Repeating-an-uncertain-change.md#lld-sbx-a01-000290r02)

#### ARC-SBX-A01-000550#M02

**Inquire.** `consequences/inquiry.py`

Consult original history under a live inquiry grant. Separate known absence through a time from effective exclusion of later action.

[Contract ARC-SBX-A01-000550#P02](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000290#R03](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/07-LLD-SBX-A01-000290-Repeating-an-uncertain-change.md#lld-sbx-a01-000290r03) · [LLD-SBX-A01-000460#R03](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/13-LLD-SBX-A01-000460-Release-receipts.md#lld-sbx-a01-000460r03)

#### ARC-SBX-A01-000550#M03

**Recover evidence.** `consequences/recovery.py`

Recover permitted receipt evidence independently from retained content. Preserve uncertain intervals and withhold conclusions beyond support.

[Contract ARC-SBX-A01-000550#P03](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p03)

### Provider selection

[Logical element ARC-SBX-A01-000560](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000560)

#### ARC-SBX-A01-000560#M01

**Discover.** `binding/declaration.py` and `services/selection.py`

The caller reads inert offers against its own expected set before activating any candidate. The selected supplier can later report its actual declaration. For C the caller prefix is adapters.

[Contract ARC-SBX-A01-000560#P01](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000560p01)

#### ARC-SBX-A01-000560#M02

**Resolve placement.** `binding/origin.py` and `services/placement.py`

The caller checks source or installed placement, duplicate roots and actual resource generations. The provider confirms its loaded identity at activation. For C the caller prefix is adapters.

[Contract ARC-SBX-A01-000560#P02](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000560p02)

#### ARC-SBX-A01-000560#M03

**Activate.** `binding/activation.py` and `services/activation.py`

The caller binds effective settings, grant and lifetime. The selected entry acquires the service and accounts for partial startup. For C the caller prefix is adapters.

[Contract ARC-SBX-A01-000560#P03](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000560p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000740#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/65-LLD-SBX-A01-000740-Service-at-invocation.md#lld-sbx-a01-000740r01)

### Resource and succession manager

[Logical element ARC-SBX-A01-000570](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570)

#### ARC-SBX-A01-000570#M01

**Qualify replacement.** `lifetime/succession.py`

Resolve a switch, capacity and effective custodian separately for continuing work and historical inquiry. Keep every unsettled attempt attached to a responsible owner.

[Contract ARC-SBX-A01-000570#P01](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p01)

**Detailed decisions (derived).** [LLD-SBX-A01-002350#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/37-LLD-SBX-A01-002350-Estimate-reuse.md#lld-sbx-a01-002350r02)

#### ARC-SBX-A01-000570#M02

**Reserve and account.** `lifetime/reservation.py`

Reserve shared capacity and charge actual uses with bounded waits. Preserve an active call after one waiter leaves.

[Contract ARC-SBX-A01-000570#P02](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000190#R05](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/11-LLD-SBX-A01-000190-Reuse-and-live-sharing.md#lld-sbx-a01-000190r05) · [LLD-SBX-A01-000260#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/21-LLD-SBX-A01-000260-Execution-capacity.md#lld-sbx-a01-000260r03) · [LLD-SBX-A01-000720#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r03) · [LLD-SBX-A01-000740#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/65-LLD-SBX-A01-000740-Service-at-invocation.md#lld-sbx-a01-000740r02)

#### ARC-SBX-A01-000570#M03

**Stop and release.** `lifetime/release.py`

Detach the departing party, restore borrowed state and release owned resources once. Quarantine capacity after uncertain closure.

[Contract ARC-SBX-A01-000570#P03](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000280#R03](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/05-LLD-SBX-A01-000280-Withdrawal-and-surviving-work.md#lld-sbx-a01-000280r03) · [LLD-SBX-A01-000740#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/65-LLD-SBX-A01-000740-Service-at-invocation.md#lld-sbx-a01-000740r04)

#### ARC-SBX-A01-000570#M04

**Conclude a handover.** `lifetime/handover.py`

Check prior attempts against the effective history and remaining exclusion period. Distinguish an assigned inquiry duty from an actually settled effect.

[Contract ARC-SBX-A01-000570#P04](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p04)

**Detailed decisions (derived).** [LLD-SBX-A01-000290#R04](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/07-LLD-SBX-A01-000290-Repeating-an-uncertain-change.md#lld-sbx-a01-000290r04)

## 3. Isolation, recovery and change

In `tests/contracts/test_origin_matrix.py` qualify each P row with the absent participants physically unavailable. Inspect `tests/fixtures/offer.json` and `tests/fixtures/receipt.json` as independent expected cases. In each selecting caller's own test root `tests/contracts/test_service_offer.py` covers no supplier, duplicate equally named sources, one missing resource, a rejected generation, a non-Boolean compatibility answer and failure partway through activation. Do not initialize the losing candidate. A release must match the caller and provider evidence for the same scope.

In `tests/consequences/test_handover_gap.py` keep an old writer able to act after the preferred provider changes. Inquiry can identify a custodian without excluding late commitment. In `tests/lifetime/test_shared_reader.py` let one borrower cancel while another still reads. The shared cost stays charged and release waits. Distinct resource technologies remain bounded by the same inquiry, capacity and restoration terms. A new effect kind or incompatible history reopens the contract.
