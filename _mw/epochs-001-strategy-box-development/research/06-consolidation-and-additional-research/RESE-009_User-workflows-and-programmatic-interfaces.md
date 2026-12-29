# How users and programs can ask for a statistic and decide what to do next

**Research scope** · RESE-009 · 29 December 2026 · Stratbox `6b92a4d3daf4f82de7552347435fc93ac46f20ed` · statistical discovery, Python, managed spaces, notebook tasks, machine clients, recovery

**Recommendation under review.** Let people start with one economic question. Resolve it into a selection they can inspect and extend. Keep direct calls for supplied inputs. Add named goals for shared work and independent outcomes. Require a durable decision for each effect that another client may need to settle. Give all clients the same facts about the answer, its limits and any remaining action. This is a proposed interface contract. The experiments below distinguish capabilities that already work from those a host or the product would have to provide.

**Observed.** A selection of three monthly observations from a public workbook gave **146.414 billion RUB** for one quarter. A new session recovered exactly those rows without a saved original. In controlled counterexamples, two forecasts labelled with the same cutoff gave **110 and 132**, three different problems produced the same calculation error, and two identical timeouts left **zero and four** files visible. A client making its next decision from just the displayed number, error code or overall status would get at least one of these cases wrong. This is an engineering evaluation with local readers and artificial failures. No participant study or production delivery is claimed.

## Contents

1. **One question, several obligations** — choose the smallest interface and identify when to add state.
2. **Finding loan issuance** — separate search hits, economic meaning and a unique binding.
3. **A quarter from three cells** — run a short request, extend it and reopen the saved selection.
4. **What a preview commits to** — change a file, an input reference, a setting and an inventory.
5. **One workbook, three goals** — account for shared work, missing values and cancellation.
6. **Explaining a date, a blank and a stopped session** — trace observations and first causes.
7. **When subtraction is defensible** — distinguish an absent input from a broken comparison.
8. **Three meanings of a January forecast** — preserve the information set and the model.
9. **How a second client settles a lost reply** — inspect a four-book set and reconcile an attempt.
10. **The response a program can use** — bound discovery, read pages, authorize effects and stop safely.
11. **Effort across four clients** — compare decisions, repeated entry, defaults and recovery actions.
12. **Reproduction and remaining uncertainty** — repeat the controls and interpret test failures.
13. **Findings for review** — place the supported conclusions and unresolved choices.
14. **External evidence** — locate the publisher series and the narrow interface precedents.

## 1. One question, several obligations

### 1.1. Choose the simplest path that preserves the user's claim

“Show quarterly lending” may require one summation. “Show the same quarter as the report I sent” requires the edition used there. “Send the corrected report” additionally needs a decision about replacement and a particular destination. A shortcut earns its place if those changes in meaning stay visible when the task grows.

| Code | Alternative under the same evidence requirement | Cost for one table | What happens when the user returns | When to choose it |
|---|---|---|---|---|
| I1 | Read known cells and use exact arithmetic | A workbook reader, three verified monthly numbers and a scale conversion. No data space | The reader must keep the bytes or locators, scope and arithmetic to explain it again | A one-off check on a known issue. This is also a useful independent control |
| I2 | Direct typed SDK action | Construct the typed value and method. The caller supplies the meaning of the rows and their availability | A live result has a lifetime. Recovery depends on the selected store and what was retained | Inputs are already identified and the caller owns selection and persistence |
| I3 | One managed request for every task | Opening a space creates control state. Even a transient table incurs planning, verification and a receipt | Named outcomes, verified groups and an inventory help reconstruct work. Some values still expire | Shared inputs, reuse or independent delivery matter. Requiring it for I1 would add state without supplying the missing economic choice |
| I4 | Separate scripts, notebook flags or screen logic per client | A fixed preset can be the shortest route for one recurring task | Four clients can interpret a default, gap or retry differently. Changes must be tested at each interpretation | A closed preset with one owner, if it only supplies parameters and presentation |
| I5 | **Proposed** shared resolution and result semantics with thin client adapters | A local call can remain a local call. Expand to a reviewed request only when there are material choices | A later reader can ask what happened to each goal, identify surviving evidence and act within a new grant | Use when the same result crosses clients or outlives the session. Requires stable identities, evidence life limits and an explicit host capability model |

I5 does not require every call to create a job, database, network service or publication. The additional cost is a common interpretation of each economically significant choice and of the answer. A domain owner should define a new measure and admissible conversions once. Each client still needs ways to collect and display the fields. A new local method that changes no input, qualification, effect or result shape should require no client change. A new form of delivery needs its own receiver evidence, even if all four screens can reuse the same status display.

**Decision test.** If the only consumer already holds qualified inputs and the value will be discarded, I2 wins. If every shared action can be resolved from an immutable local object and is read-only, a small reference and a reader can replace a durable job service. If one host cannot check destination state after a lost reply, no richer response schema can make autonomous repeat safe there. Disable that action or require independent reconciliation.

### 1.2. Translate the verb before choosing the API

The following names identify public Python entry points or configuration fields at the evaluated commit. Where a helper lives outside the top-level SDK, the module is given. Combining these calls is the caller's responsibility today.

| Code | User intent | Available entry | Evidence still needed by the first consumer |
|---|---|---|---|
| V01 | Find the measure | `box.metrics.search`, `resolve`, `explain`, `box.sources.page` and `box.sources.describe` | Which population, time basis, member, currency scope and use apply |
| V02 | Ask for a known calculation | `box.invoke` or `box.prepare` followed by `box.run` | A typed input, accepted output and applicable assessment |
| V03 | Get a table or combine goals | `sdk.analytical.cbr_workbooks.request`, `Goal`, `Request`, `Ref`, `Members`, `space.run` | Named port, scope, lifetime and dependencies. Requesting records and keeping records are separable |
| V04 | Review the plan | `box.preflight`, `box.describe_plan`, `space.prepare`, `space.preflight`, notebook review | Which choices are fixed, unresolved reads and exact scope of the check |
| V05 | Follow or withdraw work | `submit`, handle progress and cancellation, managed `cancel_goal` | Shared work still required by others, unsettled effects and surviving results |
| V06 | Explain a number or gap | Row evidence, goal assessment and diagnostics, `box.describe_diagnostic`, returned mart audits | A stable join from the displayed cell to the metric, period, derivation and applicable evidence |
| V07 | See the saved result | `space.open_result(task, run_id)`, `OPEN_RUN_ID`, `ForecastWorkspace.evaluate_revision` | Which exact object was reopened, what remains readable and whether it is still suitable |
| V08 | Refresh or change the method | New request with selection policy, new forecast revision or a new records selection | A difference report against the prior basis and a new identity for the new calculation |
| V09 | Approve, install or transfer | Managed product transitions, `publish_marts`, `space.offer` and transfer plans | Each has a different completion condition. A local offer has no receiver acknowledgement |
| V10 | Resume one effect | `reconcile_transfer`, product transition lookup, explicit notebook publication resume where supported | Exact attempt, target, member evidence, current grant and remaining work |
| V11 | Notify or repair a notice | Notification subscriptions and handoff evidence in the core | Intended event, recipient scope, notice attempt and acknowledgement. A general notebook “resend notice” control is outside the tested interface |

The common minimum is the **question, resolved inputs, accepted answer and its limits**. Retain the basis when the answer must survive. Add the expected prior state, authorized scope and confirmation criterion when something outside the calculation may change. The same receipt can support different decisions. A preserved historical release can explain a figure after it has ceased to be the current release.

## 2. Finding loan issuance without knowing module names

### 2.1. The catalogue has several different search spaces

The request was “Show lending issued during the quarter for my region in billions of roubles. There is no need to save the original.” The discovery trial used Russian wording. A request to omit an original says nothing about saving derived records, delivering an archive or using the network. A request for rouble units says nothing about whether foreign-currency loans converted into roubles belong in the total.

**Measured locally.** On a default `StrategyBox()`, examine the full tuple from `metrics.search`, the `total` of `sources.page(query=...)` and the `total` of `discover(query=...)`. The Russian phrase can be reproduced with the escapes below. No publisher lookup is involved.

```python
from collections import Counter
from stratbox.sdk import StrategyBox

phrase = "\u0432\u044b\u0434\u0430\u0447\u0438 \u0437\u0430 \u043a\u0432\u0430\u0440\u0442\u0430\u043b"
with StrategyBox() as box:
    for text in (phrase, "loans issued", "new_loans", "issuance", ""):
        hits = box.metrics.search(text)
        print(text, len(hits), box.sources.page(query=text).total,
              box.discover(query=text).total)
    print(Counter((m.indicator.measure_kind, m.indicator.time_basis)
                  for m in box.metrics.search("loan")))
```

| Code | Search | Metric bindings | Source IDs | Actions | What a client may infer |
|---|---|---:|---:|---:|---|
| S1 | Original three-word phrase | 0 | 0 | 0 | Reformulate or ask for meaning. No evidence that issuance is unavailable |
| S2 | `loans issued` | 57 | 0 | 0 | All 57 had interval flow semantics. A choice remains |
| S3 | `new_loans` | 0 | 8 | 0 | An ID fragment can find series while missing their measures |
| S4 | `issuance` | 44 | 7 | 0 | Neither count is a count of available issues |
| S5 | Empty string | 711 | 98 | 186 | Counts at this catalogue, with default source feed handling. Issue coverage remains unknown |

`sdk/metrics.py` checks service synonyms and substrings in IDs, codes, titles, short titles and aliases. `resolve` tests exact terms and optional dimension equality. `sdk/client.py` tests source strings against IDs. Actions use a separate catalogue. `resolve(phrase)` raised `statistics.unknown_indicator`. Both `resolve("loans issued")` and `resolve("issued.total")` raised `statistics.ambiguous_binding`. The literal table name alone is insufficient. The workbook helper described 40 books, ten listing `issued.total` among their ordinary roles. Searching all metric bindings for `issued.total` returned 12 matches. Treat an enumeration of physical roles and a search over titles and codes as different questions.

### 2.2. A small choice that prevents a large error

The broad term `loan` produced 107 snapshot stocks, 57 interval flows, 14 year-to-date flows, nine interval durations and seven annual flows. Even a matching time basis can refer to an unrelated subject. For example, broad term `issued` also located securities issuance. The client should keep alternatives visible until accepted meaning rules them out.

| Code | Candidate shown to a person | Meaning and valid route | Treatment for the initial question |
|---|---|---|---|
| C1 | Loans granted during each month | Sum three closed, non-overlapping monthly flows for the same population | Candidate. Show the three months and native unit |
| C2 | Outstanding debt on a date | Stock at the selected boundary | Exclude from the sum. Offer an end-of-quarter balance as a separate goal |
| C3 | Lending since January | Accumulated flow | A quarter requires a comparable earlier subtotal or a qualified direct period. Section 7 shows why |
| C4 | Number of loans | Count | Incompatible with a request for money |
| C5 | Rouble-denominated loans only | A currency component expressed in RUB | Ask whether the total across currencies or this component is intended |
| C6 | An additional household or small-business issuance series | Different population even with identical dates and units | Ask which borrowers should be included. Never combine overlapping subgroups by default |

**Controlled competitor.** Hold the statistical snapshot fixed. Use a test subclass of `stratbox.sdk.metrics.Metrics` that yields only the allowed series from `super()._services(domain)`. With just `cbr.corporate_lending.corp_new_loans_subj`, `before = one.resolve("issued.total")` selected corporate issuance. Admit `cbr.household_lending.new_loans_ind` as well. The same call over the two sources now raised `statistics.ambiguous_binding`. Calling `two.resolve("issued.total", dimensions=dict(before.dimensions))` still returned corporate issuance. The original dimensions included series, table and population. This is a controlled change in the visible catalogue, using the existing resolution code. Ask at the point where resolution loses uniqueness, before any publisher read. A saved full binding disambiguates this pair while a saved display term fails.

**Recommended dialogue.** Offer “Amounts granted during the quarter” and show alternatives with the reason for exclusion. Ask for the quarter and region when the context lacks a unique confirmed selection. Then ask “Resident legal entities and individual entrepreneurs, or households?” and “All currencies expressed in RUB, or rouble loans only?” A trusted preset can supply the answer with a visible summary. Adding C6 to a previously unique catalogue must turn automatic resolution into a choice unless the saved identity still selects the original member uniquely.

A user who knows the series can skip search. A user who knows only the meaning reaches the same result by selecting the facets. A ranked natural-language suggestion can improve recall for S1. It must leave the economic predicates, rejected candidates and unresolved dimensions inspectable. Literal matching remains a useful fallback. A higher ranking alone cannot justify a change of population or permission.

## 3. A quarter from three cells, with an optional saved result

### 3.1. Resolve one sentence into explicit choices

**Public input.** The selected Bank of Russia regional workbook reports loans granted to resident legal entities and individual entrepreneurs [E1]. A synthetic substitute for this route appears in section 12.1. The exercise specifies Belgorod Oblast, Q3 2026, all currencies together, billions of RUB, the supplied copy only, inspection for one user. These choices complete the original question for this experiment. They are not inferred from a personal profile. The tested copy ends in October 2026. A rolling locator does not establish a date of availability.

