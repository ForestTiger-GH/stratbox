# Current SORS records for regional credit

**To check an earlier figure, reopen the saved edition with a reference from that edition.** Looking up the same date can give you a correction. Running the calculation again can create a new result even with the same settings.

This guide covers the six local `cbr.sors` tables of corporate debt by region and OKVED2 economic activity in Stratbox `26.1229.1437`, SDK revision `e082529b`. It assumes an available Python library, read permission and access to the original data space. The examples inspect derived records. They require neither the original workbooks nor a solver run.

For a workbook with `Crosswalk_Facts` or a conditional result, [check the scenarios and the limits they support](05-Current-SORS-crosswalks.md). The six tables below answer a separate question.

## Contents

1. Open a cited edition or deliberately choose the current one.
2. Decide whether to verify one table or six.
3. Compare two results with matching execution labels.
4. Check whether a balance is available for a particular activity.
5. Interpret a zero, a point and a publication value.
6. Recover after a lost reply without starting another calculation.

## 1. Opening a cited edition

Start with the exact issue date in `YYYY-MM-DD` form. From the original saved result take any one of its `references`, including a JSON companion. Keep its `space_id`, immutable `key` and `sha256`, and the corresponding table's `edition`. Keep the original root or a way to locate that same data space. The path displayed in `relative_path` may now lead to a different edition.

For example, the following function checks an earlier citation using those saved fields. Supply the trusted values from the original record. It returns all six tables unless you specify a table name.

```python
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical import sors

def read_citation(root, issue, space_id, key, member_sha256, edition, *, table=None):
    with DataSpace.read_only(root) as reader:
        if reader.space_id != space_id:
            raise ValueError("Different data space")
        ref = reader.member(key)
        if ref.sha256 != member_sha256:
            raise ValueError("Different member")
        result = sors.reopen(reader, issue=issue, reference=ref, table=table)
        if any(t.edition != edition for t in result.tables.values()):
            raise ValueError("Different result")
        return result
```

If you still have the original `FileRef`, pass it directly as `reference` in the same space. The reader checks the reference against the registered edition. A reference for a different date, space or kind of records cannot identify the requested result.

For an intentionally **current** reading of one table, supply the existing `root` and the desired `issue`.

```python
with DataSpace.read_only(root) as reader:
    latest = sors.reopen(reader, issue=issue, table="overdue.source_fx")
```

This lookup requires exactly one current `debt-total.csv` in the SORS group for that issue, even for an overdue balance. If it cannot find one, expect `sors.current_edition_required`. The current local selection says nothing about a later correction still with the publisher.

Both examples need an idle, consistent space. If it is busy, wait for the owner to finish. If recovery is required, ask the authorized operator to resolve it. A regular `DataSpace.open` can recover local state even in offline mode with `create=False`. Stop on an unresolved citation. A successful current lookup cannot recover the missing historical link.

## 2. One table or the entire edition?

| Stock on the issue date | Ruble category | Foreign currency and precious metals | All categories |
| --- | --- | --- | --- |
| Debt including overdue balances | `debt.rub` | `debt.source_fx` | `debt.total` |
| Overdue debt | `overdue.rub` | `overdue.source_fx` | `overdue.total` |

Each table has a CSV and a JSON companion that describes its types, coverage, identities and meaning. Replace the dot and underscore in a table name with hyphens to get the member stem. For instance, `overdue.source_fx` uses `overdue-source-fx.csv` and `overdue-source-fx.json`.

- With `table="overdue.source_fx"`, the result has **one** entry in `tables` and **twelve** entries in `references`. The lookup checks the full membership against the catalogue and receipt, then reads and decodes the chosen pair.
- Omit `table` to read all twelve files, reconstruct all six tables and check their shared meaning. Use this for a comparison across metrics. To expand a previous limited read, pass a reference from that read so that a later correction cannot move the comparison.

Suppose the catalogue and receipt are intact, but the current `debt-rub.csv` contains different bytes. The limited overdue lookup can still succeed. The complete read will encounter the conflict. Damage to the selected JSON can defeat both. An incomplete receipt defeats the group check before either reading can establish a balance.

For a historical member the reader uses the retained object. A missing current copy with a separate display name can also be read from its retained object. A conflicting existing current copy fails verification when read. Preserve the affected key and error. The read-only path leaves repair to the owner.

