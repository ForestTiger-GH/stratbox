# Bank of Russia workbook records

Use `stratbox.sdk.analytical.cbr_workbooks` for one worksheet, an explicit list or all declared worksheets from a publication. Each successful goal returns its own statistical table. Each retained table has an independently addressable CSV and an associated descriptor. Original bytes, native values, calculated values and formatted workbooks have separate lifetimes.

## Read a workbook

This example starts with an existing publisher file. The data root is a separate, initially empty directory or an existing Stratbox space. Inspect the workbook when reviewing a new format. Ordinary execution can skip this inspection call.

```python
from pathlib import Path
from stratbox.sdk import DataSpace, Goal, Request
from stratbox.sdk.analytical import cbr_workbooks as books

series = "cbr.corporate_lending.corp_debt_subj"
pair = ("debt.rub", "overdue.rub")
file = Path("01_05_D_Debt_subj.xlsx")
body = file.read_bytes()
probe = books.inspect_workbook(series, body)
for sheet in probe["sheets"]:
    print(sheet["escaped"], sheet["state"], sheet["table"], sheet["used_bounds"])

request = books.request(series, tables=pair, material=body, filename=file.name,
                        retain=("records",))
with DataSpace.open("statistics", mode="offline") as space:
    with space.run(request) as run:
        if run.outcome != "succeeded":
            raise RuntimeError(run.coverage())
        tables = tuple(run.goal(k).output("dataset") for k in pair)
        refs = tuple(r for k in pair for r in run.goal(k).output("group")
                     if r.role == "records")
    edition = tables[0].edition
    assert {t.edition for t in tables} == {probe["sha256"]}
    print(space.inspect_inventory(series, roles=("records",), table=pair[0],
                                  edition=edition)["coverage"])
    package = books.portable_zip(space, refs)
```

This request retains two native tables. The arrears check uses the matching principal at the same grain. A request for just `overdue.rub` reads the control input but writes only the requested table. A shared physical step can fail all its dependents. A missing role or duplicate row coordinate in one projection can leave valid sibling results available. Inspect `run.coverage()` and each goal before publishing a release.

| Intent | Parameters or call |
| --- | --- |
| Inspect the registered scope without I/O | `books.catalog()` |
| One or all native tables | `tables=("debt.rub",)` or omit `tables` |
| Use an existing managed source | Omit `material` and set `read_from=("originals",)` |
| Acquire a fresh workbook | Set `read_from=("external",), network="cbr"` and allow CBR access in the space |
| Keep the source only | `Request((Goal("source", target=series, result="originals", inputs={"material": body}, retain=("originals",)),))` |
| Retain both representations | `retain=("originals", "records")` |
| Return data in memory | `retain=()` (default) |
| Project one period | `periods=("2026-07-01",)` uses the source point or the interval end. A projection has a separate selection identity |
| Project one published territory | `regions=("Российская Федерация",)` accepts the source row identity or its published label. A missing requested label fails the projection |
| Reconstruct a local cut | Pass a timezone-aware `known_at` to `books.request` and choose the admitted managed inputs. A file supplied now cannot prove historical availability |
| Request a dated book | Supply `issue="2026-07-01"` and the actual file name for supplied material |
| Pin exact source bytes | `edition=edition` uses the full lowercase SHA-256 |
| Read a named record independently | `space.resolve(series, "records", issue="rolling", profile="cbr.sheet.native", selection="full", table="debt.rub", edition=edition)` |

For a fixed endpoint, `rolling` identifies the publication. Observation dates live inside the table. An exact publication date is mandatory for C07, C08, C17 and C18. Keep the report date distinct from the period measured. For example, C08 published for 1 July describes the June flow. A historical `Request(…, known_at=…)` requires evidence available by the specified cut. A local record's availability starts at its local commit. The current contents of a rolling URL cannot establish past knowledge.

## Reuse records and align values

The next example deliberately switches to a new offline space. It uses only the package produced above. When reusing the original data root, omit the import.

