# Check what is available and fill gaps

Use one data root across runs. Keep its hidden `.stratbox/` directory and
`_registry/` when moving the whole space. In Colab, copy the closed root to
durable storage before discarding the runtime. In Jupyter, choose a persistent
directory with write access. Open one writer per root.

## Preview and run the same request

```python
from stratbox.sdk import DataSpace

with DataSpace.open("stratbox-data", mode="update", network="cbr", reuse="missing") as space:
    plan = space.prepare("banking_forms", form_codes=("101", "135"),
                         date_from="2026-04-01", date_to="2026-05-01")
    review = space.preflight(plan)
    print(review.summary())
    for item in review.gaps:
        print(item.target, item.issue, item.action, item.path, item.reason)
    handle = space.submit(plan)
    result = handle.result()
    print(result.run_id, result.outcome, result.files(), result.reports())
```

`space.run(plan)` is the synchronous equivalent. Direct calls such as
`space.run("banking_forms", **options)` use the same execution rules without
requiring a separate preview. Preparation snapshots nested options and normalizes
the source purpose, asset selection and dates. Changing the caller's collections
later leaves the plan intact. The plan belongs to one open instance. A changed
binding or digest fails verification. Build a new plan on reopening a root.

Opening a space initializes its registry and takes the writer lease. Use
`create=False` for an existing root. Within that open space, the default
preview inspects only local files and metadata. No file is adopted or
repaired until execution. The review describes the next useful action per
obligation. A matching complete product may satisfy several source obligations
at once. A source may be present while rendering is still needed. The review
does not run scientific validation or promise successful processing.

| Action | Meaning |
| --- | --- |
| `reuse` | Verified members can satisfy this request |
| `restore` | A visible copy is missing and a verified retained object exists |
| `admit` | A manual candidate needs normal intake and format checks |
| `compute` | A local input is available for further processing |
| `need_index` | Publication discovery remains open, unavailable or unconfirmed |
| `fetch` | Obtain a missing issue, identify the latest release or request a fresh delivery under the network policy |
| `revalidate` | The request asks the publisher to check an existing item |
| `unsupported` | A release exists but its interpretation has not been qualified |
| `missing` | Supply the requested material at the indicated location or repair the absent retained input |
| `conflict`, `invalid`, `incomplete` | Inspect the candidate, provenance or missing components before using them |
| `unchecked` | A failed index read prevented verification of this particular release |

`review.items` holds the detailed records. `review.closed` describes whether
the requested inventory is bounded. An observed index can show many releases
while the complete historical extent remains unknown. Review the run coverage
and individual reports to identify gaps in the selected publications.

The writer repeats selection under its gate. Between preview and execution a
manual delivery can arrive, a visible file can disappear or a verified member
can change. A missing visible copy can be restored from its retained object.
Conflicting bytes require a decision before replacement. A pinned regional
replay checks its original snapshot.

For a bank-office capture named `c20261012t231112z.html`, the preview reports
`admit`. Execution creates records for the UTC instant, with a separate Moscow
capture day and optional official reference day. When only those confirmed
records remain, an offline acquisition can reuse them. Files for the same
instant with different bytes conflict.

For Form 101, a series refresh defaults to the CSV conversion. A verified
CSV and preservation sidecar can support `compute` without the source archive.
An acquisition of the original still needs that original. The same applies
when a refresh explicitly requires `retain_original=True`. A returned older
revision becomes current only upon confirmed redelivery.

`space.preflight(plan, discover=True)` permits index reads for supported sources
under the current network policy. It never requests publication bodies.
Each successful index read and each final transport failure belongs to the
exact bound plan. A different selection starts a fresh discovery attempt.
Each entry expires 60 seconds after observation. Reading it again leaves its
deadline unchanged. The next network preview or execution checks these
deadlines on entry. Execution rechecks local inputs, shares the admitted
indexes across its children and discards the pool on exit, including failure
and cancellation. A local preview makes no network requests.

## Choose a network and freshness policy

| Setting | Effect |
| --- | --- |
| `network="cbr"` | Allow Bank of Russia sources. Supply other publishers locally |
| `network="offline"` or `mode="offline"` | Allow local intake and reuse only |
| `mode="rebuild"` | Reprocess retained inputs offline, bypass the published result shortcut |
| `mode="update", reuse="missing"` | Default. Use valid local data and fill gaps. Open selections may require an index |
| `mode="update", reuse="validate"` | Request publisher checks where supported. Conditional requests require a matching retained validator |
| `mode="refresh"` | Request fresh inputs from permitted sources, bypassing normal reuse |

A local copy alone says nothing about a newer release on the publisher's
server. A 304 validates the matched response. A refusal, timeout or invalid
file leaves the previous accepted edition available and cannot establish
freshness. When selecting current bank office data, the observation time
remains the actual capture time. A live table cannot fill older missing months.

## When the publisher refuses a request

With the default `network="cbr"` policy, the built-in transport admits up to
two simultaneous exchanges per session and spaces starts at least 0.6 seconds
apart. Consecutive HTTP 403 responses introduce delays of one, two and then
three seconds. A supplied transport controls its own pacing.