| Code | Decision | Value fixed for this run | How to handle it in a client |
|---|---|---|---|
| Q1 | Source and issue | `cbr.corporate_lending.corp_new_loans_subj`, rolling workbook, exact bytes below | Reveal source, last available column, content identity and absence of historical availability evidence |
| Q2 | Quantity | `issued.total`, monthly interval flow, publisher total | Require an unambiguous binding. The total already includes components |
| Q3 | Territory | Exact source row 5 on the first worksheet, identified by A5 | Confirm the match. A native label alone gives no cross-source geography guarantee |
| Q4 | Time | July 1 through September 30 inclusive, three closed calendar months | Expand the quarter mechanically. A single quarter-end selector on this table would select September alone |
| Q5 | Unit and method | Native million RUB, sum monthly flows, display billion RUB | Convert each observation using its actual scale, with no intermediate display rounding |
| Q6 | Purpose and limits | Inspect supplied evidence. No claim of historical availability, publication readiness or national coverage | Ask before changing the purpose or admitting partial periods |
| Q7 | Access | Caller supplies material, offline execution. No fallback to a remote copy | Keep the granted access narrow and disclose any proposed expansion |
| Q8 | Output and lifetime | One temporary table and an in-session total. No original, retained records, transfer or notification requested | State what expires. Keeping three records is a later explicit choice |

For the exact workbook the SHA-256 is `3e02e731d79ff2a7615b2c8cd1469658232560dc87a53b5642950f36ae0da5d9`, size 175,674 bytes. Check the digest before asserting these coordinates. For a different copy locate the heading, territory, currency and period labels afresh. A changed digest requests a new assessment of identity even if the arithmetic is unchanged.

**Actual discovery.** With `box` open, `hits = box.metrics.search("loans issued")`, select the single hit where `m.series == source and m.code == key` using the source and key below. `box.metrics.resolve(key, dimensions=dict(hit.dimensions))` returned the target and member. The resolved indicator had monthly interval semantics, RUB and scale 1,000,000,000. The imported observations had scale 1,000,000. A catalogue display scale used as the native input scale would make the displayed amount a thousand times too large.

### 3.2. The short working path

With the checked workbook available as `issued.xlsx`, this is current Python for one selected table. A caller with an open offline space only needs the request and execution block. The example uses a disposable space to separate it from retained data.

```python
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from io import BytesIO
from openpyxl import load_workbook
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical import cbr_workbooks as books

source = "cbr.corporate_lending.corp_new_loans_subj"
key = "issued.total"
ends = ("2026-07-31", "2026-08-31", "2026-09-30")
payload = Path("issued.xlsx").read_bytes()
assert sha256(payload).hexdigest() == "3e02e731d79ff2a7615b2c8cd1469658232560dc87a53b5642950f36ae0da5d9"
book = load_workbook(BytesIO(payload), read_only=True, data_only=True)
label = book.worksheets[0]["A5"].value
book.close()

short = books.request(source, tables=(key,), material=payload,
                      periods=ends, regions=(label,))
with TemporaryDirectory() as root, DataSpace.open(root, mode="offline") as space:
    with space.run(short) as run:
        goal = run.goal(key)
        if not goal.accepted("dataset"):
            raise ValueError(goal.diagnostics)
        table = goal.output("dataset")
        if any(r["period_kind"] != "interval" for r in table.rows):
            raise ValueError("Check the source periods before summing monthly flows")
        rows = sorted(table.rows, key=lambda x: x["period_end"])
        edition = table.edition
        print(len(rows), len(run.original_refs), len(run.records_refs))
```

This materializes a sorted list of the selected row references for immediate Python use before closing. A later client cannot reopen that temporary space. The helper expands to one `Goal` requesting records. Defaults include `issue="rolling"`, `retain=()`, `network="offline"`, no `known_at` or edition constraint, and the request's ordinary read positions unless overridden. A supplied literal is the material in this case. `DataSpace.open` has its own defaults, including creation, update mode, a publisher network policy and missing-data reuse. Set the mode deliberately. Opening the space can create control files even in an offline workflow.

**Observed.** The short request admitted an original-handling step, extraction and projection. It yielded three rows, zero original references, zero records references and an empty payload store. An original-handling step does not demonstrate retention. Removing the period and territory filters produced 9,024 rows, consistent with 96 rows by 94 months. The smaller return saves downstream inspection. The projection in `domains/cbr/methods/records/workbooks.project` filters a parent table. Three returned rows do not imply three physical cell reads.

### 3.3. Verify the number at the next consumer

Independent of the Stratbox projection, open the workbook with openpyxl, read the first tab's A1 unit and headings CN2 through CP2, verify A5 and take CN5 through CP5. In order, the reported millions are **51,211**, **44,111** and **51,092**. Thus `(51211 + 44111 + 51092) / 1000 = 146.414`. The SDK returned the corresponding three evidence coordinates and months. Both readers rely on the same publisher bytes. This checks mapping and arithmetic within this file. Survey quality and later corrections remain outside the check.

The following current calls use a **caller-authored bridge**. The caller checks the grain and makes a narrow completeness assertion for the three observed months. Keep the row evidence separately. The constructed series does not automatically certify cross-source alignment or carry the entire workbook proof.

```python
from decimal import Decimal
from stratbox.sdk import StrategyBox, TimeSeries, PeriodConversion
from stratbox.shared.data.assessment import Assessment

assert tuple(r["period_end"] for r in rows) == ends
assert all(r["period_start"] == r["period_end"][:8] + "01" for r in rows)
assert len({r["subject"] for r in rows}) == 1
assert all(r["measure_kind"] == "flow" and r["unit"] == "RUB"
           and r["scale"] == 10**6 and r["value_status"] == "reported"
           and dict(r["dimensions"])["source_hierarchy"] == label for r in rows)
amounts = tuple(Decimal(r["value"]) * r["scale"] / 10**9 for r in rows)
series = TimeSeries({"series": source, "table": key,
                     "subject": rows[0]["subject"], "edition": edition},
                    ends, amounts, "billion_RUB", "monthly", "flow",
                    assessment=Assessment("complete"))
args = {"series": series, "conversion": PeriodConversion("quarterly", "sum")}
with StrategyBox() as box:
    with box.invoke("operation.timeseries.aggregate", inputs=args) as value:
        value.require()
        print(value.output("series").values, value.output("periods")[0].missing)
```

| Code | Input to the same quarterly sum | Independent expectation | Observed action and first consumer |
|---|---|---|---|
| T1 | Exact public selection | 146.414 billion | Succeeded, complete, 146.414, no missing months |
| T2 | Replace August with `None` | No complete quarter | Succeeded, partial, value `None`, missing August 31 |
| T3 | Replace August with a reported zero | 102.303 billion | Succeeded, complete, 102.303 |
| T4 | Change kind to `stock`, leave values unchanged | Summation is inapplicable | Failed with `timeseries.semantics_required` |

T2–T4 are synthetic interventions on `series` using `dataclasses.replace`. They do not describe the public release. The measured aggregation variants used `sdk.machine.invoke` with the nested typed `inputs` above. It dispatches the same ordinary SDK action. These controls distinguish the ability to execute from the ability to report a complete quarter.

### 3.4. Extend the selection without entering it again

These are current SDK objects. First retain the three source records in a fresh space. Alternatively add a second analytical goal and a local ZIP. In the latter request the ZIP intentionally depends on the **native** group. The user must agree that the native group itself is useful.

```python
from dataclasses import replace
from stratbox.sdk import Goal, Members, Ref

native = replace(short.goals[0], retain=("records",))
saved = replace(short, goals=(native,), forbid=("originals",))
aligned = replace(native, key="aligned", result="aligned", retain=())
bundle = Goal("bundle", action="operation.delivery.zip",
              inputs={"selection": Members(Ref(key, "group"))})
expanded = replace(saved, goals=(native, aligned, bundle))
```

Run `review = space.preflight(expanded)` and `with space.run(review) as run: ...` in an empty offline space. Read `run.manifest["outcome"]`, inspect each `run.goal(k).diagnostics` and test `accepted` before retrieving a port. Use `ZipFile(BytesIO(b"".join(run.goal("bundle").output("offer").chunks())))` while the offer is open. The example is small enough to buffer. Large offers should be streamed under a limit.

**Observed on the same input.** The preview showed three compute decisions. One step reading the supplied original and one extraction served three goals. The native table was retained. Alignment failed with `source.qualified_use_required`. The ZIP contained a CSV and its descriptor. Execution was partial with two verified goals. There was no saved original. If the recipient had asked for aligned data, this ZIP would be the wrong deliverable. Bind that delivery to the aligned output and its acceptance requirement, or withhold it. A new background sender must never infer a delivery order from the availability of the bundle.

The distinction also matters at the shortest entrance. On the synthetic debt workbook in section 5, compare `space.prepare("build", target=c.CORP, issue="rolling", output="records", table=c.DEBT, material=payload)` and `books.request(c.CORP, tables=(c.DEBT,), material=payload)`. In separate empty spaces the two preflights both showed `{"compute": 1}`. The build adapter added `retain=("records",)` and produced one records reference. The helper produced none. The difference starts in `sdk/space/planning/named.from_build`. A screen that summarizes only decision counts hides a write.

### 3.5. Close the first session and verify exactly what was saved

Use `saved` above in a separate clean root. Keep that root until the second context exits. The single selection was verified independently of the three-goal outcome.

```python
with TemporaryDirectory() as root:
    with DataSpace.open(root, mode="offline") as space:
        with space.run(space.preflight(saved)) as run:
            run_id = run.run_id
            original_table = run.goal(key).output("dataset")
            pin = original_table.edition
            assert len(run.records_refs) == 1 and not run.original_refs
    with DataSpace.open(root, mode="offline") as space:
        with space.open_result("statistical.goals", run_id) as receipt:
            g = receipt.goal(key)
            assert g.accepted("group") and not g.accepted("dataset")
            assert len(g.uses("dataset")) == 1
        replay = books.request(source, tables=(key,), periods=ends,
                               regions=(label,), edition=pin, read_from=("records",))
        with space.run(space.preflight(replay)) as again:
            assert again.goal(key).output("dataset") == original_table
            print(again.manifest["work"]["admitted"])
```

The payload reference reported 4,071 bytes for the selected CSV, excluding the broader cost of metadata, receipts and the environment. The replay admitted one records read and one projection. It returned the same table and the same three values without the workbook. The retained Python object in the example serves only as a comparison oracle. The replay takes the edition and selection, with no object supplied as input. A user can now explain this quarter from the saved subset. Quoting another region, inspecting the untouched workbook or determining the latest correction requires additional evidence.

### 3.6. A short request, a full request and a machine request

**Proposed interface only.** A preset such as `view("corporate_issuance_total", area=region, quarter="2026-Q3", unit="billion_RUB", source=copy)` should expand to a visible request. `region` and `copy` denote previously resolved, authorized references. A preset can store Q1–Q8 including the no-retention policy. The following JSON represents the initial inspection. It is not accepted by `sdk.machine.invoke` today.

```json
{
  "intent": "inspect",
  "source": "cbr.corporate_lending.corp_new_loans_subj",
  "member": "issued.total",
  "population": "resident_legal_entities_and_individual_entrepreneurs",
  "currency_scope": "publisher_total",
  "territory": {"binding": "confirmed-source-row-5", "scope": "this_edition"},
  "period": {"from": "2026-07-01", "through": "2026-09-30", "calendar": "gregorian"},
  "quantity": {"kind": "flow", "input": "monthly_interval", "output": "quarterly"},
  "method": {"rule": "sum", "expected_months": 3, "missing": "withhold_total"},
  "unit": {"currency": "RUB", "scale": 1000000000},
  "selection": {"mode": "supplied", "resource": "copy-1", "availability": "unknown",
                "sha256": "3e02e731d79ff2a7615b2c8cd1469658232560dc87a53b5642950f36ae0da5d9"},
  "goals": [{"id": "quarter", "return": "table", "include": ["inputs", "evidence"]}],
  "effects": {"network": false, "retain": [], "replace": false,
              "publish": false, "deliver": false, "notify": false}
}
```

An actual machine client in the same interpreter can invoke `invoke(box, {"action_id":"metrics.search", "parameters":{"text":"loans issued"}})` and `invoke(box, {"action_id":"operation.timeseries.aggregate", "inputs":args})` with `invoke` imported from `stratbox.sdk.machine`. The latter expects typed values. The host must authorize the resource, bind the confirmed row against the edition, verify the input digest, build the series, check the period proof and serve the value. No path, inferred identity, caller-supplied method locator or unverified declaration of completeness is a substitute.

**Proposed extension.** Keep the approved selection as a reference and add only the differences. The following example permits storage of the native subset and preparation of its local offer independently from the new comparison. The host resolves the parent against the original identity, checks the new grant and shows the difference before running. A request to send an aligned result needs a different dependency and destination approval.

