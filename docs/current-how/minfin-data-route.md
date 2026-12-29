# Minfin: fiscal series through standard commands

[`domains/minfin/domain.py`](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/src/stratbox/domains/minfin/domain.py) is the
single static entry point. It explicitly lists thirteen continuing source
series, shared immutable access facts, numerical purposes and products.

## Sources and common facts

| Series | Frequency and source meaning | Representation |
| --- | --- | --- |
| `minfin.fedbud.annex3.monthly`, `.quarterly`, `.annual` | Federal budget; YTD monthly/quarterly and annual flows | XLS/XLSX |
| `minfin.conbud.monthly`, `.quarterly`, `.annual` | Consolidated budget; the corresponding budget perimeter and periods | XLS/XLSX |
| `minfin.subbud.monthly`, `.quarterly`, `.annual` | Regional budget perimeter; the corresponding frequency and basis | XLS/XLSX |
| `minfin.nwf.flows` | NWF movement/management table with row-specific stock or flow semantics | XLS/XLSX |
| `minfin.nwf.volume` | Fund-volume publication | DOCX |
| `minfin.nwf.preferred_shares` | Preferred-share publication | DOCX |
| `minfin.nwf.veb_deposits` | VEB-deposit publication | DOC original, explicit conversion to DOCX |

The exact source IDs are declared in `series/`; shared asset IDs, filename
rules and official indexes live in `common/publications.py` and
`common/access.py`. Common periods, numbers and row dictionaries have one
owner. A table record refers to these facts directly through narrow command
settings. Source specifications do not assemble executable operations.

## Lifecycle

| Stage | Input → output | Owner |
| --- | --- | --- |
| Request | Locator/query → `RequestSpec` | Domain publication rules |
| Publication scan | Supplied HTML `Material` → `PublicationListing` and coverage | Domain card/attachment interpretation |
| Selection | Listing/query → `AssetSelection` | Domain source/issue rules |
| Acquisition | Prepared request → original `Material` | Core and explicit HTTP provider |
| Workbook decode | Material → `WorkbookEvidence` | Core physical decoder |
| Document conversion | DOC material → converted material with original identity | Core and explicit converter provider |
| Document decode | DOCX/PDF material → `DocumentEvidence` | Core physical decoder |
| Table selection | Physical evidence → `TableEvidenceSet` | Domain source geometry |
| Interpretation | Selected tables → `SourceDataset` and assessment | Domain fiscal semantics |
| Validation/alignment | Dataset → qualified source/integrated dataset | Domain rules, without storage |
| Calculation | Admitted observations → `DerivedDataset` | Common numerical command with explicit purpose/settings |
| View/render | Dataset → `View` → `EncodedProduct` | Common product commands |

A supplied index is used as supplied, including malformed or incomplete
content. It does not trigger substitute network requests. Attachment dates
come from their own cards; a page-wide modification date is not assigned to
every attachment. Stable official document identity survives a filename rename.
Contradictory document/file identities remain unresolved. Observed page coverage
is separate from complete historical coverage and confirmed source absence.

## Offline workbook example

```python
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material

with StrategyBox() as box:
    result = box.invoke(
        "operation.series.extract_workbook",
        target="minfin.fedbud.annex3.monthly",
        inputs={"material": Material(workbook_bytes,
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "minfin.fedbud.annex3.monthly")},
    )
    if result.outcome != "succeeded":
        raise RuntimeError(result.diagnostics)
    source_dataset = result.output("dataset")
    aligned = box.invoke(
        "command.observations.align",
        target="minfin.fedbud.annex3.monthly",
        inputs={"dataset": source_dataset},
    )
    integrated_dataset = aligned.output("dataset")
```

Retained workbook/document evidence can enter `command.table.extract` directly;
retained tables can enter interpretation; a database query may supply admitted
observations directly to a numerical command. These entrances have different
input contracts. A request, publication listing or update assessment cannot
stand in for observations.

## Fiscal meaning and numerical purposes

The three budget families use separate line dictionaries. Monthly and
quarterly federal, consolidated and subject-budget matrices expose 47, 28
and 33 coded lines respectively. The annual profiles also distinguish four,
three and four historical sublines. A line code has meaning only within
its own family, frequency and label context. For example, 1.2.1 denotes a
domestic production subtotal in federal data, VAT in the consolidated
budget and profit tax in the subject-budget aggregate.

The NWF matrix binds twenty lines including opening and closing positions,
period movements, the GDP percentage, currencies and gold in tonnes.
Rows 3 and 4 are headings. Numeric percentage cells and literal percentage
strings are converted once. The currency accounts retain their native
currency. Scale is a profile fact and requires native edition verification.
The two stock lines used for the calculated residual have billion RUB units.

Monthly and quarterly YTD flows use intervals from January 1 through the
source period end. Annual flows use the calendar-year interval. A stock uses
the actual date from its header; a source date such as November 1 does not
become November 30. Source economic dates, attachment publication dates and
capture timestamps are independent. Row-specific currencies and flow bases
remain independent within a mixed NWF workbook.

