# Which modules decide what an observation means?

**The statistical package accepts a closed question without opening a store. Source interpreters must establish the same position contract before their readings can take that route.**

Proposed physical architecture, edition 1. Apply the [composition rules](01-Repository-composition.md). Unless stated otherwise, module paths below start at `stratbox/src/stratbox/`. A physical assignment identifies who realizes an operation. The linked port and its bindings govern use.

## Contents

1. Package boundary and material.
2. Modules and decision rights.
3. Isolation, recovery and change.

## 1. Package boundary and material

**FIXED.** The `stratbox` project grants its root `pyproject.toml` and `MANIFEST.in` the C inventory only. Use explicit package and resource membership. The present package finder already restricts its namespace but the source tree nests forecast work and the SDK reaches into that implementation. The target C entry exports statistical calls through `sdk/session.py`. It has no forecast shim. A joint caller supplies an explicit selection. The separate forecast entry retains its own history.

**Catalogue custody.** `contracts/catalogue-history.json` defines separate conditional orders for feed evidence and personal choices. `issues/history.py` binds the approved store and checks the promised uniqueness, durability, authority at commitment, ordered recovery, retention and inquiry interval. In the direct profile it supplies a local transactional implementation under the granted catalogue root outside the source tree. `feeds/` and `choices/` there delimit independent history scopes. Keep registration boundaries and source events for one feed in the same order. Keep saved-choice revisions in their holder's order. Validate nonoverlapping custodians on movement. A supplied service can provide a compatible store under the same checks. Missing support limits use to eligible reads or previews. Neither a Universe publication nor a client journal is a prerequisite.

The analytical search owner can propose a match. The choice owner accepts it. Where an external destination actually decides a save, require its authoritative conditional history and bind the local entry to its attributed disposition. The release owner reconciles any separate transfer attempt. Never claim two independent commits form a single save. Apply current access and audience limits on every return.

The `contracts/` directory adds `operation.json` for role, ports, budget and results, `position.json` for quantity, qualification and permitted transformations, and `selection.json` for retained factual evidence crossing the package boundary. The request owner controls operation terms. The position owner controls the second contract. Universe controls the selection envelope. A pure supplied call needs the applicable value contracts only. An independent example resides at project `examples/quarter.py`. It consumes the public entry, with no startup side effects required from the example itself.

`positions/` admits values and imports no domain. `issues/` owns time, occurrence and the publisher catalogue. `domains/` can depend on position and issue value contracts. It receives files, dated references and prior choices through declared input ports. Network acquisition, policy to grant access and replacement of a published result belong outside the interpreters. An interpreter can submit an issue question but cannot install a new current choice. `requests/` consumes the contracts and selected operation through an injected entry. Avoid an import cycle between discovery and the operations discovered.

Keep the public source grouping by issuer, separately recording the economy covered. Under `domains/russia/` the exact issuer directories are `cbr`, `domrf`, `fns`, `frank_rg`, `mineconomy`, `minfin`, `moex` and `rosstat`. Under `domains/world/` include `jpmorgan`. Each has `source.json` for identity, coverage, release checks, material roles and eligible operations. `issues/observations.py` consumes those declarations. For a monitoring-only offer the eligible set ends at observation. The presence of a directory never promises a statistical series. Bounded readers for each declared file family enter through the file adapter.

Keep common dated inputs under `resources/reference/`. The bank set contains `banks/manifest.json`, `banks/aliases.csv`, `banks/selections.csv` and `banks/official.xlsx`. Geography contains `geography/manifest.json`, `geography/territories.csv`, `geography/aliases.csv`, `geography/transitions.csv` and `geography/regional.json`. Industry contains `okved2/manifest.json`, `okved2/data.csv`, `okved2/structure.csv` and `okved2/meta.csv`. Preserve source, issue, precision, coverage and mapping alternatives inside each versioned set. A flattened selection file must distinguish the earlier selection families. A new copy with the same filename cannot replace evidence for a historical answer.

Inside `domains/russia/cbr/` use `forms/formN.csv` for N in 101, 102, 123, 135, 802 and 805. Use `sors/crosswalk_manifest.json`, `sors/atom_class_edges.csv`, `sors/legacy_atoms.csv` and `sors/legacy_node_membership.csv` for the dated sector bridge. Compare each set independently against its required membership and source identities. These are domain definitions. Incoming reports remain external materials.

## 2. Modules and decision rights

### Analytical request boundary

[Logical element ARC-SBX-A01-000010](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000010)

#### ARC-SBX-A01-000010#M01

**Discover.** `requests/catalogue.py`

Match the requested capability to the named input and return roles visible to this caller. Preserve the difference between a listed family and an invocable operation.