```python
request = Request((
    Goal("amount", target=series, result="standardised", table="debt.rub",
         parameters={"properties": ("quantity", "names")}),
    Goal("aligned", target=series, result="aligned", table="debt.rub"),
    Goal("ratio", target=series, result="records", table="overdue_share.rub",
         retain=("records",)),
), read_from=("records",), network="offline")

with DataSpace.open("receiver", mode="offline") as space:
    imported = books.import_zip(space, package)
    with space.run(request) as run:
        if run.outcome != "succeeded":
            raise RuntimeError(run.coverage())
        aligned = run.goal("aligned").output("dataset")
        print(aligned.rows[0]["value"], aligned.additions["quantity"][0])
        print(run.goal("aligned").output("unresolved"))
        print(run.goal("ratio").output("dataset").rows[0]["value_status"])
```

The parser keeps the source value, scale, raw token, period, sheet and cell reference. Standardisation resolves requested properties and prerequisites. Alignment adds the comparability decision. Native amounts of 1,250.5 million RUB become 1.2505 billion RUB under the monetary definition. A first-of-month stock can acquire the previous calendar end. The observation date remains available. A percentage stored as an Excel fraction is distinguished by its number format. Unmapped components, incompatible periods, missing operands and unresolved territories remain visible.

The [CBR indicator list](../../src/stratbox/domains/russia/cbr/common/indicators.py) owns I01–I18 with Russian and English titles, dimensions and quantity rules. [Project finance](../../src/stratbox/domains/russia/cbr/common/escrow_indicators.py) owns the additional survey concepts. A native role, an indicator and a value's population are distinct keys. Regional totals, overlapping territories and borrower subsets require separate aggregation decisions.

`overdue_share.<axis>` is a derived ratio. The calculation retains both operands and uses half-even rounding to 18 decimal places. Zero denominator, missing values and inconsistent amounts have explicit statuses. A retained overdue table with verified principal evidence can supply the ratio offline. A spreadsheet display can format that ratio as a percentage.

## Reconcile a monetary publication

Use the three native roles of one amount, edition and selection. Input order and physical row order can differ. The check joins the published territory or hierarchy, activity, period, unit, scale and perimeter. It reads no sibling implicitly and performs no additional network or file operations.

```python
roles = ("debt.total", "debt.rub", "debt.source_fx")
request = books.request(series, tables=roles, material=body, filename=file.name)
with DataSpace.open("statistics", mode="offline") as space:
    with space.run(request) as run:
        if run.outcome != "succeeded":
            raise RuntimeError(run.coverage())
        report = books.reconcile((run.goal(k).output("dataset") for k in roles), examples=4)
        print(report["counts"], report["warnings"], report["samples"])
```

The exact residual is total minus RUB minus the published foreign component. The report retains the total and the three operand references in each sampled discrepancy. Its four counters are `exact`, `one_million` (absolute difference of one in whole millions of RUB), `other` and `unevaluated`. The latter covers omitted roles in a declared triple, missing coordinates and unreported values. A difference of one is compatible with independent rounding. It does not prove a rounding cause. Only C07 and C08 have a warning threshold above one million RUB. The check skips count, mixed-measure, single-denomination and derived roles. A report with `checked == 0` establishes no agreement. A nonzero residual never changes the reported value.

## Publish a coherent set

Retention and publication of a coherent set are separate decisions. Set membership includes the series, occurrence, required roles, selection and use. A snapshot contains references to one source edition. Publish after the desired write attempts have finished.

```python
with DataSpace.open("statistics", mode="offline") as space:
    previous, accepted = books.heads(space, series, tables=pair)
    attempted = books.promote(space, refs, tables=pair, expected_candidate=previous)
    candidate, accepted = books.heads(space, series, tables=pair)
    if accepted:
        members = space.store.load_snapshot(accepted)
        ref = space.resolve(series, "records", issue="rolling", table=pair[0],
                            profile="cbr.sheet.native", selection="full",
                            snapshot_id=accepted)
        debt = space.open_records(ref, profile="cbr.sheet.native",
                                  selection="full")["dataset"]
```