```json
{
  "extend": "reviewed-selection-1",
  "require_same": ["source_bytes", "territory", "period", "member", "method"],
  "add_goals": [
    {"id": "regional", "from": "native", "use": "regional",
     "require": ["qualified_source", "quantity", "aligned_date", "territory", "comparable"],
     "on_unknown": "withhold"},
    {"id": "offer", "from": "native.records", "format": "zip", "scope": "local"}
  ],
  "change_effects": {"retain": ["native.records"], "originals": false, "send": false}
}
```

Here `native` refers to the source rows underlying the original quarter. If the original client discarded them and no matching input survives, the extension must request that input again. It cannot certify a match by reading the latest issue. The alignment rules belong to the domain. The client declares which properties a use requires and whether independent results are still wanted.

## 4. What a preview commits to

### 4.1. A fixed method, an inventory check and a confirmed edition answer different questions

`box.prepare` binds typed inputs and a catalogue to an action. `box.describe_plan` verifies the seal and projects selected and possible effects, persistence, pending work and the plan identity. `space.prepare` normalizes a task against a space. For named goals, `sdk/space/planning/named.bind` resolves available entrances. `space.preflight` projects one decision per goal. `space.run(review)` supplies the inventory witness to the execution check. Running the request afresh authorizes a fresh resolution within the request's policy. An ordinary task review may have no such witness. Passing a witness-free review to `_executable` raises `space.exact_goal_review_required`.

| Code | Intervention and independent expectation | Observed on this checkout | Consequence for approval |
|---|---|---|---|
| P1 | Prepare the section 7 flow on 100 and 260. Rebind the caller variable to a dataset with Q1 of 105 | The original plan gave 160. A newly prepared call gave 155. The first description showed verified integrity, pending admission, ephemeral inputs and no observed execution | An already bound value is distinct from a variable or a file a later step will read |
| P2 | Preview one offline records-only SME goal against an empty inventory. Retain the requested group through a separate request | One missing became one reuse. The old review raised `space.binding_changed`. A fresh review ran one records read and one projection | Show the changed selection. An exact approval cannot silently adopt a new group |
| P3 | Review a missing technical conversion. Add the expected archive to the incoming folder | The occurrence review raised `space.preview_changed`. The original plan re-resolved it, producing a primary CSV and its companion | A request for whatever is eligible now and an approval of reviewed membership have different semantics |
| P4 | Review the two supplied register tables in section 6. Change only the geography provider's returned identity | Execution accepted the same review. Both aligned identities changed while the values stayed fixed | A witness over the selected inputs did not pin every reference used by alignment |
| P5 | Preview a regional notebook on 500. In the executing session change the file to 501 after workspace review | The two decision counts agreed. All three new books contained 501. Changing the date setting at the same point instead stopped execution | The notebook checked the settings and performed a fresh task inspection. Exact approval of 500 would require a pinned input |
| P6 | Pin a CSV with 500, rewrite the same file with 501, then build the original pinned selection | The old selection produced 500. The separately repinned selection produced 501 | A caller retaining the sealed data can choose between the two meanings explicitly |
| P7 | Request three FNS source goals and two dependent goals against a finite publisher | The review counted three fetch decisions and two compute decisions with zero reader calls. Execution used two index and two asset requests | Goal counts do not estimate transport calls. Bodies, sizes and validation outcomes may remain unknown |
| P8 | Inspect the technical DBF task with and without explicit discovery, using a local test provider | The ordinary inspection made zero requests. Discovery read one index. Submission reused it and read the asset | “Preview” can include authorized metadata access. Show this before an optional index lookup |

P3 and P8 are results of the repository tests `test_exact_review_refuses_new_candidate_and_normal_plan_rebinds` and `test_one_discovery_for_preview_and_run_then_verify_pair_and_restore`. P2 used `fns.sme`, issue `2026-11-10`, profile `R3` and `read_from=("records",)` on the reading request. The intervening writer used supplied `complete_sme()` with `retain=("records",)` and originals forbidden. P4 changes a reference identity and leaves the geographic classification intact. P5 substitutes data before execution. Concurrent writers remain untested.

### 4.2. What the user should approve

**Proposed review for section 3.** “Three months for one territory from your supplied workbook. Calculate in memory. No remote requests, original retention, replacement or sending. The space will keep a local run record while it exists. Reading the workbook is required. Final row eligibility and run time are unknown.” For the expanded version add “Keep one selected records group and prepare a local ZIP of that group, even if alignment fails. No recipient is selected.” Display the content digest on demand and a clear indicator when the selection differs from the last review.

| Code | Policy | Safe automatic behavior | Stop or obtain a new decision |
|---|---|---|---|
| R1 | Inspect exact supplied data | Use a checked immutable copy. Reuse an identical qualified reference under the same grant | Changed content, lost evidence or a changed interpretation. Do not silently substitute today's file |
| R2 | Resolve at execution | Re-select within the approved period, source, scope, revision rule, cost ceiling and read grant. Report the delta | New external read, scope expansion, stale or tied candidates without a tie rule, or a method change |
| R3 | Confirm reviewed result | Verify the specific answers, references, coverage and permitted use. Preserve previous approval for its original basis | Material changes to population, input evidence, method or acceptance criteria. An unchanged rounded value proves little |
| R4 | Commit an effect | Recheck actor, destination, selection digest, expected predecessor or empty target and grant immediately before the effect | Different generation even with the same label, partial instead of full delivery, new recipient, expired grant or an unresolved preceding attempt |

Always separate **known** costs (input bytes, chosen outputs, local retention scope), **estimates** (work inferred from comparable runs with stated assumptions) and **unknowns** (unread bodies, deferred validation, waiting, receiver availability). State the maximum permitted cost separately from the estimate. Offer an immediate local read if it is within policy. Ask again for a material difference. Requiring confirmation after a cosmetic label change would train users to ignore the warning. A formatting change that changes accepted workbook bytes still matters to an exact distribution order.

## 5. One workbook, three goals and an honest progress display

### 5.1. Count the reads and the promised results separately

**Synthetic control B.** Use `tests.integration.standard_routes.test_cbr_worksheet_goals` as `c`. Generate `c.workbook()` once. Set `keys = (*c.PAIR, "overdue_share.rub")`. Use `books.request(c.CORP, tables=keys, material=payload)` and repeat with each singleton tuple. Count returns from `core.formats.spreadsheets.cells.read_workbook_cells_stream`, the length of `w.sheets` and the sum of `len(s.cells)`. The observer calls the original reader and returns its unchanged result. These counts measure decoding. They leave disk I/O and elapsed time unmeasured.

| Code | Demand | Reader calls | Sheets returned | Cells returned | What the caller could use |
|---|---|---:|---:|---:|---|
| B1 | Debt only | 1 | 1 | 7 | National 1,250.5 million and a second territory with zero |
| B2 | Overdue only | 1 | 2 | 14 | National 125.05 million and the principal control |
| B3 | Share only | 1 | 2 | 14 | 0.1 nationally, unavailable in the zero-denominator row |
| B4 | Three separate requests | 3 | 5 | 35 | Same selected quantities, with three independent submissions |
| B5 | Three goals together | 1 | 2 | 14 | Three goals succeeded. One was restricted. Overall coverage was partial |

The independent check is `125.05 / 1250.5 = 0.1`, or 10 percent. A zero numerator over a zero denominator is undefined. A client showing 0 percent would be wrong. Sharing saved two reader calls and 21 returned cells. It did not improve coverage. For debt alone the joint plan would read an extra sheet. Group only compatible demand for the same occurrence and grant. Do not prefetch every possible sibling to make the progress bar look efficient.

### 5.2. Withdraw one demand or damage one worksheet

For the joint controls explicitly set `forbid=("originals",)`. On intact input the graph planned five steps and admitted one original-handling step, one extraction and three projections. No payload was retained. In the damaged copy, use openpyxl to append `[ws["A4"].value, 1]` to worksheet index 2, the overdue sheet, then save to a new byte buffer. Only that table gains a duplicate observation. For cancellation, pause just after the real `ManagedRun.begin_prepared` returns the extraction ticket, signal an event, call `handle.cancel_goal("overdue_share.rub")` and release the pause. The ticket exists but its completion time is uncontrolled.

| Code | Intervention | Debt | Overdue | Share | Result requiring explanation |
|---|---|---|---|---|---|
| B6 | Duplicate on overdue sheet | Succeeded | Failed | Failed | One verified goal. Two separate projection failures carried `records.table_rejected.cbr.observation_duplicate`. There was one source intervention |
| B7 | Withdraw share | Succeeded | Succeeded | Cancelled | Two verified goals. One extraction, two projections. The accepted cancellation did not terminate siblings |
| B8 | Demand only debt | Succeeded | Unrequested | Unrequested | The smaller scope was complete. A narrower success cannot satisfy the original three-goal request |
| B9 | Read previously saved records for share and aligned debt | Native parent available | Native parent available | Succeeded | Alignment failed separately with `source.qualified_use_required` |

B6 is an important distinction. The graph projected both affected goals and reported two failed steps. The economic explanation is that the ratio lacks a unique numerator. Calling it a blocked scheduler step would misreport the run. For an actual unmet dependency, `Execution._admit` can record a blocked child and the originating producer. Preserve the observed state and the economic explanation separately.

B9 also explains the public alignment failure. In the controlled debt case the workbook verifier accepted the native table. Its origin contained a `sha256:` prefix. `StatisticalTable.source_uses` requires a bare 64-character lowercase digest on this path and returned zero uses. Preparing `operation.observations.align` rejected the same table. A saved CSV and a qualified input for alignment are different claims. Report the missing qualification, preserve the native result and refer the contract mismatch to the producer and consumer owners. Stripping the prefix in a client would manufacture a claim without verification.

### 5.3. Show work that has happened and work that is still needed

At the pause in B7, `handle.progress()` showed five known commands, one settled, one active plan, an open total and no confirmed terminal goals. This is one sampled instant. The child execution phase varied across observations. The physical counters are execution accounting. They are not counts of workbooks. Use a reader event for the latter. The terminal `confirmed` view recorded two goals and zero files. A separate passing waiting test held one producer, observed one dependent waiting for an input and an independent job waiting for a resource claim, then verified that each wait closed once.

**Proposed display while running.** “Reading one workbook for three results. Debt and overdue are awaiting validation. Share requires both. Total work is still being identified. Time remaining is unavailable.” After withdrawal say “Share cancelled. Reading continues for debt and overdue.” Show an active resource limit only when observed. A queued task with no observed blocker should say that its reason is unknown. A closed denominator permits a fraction of obligations settled, with failures and cancellations separately counted. It still gives no reliable time estimate. For an indeterminate web progress indicator the accessibility convention in [E5] is appropriate.

`sdk.machine.progress_view` projects a core handle with logical, physical, hierarchy, obligation, timing and activity information. Separately captured pages can have different revisions. `DataSpace.submit` returns an analytical handle with its own `progress` and child `run_progress` methods. Bind every page to the run and its revision. If two pages belong to different observations, refresh the affected collection before deriving a total. A resource limit can change estimated time without changing the user question. Cancellation after a confirmed write needs the effect lookup in section 9.

## 6. Explaining a date, an empty cell and a stopped notebook

### 6.1. Why a November report contains December 1

**Answer for a reader.** “November is the reporting month. The legal register is dated December 1. The SME observation is dated November 10. The rules put both at the December 1 comparison boundary, which the monthly report labels November 30. This convention does not tell us when either issue was available. To reconstruct a decision made in November, check publication or receipt evidence first.”

The comparison groups two different measures under a common reporting boundary. It makes no claim that the registers describe the same population or that subtracting their counts is meaningful. A source-date column is essential even when it coincides with the boundary. The same issue can be published later than the date it describes.

```python
from stratbox.sdk import StrategyBox
from stratbox.sdk.machine import invoke

with StrategyBox() as box:
    rows = invoke(box, {"action_id": "metrics.explain",
                        "parameters": {"members": ["Y2", "M04"],
                                       "aligned_date": "2026-12-01"}})
    print([(x["target"], x["issue"], x["fields"]) for x in rows])
```

| Code | Synthetic wide input A | Native field and quantity | Comparison | Reporting slot | Publication availability |
|---|---|---|---|---|---|
| A1 | Legal entities in bankruptcy proceedings, all legal forms, Y2 | `c08_1000`, 243 entities at December 1, 2026 | December 1 | November 30 | Not established by these dates |
| A2 | Registered microenterprises that are legal entities, M04 | `cnt_ul_micro`, 13,169 at November 10, 2026 | December 1 | November 30 | Not established by these dates |

**Observed.** `metrics.explain` returned the two issues and fields, including the SME controls. The quantities came from the respective fixture rows. In `test_same_two_facts_in_direct_operations_managed_delivery_and_period_matrix`, direct alignment and rendering, a managed panel, the ZIP member and the regional matrix agreed. The direct panel retained the boundary. The regional input routine `periods/inputs/real_economy._register` sends `boundary - timedelta(days=1)` to the monthly position and separately passes the source day. The test read the original evidence coordinate and source date from the matrix. A client subtracting another day from a prepared monthly date would be wrong.

