# Current Stratbox workflows for quarterly amounts

**Choose the calculation by the evidence you need.** A March total of 100 and a June total of 260 can support a direct second-quarter difference of 160. To show how much arose in April, May and June separately, you need more observations. A fiscal headline on the quarterly sheet can still report 260 for the first half year.

This guide describes the Python interfaces and local files in Stratbox `26.1229.1437` at revision `8dd5bc5f`. It covers existing input records, calculations and local publication. The figures are illustrative. Check the version and the actual source material before relying on an installed result.

## Contents

1. Prepare one quarter, choose the local function or SDK and check missing inputs.
2. Consecutive rows, fiscal goals and retained results.
3. Historical selection and the limits of an availability date.
4. Offline preparation of regional and national workbooks.
5. Cell lookup, coverage and independent recalculation.
6. Publication checks and recovery after an uncertain return.

## 1. Direct quarterly conversion

Start with one additive series measured from 1 January. Check that the selected releases describe the same population, unit, scale, definition and accounting basis, including any revisions to the earlier months. Reject a shortened interval before converting it to a month label. The converter sees one set of series attributes. It cannot recover differences between original populations or revisions after they have been combined.

This example asks for **one output date**. Both bounds are 30 June. The preceding 31 March remains in the input.

Prepare the following inputs once. Choose section 1.1 for the calculation alone or section 1.2 for an SDK invocation. In a notebook, prepare the inputs and run the chosen section in the same kernel. After a failed call, discard any earlier output variables before reading the result again.

```python
from datetime import date
from stratbox.shared.data.period_conversion import PeriodConversion
from stratbox.shared.data.timeseries import TimeSeries

series = TimeSeries(
    {"metric": "issued", "subject": "RU", "currency": "RUB"},
    ("2026-03", "2026-06"), (100, 260),
    "million_rubles", "monthly", "flow_ytd",
)
end = date(2026, 6, 30)
inputs = {"series": series,
          "conversion": PeriodConversion("quarterly", "difference", first=end, last=end)}
```

### 1.1. Calculate directly in Python

Use the `inputs` mapping prepared at the start of section 1. In this version the local function returns a converted series and the evidence for each requested period.

```python
from stratbox.shared.data.period_conversion import convert_series

quarter, periods = convert_series(**inputs)
detail, = periods
assessment = quarter.assessment
```

The comma in `detail, = periods` checks that exactly one period came back. Read the results in section 1.3. If construction or conversion raises an exception, stop and inspect the inputs. This call has no SDK preview, invocation outcome or managed checkpoint. Its result says nothing about the readiness of a workbook writer.

### 1.2. Preview and invoke through the SDK

Use the `inputs` mapping at the start of section 1. You can skip section 1.1. A successful `import stratbox` only loads the package entry. In a fresh interpreter the SDK initializer also imports `ForecastWorkspace` and its modules under `stratbox.forecasting`. This happens even for a quarter that needs no forecast data. Importing `StrategyBox` from `stratbox.sdk.client` still loads the parent package.

If that import fails, read the traceback. In a separate cell or console in the same environment, use `import stratbox` and compare `stratbox.__file__` and `stratbox.__version__` with the intended copy. If the nested modules are missing, restore the complete matching library and retry the import in a fresh process. In a notebook, restart the kernel and prepare the inputs again. Changing the dates cannot repair an import failure. At this point there is no preview for this request.

```python
from stratbox.sdk import StrategyBox

action = "operation.timeseries.aggregate"

with StrategyBox() as box:
    preview = box.preflight(action, inputs=inputs)
    expected = {"readiness.output_acceptance"}
    if action == "operation.calculate.flow":
        expected.add("readiness.operand_closure")
    unexpected = [check for check in preview.checks
                  if check.status != "ready" and
                  (check.status != "deferred" or check.code not in expected)]
    if not preview.admissible or unexpected:
        raise RuntimeError(preview.checks, preview.diagnostics)
    with box.invoke(action, inputs=inputs) as result:
        if result.outcome != "succeeded":
            raise RuntimeError(result.diagnostics)
        quarter = result.output("series")
        detail, = result.output("periods")
        assessment = result.output("assessment")
```

A normal admissible preview here has status `conditional`. The SDK always defers `readiness.output_acceptance` until execution. The row calculation in section 2.1 also defers `readiness.operand_closure`. The example allows these specific deferrals and stops for any other pending check or any blocked check, including one on a conditional branch. Truncation makes the report inadmissible. Inspect the checks and diagnostics before changing the request. Invocation still tests the values. Inspect execution diagnostics on failure, since an outer operation can report a less specific error than the converter.

