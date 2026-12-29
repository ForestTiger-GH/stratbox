# FNS discovery and selective extraction

The [data pipeline](fns-data-pipeline.md) has two independent source targets.
Use `fns.1yur` for Form 1-YUR and `fns.sme` for the register. Both return
source observations with a published date, field and evidence locator.
Standardisation, calculations and writing records are separate requests.

## Choose a starting point

| Starting evidence | Call | Output to inspect |
| --- | --- | --- |
| Publisher query | `operation.source.check` with `query` | `listing`, `selection`, `report`, `assessment` |
| Saved HTML | `command.publication.scan` with `index`, optional `query` | `listing.entries`, `listing.next_pages`, `coverage` |
| Saved listing | `command.issue.select` with `listing`, `query` | `selection`, `report` |
| Exact publisher attachment | `operation.source.check` with a `PublicationAsset` as `locator`, optional `baseline` | `material`, `acquisition_evidence`, `assessment` |
| Selected collection | `operation.series.acquire` with `selection` | `materials`, `outcomes` |
| Supplied current and previous bodies | `command.source.assess` with `evidence`, `baseline`, optional `query` | `assessment.status`, `assessment.basis` |
| Body, physical evidence or a selected table | `operation.series.extract_any` with one of `material`, `physical` or `tables`, plus `issue` | `dataset`, `assessment` |
| Already decoded JSON or workbook | `command.table.extract`, then `command.table.interpret`, then `command.observations.validate` | `tables`, then `dataset` and `assessment` |
| Validated native records | `command.observations.standardise` | Requested statistical properties under domain rules |

## P6. Scope a publication observation

The following example assumes a configured `StrategyBox` named `box` with a
permitted HTTP provider. A complete selected issue can still come from a
partially observed catalog. Review the report before acquiring anything.

```python
from stratbox.shared.data.selection import IssueQuery

query = IssueQuery(issues=("2026-01-01",))
with box.invoke("operation.source.check", target="fns.1yur",
                inputs={"query": query}) as result:
    result.require()
    report = result.output("report")
    selection = result.output("selection")
    if not selection.assessment.complete or len(selection.entries) != 1:
        raise ValueError(report)
    attachment = selection.entries[0]

with box.invoke("operation.source.check", target="fns.1yur",
                inputs={"locator": attachment, "query": query}) as result:
    result.require()
    body = result.output("material")
    comparison = result.output("assessment")

with box.invoke("operation.series.extract_any", target="fns.1yur",
                inputs={"material": body, "issue": attachment.issue_id},
                parameters={"fields": ("c01_1000",)}) as result:
    result.require()
    native = result.output("dataset")
```

The first operation visits the forms index and, when needed, the relevant annual
cards. January includes the prior year. The printed date establishes the issue.
A card year, publication timestamp or file modification time cannot substitute.
Only approved HTTPS origins and reviewed card paths enter the bounded graph.
The current limit is 20 distinct cards plus the root, with at most 3,000,000
bytes per page. Traversal stops after one layer. Duplicate links collapse.
Competing attachments at one coordinate raise an ambiguity. Supplied pages
and listings stay local. The managed index pool supplies `cached_pages` during
an explicit remote observation to reuse cards across months.

A saved page can be supplied as a `Material` with its address in
`metadata["url"]`. For a known collection pass a tuple with the root first.
`PublicationListing` schema 3 carries the read-only GET candidates as
`next_pages`. Old serialized listings require a fresh scan. Pending cards,
an incomplete response or transport failure leave absence unproved.
An unchanged index alone cannot establish equal asset bytes. A content
comparison uses the source, issue, asset and actual body identity. Different
bytes provide revision evidence even when the locator stays fixed. They do
not establish which statistical values changed.

For SME the scanner accepts options under a select named or identified by
`statDate`. `command.request.prepare` with an exact query and `role="asset"`
uses a read-only form POST. The date forms part of the request identity.
The single exceptional issue is 2016-08-01. The recurring series starts on
2016-09-10. An index scan never converts an unrelated date-shaped option into
a publication.

## P7. Inspect one legal-entity field

The archive route inspects the inventory and selects Part I before unpacking.
Duplicate members, competing Part I workbooks and a Part II-only archive fail.
A single unmarked workbook must still pass its header and geometry checks.
The dated RAR-under-ZIP admission rule is limited to 2016-09-01 with a
matching RAR signature. Decoding still requires an available archive reader.

