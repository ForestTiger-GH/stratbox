# Current reference readers in Python

**Keep the evidence from the call that produced the answer.** A second read can establish what is installed now. It cannot fill a gap in the history of the first call.

This guide covers the packaged bank, OKVED2 and geography resources in Stratbox `26.1229.1437`. It describes the local Python functions and the files examined with this version. Use a stable installation with Python 3.11 or later. The table examples need pandas and the bank workbook needs an Excel reader such as openpyxl. Follow §§1–3 together. The activity and geography examples stand alone. No source download or write to a data space is needed.

## Contents

1. Identify a file and its family before comparing two readings.
2. Collect evidence while checking a bank registration.
3. Diagnose a missing, repeated or rejected receipt.
4. Read activity codes and check the two companion files.
5. Distinguish a territory, a name rule and a display row.

## 1. Which file and which definition?

A **role** names one file within a family. The bank family contains the official workbook, a table of aliases and two selection tables. To find the declared workbook and check its actual contents in one installation, start here.

```python
from stratbox.shared.reference.assets import (
    ReferenceError, load_reference, qualified_reference_use,
)

bank_package = "stratbox.shared.reference.banks"
bank_files = load_reference(bank_package)
official = bank_files.asset("official_xlsx")
print(official.path, official.publisher, official.identity)
print(bank_files.snapshot_identity, bank_files.reference.published_at)
bank_files.validate_all()
```

The first call checks the family definition. The last call reads each file marked required and checks its byte count and SHA-256 digest. It supplies no record of a calculation. All four files in this bank definition are required. If you need only the official table, the reader in §2 checks that file directly. A missing selection file can stop the full check while that table remains readable.

| Compare | Meaning of equality |
| --- | --- |
| `official.identity` | Same declared workbook digest and byte count. Check the actual file before relying on the declaration. |
| `bank_files.snapshot_identity` | Same identity for the normalized description of the family, including companion file identities and recorded provenance. |
| A parsed value | The selected output agrees. Other rows, inputs or rules may differ. |

The snapshot covers the recognized fields in a fixed order. Reordering the list of files leaves it unchanged. Changing only the declared curator of the alias table can change it even if every file stays identical. The three families here have no top-level publication date. Treat the publisher's date, the effective period of the row and the time of the read as separate questions.

