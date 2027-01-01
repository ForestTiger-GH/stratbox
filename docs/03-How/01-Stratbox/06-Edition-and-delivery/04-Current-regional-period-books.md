# Check a managed regional edition

**Three workbooks can be the complete download of a partial result.** Check the profile, period, assessment and saved members before using a number. For a missing reply, start with §6. For a number that looks like zero, start with §5.

This guide describes the standard managed period profiles of `regional_mart` in Stratbox 26.1229.1437. It follows the library source. The examples describe expected behavior under stated assumptions. They carry no assurance about an installation, actual data or a recipient.

## Contents

1. Choose the calculation
2. Review a closed month
3. Read a refusal and decide whether to accept gaps
4. Reopen the exact result
5. Trace a value or a gap
6. Recover after a lost reply
7. Check what leaves in a ZIP

## 1. Choose the calculation

Use the task on a managed `DataSpace`. Each book has a contents sheet in addition to the following measure sheets. Counts in the final column are planned positions **across the three books** for a November 2026 close with a December 2026 information date.

| Profile | Monthly | Quarterly | Annual | Required positions |
| --- | ---: | ---: | ---: | ---: |
| `ru-core` | 80 | 80 | 80 | 886,021 |
| `ru-core-escrow` adds project finance | 90 | 90 | 90 | 931,113 |
| `ru-macro` also adds industry | 92 | 90 | 91 | 947,337 |

