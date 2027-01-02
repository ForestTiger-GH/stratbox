# How does an analytical selection reach a reader?

**A committed selection, a designated set of workbooks and a delivered copy have different decision points. A notebook can inspect all three with the appropriate grants. Exiting that notebook decides none of them.**

Proposed physical architecture, edition 1. Apply the [composition rules](01-Repository-composition.md). Unless stated otherwise, module paths below start at `stratbox/src/stratbox/`. A physical assignment identifies who realizes an operation. The linked port and its bindings govern use.

## Contents

1. Package boundary and material.
2. Modules and decision rights.
3. Isolation, recovery and change.

## 1. Package boundary and material

**FIXED.** The `stratbox` project adds `examples/selection.ipynb` for a direct, read-only example, `benchmarks/selection.py` for controlled cost comparisons and `tests/fixtures/selection.json` for known answers. No runtime can load these as defaults. The source and method chapters together with this chapter enumerate C. Forecast owns its own sibling subtree. Provider placements are selected overlays. Repository tooling and automation do not participate in operation discovery.

`contracts/storage.json` declares conditional designation, pinned read and recovery capabilities. `contracts/book.json` declares the roster and recipient semantics. `contracts/view.json` binds display to evidence. `contracts/file.json` declares formats, member limits and preservation requirements. `contracts/local-changes.json` defines the action set, exact object conditions, allowed intermediate states, evidence and recovery commitments. Keep the durable action record under the granted custody root outside the package in `changes/`, separate from supplied files. Bind the real local decision history or decline any promise that requires it. Use `tests/publication/test_supplied_recovery.py` with synthetic replacements and loss after placement. `contracts/service.json` is the C consumer profile for optional operations. `resources/books/regional.json` and `resources/books/national.json` specify the independently expected positions. `resources/styles/standard.json` and `resources/styles/compact.json` specify treatments, with no executable formulas or hidden data.

`universe/` owns harmonised membership and consumes a storage interface. `storage/` implements that interface. `books/` can consume qualified records or a pinned selection. `presentation/` works from qualified views. `publication/` controls the decision to release an exact set. `adapters/` provides bounded file, service and rendering ports to composition. `catalogue/` searches only descriptions visible to its caller. `sdk/` binds the preceding parts, rechecks effective origin and exposes the public operations. A caller never needs to construct the backend graph to subtract two closes.

The runtime data root is a granted location outside the project. Its reference layout has `data/originals/`, `data/readables/`, `data/records/`, `data/universe/`, `data/wiki/` and `data/_registry/`. External is a logical input. References serve several stages. Preserve direct allowed transitions and their checks, including records directly to a book. Keep compact related tables together, including `data/records/russia/authorities/rosstat/population-municipalities/`. Keep the current workbook set directly under `data/wiki/`. A staging area is isolated from the visible set. Store retained decisions and prior evidence under separately granted history handles. A reader of current workbooks gets no implicit history access.

## 2. Modules and decision rights

### Universe edition owner

[Logical element ARC-SBX-A01-000190](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190)

#### ARC-SBX-A01-000190#M01

**Qualify a contribution.** `universe/admission.py`

Check harmonisation, definition versions, membership and evidence roles. Separate a forecast contribution from an observed value and retain unresolved rows outside the candidate.

