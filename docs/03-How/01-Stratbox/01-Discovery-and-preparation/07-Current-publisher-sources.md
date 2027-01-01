# Finding a publisher source in the current SDK

**An empty result for a publisher can mean that you searched only series.** In the standard catalogue J.P. Morgan has one monitoring feed and no series. Rosstat has both kinds, yet all nine of its entries fall beyond the first page when you include feeds.

This current guide covers the Python SDK in Stratbox `26.1229.1437` at revision `9340d34e`. Use a local copy with the standard catalogue. The examples inspect declarations without fetching a publication, running a task or creating a subscription. For a known name see the [source identifier index](08-Current-source-identifiers.md).

## Contents

1. Choose between a domain, series, feed, action and task.
2. Recover the full list and explain a missing publisher.
3. Select an exact set and keep its order.
4. Check what the selected source can support.

## 1. Which name do I have?

A **domain** groups a publisher's declarations. A **series** describes a logical statistical table. A **feed** is a publication entry listed in its own right. Some series share a feed. Others carry their publication rules inside the series. Counting separately listed feeds gives neither the number of tables nor the number of source files.

| Name in hand | Start here |
| --- | --- |
| `russia` or `world` | `box.domains.list(group=...)` lists active domains in the publisher group. |
| `cbr` | `box.sources.page(domain_id="cbr", include_feeds=True)` looks inside one domain. |
| `cbr.reporting_forms.f101` | `box.sources.describe(...)` describes the series and its declared actions. |
| `cbr.reporting_forms.publications` | The same lookup describes the shared feed. |
| `operation.series.extract_any` | [Look up the action](01-Current-action-discovery.md) and check it against the chosen target. |
| `banking_forms` | [Inspect the analytical task](02-Current-analytical-task-catalogue.md) and its own selection rules. |

The groups follow the publisher. A source about Russia can belong to `world`. An active addition without a registered group appears in the unfiltered domain list only. An unknown group raises `catalog.unknown_domain_group`. A valid group with no active publishers returns an empty tuple.

## 2. Where did the last publisher go?

Use one open box and one snapshot. The following reads all pages and retains the IDs for inspection.

```python
from stratbox.sdk import StrategyBox

with StrategyBox() as box:
    snap = box.snapshot
    names = []
    offset = 0
    while True:
        page = box.sources.page(snapshot=snap, include_feeds=True,
                                offset=offset)
        names.extend(entry.id for entry in page.entries)
        print(page.offset, len(page.entries), page.total, page.next_offset)
        if page.next_offset is None:
            break
        offset = page.next_offset
    print(snap.identity, len(set(names)))
    print(box.domains.list(group="world"))
    print(box.publications.feeds(group="world"))
```

With this standard selection expect `0 100 109 100`, then `100 9 109 None`. Sorted by identifier, the first page ends at `moex.trading_results`. The second contains all nine Rosstat entries. Without `include_feeds=True` the same call gives 98 series on one page. The two world lists have one entry each, `jpmorgan` and `jpmorgan.global_research`.

| Domain | Series | Separate feeds | Monitoring feeds within that count |
| --- | ---: | ---: | ---: |
| `cbr` | 65 | 1 | 0 |
| `domrf` | 0 | 1 | 1 |
| `fns` | 2 | 0 | 0 |
| `frank_rg` | 14 | 1 | 0 |
| `jpmorgan` | 0 | 1 | 1 |
| `mineconomy` | 0 | 1 | 1 |
| `minfin` | 13 | 0 | 0 |
| `moex` | 0 | 1 | 1 |
| `rosstat` | 4 | 5 | 0 |

`box.sources.list()` returns entries alone and defaults to 200. `page()` defaults to 100 and returns the total and next offset. Both accept integer limits from 1 to 200 and a nonnegative integer offset. A page at or beyond the total can be empty. Use the returned continuation and restart at zero after a change of scope.

A text query searches the identifier by substring ignoring case. Try `query="MORTGAGE"` for identifiers containing that word. It cannot find a source by words present only in its title. Use `domain_id="frank_rg"` for the supplied reports even though the series names begin with `frg.`. An unknown domain raises `selection.unknown_domain`.