Exact numbers use `Decimal`. Reported zero, blank, dash, missing and an
unavailable formula cache remain distinct statuses. Formulas and source cell
coordinates remain evidence; the decoder does not calculate formulas.
Validation checks semantic grain, scales, units and period bases. The
budget comparison distinguishes native and displayed numbers. The nearest
rounding bound is 0.15 billion RUB when each operand has step 0.1.
An inconsistent period remains in the source dataset with a partial
assessment and a dated finding. Use `statistics.controls.checks` for the
signed residuals and `compare_frequencies` for independent common dates.
No native balance or date is silently overwritten.

## Compact matrix files

An approved budget file starts with `line,indicator` and ordered measurement
periods. NWF adds `unit` before the periods. The edition stamp in
`2026-11-12_ANNEX3-M.csv` is separate from all observation periods.
A `CAP-YYYYMMDDThhmmssZ` stamp identifies a capture of an undated release.
The other matrix prefixes are `ANNEX6`, `ANNEX8` and `NWF`.
Folders under `records/russia/authorities/minfin/` are `fedbud`, `subbud`,
`conbud` and `nwf`. M, Q and Y denote monthly, quarterly and annual data.

```python
from stratbox.domains.russia.minfin import records
from stratbox.domains.russia.minfin.statistics.controls import checks

body = records.encode(source_dataset)
target = source_dataset.source_id
name = records.filename(target, "2026-11-12")
series, edition = records.recognize(name)
restored = records.decode(series, body, issue=edition)
headlines = records.select(restored, metrics=(
    "budget.revenue", "budget.expenditure", "budget.balance"))
findings = tuple(checks(headlines))
aligned = records.align(headlines)
```

Source selection is applied after mandatory structural checks. Unknown
numeric lines block portable publication. The ordinary CSV preserves
reported values, missing fields and dashes. An empty field cannot establish
whether a particular Excel cell was absent or present and empty. The
detached inverse makes no claim to the original workbook hash, style,
formula, cell coordinates or publication chronology. Keep the original
if later verification requires them.

## Numerical operations

| Calculation target | Standard command | Meaning |
| --- | --- | --- |
| `minfin.budget.changes` | `command.calculate.change` | Comparable budget flow windows with the same budget perimeter |
| `minfin.budget.period_flows` | `command.calculate.flow` | Individual period flows from consecutive YTD values with calendar-year reset |
| `minfin.budget.ratios` | `command.calculate.ratio` | Explicit same-period numerator/denominator selection |
| `minfin.nwf.liquid_assets` | `command.calculate.formula` | Same-date `nwf.total - nwf.other_assets`, with matching RUB scale/perimeter |
| `minfin.nwf.changes` | `command.calculate.change` | Net change between qualified fund stocks |

Different accumulation windows are not interchangeable comparisons. A missing
preceding YTD period prevents deaccumulation; it is not replaced with zero.
Numerical work may target one queried series or partition a whole table while
retaining each metric's economic axes.

## Document evidence and remaining scientific work

The three fund documents use title and table-header profiles.
A fund volume grid must expose an explicit as-of date and labelled amount
columns. Placement and preferred-share grids require an institution and
instrument. The parser rejects ambiguous titles, repeated grids, merged
headings with duplicate fields, unknown units and undated figures. It uses
the labelled stock date rather than the attachment date. No user-supplied
field coordinates are required for these registered profiles.

Legacy DOC material requires the configured document conversion provider.
A retained converted DOCX must bind the original digest to its lineage
for offline replay. These profiles return a bounded partial assessment.
Synthetic grids establish behaviour only for the supported grammar. Confirm
actual headings and individual amounts on the three native publications
before relying on document coverage.

## Reproducing publisher qualification

Set `STRATBOX_MINFIN_CASES` to a local UTF-8 JSON array file and run
`python -m pytest -q tests/domains_target/minfin/test_real_matrices.py`.
Use the nine budget histories listed in May and November 2026 and the
two NWF movements through September and October 2026. Each entry supplies
`target`, `issue`, `file` relative to the manifest, `sha256`, integer
`lines`, integer `periods` and a nonempty `cells` array of independently
reviewed `line`, `period`, `unit`, `scale`, `status` and `value` fields.
Use strings for exact amounts. An absent corpus skips the qualification.
The displayed residual counts and raw caches are compared separately.
The calculated NWF residual remains distinct from an independently
qualified official liquid-assets measure.

## Retention, execution and notifications

`command.value.encode` and `command.value.decode` preserve complete supported
physical/semantic values, exact evidence and assessments. Dataset ingestion
accepts a logical dataset through `command.dataset.ingest`. Encoded
representations enter `command.artifact.commit`; encoding alone performs no
write. Domains do not choose a filesystem destination or dataset provider.

Every command runs through the same bounded execution service. Execution and
accepted data are journaled before notification delivery. A failed optional
notification does not erase accepted observations. Acquisition, storage,
publication and delivery have separate effect receipts and outcomes.

Source observations carry typed relational `SourceUse` coordinates: source,
family, issue, actual material identity and hashes of the recognized geometry and
reviewed semantic rules. Alignment and numerical work preserve those uses. An
explicit issue input must agree with retained publication context. Geometry
recognition establishes scientific applicability independently of official
transport provenance; a supplied source label alone establishes neither.

Implementation is identified by the repository revision. Content hashes identify
actual evidence. Domain settings, source records and numerical rules carry no
independent release counters. See the [binding reference](minfin-action-migration.md)
and [common invocation lifecycle](action-session.md).