Five HTTP 403 responses among up to six recent responses suspend further
requests to that host for the remainder of the plan. The two CBR host names
share one window under `www.cbr.ru`. This also applies to
supplied transports and child tasks. Already admitted exchanges may finish.
Other hosts remain eligible. A new run can try the publisher again.
The run manifest summarises refusals and requests skipped by host in
`publisher_access`. A matching, unexpired network preview can contribute to
that admission window. The optional `publisher_index_failures` section counts
distinct failed index locations by diagnostic code and stage (`preflight` or
`execution`). A cached preflight failure can explain an execution with zero
new HTTP exchanges.

The run reports actual refused responses in `parallelism.http_traffic.forbidden`
and local pauses in `parallelism.http_traffic.origin_suspended` when present.
An unsent request has the separate diagnostic `http.origin_suspended`. A refusal
does not establish that the issue is absent. Keep the data root, check
access, and retry with `reuse="missing"` or supply verified files locally.

Industries, regional preparation and managed series operations share the
same publisher index bytes or final HTTP failure within a plan. The transport
applies its own retry policy first. This includes rate limits, server errors,
connection failures and timeouts. Each series scans and selects independently.
An invalid layout for one series cannot deny a different series. Asset
downloads and fixed endpoints remain separate from index reads.
When an index cannot be read, Industries and Escrow can still build partial
results from verified local inputs in update mode. A partial set keeps the
last complete set intact. A new run rechecks the index. Explicit refresh
still requires fresh evidence.

## Independent source requests

In a managed `sources_batch`, a publisher outage or a classified source-data
error ends the affected child. The managed batch records its ordinal, requirement
and outcome in `failures`. A failed series operation has a separate receipt
with its diagnostic code. Independent members continue with their own input
checks. A required failure makes the aggregate fail. Optional gaps alone give
a partial result. Cancellation, coordinator failure, inconsistent storage
evidence and unclassified exceptions interrupt execution. An unavailable
input cannot become an accepted dependency of another member.

An index observation made during discovery can serve the same bound
request for up to 60 seconds. A new request checks its own policy. Series
sharing a URL can reuse the publisher bytes while selecting their own
issues and interpreting their own errors. Closing the run discards the
shared observation. A changed package build can require a new computation
even when an earlier snapshot is readable.

## What the tasks can reuse

| Task | Unit and limitations |
| --- | --- |
| `dbf_csv` | One form and issue. Check every declared CSV and preservation companion, technical policy and source revision. Original archive and extracted DBFs are independent optional obligations |
| `banking_forms` | A matching edition, approved model, source observations for the selected registrations, verified technical tables or a publisher file. A label change keeps the registration identity. Each workbook waits for its own issues |
| `cbr_originals` | One workbook per selected catalog source. The current catalog and each previous run carry their own denominators |
| `escrow_history`, `industry_apk` | Explicit dates per series or observed discovery. A single manual workbook alone cannot establish complete history |
| `kep2` | An accepted workbook and observations. Adding CSV can reuse an existing XLSX |
| `frank_rg` | Selected report families and their admitted versions. Inventory limits and conflicting deliveries are reported |
| `regional_mart` | A fixed input snapshot including calendar, geography registry, profile and preparation notices. A partial selection stays partial. Strict runs require complete coverage |

Whole-edition reuse applies to matching successful closed selections and to
matching regional snapshots under the permitted coverage policy. Selection,
application build, source heads and required member identities are checked
again. A new run receipt links back through `manifest["reused_from"]`.
New manual inputs and later revisions can invalidate the shortcut.
Open history requests check the observed inventory and current source
heads before using the saved workbooks. A changed index, incomplete member
or different source selection triggers normal resolution. A matching observed
history retains its original coverage status. For Forms the calendar report
distinguishes the requested end, the reviewed window and evidence from
the index. An unconfirmed open horizon cannot be called complete. A closed
selection can use qualified local inputs without contacting the publisher.
The output records the time to the first prepared workbook separately from
publication of the complete set. After an interruption submit the same intent again. Only completed
and validated stages qualify. `OPEN_RUN_ID` reopens a finished receipt.

## Use the notebook controls

Set `STRATBOX_DATA_ROOT` before running Settings or set `DATA_ROOT` in the
cell. Preserve the [complete closed space](notebook-task-routes.md#51-move-completed-state-between-sessions)
before discarding a temporary runtime. With `RAISE_ON_FAILURE=True` (the
Colab default), a failed, cancelled or unresolved run raises an exception
after printing its diagnostics. A partial result remains available for review.

Set `PREFLIGHT_ONLY = True` to skip processing. In the source notebooks,
`DISCOVER = True` allows optional index reads. Set `FILE_PREVIEW_LIMIT` to
control path output. `None` lists all paths. The result retains the full
selection regardless of preview length. View primary files with
`result.files()`, both CSV and JSON with `result.files(role="readables")`,
and verified diagnostic reports with `result.reports()`, including available
reports from a failed run.

To move a DBF export to a separate space, enable `DOWNLOAD_ZIP` with
`ZIP_FOLDER = None` or call `space.export_zip(result)` on its managed run.
This includes the collection report, the primary CSVs and their companions.
Extract the temporary archive into a separate exchange directory and use
[the DBF import procedure](dbf-readables.md). A custom folder selection
contains only its explicitly selected files.

Use [the layout preview](data-space.md#move-previous-publications-to-the-shorter-paths)
before moving older versioned paths. A new operation creates only the
directories needed for its own work.