| Layout | Inclusive issue months | All / commercial / nonprofit | Non-ceased | Proceedings | Liquidation through bankruptcy |
| --- | --- | --- | --- | --- | --- |
| A | 2012-01 through 2013-04 | 1010 / 1020 / 1030 | 01 | absent | 11 |
| B | 2013-05 through 2019-02 | 1010 / 1020 / 1040 | 01 | absent | 11 |
| C1 | 2019-03 through 2021-01 | 1000 / 1100 / 1200 | 01 | absent | 12 |
| C2 | 2021-02 through 2023-01 | 1000 / 1100 / 1200 | 01 | 09 | 13 |
| C3 | 2023-02 through 2026-12 | 1000 / 1100 / 1200 | 01 | 08 | 12 |

For C3, `fields=("c08_1000",)` requests only all-form proceedings. The
parser verifies printed codes and captions against the dated plan. A
coordinate comes from the actual cell. The method retains one geographic
row index per selected kind and yields typed counts directly. OOXML supports
sheet selection after archive-wide admission. Legacy binary decoding may
materialize a broader physical scope. The national summary, transposed sheets
and complete partition can require extra control reads.

In June 2019 only kind 1000 had complete geography in the reviewed release.
The other 32 sheets lacked Novgorod Oblast. The restriction belongs to that
issue. B 1023 has no direct inclusive modern alias. Proceedings before C2 are
unavailable. The C2/C3 column change supplies no proof of a change in covered
statuses. Later releases require renewed layout evidence. Liquidation has an
unresolved accumulation interval and cannot support an automatic monthly
difference.

## P8. Read legal microenterprises from one SME response

`payload` below holds the exact response bytes. No HTTP request or persistence
is needed. The input date remains the tenth. An additional common date belongs
to the later standardisation step.

```python
from stratbox.shared.data.harmonisation.selection import StatisticalSelection
from stratbox.shared.data.materials.carriers import Material

scope = StatisticalSelection(roles=("cnt_ul_micro",),
                             dimensions={"geographic_level": "0"},
                             controls=("Q1",))
with box.invoke("operation.series.extract_any", target="fns.sme",
                inputs={"material": Material(payload, "application/json", "fns.sme"),
                        "issue": "2026-11-10"},
                parameters={"format": "json", "statistical_selection": scope}) as result:
    result.require()
    dataset = result.output("dataset")
    rows = dataset.rows
    checks = dataset.semantics["controls"]
    gaps = dataset.semantics["gaps"]
```

For direct native roles use `fields=("cnt_ul_micro",)` without a level
restriction. In a combined managed admission and parse, `Source.physical`
carries the same token-preserving `JsonEvidence` into extraction. A caller
that already owns this evidence can use `physical` alone. An original-only
read can inspect dates without building numeric lexeme paths.

| Check | Equality | Input rule |
| --- | --- | --- |
| Q1 | M02 = M04 + M05 + M06 | Legal-entity subtotal including micro, small and medium |
| Q2 | M03 = M07 + M08 + M09 | Individual-entrepreneur subtotal |
| Q3 | M01 = M02 + M03 | Direct check requires both published subtotals |
| Q4 | M01 = M04 + M05 + M06 + M07 + M08 + M09 | Independent check from the six size components |

The M04 request reads Q1 only. M07 belongs to a different population.
A disagreement in a requested equality rejects that interpretation. Absent
fields, explicit blanks, withheld cells and exact zero remain distinct.
A diagnostic subtotal candidate never becomes a reported source count.
The register keeps text codes and both supplied labels. `cnt_name` takes
precedence. An alias discrepancy is a finding. Duplicate native identities,
mixed observation dates, non-integer counts, negative values and booleans
fail validation.

## Evidence and boundaries

`SourceDataset.rows` contains reported selected observations.
`semantics["selected_fields"]` names the request, `source_fields` records
the observed subset, `control_fields` and `control_rows` carry the extra
inputs, `controls` holds arithmetic outcomes and `gaps` lists unavailable
coordinates. Inspect `coverage["selected_complete"]` separately from
publication coverage and control status. A complete set of requested cells
can have disputed supporting controls. Qualification of the broader publisher
history requires separate evidence.

Executable examples and adversarial fixtures live in
[`test_publication_graph.py`](../../tests/domains_target/fns/test_publication_graph.py),
[`test_static_domain.py`](../../tests/domains_target/fns/test_static_domain.py),
[`test_sme_selection.py`](../../tests/domains_target/fns/test_sme_selection.py) and
[`test_materials.py`](../../tests/integration/space/fns/test_materials.py).
These synthetic fixtures specify expected behavior. Live publisher HTML,
actual historical carriers and runtime execution require independent verification.
