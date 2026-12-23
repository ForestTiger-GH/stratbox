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

The [CBR indicator list](../../src/stratbox/domains/cbr/common/indicators.py) owns I01–I18 with Russian and English titles, dimensions and quantity rules. [Project finance](../../src/stratbox/domains/cbr/common/escrow_indicators.py) owns the additional survey concepts. A native role, an indicator and a value's population are distinct keys. Regional totals, overlapping territories and borrower subsets require separate aggregation decisions.

`overdue_share.<axis>` is a derived ratio. The calculation retains both operands and uses half-even rounding to 18 decimal places. Zero denominator, missing values and inconsistent amounts have explicit statuses. A retained overdue table with verified principal evidence can supply the ratio offline. A spreadsheet display can format that ratio as a percentage.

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

Role matching is local to the series. The original Unicode name, escaped name, visibility and physical part remain available in the probe. The matcher supports reviewed spellings and compact whitespace variants. Conflicting headings, unknown captions and multiple visible aliases of the same role require review. In C01 the fourth declared variant refers to ruble arrears. In H03 it means total debt including acquired rights. The sheet's position is never a sufficient key.

## Qualification and limits

| Work package | Path and evidence boundary |
| --- | --- |
| P19.0–3 | Catalogue, bounded header probe, issue and edition identity, storage, snapshot heads and selective decoding. The probe reads the package structure and inspects up to eight rows by 32 columns of anchors. `occupied` counts cells with an XML value, inline string or formula element. `used_bounds` covers those cells. Merged range samples are capped at 64. A candidate still requires interpretation |
| P19.4–6 | C01–06, H01–02 and F01–07 cover 55 regional roles. Full and filtered records have distinct identities. F06 excludes escrow and requires applicability from 2019-07-01. F07 is household escrow in the funding series |
| P19.7–8 | C07 supplies six debt and arrears matrices. C08 supplies three issuance matrices. Workbook-wide source checks remain active. Add `apk.` or `lpk.` to the corresponding role for a calculated record. Keep the formula, controls and operands. See [industry records](cbr-industry-records.md) |
| P19.9 | Regional inputs use compatible retained tables of the same edition. Publisher-shaped replicas and historical presentations are Wiki outputs. The original-workbook reader and earlier observation CSV comparison route remain available for existing coverage until full product parity is established |
| P19.10 | C09–16, F08 and F09 cover 45 declared roles. C16 needs a verified issuance heading and an interval. F08 uses a restricted component list. F09 retains native values while the budget level and account perimeter remain unqualified |
| P19.11 | H03–08 distinguish 36 roles, including acquired rights, amounts and counts. H09–11 provide nine mixed candidates. Weight, unit, period and label must support each mapped row. A rate is never summed across rows |
| P19.12 | C17–18 use the district title, date and activity band. C19 distinguishes selected borrower counts. C20 benchmark structure stays native. [SORS](cbr-sors-snapshots.md) requires its own ten-source admission and produces six regional × activity debt and arrears records per accepted date. APK is outside the input set. Keep the model cutover conditional on the real June and July comparison |
| P19.13 | [Project finance](cbr-escrow.md) handles the dated HTML and XLSX survey, historical aggregates, applicability and withheld values. Independent original retention, record retention and records-only Wiki replay use a separate target from F07 |
| P19.14 | Use the named worksheet request for typed groups. Existing general source refresh and legacy comparison routes are distinct. OBS20 supports inventory only in this API. No automatic indicator expansion or physical Universe database is part of this route |

## Repeat the qualification

Run the standard catalogue, worksheet, history, escrow and SORS tests with the repository's test dependencies. The edition gate in [test_cbr_worksheet_editions.py](../../tests/integration/standard_routes/test_cbr_worksheet_editions.py) runs offline when `STRATBOX_CBR_WORKBOOK_CASES` points to a JSON array. Each object supplies the following independently reviewed evidence.

| Key | Required content |
| --- | --- |
| `series`, `issue`, `file`, `sha256` | Exact target, rolling or dated identity, path relative to the manifest and full lowercase digest |
| `sheets` | Ordered arrays of raw caption, decision, proposed role or null, and signature for **every** tab, including hidden and unsupported tabs |
| `qualified` | Complete list of the roles admitted for this specific file |
| `checks` | At least one independent check per admitted role. Each check carries `table`, `cell` including the sheet and address, `period` as a date or two dates, `unit`, `scale`, `status` and `value` as an exact decimal string or null |

Review the original cells independently. Include national, district, ordinary and overlapping territories, boundary dates, missing values and genuine zeroes. Cover revisions and title changes, year boundaries, leap February and early layouts. The gate compares combined and single-table identities and records elapsed time, Python allocation peaks, row counts, table identities and the census through pytest report properties. Python allocation peaks exclude native-library memory. Package reads, process RSS and scratch usage require separate measurement before making performance claims.

A skipped corpus test leaves qualification open. The implementation and synthetic cases alone provide no measurements on live files or proof of historical parity. Keep the 64-output regional comparison, both rendered industry designs, the SORS comparison and the full repository suite as release checks. The [implementation design](../../_mw/epochs-001-strategy-box-development/research/05-data-processing-architecture/strategy_box_cbr_lending_funding_workbook_records_and_apk_implementation_design_2026-12-23.md) defines the reference matrix and historical cases.
