# Monthly FNS data in Stratbox

The two independently addressable series are `fns.1yur` (Form 1-YUR, Part I)
and `fns.sme` (the SME register). Use the same Python API with a local root,
a notebook or a scheduled host. Network authority, persistence, delivery
and the location of that root belong to the host. A database is optional.

* [Discovery and selective extraction](fns-action-migration.md) covers publication
  listings, current and previous bodies, supplied workbooks, ZIP members and JSON.
* [Named goals and file offers](data-reuse.md#combine-named-results-and-choose-which-positions-to-retain)
  shows the combined five-goal request, preview and download.
* [Operation transitions](operation-transitions.md) describes the common action boundary.

## Find a measure before opening a file

```python
from stratbox.sdk import StrategyBox

with StrategyBox() as box:
    members = box.metrics.list(domain="fns", language="ru")
    for item in box.metrics.search("банкротство", language="ru"):
        print(item.code, item.title, item.dimensions)
    micro = box.metrics.resolve("fns.sme.registered", at="2026-11-10",
        dimensions={"entity_class": "legal_entity", "size": "micro"}, use="regional")
    print(micro.code, micro.scope["fields"], micro.scope["controls"])
    print(box.metrics.explain(("Y2", "M04"), "2026-12-01", use="regional"))
```

The [domain vocabulary](../../src/stratbox/domains/russia/fns/common/indicators.py)
defines four concepts with 123 selectable or computable members. The compiled
catalog owns the published definitions. The [dated bindings](../../src/stratbox/domains/russia/fns/common/bindings.py)
give the physical roles, available profiles, controls and structural gaps.
A date inversion proposes an issue. The publisher or a retained occurrence
must still supply the evidence for that issue.

| Code | Meaning | Important qualification |
| --- | --- | --- |
| Y1 | Legal entities that have not ceased activity | Includes entities in proceedings |
| Y2 | Legal entities in bankruptcy proceedings | Unavailable before February 2021. `c09_1000` in January 2023 and `c08_1000` in February |
| Y3 | Liquidated through bankruptcy | The accumulation interval is unknown. Source display only |
| Y1, Y2 or Y3 with a suffix such as `.1100` | One reviewed legal kind | The 37 current kinds have different historical availability |
| M01, M02, M03 | All registered SMEs, legal entities, individual entrepreneurs | The populations overlap with the total |
| M04–M06, M07–M09 | Micro, small and medium within each population | M04 is corporate microenterprises. M07 is individual microentrepreneurs |
| M10–M12 | All micro, all small, all medium | Request `fns.register_subtotals` explicitly |

The M04 check reads M02, M05 and M06 as supporting values. Its output can
still contain only M04. A request for one legal kind restricts selected
fields while preserving mandatory geometry and orientation checks.
`parser_controls` lists extra workbook roles for checking the partition
when the reviewed release supplies them. The diagnostic includes the operand
roles and numbers, so an R1 consumer can inspect it without the workbook.
A regional
predicate is applied after extraction of required fields and controls. It
does not imply physical row skipping in an arbitrary workbook.

## Use either series independently or together

This example starts with two supplied native values, one of each series.
The caller supplies `legal_table` and `sme_table` from the exact profile and
issue shown. See the [complete fixture](../../tests/integration/space/fns/test_regional_parity.py)
for small wide inputs with independent hand-counted expectations.

```python
from stratbox.sdk import DataSpace, Goal, Ref, Request

goals = (
    Goal("legal", target="fns.1yur", result="aligned", select=("Y2",),
         profile="R2", aligned_date="2026-12-01", inputs={"dataset": legal_table}),
    Goal("micro", target="fns.sme", result="aligned", select=("M04",),
         profile="R4", aligned_date="2026-12-01", inputs={"dataset": sme_table}),
    Goal("panel", target="regional_mart", result="wiki", profile="aligned",
         inputs={"columns": (Ref("legal", "dataset"), Ref("micro", "dataset"))}),
)
request = Request(goals, network="offline", forbid=("originals", "records", "wiki"))
with DataSpace.open("stratbox-data", mode="offline") as space:
    preview = space.preflight(request)
    with space.run(preview) as result:
        for goal in goals:
            part = result.goal(goal.key)
            print(goal.key, part.outcome, part.assessment, part.diagnostics)
        if result.goal("panel").accepted("representation"):
            panel_csv = result.goal("panel").output("representation").data
```

Take just the first or second goal to request one series. Omit the supplied
dataset and choose `read_from=("records",)` to require existing qualified
records. Use `read_from=("originals",)` for a fresh parse of retained originals.
For a cold request use `network="registered"` on the request and space,
with `read_from=("external",)`. Drop a position from `forbid` before explicitly
retaining it. Named source goals require an exact issue or aligned boundary.
An unqualified historical archive requires explicit import and review.

The two dates on the SME branch are always separate. The native
`2026-11-10` is retained. The alignment adds `2026-12-01`, the same boundary
as the actual Form 1-YUR date. A monthly product may display 30 November
as the end of the period. That label does not enter the native record.

## Native records and detached verification

| Profile | Native scope | What remains outside the scope |
| --- | --- | --- |
| R1 | Legal, all legal kinds combined | Individual legal kinds |
| R2 | Legal, reviewed archive fields with dated kind bindings | Unmapped historical meanings |
| R3 | M02 and M04–M06 | Individual entrepreneurs and cross-population totals |
| R4 | Regional M01 plus M04–M09, checked by Q4 | Country, districts and the two published subtotals |
| R5 | The nine SME counters at available levels | Derived measures |
| RD | One calculated subtotal with a formula and named operands | Any claim that the source reported this value |

A profile describes the available layout. Check the actual selection and
coverage on each occurrence. `command.records.validate` accepts a parsed
series with its target and profile. `operation.records.encode` produces a
group containing CSV and its descriptor. An R4 archive has no date column.
The issue must come from the supplied occurrence. A loose CSV cannot attest
its original release or validate a detached replay on its own.

```python
# Use a complete native R4 table, including the control fields.
scope = sme_table.coverage.scope
with DataSpace.open("stratbox-data", mode="offline") as space:
    saved = space.retain_records(profile="R4", dataset=sme_table, selection=scope)
    ref, = saved["references"]

with DataSpace.open("stratbox-data", mode="offline", create=False) as space:
    selected = space.resolve("fns.sme", "records", "2026-11-10",
                             profile="R4", selection=scope)
    physical = space.open_records(selected)
    restored = space.open_records(selected, profile="R4", selection=scope)["dataset"]
    assert restored.identity == sme_table.identity
```

The descriptor binds profile version, selection, observed and missing
coordinates, native issue, edition, evidence, loss policy and CSV checksum.
Inspecting rows without the profile and selection returns physical evidence.
A narrower regional subset carries its own scope through further projections.
The same publication date can have several editions. Use a generation
precondition when replacing a retained selection.

## Apply one property, all properties or a calculation

```python
with StrategyBox() as box:
    with box.invoke("operation.observations.standardise", target="fns.sme",
                    inputs={"dataset": restored},
                    parameters={"properties": ("aligned_date",)}) as run:
        run.require()
        dated = run.output("dataset")
        assert dated.properties == ("aligned_date",)
    with box.invoke("operation.observations.align", target="fns.sme",
                    inputs={"dataset": dated},
                    parameters={"use": "regional", "languages": ("ru", "en")}) as run:
        run.require()
        aligned = run.output("dataset")
        print(run.output("assessment"), run.output("unresolved"), run.output("gaps"))
    with box.invoke("operation.calculate.formula", target="fns.register_subtotals",
                    inputs={"dataset": restored}, parameters={"member": "M02"}) as run:
        run.require()
        subtotal = run.output("dataset")
        print(subtotal.kind, subtotal.parents)
```

The same `dataset` and parameters are available at the corresponding
`command.*` boundary. Each procedure appends evidence to the native basis.
Rows and source dates remain unchanged. The rule graph closes prerequisites
before evaluation. Each receipt records its subset, native identity, rule,
definition, reference versions, upstream receipts and output digest.

| Procedure | Property | Effect |
| --- | --- | --- |
| H1 | `role` | Bind the release-specific field |
| H2 | `dimensions` | Identify legal kind or entity class and size |
| H3 | `indicator` | Resolve the shared concept |
| H4 | `territory` | Resolve the dated territorial perimeter, flag ambiguity |
| H5 | `quantity` | Preserve exact counts. The common evaluator also supports exact scale conversion |
| H6 | `aligned_date` | Add the boundary independently of territory lookup |
| H7 | `names` | Attach requested domain translations |
| H8 | `comparable` | Check scope, restrictions, control outcomes and uniqueness |

Full alignment requests H8 and its prerequisites. Inspect the flags and
assessment before consuming the values. A successful operation can carry
partial scientific coverage. History returns a tuple of qualified releases.
Revision alternatives stay visible with their own evidence. A change of column
position alone cannot establish continuity of bankruptcy definitions.

A published, verified subtotal stays native. An eligible R4 calculation yields
a separate RD table. Store it with its own `coverage.scope`. A hidden
subtotal, explicit blank or unavailable operand cannot be reconstructed by
subtracting other fields. An exact zero is an observed value. A product-specific
display conversion belongs to the product.

## Verification and release limits

The following checks are executable specifications. This revision has had
static review only. Runtime results, live publisher coverage and performance
measurements are pending.

| Check | Evidence to collect |
| --- | --- |
| [Definitions and dates](../../tests/domains_target/fns/test_indicators.py) and [property tests](../../tests/domains_target/fns/test_harmonisation.py) | Bilingual resolution, no geography on H6 alone, no double scaling, changed references, unresolved territories and revision alternatives |
| [Profiles](../../tests/integration/space/fns/test_record_profiles.py) and [calculations](../../tests/integration/space/fns/test_calculated_records.py) | Exact replay, denied scope expansion, verified parents, protected blanks and zero |
| [Parity](../../tests/integration/space/fns/test_regional_parity.py) | Tula sample Y2 = 243 and M04 = 13,169 in direct, managed and period paths with both native dates |
| [Goal matrix](../../tests/integration/space/fns/test_goal_matrix.py) | Cold, restarted offline and failed sibling. Separate versus joined index, asset and extraction counts, traced Python allocations and peak active actions |
| [Sharing](../../tests/integration/space/fns/test_shared_execution.py), [delivery](../../tests/integration/space/fns/test_goal_delivery.py) and [cancellation](../../tests/integration/space/fns/test_goal_cancellation.py) | Independent outcomes, bounded overlap, replay, receipt and lease boundaries |

For local acceptance, run the common suite and the FNS cases in a fresh
environment with outbound access denied. Keep the fixture provider enabled
for simulated network requests. Capture test properties with a JUnit report.
Traced Python allocations exclude native allocations and process overhead.
Also measure process peak memory on representative full workbooks and verify
the one-worker and multi-worker paths, interruption and recovery. Independently
check real index pagination, same-date corrections, reviewed paired historical
files and the installed archive readers before signing off a release.

Form 1-YUR is bounded by the reviewed Part I mappings through December 2026.
June 2019 has limited kind coverage. The exceptional SME issue of 1 August
2016 has no inferred monthly boundary. Codes 29 and 72 require dated perimeter
evidence. Reused territorial labels or codes cannot create a missing subject.
Refresh serialized publication listings from earlier schemas before reuse.
The named statistical routes currently cover FNS. Other sources retain their
registered entry points.
