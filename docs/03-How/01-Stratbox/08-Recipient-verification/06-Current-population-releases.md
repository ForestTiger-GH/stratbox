# Which population release supplied this figure?

**Start with the exact year, channel and table.** A bulletin for 2024 can supply both a stock on 1 January 2024 and the annual mean for 2023. A saved regional book can show that January stock at 31 December 2023. These three dates can be consistent.

This guide covers a recipient using an existing local `DataSpace` in Stratbox `26.1229.1437` at `9340d34e`. It distinguishes local selection, a saved choice, the [regional product](../06-Edition-and-delivery/04-Current-regional-period-books.md#5-trace-a-value-or-a-gap) and a [Universe snapshot](../04-Integration-and-calculation/05-Current-Universe-reads.md#2-why-do-the-counts-differ). An inventory answer alone cannot establish what the publisher had made public by a deadline.

## Contents

1. Recover the issue and the requested table.
2. Inspect the available local materials.
3. Diagnose a cutoff or a competing issue.
4. Save the choice and check it again.
5. Check a copied table.
6. Explain a difference in a book or in Universe.

## 1. Which year and table?

For a January stock use its year. For an annual mean use the following issue year. The local rules cover bulletins from 2012 through 2024, operational January estimates from 2020 through 2025 and regional means in the 2018 through 2024 bulletins. Check actual availability within that range.

| Example file | Issue | Role | Channel |
| --- | --- | --- | --- |
| `2024-01-01_POPULATION.csv` | 2024 | `regions` | Bulletin |
| `2024-01-01_POPULATION-MUN-OP.csv` | 2024 | `municipalities` | Operational |
| `2024-01-01_POPULATION-LOC.csv` | 2024 | `localities` | Bulletin |
| `2023_POPULATION-AVG.csv` | 2024 | `averages` | Bulletin |

The optional `-OP` comes last on a stock, including a region stock. No operational mean is available. Two source rows can even carry the same native code and label. Keep the issue, row and perimeter until both memberships are clear. If you have only a year and a label, recover the source channel, role, measured period and territorial scope before matching values.

## 2. What is available locally?

With an open space named `space`, inspect a single issue. Use the two series IDs below. The corresponding publication feeds serve monitoring.

```python
bulletin = "rosstat.population_municipalities"
estimate = "rosstat.population_operational"
request = dict(issues=("2024",), channels=(bulletin, estimate),
               roles=("regions",))
choice, = space.select_population(**request)
print(choice.issue, choice.target, choice.digest, choice.reason)
print(choice.restriction, choice.alternatives)
if not choice.restriction:
    print(choice.evidence())
    for ref in choice.records_refs:
        print(ref.member, ref.key, ref.sha256)
```

Omitting issues enumerates the inventory. Asking for an absent year explicitly can return `missing`. The regional selector above requires a group containing regions. To require the previous year's mean as well, request `roles=("regions", "averages")` from the bulletin. With no role filter, success can describe just one table. A filter can also return additional members. Inspect what came back.

The selector chooses a source first. For that source it considers builds containing every required role together and checks the greatest revision and build among those candidates. A newer region-only build can answer the first request while an older joint build answers the second. A failing check on the chosen group can leave `records_required` or raise a validation error. Do not combine a stock and a mean from separate builds to simulate a successful joint selection.

For a restricted choice, stop before reading `records_refs` or calling `evidence()`. A successful catalogue and receipt check still leaves the bodies to verify. For a qualified region reference use `space.read(choice.regions_ref)` when permitted to open it. Keep a file or integrity error with the exact selected key.

## 3. Why did the choice change?

For an as-of question add `known_at` for receipt and `published_by` for publication to the request. Use a date such as `"2024-05-31"` for the whole UTC day or a timestamp with an explicit offset for an instant. Equality passes. The selector also treats a date-only event as the end of that day. A comparison with noon cannot establish the true hour of release.

The selector checks receipt before publication. Assume both limits are 31 May, one eligible March estimate and no other available release.

| Bulletin evidence | What the local selector does |
| --- | --- |
| Received in September, publication unknown | Excludes the bulletin at the receipt check and considers the estimate |
| Receipt unknown, published in September | Stops on the unknown receipt and reports `availability_unknown` |
| Received in April, publication unknown | Reports `availability_unknown` at the second check |
| Both in April, table absent | Prefers the bulletin and reports `records_required` |

In the second row, September publication already rules out a May release. Record that fact separately from the selector's outcome. Ordinary capture supplies a receipt by default. Check for an explicitly empty receipt on supplied evidence. A copied file's arrival time cannot prove its earlier availability.

A bulletin normally takes priority. `alternatives` lists digests that passed the requested times. It can omit the very candidate that blocked the answer. Inspect the original and record inventories for both channels, for example `space.inventory(bulletin, role="originals", issue="2024")`. Check the original's `received_at` and `published_on` or `publication_date`. A related record cannot fill in a missing date on an original present in the inventory.

For `revision_conflict`, identify the intended source material. A separate request can specify `channels=(bulletin,)` and `revisions={"2024": digest}` with the exact eligible source digest. It can select that material despite uncertainty about another revision. `pin_unavailable` here means the requested digest could not be selected. A new operational-only request answers a separate question. Keep `unsupported_layout` visible even if another channel has a usable file.

## 4. Can I recover the same selection?

Pinning writes a snapshot and repeats selection. Use an authorized writable space and proceed only after the inspection succeeded. Keep the original request, both clock limits, the channel list and the observed evidence outside the snapshot as part of the decision record.

```python
inspected = [(ref.key, ref.sha256) for ref in choice.records_refs]
pin = space.pin_population(**request)
saved, = space.select_population(pinned=pin, preview=True)
observed = [(ref.key, ref.sha256) for ref in saved.records_refs]
if (saved.target, saved.digest, observed) != (choice.target, choice.digest, inspected):
    raise ValueError("Selection changed before pinning")
```

Compare alternatives separately if they mattered. The saved decision contains the members and alternatives. It omits the original cutoff arguments. A mismatch leaves a newly written snapshot to identify separately. It cannot certify the earlier inspection.

Keep the pin in its original space. Preview checks inventory and membership. For a full replay use `space.select_population(pinned=pin)`. It verifies the saved bodies and may materialize files. Even a narrower year request can encounter a damaged member in another saved year. A population pin is distinct from a regional product snapshot.

Leave out fresh cutoffs and revision overrides on replay. A restriction to channels excluding a saved member can invalidate the snapshot. Replay checks the saved group and receipt. Fresh selection additionally checks the current method and reader. A replay failure calls for recovery of the original evidence. Selecting again can give a different revision.

## 5. What can I establish from a copy?

For a detached set, `space.import_population_records(directory)` writes to the space. The directory must end in `russia/authorities/rosstat/population-municipalities`. Use regular files without symlinks in the path. Review all top-level CSV names first. The reader groups by channel and issue. A bad body in a later group can leave an earlier group published. Inspect the inventory before retrying.

Expect UTF-8 comma-separated data with `region,total,urban,rural`. Insert `municipality` or `locality` after `region` for the corresponding detail. Keep keys unique and use the exact regional labels. Limits include 96 MiB per file, 500,000 data rows and thirteen digits per nonempty person count. Use unsigned whole numbers without grouping or padding.

Regional total and urban are required. Rural zero is a number. An empty field carries no count. Compare all three components when present and inspect findings even on a structurally complete table. Read a CSV locator as a position in the copy. A detached group can have a local digest and no original. Neither that identifier nor the filename supplies a publisher workbook, its release time or an original cell.

## 6. Which figure reached the product?

- **Regional book.** Trace the exact region member from the product's saved inputs. Compare warnings and rejected records. The population calendar starts with issue 2020 and runs through the cutoff year. Its ordinary regional selection does not apply the two historical clocks above. A known bulletin can suppress the operational estimate even before a usable bulletin table exists. Check the actual channel behind the reporting family. The summary of population choices can omit a role-specific build.
- **December close.** In the compact region path, follow column B of the selected CSV to the total in persons. The source date stays 1 January. The reporting position is the preceding 31 December. A component mismatch can produce a parse error in the book. Never add nested municipal rows to the regional total.
- **Universe.** The population model maps regional subjects. Count the supplied observations separately from mapped facts. With 87 fully qualified regions, three components give 261 stock facts. Adding three supported means per region gives 522. Three additional detail rows can add nine observations without adding facts. Strict integration can then refuse the larger input. Recheck the exact selected tables before interpreting a change in count.

For a percentage in the same book, use [the industrial index checks](07-Current-industrial-index-readings.md).
