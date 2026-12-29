# Frank RG: delivered files and table interpretation

The domain handles caller-delivered workbooks. A filesystem inventory or supplied
bytes is the acquisition boundary. Automatic retrieval from a Frank RG website
is outside the declared source method.

The single catalog is [domain.py](../../src/stratbox/domains/russia/frank_rg/domain.py).
Its immutable maps contain fourteen continuing series, one shared delivered-file
publication channel, shared naming rules, and explicit scientific obligations.
Series records directly bind standard command IDs to a method, typed settings and
applicability. Operations and scenarios remain in the shared actions layer.

| Boundary | Standard command | Accepted value and result |
| --- | --- | --- |
| Local inventory | `command.material.list` | Caller location → bounded inventory from the selected filestore |
| Source recognition | `command.publication.scan` | Inventory → publication listing and scope assessment |
| Issue selection | `command.issue.select` | Listing + source/issue selection → asset selection |
| Local acquisition | `command.material.read` | Selected asset locator → exact material and read evidence |
| Attribution | `command.material.identify` | Material + source/issue claim → identified material |
| Physical decoding | `command.workbook.decode` | Material → workbook cells and decoder qualifications |
| Table selection | `command.table.extract` | Physical workbook + exact anchors or a self-describing matrix → selected evidence |
| Interpretation | `command.table.interpret` | Selected evidence + semantic cell rules → source dataset |
| Qualification | `command.observations.validate` | Source dataset → checked dataset and assessment |
| Placement | `command.observations.align` | Source dataset → integrated dataset retaining native semantics |

The selection is complete only within the supplied inventory. It establishes no
publisher-wide completeness. Same-issue competing files remain ambiguous.
A snapshot label, numbered week or Q marker identifies a delivered report;
economic frequency and accumulation come from the table's semantic rules.

## Managed report selection

`space.preflight("frank_rg")` and `space.run("frank_rg")` combine registered
and incoming files before ranking dates. A recognized delivery must pass package
admission, match the declared format and open through the corresponding workbook
decoder for a bounded first-sheet preview. The check is recorded as
`container_and_preview.v1`. It establishes structural readability only. Separate
table rules establish economic meaning. Preflight reads bytes without staging
files or repairing missing views.

A malformed June file leaves a verified May file eligible for partial delivery.
The rejection records the issue, file, digest and diagnostic under
`rejected_reports`. Strict mode blocks that delivery. An earlier April arrival
cannot displace May. The standalone directory archive reports
`inventory_and_transfer_only` because its scope covers file selection and
preserving bytes, without workbook decoding.

## Automatic local execution

A named records goal takes a supplied `filename` and `material` or a stored
original. Use the complete issue key, including e.g. `2026-05 week 3` for a
weekly report. The accepted full table can be retained once and reopened
offline using `read_from=("records",)`. The 14 statistical roles are listed in
[statistics](../../src/stratbox/domains/russia/frank_rg/statistics/__init__.py).
A selection can restrict metrics, regional subjects and period ends.

The automatic grammar requires a single report title matching the declared
Russian label, a money unit above the header and unique bank or regional rows.
Bank and product axes may qualify regional observations. A date column holds
a balance. Two explicit dates in one interval heading identify a flow. Unknown
tabs, formulas, ambiguous titles, extra notes and duplicate keys block admission.
The resulting qualification is `self_describing_matrix`. Publication layout
review remains open. Supply `STRATBOX_FRANK_RG_CASES` to the opt-in edition
test in `tests/domains_target/frank_rg/test_captioned_matrices.py` for a
local JSON array with series, issue, file, sha256, rows and independent cells.

## Supplied workbook execution

```python
from stratbox.actions.model.targets import SeriesTarget
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material

# raw_bytes and reviewed_rules are supplied by the caller.
material = Material(raw_bytes, source_id="frg.express.issuance",
                    metadata={"issue_id": "2026-05-01", "format": "xlsx"})
with StrategyBox() as box:
    result = box.invoke(
        "operation.series.extract_workbook",
        inputs={"material": material},
        target=SeriesTarget("frg.express.issuance"),
        parameters={"table_rules": reviewed_rules},
    )
    assert result.outcome == "succeeded", result.diagnostics
    dataset = result.output("dataset")
```

A supplied `physical` or `tables` entrance cuts the preceding work from the
prepared operation. Decoding remains a visible command. The domain methods
perform neither network access nor storage effects.

## Explicit semantic rules

`common/layouts.py` owns frozen `TableRules`, `CellRule` and `CellAnchor`.
A cell states its sheet/coordinate, metric, subject namespace, unit, scale,
measure kind, economic period, frequency, perimeter and missing-token meanings.
A stock requires an as-of date; a flow requires an interval.

Rules are bound either to an exact original identity, or to an explicitly
reviewed layout with inspected originals, geometry, anchors and review evidence.
The workbook's physical identity must match its original material. Changed
geometry, mismatched source attribution, unavailable coordinates, duplicate
semantic keys, unsupported numeric tokens and absent formula caches reject
interpretation.

All fourteen source identities currently require supplied semantic rules.
The repository contains recognition rules and physical decoding support, but
contains no reviewed built-in Frank RG business cell maps. Synthetic regression
workbooks validate the mechanism; they supply no publisher-layout certification.

## Retention, calculations and products

Accepted rows retain exact values, raw tokens, missing statuses, economic
periods, source coordinates, evidence identities and scope qualifications.
`command.value.encode` / `command.value.decode` retain shared values without
rerunning recognition or decoding. `command.dataset.ingest` receives the actual
dataset; its writer provider owns storage.

Same-period revisions use `command.observations.compare`. Temporal changes,
ratios, formulas and seasonal adjustment use their own standard contracts over
accepted observations or time series. They receive no filenames or HTTP results.
Generic views and CSV/JSON/JSONL products use `command.view.prepare` and
`command.product.render`.

See [catalog responsibilities](frank-action-migration.md),
[archives](frg-streaming-archive.md), and
[explicit maintenance](frg-cleanup-effects.md).
