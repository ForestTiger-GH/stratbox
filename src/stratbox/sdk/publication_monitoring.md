# Publisher monitoring and trading results

Use `box.publications.status()` for the update panel. It returns one small
entry per family. The key is the publisher feed. The value carries the last
accepted publication day, the current status and, for a saved release, its
news ID. Checks replace that row in place. A failed check keeps the last
accepted day. Use `details(feed)` only when investigating a failed job or
delivery. The underlying execution audit and notification queue have separate
retention requirements.

| Feed | Scope | Update |
|---|---|---|
| `mineconomy.socioeconomic_forecasts` | All entries of the forecasts section, including scenario conditions | Latest observed day |
| `jpmorgan.global_research` | Unfiltered Latest research grid | Latest observed day |
| `domrf.analytics_archive` | All archive topics | Latest observed day |
| `moex.trading_results` | Russian monthly summaries across exchange markets | Verified Markdown by canonical news ID |

## Run a finite check

The example uses the standard HTTPS adapter. Install the project's HTTP
extra in the execution environment if the adapter dependencies are absent.
The host supplies approved network settings, trust roots and routes.

```python
from pathlib import Path
from stratbox.core.network import RequestsTransport
from stratbox.sdk import LocalProfile

root = Path("publisher-monitor")
with RequestsTransport() as http, LocalProfile(
    root / "state",
    artifact_root=root / "artifacts",
    providers={"http": http},
) as profile:
    api = profile.box.publications
    print(api.feeds())
    report = api.run(data_root=root / "data", deliver=False)
    print(api.status())
```

Use a dedicated empty data root on first use, then reuse it. Keep a single
writer per profile. A host scheduler can repeat the same call. No scheduler
or recipient is configured by the library. One inaccessible publisher does
not prevent another feed from running. The return value of `run` contains
operational results. Only the value of `status()` belongs in the status panel.

## Select publishers by group

Use `russia` for Russian publishers and `world` for other national or
international publishers. Group membership follows the declaring domain.
The language and geographical coverage of individual reports can vary.
Omit the group to include the full active catalog. Additional domains
without a registered group are visible only in this unfiltered selection.

```python
with LocalProfile(root / "state", artifact_root=root / "artifacts") as profile:
    box = profile.box
    print(box.domains.list(group="russia"))
    print(box.publications.feeds(group="world"))
    print(box.publications.status(group="russia"))
```

These reads reuse the existing feed IDs and compact status rows. An empty
selection returns no results. An unknown group or a feed outside the
requested group raises a validation error. With a configured profile,
`api.run(group="world")` checks and dispatches only world feeds.
`api.dispatch(group="russia")` prepares and delivers only Russian publisher
notifications. Other subscriptions keep their own cursors and pending work.
To service both groups, use an unfiltered pass or schedule each group.

## Check individual feeds

For an individual feed the following calls are independent.

```python
feed = "mineconomy.socioeconomic_forecasts"
current = api.preview(feed)
decision = api.watch(feed)
row = api.status(feed)
exchange = api.collect("moex.trading_results", data_root=root / "data")
```

Use the calls within the open profile. A preview supports an offline
`index=Material(...)` and optional baseline. It cannot change the active
head. A watch acquires its own index and checkpoint. The first successful
observation establishes a quiet baseline. Later days create one notification
fact each. Additional cards on the same day affect the representative's
count and at most four topic names. Older days cause a diagnostic and leave
the baseline intact. A newer article with an old publication date, a change
to the same attachment and unobserved intermediate days are outside this rule.

The three index adapters read a single publisher representation each.
When the server returns the whole index, the adapter examines the date
fields and emits a single representative of the newest day. It requests
no research articles, forecasts or report attachments. Missing date fields
at an ambiguous boundary, an unavailable section or an unsupported template
cannot advance the day. The JPM component URL and the DOM.RF index are
publisher-controlled endpoints. Check them against the public page when
a layout changes.

