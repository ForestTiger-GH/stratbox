# Current publication notices

**If a notice is missing, inspect the subscription before dispatching again.** In Stratbox 26.1229.1437 a subscription can report `caught_up=True` with two messages still pending. A feed marked `unavailable` can have a valid date from a previous check. A new call can send an older notice even if the publisher is still unavailable.

This guide covers the Python SDK with an existing local profile. It explains date checks and the notification queue, including what can happen after restart. Each call does a finite amount of work. A separate caller decides when to repeat it. The examples describe the inspected implementation and illustrate possible results. They make no claim about a live publisher or a particular channel.

If the missing name came from a catalogue, [identify the four monitoring feeds](../01-Discovery-and-preparation/08-Current-source-identifiers.md#7-monitoring-and-readable-releases). Seven other feeds in this edition serve data requests.

When reviewing a watch or collection request, [compare its effect search with the actual case limits](../01-Discovery-and-preparation/01-Current-action-discovery.md#why-did-an-effect-search-find-a-case-that-forbids-it).

## Contents

1. Find the affected feed and subscription without checking the publisher.
2. Interpret the date when a check fails or stays quiet.
3. Establish when a route began receiving work.
4. Read the scan and delivery results separately.
5. Explain why the next notice never appears.
6. Return after losing the reply.

## 1. Find the affected subscription

Use the original, open `LocalProfile` as `profile`. Work with one writer. If the owner has closed, see section 6 first. Keep the report from the original call if you have it. Start with local reads.

```python
api = profile.box.publications
feed = "mineconomy.socioeconomic_forecasts"
group = "russia"
available = api.feeds(group=group)
if feed in available:
    row = api.status(feed, group=group)
    details = api.details(feed)
    for sub, entry in details.get("subscriptions", {}).items():
        print(sub, entry["start"], entry["checkpoint"], entry["pending_count"])
```

These calls request no new publisher observation or dispatch. Inspect the entries only within the authorized audience. The compact row can show the last accepted day and current status. With no saved row the status is `waiting`. The details supply operational evidence. Match the subscription identifier to the original report and check its `route`. For the identifiers behind a count, use the local queue check in section 5. The starting position, preparation checkpoint and number of pending items answer different questions. Separate reads can describe different moments.

Groups follow the declaring publisher domain. With the standard catalogue, `russia` includes the forecast index, the DOM.RF archive and the Moscow Exchange trading results. The `world` group includes the J.P. Morgan research index. Confirm membership in the active catalogue. A valid group with no active feeds returns an empty selection. A misspelled group such as `WORLD` is invalid. Asking for an individual status outside the selected group fails. Omitting the group can include additional ungrouped publishers.

If the feed is absent, check the selected profile, catalogue and group. If the subscription is absent, check the original identifier, route and registration outcome. An empty selection says nothing about another profile or an earlier delivery. Stop if you cannot establish which one you are reading.

For a Moscow Exchange issue, [inspect the listing and the saved document](07-Current-exchange-reports.md) before concluding that a notice was due. A historical pass can finish an outstanding job silently.

## 2. Did the publisher date change?

For a date-only feed, `api.preview(feed)` can obtain a fresh index. It can also use an index supplied through `index=` and an optional `baseline=`. This checks the listing without advancing the watch. A preview is unnecessary for reading the saved status. A separate `api.watch(feed)` obtains its own observation and can change the stored state. It does not arrange subsequent checks.

Suppose a subscription already exists and the accepted dates all refer to the same month. Each row describes the next completed call to the date watch.

| Observation | Result | Day retained | New notice facts |
| --- | --- | --- | --- |
| First usable date is the 1st | `first_seen` | 1 | 0 |
| Next usable date is the 4th | `date_advanced` | 4 | 1 |
| The index again shows the 4th | `unchanged` | 4 | 0 |
| A later check sees the 2nd | `date_regressed` | 4 | 0 |
| The check records an access failure | `unavailable` | 4 | 0 |

One advance from the 1st to the 4th cannot tell you what appeared on the 2nd or 3rd. Another document on the 4th or a revision under the same date can go without a new date notice. The last row gives no current view of the publisher. A notice fact records a business change in the local journal. A subscription still has to select that fact, prepare an item for its route and resolve delivery. The date alone says nothing about the readiness of numerical observations.

**Check for a different kind of feed.** The exchange collection uses `api.collect(...)` and individual release identifiers. A corrected, verified Markdown report can qualify for a notice on the same publication date. Its reporting month can differ from its publication month. Read `complete` for listing coverage and `releases` for individual results. Earlier pending work can proceed after a listing failure. The default listing and document limits are five pages and three documents. These limits have no bearing on the number of messages that can be dispatched.

## 3. Was this route listening at the time?

A subscription identifies a feed and a logical route. The host resolves the route to a destination. To start a new authorized subscription, register it before the changes it should cover. For example, `api.subscribe(feed, route="daily")` registers the route and returns an identifier. Keep that identifier. Registration is a change to the profile.

The initial position is the tail of the journal at registration. Suppose the journal reached position 40 and the next date advance is recorded at 43. A route starting after 40 can select that fact. A new route starting after 43 cannot recover it from the previous route. Registering the original feed and route again preserves the original start. A different route can leave both subscriptions active for the next advance.

Check the recorded `start` against the position of the change, where available. Positions are meaningful in the same journal. Subscription before an advance creates an opportunity to prepare the notice. It does not demonstrate that the channel accepted it. A route name by itself cannot establish which people received an earlier message.

## 4. Read the dispatch report

Start with the return value you already have. For `api.run(...)`, look under `feeds` for the checks and `notifications` for the dispatch reports. For `api.dispatch(...)` the return value is the sequence of dispatch reports itself. Locate the entry by both `feed` and `subscription_id`. An entry with `error` can lack the usual counts. Earlier effects can still stand.

| Field on a normal entry | What it tells you |
| --- | --- |
| `cut` | Journal position selected for this pass. More facts may have been recorded since. |
| `scanned_through` | How far the journal consumer has acknowledged coverage, including positions with no selected notice. |
| `caught_up` | Whether that position reached the cut for this pass. |
| `deliveries` | Outcomes keyed by the identifiers of items considered for delivery. An outcome can come from an earlier effect. |
| `pending` | Number of prepared items still pending for this subscription when counted. Further work may still be outside the scan. |

For a cut of 90, consider three possible reports.

| Scanned through | Caught up | Deliveries | Pending | Reading |
| --- | --- | --- | --- | --- |
| 90 | True | Empty | 2 | Preparation can have finished with sending disabled. |
| 70 | False | One confirmed | 0 | An earlier item can have cleared while positions 71 through 90 remain to be accounted for. |
| 90 | True | One rejected | 2 | The journal was covered and delivery still needs attention. |

A failure between committing the prepared items and acknowledging the journal can leave the preparation checkpoint ahead. A later pass can acknowledge that earlier work. It has a separate allowance for recovery and then for new pages. An unfinished recovery can leave time for processing existing items without starting new preparation. A failed preparation can instead end that subscription's pass before delivery, including when there is too little space for new pending items. Subscriptions draw on shared pending capacity.

### Which call changes what?

- `api.dispatch(group="russia", deliver=False)` can recover progress, prepare items and advance the scan. It skips delivery. Use local reads for inspection.
- `api.dispatch(group="russia")` can also handle queued deliveries without obtaining a new publisher index. It considers **all registered subscriptions of the selected feeds**. This call has no single-route selector.
- `api.run(group="russia")` checks the selected feeds, which can include collecting documents, then calls dispatch. A reported failure for one publisher can sit beside a successful delivery of an earlier notice. With `deliver=False` the checks and queue changes can still occur.

Both methods default to delivery enabled. Confirm the full scope and the channel before choosing either action. If you have authority for only one of several selected destinations, stop before a wider dispatch.

## 5. Why does the next notice never appear?

`api.dispatch` takes `max_pages` from 1 to 100 and `max_deliveries` from 1 to 1,000. Use integers. Defaults are 4 and 20. Both apply **per subscription**. Recovery reads up to 1,000 journal positions per page. New preparation can then read up to 500 per page within the cut. The combined `run` call uses the dispatch defaults.

With delivery enabled, the dispatcher takes one page of pending items ordered by journal sequence and then identifier. It starts at the beginning each pass. The delivery limit counts items considered. Three subscriptions with two, one and four pending items respectively can each have an item considered at a limit of one. No channel send need occur if all three items already have recorded rejections.

Now follow just one subscription. X and Y are pending, in that order. X has a retained rejection. With `max_deliveries=1`, a pass can report X rejected and leave both items pending. The next pass starts with X again. As long as that state persists, Y never enters the selected page. The same issue arises if an unresolved X repeatedly returns `unknown`. Clearing one item in a pass does not refill the page in that pass.

Compare the identifiers across reports, the pending count and the original limit. A repeated X alone cannot prove why Y was missing. Confirm Y was actually prepared if that conclusion matters. A larger limit could reach Y and other items on every selected route. It cannot settle X. Review the rejection and whether later deliveries may proceed independently before changing the scope.

### Is the expected item in this queue?

Two pending items could be X and Y or X and a different message. The count in section 1 cannot decide. For this local profile version, an operator with permission to inspect the underlying queue can use its state provider. These reads load message contents into memory. The example returns only the journal positions and identifiers. Keep those within the authorized audience too. If access is limited to the status panel, stop at the count.

```python
def pending_notice_keys(profile, feed, subscription_id, *, after=0, after_id=None):
    info = profile.box.publications.details(feed)
    if subscription_id not in info.get("subscriptions", {}):
        raise ValueError("Check the original feed and subscription")
    state = profile.providers["notification_state"]
    items = state.pending(
        subscription_id, after_sequence=after, after_intent=after_id, limit=20
    )
    return tuple((item["payload"]["fact_sequence"], item["id"]) for item in items)
```

Pass the exact `subscription_id` from the matched report. For example, `pending_notice_keys(profile, feed, subscription_id)` returns up to 20 pairs from the start. With X at position 42, Y at 43 and a delivery limit of one, the inspection can show both even when delivery has only considered X. This inspection limit is independent of the delivery limit. Continue after a nonempty page by passing its last pair as `after` and `after_id`. Using only the last position can skip other identifiers at that position.

If the journal position of the original change was 43, start with `after=42` and compare against 43 in the same journal. A later position is a different fact. If you already know the expected item identifier, first confirm the feed and subscription as above. Then `profile.providers["notification_state"].intent(subscription_id, item_id) is not None` checks that exact pending item directly. Neither read dispatches or acknowledges a notice.

A missing item on one page may lie outside its range. Absence from the current queue leaves several possibilities, including an earlier acknowledgement or no preparation. Pages are separate reads. If the queue changes between them, they cannot establish a single historical order. A missing provider or failed read also leaves the question open.

## 6. Return after losing the reply

Keep the original profile directory, artifact location, catalogue, route, subscription identifier, known item identifiers and channel identity. Reopen through the original profile configuration after the former writer has closed. Opening can create local state. Verify the locations first. A new empty profile cannot answer for the earlier queue. If the original is busy, the journal has changed or the binding is uncertain, stop and refer the earlier identifiers to the responsible operator.

1. Repeat the local reads in section 1. Compare the selected reports with the original cut. A pending item can already have reached the channel if the return or the local acknowledgement was lost.
2. For a known rejection, obtain operator review. For a lost reply, check that the original channel can answer for the original item and that the full selected scope may be processed. An unrelated provider's empty history cannot resolve the loss.
3. An authorized dispatch with delivery enabled checks prior effects. An unresolved earlier attempt requires reconciliation. Without confirmation it can remain `unknown`. Confirmation can allow the stored item to be acknowledged without another send. A fresh item on another selected subscription can still be sent in the same pass.
4. Inspect the new report and pending count. A scan that reached its cut, an empty queue, a confirmed channel effect and a reader opening the message are four separate conclusions. For a claim of human receipt, obtain evidence from the intended recipient.