### 1.3. Check the returned quarter

Both routes use the same conversion function. To check the answer independently, go back to the two comparable source amounts. Subtract the March close of 100 million from the June close of 260 million. The result is 160 million. Agreement between the two calls alone would miss a mistake shared by both.

| Read after success | Expected observation |
| --- | --- |
| `quarter.values[0]`, `quarter.measure_kind`, `quarter.unit` | 160, `flow`, `million_rubles`. The output retains source uses and extends lineage with the input fingerprint and conversion. |
| `detail.start`, `detail.end`, `detail.inputs` | 1 April through 30 June. The operand dates are 30 June followed by 31 March. For the first quarter only the March close is required. |
| `detail.missing`, `assessment.expected`, `assessment.observed` | No missing dates in this example. The assessment compares requested and observed **output** dates. The example supplies no independent assessment of the input, so its status remains `unknown`. |

Use integers, finite `Decimal` amounts or `None`. A missing March close, including an explicit `None`, leaves the June result `None` with 31 March in `detail.missing`. A March zero gives 260. Missing operands can change a complete, conditional or unknown assessment to partial. Inspect findings and qualifications even when the value is present. If both bounds are omitted the input extremes delimit the search. An absent last close can remove the expected quarter from that search entirely. If June is revised, reassess both the quarter ending in June and the one using June as its opening comparator.

Use monthly or quarterly inputs for quarterly output. A monthly label such as `2026-06` asserts month end. An explicit 29 June, two labels normalizing to the same date, or an invalid numeric value can produce `timeseries.invalid_periods`. Empty history or no selected endpoint can give `timeseries.insufficient_history`. Invalid bound dates can fail at construction. A stock requires an ending balance under `end`. Applying `difference` to it gives `timeseries.semantics_required`. For already separated monthly flows use `flow` with `sum`, supplying every month. Never fill gaps merely to make a run succeed.

After an error, check the source before rebuilding the inputs. For example, if the only observation is for 29 June, leave the quarter unresolved until a comparable June close is available. Changing the label to June would assert a day you did not observe.

- For the direct calculation, rebuild the inputs in section 1 and call `convert_series` again. Read the new pair only after the call succeeds.
- For an SDK calculation, rebuild the inputs and obtain a new preview in section 1.2. Check it before invoking the operation again.

## 2. Consecutive rows and fiscal results

### 2.1. A breakdown from accumulated rows

For a complete breakdown set `action="operation.calculate.flow"` and `inputs={"observations": dataset}` before the preview in section 1. This activates the extra deferral for checking resolved operands. After a successful invocation replace the three series output reads with `derived = result.output("dataset")`. A `SourceDataset` from `stratbox.shared.data.datasets.models` takes the source ID, tuple of row mappings and optional common semantics. Preserve the source issue, assessment and evidence. Use the following row contract for a single calendar year.

| Fields | Input required for this use |
| --- | --- |
| `metric`, `subject_namespace`, `subject`, `dimensions`, `perimeter`, `unit`, `scale` | One consistent group per series. Preserve other distinguishing fields such as currency. |
| `measure_kind`, `basis` or `value_basis`, `frequency` | `flow`, `ytd` or `cumulative`, and `monthly` or `quarterly`. Keep aliases consistent. |
| `period_kind`, `period`, `period_start`, `period_end` | `interval`, a pair of ISO dates, and the same dates as fields. Use 1 January and each consecutive closing date. |
| `value`, `value_status`, `evidence_ref` | A numeric reported amount, its status and the source location. Keep `definition_identity`, `methodology_identity` and `reference_identity` with the row. |

For monthly cumulative inputs of 25, 60, 100, 140, 200 and 260 from January through June, the output amounts are 25, 35, 40, 40, 60 and 60. The April–June rows sum to 160. Quarterly cumulative rows of 100 and 260 instead produce two rows of 100 and 160. Resolve multiple revisions before grouping. Rows are ordered by the string representation of `period`. Use a consistent representation.

Check each returned interval, `value_basis="period_flow"`, `value_status="derived"`, `cumulative_evidence_ref` and `preceding_cumulative_evidence_ref`. The first amount uses the reset. Later `derivation_basis` operands are ordered **previous, current**. Inspect `derived.semantics` for `applicability_outcome`, `applicability` and `assumptions`. An unqualified calculation can yield a number with unknown applicability.

