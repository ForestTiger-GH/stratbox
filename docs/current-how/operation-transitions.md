# Build, verify and deliver a data selection

Use this guide to choose a transformation, reproduce an earlier result and transfer it without adding a delivery copy to the data space. See the [operator guide](data-space.md) for root ownership, network policy and manual intake.

## Choose the contract

A command performs an individual action. An operation promises one useful result, possibly a group of inseparable outputs. A scenario combines operations and a cascade combines scenarios. A transition belongs to the operation contract. It describes one complete alternative, including ports, required calls, guards, output groups and the actions required to accept or retain the result.

The function describes the work. The position describes what the user can infer from the data. A CSV holding fields from a DBF and a CSV containing interpreted balances can look alike. The first requires decoding evidence, the second requires a source method and a precise observation scope.

| Position | Meaning | Example of evidence |
|---|---|---|
| `external` | Publisher, local input or transfer boundary | Publisher issue, capture instant or recipient acknowledgement |
| `originals` | Exact published material | Byte identity and occurrence |
| `readables` | Admitted machine-readable transcription | Source identity and transcription evidence. The DBF conversion discussed below supplies separate technical evidence. |
| `records` | Values in the source's coordinate system | Issue, table, row grain, units and method |
| `universe` | Integrated facts, contributions, conflicts or qualified derivations | Pinned snapshot, model, reference editions and parent facts |
| `wiki` | Representation prepared for a particular use | Product profile, accepted inputs, completeness and member identities |