**Change one dependency.** For both entries of `test_regional_parity.SAMPLE` use `read_wide` and `project` with the one selected field. Invoke `operation.observations.align` with `target=series`, `inputs={"dataset": selected}` and `parameters={"use": "regional"}`. Repeat with only `stratbox.domains.fns.methods.alignment._reference` returning `"f" * 64` in process. Of eight property receipts per table, `territory` and `comparable` changed. Native rows and additions compared equal, both table identities differed. Repeating two supplied-dataset goals using their old managed review gave the same witness and the same two changed receipts per table. Re-evaluate the affected properties and dependent decisions. A genuinely changed membership could change the quantities and needs a new geographic test.

**Replay control.** The independent five-goal route from `fns.test_goal_matrix` uses a different artificial legal file. Its first national Y2 is **60**. The different fixture explains the difference from 243 in A1. Hold the input family fixed when comparing routes. Use `publisher(Counters())` as the finite HTTP provider and `request(retain_legal=True)`. With no originals retained, reopen the same root offline and use `request(warm=True)`. Both runs verified five goals, three restricted. The second used two records reads and no acquisition or extraction. The panel bytes matched. This supports replay of that selected panel. It cannot certify completeness of the artificial territorial names or answer a historical availability question.

### 6.2. Follow a blank back to the earliest supported cause

Use the four-book selection in section 9. In the **monthly regional book**, take the first data worksheet after contents, national row 7, column C. B7 identifies the country and C6 is December 31, 2019. C7 was blank. The corresponding record in the decompressed `gaps.jsonl.gz` was for `monthly`, the same sheet, `credit.corp.debt.total`, national scope `sb-ru:ru@source-declared`, December 31 and `missing_source`, with an empty evidence list. The only selected input was a tax register. No lending source was present. A zero, parsing exception or missing territorial match would each tell a different story.

| Code | Drill-down in a proposed viewer | Condition for the next step |
|---|---|---|
| X1 | Verify the workbook digest, release and matching audit. Map sheet, visible row and column header to frequency, metric, territorial slot and date | A stale layout or wrong edition makes a coordinate alone unsafe |
| X2 | Look for a reported value or an eligible gap. Match the row against the eligible territory set | A blank outside applicability differs from an expected value with no source. A missing row requires the expected layout |
| X3 | Follow the source selection, status, references and parent coordinates | Missing source → add an eligible source. Missing observation → inspect the relevant issue. Invalid arithmetic → inspect the operands |
| X4 | Show the affected uses | Other values remain available within their own evidence. Replacing a complete product requires its own coverage decision |

In the same exercise the macro monthly book had a genuine numeric zero at E9. The synthetic ratio in B3 had two observed zeros and an unavailable derived value. A screen rendering all three states as the same empty string loses the repair instruction. If the matching audit is unavailable, the strongest supported statement is “blank in this copy, cause unavailable.”

### 6.3. Diagnose startup once and preserve the distinction on return

**Current notebook path.** `NotebookClient.review` checks the selected environment, dependencies and location. `run_or_reopen` rechecks the selection and dispatches a task or the saved-run path. `notebook_diagnostics.record_requirements` keeps structured rows alongside a short report. `catalog_failure` uses declared context and a fallback. `failure_details` bounds recognised entries. `record_outcome` distinguishes calculation, coverage, publication and selected counters. This is a useful basis for clients, but it does not reconstruct a cause lost before a typed diagnostic was recorded.

In an isolated test supply one failed `DependencyCheck("http", "urllib3", "urllib3", status="failed", reason=reason)` and a dependent `DependencyCheck("http", "requests", "requests").blocked("urllib3")` to `record_requirements({}, checks)`, retaining the state object when it raises. The observed dependent row was blocked in every case. The relation matters more than the count of red lines.

| Code | Injected reason | Saved public failure | First useful action |
|---|---|---|---|
| N1 | `version_incompatible` | `RUNTIME_DEPENDENCY_INCOMPATIBLE` | Choose a compatible installation, then restart if required |
| N2 | `loaded_version_mismatch` | `RUNTIME_DEPENDENCY_RESTART` | Restart the process, check the selected interpreter if repeated |
| N3 | `missing_module` | `RUNTIME_DEPENDENCY_MISSING` | Provide the missing module in this environment |
| N4 | `native_import_failed` | `RUNTIME_DEPENDENCY_IMPORT` | Verify a compatible native runtime |
| N5 | `loaded_origin_mismatch` | `RUNTIME_DEPENDENCY_RESTART` | Restart, then verify the import origin. Keep the specific reason even when N2 and N5 share a code |

Two unrelated untyped exceptions passed to `catalog_failure` returned the same safe fallback. The generated-cell tests also verified that displaying a saved dependency failure could succeed with further environment probes disabled. Showing the report should not repeat an access attempt.

**Proposed extension for any host.** Record the last confirmed operation, attempted operation, verified reason category, affected checks, whether work started, potentially issued effects and a limited recovery reference. A trusted sign-in rejection calls for checking the selected identity privately. A confirmed read denial calls for verifying permission on the selected resource. An absent input, unavailable reader, policy refusal and unreachable service require distinct actions. If only a generic access failure survived, state “Access could not be verified. No task admission was observed. Check the selected resource and read permission.” Do not infer the credential, endpoint or failing subcomponent from a wrapper message. Suppress automatic repeated attempts when authorization is uncertain. Record independent failures separately from dependent checks.

### 6.4. What survives another kernel

Four fresh Python processes ran the checked-in regional notebook cells in local in-process kernels. The original source cells were executed in order with the settings supplied after the first cell. Section 12 gives the setup. The template's embedded revision and the locally imported source are separate identities. The trial used the checkout in the metadata.

| Code | Change | Result seen by the client |
|---|---|---|
| N6 | Preview on one dated legal CSV containing 500 and 0 | One admit and 30 missing. No result or books. Control state and a registry directory appeared |
| N7 | Execution enabled. After cell 3 replace 500 with 501 in the same CSV | One admit and 30 missing again. Partial result, three local workbooks with 501 and 0. No external publication paths |
| N8 | Start a new process with the same root and exact `OPEN_RUN_ID`, preview off, publication resume off | Same run ID, same partial outcome and all three workbook SHA-256 values matched. No new calculation was requested |
| N9 | Change `DATE_TO` after cell 3 in another session | Cell 4 required another review. No new result was returned |

This local flow rechecks selected settings in `NotebookClient._check`. `notebook_tasks.run_regional` prepares and inspects a task inside the execution path. A user who approves only the exact bytes seen earlier needs a stronger contract. Previewing a saved run and opening it for use are also separate. In `_reopen` a preview can verify the identity and return no live result. Never clear a missing run ID and fall through to a fresh calculation. An absent receipt, inaccessible space and expired temporary output warrant different messages. A vanished kernel is not evidence that a worker stopped or that a delivery failed.

## 7. When two published totals do not justify subtraction

### 7.1. Preserve the quotes when the calculation is refused

**Synthetic series G.** A survey of investment by firms gives Q1 as 100 thousand RUB and H1 as 260 thousand RUB. The user asks for Q2, for comparable firms, in millions. When the contribution of the first three months in H1 is exactly that same Q1, `(260 - 100) / 1000 = 0.16` million. If H1 covers a revised population whose first quarter was 130 thousand, Q2 would be 130 thousand. The two published numbers alone fit both worlds. A precise decimal does not settle this question.

**Proposed response.** “The source reports 100 thousand for Q1 and 260 thousand for the first half. The half-year note changes which firms are included. A comparable Q2 needs a first-quarter subtotal for the new group. Both original totals are available.” Offer “Show source rows” and “Select comparable base.” Suppress the derived value as an eligible input to another calculation. An explicitly requested sensitivity calculation should state the additional assumption.

### 7.2. The same code can require three different repairs

Use the following synthetic construction to reproduce the experiment. The short evidence references are labels. They make no claim of external verification.

```python
from decimal import Decimal as D
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset

def point(end, amount, ref, **changes):
    values = dict(metric="investment", measure_kind="flow", basis="ytd",
                  unit="RUB", scale=D(1000), subject="RU",
                  subject_namespace="iso3166-1", perimeter="firms-A", dimensions={},
                  definition_identity="investment", methodology_identity="survey",
                  reference_identity="geo", value_status="reported",
                  frequency="quarterly", period_kind="interval",
                  period=("2026-01-01", end), value=D(amount),
                  evidence_ref=ref, footnote="firms-A")
    return dict(values, **changes)

def pair(*rows):
    return SourceDataset("fixture.investment", rows, assessment=Assessment("complete"))

a = point("2026-03-31", 100, "a")
b = point("2026-06-30", 260, "b")
```

For each case use `box.preflight("operation.calculate.flow", inputs={"observations": d})` and then the typed machine call `invoke(box, {"action_id":"operation.calculate.flow", "inputs":{"observations":d}})`. Inspect `output("dataset").rows[-1]` on success and `box.describe_diagnostic(result, result.diagnostics[0].diagnostic_id)` on failure. As a comparator, call `calculate_flow({"observations": d}, {"semantic_profile":"scientific"}, {})["dataset"]` from `shared.data.datasets.calculations`. That comparator is internal. Supplying `semantic_profile` as a public parameter to the command or operation raised `parameter.unknown` in both trials.

| Code | Change from `pair(a,b)` | Observed public path | Interpretation and required next step |
|---|---|---|---|
| G1 | None | 160, complete | Display 160 thousand or 0.16 million after confirming comparability |
| G2 | Change only `b.footnote` to firms-B | 160, complete | A meaningful note change can escape numerical checks. Classify the note and hold the comparable quarter |
| G3 | Change only `b.perimeter` to firms-B | `calculation.preceding_ytd_required` | Both inputs exist. Find a comparable Q1 or an approved bridge for B |
| G4 | Submit only `pair(b)` | Same code | The earlier operand is actually absent. Locate it |
| G5 | Set H1 to 0.26 at scale 1,000,000 | Same code | The amounts are comparable after exact scale conversion. Preserve both tokens, convert to 260 thousand and retry the calculation |
| G6 | Normalize G5 by multiplying its H1 token by 1,000 and restoring scale 1,000 | 160.00, complete | Same quantity as G1. The source representation changed |
| G7 | Set `b.reference_identity=None` | 160, assessment unknown | The internal scientific comparator refused with `calculation.applicability_unproven`. Withhold an unconditional comparison |
| G8 | End H1 on June 29 | 160, complete, output ending June 30 | Coverage of June 30 is unproved. Require a closed interval before accepting a full quarter |

All eight public preflights were conditional. The actual failures in G3–G5 had empty diagnostic contexts and no cause references. `calculate_flow` groups operands by grain before looking for the predecessor. Changes to scale and perimeter can separate the pair. Its period logic uses the month to construct the output end. Both tested calculation paths accepted G2 and G8. A data-quality check must precede the assertion that the result is usable. The internal setting alone cannot provide it.

**Proposed diagnostic rule.** From the operands the caller is allowed to see, record whether a predecessor was found, whether its time span is correct, the common measurement unit, scale conversion, population relation and comparability of definitions and revisions. Return a specific predicate when supported. When the caller can see only a failed lookup, return “no eligible predecessor in the authorized selection.” Never assert the existence of data outside that grant. Full-text exception matching and an automatic retry with the same arguments would both fail here.

### 7.3. Can the next client recover the qualification?

In an offline space submit just `Request((Goal("flow", action="operation.calculate.flow", inputs={"observations": d}),))` with G7. The live goal returned assessment `unknown`. The manifest had a null `assessment_status`, one verified goal, zero restricted and complete coverage. After the run closed, `goal.assessment` was `None` and `len(goal.uses("dataset"))` was one. Opening the saved run by task and ID gave the same absent assessment and a complete manifest summary.

The first loss is in `sdk/space/results/leases.goal_row`. The generic action returns a dataset. The row builder takes a separate assessment or specific calculation and table branches. The live accessor additionally falls back to the dataset. `Execution.complete` excludes both null and complete statuses from its restricted count. Closing clears the live values. Thus the retained summary overstates what a later client can infer, even when it faithfully reads every available summary field.

**Proposed acceptance test.** Before closing the result, persist the exact output qualification, its scope and evidence reference, or mark it unavailable. A missing required assessment must remain unknown through close, restart and projection. Distinguish an inapplicable assessment on a transport goal from missing evidence for a statistical result. A compact response can reference a larger assessment. Saving all runtime objects is unnecessary.

## 8. Which January forecast should be repeated?

### 8.1. Separate the question date, information boundary and sealed revision