[Contract ARC-SBX-A01-000190#P01](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000110#R03](../../../05-LLD/01-Stratbox/02-Source-methods/05-LLD-SBX-A01-000110-Compact-statistical-records.md#lld-sbx-a01-000110r03) · [LLD-SBX-A01-000150#R03](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/01-LLD-SBX-A01-000150-Universe-admission.md#lld-sbx-a01-000150r03) · [LLD-SBX-A01-000780#R04](../../../05-LLD/01-Stratbox/02-Source-methods/13-LLD-SBX-A01-000780-Retail-positions.md#lld-sbx-a01-000780r04) · [LLD-SBX-A01-001510#R04](../../../05-LLD/01-Stratbox/02-Source-methods/159-LLD-SBX-A01-001510-Population-exchange.md#lld-sbx-a01-001510r04)

#### ARC-SBX-A01-000190#M02

**Read a selection.** `universe/selection.py`

Resolve an ordered, pinned selection and independently compare a returned reading. Retain missing positions, ties, usable precision and purpose.

[Contract ARC-SBX-A01-000190#P02](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000160#R03](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/03-LLD-SBX-A01-000160-Universe-publication.md#lld-sbx-a01-000160r03) · [LLD-SBX-A01-000170#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r01) · [LLD-SBX-A01-000410#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/05-LLD-SBX-A01-000410-Explanation-replies.md#lld-sbx-a01-000410r03) · [LLD-SBX-A01-000550#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/27-LLD-SBX-A01-000550-Economic-order.md#lld-sbx-a01-000550r03) · [LLD-SBX-A01-002050#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/37-LLD-SBX-A01-002050-Indicator-transfer.md#lld-sbx-a01-002050r03)

#### ARC-SBX-A01-000190#M03

**Commit or inquire.** `universe/designation.py`

Condition visibility on the predecessor, grant and durable completeness. Resolve the original intent from decision history before any competing publication.

[Contract ARC-SBX-A01-000190#P03](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000160#R02](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/03-LLD-SBX-A01-000160-Universe-publication.md#lld-sbx-a01-000160r02)

#### ARC-SBX-A01-000190#M04

**Require storage.** `storage/contract.py` and `storage/local.py`

Require coherent pinned reads, immutable candidates and recoverable conditional designation. The local adapter may offer only the guarantees proved for its store.

[Contract ARC-SBX-A01-000190#P04](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p04)

**Detailed decisions (derived).** [LLD-SBX-A01-000150#R04](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/01-LLD-SBX-A01-000150-Universe-admission.md#lld-sbx-a01-000150r04) · [LLD-SBX-A01-000160#R01](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/03-LLD-SBX-A01-000160-Universe-publication.md#lld-sbx-a01-000160r01) · [LLD-SBX-A01-000170#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r04)

### Economic book assembly

[Logical element ARC-SBX-A01-000200](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000200)

#### ARC-SBX-A01-000200#M01

**Order and align.** `books/calendar.py`

Freeze required measures, regions, histories and closes. Preserve the observed dates and reasons for each supported adjustment.

[Contract ARC-SBX-A01-000200#P01](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000200p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000550#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/27-LLD-SBX-A01-000550-Economic-order.md#lld-sbx-a01-000550r02) · [LLD-SBX-A01-000560#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r01) · [LLD-SBX-A01-000580#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/33-LLD-SBX-A01-000580-Regional-obligations.md#lld-sbx-a01-000580r02) · [LLD-SBX-A01-000590#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/35-LLD-SBX-A01-000590-Country-correspondence.md#lld-sbx-a01-000590r01) · [LLD-SBX-A01-001520#R03](../../../05-LLD/01-Stratbox/02-Source-methods/161-LLD-SBX-A01-001520-January-placement.md#lld-sbx-a01-001520r03)

#### ARC-SBX-A01-000200#M02

**Assemble books.** `books/regional.py` and `books/national.py`

Construct the three regional books and the national sheets against the fixed roster. Compare shared national appearances against independent expectations.

[Contract ARC-SBX-A01-000200#P02](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000200p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000420#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/07-LLD-SBX-A01-000420-Workbook-methodology.md#lld-sbx-a01-000420r01) · [LLD-SBX-A01-000440#R01](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/09-LLD-SBX-A01-000440-Release-eligibility.md#lld-sbx-a01-000440r01) · [LLD-SBX-A01-000550#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/27-LLD-SBX-A01-000550-Economic-order.md#lld-sbx-a01-000550r01) · [LLD-SBX-A01-000570#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/31-LLD-SBX-A01-000570-Regional-directory.md#lld-sbx-a01-000570r01) · [LLD-SBX-A01-000580#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/33-LLD-SBX-A01-000580-Regional-obligations.md#lld-sbx-a01-000580r03) · [LLD-SBX-A01-000590#I01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/35-LLD-SBX-A01-000590-Country-correspondence.md#lld-sbx-a01-000590i01) · [LLD-SBX-A01-000600#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/37-LLD-SBX-A01-000600-National-directory.md#lld-sbx-a01-000600r03) · [LLD-SBX-A01-000610#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/39-LLD-SBX-A01-000610-Workbook-navigation.md#lld-sbx-a01-000610r03) · [LLD-SBX-A01-001360#R03](../../../05-LLD/01-Stratbox/02-Source-methods/129-LLD-SBX-A01-001360-Fiscal-delivery.md#lld-sbx-a01-001360r03) · [LLD-SBX-A01-001420#R03](../../../05-LLD/01-Stratbox/02-Source-methods/141-LLD-SBX-A01-001420-Indicator-delivery.md#lld-sbx-a01-001420r03) · [LLD-SBX-A01-001520#R04](../../../05-LLD/01-Stratbox/02-Source-methods/161-LLD-SBX-A01-001520-January-placement.md#lld-sbx-a01-001520r04)

#### ARC-SBX-A01-000200#M03

**Check readings.** `books/readback.py`

Check agency, date, label, amount, unit and gap semantics in the received books. Distinguish withheld, absent, rounded and measured zero.

[Contract ARC-SBX-A01-000200#P03](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000200p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000400#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/03-LLD-SBX-A01-000400-Explanation-bindings.md#lld-sbx-a01-000400r04) · [LLD-SBX-A01-000420#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/07-LLD-SBX-A01-000420-Workbook-methodology.md#lld-sbx-a01-000420r04) · [LLD-SBX-A01-000440#R02](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/09-LLD-SBX-A01-000440-Release-eligibility.md#lld-sbx-a01-000440r02) · [LLD-SBX-A01-000450#R04](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/11-LLD-SBX-A01-000450-Workbook-set-replacement.md#lld-sbx-a01-000450r04) · [LLD-SBX-A01-000480#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/13-LLD-SBX-A01-000480-Replaced-workbook-reading.md#lld-sbx-a01-000480r01) · [LLD-SBX-A01-000610#I01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/39-LLD-SBX-A01-000610-Workbook-navigation.md#lld-sbx-a01-000610i01) · [LLD-SBX-A01-000620#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/41-LLD-SBX-A01-000620-Exact-and-displayed-values.md#lld-sbx-a01-000620r02) · [LLD-SBX-A01-000630#I01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/43-LLD-SBX-A01-000630-Economic-reading-assurance.md#lld-sbx-a01-000630i01) · [LLD-SBX-A01-001360#R03](../../../05-LLD/01-Stratbox/02-Source-methods/129-LLD-SBX-A01-001360-Fiscal-delivery.md#lld-sbx-a01-001360r03) · [LLD-SBX-A01-001520#R04](../../../05-LLD/01-Stratbox/02-Source-methods/161-LLD-SBX-A01-001520-January-placement.md#lld-sbx-a01-001520r04)

### Report presentation

[Logical element ARC-SBX-A01-000210](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000210)

#### ARC-SBX-A01-000210#M01

**Describe a view.** `presentation/view.py`

Bind positions, marks, scales, accessible descriptions and gap rules. Challenge reduced displays against the unreduced temporal selection.

[Contract ARC-SBX-A01-000210#P01](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000210p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000400#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/03-LLD-SBX-A01-000400-Explanation-bindings.md#lld-sbx-a01-000400r04) · [LLD-SBX-A01-000640#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/45-LLD-SBX-A01-000640-Table-evidence.md#lld-sbx-a01-000640r02) · [LLD-SBX-A01-000650#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/47-LLD-SBX-A01-000650-Dated-marks.md#lld-sbx-a01-000650r02) · [LLD-SBX-A01-000660#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/49-LLD-SBX-A01-000660-Base-comparison.md#lld-sbx-a01-000660r04) · [LLD-SBX-A01-000670#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/51-LLD-SBX-A01-000670-Paired-marks.md#lld-sbx-a01-000670r02) · [LLD-SBX-A01-000680#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/53-LLD-SBX-A01-000680-Dated-roles.md#lld-sbx-a01-000680r02) · [LLD-SBX-A01-000700#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/57-LLD-SBX-A01-000700-Detached-conclusion.md#lld-sbx-a01-000700r02) · [LLD-SBX-A01-000710#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/59-LLD-SBX-A01-000710-Treatment-precedence.md#lld-sbx-a01-000710r02) · [LLD-SBX-A01-001020#R02](../../../05-LLD/01-Stratbox/02-Source-methods/61-LLD-SBX-A01-001020-Form-workbooks.md#lld-sbx-a01-001020r02) · [LLD-SBX-A01-001070#R03](../../../05-LLD/01-Stratbox/02-Source-methods/71-LLD-SBX-A01-001070-Survey-history.md#lld-sbx-a01-001070r03) · [LLD-SBX-A01-002090#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/45-LLD-SBX-A01-002090-Statement-support.md#lld-sbx-a01-002090r01) · [LLD-SBX-A01-002760#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/85-LLD-SBX-A01-002760-Selected-context.md#lld-sbx-a01-002760r01) · [LLD-SBX-A01-002780#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/89-LLD-SBX-A01-002780-Equivalent-readings.md#lld-sbx-a01-002780r01)

#### ARC-SBX-A01-000210#M02

**Detach a copy.** `presentation/detachment.py`

Determine what must accompany a detached reading for its intended claim. Withhold a copy lacking required qualifications or release rights.

[Contract ARC-SBX-A01-000210#P02](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000210p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000410#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/05-LLD-SBX-A01-000410-Explanation-replies.md#lld-sbx-a01-000410r04) · [LLD-SBX-A01-000420#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/07-LLD-SBX-A01-000420-Workbook-methodology.md#lld-sbx-a01-000420r02) · [LLD-SBX-A01-000620#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/41-LLD-SBX-A01-000620-Exact-and-displayed-values.md#lld-sbx-a01-000620r04) · [LLD-SBX-A01-000650#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/47-LLD-SBX-A01-000650-Dated-marks.md#lld-sbx-a01-000650r04) · [LLD-SBX-A01-000690#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/55-LLD-SBX-A01-000690-Numeric-copy.md#lld-sbx-a01-000690r02) · [LLD-SBX-A01-000700#I01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/57-LLD-SBX-A01-000700-Detached-conclusion.md#lld-sbx-a01-000700i01) · [LLD-SBX-A01-002360#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/39-LLD-SBX-A01-002360-Adjusted-issue.md#lld-sbx-a01-002360r03) · [LLD-SBX-A01-002780#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/89-LLD-SBX-A01-002780-Equivalent-readings.md#lld-sbx-a01-002780r02) · [LLD-SBX-A01-002800#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/93-LLD-SBX-A01-002800-Detached-association.md#lld-sbx-a01-002800r02)

#### ARC-SBX-A01-000210#M03

**Verify a treatment.** `presentation/treatment.py` and `adapters/rendering.py`

Select treatment and verify the actual readable output. The renderer can supply measurements or a minimal drawing while the presentation owner decides legibility.

[Contract ARC-SBX-A01-000210#P03](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000210p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000420#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/07-LLD-SBX-A01-000420-Workbook-methodology.md#lld-sbx-a01-000420r04) · [LLD-SBX-A01-000440#R02](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/09-LLD-SBX-A01-000440-Release-eligibility.md#lld-sbx-a01-000440r02) · [LLD-SBX-A01-000530#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/23-LLD-SBX-A01-000530-Editable-return.md#lld-sbx-a01-000530r04) · [LLD-SBX-A01-000610#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/39-LLD-SBX-A01-000610-Workbook-navigation.md#lld-sbx-a01-000610r04) · [LLD-SBX-A01-000650#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/47-LLD-SBX-A01-000650-Dated-marks.md#lld-sbx-a01-000650r03) · [LLD-SBX-A01-000700#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/57-LLD-SBX-A01-000700-Detached-conclusion.md#lld-sbx-a01-000700r02) · [LLD-SBX-A01-000710#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/59-LLD-SBX-A01-000710-Treatment-precedence.md#lld-sbx-a01-000710r03) · [LLD-SBX-A01-000720#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r02) · [LLD-SBX-A01-000730#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/63-LLD-SBX-A01-000730-Issued-treatment.md#lld-sbx-a01-000730r02) · [LLD-SBX-A01-001030#R02](../../../05-LLD/01-Stratbox/02-Source-methods/63-LLD-SBX-A01-001030-Form-handover.md#lld-sbx-a01-001030r02) · [LLD-SBX-A01-001080#R03](../../../05-LLD/01-Stratbox/02-Source-methods/73-LLD-SBX-A01-001080-Survey-handover.md#lld-sbx-a01-001080r03) · [LLD-SBX-A01-001160#R03](../../../05-LLD/01-Stratbox/02-Source-methods/89-LLD-SBX-A01-001160-Credit-edition.md#lld-sbx-a01-001160r03) · [LLD-SBX-A01-001420#R02](../../../05-LLD/01-Stratbox/02-Source-methods/141-LLD-SBX-A01-001420-Indicator-delivery.md#lld-sbx-a01-001420r02)

### Issue and correction authority

[Logical element ARC-SBX-A01-000220](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000220)

#### ARC-SBX-A01-000220#M01

**Designate.** `publication/designation.py`

Commit one complete roster and its visible designation under the intended scope. Inquire by original intent following a lost reply.

[Contract ARC-SBX-A01-000220#P01](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000220p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000440#R04](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/09-LLD-SBX-A01-000440-Release-eligibility.md#lld-sbx-a01-000440r04) · [LLD-SBX-A01-000450#R02](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/11-LLD-SBX-A01-000450-Workbook-set-replacement.md#lld-sbx-a01-000450r02) · [LLD-SBX-A01-000460#R01](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/13-LLD-SBX-A01-000460-Release-receipts.md#lld-sbx-a01-000460r01) · [LLD-SBX-A01-000470#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/11-LLD-SBX-A01-000470-Quoting-a-release.md#lld-sbx-a01-000470r03) · [LLD-SBX-A01-000480#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/13-LLD-SBX-A01-000480-Replaced-workbook-reading.md#lld-sbx-a01-000480r03) · [LLD-SBX-A01-000700#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/57-LLD-SBX-A01-000700-Detached-conclusion.md#lld-sbx-a01-000700r04) · [LLD-SBX-A01-000720#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r04) · [LLD-SBX-A01-002360#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/39-LLD-SBX-A01-002360-Adjusted-issue.md#lld-sbx-a01-002360r04) · [LLD-SBX-A01-002380#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/43-LLD-SBX-A01-002380-Adjusted-correction.md#lld-sbx-a01-002380r03) · [LLD-SBX-A01-002800#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/93-LLD-SBX-A01-002800-Detached-association.md#lld-sbx-a01-002800r03)

#### ARC-SBX-A01-000220#M02

**Inspect and correct.** `publication/correction.py`

Identify affected audiences, intervening use and the actual outgoing statement. Order an authorized replacement or withdrawal with its scope.

[Contract ARC-SBX-A01-000220#P02](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000220p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000430#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/09-LLD-SBX-A01-000430-Delivered-explanation-corrections.md#lld-sbx-a01-000430r04) · [LLD-SBX-A01-000480#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/13-LLD-SBX-A01-000480-Replaced-workbook-reading.md#lld-sbx-a01-000480r04) · [LLD-SBX-A01-000490#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/15-LLD-SBX-A01-000490-Reader-corrections.md#lld-sbx-a01-000490r03) · [LLD-SBX-A01-000540#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/25-LLD-SBX-A01-000540-Returned-file-remedy.md#lld-sbx-a01-000540r02) · [LLD-SBX-A01-000630#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/43-LLD-SBX-A01-000630-Economic-reading-assurance.md#lld-sbx-a01-000630r04) · [LLD-SBX-A01-000730#R05](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/63-LLD-SBX-A01-000730-Issued-treatment.md#lld-sbx-a01-000730r05) · [LLD-SBX-A01-001530#R04](../../../05-LLD/01-Stratbox/02-Source-methods/163-LLD-SBX-A01-001530-Population-revisions.md#lld-sbx-a01-001530r04) · [LLD-SBX-A01-001780#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/51-LLD-SBX-A01-001780-Panel-reassessment.md#lld-sbx-a01-001780r04) · [LLD-SBX-A01-002080#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/43-LLD-SBX-A01-002080-Method-decision.md#lld-sbx-a01-002080r04) · [LLD-SBX-A01-002090#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/45-LLD-SBX-A01-002090-Statement-support.md#lld-sbx-a01-002090r01) · [LLD-SBX-A01-002110#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/49-LLD-SBX-A01-002110-Interpretation-repair.md#lld-sbx-a01-002110r03) · [LLD-SBX-A01-002380#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/43-LLD-SBX-A01-002380-Adjusted-correction.md#lld-sbx-a01-002380r03) · [LLD-SBX-A01-002810#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/95-LLD-SBX-A01-002810-Comparison-correction.md#lld-sbx-a01-002810r03)

#### ARC-SBX-A01-000220#M03

**Reconcile an external effect.** `publication/delivery.py` + `publication/local_changes.py`

The delivery owner binds order, destination, attempts, inquiry and settlement terms. The local participant checks the exact approved action and the effective predecessor at each file change. Bind an authorized custodian and durable attempt history when later inquiry is required. Refuse an unsupported conditional change or recovery promise. Keep this route independent of an application or optional supplier. A service-backed move returns through the same evidence boundary.

[Contract ARC-SBX-A01-000220#P03](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000220p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000090#R04](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/07-LLD-SBX-A01-000090-Publication-notices.md#lld-sbx-a01-000090r04) · [LLD-SBX-A01-000280#R03](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/05-LLD-SBX-A01-000280-Withdrawal-and-surviving-work.md#lld-sbx-a01-000280r03) · [LLD-SBX-A01-000290#R04](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/07-LLD-SBX-A01-000290-Repeating-an-uncertain-change.md#lld-sbx-a01-000290r04) · [LLD-SBX-A01-000350#R02](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/15-LLD-SBX-A01-000350-Saved-economic-selections.md#lld-sbx-a01-000350r02) · [LLD-SBX-A01-000430#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/09-LLD-SBX-A01-000430-Delivered-explanation-corrections.md#lld-sbx-a01-000430r02) · [LLD-SBX-A01-000450#R03](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/11-LLD-SBX-A01-000450-Workbook-set-replacement.md#lld-sbx-a01-000450r03) · [LLD-SBX-A01-000460#R02](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/13-LLD-SBX-A01-000460-Release-receipts.md#lld-sbx-a01-000460r02) · [LLD-SBX-A01-000490#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/15-LLD-SBX-A01-000490-Reader-corrections.md#lld-sbx-a01-000490r04) · [LLD-SBX-A01-000510#R05](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r05) · [LLD-SBX-A01-000540#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/25-LLD-SBX-A01-000540-Returned-file-remedy.md#lld-sbx-a01-000540r04) · [LLD-SBX-A01-000800#R04](../../../05-LLD/01-Stratbox/02-Source-methods/17-LLD-SBX-A01-000800-Retail-archive.md#lld-sbx-a01-000800r04) · [LLD-SBX-A01-000810#R03](../../../05-LLD/01-Stratbox/02-Source-methods/19-LLD-SBX-A01-000810-Retail-custody.md#lld-sbx-a01-000810r03) · [LLD-SBX-A01-000970#R03](../../../05-LLD/01-Stratbox/02-Source-methods/51-LLD-SBX-A01-000970-Form-replay.md#lld-sbx-a01-000970r03) · [LLD-SBX-A01-001030#R03](../../../05-LLD/01-Stratbox/02-Source-methods/63-LLD-SBX-A01-001030-Form-handover.md#lld-sbx-a01-001030r03) · [LLD-SBX-A01-001080#R04](../../../05-LLD/01-Stratbox/02-Source-methods/73-LLD-SBX-A01-001080-Survey-handover.md#lld-sbx-a01-001080r04) · [LLD-SBX-A01-001100#R04](../../../05-LLD/01-Stratbox/02-Source-methods/77-LLD-SBX-A01-001100-Credit-inquiry.md#lld-sbx-a01-001100r04) · [LLD-SBX-A01-001160#R04](../../../05-LLD/01-Stratbox/02-Source-methods/89-LLD-SBX-A01-001160-Credit-edition.md#lld-sbx-a01-001160r04) · [LLD-SBX-A01-001250#R04](../../../05-LLD/01-Stratbox/02-Source-methods/107-LLD-SBX-A01-001250-Register-comparison.md#lld-sbx-a01-001250r04) · [LLD-SBX-A01-001360#R04](../../../05-LLD/01-Stratbox/02-Source-methods/129-LLD-SBX-A01-001360-Fiscal-delivery.md#lld-sbx-a01-001360r04) · [LLD-SBX-A01-001420#R04](../../../05-LLD/01-Stratbox/02-Source-methods/141-LLD-SBX-A01-001420-Indicator-delivery.md#lld-sbx-a01-001420r04) · [LLD-SBX-A01-001530#R04](../../../05-LLD/01-Stratbox/02-Source-methods/163-LLD-SBX-A01-001530-Population-revisions.md#lld-sbx-a01-001530r04) · [LLD-SBX-A01-001780#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/51-LLD-SBX-A01-001780-Panel-reassessment.md#lld-sbx-a01-001780r04) · [LLD-SBX-A01-002100#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/47-LLD-SBX-A01-002100-Correction-disclosure.md#lld-sbx-a01-002100r04) · [LLD-SBX-A01-002110#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/49-LLD-SBX-A01-002110-Interpretation-repair.md#lld-sbx-a01-002110r04) · [LLD-SBX-A01-002380#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/43-LLD-SBX-A01-002380-Adjusted-correction.md#lld-sbx-a01-002380r04) · [LLD-SBX-A01-002800#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/93-LLD-SBX-A01-002800-Detached-association.md#lld-sbx-a01-002800r03) · [LLD-SBX-A01-002810#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/95-LLD-SBX-A01-002810-Comparison-correction.md#lld-sbx-a01-002810r03)

### Analytical catalogue and search

[Logical element ARC-SBX-A01-000230](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000230)

#### ARC-SBX-A01-000230#M01

**Find an eligible action.** `catalogue/search.py`

Resolve terms against the permitted operation descriptions. Retain alternatives where the user's requested measure is ambiguous.

[Contract ARC-SBX-A01-000230#P01](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000230p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000220#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/13-LLD-SBX-A01-000220-Action-and-port-resolution.md#lld-sbx-a01-000220r01) · [LLD-SBX-A01-000320#R02](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/09-LLD-SBX-A01-000320-Visible-catalogue.md#lld-sbx-a01-000320r02) · [LLD-SBX-A01-000330#R03](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/11-LLD-SBX-A01-000330-Question-resolution.md#lld-sbx-a01-000330r03) · [LLD-SBX-A01-000350#R01](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/15-LLD-SBX-A01-000350-Saved-economic-selections.md#lld-sbx-a01-000350r01) · [LLD-SBX-A01-000360#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/15-LLD-SBX-A01-000360-Comparing-search-decisions.md#lld-sbx-a01-000360r02) · [LLD-SBX-A01-001690#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/33-LLD-SBX-A01-001690-Method-choice.md#lld-sbx-a01-001690r01)

#### ARC-SBX-A01-000230#M02

**Bound and assess.** `catalogue/coverage.py`

Assess the eligible search population, shared dependencies and unseen portions. Prevent an incomplete search from implying absence.

[Contract ARC-SBX-A01-000230#P02](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000230p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000320#R02](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/09-LLD-SBX-A01-000320-Visible-catalogue.md#lld-sbx-a01-000320r02) · [LLD-SBX-A01-000340#R04](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/13-LLD-SBX-A01-000340-Common-method-coverage.md#lld-sbx-a01-000340r04) · [LLD-SBX-A01-000360#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/15-LLD-SBX-A01-000360-Comparing-search-decisions.md#lld-sbx-a01-000360r03)

### SDK and notebook session

[Logical element ARC-SBX-A01-000240](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000240)

#### ARC-SBX-A01-000240#M01

**Call or inspect.** `sdk/session.py` and `sdk/origin.py`

Bind the effective package, resource set, session, action and space before a call. Separate retrieval and submission from local evaluation.

[Contract ARC-SBX-A01-000240#P01](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000240p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000140#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/05-LLD-SBX-A01-000140-Analytical-invocation.md#lld-sbx-a01-000140r01) · [LLD-SBX-A01-000180#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/09-LLD-SBX-A01-000180-Notebook-custody.md#lld-sbx-a01-000180r01) · [LLD-SBX-A01-001690#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/33-LLD-SBX-A01-001690-Method-choice.md#lld-sbx-a01-001690r04) · [LLD-SBX-A01-001990#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/25-LLD-SBX-A01-001990-Indicator-definition.md#lld-sbx-a01-001990r01) · [LLD-SBX-A01-002780#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/89-LLD-SBX-A01-002780-Equivalent-readings.md#lld-sbx-a01-002780r02)

#### ARC-SBX-A01-000240#M02

**Hand over.** `sdk/handover.py`

Describe the retained selection, rights and outstanding commitments. Re-establish evidence in the receiving context before relying on an earlier session.

[Contract ARC-SBX-A01-000240#P02](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000240p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000180#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/09-LLD-SBX-A01-000180-Notebook-custody.md#lld-sbx-a01-000180r03) · [LLD-SBX-A01-000640#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/45-LLD-SBX-A01-000640-Table-evidence.md#lld-sbx-a01-000640r04) · [LLD-SBX-A01-002050#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/37-LLD-SBX-A01-002050-Indicator-transfer.md#lld-sbx-a01-002050r01) · [LLD-SBX-A01-002350#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/37-LLD-SBX-A01-002350-Estimate-reuse.md#lld-sbx-a01-002350r01) · [LLD-SBX-A01-002730#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/79-LLD-SBX-A01-002730-Restored-rank.md#lld-sbx-a01-002730r01)

### File and service adapters

[Logical element ARC-SBX-A01-000250](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250)

#### ARC-SBX-A01-000250#M01

**Select a file use.** `adapters/files/profile.py`

Select format, bounded role and preservation conditions. A display-only adapter cannot claim an editable round trip.

[Contract ARC-SBX-A01-000250#P01](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000500#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/17-LLD-SBX-A01-000500-File-use-contract.md#lld-sbx-a01-000500r01) · [LLD-SBX-A01-000510#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r01) · [LLD-SBX-A01-000690#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/55-LLD-SBX-A01-000690-Numeric-copy.md#lld-sbx-a01-000690r02) · [LLD-SBX-A01-000960#R02](../../../05-LLD/01-Stratbox/02-Source-methods/49-LLD-SBX-A01-000960-Form-conversion.md#lld-sbx-a01-000960r02)

#### ARC-SBX-A01-000250#M02

**Read members.** `adapters/files/members.py` and `adapters/files/readers.py`

Bind the actual edition and required companions. Limit stream use, retain borrowed lifetimes and report incomplete material before interpretation.

[Contract ARC-SBX-A01-000250#P02](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000500#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/17-LLD-SBX-A01-000500-File-use-contract.md#lld-sbx-a01-000500r02) · [LLD-SBX-A01-000510#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r02) · [LLD-SBX-A01-000520#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/21-LLD-SBX-A01-000520-Record-decoding.md#lld-sbx-a01-000520r02) · [LLD-SBX-A01-000750#R01](../../../05-LLD/01-Stratbox/02-Source-methods/07-LLD-SBX-A01-000750-Retail-supply.md#lld-sbx-a01-000750r01) · [LLD-SBX-A01-000770#R01](../../../05-LLD/01-Stratbox/02-Source-methods/11-LLD-SBX-A01-000770-Retail-interpretation.md#lld-sbx-a01-000770r01) · [LLD-SBX-A01-000880#R02](../../../05-LLD/01-Stratbox/02-Source-methods/33-LLD-SBX-A01-000880-Monetary-observations.md#lld-sbx-a01-000880r02) · [LLD-SBX-A01-000950#R03](../../../05-LLD/01-Stratbox/02-Source-methods/47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r03) · [LLD-SBX-A01-000960#R02](../../../05-LLD/01-Stratbox/02-Source-methods/49-LLD-SBX-A01-000960-Form-conversion.md#lld-sbx-a01-000960r02) · [LLD-SBX-A01-000970#R04](../../../05-LLD/01-Stratbox/02-Source-methods/51-LLD-SBX-A01-000970-Form-replay.md#lld-sbx-a01-000970r04) · [LLD-SBX-A01-000980#R03](../../../05-LLD/01-Stratbox/02-Source-methods/53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980r03) · [LLD-SBX-A01-001040#R01](../../../05-LLD/01-Stratbox/02-Source-methods/65-LLD-SBX-A01-001040-Survey-positions.md#lld-sbx-a01-001040r01) · [LLD-SBX-A01-001180#R02](../../../05-LLD/01-Stratbox/02-Source-methods/93-LLD-SBX-A01-001180-Register-material.md#lld-sbx-a01-001180r02) · [LLD-SBX-A01-001210#R04](../../../05-LLD/01-Stratbox/02-Source-methods/99-LLD-SBX-A01-001210-Register-profiles.md#lld-sbx-a01-001210r04) · [LLD-SBX-A01-001290#R01](../../../05-LLD/01-Stratbox/02-Source-methods/115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r01) · [LLD-SBX-A01-001350#R04](../../../05-LLD/01-Stratbox/02-Source-methods/127-LLD-SBX-A01-001350-Fiscal-records.md#lld-sbx-a01-001350r04) · [LLD-SBX-A01-001370#R02](../../../05-LLD/01-Stratbox/02-Source-methods/131-LLD-SBX-A01-001370-Rosstat-issues.md#lld-sbx-a01-001370r02) · [LLD-SBX-A01-001390#R01](../../../05-LLD/01-Stratbox/02-Source-methods/135-LLD-SBX-A01-001390-Indicator-tokens.md#lld-sbx-a01-001390r01) · [LLD-SBX-A01-001400#R01](../../../05-LLD/01-Stratbox/02-Source-methods/137-LLD-SBX-A01-001400-Industrial-periods.md#lld-sbx-a01-001400r01) · [LLD-SBX-A01-001440#R01](../../../05-LLD/01-Stratbox/02-Source-methods/145-LLD-SBX-A01-001440-Population-sources.md#lld-sbx-a01-001440r01)

#### ARC-SBX-A01-000250#M03

**Check a returned file.** `adapters/files/verification.py` and `adapters/files/writers.py`

Write only the authorized representation and verify recipient material against independent positions. Report unpreserved features and shared reader limitations.

[Contract ARC-SBX-A01-000250#P03](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000420#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/07-LLD-SBX-A01-000420-Workbook-methodology.md#lld-sbx-a01-000420r04) · [LLD-SBX-A01-000430#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/09-LLD-SBX-A01-000430-Delivered-explanation-corrections.md#lld-sbx-a01-000430r01) · [LLD-SBX-A01-000450#R02](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/11-LLD-SBX-A01-000450-Workbook-set-replacement.md#lld-sbx-a01-000450r02) · [LLD-SBX-A01-000460#R02](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/13-LLD-SBX-A01-000460-Release-receipts.md#lld-sbx-a01-000460r02) · [LLD-SBX-A01-000480#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/13-LLD-SBX-A01-000480-Replaced-workbook-reading.md#lld-sbx-a01-000480r01) · [LLD-SBX-A01-000530#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/23-LLD-SBX-A01-000530-Editable-return.md#lld-sbx-a01-000530r02) · [LLD-SBX-A01-000540#I01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/25-LLD-SBX-A01-000540-Returned-file-remedy.md#lld-sbx-a01-000540i01) · [LLD-SBX-A01-000620#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/41-LLD-SBX-A01-000620-Exact-and-displayed-values.md#lld-sbx-a01-000620r03) · [LLD-SBX-A01-000690#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/55-LLD-SBX-A01-000690-Numeric-copy.md#lld-sbx-a01-000690r04) · [LLD-SBX-A01-000800#R03](../../../05-LLD/01-Stratbox/02-Source-methods/17-LLD-SBX-A01-000800-Retail-archive.md#lld-sbx-a01-000800r03) · [LLD-SBX-A01-000810#R03](../../../05-LLD/01-Stratbox/02-Source-methods/19-LLD-SBX-A01-000810-Retail-custody.md#lld-sbx-a01-000810r03) · [LLD-SBX-A01-000960#R03](../../../05-LLD/01-Stratbox/02-Source-methods/49-LLD-SBX-A01-000960-Form-conversion.md#lld-sbx-a01-000960r03) · [LLD-SBX-A01-000970#R02](../../../05-LLD/01-Stratbox/02-Source-methods/51-LLD-SBX-A01-000970-Form-replay.md#lld-sbx-a01-000970r02) · [LLD-SBX-A01-001020#R05](../../../05-LLD/01-Stratbox/02-Source-methods/61-LLD-SBX-A01-001020-Form-workbooks.md#lld-sbx-a01-001020r05) · [LLD-SBX-A01-001030#R02](../../../05-LLD/01-Stratbox/02-Source-methods/63-LLD-SBX-A01-001030-Form-handover.md#lld-sbx-a01-001030r02) · [LLD-SBX-A01-001080#R03](../../../05-LLD/01-Stratbox/02-Source-methods/73-LLD-SBX-A01-001080-Survey-handover.md#lld-sbx-a01-001080r03) · [LLD-SBX-A01-001160#R03](../../../05-LLD/01-Stratbox/02-Source-methods/89-LLD-SBX-A01-001160-Credit-edition.md#lld-sbx-a01-001160r03) · [LLD-SBX-A01-001290#R01](../../../05-LLD/01-Stratbox/02-Source-methods/115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r01) · [LLD-SBX-A01-001420#R02](../../../05-LLD/01-Stratbox/02-Source-methods/141-LLD-SBX-A01-001420-Indicator-delivery.md#lld-sbx-a01-001420r02) · [LLD-SBX-A01-001510#R03](../../../05-LLD/01-Stratbox/02-Source-methods/159-LLD-SBX-A01-001510-Population-exchange.md#lld-sbx-a01-001510r03)

#### ARC-SBX-A01-000250#M04

**Request a service.** `adapters/services.py`

Invoke only the qualified service entry on scoped material with its budget and evidence terms. Return attributed results for the relevant domain decision.

[Contract ARC-SBX-A01-000250#P04](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p04)

**Detailed decisions (derived).** [LLD-SBX-A01-000500#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/17-LLD-SBX-A01-000500-File-use-contract.md#lld-sbx-a01-000500r03) · [LLD-SBX-A01-000640#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/45-LLD-SBX-A01-000640-Table-evidence.md#lld-sbx-a01-000640r03) · [LLD-SBX-A01-000740#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/65-LLD-SBX-A01-000740-Service-at-invocation.md#lld-sbx-a01-000740r02) · [LLD-SBX-A01-002250#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/17-LLD-SBX-A01-002250-Seasonal-order.md#lld-sbx-a01-002250r03) · [LLD-SBX-A01-002260#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/19-LLD-SBX-A01-002260-Seasonal-attempt.md#lld-sbx-a01-002260r01) · [LLD-SBX-A01-002270#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/21-LLD-SBX-A01-002270-Adjustment-association.md#lld-sbx-a01-002270r02) · [LLD-SBX-A01-002350#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/37-LLD-SBX-A01-002350-Estimate-reuse.md#lld-sbx-a01-002350r02)

## 3. Isolation, recovery and change

The existing SDK, discovery markers, lazy exports and notebook loading illustrate several ways to locate a candidate. They cannot establish that the active kernel uses its resources. Compare a fresh reader, an old kernel and a changed source in `tests/sdk/test_loaded_origin.py`. In `tests/contracts/test_combinations.py` exercise all C rows of the composition matrix with optional packages physically absent where required.

At `tests/universe/test_adapter_equivalence.py` require the same pinned order, ties and gaps from the local adapter and a second eligible service. Inject a changed designation mid-read. Compare `tests/books/test_cross_edition.py` with `tests/publication/test_lost_designation.py`. Omit a required national position everywhere, then lose the reply after a complete replacement. The first cannot pass by agreement of two omissions. The second requires inquiry before another release. `tests/adapters/test_reader_independence.py` challenges identical writer and reader mistakes.

Backend choice remains bounded by the contract. A database-specific facility can remain inside a storage implementation. A replacement that cannot recover old decisions or that silently changes ordering cannot inherit the earlier offer. Retain qualified read-only use independently.
