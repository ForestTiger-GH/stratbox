# Rosstat source processing

The single immutable `domain.py`
contains five publication channels and four continuing table series.
Publication discovery and numerical interpretation have different evidence
boundaries.

| Table series | Supported scientific scope |
| --- | --- |
| `rosstat.short_term_indicators` | One coherent KEP2 set with eleven indicators and annual, quarterly and monthly source periods |
| `rosstat.population_municipalities` | Bulletins for 2012–2024. Regional and municipal January stock, plus prior calendar year regional averages from the 2018 issue |
| `rosstat.population_operational` | Operational estimates for January 2020–2025. Subject rows and municipal stock from one physical sheet |
| `rosstat.socioeconomic_regions.industrial_production` | Industrial indices in reviewed June/August 2026 regional archive layouts |

The national report remains a publication channel. Its real numerical tables
require reviewed geometry and semantic mappings before individual table series
can be declared. Other regional archive tables require the same census and
source review. A generic text decoder establishes physical evidence only.

## Standard lifecycle

The shared acquisition operation prepares an official request, fetches exact
material and identifies its outer format. Workbook processing uses:

`command.workbook.decode` → `command.table.extract` →
`command.table.interpret` → `command.observations.validate`.

Each boundary has typed named inputs and outputs. The standard operation
`operation.series.extract_workbook` accepts a material, an already decoded
`physical` workbook, or selected `tables`. Supplying a later accepted entrance
cuts the preceding work from the prepared plan.

```python
from stratbox.actions.model.targets import SeriesTarget
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material

original = Material(workbook_bytes, source_id="rosstat.short_term_indicators",
                    metadata={"issue_id": "2026-08", "asset_id": "main_workbook"})
with StrategyBox() as box:
    result = box.invoke(
        "operation.series.extract_workbook",
        inputs={"material": original},
        target=SeriesTarget("rosstat.short_term_indicators"),
    )
    assert result.outcome == "succeeded", result.diagnostics
    dataset = result.output("dataset")
```

Extraction and interpretation methods consume existing evidence. They perform
no hidden network request or workbook decoding. The physical identity must
match its exact source material.

Regional archives use the standard archive inspection/member extraction
commands first. Select the actual industrial workbook member explicitly, retain
the container identity and member name, then pass the resulting material to
workbook decoding with the logical table target.

## KEP2 semantics

The eleven indicators are investment, wages, construction, freight turnover,
retail trade, food retail, nonfood retail, catering, wholesale trade, paid
services and agriculture. The shared dictionary in
`common/kep2.py` owns their names and units. Some source sections publish
different measure sets; agriculture's admitted scope is the year-on-year index.

The parser preserves annual/quarterly/monthly periods, printed units and
scales, exact decimal values, raw tokens, notes, source cells and last-source-row
selection decisions. A displayed next-month date is kept separate from its
economic interval. Source indices remain reported indices. The independent
`rosstat.index_growth` calculation specializes `command.calculate.index`
with the declared percent-index-minus-100 method.

A section must match an entire reviewed title. The only optional suffix is a
recognized unit. A food subgroup, a per-capita qualifier or an incompatible unit
cannot stand in for total retail turnover. Repeated section or comparison
headings withhold the disputed indicator and retain the candidate cells in
the findings. Independent sections remain eligible for a partial workbook.

The monthly task reports `metrics.indicator_coverage` for annual, quarterly
and monthly positions separately. Counts include reported zeroes and preserve
the individual token statuses. A grid of blanks gives `unconfirmed`. Explicit
inapplicability markers are distinguished from missing observations. A quarterly
observation cannot establish a monthly value. A section with no monthly facts
and no explicit inapplicability evidence leaves the monthly request incomplete.

## Population records

The unit of refresh is one release. `operation.rosstat.population.extract`
takes a source material with its issue ID. The common inspection and source
identification commands precede the population encoder. It returns `regions` and
`municipalities` as UTF-8 CSV bytes, plus `metadata` and `assessment`.
`scenario.series.refresh` retains the exact original, verifies the two members
and publishes them in one records build. The result exposes separate references
and `dataset=None`. There is no intermediate readable copy. The single-workbook
observation route retains its original, narrower scope.

| Channel | Issue | Physical binding |
| --- | --- | --- |
| Bulletin | 2012 | XLS table 35 supplies both tables, including the Tyumen perimeter excluding its autonomous areas |
| Bulletin | 2013–2017 | XLS table 4 gives January closing stocks in column G on three sheets. Municipal XLS tables are 33, 33, 34, 36 and 36 respectively |
| Bulletin | 2018 | XLS table 1 for regions and XLSX table 26 for municipalities |
| Bulletin | 2019–2021 | Reviewed XLS table 1 and XLSX table 26, 25 or 27 respectively, selected inside the archive |
| Bulletin | 2022–2024 | Title, table 1 and the reviewed municipal sheet in one workbook |
| Operational | 2020–2025 | The municipal sheet supplies both the complete hierarchy and the regional subset |

The reader checks the outer format, paths, sheets, titles, dates, units and
component order. The historical reference archives are ZIP. An RAR
requires a working archive reader and the same reviewed contents. An unknown
layout, wrong year or missing subject coverage stops publication. The command
caps each encoded member at 96 MiB. Keep an original, fix the problem and rerun
the same task to recover from failed extraction.

