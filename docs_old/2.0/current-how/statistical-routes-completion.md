# Running and qualifying statistical routes

A named request can read a retained issue, use bytes supplied by the caller or acquire an authorised source. Each goal declares its own result and persistence. Work shared by several goals has one producer and separate results. Review the [DataSpace guide](data-space.md) for directory conventions and the [goal contract](operation-transitions.md) for retention, delivery and failure handling.

## 1. Keep one regional table from a bulletin

The example uses a local 2024 bulletin and an offline space. It asks for two independent statistical tables, keeps only the regional January stock and returns the mean for the preceding calendar year in memory. An invalid stock cannot be published as a complete regional table.

```python
from pathlib import Path
from stratbox.sdk import DataSpace, Goal, Ref, Request

population = "rosstat.population_municipalities"
source = Goal("book", target=population, result="originals", issue="2024",
              inputs={"material": Path("BUL_MO_2024.xlsx").read_bytes()})
goals = tuple(
    Goal(role, target=population, issue="2024", result="records", table=role,
         inputs={"material": Ref("book", "material")},
         retain=("records",) if role == "regions" else ())
    for role in ("regions", "averages")
)
request = Request((source, *goals), network="offline", forbid=("originals", "wiki"))
with DataSpace.open(Path("data"), mode="offline") as space:
    with space.run(space.preflight(request)) as run:
        stock = run.goal("regions").output("dataset")
        member, = run.goal("regions").output("group")
        assert space.read(member).splitlines()[0] == b"region,total,urban,rural"
        if run.goal("averages").accepted("dataset"):
            mean = run.goal("averages").output("dataset")
        print(run.manifest["work"])
```

The stock is `records/russia/authorities/rosstat/population-municipalities/2024-01-01_POPULATION.csv`. The first column identifies a subject and the territorial perimeter, including distinct labels for the two overlapping oblasts. The other three columns contain persons. Empty cells stay distinct from zeroes. The directory, date and suffix identify the table. The managed receipt carries checks, digests and publisher evidence.

| Role | Example bulletin name | Columns |
| --- | --- | --- |
| January stock | `2024-01-01_POPULATION.csv` | `region,total,urban,rural` |
| Annual mean | `2023_POPULATION-AVG.csv` | `region,total,urban,rural` |
| Municipalities | `2024-01-01_POPULATION-MUN.csv` | `region,municipality,total,urban,rural` |
| Localities | `2024-01-01_POPULATION-LOC.csv` | `region,locality,total,urban,rural` |