An incomplete attempt can advance the candidate while leaving the accepted snapshot in place. Inconsistent editions and stale writers are rejected. The default local lookup follows the latest eligible edition and can report a missing tab after a partial correction. Use the accepted snapshot when the consumer needs the last complete set. Compare two tuples with `books.compare(previous_tables, current_tables)` to separate added or removed roles, changed coordinates and restatements.

The native filename uses the public stem, occurrence, role, optional selection digest and abbreviated edition. Full identities remain in the descriptor. For transport use `portable_zip` and `import_zip`. Both the CSV and descriptor are required. The importer validates all members before the first local write, then commits the groups individually. Promote the resulting refs explicitly. The bounded package supports up to 128 tables and 256 MiB of uncompressed table and descriptor data. It carries replay evidence. Trust in publisher origin comes from the source admission.

## Series and role directory

The directory covers 40 series. The 38 non-district books declare 156 roles. Each of the two district books has three candidate roles subject to heading, period and grid checks. These numbers count declarations. They do not measure verified publisher coverage.

Use `books.catalog()` to retrieve `tables`, `calculated`, `profiles`, `rolling` and `requires_heading` for each series. The `alignment` field reports the declared policy. A `conditional` entry carries an additional restriction. A `native_only` entry preserves the source and withholds automatic indicator mapping. The `restriction` field explains the decision. Every edition still needs its own validation.

R denotes regional time series, A an activity or component history, X a dated industry matrix, M a mixed sheet and F a dated district grid. The three denomination suffixes are `total`, `rub` and `source_fx`. The latter follows the publication's foreign-currency perimeter, including precious metals where specified. The measurement unit can still be RUB.

| Pattern | Table IDs before the denomination suffix |
| --- | --- |
| D6 | `debt`, `overdue` |
| I3 | `issued` |
| B3 | `balance` |
| B1 | Only `balance.rub` |
| MR12 | `debt`, `overdue`, `acquired`, `including_rights` |
| Q3 | `issued_count` |
| M3 | `measures` |
| P1 | Only `measures` without a suffix |
| district | `district.debt.total`, `district.overdue.total`, `district.issued.total` |