The four entries from `box.publications.feeds()` have a monitoring purpose. Three track dates. The fourth supports a readable release. The other seven feeds have a data purpose. The monitoring list uses the box's active domains and has no snapshot argument. With a temporary catalogue, use an explicit snapshot on the source calls and check the two populations separately. To inspect last observations and pending notices, [use the original profile](../07-Monitoring-and-recovery/01-Current-publication-notices.md).

## 3. Which selection will I keep?

A structured query defines membership across the catalogue. The page then restricts what is visible. This example selects every feed and shows why a list of the same selection can be empty.

```python
with StrategyBox() as box:
    snap = box.snapshot
    q = {"mode": "predicate", "facets": {"target_kind": "feed"}}
    chosen = box.sources.select(q, snapshot=snap)
    hidden = box.sources.page(query=q, snapshot=snap)
    shown = box.sources.page(query=q, snapshot=snap, include_feeds=True)
    print(len(chosen.source_ids), hidden.total, shown.total)
    print(chosen.declaration_basis, chosen.identity, chosen.source_ids)
```

Expect `11 0 11`. An exact lookup with `box.sources.source("moex.trading_results")` can succeed even when a default list omits the feed. A failed `source()` lookup raises `source.unknown_or_ambiguous`. To distinguish an unfamiliar ID from a filtered result, compare the [complete names](08-Current-source-identifiers.md) against the actual snapshot.

1. Choose `exact` for named inclusions. This is the default. With no inclusions it selects nothing. Use `all` without facets for the whole catalogue. Both `all` and `predicate` apply supplied facets. The latter requires them and `exact` forbids them.
2. Select by `publisher_id`, `issue_model`, `delivery_mode`, `artifact_category`, `formats`, `family_ids`, `stage_support`, `target_kind` or `purpose`. Every field must match. Within one field any listed value suffices. Use the actual descriptor values.
3. Add `includes` even outside the predicate. Remove `excludes`. An unknown ID in either list or in `order` is an error. A domain filter on a page cannot hide that error.
4. Put the remaining IDs named in `order` first. Every ordered ID must survive selection. Next come the other surviving inclusions in their given order, then the remaining IDs in sorted order. Use sequences of unique names in each list.
5. The final count must fit `max_items`, an integer from 1 to 10,000. Exceeding it raises `selection.source_limit` before page filtering. A smaller page cannot fix an overlarge selection.

For example, start with the feed predicate, add `fns.sme`, exclude `moex.trading_results` and put `rosstat.socioeconomic_russia` first. Eleven entries remain. The first is that Rosstat feed, the second is the FNS series. A default page of the selection shows only the FNS series. Adding the excluded exchange ID to `order` raises `selection.order_outside_selected_scope`.

Keep the query, ordered `source_ids`, actual `excluded` matches, selection identity and declaration basis. The basis covers the full set of descriptors. An unrelated addition can change it even if your chosen IDs stay the same. Repeating the predicate later can give a new membership. Neither result identifies the bytes of a particular issue.

## 4. Can the selected source perform the operation?

Inspect `box.sources.descriptor(source_id, snapshot=snap)` for the kind and purpose. Use `box.sources.describe(source_id, snapshot=snap)` for available semantics, supported actions and lifecycle limits. Check for shortened fields and `truncated` or `__truncated__` markers. An omitted item in a shortened description remains unknown.

For a specific target use `box.sources.readiness(source_id, snapshot=snap, limit=10)`. Inspect the rows and pass the returned `next_cursor` as `after` until it is `None`. If the projection is shortened, reduce the page size or increase the permitted byte budget before relying on the continuation. This call accepts 1 through 1,000 rows per page. Changing the snapshot, target, supplied facts or evidence requires starting again. Keep the occurrence on each row. A publication nested in a record can have separate evidence.

In a saved readiness report, [distinguish the binding from the number of checks on it](../05-Execution-and-evidence/11-Current-qualification-reports.md#4-what-did-the-input-establish).

A declared method can be present while its required environment is unavailable. A controlled check can pass because the method correctly refused the input. Read the execution outcome, scope, material and qualification before extending any conclusion to other dates. [Check the actual provider operation](../../06-Plugins/01-Discovery-and-activation/02-Current-provider-operation-checks.md) and [review possible writes](03-Current-series-refresh-writes.md) before submitting work.