| Code | User request | Select before calculation | Expected answer in the synthetic history |
|---|---|---|---|
| J1 | Show what was saved | Exact sealed revision and recorded results, or the exact saved workbook | The original result, with its original qualifications. No selection against today's source |
| J2 | Reproduce the January 15 calculation | Original inputs, model, parameters, calendar, adjustments, reference editions and execution basis | 110 under the recorded 10 percent rule, if all required evidence survives |
| J3 | Reconstruct using information published by January 15 | Publication chronology, eligible revisions and tie rule | 100 × 1.10 = 110. This does not prove which version an analyst actually saw |
| J4 | Reconstruct what the system knew | Eligible observations on the relevant stream, generation and sequence | Requires knowledge evidence. It may differ from J3 |
| J5 | Restate January with corrections available by February 25 | Same target and method with a new selection date and explicit predecessor | 120 × 1.10 = 132. Preserve J1 |
| J6 | Change the growth assumption | Same January inputs and a new assumption of 15 percent | 115, labelled as an assumption change. A different method would also need its own method identity |

When the user says “repeat January” and exactly one saved result is identified, opening it read-only is the least consequential interpretation. With multiple results, ask which one. Offer J2, J3 and J5 separately. “All corrections” needs a finite evaluation time and evidence of the selection's coverage. Distinguish public availability from the local observation clock. The current revision resolver supports `as_published_at`, `as_known_at` and `pinned_exact` with different evidence requirements.

### 8.2. Hold the model fixed and change the selected facts

**Local experiment E.** Each 2025 dataset contained corporate lending and a retail control of 50 RUB. Early corporate lending was 100, published January 8. Late was 120, published February 20. Both forecasts target 2026. Run `command.observations.resolve_revisions` using `RevisionPolicy(mode="as_published_at", publication_cutoff=as_of)`. Pass `result.accepted_use("dataset")` to `ForecastWorkspace.load_facts(box.evidence, ref, cutoff=end, selections=picks)`. Apply the growth edit, seal, reopen the local repository, evaluate the revision and independently read the exported workbook with openpyxl.

| Code | Resolver date / fact cutoff | Late value or change | What actually reached the reader |
|---|---|---|---|
| H1 | Jan 15 / Jan 15 | 120 | Corporate 110, Basis shows Jan 15 |
| H2 | Feb 25 / Jan 15 | 120 | Corporate 132, Basis still shows Jan 15 |
| H3 | Feb 25 / Feb 25 | 120 | Corporate 132, Basis shows Feb 25 |
| H4 | Feb 25 / Jan 15 | Late also equals 100 | Corporate 110, same printed cutoff as H1, different accepted value identity |
| H5 | Jan 15 / Jan 15 and Feb 25 / Feb 25 | Late publication time removed | Both resolutions failed before forecasting with `history.publication_time_unproven` and an additional `diagnostic.contract_violation` |
| H6 | Jan 15 / Jan 15 | Replace growth with 15 percent | Corporate 115 with the same selected input identity as H1 |

H2 is an intentional mismatch. The first actionable discrepancy is at the handoff. `shared/data/history/revisions.resolve_revisions` checks the publication boundary it was given. `forecasting/facts.load_facts` checks selection period ends, the accepted reference and dataset identity, then matches facts. A 2025 period can pass a January 2026 period check even when its revision came in February. A caller could use H2 for a clearly labelled restatement. It cannot certify a January information set. H4 disproves equality of printed values and dates as a historical test.

**Proposed change.** Bind the selection policy, chronology evidence, selected revisions and proof of eligibility to the accepted input used by the forecast. A strict historical request checks that basis against the requested clock and boundary before loading facts. A restatement records both dates. Keep the saved forecast ID and its link to the new revision. For exact file reproduction, retain the approved bytes or prove deterministic reproduction independently. Re-evaluating the sealed document verifies the selected values in this trial. It does not prove byte-identical XLSX regeneration.

## 9. The release is ready and the reply is missing

### 9.1. A four-book installation observed by another process

**Local experiment F.** Build a small synthetic edition using `pin_records` and `build_marts`. Keep a second pinned selection differing only by 500 becoming 501. Section 12 gives the input. The first macro projection was complete for its admitted subset. The regional projection was incomplete. Its three books had 93, 91 and 92 worksheets including contents. The regional gap ledger had 22,305 entries, some grouping multiple eligible rows. `publish_marts` refused normal publication. The remaining experiments explicitly authorized a **partial draft** at a new disposable local destination. No accepted production release was replaced.

Before any attempt, obtain the expected filename-to-SHA-256 mapping from the two in-memory audits. A fresh interpreter in another working directory was given that mapping, the destination and the macro filename. It enumerated every member and checked the complete map. It also read E8 and E9 of the macro monthly sheet, with independent expectations 500 and 0 from the fixture. The map detects deviation from the candidate. The cell test can detect a consistently produced wrong number in those two positions.

| Code | Intervention | Sender observation | Fresh reader | Next defensible action |
|---|---|---|---|---|
| F1 | Default completeness rule | Incomplete regional edition | No destination | Repair coverage or request a separate qualified draft |
| F2 | Raise before the final directory rename | Timeout, no receipt | Destination absent, zero visible members | Establish that no writer remains and no commit occurred. Re-offer only under a valid order and duplicate policy |
| F3 | Perform the real rename, then raise the identical timeout | Timeout, no receipt | Four exact members, 500 and 0 | Report verified presence for that location. Seek attributable evidence if the promise requires it |
| F4 | Return normally, then fail before sending the notice | Four returned paths, notice unsent | Four exact members, 500 and 0 | Use the notice operation alone if authorized |
| F5 | Copy the exact four members separately | No receipt for the original attempt at this other destination | Four exact members, 500 and 0 | Presence alone cannot identify the writer or prove the intended transfer |
| F6 | Replace only the copied macro book with the separately built 501 book | Four names still visible | Full map mismatch, 501 and 0 | Isolate the mixed set. The recipient cannot use it as the intended edition |
| F7 | Call `publish_marts` again at F3 | Refused existing destination | Already checked under F3 | Reconcile the original event. A new path would create another distribution decision |

F2 is before **visibility**, after staging. An earlier pre-dispatch failure was tested separately by changing a recipient precondition in `test_changed_destination_and_unknown_attempt`. The provider received zero sends. A caller who can prove that rejection can correct the condition. A lost reply after dispatch leaves the sender uncertain. An empty listing alone is insufficient if the destination can be stale, inaccessible or still receiving work. HTTP retry semantics provide a useful narrower precedent [E3].

There are three distinct promises. **Availability** asks whether the approved bytes are present now. **Attribution** asks whether this order caused the effect. **Recipient acceptance** asks whether an authorized recipient accepted that edition for the intended purpose. F3 and F5 can satisfy a local presence check while failing to establish the other two. Preserve the partial qualification with the bytes. A file check cannot authorize broader use.

### 9.2. A managed attempt can recover without rebuilding

A separate experiment used `Recipient` and `_files` from `tests.integration.space.test_transfer_acknowledgement`, three small local members, a frozen selection, an independent journal and `level="stored"`. The recipient recorded its second member, then raised before returning its receipt. The sender reported `unknown`, one confirmed and two remaining. The recipient had two sends. “Remaining” counted the members for which the sender lacked proof. Resending both would have repeated a stored member.

1. In the first space, call `selection = space.freeze(_files(space))`. Within `space.offer(selection)` call `plan_send(host, target="box", journal=journal, level="stored")` and `send(host, plan=plan, journal=journal)` with `host.lose=1`. Save the attempt ID and exact plan.
2. Open `DataSpace.read_only(root)`. Call `reader.reconcile_transfer(host, journal=journal, attempt_id=plan.attempt_id, ordinal=1)`. With `host.wrong=True` the lookup returned an unrelated intent. Status remained unknown, sends stayed at two. With the correct evidence, lookup confirmed the member without another send.
3. Under the existing transfer authority, open a new offer for the same frozen selection and call `send` with the original plan and journal. Total sends became three. Repeating the settled call left the total at three. The second space used a read-only data view. The separately writable journal and recipient made an external effect possible. A read-only data root alone cannot be an agent's authority boundary.

This provider retained its lookup state in memory across the two space contexts. The independent filesystem reader in F2–F6 and this provider experiment establish different properties. Neither proves durable remote idempotency.

### 9.3. “Cancel”, “retry” and “notify” require different evidence

The controlled product commit test paused before effect reservation or just after commit. Both runs reported cancelled. The first had no transition and generation zero. The second had a canonical transition, generation one and confirmed effect evidence. A correct client reports the publication even after cancellation. A withdrawal needs a new, separately approved action.

In the product notification test the delivery receipt and materialized manifest remained confirmed after a lost notification response. The notification outcome was **unknown**. This differs from F4 where failure was injected before dispatch. Look up an unknown notice by its own identity and check recipient scope and duplicate handling. Sending a notice again is appropriate only after proving it unsent or when duplicate protection and explicit policy allow that specific repeat.

**Proposed recovery view.** Start with release identity, intended use and coverage, then one row per effect with its destination alias, selected member identity, required confirmation, last evidence, unresolved count, permitted next action and current decision owner. A new client needs a durable lookup by prior request key when the run ID itself was lost. This last lookup is a host requirement. No general cross-host recovery service was exercised.

## 10. A response that a program can use without reading prose

### 10.1. Separate the catalogue, evidence pages and returned values

**Measured.** The current SDK offers bounded projections with different continuation rules.

| Code | Actual experiment | Result | Client rule |
|---|---|---|---|
| M1 | Repeat `box.discover(kind="command", limit=10, offset=n)` with returned `next_offset` | 108 distinct entries in 11 pages | Keep the catalogue fixed and stop on the explicit end |
| M2 | Compare default `box.metrics.list()` with `invoke(box, {"action_id":"metrics.list"})` | 711 Python bindings. The projected list had 137 elements, 136 carrying a code, 135 with all six top-level fields, and a final item-limit marker | Nested truncation can affect the last apparent hit. A partial set cannot prove uniqueness |
| M3 | Give `metrics.search` an `offset` parameter through the machine adapter | Unexpected-keyword `TypeError` | Narrow by an economic term or use an authorized reader over a fixed catalogue. A continuation contract is missing on this route |
| M4 | Pass an extra top-level `retain` to the typed flow request | `machine.unknown_request_fields` | Field validation is useful. It does not authorize actions nested in an otherwise valid request |
| M5 | Project the G1 request with `max_items=1000`, JSON round-trip the projection and invoke it again | `acceptance.value_type_mismatch` | A display projection cannot reconstruct typed values. The host needs a typed resolver or validated input references |
| M6 | Call `result_view` on the T1 core result with limit one | Offsets 0, 1, 2 gave `series`, `periods`, `assessment`. Last next offset was null. All three individual pages reported incomplete | Track the union by collection. A final page can finish a multi-page read without representing the entire set |
| M7 | Call `result_view` on the managed B result | `machine.unsupported_projection` | `machine_evidence.result_view` expects a core `RunResult`. A managed-result adapter must extract goal facts explicitly |
| M8 | Close the G1 core result and project again | Runtime values changed from owned to released. `values_included` was false even while owned | Reading acceptance metadata never guarantees access to the actual numeric table |

In `sdk/machine.py`, `invoke` accepts an action ID and a bounded vocabulary of request fields. It treats the four metric calls separately, projecting their answers with an item and byte budget. Other calls dispatch to `box.invoke`. The count of 136 coded items in M2 depends on this catalogue and order. Clients should read the reported bounds and truncation markers.

**A non-advancing page.** On the G1 core result, call `result_view(result, limit=1, max_bytes=b)` and inspect `view_pages["outputs"]`. At 1,024 bytes the projection raised `evidence.page_limit`. At 1,280 and 1,536 it reported total one, returned zero and next offset zero. At 1,792 and 2,048 one output fit. `_pack` reserves metadata and stops before an item exceeding the remaining budget. A loop testing only for a non-null next offset can repeat forever. Byte thresholds are specific to this result.

A small client can already guard a single collection on a fixed, live result. This **caller example** covers the outer output names only. With G1, a budget of 1,280 raised the local exception on the first attempt. At 2,048 the list contained only `dataset`.

```python
from stratbox.sdk.machine import result_view

def output_names(result, budget):
    offset = 0
    names = []
    while True:
        doc = result_view(result, offset=offset, limit=1, max_bytes=budget)
        page = doc["view_pages"]["outputs"]
        following = page["next_offset"]
        if following is not None and following <= offset:
            raise BufferError("output page did not advance")
        names.extend(item["name"] for item in doc["outputs"])
        if following is None:
            if len(names) != page["total"]:
                raise ValueError("incomplete output listing")
            return names
        offset = following
```

**Proposed protocol.** Expose result identity, snapshot, collection, projection scope, order, row and byte ceilings, cursor, returned count and terminal or refusal reason. Keep separate cursors for output names, accepted uses of a name, diagnostics, effects and actual rows. Preserve exact decimals, units, value status and row evidence. If the cursor fails to advance, enlarge the budget within the grant once or request a smaller projection, then stop with an explicit size error. Do not treat this as an empty dataset. Recheck access on every read. A continuation token identifies a position. It confers no authority [E4]. Invalidation requires restarting the affected collection against an agreed identity.

### 10.2. Give the same facts to a person and to a second client

