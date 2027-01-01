# Which Universe rows can you use?

**Count the positions you asked for, then explain each result.** Two sources can confirm one number. Two different numbers at the same position can leave you with no resolved value. Even an intact CSV can omit a required position.

This guide covers the Python library at `9340d34e`, Stratbox `26.1229.1437`. Start with an existing local data space, a published Universe snapshot and permission to read the entire selection and its supporting information. For each required position record the entity, measure, definition, period, perimeter, dimensions, unit, scale and permitted origin. Decide which edition was available for your use. A snapshot can retain rejected material for inspection. Apply the [intended Universe admission conditions](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/03-Harmonised-Universe-editions.md) separately.

## Contents

1. Choose the access path.
2. Count observations, values and gaps.
3. Check what the filters really select.
4. Finish a read or resume a page.
5. Check the CSV and its evidence.
6. Obtain a file from an idle space.

## 1. Which space can you open?

Import `DataSpace` from `stratbox.sdk`. Here `root` is the approved local data root, `sid` the exact Universe snapshot ID and `q` a dictionary of query options. Check the library [source edition](../01-Discovery-and-preparation/05-Current-library-copy.md) before relying on these calls.

- For an existing authorized writer session `space`, take `u = space.universe`. If opening one is permitted, use `with DataSpace.open(root, create=False, mode="offline", network="offline") as space:`. This still opens a writer, takes the space lock, runs recovery and can record routes. Use the calls below inside the session.
- For a CSV from an idle space without opening a writer, use the [transfer reader](#6-how-can-i-obtain-a-file-without-opening-a-writer). It has a query export path. The direct calls on `u` require the first route.

For the first route take `pin = u.snapshot(sid).pin`. Compare its space, snapshot, content and basis identities, kind and scope with the evidence for the intended edition. If you already have the agreed pin, use that pin for the read. A newly obtained pin alone cannot tell you what another reader saw. Keep it with the original question.

The read checks the published content and manifest and, for a derivation, its integration parent. Stop on missing or changed evidence. On `universe.pin_mismatch` compare the saved pin, scope, space and any expected content digest. Switching to a recent ID changes the question. A small page can still require verification of the full snapshot.

## 2. Why do the counts differ?

Suppose exactly one position is in scope. In the first integration two observations report 7. A second integration contains both and another reporting 8. All three map to the same position. Assume no recorded gaps.

| Inspect each integration separately | 7, 7 | 7, 7, 8 |
| --- | ---: | ---: |
| Source observations from `u.observations(sid)` | 2 | 3 |
| Default contribution rows in `u.slice(pin)` | 2 | 3 |
| Version rows in `u.slice(pin, {"projection": "facts"})` | 1 | 2 |
| Resolved rows from `u.facts(sid)` | 1 | 0 |
| Competing rows from `u.conflicts(sid)` | 0 | 2 |
| Contested positions in `u.snapshot(sid).conflicts` | 0 | 1 |
| Evidence rows from `u.evidence(sid, fact_id)` | 2 | 3 |

Read `fact_id` from a version row. Match each evidence value to its source, immutable key, row ordinal and file digest. The first integration supports one value of 7. With two versions in the second, all three mapped contributions carry `conflict`. Counting votes or adding their amounts would give a false answer. A reported zero can also be one of the rivals. Keep the arguments straight. The direct iterators here take the ID string. A slice accepts the full pin.

An `unmapped` contribution keeps the observation and restriction. Inspect the reason and the original fields. A `missing` row records an unmet expectation. It can coexist with a conflict if no resolved value met that expectation. One resolved match can satisfy a broad expectation. A position omitted from the expectations may have no gap row at all. Both slice projections can append recorded gaps. Reconcile against your own list, including required positions absent from every result.

For a derivation, either projection returns calculated rows with status `derived`, terms and parent references before any gaps. Use `u.evidence(sid, fact_id)` for the parent inputs. The integration counts above apply only to integrations.

## 3. Which extra rows can enter?

For a first inspection of accepted versions in a known regional scope, take `q = {"entities": ["central"], "projection": "facts", "statuses": ["accepted"], "scope": "regional"}`. Use the real identifiers for your edition. This example leaves measures and dates unrestricted. Use it only when the full resulting selection is permitted. For a completeness check inspect the authorized exceptions as well.

| Option | Effect on the selection |
| --- | --- |
| `entities`, `measures`, `statuses` | Each list or tuple accepts up to 2,048 distinct nonempty strings of up to 1,024 characters. Order is normalized. An empty list removes that restriction. Use a separate decision for an empty request. |
| `period_from`, `period_to` | Use dates such as `2026-03-31`. Compare start on or after the lower bound and end on or before the upper bound, wherever supplied. Mere overlap fails. A missing required endpoint also fails. |
| `scope` | A supplied nonempty scope must match the snapshot. It cannot grant access. |
| `projection` | Default `contributions` or `facts`. On an integration use the former to inspect mapping failures. |
| `conflicts` | Default `include` retains rivals for status filtering. `exclude` drops them and cannot be combined with a request for status `conflict`. `reject` can stop the whole read with `universe.slice_conflict`. |
| `statuses` | Choose among `accepted`, `conflict`, `unmapped`, `missing` and `derived`. This filter runs **after** the conflict rule. |

Requesting North with loans and South with deposits through two lists also admits North with deposits and South with loans. A conflict at either extra pair can block even page one under `reject`, including for an accepted-only request. A conflict outside the entity, measure or period selection does not have that effect. Use separate exact requests for the two pairs if permitted. Each still admits all matching dimensions. If a pair contains two currencies and only one may be read, stop here. This query has no currency predicate. Filtering after exposure comes too late.

A gap recorded with a start and no end can disappear when you set `period_to`. A contribution with no mapped entity can disappear under `entities`. Recheck the exceptions within your authority or mark the position unresolved. Before [calculating a quarter](02-Selected-quarter-calculation.md#1-prepare-the-question-and-its-support), establish that the exact endpoints, cumulative bases and available revisions agree.

## 4. How do I resume a page?

1. Take `page = u.slice(pin, q)`. Check `space_id`, `snapshot_id`, `content_sha256`, `basis`, `scope` and the normalized `query`. Inspect `page.rows`. Save the incoming cursor, proof and `page.next_cursor` with that checked portion.
2. If the next cursor is nonempty, use `page = u.slice(pin, q, cursor=page.next_cursor)`. Repeat until it is empty. The page size defaults to 256 and accepts 1 through 2,000. The sum of encoded row sizes also has an 8 MiB limit. A short page may have a continuation. A first row too large can raise `universe.page_limit`.
3. After interruption resume from the last portion actually kept and checked. A cursor past a lost page skips its rows. If the prefix is uncertain, restart from the beginning and reconcile duplicates before combining anything. Changing the pin or even `page_size` can give `universe.cursor_invalid`. Restart each distinct selection with its own first page.

For a single pass, consume `u.iter_slice(pin, q)` in the session. It streams the selection in one read view. It has no page continuation. A failed iteration can leave an incomplete prefix. For a managed `operation.universe.slice` the returned page value has session lifetime. A saved run record alone cannot substitute for the rows. In every case compare the final membership with your independent list.

## 5. What can the CSV prove?

`u.export_query(pin, q, columns=("entity", "value"))` returns UTF-8 CSV bytes for the selection across all pages. In the first example, with entity `central` in scope `regional`, the header `entity,value` and row `central,7` each end with one line feed. Together they occupy 23 bytes. A `max_bytes` of 22 gives `universe.export_limit`. The default is 64 MiB and the direct call allows 1 byte through 512 MiB. A header alone can be a successful export of no rows.

Adding an absent second entity to the request can give those same 23 bytes. Keep the pin, parsed request, expected positions, exceptions, ordered column names and the measured file identity together. For another reader, include enough evidence to reproduce the meaning and account for every position.

- The default columns are `snapshot_id`, `fact_id`, `entity`, `measure`, `period_kind`, `period_start`, `period_end`, `perimeter`, `unit`, `measure_kind`, `scale`, `value`, `status` and `restriction`.
- You can also select `key`, `ordinal`, `source`, `sha256`, `observation`, `dimensions`, `parents`, `terms` and `reason`. Use a nonempty list or tuple of distinct allowed names. `path` fails with `universe.columns_invalid`. A field absent from a row can print as an empty cell. Include `status` and the evidence appropriate to each kind of row. Preserve decimal text and scale before importing into a spreadsheet.

## 6. How can I obtain a file without opening a writer?

Use `with DataSpace.read_only(root) as reader:` on an existing idle space. Check `reader.space_id`. If busy, wait for the owner to finish. On `space.recovery_required`, refer the space to its authorized maintainer. Leave lock and catalog files in place.

1. In that context set `frozen = reader.freeze(sid, mode="query", query=q, columns=("entity", "value", "status"))`. Use the **string ID**. The optional catalog argument on opening the reader does not pick the Universe edition. Keep `recursive=True` and `include_coverage=False` without a goal. To rename the single member supply a portable name such as `filename="regional.csv"` at freeze time. The default is `query.csv`.
2. Verify `frozen.members`, `frozen.size` and `frozen.digest` against the requested transfer and any earlier evidence. This route generates the CSV with a limit of 64 MiB or the smaller transfer byte limit. It does not take a caller's full Universe pin. If you need independent confirmation of the original content, obtain it before relying on this transfer. A generated CSV has no attached source files.
3. Use `with reader.export_files(frozen) as offer:` or `with reader.export_zip(frozen) as offer:`. The selection is generated again and compared. Keep the same space and pass the frozen object without restating the query options. A changed question needs a new selection. The ZIP contains the selected CSV. Check the [file or ZIP consumption rules](../06-Edition-and-delivery/03-Current-register-panel-and-file-offers.md#4-finish-reading-a-file-offer).
4. Consume `offer.chunks()` to successful exhaustion into an authorized temporary destination **inside** the offer context. Verify the destination against the payload identity in `offer.identities` before using the copy. A ZIP has its own identity. Check its member against the intended CSV separately. The offer uses temporary storage outside the data root and can expire during use. Discard an incomplete copy. A staged path can disappear on close. A frozen selection, complete read and acknowledgement from a recipient are three different results.
