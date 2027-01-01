# Which tables did a DBF conversion preserve?

**Count form and date pairs before counting files.** One issue can supply two CSV tables, four technical files and five files in a replay archive. The next issue can still be missing. A damaged table can also keep a readable table from the same issue out of the result.

This guide covers a saved local `dbf_csv` run in Stratbox `26.1229.1437`, SDK revision `e082529b`. It assumes an available library, permission to inspect the original data space and a trusted record of the run. The two Python examples inspect local evidence. Exchange and further calculation are separate decisions.

## Contents

1. Open a saved conversion and locate its report.
2. Compare requested issues with the result.
3. Explain a partial result or a refusal.
4. Check a CSV and its preservation evidence.
5. Identify what another reader can receive.
6. Find out why a banking calculation can decline the files.

## 1. Open a saved conversion

Set `root` to the original local data directory and `run_id` to the saved run ID. Close the writer cleanly first. Use an idle data space. On a busy root, finish the owning session. On `space.recovery_required`, preserve the space for recovery by its owner. This reader cannot initialise or repair it.

```python
from stratbox.sdk import DataSpace

with DataSpace.read_only(root) as reader:
    run = reader.open_result("dbf_csv", run_id)
    print(run.run_id, run.snapshot_id, run.outcome)
    print(run.manifest.get("space_request"), run.manifest.get("reused_from"))
    metrics = run.manifest.get("metrics", {})
    print(metrics)
    for ref in run.technical_refs:
        print(ref.key, ref.metadata.get("issue"), ref.metadata.get("asset_id"),
              ref.member, ref.size, ref.sha256)
    print([(r.key, r.member, r.sha256) for r in run.original_refs])
    print([path.name for path in run.reports()])
```

Compare the identifiers with the original record. Stop on a different run, space or snapshot, a missing receipt or a disputed inventory. Keep the matching snapshot ID for section 4. Opening checks the stored selection, roles and associations. The actual contents of each selected file still need verification.

Look for `dbf_collection_report.json` in `run.reports()`. The reader returns paths for confirmed reports that still pass verification, including diagnostics on a failed run. It can follow `reused_from` to an earlier producer. A report can be absent or damaged, or a request can have failed before one was prepared. Use the available metrics and failure detail for diagnosis. Keep unresolved issues open. A different report with the same name is unsafe to substitute.

## 2. Compare requested issues with the result

An issue here means one form on one publication date. Compare the saved selection with `selection_scope`, `inventory_closed` and `selected_publications`. When the request supplies both `form_codes` and `dates_override`, take every distinct combination. Suppose these were 101 and 123, with 1 April and 1 May 2026.

| Form | 1 April | 1 May |
| --- | --- | --- |
| 101 | Processed | Missing |
| 123 | Missing | Processed |

Both codes and both dates appear. Only two of four issues have results. Look for `2026-04-01/form-0409123` and `2026-05-01/form-0409101` in `missing_pairs`. In a date range, use each form's calendar. A quarterly form can have two dates in a six-month window. With discovery alone the inventory can remain open even if every observed issue was processed.

For each date in the report's `forms` object, look up the full `form_code` such as `0409101`. Check `report_date`, `status`, `failures`, `source` and `files`. A missing pair may have no entry here. Reconcile `processed_publications`, `failed_publications`, `missing_publications` and `not_attempted_publications` with the requested pairs. Investigate `ambiguous_publications`, `invalid_pairs`, `reader_failures`, `missing_dates` and `unobserved_forms` separately. These details can explain the same gap. Adding them as disjoint counts can overstate it.

For a managed result, `complete` requires a closed inventory, exported content and no recorded gap of these kinds. Check `reused_publications` as well. A reused issue can say `freshness: not_checked`. That issue counts towards the saved selection. Its currency at the publisher remains unknown.

## 3. Why is a strict run partial?