For a full comparison of this edition expect four bank files, three activity files and four geography files in addition to the three definitions. All eleven payloads are marked required. A check of the four historical bank digests and three activity digests leaves geography outside that comparison. For geography the basic definition check requires the alias role. Check the territory, transition and regional display files as well. A fresh import can read display data before an alias lookup. Even with all four files intact, [check the applicable territory and date](#5-geography-and-reporting-rows).

## 2. Why can a bank appear in a lookup and still be ambiguous?

Start with the registration number as text. Use `resolve_bank_entity` for identification. Pass a new list for the operation. This example continues from §1 and uses a repeated number in the examined workbook.

```python
from stratbox.shared.reference.banks import registry as banks

entity_reads = []
answer = banks.resolve_bank_entity("128", inputs=entity_reads)
print(answer.status, answer.subject)
evidence = qualified_reference_use(
    entity_reads, package=bank_package, role="official_xlsx"
)
print(evidence.identity, evidence.snapshot_identity)
```

The receipt in `entity_reads` records the verified workbook read. The second call checks that receipt against the currently installed family and reads the workbook bytes again. It adds nothing to the list. A successful check is compatible with **ambiguous**.

- A unique match gives `matched` and a subject in `cbr.bank.registration`. Keep the namespace and text identifier together.
- Zero matches gives `unmatched`. Check the spelling of the key, the issue and the coverage of the file.
- More than one gives `ambiguous` with no subject. Preserve the alternatives before interpreting the result.

The resolver requires a nonblank string. A terminal `.0` on a string of digits is removed, so `"128.0"` selects the same rows. Leading zeros in text survive this step. Keep the original value. Reject missing-value markers such as `"nan"` and `"none"` before asking for a match, since these can become an empty key.

To see the competing rows, make a **separate** inspection. Compare its basis with the first read before treating it as an explanation.

```python
inspection_reads = []
frame = banks.read_official_registry(inputs=inspection_reads)
inspection = qualified_reference_use(
    inspection_reads, package=bank_package, role="official_xlsx"
)
if inspection != evidence:
    raise ValueError("Reference changed between readings")
repeated = frame.loc[frame["regn"].duplicated(keep=False)]
print(repeated[["regn", "bank_name"]])
```

The examined workbook contains 1,884 data rows and 1,882 distinct registration numbers. Keys `128` and `1439` occur twice each. In each pair the stored fields agree except for the sequence number. That still leaves two rows. The cause of the repetition is unknown. A different edition warrants a new count.

### Name and profile lookups

`banks.lookup("128")` can display the first matching profile row when the full read succeeds. The profile keeps the official rows, adds names, flags and legacy ordering, and depends on all four roles. The field `is_canonical` reflects selection under the local policy. Treat it as a membership flag.

`banks.resolve_registered_bank(name, inputs=name_reads)` with a fresh `name_reads = []` checks the alias policy. Its `match_kind` can be `exact`, `alias` or `unmatched`. Even an exact name match gives no registration decision. If the task is only to prepare a display string, `banks.normalize_registered_bank(name)` uses that same alias file.

## 3. Why was a receipt rejected?

When the caller passes a list in `inputs`, a successful byte check appends a receipt **before parsing**. The official reader checks for `cregnum` and `bnk_name` after opening the workbook. If either column is missing, the caller can still have a receipt. Keep the error with that list. A list alone cannot show whether a usable table or calculation followed.

For a failed check, inspect `exc.code` and `exc.context` on a caught `ReferenceError`. A dependency or parser can raise its own exception. Preserve that failure too.

| Symptom | Check and next step |
| --- | --- |
| `reference.manifest_missing` or `reference.manifest_invalid` | Confirm the package, its declaration and any reported condition. Use an intact copy of the intended edition. |
| `reference.role_undeclared` or `reference.asset_missing` | Distinguish a role absent from the definition from a declared file absent on disk. Check the selected family. |
| `reference.asset_integrity_mismatch` | Compare expected and actual sizes and digests. Preserve the discrepancy. That read adds no receipt. |
| `reference.receipt_cardinality` | Check `actual_count` for the exact source ID. Reconstruct the boundaries of the calls before attempting a new read. |
| `reference.receipt_unqualified` | Check `mismatched_fields`. Compare role, file identity, family basis, media type and inline availability. A changed companion declaration can explain a different `content_basis`. |
| `reference.banks_invalid` | Check `condition`. A registration argument, official columns and a conflicting alias require different remedies. |

To examine the list, compare `[(item.source_id, item.role, item.content_basis) for item in entity_reads]` with the call you recorded. The source ID for the official bank table is `reference.banks:official_xlsx`. The ID for an unrelated workbook contributes zero matches. One correct and one inconsistent entry with the official ID give two matches. The count check precedes the field comparison.

Suppose you read the official table into `inspection_reads` as in §2, then call `banks.read(inputs=inspection_reads)` for the profile using the **same list**. Two successful calls give five entries. The workbook occurs twice. Each of `aliases`, `default_selection` and `legacy_selection` occurs once and can still qualify separately. Keep both readings. Dropping one entry to satisfy the count could hide a second attempt.

The receipt holds identities, even when availability says `inline`. A successful comparison checks consistency against the installed definition. It cannot authenticate who supplied the list. It cannot reproduce lost bytes. Preserve the actual edition, the list, the result and the link to the operation separately. If files changed while the readers were loading them, preserve both bases and mark the comparison unresolved. Several calls can reload the definition. For a fresh inquiry, start with a consistent package and a fresh list.

## 4. Reading OKVED2 codes and companions

Keep the leading zero. For example, `"01"` identifies a class, and `"01.1"` is a more detailed code. To collect evidence, use the data reader and select the rows from that result. The convenience function `activities.lookup("01")` returns the first matching row or `None` and takes no receipt list.

```python
from stratbox.shared.reference.okved2 import registry as activities
from stratbox.shared.reference.assets import qualified_reference_use

activity_package = "stratbox.shared.reference.okved2"
class_reads = []
codes = activities.read(inputs=class_reads)
classes = codes.loc[codes["code"].str.fullmatch(r"[0-9]{2}")]
print(classes.loc[classes["code"] == "01", ["section", "code", "name"]])
used = qualified_reference_use(class_reads, package=activity_package, role="data")
print(used.reference_id, used.identity.sha256, used.snapshot_identity.sha256)
```

The packaged data use CP1251 and semicolon separation. Respect quotes, since some names contain semicolons. In the examined file, trimming codes and setting aside 21 section rows with a blank code leaves 3,022 distinct codes. Of these, 88 have exactly two digits. SORS can also infer the class prefix from a descendant if the exact row is missing. All 88 prefixes here have an exact row. A count of 88 on another edition would still leave the individual codes and names to check.

### A receipt but no usable columns

`activities.read_meta()` and `activities.read_structure()` accept separate `inputs` lists. They use the same encoding and separator as the main data. Compare the actual headers before using their results.

| File role | In the examined file |
| --- | --- |
| `meta` | Comma-separated fields `property` and `value` |
| `structure` | Four comma-separated fields, including two description fields with their languages reversed relative to the headings. The file is UTF-8. |

Neither companion contains a semicolon. Retrying after a parser error can skip lines while preserving the original settings. Check the returned columns and text before quoting metadata. If the interpretation fails, keep the verified bytes and leave that conclusion open. The main data read can succeed independently.

A classification code defines no particular publication grouping by itself. For the two meanings of `PUBLISHED_OTHER`, see [the saved SORS comparison](../08-Recipient-verification/02-Current-SORS-records.md#two-meanings-of-other).

## 5. Geography and reporting rows

Choose the question first. Importing the geography package itself loads the `regional` display data. On a fresh import, a problem with that file can prevent even a name lookup. A running process can still have an earlier display table in memory. Keep the installation stable across all comparisons.

```python
from stratbox.shared.reference.geography import registry as geography
from stratbox.shared.reference.geography import registry_digest

rules, family_digest = geography.read_rules()
territories = geography.read_territories()
print(family_digest, registry_digest())
print(territories.reference_id, territories.coverage.status)
print([(r.source_id, r.role) for r in territories.lineage])
```

- **Name rule.** The rules come from `aliases`. The accompanying digest covers the family. The reader returns no list of individual reads. A match can depend on source, date, kind, namespace, code and perimeter.
- **Administrative membership.** The dataset `reference.geography.territories` carries two receipts for `territories` and `transitions` from the family `reference.geography.names`. Its coverage is `partial`. Call `territories.resolve(namespace, code, as_of=day)` with text keys and a Python `date`. Both validity endpoints are inclusive. A return of `None` can reflect this limited subset. The chain returned by `territories.ancestors(namespace, code, as_of=day)` starts with the unit itself. A missing link raises `geography.hierarchy_gap`. Stop before adding amounts along a broken chain.
- **Display.** `registry_digest()` covers the loaded regional JSON. A reporting row includes a perimeter. Two positions can describe the same territory with different coverage. Check the row and its perimeter before adding amounts. A display parent alone gives no authority to count its children again.

## Related reading

- [Saved SORS records](../08-Recipient-verification/02-Current-SORS-records.md#classifier-evidence-in-a-saved-table) explain how to compare the three saved classifier fields with the optional local check in §4.
- [Banking form results](../08-Recipient-verification/01-Current-banking-form-results.md) distinguish the requested subject from the observed subjects of a managed calculation.
