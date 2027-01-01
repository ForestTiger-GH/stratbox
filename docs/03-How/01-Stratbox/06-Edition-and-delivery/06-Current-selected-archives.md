# Which requested files reached the ZIP?

**A confirmed ZIP can still be missing an issue, a DBF table or a whole source.** Identify the function that produced the file. Check its report against the original request before counting the members. An extra entry can document a failure.

This guide covers four Python examples in the Stratbox `26.1229.1437` source tree at `9340d34e`. It assumes the same library, authorized local access to the request, report, evidence and output, and a known delivery destination. The procedures below review an existing result. They require no new collection. The [managed DBF task](../02-Collection-and-decoding/01-Current-DBF-conversions.md) uses different names and can withhold an entire group.

## Contents

1. Identify the producer and its promise.
2. Count the requested form and date combinations.
3. Match each physical table to two files.
4. Look inside a collection of originals.
5. Recover the result of a rolling collection.

## 1. Identify the producer and its promise

| Function | What to find | Evidence outside the named ZIP |
| --- | --- | --- |
| `export_forms_once` in `selective_form_exports.py` | CSV and preservation evidence for each selected DBF. No task manifest. | Returned or printed query, selection basis, selected forms and dates, export list, archive and delivery identities. Keep the requested member names too. |
| `export_dbf_batch` in `tasks/dbf_exports.py` | `task-manifest.json`, a manifest per coordinate, and files for successful conversions. | Final archive identity, location, member list and delivery result in the return value. |
| `archive_original_sources` in `tasks/originals.py` | `manifest.json` and numbered ZIPs for sources with packaged originals. | The original expected issue and asset pairs, outer assessment, retained reference and receipt, plus any named delivery receipt. |
| `collect_once` in `selective_originals.py` | Ordered workbook files with four-digit positions. | Selection identity, source observations, reuse decision, archive identity, path and delivery effect in the returned or printed report. |

If all you have is a file, inventory its exact names first. Ask for the originating request, including the scope, filter and replacement choice. An unlisted source can be outside the request, absent from the observed index or lost during collection. The saved bytes alone cannot decide which.

## 2. Count the requested form and date combinations

Use one row per requested form. The short code `999` and `form-0409999` identify the same asset. Use distinct normalized choices. The first example rejects duplicate query tokens. The batch removes duplicates before asking. Check the original format preference order across ZIP, RAR and direct DBF.

Suppose two invented forms have the following observed inventory.

| Form | 1 April | 1 June |
| --- | --- | --- |
| 999 | Two DBFs | One DBF |
| 998 | One DBF | No observed issue |

An **exact list** of these dates and forms requests four combinations. The single-pass exporter requires all four. In the batch, `missing_policy='reject'` can stop before receiving the originals. With `eligible`, the fourth combination can have its own `not_observed` manifest. The date alone gives no basis to declare a late publisher.

A **date window** in the batch uses the three observed combinations. The two dates in `selected_issue_dates` are their union. Read `selection_scope`, `date_window`, `unobserved_forms`, `selection_missing`, `selection_not_observed` and `selection_ambiguous` in the root. A form absent throughout can appear only in the request and gap evidence, without a dated manifest. With all three observed issues successful here the window can report `complete` with `source_completeness='observed_only'` and `publisher_calendar_claimed=false`.

Assume all four observed DBFs convert. Each contributes two members. Add one manifest per coordinate and one root. The complete window has **12** entries. The exact eligible result has **13** and remains partial. The additional entry explains the missing June issue for 998.

## 3. Match each physical table to two files

For each observed issue, reconstruct the required physical names from the original inventory and filter. The batch selects all DBFs. The single-pass exporter applies the same optional exact names to every selected archive. For a direct DBF, a supplied list must contain just the exact leaf of its locator. Keep the names in a reusable sequence. Use the actual member path, including any inner directory.

For example, find both of these under the same form and issue.

- `form-0409999/2026-04-01/part/A.DBF.csv`
- `form-0409999/2026-04-01/part/A.DBF.preservation.json`