| Failure or questionable result | Check before recalculation |
| --- | --- |
| `calculation.preceding_ytd_required` | Start each group in January or Q1. A changed scale or perimeter can split out a June row even if March exists. |
| `calculation.ytd_period_gap` or `calculation.numeric_value_required` | Find the skipped step or missing value. This route cannot silently bridge a missing May. |
| `calculation.semantic_mismatch` or `calculation.applicability_unproven` | Check the reported status first. A status of `missing` can trigger a semantic mismatch before the numeric check. Resolve conflicting definitions or missing evidence. The scientific fiscal profile requires a pass or conditional assessment. |
| A plausible calendar end despite a short source period | Check original dates. This row path extracts year and month and writes the calendar close. A 29 June end can become 30 June. Recheck notes about changed populations that never entered the structured fields. |

#### How many digits does each calculation use?

Both calculations set their own working precision. For the checks below use `Decimal` from Python’s `decimal` module. Keep the original decimal representations and the arithmetic settings in effect at the call. Other controls, including exponent limits and traps, can still matter. Working precision tells you nothing about rounding by the publisher.

| Route | How to check the limit for finite integers and decimals |
| --- | --- |
| Row calculation | Inspect every input row with a value other than `None`, even in another group. This check precedes the status checks in the row calculation. From `Decimal(value).as_tuple()` take the length of `digits` plus the absolute value of `exponent`. Multiply the sum by three and add 40. The largest result, with a minimum of 80, is the working precision. Above 100,000 the calculation can stop with `calculation.precision_limit` before grouping. |
| Calendar conversion in section 1 | For multiple operands at one endpoint, subtract the smallest decimal exponent from the largest adjusted exponent. Use `Decimal(value).adjusted()` for the adjusted exponent and `Decimal(value).as_tuple().exponent` for the exponent. A span above 100,000 fails. Otherwise the working precision is the larger of 28 and the span plus four. A single operand needs no subtraction or sum. |

For example, with ordinary exponent limits, quarterly cumulative amounts of 100 and 267 give 167 by either route. Subtracting them separately in a notebook at two significant digits with rounding to nearest gives 170. Check the original amounts before tracing a discrepancy to the source. If a limit intervenes, identify the affected operands and preserve their reported precision. Silently rounding the input changes the question.

### 2.2. Retained fiscal increments

With a compatible monthly federal budget workbook already available as bytes `raw`, its evidenced issue date `issue` and a writable data-space directory `root`, request both input and derived records. Here `issue` is the identified issue for the fiscal goal, for example `"2026-10-09"`. The workbook manifest in section 4 uses a different convention.

```python
from stratbox.sdk import DataSpace, Goal, Ref, Request

request = Request((
    Goal("ytd", target="minfin.fedbud.annex3.monthly", issue=issue,
         result="records", inputs={"material": raw}, retain=("records",)),
    Goal("flow", target="minfin.budget.period_flows", result="records",
         inputs={"dataset": Ref("ytd", "dataset")}, retain=("records",)),
), network="offline", forbid=("originals",))

with DataSpace.open(root, mode="offline") as space:
    review = space.preflight(request)
    if not review.closed:
        raise RuntimeError(review.items)
    with space.run(review) as run:
        reported = run.goal("ytd")
        if reported.outcome != "succeeded" or not reported.accepted("group"):
            raise RuntimeError(reported.outcome, reported.diagnostics)
        source_ref, = reported.output("group")
        flow = run.goal("flow")
        if (flow.outcome != "succeeded" or not flow.accepted("dataset")
                or not flow.accepted("group")):
            raise RuntimeError(flow.outcome, flow.diagnostics)
        data = flow.output("dataset")
        ref, = flow.output("group")
```

Here `review.closed` means that no proposed goal route was rejected. Inspect the actions and reasons in `review.items` before running. The example expects a single retained file per goal. If a goal fails, check both goals and their retained members before retrying. A changed binding can raise `space.binding_changed`. Preview the same intended selection again and compare the differences. Review each goal's outcome and assessment. Save both references, preserve the original material separately where permitted and keep the calculation evidence. Read `run.manifest["outcome"]` for execution and coverage. If execution is unknown, reconcile retained members before retrying. Partial results may already contain accepted outputs. The example forbids storage of originals in the space. An overview can take the two datasets separately as `reported` and `flows` under `minfin.budget.overview`.