A `sors.record_limit` refusal can arise above 128 MiB for one CSV or 8 MiB plus 256 bytes for one JSON companion. The writer also limits its inner descriptor to 8 MiB. Smaller files still have to pass decoding and identity checks. Even a single-table request decodes the whole table. Allow memory for the reconstructed rows.

## 3. Matching execution labels

For a returned table `t`, start with `t.issue`, `t.table` and `t.edition`. Then compare these fields in `t.semantics`.

| Field | What the comparison covers |
| --- | --- |
| `dataset_id` | The issue and the source series and byte digests in the manifest |
| `strict_model_id` | Required sources, interpreted tables, territories, classes, classifier, rules and strict model settings |
| `execution_run_id` | The strict model, deterministic and optimization settings, point tolerance and package version |
| `inputs` | Each resolved input's role, series, original digest and size |
| `result` | Evidence for the retained calculation, also used as `t.edition` |

The first three are short labels. Two calculations with identical settings can share all three. The saved calculation also contains an audit table with its creation time. A different creation time can change the result evidence while every balance stays the same. Equal amounts alone cannot identify an edition. Equal execution labels cannot count attempts.

For this derived group `ref.metadata["source_sha256"]` refers to the **calculation result**. Compare original digests in `inputs` by role. Compare `ref.sha256` for one file. Use the space, exact member key and group receipt for the saved edition. Keep separate evidence for which attempt delivered it and when a recipient had access.

### Classifier evidence in a saved table

To compare two saved results, take these three values from each table. This step uses the returned table alone.

```python
def classifier_fields(t):
    return tuple(t.semantics[field] for field in (
        "classifier", "classifier_sha256", "classifier_snapshot"
    ))
```

The first field identifies the family, here `reference.okved2`. The next identifies the bytes of its `data` file by digest. The third identifies the normalized family definition, including declarations for `meta` and `structure`. Look here even when the source workbook vector agrees.

If the family and data match and only the snapshot differs among these three fields, a changed companion declaration is one possible explanation. The strict model includes the classification evidence. A different family basis can change its label even with identical main data. Compare the original definitions to identify what changed. Without them the cause remains open.