Only the last five are managed data positions. Shared reference editions and placement information live in `_registry`. The external boundary has no directory. The [position matrix](https://github.com/ForestTiger-GH/stratbox/blob/c147c04997af1f4719a446149fdd91159fe24758/src/stratbox/shared/data/space/positions.py) classifies all 36 pairs. A permitted pair still needs a concrete method, a suitable source and an admissible request. A direct source-to-records route can decode and validate data entirely in memory. An integrated snapshot or a report from an original requires intermediate semantic work.

## Discover operations

```python
from stratbox.sdk import DataSpace, StrategyBox

with StrategyBox(provider_discovery=False) as box:
    page = box.discover(
        kind="operation",
        function="extraction",
        input_role="originals",
        output_role="records",
        target="rosstat.population_municipalities",
        availability="applicable",
        limit=20,
    )
    for entry in page.entries:
        print(entry["function"], entry["transitions"])
```

All constraints must match one alternative. An input from one case and an output from a second case cannot satisfy a query together. The catalog describes defined capabilities and applicable target bindings. Use managed preflight for inventory, policy and actual reachability. A client can page with `next_offset`, bound the answer with `max_bytes` and retain the catalog identity alongside a plan. Reinspect the plan when the snapshot changes.

## Work with the monthly FNS registers

A source date identifies an observation. A comparison date selects a boundary. The SME observation for 2026-11-10 retains its tenth-of-month date in every native record. Its additional comparison date is 2026-12-01. The 1-YUR release for 2026-12-01 uses that same boundary. A monthly workbook labels the column 2026-11-30. Only the display layer subtracts the day. The calendar inverse identifies a candidate issue. Publication and availability require separate evidence.

| Target | Member or profile | Meaning |
|---|---|---|
| `fns.1yur` | `Y1`, `Y2`, `Y3` | Non-ceased entities, entities in bankruptcy proceedings and liquidations through bankruptcy, all legal forms. Y2 is absent in earlier layouts. Y3 is a published count with an unspecified accumulation interval. Keep it out of additive and stock comparisons. |
| `fns.1yur` | `R1`, `R2` | Compact all-forms Part I or reviewed Part I archive. Dated bindings resolve printed codes. |
| `fns.sme` | `M01`–`M03` | All registered subjects, legal entities and individual entrepreneurs. |
| `fns.sme` | `M04`–`M06`, `M07`–`M09` | Micro, small and medium entities for each class. M04 is corporate microenterprises. |
| `fns.sme` | `R3`, `R4`, `R5` | Corporate counters, seven regional counters or full register. A narrower requested selection has its own coverage. Controls can require extra cells. |
| `fns.register_subtotals` | `M02`, `M03`, `M10`–`M12` | A separate derived result from disjoint same-scope operands. Preserve each operand, date and source identity. |

The domain owns the [indicator and member definitions](../../src/stratbox/domains/fns/common/indicators.py), [dated field bindings and controls](../../src/stratbox/domains/fns/common/bindings.py) and [calendar](../../src/stratbox/domains/fns/common/calendars.py). Select the approved member and scope. A presentation cannot substitute an ad hoc unit conversion, territory match or indicator definition.

### Direct operations and verification

The following function takes a qualified native SME table with a resolved scope. For a regional archive use a verified R4 table. For corporate totals use a table with all required corporate operands. Direct calls return leased results. Keep their contexts open while passing values downstream.

```python
from contextlib import ExitStack
from stratbox.sdk import StrategyBox


def regional_csv(native):
    with StrategyBox() as box, ExitStack() as stack:
        def call(action, target, inputs, **parameters):
            run = box.invoke(action, target=target, inputs=inputs, parameters=parameters)
            return stack.enter_context(run).require()

        dated = call("operation.observations.standardise", "fns.sme",
                     {"dataset": native}, properties=("aligned_date",))
        facts = call("operation.observations.align", "fns.sme",
                     {"dataset": dated.output("dataset")}, use="regional",
                     languages=("ru", "en"))
        print(facts.output("assessment"), facts.output("unresolved"), facts.output("gaps"))
        print(facts.output("applications"))
        rendered = call("operation.product.render", "fns.sme.regional",
                        {"dataset": facts.output("dataset")},
                        format="csv", view_profile="aligned", allow_partial=False)
        return rendered.output("representation").data
```

For these targets both observation operations expose `dataset`, `assessment`, `applications`, `unresolved` and `gaps`. Standardisation computes the requested properties and their prerequisite closure. A date alone gives no authority to compare quantities. Alignment evaluates comparability for the requested purpose. Each receipt binds its added column to the native identity, coverage, prerequisites and rule. Inspect the result's qualifications before using a value. A regional result gives no automatic right to model integration.

Use `operation.calculate.formula` with `target="fns.register_subtotals"`, `inputs={"dataset": native}` and `parameters={"member": "M02"}` for the legal-entity subtotal. The result has its own `dataset` and lineage. A subtotal cannot overwrite a published count or recover a protected field by subtraction. A confirmed contradiction blocks the affected calculation.

| Operation | Input | Result and obligations |
|---|---|---|
| `operation.product.prepare` | `dataset` and the target product's `view_profile` | One reusable `view`. No implicit harmonisation. |
| `operation.product.render` | Exactly one of `dataset` or `view` | Prepares if needed, renders and calls `command.product.verify`. Returns the verified `representation` and its `assessment` together. Rendering requests no storage write. |
| `operation.product.retain` | Verified bytes passed as `product`, plus a bound destination | Persists the requested output through its own effect boundary. |

For `fns.1yur.regional` and `fns.sme.regional`, `native` retains source values, `standardised` asks for role, dimensions and indicator, and `aligned` also requires territory, quantity, aligned date, names and comparability. Use `allow_partial=True` to admit a qualified subset with explicit findings. Missing properties, duplicate cell coordinates or an empty useful set still fail. The transient `regional_mart` panel joins qualified columns on territory and aligned date. A source-date column accompanies each contribution. Its CSV is independent of the period workbook edition and its publication policy.

### Share work and deliver an exact group

The example requests published issues through registered network routes. It requires a network-enabled host. For a closed root, supply the matching retained inputs, set `network="offline"` and restrict `read_from` to the allowed positions. For a transient run, remove the two retention requests and select only the panel representation for delivery.

```python
from stratbox.sdk import Goal, Members, Ref, Request


def register_package(space, consume):
    boundary = "2026-12-01"
    selected = Members(Ref("register", "group"), Ref("panel", "representation"))
    request = Request(network="registered", forbid=("originals", "readables"), goals=(
        Goal("legal", target="fns.1yur", result="aligned", aligned_date=boundary,
             select=("Y2",)),
        Goal("micro", target="fns.sme", result="aligned", aligned_date=boundary,
             select=("M04",)),
        Goal("register", target="fns.sme", result="records", issue="2026-11-10",
             profile="R3", retain=("records",)),
        Goal("panel", target="regional_mart", result="wiki", profile="aligned",
             inputs={"columns": (Ref("legal", "dataset"), Ref("micro", "dataset"))},
             retain=("wiki",)),
        Goal("files", action="operation.delivery.files", inputs={"selection": selected}),
        Goal("bundle", action="operation.delivery.zip", inputs={"selection": selected}),
    ))
    plan = space.prepare(request)
    review = space.preflight(plan)
    print(review.counts)
    with space.run(plan) as result:
        for key in ("files", "bundle"):
            goal = result.goal(key)
            if goal.accepted("offer"):
                consume(key, goal.output("offer"))
            else:
                print(key, goal.outcome)
        print(result.coverage())
```

The host consumes each offer inside the result context. For files iterate `offer.members` and read `offer.chunks(name)`. For ZIP use `offer.chunks()`. The retained statistical group includes its CSV and matching descriptor. The transient panel contributes its verified CSV. A shared membership decision can support independent offers and consumption states. Missing required members block that delivery while unrelated accepted results remain available. Temporary members expire with their lease. A durable group can be selected again from its registered references.

The period routes `ru-core` and `ru-macro` pass the admitted register tables through the same domain rules. Explicitly pinned statistical groups reopen through the registered inverse. Historical wide archives retain their declared issue and limited scope. Ambiguous perimeters stay in coverage evidence. The period product controls sheet order, names and month-end labels. Use [the parity test](../../tests/integration/space/fns/test_regional_parity.py) to compare direct, managed and period coordinates, [the joint request tests](../../tests/integration/space/fns/test_goal_matrix.py) for shared work and [the transfer tests](../../tests/integration/space/fns/test_goal_delivery.py) for group lifetime.

## Prepare a form and inspect what happened

The examples use an established local root. For a cold offline run, place the issued archive `101-20260401.zip` in the folder returned by `space.incoming("cbr.reporting_forms.f101")`.

```python
from stratbox.sdk import DataSpace

root = "stratbox-data"
with DataSpace.open(root, create=False, mode="offline") as space:
    plan = space.prepare(
        "build", target="cbr.reporting_forms.f101", issue="2026-04-01",
        output="records", retain=("technical",), goal_id="balances",
    )
    review = space.preflight(plan)
    print(review.counts, review.gaps)
    result = space.run(review)
    print(result.outcome, result.coverage("balances"))
    print(result.primary("balances"))
    print(result.members(position="technical"))
    print(result.evidence("balances"))
    run_id = result.run_id
```

Preparing freezes the caller's logical arguments. Preflight inspects the current selection. Passing a goal review to `run` requires the same inventory witness at execution. Passing the original plan resolves inventory afresh. For a single call, `space.build(target, output="records", issue=...)` combines these steps. For background work use `handle = space.submit(plan)`, inspect `handle.progress()` and retrieve `handle.result()`. Changing a bound request requires a new plan.

The DBF task uses the `technical` artifact role under `.stratbox/technical/`. The converter retains each selected CSV with its preservation companion. A mechanical conversion cannot qualify a transcription or grant independent statistical authority. A missing companion, incompatible encoding policy or an incomplete reconstruction blocks physical replay. The interpreter checks source meaning before committing records. Such a run can satisfy the records goal and a later technical request while leaving an exact original request open. Request `retain=("originals", "technical")` when all three must remain available.

For a fixed conversion use `space.run("operation.dbf.export_csv", target=..., issue=..., execution="required")`. Required execution rejects a shortcut that would only reuse the result. The guarantee applies to the selected operation. Earlier compatible material can still be reused. A dated historical office request requires its own capture. A fresh live page cannot establish an earlier state.

## Resolve years and paired outputs

```python
with DataSpace.open(root, create=False, mode="offline") as space:
    result = space.build(
        "rosstat.population", years=range(2012, 2026), output="records",
        select="municipalities", coverage="partial", goal_id="municipal",
    )
    for unit in result.coverage("municipal"):
        print(unit["issue"], unit["target"], unit["status"], unit["reason"])
    print(result.primary("municipal"))
```

The family resolves each requested year independently, preferring an eligible bulletin. Use `rosstat.population_municipalities` for the bulletin alone, `rosstat.population_operational` for the other channel or `selection="all_channels"` for all supported occurrences. A later higher-priority publication can change the choice even if the earlier estimate has ready records. A pinned selection preserves its earlier claim. A conflict requires evidence to distinguish editions. File modification time supplies no editorial precedence.

The SDK first retains the exact parent. Both regions and municipalities must be present in one accepted build. A malformed second table prevents publication of the pair. Selecting one table then exposes one primary output. A warm request may read only the selected body while retaining the identities of the group. To request the operation explicitly, use `space.run("operation.rosstat.population.extract", target="rosstat.population_municipalities", issue="2024", select="regions")`.

Use `space.build(goals=[...])` for ordered source objectives under one policy. Compatible objectives share work. A goal spanning several years retains one decision per occurrence. Search bounds, missing input, incompatible evidence and publisher restrictions have separate outcomes. With `coverage="complete"` a missing required unit fails the request. With `coverage="partial"` accepted units can remain usable. A request with no verified unit fails in either mode.

## Interpret results

| Accessor | Meaning |
|---|---|
| `primary(goal)` | Ordered verified primary files or operation values |
| `files()` | Paths for the main file results |
| `files(role=None)` | All selected file paths, including technical companions |
| `members(position="records")` | Exact member references at a position |
| `output_uses(goal)` | Logical assignments, including supporting material, intermediates, evidence and diagnostics |
| `actions()` | Managed action occurrences and their retention context |
| `open_result(task, run_id)` | Reopen the verified receipt under the actual task ID |

Use `sources_batch` for heterogeneous members. Each child has its own outcome, assignments and request digest. Retrieve a particular occurrence with `space.open_batch_child(batch.run_id, ordinal)`. A single physical file can have different purposes for multiple goals or children. Physical deduplication retains those uses. A calculation or a slice can return session values without files. Its proof remains available after closing. To obtain those values again, submit a fresh request against the recorded input. A committed Universe snapshot can also be reopened directly.

Eight task specifications cover `cbr_originals`, `frank_rg`, `dbf_csv`, `banking_forms`, `industry_apk`, `escrow_history`, `kep2` and `regional_mart`. Use the [notebook guide](notebook-task-routes.md) for their input and profile options. Delivery and representation are different requests. A satisfied product can be downloaded again without building the product again.

## Integrate, compare and derive

Integration verifies the selected records and model even for a cached snapshot. Agreement can give one fact several sources. Competing versions remain visible as conflicts. A row outside the approved mapping remains a contribution with a restriction. Strict integration refuses an unresolved selection. Choose the exact regional table if municipality mapping is outside the question.

The following function expects two verified file references in an open space. The numerator comes from the territorial office series. The denominator comes from the regions member of the corresponding population release. Supply the reviewed entity and reporting perimeter for 1 January. The profile uses a separate mapping and preserves the office component set appropriate to the date.

```python
def january_density(space, offices, population, entity, perimeter):
    scope = {"coordinates": ({"date": "2024-01-01", "entity": entity,
                              "perimeter": perimeter},)}
    bindings = space.density_model(offices=offices, population=population)
    source = space.stationary_offices_per_100k(
        scope=scope, offices=offices, population=population,
    )
    integrated = space.run(
        "operation.universe.integrate", refs=(offices, population), **bindings,
    )
    parent, = integrated.primary()
    expected = source.values["proof"]["scope_identity"]
    model = space.stationary_offices_per_100k(
        scope={**scope, "expected_basis": expected}, snapshot=parent["snapshot_id"],
    )
    if model.outcome != "succeeded":
        return model
    saved = space.run(
        "operation.universe.derive", snapshot_id=parent["snapshot_id"],
        dataset=model.dataset, gaps=model.values["gaps"], strict=True,
    )
    child, = saved.primary()
    return space.build(
        "regional.stationary_offices_per_100k.table",
        output="wiki", snapshot_id=child["snapshot_id"],
    )
```

The rate is the total number of stationary offices divided by the positive permanent population, multiplied by 100,000. A reported zero numerator is a valid zero. A missing component, a suppressed token such as `4**`, unmatched territory or zero denominator yields a gap. Equal numerical rates cannot resolve different observation dates or perimeters. A valid aggregate of disjoint territories uses summed counts and summed populations. For example, 10 offices for 50,000 people and 20 for 200,000 give 12 per 100,000 across both territories. The average of the displayed rates is 15.

The separate `office-density` product accepts a complete verified derivation. Its CSV carries actual January dates, entity, perimeter, counts, rate and model identities. There is no monthly interpolation. The ordinary `ru-core` and `ru-macro` workbooks retain their existing content. To inspect just the model use `space.universe.slice(snapshot_id, query)` and pass its `next_cursor` with the same query. Changing the filters or snapshot invalidates the cursor. Use `projection="facts"` and `statuses=("accepted",)` in a query mapping to select admitted integrated facts.

## Download the same bytes as individual files or ZIP

Close the writer before opening the idle read-only catalog. Inside a running writer session use its own `freeze` and `offer` methods. The example uses the successful form run above. The host supplies the two consumer functions and must finish reading before leaving each context.

```python
def download(root, run_id, consume_file, consume_zip):
    with DataSpace.read_only(root) as space:
        result = space.open_result("build", run_id)
        frozen = space.freeze(result, goal="balances")
        with space.offer(frozen, operation="operation.delivery.files") as files:
            for name in files.identities:
                consume_file(name, files.chunks(name))
        with space.offer(frozen, operation="operation.delivery.zip") as archive:
            consume_zip(archive.path, archive.sha256)
```

Both operations use the same verified members and frozen relative names. For a folder use `space.freeze("records", mode="folder")`. For an exact registered revision pass its file reference. To export selected model data use `space.freeze(snapshot_id, mode="query", query={"projection": "facts"}, columns=("entity", "value"))`. Only the projected CSV travels. The database, registry and unrelated snapshots stay in the space.

| Mode | Guarantee |
|---|---|
| `exact` | Selected files in their requested roles |
| `folder` | Registered visible files under a folder, with optional shallow selection |
| `edition` | One coherent product build and its required members |
| `replay` | Closure of a supported technical selection with its preservation evidence |
| `query` | Bounded CSV projection of one verified model snapshot |

The shortcuts `space.export_files` and `space.export_zip` also select the collection replay profile for the DBF and CBR originals tasks. Pass `mode="exact"` for only the primary members. A ZIP issued by the publisher stays an opaque source member. A ZIP created for the user lives in temporary storage outside the managed hierarchy. Closing, cancelling or expiring the offer releases that storage. The upper bounds are 10,000 members and 16 GiB. Generated query CSV is limited to 64 MiB. The default lifetime is one hour. `space.clean_transfers()` handles abandoned scratch subject to ownership and live-lock checks.

Availability, full stream consumption and recipient acknowledgement are separate facts. For a provider implementing `precondition`, `send` and `lookup`, call `plan = offer.plan_send(provider, target=target, journal=journal)` and `report = offer.send(provider, plan=plan, journal=journal)`. Store the journal outside the data root. The provider enforces the destination token at write time. It returns evidence for the precise attempt at the requested level of `accepted`, `delivered` or `stored`. Preserve the attempt ID. On an uncertain response call `space.reconcile_transfer(provider, journal=journal, attempt_id=plan.attempt_id, ordinal=0)` for the relevant occurrence before any repeat. Reconciliation checks destination evidence without recreating the payload.

## Migrate a closed root

```python
from stratbox.sdk.space.migration import plan_migration, apply_migration, verify_migration

plan = plan_migration("existing-data", "new-data")
print(plan.required_bytes, plan.historical, plan.unresolved)
if not plan.unresolved:
    counts = apply_migration(plan)
    print(counts, verify_migration("new-data", expected_space_id=plan.space_id))
```

Use disjoint local roots with an existing parent directory. Close all writers and settle unknown attempts first. Keep free space for the retained copy and additional rebuilt database pages. The plan identifies the source inventory. Applying it resumes a matching staging checkpoint and rejects changed inputs. Verification precedes the final directory rename. Select the new root explicitly after verification. Retain the old copy as recovery evidence and keep just one authoritative writer.

Historical run manifests without verifiable output assignments remain audit evidence. A caller can explicitly select qualified members or rebuild a fresh request. Migration never guesses the primary output from file order. Earlier Universe snapshots are rebuilt from pinned records under a new identity, with the original retained and contributor projections compared. Missing or unprovable data blocks cutover.

## Implementation and verification references

The [transition compiler](https://github.com/ForestTiger-GH/stratbox/blob/c147c04997af1f4719a446149fdd91159fe24758/src/stratbox/actions/catalog/transitions.py), [bounded planner](https://github.com/ForestTiger-GH/stratbox/blob/c147c04997af1f4719a446149fdd91159fe24758/src/stratbox/sdk/space/planning/solver.py), [goal tests](https://github.com/ForestTiger-GH/stratbox/blob/c147c04997af1f4719a446149fdd91159fe24758/tests/integration/space/test_goal_planning.py), [transfer tests](https://github.com/ForestTiger-GH/stratbox/blob/c147c04997af1f4719a446149fdd91159fe24758/tests/integration/space/test_transfer_selection.py) and [model tests](https://github.com/ForestTiger-GH/stratbox/blob/c147c04997af1f4719a446149fdd91159fe24758/tests/integration/space/test_universe_transitions.py) document the implemented boundaries and the assertions intended to protect them. These examples describe local execution. No external delivery provider is provisioned automatically.

## Anchored local transcription

`operation.publication.transcribe` requires an explicitly configured local
`transcription` provider. Its `local_only` attribute must be true. It implements
`transcribe(data, claim)`, returning a mapping with the identical `claim`
and an ordered list of `blocks`. Each block supplies the source byte range
`[start, stop)`, nonempty `text` and integer `confidence` in basis points.
The adapter is trusted host code. No model is downloaded and no service is
called by default. A provider must never send publication bytes outside the
authorised host.

```python
with DataSpace.open(root, mode="offline", providers={"transcription": adapter}) as space:
    draft = space.transcribe(target, issue, reference=source_ref, profile={
        "profile": "table", "model": model_id, "provider": adapter_id,
        "minimum_confidence": 9800})
    # Inspect the draft and its below_threshold block indices before accepting it.
    review = review_in_host(draft)
    ref = space.retain_readable(draft["publication"], claim=draft["claim"], review=review)

with DataSpace.open(root, mode="offline") as space:
    checked = space.open_readable(ref)
```

The independent review supplies `sha256` of the exact transcription bytes,
`reviewer` and `decision` (accepted or rejected). Review attribution is an
assertion by the host. A rejected or pending rendition cannot be admitted
through the managed writer. Reopening verifies the source identity and
rendition digest without the provider. A transcription confers no statistical
authority. The low-level `operation.readables.open` can inspect a draft
and `operation.readables.retain` can export verified rendition bytes to
an explicit artifact destination independently of managed admission.

### Named transcription and review

`Goal(result="readables")` can share an original with a records consumer.
Supply a reviewed provider profile via `parameters={"transcription": profile}`.
Equal profiles on the same material use one conversion. The provider returns a draft.
A second request can check an explicit review of its exact digest and retain only the result.

```python
with space.build(target, issue=day, output="readables", material=raw, filename=name,
                 parameters={"transcription": profile}) as draft:
    result = draft.goal("goal-0")
    publication = result.output("publication")
    claim = result.output("claim")
    confidence_findings = result.output("evidence")["below_threshold"]

# Supply the independent review decision and reviewed SHA-256 after examining the draft.
with space.build(target, issue=day, output="readables", publication=publication,
                 claim=claim, review=review, retain=("readables",)) as accepted:
    pin, = accepted.goal("goal-0").output("group")
with space.build(target, issue=day, output="readables", reference=pin) as reopened:
    evidence = reopened.goal("goal-0").output("evidence")
```

With a direct `Request`, include `readables` in `read_from` when replaying a reviewed pin.
Replay checks the exact source occurrence and review without acquiring the publisher or a model.