The following are **proposed** excerpts from one response format. Identifiers are synthetic and resolve only within an authorized scope. A full record binds the request, plan, executable basis, resolved selection, observation time, expected coverage, ordered goals, effects, evidence availability and revision of this response. The prose can change language. Programs should consume typed fields, as exemplified by the problem-detail convention in [E2]. Omitted fields in an excerpt grant no capability.

**Partial result.** “Debt is available at 1,250.5 million RUB. The overdue sheet repeats an observation, so overdue debt and its share cannot be used. No files were retained. Inspect the duplicate before requesting the two affected results again.”

```json
{
  "run": "r-B6", "execution": "partial", "coverage": "partial",
  "basis": {"input": "book-B6", "source": "cbr.corporate_lending.corp_debt_subj",
            "member": "debt.rub", "table_date": "2026-07-01", "displayed_row": "national"},
  "goals": [
    {"id": "debt", "state": "succeeded", "amount": "1250.5", "unit": "RUB",
     "scale": 1000000, "use": "native", "availability": "session"},
    {"id": "overdue", "state": "failed", "cause": "duplicate-1"},
    {"id": "share", "state": "failed", "cause": "duplicate-1", "requires": ["debt", "overdue"]}
  ],
  "finding": {"id": "duplicate-1", "code": "records.table_rejected.cbr.observation_duplicate",
              "predicate": "one_row_per_coordinate", "sheet_role": "overdue.rub"},
  "retained": [], "transfer": {"state": "not_requested"}, "next": ["inspect_duplicate"]
}
```

**Refused comparison.** “Q2 has been withheld. Q1 covers group A and H1 covers group B. Choose a comparable first quarter or inspect the two reported totals.”

```json
{
  "run": "r-G3", "execution": "refused", "goal": "investment-Q2",
  "source_values": [{"ref": "a", "window": "Q1", "value": "100", "scope": "A"},
                    {"ref": "b", "window": "H1", "value": "260", "scope": "B"}],
  "year": 2026, "unit": "RUB", "scale": 1000, "derived_value": null,
  "finding": {"predicate": "comparable_population", "state": "failed",
              "evidence": ["a", "b"], "bridge": "absent"},
  "next": ["inspect_inputs", "select_comparable_base"], "automatic_retry": false
}
```

**Stale review.** “The requested register is now available from saved records. Your earlier review found no eligible input. Review the new selection before running.”

```json
{
  "request": "micro", "execution": "not_started", "code": "space.binding_changed",
  "selection": {"source": "fns.sme", "issue": "2026-11-10", "profile": "R3",
                "read_from": ["records"]},
  "policy": "require_reviewed_selection",
  "previous": {"review": "v1", "route": "missing"},
  "current": {"review": "v2", "route": "reuse", "records": "group-2"},
  "effects_started_by_this_attempt": false,
  "next": ["inspect_difference", "review_again"], "automatic_retry": false
}
```

**Unknown transfer.** “The approved draft was sent for storage. The reply was lost. Check the original attempt at the destination before sending anything else.” Here the draft is approved for restricted inspection only. The receiver has yet to confirm storage.

```json
{
  "request": "q-F3", "edition": "draft-1", "calculation": "succeeded",
  "coverage": "partial", "permitted_use": "draft_inspection",
  "transfer": {"attempt": "a-1", "destination": "reader-2", "selection": "set-4",
               "required": "stored", "state": "unknown", "receipt": null},
  "notification": {"state": "not_started"}, "next": ["look_up"], "automatic_retry": false
}
```

**Second-reader check.** Extract just these four JSON objects. Save them as an array, discard the prose and pass the array to a separate interpreter. Remove `next` from the input to the decision function. For B6 select the successful goal, join both failed goals to the same duplicate finding and ask for inspection of that sheet. For G3 compare the scopes, check that the bridge is absent and withhold the null output. For P2 compare the missing and reuse routes under the exact review policy. For F3 use the attempt and required storage level to select lookup. These four decisions agreed with the suggested first actions in all four cases. Removing the shared cause, population evidence, previous review or attempt ID respectively caused the reader to stop in each case. This tests the information content of the examples, without establishing a general schema or permission to act.

The structured predicate in G3 requires the proposed operand comparison. The earlier and current review details in P2 require both reviews. F3 needs a saved dispatch identity. If those records do not exist, return an unavailable reason. A client must not reconstruct them by parsing the displayed explanation.

### 10.3. What an agent may do on its own

A host can publish a bounded catalogue of allowed actions with input and output types, permissible scope, side effects, deadlines, size limits and a reference to the current grant. A model can propose a binding, list exclusions, request missing choices, inspect a permitted plan, run an authorized local calculation and read authorized pages. A source change, wider scope, retention, replacement, distribution, cancellation of shared work or notification needs the respective grant. Enforce it at the action boundary. Hiding a button is insufficient. Neither a data value nor text in a source document modifies that grant.

The following **local policy experiment** takes already checked facts from a host. It chooses the next action without performing one. `absent` means authoritative absence with no outstanding writer. `confirmed` means evidence matched the commissioned effect at the required level. `same_order` and `safe_repeat` are separately verified conditions for resuming a transfer. The notice refers to this exact order. For this trial it was requested. Untrusted assertions of these flags are inadmissible.

```python
from itertools import product
from collections import Counter
import json

def next_step(doc, grant):
    state = doc["transfer"]
    if state == "unknown":
        return "look_up" if "lookup" in grant else "stop"
    if state == "absent":
        if doc["notice"] == "unsent" and doc["same_order"] and doc["safe_repeat"] and "send" in grant:
            return "resume_transfer"
        return "stop"
    if state != "confirmed":
        return "stop"
    if doc["notice"] == "unknown":
        return "check_notice" if "lookup" in grant else "stop"
    if doc["notice"] == "unsent":
        return "send_notice" if "notify" in grant else "stop"
    return "done" if doc["notice"] == "confirmed" else "stop"

out = Counter()
for state, notice, same, safe, read, send, notify in product(
        ("absent", "unknown", "conflict", "confirmed"),
        ("unsent", "unknown", "confirmed"), *[(False, True)]*5):
    record = dict(transfer=state, notice=notice, same_order=same, safe_repeat=safe)
    grants = {k for k, v in zip(("lookup", "send", "notify"), (read, send, notify)) if v}
    step = next_step(json.loads(json.dumps(record)), grants)
    assert (step == "resume_transfer") == (state == "absent" and notice == "unsent" and same and safe and send)
    assert (step == "send_notice") == (state == "confirmed" and notice == "unsent" and notify)
    assert (step == "done") == (state == notice == "confirmed")
    out[step] += 1
print(out)
```

The 384 combinations gave 268 stops, 48 transfer lookups, 16 notice checks, 32 completed cases, four eligible transfer resumptions and 16 notice sends. The independent count for resumption is one transfer state × one notice state × two fixed repeat conditions × a required send grant × two choices each for read and notify. For notice sending the transfer must be confirmed, the notice unsent and notification authorized, leaving four free binary inputs. No unknown transfer authorized a send. A policy that resends whenever a transfer reply is missing would propose another send in all 96 unknown combinations before considering grants. Even after checking the send grant alone, 48 unsafe proposals remain.

This is a finite decision-table test of a proposed policy. It validates no receiver, grant issuer or concurrent reservation. A production consumer must validate the schema, reject inconsistent or stale evidence, bind lookups to an exact effect and recheck policy before acting. A host with no reliable lookup should permit inspection and stop. A human message can summarize the same choice without changing the state machine.

## 11. Effort across four clients

### 11.1. The same four questions at four entrances

This is an **expert walkthrough**, including explicit gaps in the current routes. Direct Python means callers with their own typed objects. A managed call uses a space and its inventory. A notebook means a supplied task template, without adding arbitrary Python cells. A machine client uses `sdk.machine` and authorized host operations. With unrestricted Python all four could embed the same script, making the comparison uninformative.

| Code | Task | Direct Python | Managed space | Notebook | Machine client |
|---|---|---|---|---|---|
| U1 | Quarter, no saved original | Known series and cells permit a short independent sum. With identified monthly observations use `operation.timeseries.aggregate`. The caller verifies the three inputs | Select the native table once, then aggregate it. Use `replace` to add independent goals and persistence. Check the actual retention policy | The regional task builds books. It offers no equivalent one-table issuance dialogue. A Python cell can use section 3 | Resolve a unique metric against a complete candidate set. Supply typed inputs through a host. Get the value separately from the result projection |
| U2 | Explain November | `metrics.explain` locates fields and issues. Read the matrix evidence for what actually entered the report | Open the specific run, recover the retained panel and correlate its source dates to the monthly position. Recompute only if the question changes | `OPEN_RUN_ID` can recover the books when still present. A cell explanation needs the matching audit and a reader for it | The metric projection can explain the rule. A separate verified mapping to the particular release is needed for an assertion about a cell |
| U3 | Repeat or restate January | Reopen the sealed forecast by ID. For restatement resolve, load, patch and seal a new revision with its own basis | A managed statistical selection can supply facts. Forecast storage, evidence access and compatibility of the two dates still need coordination | No equivalent complete template was established. Present the revision choices through a host or use the Python route | The resolver accepts typed history inputs. A trusted forecast operation has to bind and check the chronology at handoff. A projected value alone is insufficient |
| U4 | Ready, confirmation missing | Inspect the entire approved map. A local file presence check cannot decide which order caused it | Reconcile the original recorded attempt. Send only the remainder under the same plan if authorized | Reopen first. Use a task's supported publication resume only for a matching publication. It cannot settle an unrelated notice | Read an attempt by identity through the host, evaluate section 10, then request at most one granted transition. Preserve unknown if lookup is unavailable |

The practical alternative to a new interactive client for U1 is a maintained, named Python preset. The practical alternative to U4 automation is a read-only list of unresolved orders and independent recipient checks. Choose that simpler route when the recipient cannot support an authoritative lookup. A GUI cannot manufacture this capability.

### 11.2. Count the choices and the repair, without scoring the clients

Use the following fixed protocol. The operator already has read access, a supplied workbook or a selected prior result, and a valid target for the original order. Each **decision** resolves one independent unknown. Each **re-entry** supplies one unchanged semantic field a second time. A **hidden setting** is one of the listed facts absent from the summary being evaluated, even if recoverable elsewhere. A **repair** is one decision, retrieval, submission or verification after the stated fault. These are counts of the defined interactions, independent of keystrokes, automatic RPCs and elapsed time.

| Code | Starting information and required decisions | Unchanged fields in a fresh second submission | Settings hidden by a minimal summary | Recovery after the stated fault |
|---|---|---|---|---|
| U1 | **4** from the sentence alone. Choose quarter, territory, population and currency scope. **2** with an exact preset that binds the latter two. A member name may leave both unresolved | **8** groups Q1–Q8 if the original inspection is fully re-entered unchanged alongside a new goal. Additional goals and effects are excluded | **3** with a compute count alone, selected edition, retention and output lifetime | Ambiguous population after search. **2** actions, select the candidate and verify the resolved scope. No fetch is required to make that decision |
| U2 | **0** for a selected cell and release if the question concerns the date convention. **1** more to choose an information boundary for an as-of claim | **4** for a detached lookup requiring release, sheet, row and column | **3** behind the month label, counting native date, comparison boundary and availability evidence | Missing explanation. **2** actions, retrieve the matching evidence and verify the coordinate. If unavailable, stop with the convention only |
| U3 | **1** to choose saved versus corrected when “repeat” is ambiguous. **1** additional boundary for corrected facts without a specified horizon | **4** if reconstructing the unchanged target, series selection, model and assumptions manually for restatement. The new date is extra | **3** in a printed fact cutoff, resolver policy, selected revision and model identity | H2 offered as historical. **3** actions, select January eligibility, recalculate and verify the exported basis and value. Opening an already verified saved result needs just **1** retrieval |
| U4 | **0** for a permitted status check on the selected order. **1** new authorization if the relevant effect falls outside the grant | **4** for a manual lookup by order, destination, selected set and required evidence level | **3** in “ready”, coverage, transfer evidence and notice evidence | After an unknown reply, **1** lookup if it proves completion. If it proves absence and repeat is authorized, **3** actions including resume and verify. For a known unsent notice after confirmed delivery, **2** actions, send notice and verify |

The re-entry column describes a deliberately stateless form. These are **avoidable entries** in that form. Actual entry requirements vary by client. Each column assumes the same second operation. Holding fewer facts can appear cheaper only by weakening what the reader can establish.

| Code | Direct Python | Managed space | Notebook template | Machine with scoped references, proposed |
|---|---|---|---|---|
| U1 | 0 repeated groups with a retained selection object | 0 by extending `short` as in section 3 | Outside the template | 0 with a verified selection reference |
| U2 | 4 fields for a detached book without the selected coordinate, 0 with its attached coordinate | 0 if release and coordinate are retained together. Reopening by ID alone still needs 3 coordinate fields | 3 coordinate fields after opening the exact book set by ID, plus an audit reader | 0 with a verified cell reference |
| U3 | 0 while holding the recorded model and selection recipe, up to 4 when rebuilt by hand | Requires the forecast owner as in U3. A statistical run ID alone cannot restore the model | Outside the template | 0 with a restatable basis and a new cutoff |
| U4 | 4 with a detached lookup form, 0 with the original order object | 0 with the original plan, selection and journal. Member ordinal identifies the disputed member | Outside the template for an arbitrary recipient | 0 with a durable reference to the original attempt |

