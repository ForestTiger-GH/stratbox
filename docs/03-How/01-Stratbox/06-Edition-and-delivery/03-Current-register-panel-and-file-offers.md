# Current register panel and file offers

**A ZIP containing `panel.csv` can succeed when a separate save of the table fails.** Check the register group, panel representation, saved product and two offers separately. To check a past run without starting another one, go to [the read-only inquiry](#5-reopen-the-receipt-and-read-a-file).

This guide covers the Python SDK in Stratbox `26.1229.1437`, revision `e8859f75`. It follows the named `statistical.goals` request for two FNS registers in an existing local data space. The examples describe implementation behavior under the stated inputs. They do not establish that the publisher serves these issues or that a given installation has run the request.

## Contents

1. Identify the two dates and six requested results.
2. Check the planned work and choose what to retain.
3. Read the goal outcomes and distinguish a partial table.
4. Finish reading a files or ZIP offer.
5. Reopen the receipt and read a file.
6. Diagnose a failure before asking for another result.

## 1. Two registers and six goals

Use a comparison boundary of 1 December 2026. For the legal register the candidate issue is 1 December. For the register of small and medium enterprises (SMEs) it is 10 November. The inverse calendar expects a first day. Its first eligible boundaries are January 2012 for legal entities and October 2016 for SMEs. A November month-end display does not turn either input into an observation taken on 30 November.

| Goal in this example | What to look for |
| --- | --- |
| `legal` | `fns.1yur` member Y2, legal entities in bankruptcy proceedings, all legal forms |
| `micro` | `fns.sme` member M04, corporate microenterprises |
| `register` | Native SME records under profile R3 with a retained group |
| `panel` | Aligned columns from the first two goals and a separate request to retain the wiki table |
| `files` | An offer of individual files, selecting the register group and the live panel representation |
| `bundle` | A temporary ZIP of that same selection |

The panel is a CSV projection. The [regional pilot and period workbooks](../01-Discovery-and-preparation/02-Current-analytical-task-catalogue.md#4-distinguish-the-regional-pilot-from-a-period-edition) have other membership and verification rules.

## 2. Check the request before submission

Assume `space` is the intended open, authorized `DataSpace`. This example **uses existing records only** and prepares a review. It does not submit the work. The proposed run can retain records and write a wiki product. It requires usable records for both series. Offline access by itself does not prohibit local writes.

```python
from stratbox.sdk import DataSpace, Goal, Members, Ref, Request

boundary = "2026-12-01"
parts = Members(Ref("register", "group"), Ref("panel", "representation"))
request = Request(
    network="offline",
    read_from=("records",),
    forbid=("originals", "readables"),
    goals=(
        Goal("legal", target="fns.1yur", result="aligned",
             aligned_date=boundary, select=("Y2",)),
        Goal("micro", target="fns.sme", result="aligned",
             aligned_date=boundary, select=("M04",)),
        Goal("register", target="fns.sme", result="records",
             issue="2026-11-10", profile="R3", retain=("records",)),
        Goal("panel", target="regional_mart", result="wiki",
             profile="aligned", retain=("wiki",),
             inputs={"columns": (Ref("legal", "dataset"), Ref("micro", "dataset"))}),
        Goal("files", action="operation.delivery.files",
             inputs={"selection": parts}),
        Goal("bundle", action="operation.delivery.zip",
             inputs={"selection": parts}),
    ),
)
plan = space.prepare(request)
review = space.preflight(plan)
print(review.closed, review.counts)
for item in review.items:
    print(item.goal_id, item.issue, item.action, item.reason)
```

Check the actual decisions and reasons against the intended inputs. For an authorized acquisition a different request can permit `"registered"` networking and include `"external"` among its read positions. The space policy must also permit that source. The default `"cbr"` policy does not enable these FNS downloads. A `fetch` decision can appear in `review.gaps` even with a closed review. Preflight can identify the need to fetch without validating the future contents.

For an approved run, `space.run(review)` checks the reviewed binding when executing. Use the same open space. A changed binding can give `space.binding_changed`. Reassess the inputs and review again. Passing `plan` instead allows a new binding without the earlier review witness. The two forms are different even after printing the same counts.

### If the table is needed only during the run

To retain the register alone, omit `retain=("wiki",)` from the panel. Keep both members in `parts`. To request **neither** retained result, remove both retention choices and replace `parts` before constructing the goals with `Members(Ref("panel", "representation"))`. Keeping the group reference without the corresponding retention gives `goals.unknown_port`. The unreferenced register calculation can then be omitted if unwanted. Existing records are still necessary for this offline example. The choices concern data products. A managed run can still leave a receipt.

## 3. Read a result while it is open

The following inspection assumes `run` is the active result inside `with space.run(review) as run:` for an approved execution with the six names above. The call can create retained results. Record the space identity, managed run ID and snapshot for later inquiry. Keep them distinct from an individual action or offer ID.

```python
print(space.space_id, run.run_id, run.snapshot_id, run.outcome)
print(run.manifest["outcome"])
for row in run.coverage():
    print(row["goal_id"], row["outcome"], row["assessment_status"],
          row["group_complete"], row["diagnostics"])

panel = run.goal("panel")
if panel.accepted("representation"):
    rendered = panel.output("representation")
    print(rendered.media_type, len(rendered.data))
if panel.accepted("group"):
    for ref in panel.output("group"):
        print(ref.role, ref.member, ref.size)
```

The projection uses territory and aligned date. A column distinguishes the source indicator and dimensions, with a source date alongside the value. Incomplete assessment, unresolved properties or columns missing from an observed row can prevent the requested projection. The example uses the strict default. To accept a restricted view deliberately, the panel goal can specify `parameters={"allow_partial": True}`. Review and submit that changed request separately. Even with this permission the projection rejects duplicate assignments to one cell and requires a nonempty result.

Check assessment and coverage separately from execution. A successful run can have restricted coverage. An absent territory missing from every observed column does not become established by the agreement of the remaining columns. The saved wiki member in this request uses `table.csv` as its internal member name. Its visible filename may differ. The file offer names its panel from the goal and media type, giving `panel.csv`. A successful save records coverage and input identities. A matching filename alone cannot identify the run.

## 4. Finish reading a file offer

When all three selected members are available, the register contributes its CSV and a companion ending in `.descriptor.json`. The companion binds its description to the retained member. The panel contributes its borrowed CSV. The saved wiki group is outside this selection. The two offers can share a selection digest and still have different identifiers, package digests, deadlines and consumption states.

Use the offer while the result is open. The example below **reads and discards** the bytes for inspection. It can consume the whole offer. If the bytes are needed, use a suitable temporary destination during iteration and accept the copy only after successful exhaustion and the destination's own checks. Avoid exposing a partial copy as a finished result.

```python
for key in ("files", "bundle"):
    goal = run.goal(key)
    if not goal.accepted("offer"):
        print(key, goal.outcome, goal.diagnostics)
        continue
    offer = goal.output("offer")
    print(key, offer.descriptor.offer_id, offer.descriptor.selection_digest)
    print(offer.members)
    if offer.descriptor.mode == "zip":
        print(sum(len(block) for block in offer.chunks()))
    else:
        for name in offer.members:
            print(name, sum(len(block) for block in offer.chunks(name)))
    print(offer.consumed, offer.state, offer.closed)
```

For individual files, consume each named payload. For ZIP, the member names describe the entries inside one payload, `selection.zip`. Iterate the archive once. There is no separate ZIP stream for each displayed entry.

A final block can reach the caller before the final size and digest check. Stopping at that block can leave even a one-block file unconfirmed. Exhaust the iterator and handle any failure before relying on the copy. A changed staged file, an ended lease or cancellation can interrupt the read. The example propagates errors. If it stops on the first offer it establishes nothing about consumption of the second.

The default lifetime is 3,600 seconds. A supplied `lifetime` in the delivery goal's parameters must be finite, positive and at most 86,400 seconds. Preparation uses part of that time. The offer can expire inside an open result. Closing the result also closes the offers and releases borrowed data. Check `closed` as well as `state`. An earlier `consumed` label is not a new reading grant or confirmation at another destination. For a separate product delivery with a delivery ID use [the delivery inquiry](02-Current-product-delivery.md#1-what-was-recorded).

If an offer led to a direct recipient transfer, [match its members to the obligations in the saved plan](../../06-Plugins/02-Binding-and-use/01-Current-recipient-transfers.md#2-what-was-supposed-to-arrive).

For a [CSV generated from a Universe snapshot](../04-Integration-and-calculation/05-Current-Universe-reads.md#6-how-can-i-obtain-a-file-without-opening-a-writer), check the selected rows separately. The query offer carries one generated member.

## 5. Reopen the receipt and read a file

For the completed local example, close the writer and use a clean, idle space. Supply the original root, `expected_space_id`, managed `run_id` and `expected_snapshot_id` from your records. Opening the read-only catalogue may fail if the space is busy, inconsistent or needs recovery. Resolve that condition with the owner. Do not remove lock or journal files to force an opening.

```python
from stratbox.sdk import DataSpace

with DataSpace.read_only(root) as reader:
    if reader.space_id != expected_space_id:
        raise ValueError("Different data space")
    with reader.open_result("statistical.goals", run_id) as saved:
        if saved.snapshot_id != expected_snapshot_id:
            raise ValueError("Different result snapshot")
        print(saved.outcome, saved.manifest["outcome"])
        for key in ("register", "panel"):
            goal = saved.goal(key)
            print(key, goal.outcome, goal.diagnostics)
            print(saved.coverage(key))
            for use in saved.output_uses(key):
                print(use["port"], use["position"], use["key"])
            if goal.accepted("group"):
                for ref in goal.output("group"):
                    print(ref.role, ref.member, ref.size)
```

The inquiry checks the recorded run and inventory. A use with no member key can record a port identity without retaining the value. `saved.goal("panel").uses("representation")` can still explain such a use inside this context. It cannot provide the earlier live representation. A recorded, expired port can raise `goals.expired_lease` on output. An absent port can raise `KeyError`.

### Verify the retained panel bytes

The preceding read-only inquiry does not open every file body. To check the saved wiki table, add this block **inside** the open `saved` context after the identity checks. Set `byte_limit` to an appropriate positive byte allowance for the full in-memory read. Use the specific panel group, since a run can contain other wiki products.

```python
panel = saved.goal("panel")
if not panel.accepted("group"):
    raise ValueError("No complete retained panel group")
refs = [r for r in panel.output("group") if r.role == "wiki"]
if len(refs) != 1 or refs[0].member != "table.csv":
    raise ValueError("Unexpected panel membership")
ref = refs[0]
if ref.size > byte_limit:
    raise ValueError("Panel exceeds the read allowance")
body = reader.read(ref)
print(ref.key, len(body))
```

This read checks length and digest. A historical member or an absent visible projection can be read from its retained object if available. A present, changed current file still fails the check. A successful read establishes the retained bytes. Inspect their coverage and dates before using them.

The ordinary writer's `space.open_result("statistical.goals", run_id)` takes a different path. It verifies members and may materialize a missing projection. `space.saved_runs("statistical.goals")` filters for successful runs and skips some unreadable entries. A missing entry there cannot settle what happened. Use the exact ID when available.

## 6. Diagnose a failure before repeating work

| Observation | Check first | What can still work |
| --- | --- | --- |
| The legal input failed | Inspect the legal decision and its diagnostics. Both panel and offers depend on that input. | Independent SME records and the microenterprise dataset may have succeeded. |
| The register write failed | Check `register` group completeness. Both offers require this group. | The panel can still render and be saved. |
| Only the panel save failed | Check the panel outcome and its live representation separately. | The offers use the representation. Both can still succeed. |
| The offer failed or expired | Check that goal, member identities, deadline and limits. | A retained group can support a new offer after fresh checks. The borrowed panel has no automatic renewal. |
| Execution is `unknown` | Read `step_failures` when present in the manifest and the retry indication. Resolve the specific effect with the responsible owner. | Preserve independent confirmed evidence. Avoid repeating an uncertain write. |
| No result returned | Check the managed run identity and any existing receipt. A session failure can prevent normal completion. | A missing reply alone cannot establish that no write occurred. |

### Offer just the retained register again

This optional action stages new temporary files. Use it only when permitted, inside the verified read-only context with the original `reader` and `saved` open. The example consumes the files for inspection and discards the bytes. The earlier borrowed `panel.csv` is absent.

```python
if saved.goal("register").accepted("group"):
    selected = saved.selection(("register", "group"))
    with reader.offer(selected) as fresh:
        for name in fresh.members:
            print(name, sum(len(block) for block in fresh.chunks(name)))
        print(fresh.consumed, fresh.state)
```

For **recalculation**, check both source inputs. A saved register and a saved panel do not supply a missing legal dataset. Where a previous acquisition was meant to enable an offline repeat, verify that it also retained the required legal records and that both selections still qualify. A new review can reveal a missing input. Opening an old receipt cannot recreate it.