| ID | SDK series | Source filename pattern | Public record stem | Layout · roles |
| --- | --- | --- | --- | --- |
| C01 | `cbr.corporate_lending.corp_debt_subj` | `01_05_D_Debt_subj.xlsx` | `01-05-d-corp-regions` | R · D6 |
| C02 | `cbr.corporate_lending.corp_new_loans_subj` | `01_04_D_New_loans_subj.xlsx` | `01-04-d-corp-regions` | R · I3 |
| C03 | `cbr.corporate_lending.sme_debt_subj_f` | `01_13_F_Debt_sme_subj.xlsx` | `01-13-f-sme-regions` | R · D6 |
| C04 | `cbr.corporate_lending.sme_new_loans_subj_f` | `01_12_F_New_loans_sme_subj.xlsx` | `01-12-f-sme-regions` | R · I3 |
| C05 | `cbr.corporate_lending.sme_debt_subj_i` | `01_13_I_Debt_sme_subj.xlsx` | `01-13-i-sme-ie-regions` | R · D6 |
| C06 | `cbr.corporate_lending.sme_new_loans_subj_i` | `01_12_I_New_loans_sme_subj.xlsx` | `01-12-i-sme-ie-regions` | R · I3 |
| C07 | `cbr.corporate_lending.debt_0105a` | `01_05_A_Debt_corp_YYYYMMDD.xlsx` | `01-05-a-corp-industries` | X · D6 |
| C08 | `cbr.corporate_lending.issuance_0104a` | `01_04_A_New_loans_corp_YYYYMMDD.xlsx` | `01-04-a-corp-industries` | X · I3 |
| C09 | `cbr.corporate_lending.corp_debt_a` | `01_02_A_Debt_corp_by_activity.xlsx` | `01-02-a-corp-sectors` | A · D6 |
| C10 | `cbr.corporate_lending.corp_new_loans_a` | `01_01_A_New_loans_corp_by_activity.xlsx` | `01-01-a-corp-sectors` | A · I3 |
| C11 | `cbr.corporate_lending.corp_debt_c` | `01_02_C_Debt_corp_by_activity.xlsx` | `01-02-c-corp-okved2` | A · D6 |
| C12 | `cbr.corporate_lending.corp_new_loans_c` | `01_01_C_New_loans_corp_by_activity.xlsx` | `01-01-c-corp-okved2` | A · I3 |
| C13 | `cbr.corporate_lending.sme_debt` | `01_11_Debt_sme.xlsx` | `01-11-sme-portfolios` | A · D6 |
| C14 | `cbr.corporate_lending.sme_debt_activity` | `01_11_F_Debt_sme_by_activity.xlsx` | `01-11-f-sme-okved2` | A · D6 |
| C15 | `cbr.corporate_lending.sme_ie_debt_activity` | `01_11_I_Debt_ie_by_activity.xlsx` | `01-11-i-sme-ie-okved2` | A · D6 |
| C16 | `cbr.corporate_lending.sme_by_activity` | `01_10_F_New_loans_sme_by_activity.xlsx` | `01-10-f-sme-okved2` | A · I3 |
| C17 | `cbr.corporate_lending.fd_okved2` | `01_03_C_Loans_corp_by_fd_activity_YYYYMMDD.xlsx` | `01-03-c-corp-districts` | F · district |
| C18 | `cbr.corporate_lending.sme_fd_okved2` | `01_12_A_Loans_sme_by_fd_activity_YYYYMMDD.xlsx` | `01-12-a-sme-districts` | F · district |
| C19 | `cbr.corporate_lending.sme_borrowers_info` | `02_02_SME_Borrowers_info.xlsx` | `02-02-sme-borrowers` | M · P1 |
| C20 | `cbr.corporate_lending.structure_by_benchmark_interest_rate_type` | `02_03_Debt_structure_by_benchmark_interest_rate_type.xlsx` | `02-03-corp-benchmarks` | M · P1 |
| H01 | `cbr.household_lending.mortgage_debt_ind` | `02_05_Debt_ind.xlsx` | `02-05-households` | R · D6 |
| H02 | `cbr.household_lending.new_loans_ind` | `02_04_New_loans_ind.xlsx` | `02-04-households` | R · I3 |
| H03 | `cbr.household_lending.mortgage_debt` | `02_14_Debt_mortgage.xlsx` | `02-14-mortgages` | R · MR12 |
| H04 | `cbr.household_lending.mortgage_scpa_debt` | `02_18_Debt_scpa_mortgage.xlsx` | `02-18-mortgages-scpa` | R · MR12 |
| H05 | `cbr.household_lending.mortgage_new_loans` | `02_11_New_loans_mortgage.xlsx` | `02-11-mortgages` | R · I3 |
| H06 | `cbr.household_lending.mortgage_scpa_new_loans` | `02_16_New_loans_scpa_mortgage.xlsx` | `02-16-mortgages-scpa` | R · I3 |
| H07 | `cbr.household_lending.mortgage_quantity` | `02_10_Quantity_mortgage.xlsx` | `02-10-mortgages` | R · Q3 |
| H08 | `cbr.household_lending.mortgage_scpa_quantity` | `02_15_Quantity_scpa_mortgage.xlsx` | `02-15-mortgages-scpa` | R · Q3 |
| H09 | `cbr.household_lending.mortgage_full` | `02_02_Mortgage.xlsx` | `02-02-mortgages` | M · M3 |
| H10 | `cbr.household_lending.mortgage_scpa_full` | `02_03_Scpa_mortgage.xlsx` | `02-03-mortgages-scpa` | M · M3 |
| H11 | `cbr.household_lending.mortgage_ihc` | `02_41_Mortgage_ihc.xlsx` | `02-41-mortgages-ihc` | M · M3 |
| F01 | `cbr.funding.funds_clients` | `02_02_Funds_clients.xlsx` | `02-02-clients` | R · B3 |
| F02 | `cbr.funding.funds_org` | `02_04_Funds_org.xlsx` | `02-04-org-accounts` | R · B3 |
| F03 | `cbr.funding.dep_corp` | `02_05_Dep_corp.xlsx` | `02-05-corp-deposits` | R · B3 |
| F04 | `cbr.funding.dep_entrepreneur` | `02_07_Dep_enterpreneur.xlsx` | `02-07-ie-funds` | R · B3 |
| F05 | `cbr.funding.dep_ind` | `02_06_Dep_ind.xlsx` | `02-06-households-incl-escrow` | R · B3 |
| F06 | `cbr.funding.dep_ind_no_escrow` | `02_27_Dep_ind_excluding_escrow.xlsx` | `02-27-households-excl-escrow` | R · B3 |
| F07 | `cbr.funding.escrow_accounts` | `02_28_Escrow_accounts.xlsx` | `02-28-household-escrow` | R · B1 |
| F08 | `cbr.funding.funds_all` | `02_01_Funds_all.xlsx` | `02-01-client-components` | A · B3 |
| F09 | `cbr.funding.budget_all` | `02_29_Budget_all.xlsx` | `02-29-budgets` | M · B3 |