An operational estimate uses the `-OP` suffix and its own series. A copied CSV in the canonical directory can answer a records-only query in a fresh space. Historical availability and exact publisher identity require evidence beyond an unaffiliated copy. Keep the old exports separate during [population import and comparison](rosstat-data-route.md#population-records).

```python
urban = Goal("urban", target=population, result="aligned", issue="2024",
             table="regions", select=("population.urban",))
with DataSpace.open(Path("data"), mode="offline") as space:
    request = Request((urban,), network="offline", read_from=("records",))
    with space.run(space.preflight(request)) as run:
        observations = run.goal("urban").output("dataset").rows
```

Use the January stock and a territorial office count for [stationary offices per 100,000 persons](data-space.md#january-office-density-with-an-offline-denominator). The calculation can be retained as records and reopened for Wiki. Its input fingerprints and scope travel separately from the table.

## 2. Parse a fiscal matrix once

Use a verified monthly XLSX edition and supply its actual issue. The following example retains only new period flows. It renders a comparison in memory. The ministry's year-to-date observations stay available to both consumers. The controls validate the source matrix before any narrower projection.

```python
def budget_request(workbook_bytes, issue):
    return Request((
        Goal("reported", target="minfin.fedbud.annex3.monthly", result="records",
             issue=issue, inputs={"material": workbook_bytes}),
        Goal("flows", target="minfin.budget.period_flows", result="records",
             inputs={"dataset": Ref("reported", "dataset")}, retain=("records",)),
        Goal("view", target="minfin.budget.overview", result="wiki",
             inputs={"reported": Ref("reported", "dataset"),
                     "flows": Ref("flows", "dataset")}),
    ), network="offline", forbid=("originals", "wiki"))


def calculate(root, workbook_bytes, issue):
    with DataSpace.open(root, mode="offline") as space:
        with space.run(space.preflight(budget_request(workbook_bytes, issue))) as run:
            saved, = run.goal("flows").output("group")
            view = run.goal("view").output("representation").data
    return saved, view


def read_flows(root, saved):
    again = Goal("again", target="minfin.budget.period_flows",
                 result="records", inputs={"reference": saved})
    with DataSpace.open(root, mode="offline") as space:
        with space.run(space.preflight(Request((again,), network="offline"))) as run:
            return run.goal("again").output("dataset").rows
```

Use a newly issued local reference after a shared directory transfer. A copied publisher matrix can be recognised by its canonical filename and schema. A derived result additionally needs its calculation identity and input evidence. Retain the whole native table for reuse. Give filtered goals their own in-memory projections. Specify the exact edition when several eligible revisions exist.

[Minfin series and controls](minfin-data-route.md) cover three budget perimeters at three frequencies, the movement matrix of the National Wealth Fund and three document routes. Conversion of a binary document requires a configured converter. An unknown heading or unreviewed document section cannot support an unrestricted economic conclusion.

## 3. Other entrances and products

| Task | Contract and boundary |
| --- | --- |
| [Reporting forms](cbr-forms-chapter-aware-calculation.md) | Retain original material independently. A [reversible DBF pair](dbf-readables.md) belongs to the technical store. Separate observation, model and adjustment records retain their operand identities. A saved model can supply the workbook. |
| [Bank of Russia statistical workbooks](cbr-statistical-workbooks.md) | Select workbook and table roles. Keep the additional thirteen families at source use until independent review. OBS table 20 remains a material route. Calculated credit tables belong in records. Publisher-style presentations belong in Wiki. |
| [Frank RG](frank-rg-data-route.md) | Supply the local filename and delivery. A recognised name alone does not qualify sheet geometry, measurement units or date basis. Unknown layouts require review. |
| Machine transcription | A configured provider produces a draft. An explicit review binds the accepted representation to the source and output digests. A reviewed local readable can be reopened offline. |
| [Regional product](regional-mart.md) | Select `profile="ru-core-escrow"` for 91 sheets per workbook, including navigation. The smaller `ru-core` has 81 per workbook. Both exclude the deferred industrial inputs. The default `ru-macro` has a wider scope. |

```python
with DataSpace.open(Path("data"), mode="offline") as space:
    plan = space.prepare("regional_mart", profile="ru-core-escrow",
                         prepare="local", allow_partial=False)
    result = space.run(plan)
```

A strict publication requires complete inputs. A permitted partial set goes to a separate destination. An already committed matching set can be recovered after interruption. Never change the geography, calendar or profile on a pinned replay.

The named graph admits bounded computational calls to `scenario.series.refresh`, `scenario.analysis.prepare` and `cascade.sources.refresh`. Supply accepted inputs or reference a producer. Use explicit storage, publication and archive contracts for operations with side effects. Nested members cannot grant themselves network, ingest or write authority. Inspect individual outcomes alongside `manifest["work"]`. The counters distinguish logical goals, admitted tasks, opened members, extracted tables, projected rows and elapsed time. They describe the measured work of this request. A throughput claim requires a separate timed workload.

## 4. Release checks

A declared route, a synthetic regression and a reviewed native edition provide different evidence. The checks below describe how to establish readiness. This guide carries no assertion that a particular host, provider or private delivery has passed.

Run in a checkout with the dependencies for the selected formats.

```sh
python scripts/check_internal_imports.py
python scripts/check_release_integrity.py
python -m pytest -q tests/integration/space/test_compact_goals.py tests/integration/space/test_fiscal_goals.py tests/integration/space/test_named_composition.py tests/integration/space/test_shared_evidence.py
python -m pytest -q
```

The declaration check in `tests/actions_target/test_capability_evidence.py` expects 106 commands, 64 operations, seven scenarios and two cascades in the full catalogue. The scoped evidence matrix checks 96 series, four feeds, 20 domain calculations and one common calculation, 11 domain products and two common products, six scenarios and both cascades. Each entry specifies the applicable entrance, role, use and consumer. Excluded series must not enter its traces.

1. Set `STRATBOX_RELEASE_MATRIX` to an unused JSON filename and run `python -m pytest -q tests/actions_target/test_capability_evidence.py`. Use the resulting catalogue identity and cell keys to organise evidence.
2. Supply local fixtures through `STRATBOX_POPULATION_FIXTURES`, `STRATBOX_MINFIN_CASES`, `STRATBOX_FRANK_RG_CASES` and `STRATBOX_CBR_SURVEY_CASES` as applicable. Run the corresponding native tests and compare source coordinates, units, periods, gaps and totals with independent expectations. Keep source collections outside the package.
3. For each required use, include the native case, an independently rejected near-match, an expected result and the execution trace. Record the edition and reviewer. Compare independent, combined and fresh-process output against the same oracle. A fresh process must issue zero downloads. The manifest format is exercised by `test_reviewed_evidence_requires_a_matching_negative_and_cross_process_result`.
4. Point `STRATBOX_RELEASE_EVIDENCE` at that manifest, select another unused matrix filename and set `STRATBOX_RELEASE_STRICT=1`. Repeat the catalogue test. A missing, skipped, failed or synthetic-only case keeps the strict gate open.
5. Check native CBR lending, funding, escrow and SORS cases, form-specific sign conventions, both population channels, the three fund documents and all fourteen local delivery roles. Validate provider availability separately. Repeat with a clean offline directory, a disconnected notebook, a local application and a hosted session. Measure overlap, cancellation, observer delay, temporary files, read counts and recovery at the actual host limits.

A successful catalogue check without strict mode verifies declarations and accounting. Only a complete, reviewed matrix and successful host checks support an operational release.
