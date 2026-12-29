# Using a complete reporting-form export

A reporting form is identified by its three-digit code and reporting date.
One publication can contain several DBFs. Each table needs a CSV and a companion
ending in `.csv.preservation.json`. Both files share the same stem, for example
`2026/2026-04-01__101__names.csv` in
`technical/russia/authorities/cbr/reporting-forms/`. An issue may contain a
different number of tables from its predecessor. Keep the collection report.

This is a transfer address. In a managed space the technical files live
under `.stratbox/technical/`. Use `space.store.path(ref)` or
`result.files(role="technical")` for actual local paths. An older collection
can be inspected with `space.migrate_dbf_technical(refs)` using one full
legacy edition. Review it before repeating with `apply=True`. Source files
are preserved. A verified collection report also supports detached import.

## Fill missing dates

```python
from stratbox.sdk import DataSpace

with DataSpace.open("stratbox-data", mode="update", reuse="missing") as space:
    result = space.run("dbf_csv", form_codes=("101", "123"),
                       dates_override=("2026-04-01", "2026-05-01"))
    print(result.outcome)
    print(result.manifest["coverage"]["groups"]["publications"])
    print(result.files(role="report"))
```

This selection requests four pairs. An available April 101 and a May 123
cover two of them. A registered conversion, an incoming local ZIP and a new
download can all contribute to one result. A complete exact selection needs
no HTTP call. For a date range the reviewed form calendars determine the
expected issues. Calendar gaps and open discovery (`form_codes=None`) leave
coverage open. An index may still be requested for discovery.
`probe_missing_selected_forms=True` allows direct probes of unlisted expected
issues when the network is enabled.

A reused table must belong to a complete registered build with matching
source revision, encoding policy, member inventory, hashes, issue and row
counts. Missing views with intact stored content can be restored. An edited
CSV is a conflict. The report lists missing and invalid pairs separately.
Managed batches default to `strict=True` and `allow_partial=True`.
Verified issues are available when another publication could not be obtained.
Conversion failures block the batch unless `strict=False`. For complete
coverage of a closed inventory, set `allow_partial=False`.

Two manual candidates for one date and form, such as `101-20260501.zip`
and `101-20260501.dbf`, leave that pair in `ambiguous_publications`.
The planner excludes both candidates and any previous conversion or network
probe for that pair. A conflicting year directory appears in `invalid_pairs`.
With `strict=False, allow_partial=True`, verified issues for other dates and
forms remain available. Either stricter setting withholds the selection and
keeps its diagnostic report.

The report counts DBFs inspected in `selected_dbf_members` and
committed pairs in `exported_dbf_members`. An issue with one corrupt DBF
contributes no pairs, even if its other members convert successfully.
`save_originals=True` independently requests
the publisher carrier. `save_dbf=True` requests all the extracted DBFs.

Use `mode="offline"` for local work, or `reuse="validate"` to check the
publisher when the network is available. Local reuse cannot confirm publisher
freshness. A rebuild requires the registered inputs for the requested stage.

## Move a selection between independent roots

For a successful or partial run, `space.export_zip(result)` packages
`dbf_collection_report.json` together with **all** CSV and preservation
companions in `result.technical_refs`. Copy the ZIP while the export context
is open and unpack it into a separate exchange directory. A manual transfer
needs the same report and files with their public names. Year subdirectories
are optional. A copy of the complete data root already retains the registry
and needs no reimport.

The encoding policy identifies each override by form, date and exact DBF
member path. Codec aliases are normalized. Reordering the overrides or
explicitly choosing the default encoding with the same basis leaves the
identity unchanged. A different encoding still requires its own conversion.

```python
from stratbox.sdk import DataSpace

with DataSpace.open("receiving-root", mode="offline") as space:
    imported = space.import_dbf_technical("exchange")
    print(imported.outcome, imported.manifest["findings"])
    print(imported.manifest["transfer"])
    print(imported.manifest["source_coverage"])
```

For an April and May request with only April available, `transfer` reports
one accepted publication out of one supplied. `source_coverage` reports
one processed out of two selected and lists May in `missing_pairs`.
The outcome remains `partial` even with a complete transfer and empty
`findings`. An open inventory also remains partial. The source summary
distinguishes unsuccessful publisher requests in `failed_pairs` from
skipped requests in `not_attempted_pairs`. Transfer findings describe
problems in the files supplied to the receiver.

Use a report from a trusted source. Hashes verify agreement with that report.
They cannot authenticate a report supplied by an unknown party. The importer
validates each publication independently, rejects missing companions and
conflicting revisions, and reports files outside the declared set. A loose
CSV or an isolated pair cannot establish archive membership. A missing or
inconsistent report raises a validation error. Accepted tables can be used
offline even when the publisher archive was never copied.