Opening the saved result checks the stored group and selected tables. It does not repeat the original classification read. If you also have a local installation, compare the tuple above with the three fields printed by [the OKVED2 reader](../02-Collection-and-decoding/02-Current-reference-readers.md#4-reading-okved2-codes-and-companions). Agreement supports a present match to the recorded evidence. It cannot date an installation or identify a particular attempt.

## 4. Coverage of a region and activity

All six tables describe the `CORPORATE_TOTAL` portfolio. Amounts are stocks in **millions of rubles** (`unit="RUB"`, `scale=1000000`). For example, 12 in `overdue.source_fx` is 12 million rubles in the foreign currency and precious metals category. The overdue amount is already included in debt. Adding it again counts it twice. Adding stocks across dates does not measure new loans.

Use both codes from the relevant classifier and geographical coverage for the issue. This example expects a successful read containing the requested table. Supply the exact code values as stored, preserving leading zeros.

```python
def inspect_cell(result, name, region_code, class_code):
    t = result.tables[name]
    matches = [r for r in t.rows if r["region_code"] == region_code
               and r["class_code"] == class_code]
    if len(matches) != 1:
        raise ValueError("Check region, class and edition")
    row = matches[0]
    return t.coverage.complete, len(t.coverage.unavailable), row
```

Check the returned row's `period`, region and class names, `metric`, `portfolio_scope` and `value_status`. Compare the expected population with `t.semantics["regions"]` and `t.semantics["classes"]`. A code outside the population differs from an unresolved balance inside it.

The `full` scope accounts for every combination in this population. For two regions and three classes there are six rows. Five accepted values and one unavailable value give six rows, one unavailable key and `coverage.complete == False`. The coverage lists contain identifiers. Find the affected coordinates in the rows. For a subtotal that needs all six, withhold the full subtotal even if the five known balances happen to add to zero.

The recorded controls are `source_vector`, `fixed_point` and `feasibility`. They concern the inputs and calculation. A reader still needs to check the required cells and their evidence. This profile qualifies the records for analysis. Further use as model inputs or release to others requires a separate basis.

### Two meanings of Other

When comparing the class rows with a published subtotal, first check its level. In the category table built for this version, the same label `PUBLISHED_OTHER` has two memberships.

| Level | Classes in Other | Count |
| --- | --- | --- |
| National, by class | 80, 84, 87, 88, 96, 97, 98, 99 | 8 |
| Federal district, by section | All classes in sections N, O, Q, S, T and U, covering the national eight plus 77, 78, 79, 81, 82, 86, 94 and 95 | 16 |

For example, class 86 has its own national line and falls in the district residual. Class 87 falls in both residuals. With exact amounts, complete disjoint districts, the same portfolio, metric and date, and these assignments, the sum of district residuals includes the extra eight classes. To compare it with national Other, add their national balances to national Other first. If one balance is missing, the full comparison needs more evidence. Allow separately for publication rounding.

A further check applies when inspecting the calculation that maps traditional activities to OKVED2. Its district residual takes the complement of the section codes observed across the corporate district input grid. Compare those codes with A through M, P and R. If they differ, rebuild the membership from the actual grid. Replacing P with Q throughout would keep the number of named sections unchanged but add 85 and remove 86, 87 and 88 from the residual. This illustrates the membership rule alone. A saved list of 88 classes cannot establish which sections appeared in that grid.

If you also have the interpreted source bundle for the calculation, the following check compares the two district memberships. It reports added and removed **classes** relative to the table above. It cannot check omissions confined to a single district.

```python
def district_changes(bundle):
    grid = bundle.federal_district_okved2_grid
    observed = set(grid["activity_code"].astype(str)) - {"PUBLISHED_OTHER"}
    declared = set("ABCDEFGHIJKLMPR")
    classes = bundle.okved2_classes_grid
    def other(sections):
        outside = ~classes["section_code"].astype(str).isin(sections)
        return set(classes.loc[outside, "class_code"].astype(str))
    expected, actual = other(declared), other(observed)
    return sorted(actual - expected), sorted(expected - actual)
```

For the P to Q substitution the result is `(["85"], ["86", "87", "88"])`. For an unexpected change, check the section labels for each district and metric before using a subtotal. Keep the saved figures and the evidence of the difference together.

## 5. Zero, point or unavailable?

Read the status before copying the number. For these records `value` equals the stored `published_value`. The word “published” in this field does not establish that the publisher reported that particular cell.

| Row | Interpretation |
| --- | --- |
| `unavailable`, `publication_status="UNKNOWN"`, `value_precision="NONE"` | No accepted amount. Preserve the missing value, even if `is_estimate` is false. |
| `derived`, `publication_status="EXACT"`, `value_precision="PUBLISHED"` | An accepted reconstruction with no separate point. Inspect the bounds and assumptions. |
| `derived`, `publication_status="EXACT"`, `value_precision="EXACT"` | The method also supplies a point in `exact_value`. Check the method's tolerance before asserting uniqueness. |

At step one, a nonnegative amount from 0 inclusive to 0.5 exclusive rounds to zero under the model's nearest-step rule. This includes 0.4 million. A row can have `is_zero_at_published_precision=True` and `is_exact_zero=False`. The second flag requires a stored point equal to zero. A missing amount supports neither claim. Check both `lower_bound` and `upper_bound` with their `_attained` flags. A null endpoint with the corresponding `_unbounded` flag means that side has no finite bound.

A second trap concerns a **fractional point**. Suppose a strict interval has both ends equal to 5.8 million, the reporting step is one million and the method accepts that point without a conflicting fact. The interval calculation obtains a point of 5.8 and a rounded representative of 6. The promotion of this point passes 5.8 to the field called `published_value`. If retained through this route, the row carries 5.8. Report the stored number and state any separate rounding convention used to display 6.

An interval with both endpoints attained can qualify as a numerical point if its width is within the tolerance. With tolerance 0.000001, the interval from 5.4999998 to 5.5000002 is narrow enough, yet it crosses the step boundary. Its ends round to different whole millions. These are examples of the rules, without evidence that either interval occurred in an actual issue.

Read `evidence_method`, `assumption_tier`, `fact_id` and `proof_ids` in the same edition. Tier 0 includes strict inferences. Tier 1 can depend on inheritance through partitions. Tiers 2, 3 and 4 can depend respectively on a rounding optimum, preference or selection. A selection among possibilities cannot establish that the published constraints forced that value. Keep the method and assumptions with the figure.

## 6. Recovery after a lost reply

First check the result using §1. With only the date you can establish what is current locally. If evidence tying that result to the original attempt is missing, leave the attempt unresolved. Preserve the issue, known references, last reply and diagnostics before considering any further operation.

| SDK call | Effect and required distinction |
| --- | --- |
| `sors.reopen` | Read saved result tables. Use the read-only example for this inquiry. |
| `sors.input_snapshot` | Get the last accepted input selection for an issue and publication step, or an empty string if none is recorded. |
| `sors.reopen_inputs` | Reconstruct the validated input bundle from an exact `snapshot_id` or the accepted input selection. |
| `sors.retain_inputs` | Save qualified native worksheet groups and publish their complete selection. This can change the input available to a later calculation. |
| `sors.retain` | Publish an existing qualified calculation as six result tables without solving again. |
| `sors.restore` | Run the calculation. The default `save=True` also requests publication. With `save=False` the solver still runs and this call returns tables without saved references. |

The result-only reader in §1 suffices for `reopen`. Use a separately authorized regular data space for the other workflows. The input selection requires ten source roles, potentially several sheets per role, and shared checks. Match the issue and the positive publication step, which defaults to 1.0 in the input helpers. The model can add observation bindings after the worksheets are admitted. Compare evidence at the same stage. An input snapshot ID cannot identify the derived edition. For a new calculation choose supplied datasets or a snapshot. Supplying both causes `sors.ambiguous_inputs`.

For an input write, `expected_snapshot` refers to the expected candidate and defaults to the empty string. The accepted selection and the last candidate can differ. On a stale expectation the input helper can return the existing selection if the current candidate is also accepted, the complete metadata match and the snapshot loads successfully. On `records.stale_generation`, reconcile the change before any new request. This special return gives no assurance about an earlier **result** publication. A second calculation or write would need its own reason and permission.

### What did the standalone SORS example prove?

The source example `cbr_sors_restoration.py` takes either a map of local workbooks by role or a retained input. With a saved strict result it looks for the underlying source bundle. The example requests a new calculation even in its resume mode. Use `sors.reopen` for the six saved tables in this guide.

The source gate expects ten required roles for one reporting date. The historical comparison `01_05_D` is optional and, when nonempty, has its own 576-row check. Compare each required manifest count with its own publication.

| Publication | Rows | Publication | Rows |
| --- | ---: | --- | ---: |
| `01_05_A` | 14,976 | `01_11_F` | 486 |
| `01_02_A` | 156 | `01_11_I` | 486 |
| `01_02_C` | 486 | `01_12_A` | 256 |
| `01_03_C` | 256 | `01_13_F` | 576 |
| `01_11` | 12 | `01_13_I` | 576 |

The ten sum to 18,266. Move one row from `01_11_F` to `01_11_I`. Both counts fail even though the sum stays fixed. The model also checks source identities, date, publication step, geography, classifier, portfolio scopes, duplicate coordinates and consistency of the reported amounts. A passing count cannot certify a numerical reconstruction.

A successful check of the command's help covers argument handling. A controlled bundle with one row per required role is expected to fail source validation. A separate numerical exercise starts after that check. A further exercise can begin with an already computed strict result and check a conditional crosswalk and workbook. These successes can coexist with rejection of the original inputs.

For an actual successful strict calculation the example writes `sors-strict.json` before the optional crosswalk. It then writes `sors-view.json` before `sors.xlsx`. If a later step fails, the new strict result can sit beside an older workbook in a reused folder. Check the original request, selected inputs, calculation and view evidence separately. The three names cannot establish that the six managed tables were published.

## Related reading

- [Current work counts](../05-Execution-and-evidence/01-Current-work-accounting.md) explain how the SDK reports work and reuse.
- [Current banking form results](01-Current-banking-form-results.md) cover the separate managed task for individual banks and groups.
- [Quarterly calculations](../04-Integration-and-calculation/01-Current-quarterly-workflows.md) explain when subtraction can recover a flow from cumulative amounts.