Compare the two byte digests with `csv_sha256` and `evidence_sha256` for that export. Check the original DBF identity inside the evidence, the CSV identity it names, the encoding and its scope, physical row order and deleted row positions. Read codes and decimal text such as `001` and `0001.20` before a spreadsheet changes them. A blank is different from zero. The first command line defaults to caller-selected `cp866`. Both its command line and the batch include deleted rows. Inspect the explicit policy on a direct function call.

The two `receipt_ids` identify retention effects. Check confirmation against both references in the original evidence store. The outer `delivery_effect_id` answers a different question. Match the delivered bytes to `archive_sha256`, the names to `archive_members` and the path to `output`. The two helpers require complete assessment of the physical archive and confirmed delivery before returning normally.

In the batch compare each coordinate's `manifest.json` with its entry in `outcomes`. Check `observed_dbf_members` when present, successful names and failures. With `failure_policy='record'`, a damaged DBF can leave its readable sibling in the ZIP. A coordinate can even say `partial` with zero successful exports after member errors. A failure before conversion can give `failed`. With `reject`, an exception can follow earlier retention. Check existing originals and representations before retrying.

Check limits separately. The batch's `max_coordinates` defaults to 5,000 and also constrains selection. The single-pass query uses 10,000. A large listing can exceed the query bound before filtering. The export bound defaults to 500 DBFs and accepts 1 through 5,000. Each group is checked against prior successes before conversion. A single issue can exceed the remaining allowance. The default outer byte limit is 8 GiB. The batch uses create-only delivery. The single-pass replacement option binds the existing destination identity observed during that pass.

A preserved table still needs a financial interpretation. For a supplied banking original, [check the supported forms, dates and subjects](../08-Recipient-verification/01-Current-banking-form-results.md#did-the-example-receive-every-original).

## 4. Look inside a collection of originals

Start with the 1–100 distinct requests in caller order. For each numbered source ZIP, expect one `original` for a fixed URL, or compare the exact requested issue and asset pairs for an indexed source. The latter use a sanitized issue, two underscores and a sanitized asset. Two pairs producing one safe name cannot be distinguished. The helper rejects that request.

If the caller wanted April A and June B, a query formed from the distinct dates and assets can also encounter April B. Only the two original pairs count. For a supplied fixed original, verify the `identified_supplied_original` entrance. It still passes through identification and retention.

Read each row of `sources` in the outer manifest. Compare `preserved`, `failures`, `selection_evidence`, the inner archive digest where present and actual contents. With continuation enabled, one source can produce a partial ZIP and another a complete one. Both numbered ZIPs and the root can be present while `successful_source_count` is one of two and `goal_status` is partial. A branch can also retain individual files and fail to produce its ZIP. A conflict can prevent acquisition altogether.

Check the returned outer assessment and retention receipt. A named destination is optional. Only a separate delivery receipt addresses that copy. Continuation applies to specified branch errors. A bad request, an invalid name inventory or a failed outer operation can still terminate the call.

## 5. Recover the result of a rolling collection

For `collect_once`, match the 1–200 ordered source IDs to rolling fixed-URL workbook series. Compare each reported source ID, observed status, size and digest to its numbered member. This example accepts inspected XLS, XLSX and XLSB files. A qualified response with status 304 can preserve a previous body. The caller still made a new observation. A prior acquisition proof needs its original accepted authority and corresponding retained material. A wildcard `Vary` precludes that shortcut.

Read `archive_reused` separately. The archive comparison includes the ordered members, names and packing parameters. The first source anchors the lookup. A different second workbook or a changed order can force another ZIP. The availability check also compares provider scope. Even on reuse, the example requests the named file. The replacement option uses the observed identity when the existing bytes differ.

The example checks indexed state before collection, after observation and **after named delivery**. Each check must reach its captured journal position and fit a complete read within 10,000. The default advancement allowance is 100 pages of 1,000 per check. A late failure can suppress the printed report after a successful copy.

Keep the original workspace, source state, journal and effect history together. If the report is missing, [locate the original result](../07-Monitoring-and-recovery/02-Current-retained-result-checks.md#1-find-the-original-result) and [check the exact delivery effect](../07-Monitoring-and-recovery/02-Current-retained-result-checks.md#6-did-the-named-file-reach-its-destination). Compare the present file independently with the intended archive. If either the intended bytes or the transition remain uncertain, preserve the current file and resolve that uncertainty before requesting replacement.
