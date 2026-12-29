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

## Combine named results and choose which positions to retain

Use `Request` for the two monthly FNS sources. Every `Goal` has one stable
name. A result goal specifies an outcome. An action goal specifies a
particular registered operation or command. Use `Ref` for a dependency on an
accepted output and `Members` for the exact contents of a file offer.

```python
from stratbox.sdk import DataSpace, Goal, Members, Ref, Request

goals = (
    Goal("legal", target="fns.1yur", result="aligned",
         aligned_date="2026-12-01", select=("Y2",)),
    Goal("micro", target="fns.sme", result="aligned",
         aligned_date="2026-12-01", select=("M04",)),
    Goal("register", target="fns.sme", result="records",
         issue="2026-11-10", profile="R3", retain=("records",)),
    Goal("panel", target="regional_mart", result="wiki",
         inputs={"columns": (Ref("legal", "dataset"), Ref("micro", "dataset"))},
         profile="aligned", retain=("wiki",)),
    Goal("package", action="operation.delivery.zip",
         inputs={"selection": Members(Ref("register", "group"),
                                      Ref("panel", "representation"))}),
)
request = Request(goals, network="registered", forbid=("originals", "readables"))

with DataSpace.open("stratbox-data", network="registered") as space:
    intent = space.prepare(request)
    bound = space.preflight(intent)
    graph, = bound.resolutions
    for route in graph.routes:
        print(route.demand.key, route.demand.issue, route.demand.checks,
              route.mask, route.rejection, route.eliminated)
    for step in graph.steps:
        print(step.index, step.kind, step.owner, step.requires)
    with space.run(bound) as result:
        for goal in goals:
            row = result.goal(goal.key)
            print(goal.key, row.outcome, row.assessment, row.diagnostics)
        if result.goal("register").accepted("group"):
            files = result.selection(("register", "group"))
            with space.offer(files) as offered:
                print(offered.members, offered.identities)
        if result.goal("package").accepted("offer"):
            package = result.goal("package").output("offer")
            print(package.sha256, sum(len(chunk) for chunk in package.chunks()))
        print(result.manifest["work"])
```

The two indicators come from different issues. The 1-YUR observation uses
the first of December. The SME observation keeps 10 November as its source
date. The additional aligned date is 1 December. In the SME branch, M04 is
the legal-entity microenterprise count. Its Q1 check also needs M02, M05
and M06. Those four roles cover the compact R3 register. One compatible
extraction feeds both consumers. The single-indicator projection exposes
M04 as the requested data and keeps the remaining required cells as control
evidence. The 1-YUR Y2 member covers bankruptcy proceedings for all forms.

Use `regions=("71",)` to select an exact published region code. Distinct
goals for different region and measure pairs share eligible input work and
retain separate statistical denominators. A retained one-region table
cannot satisfy an unrestricted request. The product profile also enters
the plan. A single-source Wiki with `profile="aligned"` adds its property
dependencies before rendering. Inspect `route.demand.properties` to see
the closure. For just one procedure, request `result="standardised"`
and supply `parameters={"properties": ("aligned_date",)}`.

The panel requires qualified, comparable observations. Strict coverage is
the default. For a product that may omit unresolved territory matches,
pass `parameters={"allow_partial": True}` on the panel and inspect the
returned assessment. If the panel fails, its strict package is blocked.
The register can still have a confirmed group. Inspect individual ports
even when the overall request failed.

| Choice | Effect |
| --- | --- |
| `network="offline"` | Request default. The space policy also applies. A request cannot grant itself Internet access |
| `read_from=("records",)` | Only qualifying R evidence may satisfy source lookup. The monthly register can be opened without O or a publisher connection |
| `inputs={"material": body}` | Use supplied bytes for that source occurrence. A supplied pin uses `inputs={"reference": ref}`. A selected publisher asset uses `inputs={"selection": selection}` |
| `retain=()` | Keep values in the result lifetime. No requested source or product file is written. The managed run receipt still records the proof |
| `retain=("originals", "records")` | On a source goal, request two independent writes. An O write failure leaves the R result available when its own checks pass |
| `forbid=("records",)` | Permit a transient parse and downstream Wiki. Reject any explicit request to persist R |
| `known_at=cut` | Supply an aware timestamp. Check issue dates and available observation or publication evidence against it. The cut alone cannot reconstruct an unknown publisher revision. Use an exact historical pin when revision identity matters |
| `window=1` | Bound active graph submissions to one. Higher windows permit independent branches to overlap within Core and provider limits |

To warm **both** inputs, add `retain=("records",)` to the legal goal before
the first run. Then open the same root with `mode="offline"` and submit
`Request(goals, network="offline", read_from=("records",))`. The two
compatible SME demands use one open. A missing or ineligible group remains
a reported gap. A changed inventory invalidates a reviewed witness.
Prepare a new review after the change.

Use `handle = space.submit(bound)` for asynchronous execution.
`handle.cancel_goal("package")` withdraws only that demand. Shared producers
continue while another consumer still needs them. Use `handle.progress()`
and `handle.result()` for the parent, and `result.actions()` for child
identities. The manifest separates admitted steps and shared work from
the coordinator's physical counters. The latter include provider and cache
behavior. Action admission counts alone do not measure HTTP traffic.

A retained R group includes its CSV and the matching descriptor in a
named file selection. Reusing the same membership in files and ZIP goals
preserves the byte identities and creates independent offers. Reading
all chunks confirms local consumption. A durable recipient acknowledgement
requires the separate journaled handoff protocol. Use durable groups for
restartable transfers. Temporary representations and offers expire when
the result closes or the offer times out. Reopening
`space.open_result("statistical.goals", run_id)` restores verified file
groups and output proofs. It cannot revive a previous in-memory dataset.

The request contract and graph lowering live in
`src/stratbox/actions/preparation/{goals,selection,sharing,lowering}.py`.
The SDK uses `sdk/space/planning/named.py` for local checks,
`sdk/space/execution/{named,producers}.py` for Core admission, and
`sdk/space/results/{leases,membership}.py` for use proofs and member
lifetimes. The finite publisher cases in
`tests/integration/space/fns/test_goal_matrix.py` cover the cold request,
offline replay and an invalid asset. Other source families continue to
use the source or analytical task entrances below.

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

Bind the data directory through the host before starting the kernel. Preserve the [complete closed space](notebook-task-routes.md#51-move-completed-state-between-sessions)
before discarding a temporary runtime. With `RAISE_ON_FAILURE=True` (the
Colab default), a failed, cancelled or unresolved run raises an exception
after printing its diagnostics. A partial result remains available for review.

Set `PREFLIGHT_ONLY = True` to skip processing. In the source notebooks,
`DISCOVER = True` allows optional index reads. Set `FILE_PREVIEW_LIMIT` to
control path output. `None` lists all paths. The result retains the full
selection regardless of preview length. View primary files with
`result.files()`, both CSV and JSON with `result.files(role="technical")`,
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
