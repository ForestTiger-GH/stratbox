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

One issue may provide several independently selectable statistical tables.
`operation.records.extract_group` takes a material and an issue containing the
year and table roles. It returns `tables` (UTF-8 CSV bytes keyed by role),
`assessment` and `metadata`. No copy of the workbook is required.
The issuer, channel, time basis and territory level follow from the collection
`records/russia/authorities/rosstat/population-municipalities/` and the filename.
There is no intervening year directory.

| Role | Example filename | Exact header |
| --- | --- | --- |
| `regions` (PR) | `2024-01-01_POPULATION.csv` | `region,total,urban,rural` |
| `regions` (PO) | `2025-01-01_POPULATION-OP.csv` | `region,total,urban,rural` |
| `averages` (PA) | `2023_POPULATION-AVG.csv` from the 2024 bulletin | `region,total,urban,rural` |
| `municipalities` (PM) | `2024-01-01_POPULATION-MUN.csv` | `region,municipality,total,urban,rural` |
| `localities` (PL) | `2025-01-01_POPULATION-LOC-OP.csv` | `region,locality,total,urban,rural` |

The operational suffix follows the territory qualifier. All quantities are
persons. Empty cells remain unavailable. A published zero is `0`. Distinct
labels identify inclusive and exclusive regional perimeters. A stock is always
dated 1 January. The annual mean covers the previous calendar year. Only a
presentation can shift the displayed date to the preceding December.

### Inputs and extraction

Bulletins use `rosstat.population_municipalities` and operational estimates use
`rosstat.population_operational`. Reviewed bulletin carriers are ZIP/RAR
archives in 2012–2021 and XLSX workbooks in 2022–2024. The 2012 and operational
2020–2025 workbooks report the regional stock on subject lines of the municipal
sheet. Bulletins in 2013–2017 require three aligned closing-count columns from
table 4. In 2018–2024 table 1 supplies stocks and annual means independently of
the municipal table. A regional-only request skips the latter where possible.
An explicit role unavailable in that edition fails validation. Later editions
require qualification before extraction.

```python
from pathlib import Path
from stratbox.sdk import DataSpace
from stratbox.sdk.space.population import extract
from stratbox.domains.russia.rosstat.common.population.compact import filename, read_file
from stratbox.domains.russia.rosstat.common.population.editions import BULLETIN

book = Path("BUL_MO_2024.xlsx").read_bytes()
tables = extract(BULLETIN, book, issue="2024", roles=("regions", "averages"))
assert tables["regions"].splitlines()[0] == b"region,total,urban,rural"

# This directory may be on a different machine with no registry or original.
folder = Path("copy/records/russia/authorities/rosstat/population-municipalities")
folder.mkdir(parents=True, exist_ok=True)
path = folder / filename(BULLETIN, "2024", "regions")
path.write_bytes(tables["regions"])
assert len(read_file(path)) == 87

with DataSpace.open("second-space", mode="offline") as space:
    refs = space.import_population_records(folder)
    choice, = space.select_population(issues="2024", roles=("regions",))
    assert space.read(choice.regions_ref) == tables["regions"]
```

For direct managed extraction use
`space.build(BULLETIN, issue="2024", material=book, filename="BUL_MO_2024.xlsx", select="regions", forbid=["originals"])`.
Use `retain=["originals"]` instead to preserve the carrier. For an existing
folder inspect `space.plan_population_import(folder)` and pass reviewed plans
to `space.import_originals(plan)`. With the desired originals in place,
`space.run("scenario.series.refresh", target=BULLETIN, issue="2024")`
produces the available group. Read each table with
`space.read(result.table("regions"))`, substituting the desired role.
Validation covers the selected group before publication.

### Coverage, eligibility and corrections

The regional reader checks the edition count, unique territories and reported
components. Two overlapping oblast perimeters remain explicit. National
checks use disjoint coverage. The hierarchy accounts separately for subject
lines, controls, repeated blocks, municipalities and localities. Its report
retains counts and examples of uncertain classifications. The local name
includes its parent chain. A source slash becomes `∕` and levels use ` / `.
An unreviewed relationship or local name never establishes a longitudinal
join. Component discrepancies and non-integral local values surface in the
assessment. The CSV has no evidence, code or status columns. Preserve the
workbook for exact physical evidence.

When a municipal crosswalk needs source codes, pass
`issue={"issue_id": "2024", "roles": ("municipalities",), "mapping_evidence": True}`
along with the material to `operation.records.extract_group` and set
`parameters={"issue_id": "2024"}`. Read `metadata["hierarchy"]["mapping"]` for
the dated channel, region, local path, physical row and verbatim TERSON-MO code.
An absent code remains empty. This opt-in result neither changes the CSV nor
establishes a historical or OKTMO correspondence.

`space.select_population(issues="2023", roles=("regions",))` prefers an
eligible bulletin. An unusable announced bulletin or multiple unresolved
digests require a decision. Select a channel with `channels=`, a digest per
year with `revisions=`, a receipt cutoff with `known_at=` or publisher cutoff
with `published_by=`. A detached copy cannot establish an unknown publication
date. Use `space.pin_population("2023")` and
`space.select_population(pinned=snapshot)` for a fixed choice.
The optional `universe.population_model()` maps registered regional perimeters
and the six stock and mean metrics. Municipal headings supply no duplicate
regional facts.

### Replacing a previous wide export

Prefer rebuilding from originals. If only old exports survive, use a fresh
destination. The converter checks the exact old header, coordinates, issue,
cell statuses, source identity and optional SHA-256 per input. It reconstructs
the hierarchy, separates means, reopens compact bytes and compares ordered
territory keys and values before publishing. The report lists input hashes,
checked row counts, semantic digests and findings. Keep the old directory
intact until the independent readback and exception review are complete.

```python
from stratbox.sdk.space.intake.population import migrate_records

old = {"regions": Path("prior-regions.csv").read_bytes()}
with DataSpace.open("converted", mode="offline") as space:
    refs, report = migrate_records(space, BULLETIN, "2024", old)
    print(report["compared"], report["findings"])
```

Pass a second input under `"municipalities"` where available. To verify an
existing inventory supply `expected={"regions": known_sha256}` with an entry
for every supplied role. Runtime readers accept only current compact files.

For corpus verification set `STRATBOX_POPULATION_FIXTURES` to the checked
originals and run `python -m pytest -q tests/integration/space/test_population_corpus.py`.
The expectation file covers 19 editions, 1,646 stocks and 609 annual means.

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