For a later read, open the same space and preview a new `Request` containing only `Goal("again", target="minfin.budget.period_flows", result="records", inputs={"reference": ref})`. Run the checked review and read the accepted `dataset` of `again` inside the result context. Live output leases expire on close. Compare metric, perimeter, frequency, start, end, unit, scale and value. The retained value table alone cannot explain every original qualification. If the reference is unavailable, inspect `space.store.list("records")` and compare retained group identities before considering another calculation. A fresh calculation does not recover the old reference.

## 3. Historical selection

Choose the question before choosing a cutoff. For compatible observation histories, preview and invoke `command.observations.resolve_revisions` with `inputs={"datasets": tuple(histories), "policy": policy}`. Use `RevisionPolicy` from `stratbox.shared.data.history`. Inspect the resulting `dataset`, `decisions` and `assessment` together. Keep the candidate history, the policy and the selected and excluded identities.

| Question | Policy and limiting evidence |
| --- | --- |
| Which explicitly ordered issue? | `RevisionPolicy(conflicts="latest", ordered_issues=("first", "revised"), ordering_basis="publisher.release_order", as_of="first")` selects through the first position. Supply a supported order covering the candidates. These labels denote issue identities. |
| What had been published? | Set `mode="as_published_at"` and `publication_cutoff=date(2026, 7, 12)`. This requires publication chronology. An intraday cutoff must be timezone aware. A day-only assertion on that UTC date cannot settle a cutoff before day's end. |
| What was known in a retained stream? | Use `mode="as_known_at"`, `knowledge_cut=cut` and `knowledge_history_closed=True` only with evidence of a closed history. A `KnowledgeCut` from `stratbox.shared.data.cuts` identifies stream, sequence, generation and retained floor. This mode requires floor zero and matching stream and generation. |
| Which exact revision? | Use `mode="pinned_exact"` with `pinned_revisions` containing the retained revision identities. An exact choice alone establishes neither prior availability nor latest rank. |

Eligibility and ranking are separate. A knowledge cut filters by sequence. Among eligible competitors, an explicit order takes precedence. Otherwise `as_known_at` ranks by the revision chronology’s `order` and `as_published_at` by publication time. In these two modes, tied winners for one coordinate must share a source and revision ID and agree in payload. With `mode="explicit_order"`, equal payloads can be coalesced by default with their evidence identities retained.

A qualified `RevisionRule` with `scope="issue"` can replace a whole revision before coordinate selection. A subsequent issue revision omitting a row can therefore leave a gap that coordinate-by-coordinate selection would have filled. Incomplete order, incomparable chronology or unresolved ties can block selection. Recover the missing ordering or scope evidence. Keep the historical question open when it cannot be recovered. Check that expected issues and rows were actually available for comparison. Recheck the selected cutoff at each later use, including a forecast with an earlier information date.

## 4. Offline workbook inputs

Use `pin_records`, `pin_space_records`, `build_marts` and `publish_marts` from `stratbox.sdk.economic_marts`. Pinning checks the **submitted set**. It does not search for an earlier eligible alternative. For example, an issue published on 11 July and received on 15 July may fit a 12 July publication study. A local selection declaring 15 July availability fails that cutoff. Submit the supported earlier edition for that local question. Preserve the evidence of actual receipt.

Before running the build, check that XlsxWriter 3.2.5 or later is available. The project’s `excel` extra also includes openpyxl 3.1 or later. Provide an access-controlled writable temporary location with room for working copies, the regional database and compressed ledgers, as well as enough memory for input and output bytes.

### 4.1. Portable and retained records

For portable input use a direct directory named `records`. Each member is a nonempty CSV of at most 256 MiB at a canonical relative path, with no traversal, hidden component or symlink. Use distinct names even under case folding. For an example combining credit and budget records, let `credit_hash` and `budget_hash` be the independently retained SHA-256 hex digests of the respective CSV bytes.

```python
from stratbox.sdk.economic_marts import pin_records, build_marts, publish_marts

entries = [
    dict(path="credit.csv", target="cbr.corporate_lending.corp_new_loans_subj",
         issue="rolling", available_on="2026-07-10", sha256=credit_hash),
    dict(path="budget.csv", target="minfin.fedbud.annex3.quarterly",
         schema="minfin.budget", issue="rolling",
         available_on="2026-07-10", sha256=budget_hash),
]
records = pin_records(records_root, entries, through="2026-06", as_of="2026-07-12")
edition = build_marts(records)
```