Role matching is local to the series. The original Unicode name, escaped name, visibility and physical part remain available in the probe. The matcher supports reviewed spellings and compact whitespace variants. Conflicting headings, unknown captions and multiple visible aliases of the same role require review. C09 and C11 accept both short and explicit total arrears labels. On C07 a bare arrears label checks the measure, while the independent title supplies the denomination. In C01 the fourth declared variant refers to ruble arrears. In H03 it means total debt including acquired rights. The sheet's position is never a sufficient key.

## Qualification and limits

| Work package | Path and evidence boundary |
| --- | --- |
| P19.0–3 | Catalogue, bounded header probe, issue and edition identity, storage, snapshot heads and selective decoding. The probe reads the package structure and inspects up to eight rows by 32 columns of anchors. `occupied` counts cells with an XML value, inline string or formula element. `used_bounds` covers those cells. Merged range samples are capped at 64. A candidate still requires interpretation |
| P19.4–6 | C01–06, H01–02 and F01–07 cover 55 regional roles. Full and filtered records have distinct identities. F06 excludes escrow and requires applicability from 2019-07-01. F07 is household escrow in the funding series |
| P19.7–8 | C07 supplies six debt and arrears matrices. C08 supplies three issuance matrices. Workbook-wide source checks remain active. Add `apk.` or `lpk.` to the corresponding role for a calculated record. Keep the formula, controls and operands. See [industry records](cbr-industry-records.md) |
| P19.9 | Regional inputs use compatible retained tables of the same edition. Publisher-shaped replicas and historical presentations are Wiki outputs. The mart opens retained tables on demand and traces each metric to its own record. A pending correction blocks implicit reuse of an older eligible sibling. An explicit accepted snapshot can replay it. Keep the comparison routes through publisher parity |
| P19.10 | C09–16, F08 and F09 cover 45 declared roles. C16 needs a verified issuance heading and an interval. F08 uses a restricted component list. F09 maps an identified budget level on credit institution accounts to I18. Unsupported components remain native |
| P19.11 | H03–08 distinguish 36 roles, including acquired rights, amounts and counts. H09–11 provide nine mixed candidates. Weight, unit, period and label must support each mapped row. A rate is never summed across rows |
| P19.12 | C17–18 check the population and date against the title and require eight districts by sixteen activity groups for a complete full grid. C19 distinguishes loan counts and borrower counts. C20 maps identified balances including acquired rights to I09 with rate type and benchmark dimensions. [SORS](cbr-sors-snapshots.md) can retain 52 native inputs for ten mandatory sources and reopen them by snapshot. It produces six regional × activity debt and arrears records per accepted date. APK is outside the input set. Keep the model cutover conditional on the real June and July comparison |
| P19.13 | [Project finance](cbr-escrow.md) handles the dated HTML and XLSX survey, historical aggregates, applicability and withheld values. Independent original retention, record retention and records-only Wiki replay use a separate target from F07 |
| P19.14 | Use the named worksheet request for typed groups. Existing general source refresh and legacy comparison routes are distinct. OBS20 supports inventory only in this API. No automatic indicator expansion or physical Universe database is part of this route |