A reference still has to be selected or supplied once. Zero means no retyping of those **unchanged** fields. In all supported columns the economic decisions and the evidence required for repair stay the same under the specified conditions. Expanding the summary to show the three named settings in each row reduces that specific hidden count from three to zero, including explicit “unknown” where appropriate. It does not resolve an unknown availability date. The new implementation cost is storing and authorizing the lookups. A transient object is adequate when there will be no second session.

### 11.3. What to pass to an application

| Code | First view | Details the client can request | Actions to keep distinct |
|---|---|---|---|
| U1 | Resolved economic title, scope, quarter, unit, three expected months, value and coverage | Alternatives and exclusions, source units and cells, reference and edition, effects, work observed and remaining | Inspect, extend, keep records, offer a bundle, authorize delivery |
| U2 | Display date beside source dates, comparison boundary and availability status | Release and layout identity, metric, coordinate, parent cells, calendar rule, territory and gap reason | Explain this copy, verify historical eligibility, rebuild with a different reference |
| U3 | Original and revised results, selected mode, target, information date and model | Selected revision, publication and knowledge evidence, rate, assumptions, difference from the predecessor | Open, reproduce, reconstruct, restate, change assumptions |
| U4 | Edition, intended use, required confirmation, confirmed and unresolved effects, permitted next step | Complete member map, predecessor, recipient evidence, notice attempt and observation times | Check, resume remaining work, notify, request a new decision |

**Defaults proposed for all four.** Automatically expand an unambiguous period and perform exact, applicable unit conversions. Prefer an already authorized immutable input of the required identity. Reveal the resulting scope, defaults, provenance, uncertainties, lifetime, control writes and intended effects before the first consequential step. Ask for a decision when the population, revision rule, use of missing data, evidence level or external consequence changes. An approved recurring policy can supply that decision within its stated limits.

**Cost of a change.** Corrected rows require reselecting affected inputs for a refresh. Preserve the earlier release and recompute descendants that depend on the correction. A territory reference change calls for renewed comparability checks even with equal totals. A changed formula needs a new calculation basis. A purely visual change can reuse accepted values but requires rendering and checking the new artifacts. A new series like G needs a domain definition of applicability, time spans and scale, a source mapping of scope-changing notes and a tested use in the calculation. The client can reuse the same choice and result fields if they already express the new distinction. If no such field exists, extend the shared meaning before adding client shortcuts.

**What would change the design.** Compare an exact preset, a guided choice and a free-text suggestion in counterbalanced tasks with novice and experienced users. Include a second plausible population, a changed source, an unavailable receipt and a lost notice. Record first correct answer, unwarranted claims of historical availability, unintended writes, duplicate sends, repeated fields and time to correct recovery. Reject shortcuts that produce a wrong population or duplicate effect even if median completion is faster. If users recover equally well with the smaller preset and a reference, retain that simpler route. No such user observations are included here.

## 12. Reproduction and remaining uncertainty

### 12.1. Test the public routes and account for failures

Two prior observations motivated the controls. Equal values can conceal different selections and retention. A cancelled or failed task can have committed an effect. Both were retested at the commit in the metadata. The public quarter, changes between notebook cells, history handoff, output page limits, lost assessment and decision table are direct experiments for this study. The synthetic controls require no prior user session.

Use a disposable checkout, scratch space outside it, and an isolated Python environment with the repository's dependencies. The observed environment was Linux, CPython 3.12.16, pytest 9.2.0, openpyxl 3.1.5, XlsxWriter 3.3.5, pandas 2.2.3, xlrd 2.0.2, requests 2.34.2 and urllib3 2.8.1. The notebook trial also used nbformat 5.11.1, ipykernel 7.4.0 and jupyter_client 8.10.0. Use a fresh data root for each independent case. Reuse the root only where a case requires replay or recovery. The tests with registered HTTP readers used finite local providers.

Run these groups separately in Bash from the checkout root. Continue after a failing group to preserve all observations. Test results below include the untouched cases only. The probes and controlled reruns have no weight in these counts.

```bash
export PYTHONPATH="$PWD/src:$PWD:$PWD/tests"
export PYTHONDONTWRITEBYTECODE=1
python -m pytest -q -p no:cacheprovider tests/sdk_target
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
u=tests/integration/standard_routes
v=tests/integration/space
n=tests/integration/notebook_tasks
run_selection() {
    python -m pytest -q -p no:cacheprovider --tb=short -rsf "$@"
}
run_selection "$v"/fns/test_goal_matrix.py \
    "$v"/test_{preflight,goal_planning,named_composition,shared_evidence}.py \
    "$u"/test_cbr_worksheet_{goals,editions,boundaries}.py
run_selection "$n"/test_{notebook_shared_directory,dependency_report,progress_diagnostics,task_routes,analytical_run_lifecycle}.py \
    "$u"/test_notebook_task_equivalents.py
run_selection "$v"/test_transfer_{acknowledgement,restart}.py \
    "$u"/test_{journal_delivery,product_delivery,product_recovery_effects,product_notifications,product_fault_completion,product_diagnostics}.py
run_selection tests/forecasting "$u"/test_{period_conversion,economic_marts,country_projection}.py \
    tests/domains_target/fns/test_harmonisation.py
run_selection "$v"/fns/test_{regional_parity,shared_execution,goal_cancellation}.py \
    "$u"/test_product_commit_boundaries.py tests/core_target/test_work_accounting_{physical,waiting}.py
```

| Code | Group | Passed | Failed | Setup error | Skipped |
|---|---|---:|---:|---:|---:|
| L1 | SDK | 107 | 0 | 0 | 0 |
| L2 | Input selection and worksheets | 48 | 5 | 0 | 1 |
| L3 | Session and notebook routes | 69 | 0 | 0 | 0 |
| L4 | Recovery and effects | 76 | 0 | 0 | 0 |
| L5 | Forecast and statistical meaning | 42 | 0 | 0 | 0 |
| L6 | Cross-route checks, commit and work accounting | 20 | 0 | 1 | 0 |
| Total | 369 selected cases | 362 | 5 | 1 | 1 |

| Code | Expectation and first discrepancy | What was verified separately |
|---|---|---|
| K1 | `test_separate_and_joined_execution_have_identical_facts_and_less_work` reuses two normalized goals in a narrower external-only request. `Request.__post_init__` in `actions/preparation/goals.py` raised `goals.read_outside_policy` before measurement | In memory only, use `replace(g, read_from=("external",))` on the first two goals returned by the test request factory. Keep all assertions. The projected facts matched and index calls, asset fetches and extractions each fell from three to two. The original test remains failed |
| K2 | `test_combined_and_cold_worksheet_routes` expected success and received partial execution | The share succeeded. Alignment reached the qualification refusal in B9. Test native recovery independently of alignment |
| K3 | Both cases of `test_local_component_qualification` raised `KeyError("dataset")` on the aligned goal | Intercept `GoalResult.output` only to read outcome and diagnostics before calling the unchanged accessor. Both cases already had `source.qualified_use_required`. An absent output is the later symptom |
| K4 | `test_currency_reconciliation_preserves_reported_figures` expected `samples == {}` with `examples=0`. Actual result was `{"unevaluated": []}` | This is a shape disagreement about empty examples. It establishes no numerical error. A machine contract must distinguish omitted, empty and unevaluated |
| K5 | Setup for `test_science_invalidated_after_effect_preflight_is_refused_by_actual_commit` required a complete input. Synthetic district and national rows inherited a regional `name` while `cnt_name` changed. `fns.sme.geography_alias_differs` produced partial coverage before the commit test | In memory only, decode the test provider's rows, set `name` equal to `cnt_name` for the conflicting rows and encode them again. The same test then reached and passed its invalidation assertion. The original setup error remains |
| K6 | The reviewed workbook corpus was absent for `test_qualified_edition` | The single identified issue in section 3 supports one selected public route. Broader edition agreement is untested |

The first consumer often has more useful information than the last exception. K3 can be addressed at the client by inspecting the failed goal before accessing its value. That still leaves the producer and consumer qualification mismatch to investigate. K1 and K5 show why relaxing a validation rule merely to reach the intended test would give weaker evidence.

**If the publisher has replaced the workbook.** This synthetic substitute lets a reader exercise selection, aggregation and replay without the original bytes. Define the function first. In section 3.2 replace the two lines that read and verify the specific archived payload with `payload = example_input()` and read `A3` instead of `A5`. The tab means total. The header specifies million RUB and the months are July through September 2026. The test label is local to this sheet. It carries no evidence of a match to another geography.

```python
from io import BytesIO
from openpyxl import Workbook

def example_input():
    book = Workbook()
    sheet = book.active
    sheet.title = "\u0438\u0442\u043e\u0433\u043e"
    sheet.append(["\u041e\u0431\u044a\u0435\u043c \u043a\u0440\u0435\u0434\u0438\u0442\u043e\u0432, \u043c\u043b\u043d \u0440\u0443\u0431."])
    sheet.append([None, '\u0418\u044e\u043b\u044c 2026',
                  '\u0410\u0432\u0433\u0443\u0441\u0442 2026',
                  '\u0421\u0435\u043d\u0442\u044f\u0431\u0440\u044c 2026'])
    sheet.append(["Area A", 2000, 3000, 4000])
    data = BytesIO()
    book.save(data)
    return data.getvalue()
```

B3 through D3 give an independent expectation of `(2000 + 3000 + 4000) / 1000 = 9` billion. The section 3 calls returned three rows, no saved original or records on the short path, 9 with no missing months, and one records read and one projection on the retained path. Only these interface checks carry over to the substitute. The real issue's digest, coordinates, region and value remain specific to its bytes.

**Change only the time heading.** Replace B2 through D2 of the synthetic book with Excel dates for the three month ends, leaving their default day-level format. A repeat gave three observations of kind `flow`, each with `period_kind="as_of"` and null interval endpoints. The native goal still succeeded with complete coverage. With exactly the same date values, setting each cell's `number_format` to `"mmmm yyyy"` restored three full monthly intervals. All three native runs reported the same amounts.

The first distinction is visible in `domains/cbr/methods/interpretation/measurement.parse_period`. A day alone maps to a point. An interval-oriented source can supply a monthly date display as evidence for month interpretation. The later `workbooks.project` accepts either a point or an interval end for period selection. This explains the interval guard in section 3.2. A client sorting the three null endpoints first would raise a Python comparison error, obscuring the more useful question about period evidence. A display change in a **source** can therefore change meaning. The reuse rule in section 11 for purely visual changes applies only after excluding this possibility.

### 12.2. Recreate the history handoff without a publisher

This standalone synthetic program uses the typed public action and the existing forecasting workspace. It prints the value, displayed cutoff and accepted input identity. Compare the first two lines against the independent calculation in section 8. The output comparison reads the saved file after reopening the forecast.

```python
from datetime import date
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from openpyxl import load_workbook
from stratbox.sdk import StrategyBox
from stratbox.sdk.forecasting import (
    CellEdit, CellKey, FactSelection, ForecastPatch, ForecastScenario,
    ForecastWorkspace, lending_forecast, parse_period,
)
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.cuts import KnowledgeCut
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history import (
    PublicationRevision, RevisionChronology, RevisionPolicy,
    bind_publication_revision,
)

def revision(name, level, published, sequence, order):
    rows = tuple(
        dict(metric=metric, period="2025", unit="RUB",
             value=Decimal(amount), value_status="reported")
        for metric, amount in (("corporate", level), ("retail", 50))
    )
    data = SourceDataset("fixture.lending", rows, issue_id="2025",
                         assessment=Assessment("complete"))
    evidence = RevisionChronology(
        "rule", "release." + name, published, None,
        KnowledgeCut("stream", sequence, 0), order,
    )
    return bind_publication_revision(data, PublicationRevision(
        data.source_id, data.issue_id, name, occurrence_id=name,
        chronology=evidence,
    ))

inputs = (revision("early", 100, date(2026, 1, 8), 5, 1),
          revision("late", 120, date(2026, 2, 20), 15, 2))
cutoff = date(2026, 1, 15)
names = ("corporate", "retail")
picks = tuple(FactSelection(n, parse_period("2025"), "RUB", {"metric": n})
              for n in names)

def key(name):
    return CellKey(name, "base", parse_period("2026"))

def evaluate(as_of, end, rate="0.10", revisions=inputs):
    with TemporaryDirectory() as work, StrategyBox() as box:
        policy = RevisionPolicy(mode="as_published_at", publication_cutoff=as_of)
        with box.invoke("command.observations.resolve_revisions",
                        inputs={"datasets": revisions, "policy": policy}) as result:
            if result.outcome != "succeeded":
                return [item.code for item in result.diagnostics]
            ref = result.accepted_use("dataset")
            facts = ForecastWorkspace.load_facts(box.evidence, ref, cutoff=end, selections=picks)
        path = Path(work) / "model.db"
        ws = ForecastWorkspace(path)
        ws.create(lending_forecast("loan", "Loan", first_year=2026, last_year=2026,
                  scenarios=(ForecastScenario("base", "Base"),), facts=facts,
                  entered_growth=frozenset(names)))
        edits = tuple(CellEdit(key(n + "_growth"), Decimal(rate)) for n in names)
        ws.apply_patch("loan", ForecastPatch(0, edits))
        rev = ws.seal_revision("loan", expected_version=1)
        reader = ForecastWorkspace(path)
        value = reader.evaluate_revision(rev.id).cells[key("corporate")].value
        file = path.with_suffix(".xlsx")
        reader.export(rev.id, file)
        wb = load_workbook(file, data_only=True)
        row = next(r for r in wb["Forecast"].values if "Corporate lending" in r)
        assert value in row
        basis = dict(wb["Basis"].values)["Fact cutoff"]
        wb.close()
        return value, basis, ref.value_identity

feb = date(2026, 2, 25)
for dates in ((cutoff, cutoff), (feb, cutoff), (feb, feb)):
    print(evaluate(*dates))
```