Use full compatible records under those example names. A list of month totals alone lacks the inputs needed to interpret the credit table. The default `source-observations.v1` path uses the source series, sheet and territory hierarchy in `dimensions`, measurement header in `annotations`, period, kind, value, status, unit, scale and source digest with cell coordinate in `evidence_ref`. For this native CSV use `source_series`, `source_sheet` and `source_hierarchy` in the JSON dimensions and `source_measurement_header` in the JSON annotations. The evidence reference begins with the lowercase 64-digit source digest, then a colon, the sheet name, an exclamation mark and the cell reference. Check the original header and territory notes. A conflicting source digest or incompatible interval invalidates the comparison. The fiscal input is a reviewed budget matrix. Keep its three headline measures.

`through` selects a closed month from December 2019 onward and must precede the month of `as_of`. The workbook calendar also limits the last month to December 2199. Dated issues must be available no earlier than their issue date and no later than the cutoff. Both examples above use `rolling`, which supplies no publication date. Omitting `sha256` accepts a digest computed from the current input bytes. Keep the original source identity separately from the CSV digest. Where supplied, `source_sha256` identifies the source edition. A new copy at the same path can change the snapshot.

For retained records, `pin_space_records(space, selections, through="2026-06", as_of="2026-07-12")` takes pairs of a confirmed records file reference and its availability date. Use full releases. A declared date before the retained `known_at` date fails when that metadata exists. Pinning validates paths, schema, identities, revision consistency and dates. A later interpretation check can still reject the content.

Keep the two references from section 2.2 for their original purpose. The dated `source_ref` cannot satisfy the fiscal manifest’s `rolling` issue rule. The derived `ref` carries the `minfin.calculated` schema. The headline reader requires a `minfin.budget` matrix. Use an eligible full release and retain the actual availability evidence. Relabelling an issue or a calculation would break that evidence.

### 4.2. Build and reported headline

The default `scenario="both"` builds the regional workbooks first and passes their evidence into the national projection. The build disables HTTP. Regional processing writes selected portable regional CSVs, a SQLite matrix and compressed observation and gap ledgers in a local temporary directory. If temporary storage is unavailable or full, resolve that constraint before rebuilding. Treat any residual files after interruption as working material.

The caller receives workbook and audit bytes in memory. Publication to the final destination occurs only through the separate `publish_marts` step in this workflow. Expect `regional` and `macro`, each with `snapshot`, `workbooks`, `audit`, `complete` and `evidence`. Decode each audit with `json.loads` from Python's `json` module. Match the snapshot and input list. The example selects only a small fraction of the regional catalogue. Inspect gaps before considering publication.

For the budget alone, pin just the fiscal member and use `build_marts(records, scenario="macro")`. The combined route needs usable regional observations. A rejected regional source can also block the national projection. A single-role result is insufficient for four-book publication. Resolve absent or rejected inputs at the source, then pin and rebuild the intended selection. A failed build never authorizes reuse of output from another snapshot.

Locate `minfin.fedbud.annex3.budget.revenue` in the macro audit's `layout`. Match its row to the quarterly sheet and 30 June. Check the native trace in `evidence` inside the audit. A reported January–June revenue of 260 billion rubles remains **260** in this cell. A comparable March amount of 100 would give an April–June increment of **160** in a separate calculation. Revenue, expenditure and signed balance remain reported series. The reader checks the RU subject, perimeter, frequency, January start, RUB scale of one billion and basis. Competing budget keys fail. Annual headlines require the annual basis.

## 5. Country series in both workbooks

For `credit.corp.issued.total`, first determine whether the header gives accumulated issuance or separate monthly amounts. For the cumulative case, assume the source declares the country total in millions of rubles. The regional reader normalizes the source dates and calculates each month's increment before the quarterly sum.

| Closing month | Cumulative, RUB million | Monthly, RUB million |
| --- | ---: | ---: |
| March | 100 | Earlier comparator |
| April | 140 | 40 |
| May | 200 | 60 |
| June | 260 | 60 |

The quarter contributes 160 million, stored as **0.16 billion**. Changing only June to 270 gives 170 million and **0.17 billion**. A whole-number format can display both as zero. Check the underlying cell value and unit. An integer with absolute value at least 10¹⁵ can be written as literal digits to preserve precision.

If May is missing, neither May nor June can supply the needed increment. A partly observed sum becomes `incomplete`. With no observed positions a period row can be absent, and a wholly inapplicable period has its own status. Section 1 can still return 160. Duplicate cumulative positions fail and negative cumulative or derived issuance loses numeric standing. An already monthly source skips differencing. A debt series instead uses the closing stock.