## Component boundaries

For F09 the [Bank of Russia Statistical Bulletin](https://www.cbr.ru/Collection/Collection/File/46682/Bbs2311r.pdf#page=212) informs the budget categories. For C20 the [Bank of Russia methodology](https://www.cbr.ru/statistics/pdko/sors/summary_methodology/) informs the balance perimeter and interest-rate categories. The [binding rules](../../src/stratbox/domains/russia/cbr/common/components.py) require a dated monetary balance, a matching publication heading and compatible component ancestry. A fixed-rate portfolio has no benchmark. A floating-rate subgroup may have a named benchmark. These are portfolio amounts. A weighted average interest rate is a separate concept. An unsupported row keeps its native evidence and remains unresolved in the aligned result. A methodological definition alone cannot qualify any historical workbook.

## Repeat the qualification

Run the standard catalogue, worksheet, history, escrow and SORS tests with the repository's test dependencies. The edition gate in [test_cbr_worksheet_editions.py](../../tests/integration/standard_routes/test_cbr_worksheet_editions.py) runs offline when `STRATBOX_CBR_WORKBOOK_CASES` points to a JSON array. Each object supplies the following independently reviewed evidence.

| Key | Required content |
| --- | --- |
| `series`, `issue`, `file`, `sha256` | Exact target, rolling or dated identity, path relative to the manifest and full lowercase digest |
| `sheets` | Ordered arrays of raw caption, decision, proposed role or null, and signature for **every** tab, including hidden and unsupported tabs |
| `qualified` | Complete list of the roles admitted for this specific file |
| `checks` | At least one independent check per admitted role. Each check carries `table`, `cell` including the sheet and address, `period` as a date or two dates, `unit`, `scale`, `status` and `value` as an exact decimal string or null |
| `currency_counts`, `currency_warnings` | Optional independent expected residual counters and number of warnings |

Review the original cells independently. Include national, district, ordinary and overlapping territories, boundary dates, missing values and genuine zeroes. Cover revisions and title changes, year boundaries, leap February and early layouts. The gate compares single and combined identities, requires one materialization per request and checks that selection decodes no more cells than the combined request. The pytest properties capture the census, admission counts, materialized sheets and cells, package size, elapsed time, Python allocation peak, residual reports and process memory high-water marks on Linux and macOS. The latter are cumulative for the process. A decode count measures calls to the workbook reader. The count excludes physical file system reads and does not establish peak temporary storage.

The [regional parity gate](../../tests/integration/space/test_regional_worksheet_parity.py) exercises the direct, in-memory and restarted record paths on generated publications. For the publisher comparison set `STRATBOX_CBR_REGIONAL_CASES` to a JSON array with `series`, `issue`, `file` and `sha256` for exactly C01–08, H01–02 and F01–07. C07 and C08 must share a release date. All other entries use `rolling`. The test writes to a separate temporary space, closes it, then assembles the mart from 55 native and nine APK records. It compares all 64 positions, cell statuses, source dates, methods, period values, missing inputs and coverage in key order. It reads the supplied corpus without changing it.

A skipped corpus test leaves qualification open. The implementation and generated cases alone provide no measurements on live files or proof of historical parity. Keep the publisher comparison, both rendered industry designs, the SORS comparison and the full repository suite as release checks.
