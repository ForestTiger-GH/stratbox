# Local forecast workspace

`stratbox.sdk.forecasting.ForecastWorkspace` provides versioned local forecast drafts, calendar-aware calculation, validation, immutable revisions and verified XLSX export. The forecasting model uses Decimal values and exact accepted data references and is available to Python, notebooks and desktop clients.

## Contents

1. Create a forecast from a historical revision.
2. Enter assumptions and choose calculation authority.
3. Seal and deliver a presentation.

## 1. Create a forecast from a historical revision

Read one exact accepted `SourceDataset` through the working profile's evidence reader. Select the historical coordinate with `FactSelection`, whose `where` field identifies the intended row by metrics, regions or other explicit dimensions. The SDK rejects missing and ambiguous matches, applies the source scale, and records the exact reference, cutoff and selected observation fingerprints. A historical period's end must fall on or before the cutoff date. The normalized values stay with the document so sealed revisions remain reproducible across local restarts.

```python
from datetime import date
from pathlib import Path

from stratbox.sdk.forecasting import FactSelection, ForecastScenario, ForecastWorkspace, lending_forecast, parse_period


def start_lending_forecast(evidence, accepted_observations, directory: Path) -> ForecastWorkspace:
    workspace = ForecastWorkspace(directory / '.stratbox' / 'forecasting.sqlite3')
    previous_year = parse_period('2026')
    facts = workspace.load_facts(
        evidence, accepted_observations, cutoff=date(2026, 12, 31),
        selections=tuple(FactSelection(name, previous_year, 'RUB', {'metric': name})
                         for name in ('corporate', 'retail')),
    )
    workspace.create(lending_forecast(
        'lending-2027', 'Annual lending outlook', first_year=2027, last_year=2028,
        scenarios=(ForecastScenario('base', 'Base'), ForecastScenario('high', 'High growth')),
        facts=facts, entered_growth=frozenset({'retail'}),
    ))
    return workspace
```

Call `start_lending_forecast(box.evidence, result.accepted_use('observations'), directory)` for a completed action that accepted the two fact series. Substitute actual metric codes in the selections when the dataset uses other labels. The lending preset requires an annual corporate and retail level per scenario. Corporate levels can be keyed directly or derived from the December stock. The `entered_growth` choice uses entered retail growth and a prior level to calculate retail levels. Month and quarter forecasts are optional. Annual, quarterly and monthly heading forms are `2028`, `2028-Q1`, and `2028-01`.

## 2. Enter assumptions and choose calculation authority

Use `preview_rectangle` with explicit row and column coordinates, `preview_headings` with TSV copied from Excel, or `preview_patch` with typed `CellEdit`s. Blank clipboard values are skipped. Explicitly clearing a cell uses `CellEdit(key, None)`. Excel headings resolve by stable indicator ID or unique title. For numeric input, choose `en-US` or `ru-RU`. Rates use ratios, so `7.5%` and `0.075` are equivalent under `en-US`. Percent tokens are valid for dimensionless indicators.

`apply_patch` uses the patch's expected draft version, applies all valid edits and note blocks in one transaction, and returns the persisted draft. A preview with malformed cells cannot apply. A valid patch may leave calculation findings in the draft. `undo` creates an inverse patch against the current version. Rules, entered numbers and note blocks are stored with each version. The live evaluation reuses unaffected calculations across edits of the same workspace.

The named rules cover end-of-period stocks, complete flow sums, weighted averages, ratios, compounded growth, year-on-year change, level from growth, and conversion of a foreign component into a local-currency total with an explicit exchange-rate unit. Comparing entered amounts against a rule retains both values and reports deviations beyond the declared tolerances. `select_authority` saves an explicit decision to use an entered value or the derived value for the selected calculation. Missing optional detail appears as information. Missing required input, incompatible units, zero denominators and cyclic dependencies can block sealing.

## 3. Seal and deliver a presentation

`seal_revision` requires the current expected version and a draft with no blocking findings. Repeated sealing of identical authored data returns its content-addressed revision. `evaluate_revision` reads that edition and recomputes from its exact assumptions and selected fact values. The `Forecast` sheet shows the selected scenario and time range. `Calculation trace`, `Basis`, `Checks` and optionally `Note` keep the calculation reproducible. `ForecastExportOptions` selects periods, indicators, scenarios, numeric rounding and which values and notes to include. Excel rounding is applied at export, and the original Decimal amounts remain in the draft and revision.

`export` saves a sealed revision with a verified byte receipt. `export_draft` marks the output as a draft on the basis sheet. Destinations use an immutable create by default. An explicit `overwrite=True` performs a verified replacement. The local workspace handles drafts and exact editions. Distributed review and delivery through remote recipients require a separate service.
