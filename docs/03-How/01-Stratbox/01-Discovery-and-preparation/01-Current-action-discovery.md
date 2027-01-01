# Finding an action in the current Stratbox SDK

**The first 100 entries of the standard catalogue contain no operations.** If you know the identifier, start with `box.describe`. If you want to compare operations, use `box.discover(kind="operation")`. A match identifies a candidate. It can still lack the inputs, method or permission needed for a particular request.

This guide describes the local Python SDK in Stratbox `26.1229.1437` at revision `8dd5bc5f`. It follows the published definitions and control flow. The examples stop before submission. The counts apply to the unmodified standard catalogue at this revision. An installed copy, a supplied catalogue or a temporary extension can give a different population.

For a publisher name or source ID, [use the source catalogue](07-Current-publisher-sources.md). It distinguishes series and publication feeds.

If you have a task name such as `escrow_history`, [look it up in the analytical task catalogue](02-Current-analytical-task-catalogue.md). Its standalone and managed options follow separate rules.

## Contents

1. Find a definition by name or by page.
2. Diagnose an empty filtered search.
3. Check one extraction against the intended source.
4. Recover details missing from a short description.
5. Inspect a prepared request and the checks still outstanding.

## 1. Find a definition by name or by page

In a notebook, check `stratbox.__file__` and `stratbox.__version__` after `import stratbox`. If the SDK import fails, [check the copy loaded by the kernel](../04-Integration-and-calculation/01-Current-quarterly-workflows.md#12-preview-and-invoke-through-the-sdk). A failed import gives no search result.

```python
from stratbox.sdk import StrategyBox

with StrategyBox() as box:
    snap = box.snapshot
    first = box.discover(snapshot=snap)
    print(first.offset, len(first.entries), first.total, first.next_offset)
    if first.next_offset is not None:
        second = box.discover(snapshot=snap, offset=first.next_offset)
        print(second.offset, len(second.entries), second.total, second.next_offset)

    matches = box.discover(kind="operation", query="timeseries.aggregate",
                           snapshot=snap)
    print(matches.total, [item.get("id") for item in matches.entries])
    action = box.describe("operation.timeseries.aggregate", snapshot=snap)
    print(action.get("summary"), action.get("contract_scope"))
```

With the default page size and no overall byte limit, expect `0 100 192 100`, then `100 92 192 None`. Definitions are sorted by identifier. The first page contains three cascades and 97 commands. The second has the remaining 14 commands, 69 operations and nine scenarios. The command and operation ending in `timeseries.aggregate` occupy positions 101 and 179 respectively, counting from zero. The operation calls the command. Use the full identifier for the intended layer.

A text query looks for a substring in the identifier and summary, ignoring case. The words `missing values as zero` occur in the longer description of this operation. Searching for those words will miss it. Exact lookup of an absent identifier raises `catalog.unknown_action`.

For a longer list, retain the same snapshot and filters and keep passing the returned `next_offset` until it is `None`. To keep one scope across calls, make those calls inside the same `with` block. Use a nonnegative integer offset and an integer limit from 1 to 200. A page at offset 192 can be empty with a total of 192. Start at offset zero after changing a filter, the catalogue or an extension. With a temporary catalogue, keep the actual snapshot returned by `box.overlay` and pass it explicitly. Omitting `snapshot` on an ordinary search uses the base catalogue. A closed box raises `sdk.closed`.

### The earlier plan names an action I cannot find

A local analytical workflow can use a temporary catalogue. Three operations in this version illustrate the difference.

| Identifier absent from the standard list | Where it can appear |
| --- | --- |
| `operation.analytical.receive_file` | Receiving a supplied local original, including a banking form |
| `operation.analytical.retain_archive_members` | Unpacking and retaining selected archive members |
| `operation.analytical.retain_file` | Retaining local file contents, for example when preparing a bundle |

If you have the original snapshot, compare its `identity` with the earlier `catalog_identity`. With a matching snapshot called `selected`, try `box.describe("operation.analytical.receive_file", snapshot=selected)` for that exact identifier. A different temporary catalogue may contain only one of the other entries. A base search can still return no match.

If you have only the prepared plan and its original box is still open, try `box.describe_plan(plan)` and inspect the catalogue and plan identities in section 5. A live plan can keep its own selection available to that box. If you have only a printed identifier after restart, you cannot recover the earlier selection from the name alone. Do not start a receive or retention operation to determine whether it ran before.

### Why can the name match and the plan fail?

Compare three things separately. The identifier finds an action in one catalogue. Its definition describes that action. The prepared plan depends on the **whole selected catalogue** and the build.

If you still have two trusted local snapshots, `selected` and `other`, and the earlier `plan`, use this comparison in the same interpreter. It reads the definitions even when a short search result omitted a field.

```python
name = plan.action_id
for snap in (selected, other):
    action = snap.actions.definitions.get(name)
    print(name, action.fingerprint if action is not None else "absent")
    print(snap.identity, snap.identity == plan.catalog_identity)
```

For example, adding a file receipt operation can leave the definition of `operation.timeseries.aggregate` unchanged. The two action fingerprints then agree while the catalogue identities differ. Use the catalogue that matches the plan. To compare the definitions themselves when both exist, use `selected.actions.get(name) == other.actions.get(name)`. Even identical definitions leave the source edition, inputs and runtime conditions to check.

When the catalogue itself failed to form, look at where the repeat occurred.

- Assembly of the standard list rejects any repeated identifier with `catalog.duplicate_id`.
- A temporary extension compares definitions under that identifier. An equal repeat passes this check. Changing even the summary of the aggregation operation can give `catalog.conflicting_definition`. The extension cannot select a winner by argument order. Two separate catalogues can each have an entry under that name.

For a plan that already exists, [check which catalogue the report describes](#which-catalogue-does-the-report-describe).

### Why can a selected command still be unavailable?

In `typed_overlay.py` the temporary catalogue adds a scaling command and its own validation error. Keep the returned snapshot for both description and preparation. The method name `typed_overlay:scale` asks the runtime for a top-level module called `typed_overlay`. Importing the example through `examples.typed_overlay` alone does not register that name. Check the trusted module and its location before asking for method resolution. A source export can [omit the examples](05-Current-library-copy.md#2-check-the-expected-files).

The default factor is two. A successful input of 3 gives 6. Input −1 should reach the method and produce `example.scale.negative` with the admitted integer in its context. Find that code among the result's diagnostics. Use `box.describe_diagnostic(result, occurrence.diagnostic_id)` for the selected meaning and context. A failure to load the method cannot demonstrate that rule. A zero exit from the example can include the expected negative result.

## 2. Diagnose an empty filtered search

First remove the transition filters. Keep only the text query and, if known, one of `command`, `operation`, `scenario` or `cascade` as `kind`. A transition describes one way an **operation** can accept inputs and produce results. Adding `function`, `input_role`, `output_role`, `target`, `use`, `method` or an availability level other than `defined` restricts the search to matching operations. A command can disappear solely because of that restriction.

| Requested availability | What a search of the local catalogue can show |
| --- | --- |
| `defined` | With transition filters and neither target nor method, look for general cases. A target or method can select bindings. Without transition filters the search covers the definitions themselves. |
| `applicable` | A matching case has a binding. That still leaves the actual material and checks to examine. |
| `reachable` | Static discovery returns no entries. A successful lookup at the preceding level still leaves reachability unknown. |
| `satisfied` | Static discovery also returns no entries. It has no evidence of an accepted result. |

Check the spelling of the function and roles separately. The last two searches can return before validating those terms. For example, `originals` is a data position. `material` is the input name in the next example. A filter for the role takes the former.

An unsupported kind gives `sdk.kind_invalid`, an invalid page gives `sdk.page_invalid` and a non-string query other than `None` gives `sdk.query_invalid`. With a nonempty but unknown target name a search can simply find nothing. Describing a known action with that target asks for a domain record. Check `catalog.target_unknown` or `catalog.target_ambiguous` there. If a name refers to several kinds, establish which object you intend. For example, use `SeriesTarget("fns.sme")` from `stratbox.actions.model.targets` for a series lookup. Index matching alone uses the identifier.

## 3. Check one extraction against the intended source

Suppose you want observations from the original publication of small business statistics. Here the series is `fns.sme`. The next example inspects the catalogue only. It needs no copy of the input file.

```python
from stratbox.sdk import StrategyBox

name = "operation.series.extract_any"
source = "fns.sme"
filters = dict(function="extraction", input_role="originals",
               output_role="records", target=source, availability="applicable")

with StrategyBox() as box:
    snap = box.snapshot
    page = box.discover(kind="operation", query=name, snapshot=snap, **filters)
    print(page.total, page.next_offset)
    variants = snap.transitions.find(operation=name, **filters)
    for variant in variants:
        print(variant.case, variant.asset_id, variant.source_profile, variant.digest)

    for level in ("applicable", "reachable", "satisfied"):
        print(snap.transitions.assess(operation=name, target=source,
                                      asset_id="statistics", source_profile="sme",
                                      availability=level))
    print(snap.transitions.assess(operation=name, target=source,
                                  source_profile="legal"))
```

The page counts matching **definitions**. The second lookup returns individual variants and takes an exact operation name. Check `material`, asset `statistics` and source profile `sme` together. The assessments for that combination are `applicable`, `unknown_reachability` and `unmet_evidence`. The last call gives `unsupported_profile`. The nearby legal-entity series `fns.1yur` uses profile `legal` and asset `main`. Those facts cannot be combined with the first series. An operation with no binding for the target at the requested binding level gives `no_capability` before the profile comparison.

Compare the following fields in the operation's `transitions["entries"]` when reading the projected description. In a discovery page, first locate an entry with `id` equal to `name`. Section 4 covers an abbreviated entry.

- Use the case, `identity`, target, method, asset and source profile from **one row**. The row identity corresponds to the native variant's `digest`. The action and the whole catalogue have their own identities.
- `material`, `physical` and `tables` are different input cases here. Only the first has the `originals` position. A filter on a role and a filter on a use must match one case, but they can refer to different ports in it.
- Read `together`, `required_checks` and `obligations`. Here `dataset` and `assessment` go together and validation is required. The assessment port can appear optional in the general output list. Asking for just that assessment still requires the dataset in the selected group.
- Check applicable formats and dates where supplied. Inspect the actual source, edition and period before use. A matching entry does not prove that the local file belongs to this series or that all expected observations are present.

If selection reports `definition.transition_unavailable`, check the supplied input names and values, profile, target and any `transition_case` and `transition_digest` in the parameters. Both zero and multiple matches can fail. A digest from a different target can fail even with the same case name. Return to the chosen snapshot and resolve the discrepancy before preparing another request.

### Why did an effect search find a case that forbids it?

A search can find every general case of an operation whose **full contract** mentions a possible write. Check the selected case's own limit before relying on that result. The ordinary catalogue has 69 operations and 95 general cases before target bindings. A search page counts operations once each.

For example, the following inspection uses the transition index on an open box. The `effect` filter belongs to that index. It is absent from the arguments of `box.discover`.

```python
from stratbox.sdk import StrategyBox

with StrategyBox() as box:
    snap = box.snapshot
    for name in ("operation.publication.watch", "operation.publication.collect"):
        for item in snap.transitions.find(operation=name, effect="storage.write"):
            print(name, item.case, sorted(item.effects))
            print(item.transition.allowed_effects)
```

For both default cases, expect `storage.write` in the first line together with `network.read` and `publication.record`. The second line permits only the last two. The shared source check can store material on another path with a destination. These two callers give it a baseline and, for collection, a query. They supply no such destination. A prepared case with an effect outside its explicit list would fail its effect check.

An empty allowed list excludes all declared effects at this check. A value of `None` leaves this particular list constraint unset. Neither gives the caller any new right. Check the actual target, guards, provider access and [prepared request](#5-inspect-a-prepared-request) separately.

When reading a full `box.describe` result, compare these collections on the same catalogue.

| Field | What its entries count |
| --- | --- |
| `contract.direct_calls` | Distinct child actions in the authored body, including nested repeats |
| Top-level `possible_calls` | The declared set of actions a recipe may need in addition to the body, which can overlap the direct calls |
| `contract.possible_calls` | Distinct descendants through both routes, excluding the starting action |
| `contract.effects` | Distinct effect labels over that whole scope including the starting action |

For example, `operation.processing.apply` has no calls in its initial body and names all 111 standard commands as possibilities. A fulfilled decision can use accepted evidence without a command. A description alone cannot show whether a particular branch ran. Read every page of the relevant collection as explained below.

## 4. Recover details missing from a short description

There are three independent questions. Are there more actions? Are there more members of this action? Did all the requested fields fit?

| Where to look | What to do next |
| --- | --- |
| `page.next_offset` | Continue the same search for **actions**. The page's `truncated` flag only reports this continuation. |
| `detail_page` inside a description | Read `counts`. Call `box.describe` for the same action, target and snapshot, changing the detail offset. Maps such as inputs, outputs and parameters use this slice. |
| A collection such as `transitions`, `fulfillment` or `access_requirements` | Check its own `total`, `entries` and `next_offset`. The general detail counts omit some collections, including `fulfillment`. |
| `truncated` with a reason such as `bytes`, or `__truncated__` | Check the enclosing object and nested values. Re-read a smaller slice or allow more bytes. A byte summary can retain only `detail_id` and the reason. A larger byte limit alone cannot restore a deliberately hidden value. |

The default detail slice in a discovery entry starts at zero and takes up to 100 members, even with `discover(limit=1)`. The `describe` call accepts its own offset and limit and can keep the target. It does **not** repeat the function, method, role, use or availability filters. Expect other cases to reappear. Check their identities against `snap.transitions.find` with the original variant filters from section 3.

```python
from stratbox.sdk import StrategyBox

with StrategyBox() as box:
    snap = box.snapshot
    name = "operation.series.extract_any"
    target = "fns.sme"
    offset = 0
    while True:
        part = box.describe(name, target=target, snapshot=snap,
                            offset=offset, limit=1)
        if part.get("truncated") == "bytes" or "__truncated__" in part:
            raise RuntimeError("Incomplete action description")
        group = part["transitions"]
        if "__truncated__" in group or "next_offset" not in group:
            raise RuntimeError("Incomplete transition page")
        for row in group["entries"]:
            if not all(isinstance(row.get(k), str) for k in ("case", "identity")):
                raise RuntimeError("Incomplete transition identity")
            print(row["case"], row["identity"])
        if group["next_offset"] is None:
            break
        offset = group["next_offset"]
```

This loop reads the case names and identities only. For `discover(max_bytes=...)` use an integer of at least 512. The search reserves 160 bytes and needs at least 352 left to start another entry. With 512 only the first entry can start. `describe(max_bytes=...)` takes an integer byte limit of at least 128. Both can return abbreviated entries. If the identifier is missing, repeat the same search at that position with more room before choosing an action. A missing field after truncation leaves the question open.

**When a command is nested.** Read `selected_target["specializations"]` with the intended target. In a composite the same offset can move past a command while advancing the detail inside it. Record the command's `action_id`, then describe that command directly with the same target and snapshot. For a command, the selected binding stays in position zero as you advance through its errors. For example, with `limit=1` and four selected errors, use offsets 0 through 3 on the command. Read `selected_target["specializations"]["entries"][0]["direct_errors"]` each time. Check the command's `access_requirements` independently. An optional first requirement can precede two required ones.

The status `selected` identifies a specialization. A `generic` command needs none. A `missing` required specialization needs investigation on the branch that would actually be taken. A composite can say `potential_branches_require_preparation` and leave method resolution deferred. A conditional parameter in the parent description can lose a child default or required flag. Check the selected command. Even there `has_default` or `has_choices` can be true while the values are withheld.

## 5. Inspect a prepared request

For a concrete calculation, prepare the `inputs` mapping in [the first part of the quarterly guide](../04-Integration-and-calculation/01-Current-quarterly-workflows.md#1-direct-quarterly-conversion) in the same interpreter. Stop before choosing either calculation route. Use the complete matching library and trusted local definitions. Preparation can construct a graph and preflight normally resolves method imports and inspects provider declarations.

```python
from stratbox.sdk import StrategyBox

with StrategyBox() as box:
    snap = box.snapshot
    plan = box.prepare("operation.timeseries.aggregate",
                       inputs=inputs, snapshot=snap)
    view = box.describe_plan(plan)
    report = box.preflight(plan)
    print(view.get("trust"), view.get("effects"))
    print(report.status, report.admissible, report.truncated)
    for check in report.checks:
        print(check.code, check.status, check.conditional)
```

In a complete root view, match `catalog_identity` to `snap.identity` and `plan_identity` to `report.plan_identity`. Check the build and the requested outputs as well. A verified plan can show `integrity="verified"` and `catalog="selected"` while `admission="pending"` and `execution="not_observed"`. Selected and possible effects can overlap. The actual effects remain unobserved by this call. Per-task resource numbers in a static description leave total demand dependent on concurrency and the amount of work.

Use `tasks` and `scopes` with their own continuations. Keep the outer offset fixed and vary `detail_offset` and `detail_limit` to see the rest of a task's requirements. Within the relevant scope compare `transition["identity"]`, where present, with the original variant. The prepared `binding_digest` also depends on the selected inputs and outputs. A deferred branch can remain unsettled.

- A truncated preflight or an unconditional blocked check makes the report inadmissible. Inspect `truncation_reason`, `checks` and `diagnostics`. Resolve missing evidence before relying on the request.
- A blocked check on a conditional branch alone can leave `admissible` true. Inspect that branch before using it. In the quarterly example even a successful preview defers `readiness.output_acceptance`. The usual status is `conditional`. Compare `report.catalog_identity` and `report.build_identity` with the corresponding fields in the plan view. A preview of the same calculation in another session can use different definitions.
- If preparation raises, there is no new plan to inspect. A direct preflight of an invalid request can instead return a blocked report with no plan identity. Do not mix an existing plan with new inputs. For `plan.catalog_mismatch`, recover the matching catalogue and build or start a fresh inquiry. After a kernel restart recheck the copy and rebuild the inputs. A newly prepared plan cannot establish what an earlier invocation did.

### Which catalogue does the report describe?

Keep the plan and the report side by side. For the preparation failure below, check `report.checks[0].code` and `report.diagnostics` along with the identities.

| Observation | Interpretation and next step |
| --- | --- |
| `box.preflight(plan, snapshot=other)` selected a different catalogue | Expect a blocked preparation check with `plan.catalog_mismatch`. The report names **other**. Its plan and build identities are both `None`. Read the original identities from the plan. |
| A new box has never seen the temporary catalogue | `box.describe_plan(plan)` can raise `plan.catalog_mismatch`. Preflight without an explicit snapshot can instead report the base catalogue on that failure. A successful search by name in that base leaves the mismatch unresolved. |
| The catalogue identities agree but the check still fails | Check the build and plan integrity. Preflight can also report `plan.catalog_mismatch` when a command or scope in the plan disagrees with its catalogue. Keep the diagnostic. A successful description alone cannot settle this check. |

If the original trusted snapshot is still available in memory as `selected`, inspect the plan in that scope. This example uses the standard local build.

```python
from stratbox.sdk import StrategyBox

if selected.identity == plan.catalog_identity:
    with StrategyBox(snapshot=selected) as reader:
        if reader.build_identity == plan.build_identity:
            view = reader.describe_plan(plan)
            print(view.get("plan_identity"), view.get("trust"))
        else:
            print("Different build")
else:
    print("Different catalogue")
```

A description can raise if plan verification fails. If the view is abbreviated, allow more bytes or request smaller task and detail pages. A missing field leaves the comparison open. A build label alone cannot recover the earlier files. If either identity differs or the snapshot was lost, keep the old evidence separate from any new preparation.

Stop here to inspect only. For an intended calculation, [preview and invoke the quarter](../04-Integration-and-calculation/01-Current-quarterly-workflows.md#12-preview-and-invoke-through-the-sdk) after checking the inputs again. If a prior write may have happened, [check the destination and the earlier evidence](../04-Integration-and-calculation/01-Current-quarterly-workflows.md#6-local-publication-and-uncertain-returns) before deciding whether another action is warranted.