If the ZIP has a root `task-manifest.json` from `export_dbf_batch`, use the [example member checks](../06-Edition-and-delivery/06-Current-selected-archives.md#3-match-each-physical-table-to-two-files). A readable sibling of a failed DBF can still appear in that ZIP. The following group rule applies to the managed task.

There are two decisions. First the task tries to keep a complete technical group for each issue. It normalises member names before conversion. For example, `BANKS.DBF` and `tables/BANKS.DBF` would both become `tables/banks.csv` in one group. This collision blocks the group. A truncated DBF beside a readable one can have the same effect. If conversion records a failure or produces no files, the task withholds the new group. A previous group or an original saved earlier may remain.

Then read `publication_status` and `publication_diagnostic` for the whole attempt. Apply the first matching row.

| Condition | Decision | Diagnostic |
| --- | --- | --- |
| `strict` and positive `invalid_publications` | `blocked` | `dbf.strict_physical_export_failed` |
| No export available | `no_exports` | `dbf.no_eligible_exports` |
| `allow_partial` is false and coverage is incomplete | `blocked` | `dbf.incomplete_coverage` |
| Otherwise | `eligible` | No selection refusal |

Both switches default to true. A denied May request can count as a failed publication without counting as invalid. With a good April issue the result can be `eligible` and `partial`, with coverage still unknown. Requiring complete coverage can leave a failed run with the same April references and no primary downloads.

Now suppose April had two good DBFs and May had one good and one damaged DBF. With `strict=False` and partial delivery allowed, `selected_dbf_members` can be four and `exported_dbf_members` two. Only April contributes pairs. With May alone the same settings can yield `no_exports` even if an original was retained.

Always check the final execution outcome too. For a failed, cancelled or uncertain attempt, preserve the diagnostics and resolve the attempt before using any apparent output. A selection decision alone cannot prove a finished delivery.

## 4. Check one CSV and its companion

Choose a processed issue. Each report file entry names the original `source_dbf`, the `csv_file` and its `preservation_evidence`. Match the issue, asset such as `form-0409101`, member name, CSV length in `csv_bytes`, `csv_sha256` and `evidence_sha256` to the two references in section 1. The technical CSV name has one leading `tables/` directory on the ordinary path. Its companion appends `.preservation.json`. Check the whole issue for missing or extra pairs and mixed builds. File order is immaterial.

Set `snapshot_id` to the matching ID and `csv_key` and `companion_key` to the two selected keys. Keep the import and inputs from section 1. This example restricts the combined input to 4 MiB by choice. Reading collects bytes and parsing takes additional memory. Use a suitably resourced inspection for larger material.

```python
import csv
import json
from io import StringIO

def edition(r):
    return (r.space_id, r.prefix, r.revision, r.build, r.basis, r.parent_path,
            r.metadata["issue"], r.metadata["asset_id"], r.metadata["source_sha256"])

with DataSpace.read_only(root) as reader:
    run = reader.open_result("dbf_csv", run_id)
    if run.snapshot_id != snapshot_id or run.outcome not in {"succeeded", "partial"}:
        raise ValueError("Check the run before reading the pair")
    table, = (r for r in run.technical_refs if r.key == csv_key)
    side, = (r for r in run.technical_refs if r.key == companion_key)
    if (edition(table) != edition(side) or not table.member.endswith(".csv")
            or side.member != table.member + ".preservation.json"):
        raise ValueError("Different tables or editions")
    if table.size + side.size > 4 * 1024**2:
        raise ValueError("Outside this example's reading budget")
    info = json.loads(reader.read(side))
    body = reader.read(table)

scope = info["encoding"]["scope"]
counts = info["counts"]
n = counts["physical_records"]
deleted = info["deleted_record_ordinals"]
if (scope["issue_id"] != table.metadata["issue"]
        or scope["asset_id"] != table.metadata["asset_id"]
        or info["csv"]["sha256"] != table.sha256 or info["csv"]["size"] != len(body)
        or info["preservation"]["record_order"] != "physical"
        or info["preservation"]["deleted_records"] != "included"
        or n != counts["exported_records"] or n != info["csv"]["records"]
        or n != info["header"]["record_count"]
        or len(deleted) != counts["deleted_records"] or deleted != sorted(set(deleted))
        or any(type(i) is not int or not 1 <= i <= n for i in deleted)):
    raise ValueError("Check scope, contents and physical counts")
columns = [field["name"] for field in info["fields"]]
rows = csv.reader(StringIO(body.decode("utf-8"), newline=""), strict=True)
if len(columns) != counts["fields"] or next(rows, None) != columns:
    raise ValueError("Different columns")
seen = 0
for seen, row in enumerate(rows, 1):
    if len(row) != len(columns) or seen > n:
        raise ValueError("Unexpected table shape")
if seen != n:
    raise ValueError("Missing records")
print(scope["member"], info["encoding"]["effective"], seen, deleted)
print(table.metadata["source_sha256"], info["source"]["sha256"])
```

The first digest on the last line identifies the source delivery. Match it to `source.sha256` on the report's form. The second identifies the DBF itself. For an archive these have different subjects. Compare the printed member to `source_dbf`. A failed read, missing companion or unexplained mismatch stops the check. `reader.read` checks the actual bytes and can use a retained copy for a historical selection or a missing current path. A conflicting current file requires investigation.

The managed route includes deleted records in physical order. If the printed list is `[2]` for three rows, the second **data record** carries the deletion flag. Count CSV records after the header, allowing for quoted line breaks. A CSV alone omits that flag. Inspect the field types, widths, decimals and effective source encoding. The default is `cp866`, with possible overrides by form, issue and member. The CSV itself uses UTF-8. Character fields lose trailing space and NUL padding. Numeric, date and logical tokens lose such padding at both ends. Preserve a token like `0003.40`, a blank and a published zero separately. This check neither recreates the DBF bytes nor qualifies a whole issue for import.

## 5. What can another reader receive?

For the April example, the following counts assume one eligible issue with two tables, both available, and no exports from May.

| Question | Where to look | April example |
| --- | --- | --- |
| Which primary files can I open by current path? | `run.downloads()` inside the reader | Two CSV paths for a successful or partial run, if still current |
| What did the technical group contain? | `run.technical_refs` | Two CSV references and two companion references |
| What would a replay archive contain? | The verified group plus `dbf_collection_report.json` | Five files |
| Which original bytes were kept? | `run.original_refs` and the matching source identities | Count separately |

An older result can have readable content in section 4 even when the current path lookup fails. For an archive, `save_originals` asks for the source archive and `save_dbf` for the selected DBFs inside it. Both default to false. In a managed request `keep_source_archives=True` also asks to save originals. For a direct DBF, both retention requests can refer to the same file. A low-level conversion can use another deletion policy and does not by itself establish managed retention.

Only for a separately authorised export, open the matching run inside the reader and use `with reader.export_zip(run) as offer:`. The archive at `offer.path` is temporary. Keep the reader and offer open for the authorised use. Omitting both `mode` and `goal` selects replay for this task. It requires a matching snapshot, successful or partial outcome, confirmed report and matching technical inventory. Originals are separate. A missing report blocks this route. Preparing an archive proves nothing about receipt.

An authorised recipient using `space.import_dbf_technical(folder)` needs a writable receiving space and a separate extracted directory, outside the space and not its ancestor. Keep the report at its root and the exported names unambiguous. Import can change the receiving catalogue. A missing report or inconsistent exported count can stop it. Other problems can affect individual issues or leave unclaimed files. Check the returned outcome, `manifest["findings"]`, `manifest["transfer"]` and `manifest["source_coverage"]`. In the four-DBF example the recipient can accept one of one processed issues and both exported tables, with a complete transfer and partial source coverage. May remains missing.

## 6. Why can a banking calculation decline the pair?

Check these conditions before asking for a new calculation.

1. **Which input is needed?** Existing analytical records can take precedence. When a rebuild or missing records lead to a technical lookup, match the form, issue, source revision and policy. The banking lookup can ask for the default policy. A conversion using a different issue policy can be readable under its saved run yet absent from that lookup. Compare the reported overrides as well as the actual decoding of one table.
2. **Is one complete build available?** The lookup requires every CSV and companion from that build, matching inventory, source and physical evidence. A changed member can raise an error. Replacing a missing companion with one from an earlier build invalidates the association.
3. **Can the reader restore the physical records?** It needs all physical rows, order and deletion flags. Its size checks reject a CSV above 512 MiB or a companion above 64 MiB. Preliminary count checks allow at most 5,000,000 records, 2,048 fields and 50,000,000 field positions. Actual geometry and other checks still apply.
4. **Can the form use them?** Restoration recovers field descriptions, record positions and tokens with their flags. The form still needs the required tables, fields, periods and interpretation before it can produce a figure.

For example, one field named `X` gives a two-byte CSV header including the line ending. With 2,097,152 records of 255 ASCII letters each, no quotes and one LF per record, the CSV occupies 2 + 2,097,152 × 256 = 536,870,914 bytes. This is two bytes above the restoration limit. The staged converter's default CSV ceiling of 64 GiB would allow that size alone. It cannot guarantee that a later reader can restore the result.

## Related reading

[Check a saved banking form](../08-Recipient-verification/01-Current-banking-form-results.md) to investigate missing subjects, dates and workbook revisions after interpretation.