## Send only committed changes

Supply an existing notification provider under the `notification` role
when constructing `LocalProfile`. The provider needs a stable scope and
an idempotent `deliver(intent)`. A lookup by effect ID enables recovery
after an ambiguous response. Register before the first monitored check.

```python
for feed in api.feeds():
    api.subscribe(feed, route="research-desk")
reports = api.run(data_root=root / "data")
```

The route is a logical identifier resolved by the host. A repeated registration
uses its original start. A different route creates another subscription.
Use `dispatch(deliver=False)` for a queue-only pass or `dispatch()` to
retry pending work separately from publisher checks. Each pass takes a
fixed journal cut. A recovered cursor can acknowledge already prepared
pages. An ambiguous delivery must be reconciled before another attempt.
A rejected effect requires explicit operator review. The channel determines
the guarantees of external delivery.

Notification payloads carry the publication day, previous day and representative
title or the news ID, reporting month and verified path. Render publisher
strings as untrusted text. Credentials and addresses belong to the host.

## Collect and reconcile trading releases

The exchange workflow scans public list pages, remembers a bounded
continuation, verifies the previous boundary and binds every article request
to an admitted news ID. A page may contain no monthly release. The first
matching monthly report initializes the archive quietly. An explicit
historical pass has a separate cursor. It cannot move the live status.
The default budget is five pages and three pending documents per call.
Check `complete` for discovery coverage and `releases` for each document's
outcome. Repeat a partial pass using the same profile and data root.

The publisher's issue date, reporting month and news ID remain independent.
December can appear in January. Financial performance, market-specific
updates, retail activity and standalone unconfirmed annual headings stay
out of automatic collection. Ambiguous templates go to review. A failed
Markdown round trip or unsupported structure such as a table leaves the job
in `needs_review` without a document. HTML is reserved at the storage
boundary and disabled in the collector. No numerical records or downstream
workbooks are generated.

```python
from stratbox.sdk import DataSpace

feed = "moex.trading_results"
with DataSpace.open(root / "data", mode="offline", snapshot=profile.box.snapshot) as space:
    page = api.collect(feed, space=space, mode="backfill",
                       period_from="2025-01", period_to="2025-12", notify=False)
    verification = api.audit(feed, space=space)
    recheck = api.collect(feed, space=space, refresh=True, max_documents=3)
```

The offline space writes already verified bytes. The profile owns the network
checks. A periodic refresh rechecks admitted releases for corrections.
The release receipt records the input and output hashes and the verified
immutable member. After an interruption between capture and confirmation,
the next call first looks for that member. It emits a release notification
only after successful readback. A changed page shell with identical Markdown
does not create another release. A changed report for an existing news ID
uses the correction event. A second ID for the same reporting month requires
review.

The managed file name is available from the release result. For a separate
local collection call `api.export_readables(feed, space=space, data_root=other_root,
issues=["n106556"])` while both owners are open. This writes
`readables/russia/surveys/moex-exchange/trading-results/YYYY/YYYY-MM-DD_nID.md`
under that root. The year follows the publication day. Repeating an identical
export is safe. A conflicting file requires review. This operation creates
local files only and uses atomic hard links on the destination filesystem.

## Action contracts

| Action | Role |
|---|---|
| `operation.source.check` | Read-only check with the compact listing as evidence |
| `command.publication.state.read` | Read a checkpoint or resolve one registered news ID |
| `command.publication.record` | Commit a graph-owned observation and one corresponding fact on change |
| `operation.publication.watch` | Check a date-only feed from a fresh index |
| `operation.publication.collect` | Commit one finite exchange page and its pending IDs |
| `command.publication.render_readable` | Verify a selected release and round-trip supported Markdown blocks |
| `operation.publication.render_readable` | Fetch one previously admitted article and render it |

The SDK coordinates several finite actions for a full collection pass,
verification, optional local export and dispatch. Applications can use
the same actions without coupling monitoring to a dataset refresh.