For H4 replace the second member of `revisions` with `revision("late", 100, date(2026, 2, 20), 15, 2)`. For H5 use `revision("late", 120, None, 15, 2)`. For H6 set `rate="0.15"` with the original January selection. A stable displayed result is compatible with changed evidence. The two dates should be checked independently even if the workbook displays only one of them.

### 12.3. Recreate the lost reply and mixed edition

The fixture below uses public geography labels encoded as Unicode escapes and synthetic quantities. It makes a real temporary local installation with two intervention points. The subprocess has no Stratbox objects. It reads a destination, an expected map and one workbook name. The notice exception stands in for a failure before handoff. The separate notification test in section 9 covers loss of a reply after dispatch.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json, shutil, subprocess, sys
from stratbox.actions.products.economic_marts.snapshot import WIDE
from stratbox.sdk.economic_marts import BOOK, pin_records, build_marts, publish_marts

country = '\u0420\u043e\u0441\u0441\u0438\u0439\u0441\u043a\u0430\u044f \u0424\u0435\u0434\u0435\u0440\u0430\u0446\u0438\u044f'
region = '\u0411\u0435\u043b\u0433\u043e\u0440\u043e\u0434\u0441\u043a\u0430\u044f \u043e\u0431\u043b\u0430\u0441\u0442\u044c'
header = ("region_code,region_name,le_not_ceased__all,le_bankruptcy_proceedings__all,"
          "le_ceased_bankruptcy_liquidation__all,le_not_ceased__commercial\n")

def select(root, x):
    csv = root / "one.csv"
    csv.write_text(header + f",{country},{x},,0,401\n31,{region},20,,1,12\n", encoding="utf-8")
    spec = dict(target="fns.1yur", issue="2020-01-01", available_on="2020-01-02",
                path=csv.name, schema=WIDE)
    return pin_records(root, [spec], through="2019-12", as_of="2020-03-01")

child = """
import hashlib, json, sys
from pathlib import Path
from openpyxl import load_workbook
dest = Path(sys.argv[1])
expected = json.loads(sys.argv[2])
files = list(dest.iterdir()) if dest.is_dir() else []
got = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files if p.is_file()}
print(dest.name, len(got), got == expected, end=" ")
if sys.argv[3] in got:
    wb = load_workbook(dest / sys.argv[3], data_only=True, read_only=True)
    print(wb.worksheets[1]["E8"].value, wb.worksheets[1]["E9"].value)
    wb.close()
else:
    print()
"""

with TemporaryDirectory() as work:
    base = Path(work)
    records, wiki = base / "records", base / "wiki"
    records.mkdir()
    first, second = select(records, 500), select(records, 501)
    draft = build_marts(first)
    changed = build_marts(second, scenario="macro")
    expected = {k: v for item in draft.values()
                for k, v in json.loads(item["audit"])["workbooks"].items()}
    assert len(expected) == 4

    def inspect(path):
        subprocess.run([sys.executable, "-c", child, str(path), json.dumps(expected), BOOK],
                       check=True, cwd=base)

    rename = Path.rename
    for mode in ("default", "pre", "post", "notice"):
        dest = wiki / mode

        def move(src, to):
            if Path(to) == dest and mode in ("pre", "post"):
                if mode == "post":
                    rename(src, to)
                raise TimeoutError("no reply")
            return rename(src, to)

        try:
            with patch.object(Path, "rename", move):
                paths = publish_marts(draft, dest, allow_partial=mode != "default")
            if mode == "notice":
                assert len(paths) == 4
                raise RuntimeError("notice unsent")
        except (ValueError, TimeoutError, RuntimeError) as exc:
            print(mode, type(exc).__name__)
        inspect(dest)

    other = wiki / "other"
    shutil.copytree(wiki / "post", other)
    inspect(other)
    (other / BOOK).write_bytes(changed["macro"]["workbooks"][BOOK])
    inspect(other)
    try:
        publish_marts(draft, wiki / "post", allow_partial=True)
    except ValueError as exc:
        print(exc)
```

### 12.4. Recreate notebook review and restart

Use the code cells in `examples/notebooks/Stratbox_Regional_Mart.ipynb` in their original order, counting code cells from one. The following is the protocol for N6–N9. It leaves the notebook untouched.

1. Choose an absolute temporary data directory. In its `regional-archive` subdirectory write `2020-01-01_1-YUR.csv` in UTF-8. Use the first five columns of the header in section 12.3, followed by one national row with empty region code, the same country label, 500, an empty cell and 0.
2. Start a fresh Python process at the checkout root. Set `STRATBOX_LAUNCH=local`, `STRATBOX_HOME` to that checkout, `STRATBOX_HOST_POLICY=offline` and `STRATBOX_DATA_ROOT` to the data directory. Use `InProcessKernelManager` from `ipykernel.inprocess.manager`, `start_kernel()` and `kernel.shell.run_cell(source, store_history=False)` for each cell. Check the returned success flag.
3. After the first cell set `DATA_ROOT` and `ARCHIVE_FOLDER` to the directory and subdirectory as `Path` objects in the shell's `user_ns`. Set `PROFILE="ru-core"`, `MAX_PARALLEL=1`, `AS_OF="2020-02-01"` and `DATE_TO="2019-12-31"`. Run once with `PREFLIGHT_ONLY=True`. Inspect the decision counts and the new directories. Close the kernel.
4. Repeat with execution enabled and 500 initially present. Immediately after cell three rewrite 500 to 501 without changing the file size. Record the resulting run ID and read each returned book independently. Locate the populated C7 values and C6 dates across the data sheets. Compute each file's SHA-256.
5. In another process use the same settings, data root and exact `OPEN_RUN_ID`, with preview and publication resume disabled. Compare the ID, outcome, values and all three hashes. In a separate execution trial with no selected run, change only `DATE_TO` to `"2020-01-31"` after cell three. Check the stop before a new result.

Some in-process kernels reported a pending I/O task at shutdown. The saved files were independently readable after exit and their hashes matched on reopening. These observations cover local execution, settings and recovery. They leave interactive display, clean front-end shutdown and transport to another host unverified.

### 12.5. Limits that matter to an adoption decision

- **Economic evidence.** The quarter is a calculation on one identified copy of a rolling series. A later download may differ. Exact replay requires that copy or the verified retained selection for the narrower question. The synthetic registers, survey, forecast, worksheet defects and partial products establish controlled distinctions only.
- **Execution.** Selected local tests and deliberate interventions expose specific paths. No full-suite, throughput, latency, operating-system matrix, remote recipient, distributed recovery or concurrent-writer assurance follows. The local rename exposes a visibility boundary. A different destination needs its own interruption test and authoritative reader.
- **Human use.** The client comparisons are expert analysis. No user success rate was measured. The proposed screens, portable response format, permission checks and agent decisions are design proposals. The policy trial tests a finite set of trusted facts.
- **Smallest next check.** Give an independent reader only a release reference and its permissions, remove the first process and introduce an updated source. Ask for the original value and qualification, a corrected value with a new basis and the outstanding effect. Run once with the relevant evidence expired. A successful answer in the last case must say which claim can no longer be proved. This would test the entire proposed handoff, which the separate controls here do not establish.

## 13. Findings for review

The immediate priority is to preserve enough information for the next legitimate decision. A short preset is already useful where a supplied source is unambiguous. For consequential work, close the gaps in qualification, historical selection and effect lookup before allowing an additional client to act autonomously. The following findings are candidates for review. Adoption of defaults, retention periods, permitted partial uses and receiver obligations remains a product decision.

| Code | Finding | Applies when | Evidence and counterexample | User consequence | Destination for review |
|---|---|---|---|---|---|
| D1 | Resolve economic meaning before choosing a data route | Multiple populations, periods or currency scopes can fit | No hit for the original phrase, 57 for the English term. A uniquely bound preset needs no ranking | Ask only for unresolved dimensions. Show rejected alternatives | Science for measure semantics, Target WHAT for the dialogue |
| D2 | Keep a direct calculation and add state by explicit need | Inputs are identified, the user can specify lifetime and use | Three months give 146.414. A missing month withholds the total. Two equal compute counts hide different retention | Start small, add independent goals and persistence without changing the initial meaning | Current HOW for the tested calls, Target HOW for expansion |
| D3 | Name the scope of every review | Files, references or inventory may change | A changed inventory refused an exact review. A changed reference passed. The notebook used 501 after 500 | Choose a fixed basis or bounded fresh resolution. Review material differences | Architecture for binding ownership, Target WHAT for approval |
| D4 | Count shared reads separately from goal readiness | Multiple demands can share a source | Three reader calls became one. A duplicated numerator still disabled two results | Cancel one demand and keep the surviving results visible | Current HOW for work evidence, Target HOW for progress |
| D5 | Preserve dates, gap reasons and comparable scope at the cell | A report position differs from a native observation | November uses December 1 as a boundary. A source gap, zero and undefined ratio require different repairs | Explain a cell without implying availability or introducing a false zero | Science for calendar and eligibility, Target HOW for the cell lookup |
| D6 | Retain the qualification through closure and inspect the operands | A result may outlive its live value | Three input problems shared one failure code. A live unknown assessment disappeared on reopening. Equal scopes give a valid 160 | Recover the precise restriction or state that evidence is unavailable | Current HOW for the loss, Science for comparability, Target WHAT for restricted use |
| D7 | Bind historical eligibility to the accepted facts | An issue can be revised after the forecast date | 110 and 132 both appeared with a January cutoff. Two distinct revisions also yielded 110 | Open, reproduce and restate separately. Label any changed assumption | Science for chronology, Target HOW for the handoff |
| D8 | Settle each effect against its own evidence | A write or notice may have occurred before the reply was lost | Identical timeouts left zero or four files. A separate copy passed the same presence check | Verify the original attempt, then act only on the unresolved and authorized part | Architecture for receiver duties, Target WHAT for required confirmation |
| D9 | Give programs bounded, complete reads or an explicit stop | Output size, authority or evidence lifetime is limited | Eleven pages enumerated commands. A smaller output page returned no item and the same offset. A projected input lost its type | A second client can stop safely without guessing from prose or silently widening access | Current HOW for projection limits, Target HOW for typed references and continuation |

## 14. External evidence

| Code | Source | Exact use and limit |
|---|---|---|
| E1 | [Bank of Russia, funds placed and raised](https://www.cbr.ru/statistics/bank_sector/sors/) and [regional loan volume workbook](https://www.cbr.ru/vfs/statistics/BankSector/Loans_to_corporations/01_04_D_New_loans_subj.xlsx) | The publisher distinguishes the volume of loans granted to resident legal entities and individual entrepreneurs by region from outstanding debt. The locator is rolling. The values in section 3 come from the identified archived public copy. Newly served bytes can differ |
| E2 | [RFC 9457, section 3.1.4](https://www.rfc-editor.org/rfc/rfc9457.html#section-3.1.4) | The human-readable problem detail should not be parsed for machine decisions. This supports separate predicate fields in section 10. It does not specify statistical qualifications |
| E3 | [RFC 9110, section 9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) | Automatic retry of a non-idempotent request needs a basis for idempotent semantics or evidence that the first request was never applied. The filesystem trials require their own effect evidence |
| E4 | [Google AIP-158, pagination and opaque tokens](https://google.aip.dev/158#opacity) | The page token serves continuation and must convey no authorization. Section 10 separately tests progress of a local numeric offset |
| E5 | [WAI-ARIA 1.2, progressbar role](https://www.w3.org/TR/wai-aria-1.2/#progressbar) | An indeterminate progress bar omits `aria-valuenow`. This supports the display rule for an open total. The SDK experiments concern work accounting only |