### 5.1. Independent lookup from an edition

1. Match the actual files with separately held names, lengths and digests before trusting a retained audit. Compare both snapshots and the audit manifests with the intended input set and dates.
2. In the regional audit find `coverage["quarterly"]["credit.corp.issued.total"]["sheet"]`. In the quarterly regional book select this sheet, the source-declared country row in column B and the column whose row 6 date is 30 June. Verify the unit in row 4.
3. In the macro audit match the same key with `origin="country"` in `layout`. Use its `row` in the quarterly tab, the unit in column D and the date in row 6 starting at column E. Check that both cells carry the expected stored value. The country row comes from the source. Summing regional rows would change the calculation.
4. Match the macro audit's `country` trace to the regional `evidence` mapping. Decompress `observations.jsonl.gz` and `gaps.jsonl.gz` as gzip streams and read one JSON value per line. Match `row_id`, `metric_id`, `frequency` and `period`. A quarterly sum requires the exact three month ends in `inputs`, no missing dates and numeric monthly values. The country check verifies references without repeating the sum.
5. Follow each monthly `source_index` into the ordered regional audit `sources`. Match path, issue and records digest. Check the source coordinates, header, date, method and territory in the retained records, including March for April. Recompute the three differences and sum before scaling. A common error in the original interpretation can survive agreement between workbooks.

### 5.2. Missing series and coverage

Check expected indicators before counting visible rows. Look under `country.excluded` in the macro audit for `no_country_value` and `outside_country_scope`. A numeric zero counts as presence. For an included country series reconcile `required = satisfied + missing` by frequency. Supplementary values cannot fill an unrelated required gap. Check reasons against the regional gap rows, which carry frequency, sheet, metric, group, row IDs, date, reason and observed detail in that order. Review unresolved territories, rejections, warnings and qualifications. An absent expected row is a finding even when every visible cell is filled.

## 6. Local publication and uncertain returns

Before writing, preserve the original selection, software version, settings, audits, ledgers and an independent list of the expected four names, byte lengths and SHA-256 digests. Reconcile detailed coverage with both top-level reports. The publisher trusts the supplied summary for the completeness decision. Altering a nested count can leave the summary unchanged. An incorrect summary can hide an actual deficit. A workbook from another edition accompanied by its matching digest can also pass a file check. Verify the binding to the selected rows separately.

With permission to write a new location under `wiki`, call `publish_marts(edition, destination)`. Use a direct, unused destination outside `originals`, `readables`, `records`, `universe` and `_registry`. The default refuses reported incompleteness, missing items, rejections or unresolved entries. Use `allow_partial=True` only for an explicitly accepted limited use, recording the gaps. Both modes check role membership, snapshot agreement, ledger and layout digests and workbook bytes against the audits. Inspect `edition[role]["workbooks"]` for the expected names and bytes for each role. Require an independently preserved copy of that expectation for recovery.

The helper writes a temporary sibling area, rereads each file, checks the destination again and renames the staged directory. It returns paths to the three regional books and one national book. Only these books go into the destination. A caught staging failure can leave no destination. A failure after rename can leave all four correct files in place. A repeat at an existing location is refused.

For recovery, inspect the original destination with read permission. Compare the full set of names, lengths and file contents against the saved expectation. To report that all four matched together, use a view fixed at one point in time or establish that the directory and its members remained unchanged throughout inspection. The helper supplies no such protection for a later reader.

Suppose the first book matches but the second is wrong. After you read the first, someone replaces it with a different version and then corrects the second. Both reads can match although the pair was never correct together. Reading the other two books successfully leaves that discrepancy unresolved.

| Observation after failure | Next action |
| --- | --- |
| Destination absent | Establish that no writer remains active. Check residual staging separately. Revalidate the selection, expected bytes and authority before another attempt. |
| Exact set present in one stable view | Record verified presence at the time covered by the view. Keep the original return unresolved. Avoid repeating the write. |
| Individual matches without a common view | Record the observations separately. Seek a stable comparison before confirming the set. Leave the effect unresolved and avoid a repeat. |
| Missing, extra or changed files | Preserve both versions of the evidence. Stop automatic replacement and resolve ownership of the conflicting material. |
| No independent expectation or no access | Record only what can be observed. Recover the expected set or qualify a new result separately. Leave the prior effect unresolved. |

A local rename gives no general assurance against power loss or a competing writer. A reader with just the four books can inspect cells but cannot reconstruct the full historical selection, establish earlier acknowledgement or prove remote delivery.