```python
from pathlib import Path
from stratbox.sdk import DataSpace
from stratbox.domains.rosstat.common.population.records import rows, table_metadata

folder = Path("population-originals")
with DataSpace.open("profile", mode="offline") as space:
    selection = space.plan_population_import(folder)
    if selection["unrecognized"] or any(p.unresolved for p in selection["plans"]):
        raise ValueError(selection)
    for plan in selection["plans"]:
        space.import_originals(plan)
        for item in plan.items:
            if item.status in {"new", "known"}:
                result = space.run("scenario.series.refresh", target=plan.target, issue=item.issue)
                for role in ("regions", "municipalities"):
                    ref = result.table(role)
                    info = table_metadata(ref)
                    print(ref.relative_path, info["row_count"], info["findings"])
                    # Exhaust the iterator to check the final cardinality as well.
                    verified = rows(space.read(ref), role, plan.target, item.issue,
                                    source_hash=ref.metadata["source_sha256"], metadata=info)
                    assert sum(1 for _ in verified) == info["row_count"]

    live = space.select_population()
    if any(item.restriction for item in live):
        raise ValueError(live)
    pinned = space.pin_population()
    fixed = space.select_population(pinned=pinned)
    universe = space.universe
    model = universe.population_model()
    snapshot = universe.integrate([ref for item in fixed for ref in item.records_refs], **model)
    print(pinned, snapshot.snapshot_id, snapshot.rows, snapshot.facts, snapshot.unmapped)
```

A regional row carries three January counts in persons. The 2012–2017
bulletins also print rounded thousands in separate tables. The reader
uses direct counts in persons. The regional output has 84 rows in 2012,
85 in 2013–2014 and 87 from 2015. The 2013–2017 source sheet identifies
the total. Cell evidence names the exact sheet for each component.
Arkhangelsk excluding Nenets first appears separately on the municipal
sheet in 2017. Both 2023 channels repeat the Nenets block. Preserve both
municipal rows and admit only one identical regional stock.
From the 2018 bulletin onward, the regional sheet also supplies three
averages for the preceding calendar year. Both the operational series
and the earlier bulletins have empty annual fields in these CSVs.
Municipal codes are absent in the 2012–2015, 2022 and 2023 bulletins
and the 2023 operational issue. Read TERSON-MO as text where present.
A row key identifies one physical archive member, sheet and row under a
source digest. It does not establish municipal identity across years.
Never total every row of a hierarchy. Country and district controls are
separate metadata for bulletins from 2013. Their national comparison
excludes the two inclusive oblast rows to use 83 mutually exclusive
perimeters in 2013–2014 and 85 from 2015.

A reported zero, a missing cell, a blank, a dash and an unparsed token
have different meanings. The evidence retains the source coordinate,
decoded value, raw token when available, format and formula. Fractional
persons stay unparsed. Reported component disagreements remain visible in
the two tables and restrict projection. Review `table_metadata(ref)` for
counts, examples and quality. The common metadata carries methodological
notes, differences between sheets and national deltas.

### Revisions and downstream use

Use `space.select_population(issues=["2023"])` for the current decision.
Receipt time (`known_at`) and publisher time (`published_by`) are separate
cutoffs. A date denotes the end of that UTC day. Datetimes must include
a time zone. Unknown chronology can block selection. A bulletin outranks
the operational estimate. An unresolved bulletin keeps the reason visible
even when an estimate exists. If a reviewed listing announces a bulletin
and acquisition fails, regional preparation withholds the estimate for
that year and explains the gap. Different unranked digests within one channel
give `revision_conflict`. Use `revisions={"2023": sha256_hex}` for an explicit
selection or replay a saved pin. The two references always share a release.

The regional mart consumes the January total from `regions`. Universe
expands all published components into source observations. A repeated
subject on the municipal sheet stays as evidence. Only a regional row
can supply the subject fact. Municipal facts require a reviewed entity
mapping. Use `strict=True` to reject any unresolved input or conflict.
For a region-only model pass just the regional references.

To rerun the publisher acceptance locally, set
`STRATBOX_POPULATION_FIXTURES` to the directory containing the nineteen reviewed
originals and run `python -m pytest -q tests/integration/space/test_population_corpus.py`.
The test verifies every digest before interpretation. The synthetic tests
run offline without this directory.

## Geography and regional indices

Regional industrial observations retain monthly year-on-year, year-to-date
year-on-year and previous-month bases. Monthly and accumulated intervals remain
different observations. Published notes, including the source's weight-base
change, remain attached.

## Retention, products and observability

Rows carry source identity, economic period, values/statuses, exact source
coordinates, units, scale, dimensions and evidence references.
`command.value.encode` / `command.value.decode` retain shared values without
rerunning source parsing. `command.dataset.ingest` receives a dataset object.

The product target `rosstat.kep2.monthly` supplies `command.view.prepare` and
`command.product.render`. Its explicit `format="csv"` and `format="xlsx"`
parameters select representations of the same monthly content with source
evidence. Managed formation binds either the `rosstat.kep2.monthly.csv` profile or
the `rosstat.kep2.monthly.xlsx` profile
against its independent product requirements. Retention, canonical publication
and named delivery have separate Action obligations.

Every invocation uses the common execution service and journal. Notifications
consume accepted-output/effect facts through separate prepare/deliver/reconcile
commands. An unknown delivery remains in `RunResult.effects`; it does not
invalidate an already accepted source dataset or authorize blind resend.

See [publication evidence](rosstat-publications.md) and
[catalog responsibilities](rosstat-action-migration.md).