The core covers credit, funding, legal entities, population and small and medium enterprises. The last profile is the default for a fresh selection. It still produces **three regional books**. To obtain the additional national book from selected records see [country series in both workbooks](../04-Integration-and-calculation/01-Current-quarterly-workflows.md#5-country-series-in-both-workbooks).

Check [which task the catalogue describes](../01-Discovery-and-preparation/02-Current-analytical-task-catalogue.md#4-distinguish-the-regional-pilot-from-a-period-edition). The [pilot](01-Current-product-editions.md) can give the same three filenames with a much narrower selection including offices. The [register panel](03-Current-register-panel-and-file-offers.md) answers a separate request for a table. Neither its CSV nor the pilot index identifies a period edition.

## 2. Review a closed month

Assume `space` is an already open, authorized, writable local `DataSpace` in offline mode with standard products and no automatic handoff. The only usable material is a valid `regional-archive/2026-12-01_1-YUR.csv` beneath its root. Assume one recognized country row with three reported legal register counts, including the liquidation field. Keep the directory stable. The example requires no new publisher access.

```python
options = dict(profile="ru-core", as_of="2026-12-17",
               date_to="2026-11-30", prepare="local", allow_partial=False)
plan = space.prepare("regional_mart", **options)
review = space.preflight(plan)
print(review.summary())
for item in review.gaps:
    print(item.target, item.issue, item.action, item.reason)
```

Preparation fixes intent in this session. The space supplies the root. The period profiles have no territory selector. Review can inspect the archive and identify missing inputs before admission. A pinned review can check references without verifying every body. Even a closed review leaves selection conflicts, calculation and publication to check. Submit the **plan** for this task. A named goal review has a different execution contract. Prepare again after a session change or an amendment.

| Check | Expected interpretation |
| --- | --- |
| Information date | Without an explicit date or pin the library uses the calendar date at UTC+03. A retrospective request can use an industry archive later than the display end but earlier than the information month. The date alone cannot establish when a rolling source was known. |
| Last column | A closed month end between 31 December 2019 and 31 December 2199. The preceding month end is the default. On 17 December the current December close is inadmissible. |
| Opening comparison | Either permitted start, 31 December 2019 or 1 January 2020, keeps 31 December 2019 in all three books. Earlier 2019 months can contribute to an opening sum. |
| Through November 2026 | Expect 84 monthly, 28 quarterly and seven annual columns. The last two books end in September 2026 and December 2025 respectively. |
| Register date | The legal return of 1 December supplies the November close. A small enterprise return dated 10 November could also supply that close. Preserve both actual dates. |

A local selection can admit files, restore retained material and write records. The supported register archive checks competing deliveries by target and date. Different bytes for one such delivery can stop the import. The default preparation policy is `missing`. A separate network-enabled request can limit attempts to unique active targets. This leaves locally available evidence and the planned denominator in place. Omit `network_targets` on a local request or a pin.

## 3. Read a refusal and decide whether to accept gaps

Continue only if intake and local writes are authorized, including a possible refusal. A call that raises before returning a result needs the checks in §6.

```python
result = space.run(plan)
m = result.manifest
print(result.run_id, result.snapshot_id, result.outcome, m["scope"])
print(m["input_snapshot"], m["settings"])
print(m["metrics"]["assessment"], m["metrics"]["acquisition"])
print(result.downloads())
```

Expect three values in the November column and a **failed** strict request with partial coverage, no product references and no downloads. No November column exists in the other two books. Here the three values describe the calculation. The books have yet to be issued. The source selection can already be saved.

| Assessment | Execution and scope |
| --- | --- |
| Empty, no numeric values | Failed, no edition even if gaps are allowed |
| Partial, including a case with only supplementary numbers | Failed under strict handling. With permission, partial in a separate scope such as `ru-core-partial` |
| Complete | Succeeded under the profile name |

Read `assessment["reasons"]` in the printed assessment. Numeric values can coexist with no required positions, missing positions, absent sources, failed acquisition for a required source or rejected material. Inspect `acquisition` for policy, available targets, denials, pauses and fallback. An available target can also have a failed attempt. The manifest's `missing` maps missing sources to intake locations. A single missing source can affect many cells. A warning alone can change the notice on the contents page.

Partial permission defaults to true. If and only if use of a partial edition is acceptable, review a **new request** with the same input selection. The example uses the strict result above. Its result snapshot has no product from which to recover that selection.

```python
partial_plan = space.prepare("regional_mart", snapshot_id=m["input_snapshot"],
                             allow_partial=True)
print(space.preflight(partial_plan).summary())
```

After reviewing that choice, authorize the second local run separately.

```python
accepted = space.run(partial_plan)
print(accepted.run_id, accepted.snapshot_id, accepted.outcome)
print(accepted.manifest["scope"], accepted.manifest["input_snapshot"])
print(accepted.downloads())
```

Expect `partial`, `ru-core-partial` and three paths. A later strict refusal leaves this edition intact. The pin keeps the registry, profile, calendar and record selection. It also carries earlier failures and rejections. Adding a local archive, changing the dates or changing profile requires a fresh selection. If more evidence has arrived, choose explicitly between reproducing the old question and asking it again.

## 4. Reopen the exact result

Keep the space identity, task, run ID, result snapshot, input snapshot, settings, scope, outcome and ordered member identities when you first accept a result. The following comparison keeps them in memory for illustration. To check a past run use expectations retained at acceptance, independently of the files you are checking now.

```python
def inventory(run):
    return [(r.role, r.prefix, r.build, r.member, r.key, r.size, r.sha256)
            for r in run.selection]

def identity(run):
    doc = run.manifest
    return (doc["space_id"], run.run_id, run.snapshot_id, doc["input_snapshot"],
            dict(doc["settings"]), doc["scope"], dict(doc["outcome"]), inventory(run))

expected = identity(accepted)
saved = space.open_result("regional_mart", accepted.run_id)
if identity(saved) != expected:
    raise ValueError("Different regional result")
print(saved.downloads())
print(saved.files(role="metadata"))
```

`space.saved_runs("regional_mart")` lists successful runs only. A partial run missing from this list can still open by exact ID. Opening verifies the receipt, inventory, assignments and members. A display path may now resolve to a historical copy. Keep the key and content identity. A changed visible copy is a conflict even when retained bytes survive.

| Look here | Expected for an issued standard edition |
| --- | --- |
| `saved.records_refs` | Selected records. These can be intermediates in the result. |
| `saved.product_refs` | Seven distinct members belonging to one prefix and build |
| `saved.downloads()` | Three primary XLSX paths in monthly, quarterly and annual order |
| Metadata | `regional-mart-index.json`, `coverage.json`, `observations.jsonl.gz` |
| Marker | `COMMITTED.json` identifies the index by name and digest |

Metadata can live separately from the visible books. First check the member sizes and available memory. `space.read(ref)` verifies length and digest and reads a whole file into memory. For the small example allow room for the decoded documents as well. If a body exceeds your allowance, stop before reading it. In the example below, first inspect `[(r.member, r.size) for r in saved.product_refs]`.

```python
import json

refs = {r.member: r for r in saved.product_refs}
if (len(refs) != 7 or len(saved.product_refs) != 7
        or len({(r.prefix, r.build) for r in refs.values()}) != 1):
    raise ValueError("Different regional group")
name = "regional-mart-index.json"
marker = json.loads(space.read(refs["COMMITTED.json"]))
index = json.loads(space.read(refs[name]))
report = json.loads(space.read(refs["coverage.json"]))
members = set(index["workbooks"].values()) | {"coverage.json", "observations.jsonl.gz"}
if (len(members) != 5 or set(refs) != members | {name, "COMMITTED.json"}
        or marker != {"index": name, "sha256": refs[name].sha256}
        or index["sha256"] != {key: refs[key].sha256 for key in members}
        or index["input_snapshot"] != saved.manifest["input_snapshot"]
        or index["outcome"] != saved.manifest["outcome"]):
    raise ValueError("Regional evidence differs")
print(index["profile"], index["scope"], index["axes"])
print(report["assessment"], report["rejected"], report["unresolved"])
```

Check the registry digest against `saved.manifest["settings"]["registry_sha256"]`. Compare the axes with §2 and each ordered measure list with the question you agreed to answer. The internal checks compare the plan, inventory, content identities and decision from supplied coverage. They do not reconstruct every publisher return or rederive the entire expected calendar from first principles.

## 5. Trace a value or a gap

Expand a group on the contents sheet. A links to the detail, B gives the unit, C the publisher, D the source link, E the latest numeric date, F the satisfied and planned counts, G the gaps. Read the detail title and unit in rows 3 and 4, dates from C6, territories in B and the country from row 7. The publisher link gives context. The exact input comes from the edition evidence.

1. Choose `monthly`, `quarterly` or `annual`. Match the sheet name to `name` in `index["measures"][role]`. Take its `metric_id`. Resolve the territory and perimeter against the registry identified by the index. Keep the full close date.
2. In `report["coverage"][role][metric_id]` check `required = satisfied + missing` and `observed + calculated = satisfied + supplementary`. Observed includes structural zeros. Compare `latest`, `latest_in_scope`, `last_direct` and `source_date`. A supplementary number can advance the first date while leaving the second unchanged.
3. With a separate limit for expanded data, inspect the gzip observation ledger as UTF-8 JSON lines. Match frequency, metric, `row_id` and `period`. For a derived quarter or year follow `inputs` and `missing` to the underlying dates. An industrial cumulative source has frequency `year_to_date`. Support can precede the visible opening.
4. For a source row use its zero-based `source_index` in `index["sources"]`. Compare target, issue, key and digest with the retained record. Read `source_date`, `coordinate`, `status`, `raw`, `method` and `value` together. Keep the decimal digits and native scale. Check qualifications before reuse.
5. For a blank, check the interval, territory, application dates and input statuses, then look for unresolved geography, rejections and warnings. An entirely absent interval can have no ledger line. This delivery has no separate per-position gap file. Leave the cause open if those checks cannot distinguish it.

**Check the example from §2.** Look for exactly three November country lines in the ledger, each with a different `fns.1yur.` measure and a 1 December source date. Follow the three coordinates back to their separate fields on the same row. The three roles require 624,851, 208,627 and 52,543 positions. Three satisfied monthly positions leave 624,848 there, and 886,018 overall. A shift to December would remove all three from this horizon. A one-day shift of the issue itself could make the file ineligible instead.

For a December close, [identify the selected January stock](../08-Recipient-verification/06-Current-population-releases.md#6-which-figure-reached-the-product). For an industrial index, [trace the comparison and the publication limit](../08-Recipient-verification/07-Current-industrial-index-readings.md#4-where-did-the-reading-go).

**Why a count can mislead.** Of 103 display rows, the first 96 form the common panel. Population uses 87 subject rows at December closes. Through November 2026 each book has 87 × 7 = 609 planned population positions. Six full closes supply only 522. The reviewed January series through 2025 leaves the December 2025 opportunity open. A reported country population cannot remove those 87 gaps. The two alternative perimeter pairs each count once for the register and project finance measures where both qualify. The two amounts retain their own rows. District rates use only eight districts.

**Why zero can mislead.** In a separate example take three comparable monthly increments for `credit.corp.issued.total` of 120, 180 and 138 million rubles. The quarter contains 438 million, scaled once to 0.438 billion. Whole billions can display as zero. A reported February zero gives 258 million. Missing February prevents the sum. A March closing debt can still be present. Even when a publisher reports cumulative amounts the regional issuance sum needs the individual monthly increments. The legal register liquidation field has a different rule. Its closing observation preserves the publisher's unspecified accumulation basis. Adding three such reports would invent a flow.

Later issues of the same target can replace earlier evidence, even with a blank. A pending correction can block fallback. For a dispute over precision or eligibility return to the exact record. Different decimals can share a spreadsheet representation. Check the source scale before comparing the displayed number with a national counterpart.

## 6. Recover after a lost reply

| Evidence at hand | Action and limit |
| --- | --- |
| Exact run ID | Use §4 first. Check `manifest.get("reused_from")` before assigning the publication metrics to this run. Reuse can produce a fresh receipt over earlier members. |
| Known scope and build, no run receipt | For the example use `space.open_edition("regional_mart", "ru-core-partial", edition=expected_build)` with the independently recorded build. Compare all seven identities, input, registry, profile and outcome. Publication can precede the run receipt. |
| Scope alone | Omitting the build finds the latest edition of that exact scope. Treat it as a candidate. It cannot identify the interrupted attempt by itself. |
| Verified input pin and permission for a new run | Review the pinned plan in §3. Matching committed members can be recovered without staging the books again. Inspect `metrics["publication"]` for staged, committed, readable and recovered, and check for reuse. |
| Only a verified published result snapshot | A new `regional_mart` request with that `snapshot_id` can recover the single input selection from its product. Set the intended partial policy again. Reopening the old receipt remains a separate action. |
| Unknown attempt or conflicting bytes | Preserve the available identities and discrepancies. Reconcile retained members and any separately recorded transfer before authorizing a retry. A folder name is insufficient. |

An interruption can leave admitted inputs alone. Cancellation before a new publication does not erase older products. Replay requires compatible retained records and can still write to local storage. A run in a space with a configured handoff has an additional boundary after local execution. Check that transfer separately. Automatic selection there excludes partial wiki products.

For a separate direct transfer with a journal and attempt ID, [distinguish an inquiry from an operation that can send files](../../06-Plugins/02-Binding-and-use/01-Current-recipient-transfers.md#1-which-operation-is-allowed).

## 7. Check what leaves in a ZIP

For a permitted temporary export in the same open space, the following example measures the stream and discards the bytes. It creates no recipient copy. Allow temporary storage and check export limits first.

```python
from hashlib import sha256

with space.export_zip(saved, mode="edition", include_coverage=True) as offer:
    h = sha256()
    size = 0
    for block in offer.chunks():
        h.update(block)
        size += len(block)
    if (size, h.hexdigest()) != (offer.size, offer.sha256):
        raise ValueError("Different ZIP stream")
    print(offer.state, offer.consumed)
```

Expect three books and `coverage.json` inside one ZIP. Without the attachment expect just the books. Four entries here still omit the national workbook, observation ledger, index and marker. Preserve the partial classification when using this export.

The default 3,600 seconds start before preparation. Exhaust the iterator so the final length and digest checks run. Breaking on the last block can leave consumption unrecorded. Expect `consumed` inside the context after a successful complete read. Closing, cancellation, expiry or interruption can remove the temporary files. Reopen the verified result for a new offer if permitted. Confirm any actual receipt at its destination separately.