[Contract ARC-SBX-A01-000010#P01](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000010p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000220#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/13-LLD-SBX-A01-000220-Action-and-port-resolution.md#lld-sbx-a01-000220r02) · [LLD-SBX-A01-000230#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/15-LLD-SBX-A01-000230-Obligation-expansion.md#lld-sbx-a01-000230r01) · [LLD-SBX-A01-001690#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/33-LLD-SBX-A01-001690-Method-choice.md#lld-sbx-a01-001690r01)

#### ARC-SBX-A01-000010#M02

**Prepare.** `requests/terms.py`

Freeze the selected question, choices and effect limits before planning. Return a changed term to its caller for a fresh decision.

[Contract ARC-SBX-A01-000010#P02](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000010p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000120#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/01-LLD-SBX-A01-000120-Statistical-route-admission.md#lld-sbx-a01-000120r02) · [LLD-SBX-A01-000140#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/05-LLD-SBX-A01-000140-Analytical-invocation.md#lld-sbx-a01-000140r01) · [LLD-SBX-A01-000190#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/11-LLD-SBX-A01-000190-Reuse-and-live-sharing.md#lld-sbx-a01-000190r01) · [LLD-SBX-A01-000240#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/17-LLD-SBX-A01-000240-Request-review.md#lld-sbx-a01-000240r01) · [LLD-SBX-A01-000310#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/13-LLD-SBX-A01-000310-Evidence-for-a-bounded-question.md#lld-sbx-a01-000310r01) · [LLD-SBX-A01-000330#R04](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/11-LLD-SBX-A01-000330-Question-resolution.md#lld-sbx-a01-000330r04) · [LLD-SBX-A01-000550#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/27-LLD-SBX-A01-000550-Economic-order.md#lld-sbx-a01-000550r01) · [LLD-SBX-A01-000710#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/59-LLD-SBX-A01-000710-Treatment-precedence.md#lld-sbx-a01-000710r03) · [LLD-SBX-A01-001690#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/33-LLD-SBX-A01-001690-Method-choice.md#lld-sbx-a01-001690r03)

#### ARC-SBX-A01-000010#M03

**Invoke.** `requests/invoke.py`

Recheck the sealed call against the active grant. Route an independent calculation directly and expose a separate uncertain outcome when a commissioned action loses contact.

[Contract ARC-SBX-A01-000010#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000010p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000010#R05](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r05) · [LLD-SBX-A01-000140#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/05-LLD-SBX-A01-000140-Analytical-invocation.md#lld-sbx-a01-000140r03) · [LLD-SBX-A01-000240#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/17-LLD-SBX-A01-000240-Request-review.md#lld-sbx-a01-000240r03) · [LLD-SBX-A01-000410#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/05-LLD-SBX-A01-000410-Explanation-replies.md#lld-sbx-a01-000410r03) · [LLD-SBX-A01-000640#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/45-LLD-SBX-A01-000640-Table-evidence.md#lld-sbx-a01-000640r01) · [LLD-SBX-A01-000710#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/59-LLD-SBX-A01-000710-Treatment-precedence.md#lld-sbx-a01-000710r04) · [LLD-SBX-A01-001100#R01](../../../05-LLD/01-Stratbox/02-Source-methods/77-LLD-SBX-A01-001100-Credit-inquiry.md#lld-sbx-a01-001100r01) · [LLD-SBX-A01-001240#R03](../../../05-LLD/01-Stratbox/02-Source-methods/105-LLD-SBX-A01-001240-Register-disclosure.md#lld-sbx-a01-001240r03) · [LLD-SBX-A01-001750#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/45-LLD-SBX-A01-001750-Panel-outcomes.md#lld-sbx-a01-001750r04)

### Statistical position contract

[Logical element ARC-SBX-A01-000020](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020)

#### ARC-SBX-A01-000020#M01

**Admit a route.** `positions/routes.py`

Classify every requested material transition and repeat the check on a same-stage substitution. Reject a shortcut that would discard a required interpretation.

[Contract ARC-SBX-A01-000020#P01](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000120#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/01-LLD-SBX-A01-000120-Statistical-route-admission.md#lld-sbx-a01-000120r01)

#### ARC-SBX-A01-000020#M02

**Qualify a row.** `positions/rows.py` and `positions/references.py`

Join common table terms to row dimensions and dated correspondences. Keep an unresolved split with the source population pending supporting evidence.

[Contract ARC-SBX-A01-000020#P02](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000070#R03](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r03) · [LLD-SBX-A01-000100#R02](../../../05-LLD/01-Stratbox/02-Source-methods/03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02) · [LLD-SBX-A01-000110#R01](../../../05-LLD/01-Stratbox/02-Source-methods/05-LLD-SBX-A01-000110-Compact-statistical-records.md#lld-sbx-a01-000110r01) · [LLD-SBX-A01-000130#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r01) · [LLD-SBX-A01-000150#R02](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/01-LLD-SBX-A01-000150-Universe-admission.md#lld-sbx-a01-000150r02) · [LLD-SBX-A01-000400#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/03-LLD-SBX-A01-000400-Explanation-bindings.md#lld-sbx-a01-000400r01) · [LLD-SBX-A01-000520#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/21-LLD-SBX-A01-000520-Record-decoding.md#lld-sbx-a01-000520r03) · [LLD-SBX-A01-000590#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/35-LLD-SBX-A01-000590-Country-correspondence.md#lld-sbx-a01-000590r01) · [LLD-SBX-A01-000770#R03](../../../05-LLD/01-Stratbox/02-Source-methods/11-LLD-SBX-A01-000770-Retail-interpretation.md#lld-sbx-a01-000770r03) · [LLD-SBX-A01-000880#R02](../../../05-LLD/01-Stratbox/02-Source-methods/33-LLD-SBX-A01-000880-Monetary-observations.md#lld-sbx-a01-000880r02) · [LLD-SBX-A01-000890#R01](../../../05-LLD/01-Stratbox/02-Source-methods/35-LLD-SBX-A01-000890-Debt-ranges.md#lld-sbx-a01-000890r01) · [LLD-SBX-A01-000940#R03](../../../05-LLD/01-Stratbox/02-Source-methods/45-LLD-SBX-A01-000940-Form-calendar.md#lld-sbx-a01-000940r03) · [LLD-SBX-A01-000950#R02](../../../05-LLD/01-Stratbox/02-Source-methods/47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r02) · [LLD-SBX-A01-000980#R01](../../../05-LLD/01-Stratbox/02-Source-methods/53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980r01) · [LLD-SBX-A01-000990#R01](../../../05-LLD/01-Stratbox/02-Source-methods/55-LLD-SBX-A01-000990-Statement-expressions.md#lld-sbx-a01-000990r01) · [LLD-SBX-A01-001000#R01](../../../05-LLD/01-Stratbox/02-Source-methods/57-LLD-SBX-A01-001000-Reported-indicators.md#lld-sbx-a01-001000r01) · [LLD-SBX-A01-001010#R01](../../../05-LLD/01-Stratbox/02-Source-methods/59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010r01) · [LLD-SBX-A01-001020#R03](../../../05-LLD/01-Stratbox/02-Source-methods/61-LLD-SBX-A01-001020-Form-workbooks.md#lld-sbx-a01-001020r03) · [LLD-SBX-A01-001190#R03](../../../05-LLD/01-Stratbox/02-Source-methods/95-LLD-SBX-A01-001190-Legal-kinds.md#lld-sbx-a01-001190r03) · [LLD-SBX-A01-001200#R01](../../../05-LLD/01-Stratbox/02-Source-methods/97-LLD-SBX-A01-001200-SME-controls.md#lld-sbx-a01-001200r01) · [LLD-SBX-A01-001210#R03](../../../05-LLD/01-Stratbox/02-Source-methods/99-LLD-SBX-A01-001210-Register-profiles.md#lld-sbx-a01-001210r03) · [LLD-SBX-A01-001250#R01](../../../05-LLD/01-Stratbox/02-Source-methods/107-LLD-SBX-A01-001250-Register-comparison.md#lld-sbx-a01-001250r01) · [LLD-SBX-A01-001350#R01](../../../05-LLD/01-Stratbox/02-Source-methods/127-LLD-SBX-A01-001350-Fiscal-records.md#lld-sbx-a01-001350r01) · [LLD-SBX-A01-001360#R01](../../../05-LLD/01-Stratbox/02-Source-methods/129-LLD-SBX-A01-001360-Fiscal-delivery.md#lld-sbx-a01-001360r01) · [LLD-SBX-A01-001380#R03](../../../05-LLD/01-Stratbox/02-Source-methods/133-LLD-SBX-A01-001380-KEP2-calendar.md#lld-sbx-a01-001380r03) · [LLD-SBX-A01-001400#R02](../../../05-LLD/01-Stratbox/02-Source-methods/137-LLD-SBX-A01-001400-Industrial-periods.md#lld-sbx-a01-001400r02) · [LLD-SBX-A01-001450#R02](../../../05-LLD/01-Stratbox/02-Source-methods/147-LLD-SBX-A01-001450-Municipal-paths.md#lld-sbx-a01-001450r02) · [LLD-SBX-A01-001460#R03](../../../05-LLD/01-Stratbox/02-Source-methods/149-LLD-SBX-A01-001460-Population-blocks.md#lld-sbx-a01-001460r03) · [LLD-SBX-A01-001510#R04](../../../05-LLD/01-Stratbox/02-Source-methods/159-LLD-SBX-A01-001510-Population-exchange.md#lld-sbx-a01-001510r04)

#### ARC-SBX-A01-000020#M03

**Match operands.** `positions/match.py`

Compare quantity, time support, revision bridge, population and scale before permitting conversion. Carry rounding bounds through a supported match.

[Contract ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000020#R04](../../../05-LLD/01-Stratbox/02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r04) · [LLD-SBX-A01-000100#R03](../../../05-LLD/01-Stratbox/02-Source-methods/03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r03) · [LLD-SBX-A01-000130#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r03) · [LLD-SBX-A01-000330#R03](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/11-LLD-SBX-A01-000330-Question-resolution.md#lld-sbx-a01-000330r03) · [LLD-SBX-A01-000650#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/47-LLD-SBX-A01-000650-Dated-marks.md#lld-sbx-a01-000650r01) · [LLD-SBX-A01-000660#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/49-LLD-SBX-A01-000660-Base-comparison.md#lld-sbx-a01-000660r01) · [LLD-SBX-A01-000780#R03](../../../05-LLD/01-Stratbox/02-Source-methods/13-LLD-SBX-A01-000780-Retail-positions.md#lld-sbx-a01-000780r03) · [LLD-SBX-A01-000790#R01](../../../05-LLD/01-Stratbox/02-Source-methods/15-LLD-SBX-A01-000790-Retail-comparison.md#lld-sbx-a01-000790r01) · [LLD-SBX-A01-000820#R03](../../../05-LLD/01-Stratbox/02-Source-methods/21-LLD-SBX-A01-000820-Office-counts.md#lld-sbx-a01-000820r03) · [LLD-SBX-A01-000830#R03](../../../05-LLD/01-Stratbox/02-Source-methods/23-LLD-SBX-A01-000830-Office-comparison.md#lld-sbx-a01-000830r03) · [LLD-SBX-A01-000840#R02](../../../05-LLD/01-Stratbox/02-Source-methods/25-LLD-SBX-A01-000840-Office-density.md#lld-sbx-a01-000840r02) · [LLD-SBX-A01-000850#R03](../../../05-LLD/01-Stratbox/02-Source-methods/27-LLD-SBX-A01-000850-Credit-roles.md#lld-sbx-a01-000850r03) · [LLD-SBX-A01-000860#R04](../../../05-LLD/01-Stratbox/02-Source-methods/29-LLD-SBX-A01-000860-Portfolios-and-funding.md#lld-sbx-a01-000860r04) · [LLD-SBX-A01-000870#R04](../../../05-LLD/01-Stratbox/02-Source-methods/31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r04) · [LLD-SBX-A01-000880#R03](../../../05-LLD/01-Stratbox/02-Source-methods/33-LLD-SBX-A01-000880-Monetary-observations.md#lld-sbx-a01-000880r03) · [LLD-SBX-A01-000890#R02](../../../05-LLD/01-Stratbox/02-Source-methods/35-LLD-SBX-A01-000890-Debt-ranges.md#lld-sbx-a01-000890r02) · [LLD-SBX-A01-000900#R01](../../../05-LLD/01-Stratbox/02-Source-methods/37-LLD-SBX-A01-000900-Overdue-share.md#lld-sbx-a01-000900r01) · [LLD-SBX-A01-000910#R02](../../../05-LLD/01-Stratbox/02-Source-methods/39-LLD-SBX-A01-000910-Currency-components.md#lld-sbx-a01-000910r02) · [LLD-SBX-A01-000920#R01](../../../05-LLD/01-Stratbox/02-Source-methods/41-LLD-SBX-A01-000920-Industry-components.md#lld-sbx-a01-000920r01) · [LLD-SBX-A01-000930#R02](../../../05-LLD/01-Stratbox/02-Source-methods/43-LLD-SBX-A01-000930-Industry-history.md#lld-sbx-a01-000930r02) · [LLD-SBX-A01-000950#R02](../../../05-LLD/01-Stratbox/02-Source-methods/47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r02) · [LLD-SBX-A01-000990#R05](../../../05-LLD/01-Stratbox/02-Source-methods/55-LLD-SBX-A01-000990-Statement-expressions.md#lld-sbx-a01-000990r05) · [LLD-SBX-A01-001000#R02](../../../05-LLD/01-Stratbox/02-Source-methods/57-LLD-SBX-A01-001000-Reported-indicators.md#lld-sbx-a01-001000r02) · [LLD-SBX-A01-001010#R03](../../../05-LLD/01-Stratbox/02-Source-methods/59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010r03) · [LLD-SBX-A01-001040#R03](../../../05-LLD/01-Stratbox/02-Source-methods/65-LLD-SBX-A01-001040-Survey-positions.md#lld-sbx-a01-001040r03) · [LLD-SBX-A01-001050#R03](../../../05-LLD/01-Stratbox/02-Source-methods/67-LLD-SBX-A01-001050-Account-populations.md#lld-sbx-a01-001050r03) · [LLD-SBX-A01-001060#R03](../../../05-LLD/01-Stratbox/02-Source-methods/69-LLD-SBX-A01-001060-Escrow-releases.md#lld-sbx-a01-001060r03) · [LLD-SBX-A01-001070#R04](../../../05-LLD/01-Stratbox/02-Source-methods/71-LLD-SBX-A01-001070-Survey-history.md#lld-sbx-a01-001070r04) · [LLD-SBX-A01-001090#R02](../../../05-LLD/01-Stratbox/02-Source-methods/75-LLD-SBX-A01-001090-Credit-supports.md#lld-sbx-a01-001090r02) · [LLD-SBX-A01-001110#R01](../../../05-LLD/01-Stratbox/02-Source-methods/79-LLD-SBX-A01-001110-Stock-feasibility.md#lld-sbx-a01-001110r01) · [LLD-SBX-A01-001130#R01](../../../05-LLD/01-Stratbox/02-Source-methods/83-LLD-SBX-A01-001130-Industry-allocations.md#lld-sbx-a01-001130r01) · [LLD-SBX-A01-001210#R03](../../../05-LLD/01-Stratbox/02-Source-methods/99-LLD-SBX-A01-001210-Register-profiles.md#lld-sbx-a01-001210r03) · [LLD-SBX-A01-001220#R02](../../../05-LLD/01-Stratbox/02-Source-methods/101-LLD-SBX-A01-001220-SME-calculations.md#lld-sbx-a01-001220r02) · [LLD-SBX-A01-001230#R01](../../../05-LLD/01-Stratbox/02-Source-methods/103-LLD-SBX-A01-001230-Register-arithmetic.md#lld-sbx-a01-001230r01) · [LLD-SBX-A01-001250#R02](../../../05-LLD/01-Stratbox/02-Source-methods/107-LLD-SBX-A01-001250-Register-comparison.md#lld-sbx-a01-001250r02) · [LLD-SBX-A01-001270#R02](../../../05-LLD/01-Stratbox/02-Source-methods/111-LLD-SBX-A01-001270-Budget-roles.md#lld-sbx-a01-001270r02) · [LLD-SBX-A01-001280#R03](../../../05-LLD/01-Stratbox/02-Source-methods/113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r03) · [LLD-SBX-A01-001290#R03](../../../05-LLD/01-Stratbox/02-Source-methods/115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r03) · [LLD-SBX-A01-001300#R01](../../../05-LLD/01-Stratbox/02-Source-methods/117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r01) · [LLD-SBX-A01-001310#R01](../../../05-LLD/01-Stratbox/02-Source-methods/119-LLD-SBX-A01-001310-Fiscal-pairs.md#lld-sbx-a01-001310r01) · [LLD-SBX-A01-001320#R02](../../../05-LLD/01-Stratbox/02-Source-methods/121-LLD-SBX-A01-001320-Fiscal-increments.md#lld-sbx-a01-001320r02) · [LLD-SBX-A01-001330#R01](../../../05-LLD/01-Stratbox/02-Source-methods/123-LLD-SBX-A01-001330-Fiscal-ratios.md#lld-sbx-a01-001330r01) · [LLD-SBX-A01-001340#R01](../../../05-LLD/01-Stratbox/02-Source-methods/125-LLD-SBX-A01-001340-Fund-residual.md#lld-sbx-a01-001340r01) · [LLD-SBX-A01-001390#R02](../../../05-LLD/01-Stratbox/02-Source-methods/135-LLD-SBX-A01-001390-Indicator-tokens.md#lld-sbx-a01-001390r02) · [LLD-SBX-A01-001410#R03](../../../05-LLD/01-Stratbox/02-Source-methods/139-LLD-SBX-A01-001410-Index-arithmetic.md#lld-sbx-a01-001410r03) · [LLD-SBX-A01-001440#R02](../../../05-LLD/01-Stratbox/02-Source-methods/145-LLD-SBX-A01-001440-Population-sources.md#lld-sbx-a01-001440r02) · [LLD-SBX-A01-001450#R04](../../../05-LLD/01-Stratbox/02-Source-methods/147-LLD-SBX-A01-001450-Municipal-paths.md#lld-sbx-a01-001450r04) · [LLD-SBX-A01-001470#R02](../../../05-LLD/01-Stratbox/02-Source-methods/151-LLD-SBX-A01-001470-Resident-components.md#lld-sbx-a01-001470r02) · [LLD-SBX-A01-001480#R01](../../../05-LLD/01-Stratbox/02-Source-methods/153-LLD-SBX-A01-001480-Population-controls.md#lld-sbx-a01-001480r01) · [LLD-SBX-A01-001490#R01](../../../05-LLD/01-Stratbox/02-Source-methods/155-LLD-SBX-A01-001490-Resident-ratios.md#lld-sbx-a01-001490r01) · [LLD-SBX-A01-001500#R02](../../../05-LLD/01-Stratbox/02-Source-methods/157-LLD-SBX-A01-001500-Monthly-population.md#lld-sbx-a01-001500r02) · [LLD-SBX-A01-001540#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r01) · [LLD-SBX-A01-001550#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/05-LLD-SBX-A01-001550-Close-evidence.md#lld-sbx-a01-001550r03) · [LLD-SBX-A01-001560#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r01) · [LLD-SBX-A01-001570#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/09-LLD-SBX-A01-001570-Cycle-coverage.md#lld-sbx-a01-001570r01) · [LLD-SBX-A01-001580#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/11-LLD-SBX-A01-001580-Cumulative-reduction.md#lld-sbx-a01-001580r02) · [LLD-SBX-A01-001590#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r02) · [LLD-SBX-A01-001600#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/15-LLD-SBX-A01-001600-Monthly-growth-revisions.md#lld-sbx-a01-001600r04) · [LLD-SBX-A01-001610#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r01) · [LLD-SBX-A01-001620#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/19-LLD-SBX-A01-001620-Window-differences.md#lld-sbx-a01-001620r01) · [LLD-SBX-A01-001630#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/21-LLD-SBX-A01-001630-Exact-comparison.md#lld-sbx-a01-001630r01) · [LLD-SBX-A01-001640#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r01) · [LLD-SBX-A01-001650#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650r03) · [LLD-SBX-A01-001660#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/27-LLD-SBX-A01-001660-Compound-precision.md#lld-sbx-a01-001660r01) · [LLD-SBX-A01-001670#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r03) · [LLD-SBX-A01-001680#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r02) · [LLD-SBX-A01-001700#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/35-LLD-SBX-A01-001700-Named-composition.md#lld-sbx-a01-001700r02) · [LLD-SBX-A01-001710#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/37-LLD-SBX-A01-001710-Panel-roster.md#lld-sbx-a01-001710r01) · [LLD-SBX-A01-001790#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/53-LLD-SBX-A01-001790-Part-and-whole.md#lld-sbx-a01-001790r01) · [LLD-SBX-A01-001800#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/55-LLD-SBX-A01-001800-Per-unit-change.md#lld-sbx-a01-001800r01) · [LLD-SBX-A01-001810#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r01) · [LLD-SBX-A01-001820#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820r01) · [LLD-SBX-A01-001830#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r01) · [LLD-SBX-A01-001840#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840r01) · [LLD-SBX-A01-001850#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r01) · [LLD-SBX-A01-001860#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/67-LLD-SBX-A01-001860-Residual-feasibility.md#lld-sbx-a01-001860r01) · [LLD-SBX-A01-001870#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/69-LLD-SBX-A01-001870-Growth-contributions.md#lld-sbx-a01-001870r01) · [LLD-SBX-A01-001880#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/71-LLD-SBX-A01-001880-Contribution-selection.md#lld-sbx-a01-001880r04) · [LLD-SBX-A01-001890#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/73-LLD-SBX-A01-001890-Price-basis.md#lld-sbx-a01-001890r01) · [LLD-SBX-A01-001900#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/75-LLD-SBX-A01-001900-Price-interaction.md#lld-sbx-a01-001900r03) · [LLD-SBX-A01-001910#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r01) · [LLD-SBX-A01-001920#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r01) · [LLD-SBX-A01-001930#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r01) · [LLD-SBX-A01-001940#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/83-LLD-SBX-A01-001940-Peer-rank.md#lld-sbx-a01-001940r01) · [LLD-SBX-A01-001950#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/85-LLD-SBX-A01-001950-Peer-reference.md#lld-sbx-a01-001950r01) · [LLD-SBX-A01-001970#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/89-LLD-SBX-A01-001970-Issue-substitutions.md#lld-sbx-a01-001970r01) · [LLD-SBX-A01-001980#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/91-LLD-SBX-A01-001980-Explanation-support.md#lld-sbx-a01-001980r01)

### Quarter evaluator

[Logical element ARC-SBX-A01-000030](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000030)

#### ARC-SBX-A01-000030#M01

**Calculate an increment.** `analysis/quarter.py`

Own the entire disposition of the supplied increment, including the reset, compatible closes, sign, limits and permitted diagnostic. Accept values only.

[Contract ARC-SBX-A01-000030#P01](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000030p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000010#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r02) · [LLD-SBX-A01-000030#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/01-LLD-SBX-A01-000030-Quarter-revision-attribution.md#lld-sbx-a01-000030r01) · [LLD-SBX-A01-001320#R02](../../../05-LLD/01-Stratbox/02-Source-methods/121-LLD-SBX-A01-001320-Fiscal-increments.md#lld-sbx-a01-001320r02) · [LLD-SBX-A01-001410#R03](../../../05-LLD/01-Stratbox/02-Source-methods/139-LLD-SBX-A01-001410-Index-arithmetic.md#lld-sbx-a01-001410r03) · [LLD-SBX-A01-001580#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/11-LLD-SBX-A01-001580-Cumulative-reduction.md#lld-sbx-a01-001580r04) · [LLD-SBX-A01-001630#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/21-LLD-SBX-A01-001630-Exact-comparison.md#lld-sbx-a01-001630r01) · [LLD-SBX-A01-001700#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/35-LLD-SBX-A01-001700-Named-composition.md#lld-sbx-a01-001700r02)

#### ARC-SBX-A01-000030#M02

**Explain a revision.** `analysis/quarter_revisions.py`

Compare two complete quarter answers against their earlier and later closes. Refuse an attribution that requires an absent bridge.

[Contract ARC-SBX-A01-000030#P02](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000030p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000030#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/01-LLD-SBX-A01-000030-Quarter-revision-attribution.md#lld-sbx-a01-000030r02) · [LLD-SBX-A01-000060#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02)

### Publisher and issue catalogue

[Logical element ARC-SBX-A01-000040](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040)

#### ARC-SBX-A01-000040#M01

**Identify.** `issues/identity.py`

Classify the occurrence against the issuer declaration and geographic coverage. Keep the delivery occurrence separate from a release.

[Contract ARC-SBX-A01-000040#P01](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000040#R01](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r01) · [LLD-SBX-A01-000070#R02](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r02) · [LLD-SBX-A01-000470#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/11-LLD-SBX-A01-000470-Quoting-a-release.md#lld-sbx-a01-000470r01) · [LLD-SBX-A01-000750#R03](../../../05-LLD/01-Stratbox/02-Source-methods/07-LLD-SBX-A01-000750-Retail-supply.md#lld-sbx-a01-000750r03) · [LLD-SBX-A01-001170#R02](../../../05-LLD/01-Stratbox/02-Source-methods/91-LLD-SBX-A01-001170-Register-issues.md#lld-sbx-a01-001170r02) · [LLD-SBX-A01-001260#R02](../../../05-LLD/01-Stratbox/02-Source-methods/109-LLD-SBX-A01-001260-Fiscal-selection.md#lld-sbx-a01-001260r02) · [LLD-SBX-A01-001370#R01](../../../05-LLD/01-Stratbox/02-Source-methods/131-LLD-SBX-A01-001370-Rosstat-issues.md#lld-sbx-a01-001370r01)

#### ARC-SBX-A01-000040#M02

**Select.** `issues/selection.py` and `issues/choices.py`

Resolve admissible editions at the participant cutoff with retained selection evidence. Preserve tied incompatible choices for inquiry.

The selection module resolves possible readings. The choices module binds the approved search rule, ordered favourite tuples or cited occurrence to the holder's own revision history. The holder decides permitted change and retention. Accept a save or retirement only under the effective right on the exact predecessor. Record revision and attributable decision as one conditional change. Recover the disposition by the original save identity before considering repetition. A current search can supply a newly qualified candidate. It cannot replace a historical pair, grant a new watch or decide that a lost save failed.

[Contract ARC-SBX-A01-000040#P02](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000040#R04](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04) · [LLD-SBX-A01-000050#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/03-LLD-SBX-A01-000050-Calculation-succession.md#lld-sbx-a01-000050r02) · [LLD-SBX-A01-000350#R02](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/15-LLD-SBX-A01-000350-Saved-economic-selections.md#lld-sbx-a01-000350r02) · [LLD-SBX-A01-000760#R01](../../../05-LLD/01-Stratbox/02-Source-methods/09-LLD-SBX-A01-000760-Retail-election.md#lld-sbx-a01-000760r01) · [LLD-SBX-A01-000820#R01](../../../05-LLD/01-Stratbox/02-Source-methods/21-LLD-SBX-A01-000820-Office-counts.md#lld-sbx-a01-000820r01) · [LLD-SBX-A01-000830#R01](../../../05-LLD/01-Stratbox/02-Source-methods/23-LLD-SBX-A01-000830-Office-comparison.md#lld-sbx-a01-000830r01) · [LLD-SBX-A01-000840#R01](../../../05-LLD/01-Stratbox/02-Source-methods/25-LLD-SBX-A01-000840-Office-density.md#lld-sbx-a01-000840r01) · [LLD-SBX-A01-000850#R01](../../../05-LLD/01-Stratbox/02-Source-methods/27-LLD-SBX-A01-000850-Credit-roles.md#lld-sbx-a01-000850r01) · [LLD-SBX-A01-000860#R03](../../../05-LLD/01-Stratbox/02-Source-methods/29-LLD-SBX-A01-000860-Portfolios-and-funding.md#lld-sbx-a01-000860r03) · [LLD-SBX-A01-000880#R01](../../../05-LLD/01-Stratbox/02-Source-methods/33-LLD-SBX-A01-000880-Monetary-observations.md#lld-sbx-a01-000880r01) · [LLD-SBX-A01-000890#R03](../../../05-LLD/01-Stratbox/02-Source-methods/35-LLD-SBX-A01-000890-Debt-ranges.md#lld-sbx-a01-000890r03) · [LLD-SBX-A01-000900#R01](../../../05-LLD/01-Stratbox/02-Source-methods/37-LLD-SBX-A01-000900-Overdue-share.md#lld-sbx-a01-000900r01) · [LLD-SBX-A01-000910#R01](../../../05-LLD/01-Stratbox/02-Source-methods/39-LLD-SBX-A01-000910-Currency-components.md#lld-sbx-a01-000910r01) · [LLD-SBX-A01-000920#R01](../../../05-LLD/01-Stratbox/02-Source-methods/41-LLD-SBX-A01-000920-Industry-components.md#lld-sbx-a01-000920r01) · [LLD-SBX-A01-000930#R01](../../../05-LLD/01-Stratbox/02-Source-methods/43-LLD-SBX-A01-000930-Industry-history.md#lld-sbx-a01-000930r01) · [LLD-SBX-A01-000940#R04](../../../05-LLD/01-Stratbox/02-Source-methods/45-LLD-SBX-A01-000940-Form-calendar.md#lld-sbx-a01-000940r04) · [LLD-SBX-A01-001040#R01](../../../05-LLD/01-Stratbox/02-Source-methods/65-LLD-SBX-A01-001040-Survey-positions.md#lld-sbx-a01-001040r01) · [LLD-SBX-A01-001050#R01](../../../05-LLD/01-Stratbox/02-Source-methods/67-LLD-SBX-A01-001050-Account-populations.md#lld-sbx-a01-001050r01) · [LLD-SBX-A01-001060#R02](../../../05-LLD/01-Stratbox/02-Source-methods/69-LLD-SBX-A01-001060-Escrow-releases.md#lld-sbx-a01-001060r02) · [LLD-SBX-A01-001070#R01](../../../05-LLD/01-Stratbox/02-Source-methods/71-LLD-SBX-A01-001070-Survey-history.md#lld-sbx-a01-001070r01) · [LLD-SBX-A01-001080#R02](../../../05-LLD/01-Stratbox/02-Source-methods/73-LLD-SBX-A01-001080-Survey-handover.md#lld-sbx-a01-001080r02) · [LLD-SBX-A01-001090#R01](../../../05-LLD/01-Stratbox/02-Source-methods/75-LLD-SBX-A01-001090-Credit-supports.md#lld-sbx-a01-001090r01) · [LLD-SBX-A01-001170#R01](../../../05-LLD/01-Stratbox/02-Source-methods/91-LLD-SBX-A01-001170-Register-issues.md#lld-sbx-a01-001170r01) · [LLD-SBX-A01-001180#R01](../../../05-LLD/01-Stratbox/02-Source-methods/93-LLD-SBX-A01-001180-Register-material.md#lld-sbx-a01-001180r01) · [LLD-SBX-A01-001190#R02](../../../05-LLD/01-Stratbox/02-Source-methods/95-LLD-SBX-A01-001190-Legal-kinds.md#lld-sbx-a01-001190r02) · [LLD-SBX-A01-001200#R01](../../../05-LLD/01-Stratbox/02-Source-methods/97-LLD-SBX-A01-001200-SME-controls.md#lld-sbx-a01-001200r01) · [LLD-SBX-A01-001260#R02](../../../05-LLD/01-Stratbox/02-Source-methods/109-LLD-SBX-A01-001260-Fiscal-selection.md#lld-sbx-a01-001260r02) · [LLD-SBX-A01-001270#R01](../../../05-LLD/01-Stratbox/02-Source-methods/111-LLD-SBX-A01-001270-Budget-roles.md#lld-sbx-a01-001270r01) · [LLD-SBX-A01-001280#R01](../../../05-LLD/01-Stratbox/02-Source-methods/113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r01) · [LLD-SBX-A01-001290#R01](../../../05-LLD/01-Stratbox/02-Source-methods/115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r01) · [LLD-SBX-A01-001370#R02](../../../05-LLD/01-Stratbox/02-Source-methods/131-LLD-SBX-A01-001370-Rosstat-issues.md#lld-sbx-a01-001370r02) · [LLD-SBX-A01-001380#R01](../../../05-LLD/01-Stratbox/02-Source-methods/133-LLD-SBX-A01-001380-KEP2-calendar.md#lld-sbx-a01-001380r01) · [LLD-SBX-A01-001390#R01](../../../05-LLD/01-Stratbox/02-Source-methods/135-LLD-SBX-A01-001390-Indicator-tokens.md#lld-sbx-a01-001390r01) · [LLD-SBX-A01-001400#R01](../../../05-LLD/01-Stratbox/02-Source-methods/137-LLD-SBX-A01-001400-Industrial-periods.md#lld-sbx-a01-001400r01) · [LLD-SBX-A01-001410#R01](../../../05-LLD/01-Stratbox/02-Source-methods/139-LLD-SBX-A01-001410-Index-arithmetic.md#lld-sbx-a01-001410r01) · [LLD-SBX-A01-001420#R01](../../../05-LLD/01-Stratbox/02-Source-methods/141-LLD-SBX-A01-001420-Indicator-delivery.md#lld-sbx-a01-001420r01) · [LLD-SBX-A01-001430#R02](../../../05-LLD/01-Stratbox/02-Source-methods/143-LLD-SBX-A01-001430-Population-selection.md#lld-sbx-a01-001430r02) · [LLD-SBX-A01-001440#R01](../../../05-LLD/01-Stratbox/02-Source-methods/145-LLD-SBX-A01-001440-Population-sources.md#lld-sbx-a01-001440r01) · [LLD-SBX-A01-001450#R04](../../../05-LLD/01-Stratbox/02-Source-methods/147-LLD-SBX-A01-001450-Municipal-paths.md#lld-sbx-a01-001450r04) · [LLD-SBX-A01-001460#R01](../../../05-LLD/01-Stratbox/02-Source-methods/149-LLD-SBX-A01-001460-Population-blocks.md#lld-sbx-a01-001460r01) · [LLD-SBX-A01-001470#R01](../../../05-LLD/01-Stratbox/02-Source-methods/151-LLD-SBX-A01-001470-Resident-components.md#lld-sbx-a01-001470r01) · [LLD-SBX-A01-001500#R02](../../../05-LLD/01-Stratbox/02-Source-methods/157-LLD-SBX-A01-001500-Monthly-population.md#lld-sbx-a01-001500r02) · [LLD-SBX-A01-001710#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/37-LLD-SBX-A01-001710-Panel-roster.md#lld-sbx-a01-001710r02) · [LLD-SBX-A01-001720#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/39-LLD-SBX-A01-001720-Panel-anchors.md#lld-sbx-a01-001720r01) · [LLD-SBX-A01-001780#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/51-LLD-SBX-A01-001780-Panel-reassessment.md#lld-sbx-a01-001780r01) · [LLD-SBX-A01-001940#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/83-LLD-SBX-A01-001940-Peer-rank.md#lld-sbx-a01-001940r01) · [LLD-SBX-A01-001950#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/85-LLD-SBX-A01-001950-Peer-reference.md#lld-sbx-a01-001950r01) · [LLD-SBX-A01-001960#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/87-LLD-SBX-A01-001960-Historical-run.md#lld-sbx-a01-001960r01) · [LLD-SBX-A01-001970#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/89-LLD-SBX-A01-001970-Issue-substitutions.md#lld-sbx-a01-001970r01) · [LLD-SBX-A01-001980#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/91-LLD-SBX-A01-001980-Explanation-support.md#lld-sbx-a01-001980r01)

#### ARC-SBX-A01-000040#M03

**Observe.** `issues/observations.py` and `issues/feed.py`

Interpret a dated visit and the prior observed state. Report unobserved intervals and identify distinct notice intentions without sending them.

The observations module establishes which change the evidence supports. The feed module orders live acceptance and effective registrations within the feed and comparison scope. It commits the decision, position and any event indivisibly against the current predecessor, authority and observation identity. An earlier event cannot disappear on later registration or delivery failure. Status and preview stay read-only. Inquire by observation identity across a lost acknowledgement. Preserve unresolved ordering and missing intervals without advancing the accepted value. A separate application can order follow-up for the covered subscribers. Acceptance never waits for delivery.

[Contract ARC-SBX-A01-000040#P03](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000080#R03](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/05-LLD-SBX-A01-000080-Observation-windows.md#lld-sbx-a01-000080r03) · [LLD-SBX-A01-000090#R01](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/07-LLD-SBX-A01-000090-Publication-notices.md#lld-sbx-a01-000090r01) · [LLD-SBX-A01-001170#R04](../../../05-LLD/01-Stratbox/02-Source-methods/91-LLD-SBX-A01-001170-Register-issues.md#lld-sbx-a01-001170r04) · [LLD-SBX-A01-001260#R03](../../../05-LLD/01-Stratbox/02-Source-methods/109-LLD-SBX-A01-001260-Fiscal-selection.md#lld-sbx-a01-001260r03) · [LLD-SBX-A01-001370#R04](../../../05-LLD/01-Stratbox/02-Source-methods/131-LLD-SBX-A01-001370-Rosstat-issues.md#lld-sbx-a01-001370r04)

#### ARC-SBX-A01-000040#M04

**Trace impact.** `issues/impact.py`

Walk declared uses from the changed occurrence through selections and quotations. Mark breaks where the consumer history cannot be recovered.

[Contract ARC-SBX-A01-000040#P04](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p04)

**Detailed decisions (derived).** [LLD-SBX-A01-000050#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/03-LLD-SBX-A01-000050-Calculation-succession.md#lld-sbx-a01-000050r04) · [LLD-SBX-A01-000060#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) · [LLD-SBX-A01-000350#R04](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/15-LLD-SBX-A01-000350-Saved-economic-selections.md#lld-sbx-a01-000350r04) · [LLD-SBX-A01-000490#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/15-LLD-SBX-A01-000490-Reader-corrections.md#lld-sbx-a01-000490r02) · [LLD-SBX-A01-001120#R04](../../../05-LLD/01-Stratbox/02-Source-methods/81-LLD-SBX-A01-001120-Credit-proofs.md#lld-sbx-a01-001120r04) · [LLD-SBX-A01-001180#R03](../../../05-LLD/01-Stratbox/02-Source-methods/93-LLD-SBX-A01-001180-Register-material.md#lld-sbx-a01-001180r03) · [LLD-SBX-A01-001220#R04](../../../05-LLD/01-Stratbox/02-Source-methods/101-LLD-SBX-A01-001220-SME-calculations.md#lld-sbx-a01-001220r04) · [LLD-SBX-A01-001310#R04](../../../05-LLD/01-Stratbox/02-Source-methods/119-LLD-SBX-A01-001310-Fiscal-pairs.md#lld-sbx-a01-001310r04) · [LLD-SBX-A01-001320#R04](../../../05-LLD/01-Stratbox/02-Source-methods/121-LLD-SBX-A01-001320-Fiscal-increments.md#lld-sbx-a01-001320r04) · [LLD-SBX-A01-001530#R02](../../../05-LLD/01-Stratbox/02-Source-methods/163-LLD-SBX-A01-001530-Population-revisions.md#lld-sbx-a01-001530r02) · [LLD-SBX-A01-001600#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/15-LLD-SBX-A01-001600-Monthly-growth-revisions.md#lld-sbx-a01-001600r01) · [LLD-SBX-A01-001620#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/19-LLD-SBX-A01-001620-Window-differences.md#lld-sbx-a01-001620r04) · [LLD-SBX-A01-001780#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/51-LLD-SBX-A01-001780-Panel-reassessment.md#lld-sbx-a01-001780r03) · [LLD-SBX-A01-001850#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r04) · [LLD-SBX-A01-001860#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/67-LLD-SBX-A01-001860-Residual-feasibility.md#lld-sbx-a01-001860r04) · [LLD-SBX-A01-001900#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/75-LLD-SBX-A01-001900-Price-interaction.md#lld-sbx-a01-001900r04) · [LLD-SBX-A01-001930#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r04) · [LLD-SBX-A01-001960#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/87-LLD-SBX-A01-001960-Historical-run.md#lld-sbx-a01-001960r04) · [LLD-SBX-A01-001980#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/91-LLD-SBX-A01-001980-Explanation-support.md#lld-sbx-a01-001980r04)

### Supplied report reader

[Logical element ARC-SBX-A01-000050](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050)

#### ARC-SBX-A01-000050#M01

**Recognize supply.** `domains/russia/frank_rg/issues.py` + `domains/russia/frank_rg/workbooks.py`

The issue reader distinguishes encounters, competing reports and supported revisions. The workbook interpreter binds each permitted reading to actual sheets, headings, periods, controls and source coordinates. Return the original identity even when numerical acceptance fails.

[Contract ARC-SBX-A01-000050#P01](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000750#R02](../../../05-LLD/01-Stratbox/02-Source-methods/07-LLD-SBX-A01-000750-Retail-supply.md#lld-sbx-a01-000750r02) · [LLD-SBX-A01-000760#R02](../../../05-LLD/01-Stratbox/02-Source-methods/09-LLD-SBX-A01-000760-Retail-election.md#lld-sbx-a01-000760r02) · [LLD-SBX-A01-000770#R02](../../../05-LLD/01-Stratbox/02-Source-methods/11-LLD-SBX-A01-000770-Retail-interpretation.md#lld-sbx-a01-000770r02) · [LLD-SBX-A01-000780#R02](../../../05-LLD/01-Stratbox/02-Source-methods/13-LLD-SBX-A01-000780-Retail-positions.md#lld-sbx-a01-000780r02) · [LLD-SBX-A01-000790#R02](../../../05-LLD/01-Stratbox/02-Source-methods/15-LLD-SBX-A01-000790-Retail-comparison.md#lld-sbx-a01-000790r02) · [LLD-SBX-A01-000800#R01](../../../05-LLD/01-Stratbox/02-Source-methods/17-LLD-SBX-A01-000800-Retail-archive.md#lld-sbx-a01-000800r01) · [LLD-SBX-A01-000810#R01](../../../05-LLD/01-Stratbox/02-Source-methods/19-LLD-SBX-A01-000810-Retail-custody.md#lld-sbx-a01-000810r01)

#### ARC-SBX-A01-000050#M02

**Read the comparison.** `domains/russia/frank_rg/balances.py` + `domains/russia/frank_rg/flows.py`

The balance reader owns the dated population and its missing sides for both banks and territories. The flow reader owns interval coverage, cumulative inclusion and refinancing membership. Both preserve source scale and eligibility. Supply qualified operands to the common numerical contracts through the selected operation. Never import an application or a rendering provider here.

[Contract ARC-SBX-A01-000050#P02](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000780#R03](../../../05-LLD/01-Stratbox/02-Source-methods/13-LLD-SBX-A01-000780-Retail-positions.md#lld-sbx-a01-000780r03) · [LLD-SBX-A01-000790#R04](../../../05-LLD/01-Stratbox/02-Source-methods/15-LLD-SBX-A01-000790-Retail-comparison.md#lld-sbx-a01-000790r04)

#### ARC-SBX-A01-000050#M03

**Specify a delivery.** `domains/russia/frank_rg/archive.py` + `domains/russia/frank_rg/custody.py`

The archive owner specifies ordered original occurrences, member mapping, delivery evidence and gaps. The custody owner qualifies each proposed local change and its required recovery set, including threatened destinations. Preserve dependencies on prior delivery. Neither module mutates a supplied collection. Pass the approved conditions by value to the effect boundary and reconcile its answers by occurrence.

[Contract ARC-SBX-A01-000050#P03](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000800#R02](../../../05-LLD/01-Stratbox/02-Source-methods/17-LLD-SBX-A01-000800-Retail-archive.md#lld-sbx-a01-000800r02) · [LLD-SBX-A01-000810#R02](../../../05-LLD/01-Stratbox/02-Source-methods/19-LLD-SBX-A01-000810-Retail-custody.md#lld-sbx-a01-000810r02)

### Banking statistics interpreter

[Logical element ARC-SBX-A01-000060](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060)

#### ARC-SBX-A01-000060#M01

**Network and credit.** `domains/russia/cbr/offices.py` and `domains/russia/cbr/credit.py`

Resolve office counts against dated institutions and places. In credit and funding separate stocks, monthly flows, rates, currencies and population before aggregation.

[Contract ARC-SBX-A01-000060#P01](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000020#R02](../../../05-LLD/01-Stratbox/02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r02) · [LLD-SBX-A01-000370#R02](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/17-LLD-SBX-A01-000370-Methodology-meaning.md#lld-sbx-a01-000370r02) · [LLD-SBX-A01-000390#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/01-LLD-SBX-A01-000390-Treatment-evidence.md#lld-sbx-a01-000390r02) · [LLD-SBX-A01-000570#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/31-LLD-SBX-A01-000570-Regional-directory.md#lld-sbx-a01-000570r02) · [LLD-SBX-A01-000590#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/35-LLD-SBX-A01-000590-Country-correspondence.md#lld-sbx-a01-000590r03) · [LLD-SBX-A01-000820#R02](../../../05-LLD/01-Stratbox/02-Source-methods/21-LLD-SBX-A01-000820-Office-counts.md#lld-sbx-a01-000820r02) · [LLD-SBX-A01-000830#R02](../../../05-LLD/01-Stratbox/02-Source-methods/23-LLD-SBX-A01-000830-Office-comparison.md#lld-sbx-a01-000830r02) · [LLD-SBX-A01-000840#R03](../../../05-LLD/01-Stratbox/02-Source-methods/25-LLD-SBX-A01-000840-Office-density.md#lld-sbx-a01-000840r03) · [LLD-SBX-A01-000850#R01](../../../05-LLD/01-Stratbox/02-Source-methods/27-LLD-SBX-A01-000850-Credit-roles.md#lld-sbx-a01-000850r01) · [LLD-SBX-A01-000860#R02](../../../05-LLD/01-Stratbox/02-Source-methods/29-LLD-SBX-A01-000860-Portfolios-and-funding.md#lld-sbx-a01-000860r02) · [LLD-SBX-A01-000870#R01](../../../05-LLD/01-Stratbox/02-Source-methods/31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r01) · [LLD-SBX-A01-000900#R02](../../../05-LLD/01-Stratbox/02-Source-methods/37-LLD-SBX-A01-000900-Overdue-share.md#lld-sbx-a01-000900r02) · [LLD-SBX-A01-000910#R03](../../../05-LLD/01-Stratbox/02-Source-methods/39-LLD-SBX-A01-000910-Currency-components.md#lld-sbx-a01-000910r03) · [LLD-SBX-A01-000920#R03](../../../05-LLD/01-Stratbox/02-Source-methods/41-LLD-SBX-A01-000920-Industry-components.md#lld-sbx-a01-000920r03) · [LLD-SBX-A01-000930#R03](../../../05-LLD/01-Stratbox/02-Source-methods/43-LLD-SBX-A01-000930-Industry-history.md#lld-sbx-a01-000930r03) · [LLD-SBX-A01-001790#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/53-LLD-SBX-A01-001790-Part-and-whole.md#lld-sbx-a01-001790r01) · [LLD-SBX-A01-001920#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r01) · [LLD-SBX-A01-001930#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r01)

#### ARC-SBX-A01-000060#M02

**Reporting forms.** `domains/russia/cbr/reporting.py`

Select the effective form model and entity scope. Derive account windows, signs and expected positions independently of workbook output.

[Contract ARC-SBX-A01-000060#P02](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000940#R02](../../../05-LLD/01-Stratbox/02-Source-methods/45-LLD-SBX-A01-000940-Form-calendar.md#lld-sbx-a01-000940r02) · [LLD-SBX-A01-000950#R01](../../../05-LLD/01-Stratbox/02-Source-methods/47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r01) · [LLD-SBX-A01-000960#R01](../../../05-LLD/01-Stratbox/02-Source-methods/49-LLD-SBX-A01-000960-Form-conversion.md#lld-sbx-a01-000960r01) · [LLD-SBX-A01-000970#R01](../../../05-LLD/01-Stratbox/02-Source-methods/51-LLD-SBX-A01-000970-Form-replay.md#lld-sbx-a01-000970r01) · [LLD-SBX-A01-000980#R03](../../../05-LLD/01-Stratbox/02-Source-methods/53-LLD-SBX-A01-000980-Account-windows.md#lld-sbx-a01-000980r03) · [LLD-SBX-A01-000990#R04](../../../05-LLD/01-Stratbox/02-Source-methods/55-LLD-SBX-A01-000990-Statement-expressions.md#lld-sbx-a01-000990r04) · [LLD-SBX-A01-001000#R03](../../../05-LLD/01-Stratbox/02-Source-methods/57-LLD-SBX-A01-001000-Reported-indicators.md#lld-sbx-a01-001000r03) · [LLD-SBX-A01-001010#R03](../../../05-LLD/01-Stratbox/02-Source-methods/59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010r03) · [LLD-SBX-A01-001020#R04](../../../05-LLD/01-Stratbox/02-Source-methods/61-LLD-SBX-A01-001020-Form-workbooks.md#lld-sbx-a01-001020r04) · [LLD-SBX-A01-001030#R01](../../../05-LLD/01-Stratbox/02-Source-methods/63-LLD-SBX-A01-001030-Form-handover.md#lld-sbx-a01-001030r01)

#### ARC-SBX-A01-000060#M03

**Project finance.** `domains/russia/cbr/escrow.py`

Bind the survey vintage, population and history bridge. Exclude a definition break from an unqualified change.

[Contract ARC-SBX-A01-000060#P03](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000560#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r02) · [LLD-SBX-A01-000570#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/31-LLD-SBX-A01-000570-Regional-directory.md#lld-sbx-a01-000570r03) · [LLD-SBX-A01-000580#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/33-LLD-SBX-A01-000580-Regional-obligations.md#lld-sbx-a01-000580r02) · [LLD-SBX-A01-000590#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/35-LLD-SBX-A01-000590-Country-correspondence.md#lld-sbx-a01-000590r03) · [LLD-SBX-A01-001040#R02](../../../05-LLD/01-Stratbox/02-Source-methods/65-LLD-SBX-A01-001040-Survey-positions.md#lld-sbx-a01-001040r02) · [LLD-SBX-A01-001050#R04](../../../05-LLD/01-Stratbox/02-Source-methods/67-LLD-SBX-A01-001050-Account-populations.md#lld-sbx-a01-001050r04) · [LLD-SBX-A01-001060#R01](../../../05-LLD/01-Stratbox/02-Source-methods/69-LLD-SBX-A01-001060-Escrow-releases.md#lld-sbx-a01-001060r01) · [LLD-SBX-A01-001070#R04](../../../05-LLD/01-Stratbox/02-Source-methods/71-LLD-SBX-A01-001070-Survey-history.md#lld-sbx-a01-001070r04) · [LLD-SBX-A01-001080#R01](../../../05-LLD/01-Stratbox/02-Source-methods/73-LLD-SBX-A01-001080-Survey-handover.md#lld-sbx-a01-001080r01)

#### ARC-SBX-A01-000060#M04

**Regional credit.** `domains/russia/cbr/regional.py`

Apply the applicable sector crosswalk and common comparison budget. Preserve observed totals and the residual of each eligible reconstruction.

[Contract ARC-SBX-A01-000060#P04](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p04)

**Detailed decisions (derived).** [LLD-SBX-A01-001090#R04](../../../05-LLD/01-Stratbox/02-Source-methods/75-LLD-SBX-A01-001090-Credit-supports.md#lld-sbx-a01-001090r04) · [LLD-SBX-A01-001100#R02](../../../05-LLD/01-Stratbox/02-Source-methods/77-LLD-SBX-A01-001100-Credit-inquiry.md#lld-sbx-a01-001100r02) · [LLD-SBX-A01-001110#R04](../../../05-LLD/01-Stratbox/02-Source-methods/79-LLD-SBX-A01-001110-Stock-feasibility.md#lld-sbx-a01-001110r04) · [LLD-SBX-A01-001120#R01](../../../05-LLD/01-Stratbox/02-Source-methods/81-LLD-SBX-A01-001120-Credit-proofs.md#lld-sbx-a01-001120r01) · [LLD-SBX-A01-001130#R02](../../../05-LLD/01-Stratbox/02-Source-methods/83-LLD-SBX-A01-001130-Industry-allocations.md#lld-sbx-a01-001130r02) · [LLD-SBX-A01-001140#R02](../../../05-LLD/01-Stratbox/02-Source-methods/85-LLD-SBX-A01-001140-Credit-objectives.md#lld-sbx-a01-001140r02) · [LLD-SBX-A01-001150#R03](../../../05-LLD/01-Stratbox/02-Source-methods/87-LLD-SBX-A01-001150-Credit-preference.md#lld-sbx-a01-001150r03) · [LLD-SBX-A01-001160#R01](../../../05-LLD/01-Stratbox/02-Source-methods/89-LLD-SBX-A01-001160-Credit-edition.md#lld-sbx-a01-001160r01)

#### ARC-SBX-A01-000060#M05

**Rolling monetary and debt series.** `domains/russia/cbr/series.py`


Interpret the thirteen rolling series declared for this issuer. Resolve the growth base, adjustment, sign, exchange convention, valuation and maturity at the native position. Keep overlapping debt ranges with their alternatives and any scoped decision. Receive the selected material, edition and explicit choice through value contracts. Return the verified extent even after a partial reading. Let the common issue owner decide historical eligibility. Keep this module independent of the lending directory, client state, any specific file reader and integrated storage.


[Contract ARC-SBX-A01-000060#P05](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p05)

**Detailed decisions (derived).** [LLD-SBX-A01-000880#R01](../../../05-LLD/01-Stratbox/02-Source-methods/33-LLD-SBX-A01-000880-Monetary-observations.md#lld-sbx-a01-000880r01) · [LLD-SBX-A01-000890#R02](../../../05-LLD/01-Stratbox/02-Source-methods/35-LLD-SBX-A01-000890-Debt-ranges.md#lld-sbx-a01-000890r02) · [LLD-SBX-A01-001910#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r01)

### Enterprise register interpreter

[Logical element ARC-SBX-A01-000070](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000070)

#### ARC-SBX-A01-000070#M01

**Read a register.** `domains/russia/fns/register.py`

Fix the actual legal-entity or small-business snapshot. Validate the population counted against its reported breakdown.

[Contract ARC-SBX-A01-000070#P01](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000070p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000570#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/31-LLD-SBX-A01-000570-Regional-directory.md#lld-sbx-a01-000570r03) · [LLD-SBX-A01-001170#R01](../../../05-LLD/01-Stratbox/02-Source-methods/91-LLD-SBX-A01-001170-Register-issues.md#lld-sbx-a01-001170r01) · [LLD-SBX-A01-001180#R02](../../../05-LLD/01-Stratbox/02-Source-methods/93-LLD-SBX-A01-001180-Register-material.md#lld-sbx-a01-001180r02) · [LLD-SBX-A01-001190#R02](../../../05-LLD/01-Stratbox/02-Source-methods/95-LLD-SBX-A01-001190-Legal-kinds.md#lld-sbx-a01-001190r02) · [LLD-SBX-A01-001200#R02](../../../05-LLD/01-Stratbox/02-Source-methods/97-LLD-SBX-A01-001200-SME-controls.md#lld-sbx-a01-001200r02) · [LLD-SBX-A01-001210#R02](../../../05-LLD/01-Stratbox/02-Source-methods/99-LLD-SBX-A01-001210-Register-profiles.md#lld-sbx-a01-001210r02) · [LLD-SBX-A01-001220#R02](../../../05-LLD/01-Stratbox/02-Source-methods/101-LLD-SBX-A01-001220-SME-calculations.md#lld-sbx-a01-001220r02)

#### ARC-SBX-A01-000070#M02

**Compare and return.** `domains/russia/fns/comparison.py`

Qualify a source date mapped to a reporting period and the historical population. Return an explicit missing denominator.

[Contract ARC-SBX-A01-000070#P02](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000070p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000560#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r01) · [LLD-SBX-A01-000590#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/35-LLD-SBX-A01-000590-Country-correspondence.md#lld-sbx-a01-000590r03) · [LLD-SBX-A01-001210#R01](../../../05-LLD/01-Stratbox/02-Source-methods/99-LLD-SBX-A01-001210-Register-profiles.md#lld-sbx-a01-001210r01) · [LLD-SBX-A01-001220#R03](../../../05-LLD/01-Stratbox/02-Source-methods/101-LLD-SBX-A01-001220-SME-calculations.md#lld-sbx-a01-001220r03) · [LLD-SBX-A01-001230#R03](../../../05-LLD/01-Stratbox/02-Source-methods/103-LLD-SBX-A01-001230-Register-arithmetic.md#lld-sbx-a01-001230r03) · [LLD-SBX-A01-001240#R02](../../../05-LLD/01-Stratbox/02-Source-methods/105-LLD-SBX-A01-001240-Register-disclosure.md#lld-sbx-a01-001240r02) · [LLD-SBX-A01-001250#R01](../../../05-LLD/01-Stratbox/02-Source-methods/107-LLD-SBX-A01-001250-Register-comparison.md#lld-sbx-a01-001250r01)

### Fiscal statement interpreter

[Logical element ARC-SBX-A01-000080](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080)

#### ARC-SBX-A01-000080#M01

**Qualify a statement.** `domains/russia/minfin/statements.py`

Read the line, cash basis, scope, deposit and valuation with its own currency date. Separate conversion from new spending.

[Contract ARC-SBX-A01-000080#P01](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01)

**Detailed decisions (derived).** [LLD-SBX-A01-001260#R01](../../../05-LLD/01-Stratbox/02-Source-methods/109-LLD-SBX-A01-001260-Fiscal-selection.md#lld-sbx-a01-001260r01) · [LLD-SBX-A01-001270#R02](../../../05-LLD/01-Stratbox/02-Source-methods/111-LLD-SBX-A01-001270-Budget-roles.md#lld-sbx-a01-001270r02) · [LLD-SBX-A01-001280#R01](../../../05-LLD/01-Stratbox/02-Source-methods/113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r01) · [LLD-SBX-A01-001290#R02](../../../05-LLD/01-Stratbox/02-Source-methods/115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r02) · [LLD-SBX-A01-001300#R01](../../../05-LLD/01-Stratbox/02-Source-methods/117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r01) · [LLD-SBX-A01-001310#R01](../../../05-LLD/01-Stratbox/02-Source-methods/119-LLD-SBX-A01-001310-Fiscal-pairs.md#lld-sbx-a01-001310r01) · [LLD-SBX-A01-001320#R01](../../../05-LLD/01-Stratbox/02-Source-methods/121-LLD-SBX-A01-001320-Fiscal-increments.md#lld-sbx-a01-001320r01) · [LLD-SBX-A01-001330#R02](../../../05-LLD/01-Stratbox/02-Source-methods/123-LLD-SBX-A01-001330-Fiscal-ratios.md#lld-sbx-a01-001330r02) · [LLD-SBX-A01-001340#R01](../../../05-LLD/01-Stratbox/02-Source-methods/125-LLD-SBX-A01-001340-Fund-residual.md#lld-sbx-a01-001340r01)

#### ARC-SBX-A01-000080#M02

**Reconcile an interval.** `domains/russia/minfin/intervals.py`

Check resets, eligible closes and components. Preserve unexplained movement when reconciling stocks to flows.

[Contract ARC-SBX-A01-000080#P02](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000560#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r03) · [LLD-SBX-A01-001300#R02](../../../05-LLD/01-Stratbox/02-Source-methods/117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r02) · [LLD-SBX-A01-001310#R02](../../../05-LLD/01-Stratbox/02-Source-methods/119-LLD-SBX-A01-001310-Fiscal-pairs.md#lld-sbx-a01-001310r02) · [LLD-SBX-A01-001320#R02](../../../05-LLD/01-Stratbox/02-Source-methods/121-LLD-SBX-A01-001320-Fiscal-increments.md#lld-sbx-a01-001320r02) · [LLD-SBX-A01-001330#R03](../../../05-LLD/01-Stratbox/02-Source-methods/123-LLD-SBX-A01-001330-Fiscal-ratios.md#lld-sbx-a01-001330r03) · [LLD-SBX-A01-001340#R03](../../../05-LLD/01-Stratbox/02-Source-methods/125-LLD-SBX-A01-001340-Fund-residual.md#lld-sbx-a01-001340r03) · [LLD-SBX-A01-001350#R03](../../../05-LLD/01-Stratbox/02-Source-methods/127-LLD-SBX-A01-001350-Fiscal-records.md#lld-sbx-a01-001350r03) · [LLD-SBX-A01-001360#R02](../../../05-LLD/01-Stratbox/02-Source-methods/129-LLD-SBX-A01-001360-Fiscal-delivery.md#lld-sbx-a01-001360r02)

#### ARC-SBX-A01-000080#M03

**Supply a fiscal view.** `domains/russia/minfin/overview.py`

Provide independent national positions and basis-specific captions. Reject a cumulative label on a period movement.

[Contract ARC-SBX-A01-000080#P03](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000600#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/37-LLD-SBX-A01-000600-National-directory.md#lld-sbx-a01-000600r01) · [LLD-SBX-A01-000610#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/39-LLD-SBX-A01-000610-Workbook-navigation.md#lld-sbx-a01-000610r02) · [LLD-SBX-A01-001350#R02](../../../05-LLD/01-Stratbox/02-Source-methods/127-LLD-SBX-A01-001350-Fiscal-records.md#lld-sbx-a01-001350r02) · [LLD-SBX-A01-001360#R03](../../../05-LLD/01-Stratbox/02-Source-methods/129-LLD-SBX-A01-001360-Fiscal-delivery.md#lld-sbx-a01-001360r03)

### Economic and population interpreter

[Logical element ARC-SBX-A01-000090](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000090)

#### ARC-SBX-A01-000090#M01

**Read economic indicators.** `domains/russia/rosstat/economy.py`

Qualify each economic series, index base, publication cell and reference period. Distinguish same-date observations across editions.

[Contract ARC-SBX-A01-000090#P01](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000090p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000570#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/31-LLD-SBX-A01-000570-Regional-directory.md#lld-sbx-a01-000570r03) · [LLD-SBX-A01-000590#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/35-LLD-SBX-A01-000590-Country-correspondence.md#lld-sbx-a01-000590r03) · [LLD-SBX-A01-000600#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/37-LLD-SBX-A01-000600-National-directory.md#lld-sbx-a01-000600r01) · [LLD-SBX-A01-001370#R03](../../../05-LLD/01-Stratbox/02-Source-methods/131-LLD-SBX-A01-001370-Rosstat-issues.md#lld-sbx-a01-001370r03) · [LLD-SBX-A01-001380#R04](../../../05-LLD/01-Stratbox/02-Source-methods/133-LLD-SBX-A01-001380-KEP2-calendar.md#lld-sbx-a01-001380r04) · [LLD-SBX-A01-001390#R02](../../../05-LLD/01-Stratbox/02-Source-methods/135-LLD-SBX-A01-001390-Indicator-tokens.md#lld-sbx-a01-001390r02) · [LLD-SBX-A01-001400#R03](../../../05-LLD/01-Stratbox/02-Source-methods/137-LLD-SBX-A01-001400-Industrial-periods.md#lld-sbx-a01-001400r03) · [LLD-SBX-A01-001410#R03](../../../05-LLD/01-Stratbox/02-Source-methods/139-LLD-SBX-A01-001410-Index-arithmetic.md#lld-sbx-a01-001410r03) · [LLD-SBX-A01-001420#R03](../../../05-LLD/01-Stratbox/02-Source-methods/141-LLD-SBX-A01-001420-Indicator-delivery.md#lld-sbx-a01-001420r03) · [LLD-SBX-A01-001680#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r01) · [LLD-SBX-A01-001900#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/75-LLD-SBX-A01-001900-Price-interaction.md#lld-sbx-a01-001900r02)

#### ARC-SBX-A01-000090#M02

**Resolve population.** `domains/russia/rosstat/population.py`

Resolve the effective locality map and actual denominator available at the cutoff. Keep reconstruction inputs and estimates distinct from counts.

[Contract ARC-SBX-A01-000090#P02](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000090p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000560#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r01) · [LLD-SBX-A01-000570#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/31-LLD-SBX-A01-000570-Regional-directory.md#lld-sbx-a01-000570r03) · [LLD-SBX-A01-000590#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/35-LLD-SBX-A01-000590-Country-correspondence.md#lld-sbx-a01-000590r03) · [LLD-SBX-A01-000840#R01](../../../05-LLD/01-Stratbox/02-Source-methods/25-LLD-SBX-A01-000840-Office-density.md#lld-sbx-a01-000840r01) · [LLD-SBX-A01-001370#R02](../../../05-LLD/01-Stratbox/02-Source-methods/131-LLD-SBX-A01-001370-Rosstat-issues.md#lld-sbx-a01-001370r02) · [LLD-SBX-A01-001430#R03](../../../05-LLD/01-Stratbox/02-Source-methods/143-LLD-SBX-A01-001430-Population-selection.md#lld-sbx-a01-001430r03) · [LLD-SBX-A01-001440#R03](../../../05-LLD/01-Stratbox/02-Source-methods/145-LLD-SBX-A01-001440-Population-sources.md#lld-sbx-a01-001440r03) · [LLD-SBX-A01-001450#R01](../../../05-LLD/01-Stratbox/02-Source-methods/147-LLD-SBX-A01-001450-Municipal-paths.md#lld-sbx-a01-001450r01) · [LLD-SBX-A01-001460#R02](../../../05-LLD/01-Stratbox/02-Source-methods/149-LLD-SBX-A01-001460-Population-blocks.md#lld-sbx-a01-001460r02) · [LLD-SBX-A01-001470#R02](../../../05-LLD/01-Stratbox/02-Source-methods/151-LLD-SBX-A01-001470-Resident-components.md#lld-sbx-a01-001470r02) · [LLD-SBX-A01-001480#R03](../../../05-LLD/01-Stratbox/02-Source-methods/153-LLD-SBX-A01-001480-Population-controls.md#lld-sbx-a01-001480r03) · [LLD-SBX-A01-001490#R03](../../../05-LLD/01-Stratbox/02-Source-methods/155-LLD-SBX-A01-001490-Resident-ratios.md#lld-sbx-a01-001490r03) · [LLD-SBX-A01-001500#R03](../../../05-LLD/01-Stratbox/02-Source-methods/157-LLD-SBX-A01-001500-Monthly-population.md#lld-sbx-a01-001500r03) · [LLD-SBX-A01-001520#R03](../../../05-LLD/01-Stratbox/02-Source-methods/161-LLD-SBX-A01-001520-January-placement.md#lld-sbx-a01-001520r03) · [LLD-SBX-A01-001800#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/55-LLD-SBX-A01-001800-Per-unit-change.md#lld-sbx-a01-001800r01)

#### ARC-SBX-A01-000090#M03

**Carry a replacement.** `domains/russia/rosstat/replacement.py`

Construct the compact table and identify changed positions. Return affected dependent periods without rewriting their earlier selections.

[Contract ARC-SBX-A01-000090#P03](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000090p03)

**Detailed decisions (derived).** [LLD-SBX-A01-001510#R02](../../../05-LLD/01-Stratbox/02-Source-methods/159-LLD-SBX-A01-001510-Population-exchange.md#lld-sbx-a01-001510r02) · [LLD-SBX-A01-001520#R03](../../../05-LLD/01-Stratbox/02-Source-methods/161-LLD-SBX-A01-001520-January-placement.md#lld-sbx-a01-001520r03) · [LLD-SBX-A01-001530#R01](../../../05-LLD/01-Stratbox/02-Source-methods/163-LLD-SBX-A01-001530-Population-revisions.md#lld-sbx-a01-001530r01)

## 3. Isolation, recovery and change

At project `tests/contracts/test_position_examples.py` compare a direct quarter with a report-derived selection under the same evidence. Change only the bank correspondence or historical classification and require a scoped difference. `tests/domains/test_source_inventory.py` checks all nine issuer declarations, six form models, the complete sector and reference sets, and a missing companion. `tests/domains/test_issue_history.py` changes availability while keeping bytes fixed. Preserve the former cutoff result and challenge all derived notices.

At `tests/issues/test_history_loss.py` interrupt before and after the indivisible feed transition. Require either the former value and event sequence or the new pair with its registration boundary. In `tests/issues/test_choice_race.py` present two replacements of a two-pair favourite on the same revision. Lose the winner's reply. Require one accepted successor, the same answer on inquiry and no extra cross-pairs after catalogue growth. Repeat without Engine, desktop or Universe. Compare a separate external handoff with an unresolved reply. Neither a current search nor a locally visible file can settle it.

At `tests/domains/russia/cbr/test_series.py` hold the amount and period fixed, then vary the maturity, parent and selected range one at a time. Compare an explicit narrow quotation with a complete historical inquiry. Repeat on the same permitted positions in a direct call and a mediated call. Require identical scope and uncertainty. Deny a wider answer when the original control cells are unavailable.


The current tree separates bank, industry, geography, form and crosswalk resources and declares distinct package-data rules. Keep the identity distinctions. Reorganizing a reference is admissible only with a membership comparison and historical correspondence. A path-only translation cannot establish continuity. Release owners may vary internal indexing within this test. New issuers require an explicit declaration, supported material route and an owner for any new interpretation.
