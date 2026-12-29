# Code architecture and extension rules for Stratbox

**RESE-008 · 29 December 2026 · Research · Statistical methods, catalogues, execution, SDK, products and resource bindings**

**Recommendation for review.** Keep the six package areas. Give each statistical decision one author and test it where the next operation first relies on it. Put source interpretation in the publisher family, cross-source definitions in an explicit calculation, and the choice of what belongs in a report in that product. Let the SDK express requests, bind resources and expose evidence. Extract reusable selection and qualification decisions from the SDK in small steps. A new top-level application package would be premature.

**Evidence and scope.** At `main` commit `7e78fa34381e33c4fda48093484d8e439151369d`, all 122 selected architecture and catalogue tests passed. A valid worksheet still failed preparation, identical matrix rules acquired different rights depending on how they arrived, and opening a transcription could fail before review. Controlled copies also exposed a cheaper way to add a calculation, a working route to a fifth report tab and a method change invisible to the catalogue digest. These are local findings from public code and synthetic inputs. The designs below are proposals. No production change or approval of a statistical method follows from them.

## Contents

1. **What an extension should cost.** Set the comparison and the conditions for changing the recommendation.
2. **Where the current decisions live.** Follow actual imports, registrations, execution paths and state.
3. **Three producer–consumer disagreements.** Locate the first refusal and test tempting corrections.
4. **Quarterly investment from two releases.** Compare an ordinary calculation, a registered series, a calculation target and another publisher.
5. **How a calculation reaches its next reader.** Test forecasting, changes to method code and retirement.
6. **Declarations, code and generated projections.** Price a sheet role and a change to eight clients.
7. **Two registers and an office density.** Place calendar, mapping, denominator and parent rules.
8. **A report sheet, a product and a replacement.** Separate display, membership, qualification and authority.
9. **What survives a change of implementation.** Substitute a reader and test source and staged packages independently.
10. **Where to put new code.** Define the SDK boundary, dependency directions and four concrete layouts.
11. **Six changes and their actual reach.** Compare predicted work, controlled changes and two historical diffs.
12. **Which restructuring is worth the cost.** Compare alternatives and specify an incremental route with automatic checks.
13. **Local verification.** Reproduce the counts, controls and experimental extension.
14. **Findings for synthesis.** Identify the disposition and limits of each claim.
15. **External sources.** Locate the specific concepts used in the comparisons.

## 1. What an extension should cost

### 1.1. Start with the first question that changes

A publisher adds a worksheet to a debt workbook. A recipient asks for another tab in a report. Both requests mention a sheet. The first changes what the source can testify to. The second may leave every observation unchanged. Using a single worksheet registration mechanism for both would tie acceptance of evidence to a presentation choice.

The harder case is a new investment series. One team already has two observations and wants the second quarter. Another needs a continuing series, corrections, offline lookup and a report. A third wants to reproduce the number after the series is withdrawn. They can share a calculation without accepting the same obligations. The experiment in Section 4 separates these cases by adding one obligation at a time.

The design criterion is **which decision could change independently** [E1]. A unit multiplier and an axis label are examples. A change in the meaning of the measured population may require both a new source rule and a decision about continuity in an existing product. The second owner should see an explicit incompatibility. Concealing it behind a common column name is a failure of isolation.

### 1.2. Compare equal promises

| Code | Hold fixed | Observe separately | Failure that outweighs a saving |
|---|---|---|---|
| K1 | Number, period, grain, unit, status, population, permitted use | Raw evidence, conversions, parents and restrictions | Correct arithmetic on incomparable totals |
| K2 | One supplied pair and the requested precision | Required setup, route selection, reads, retained state and writes | A direct call silently loses a mandatory check |
| K3 | Same extension and public result | Files touched, independent decisions, generated outputs and independent tests | One edit accidentally changes ten workbooks |
| K4 | Fixed input and method over different readers | Source occurrence, normalized facts, run identity and receipt | A different revision is accepted under the old evidence |
| K5 | Correction, mapping change or presentation change in isolation | Invalidated decisions, reusable inputs and currently visible output | A cached comparison survives a changed mapping |
| K6 | Interrupted publication or loss of the original session | Committed state, unresolved effects and safe next action | Repeating a completed write because a local receipt is missing |

These criteria have no combined score. A shorter implementation that cannot meet K1 is eligible only for a narrower job. A slower independent check can be justified if it detects an error that the main path and its own readback agree on.

### 1.3. What would change the recommendation

Retain a rule in a single caller while only that caller needs it, provided its authority and inputs are explicit. Move it when two entrances can answer the same question differently or a second consumer needs an independently testable decision. Consider a separate internal application layer if several unrelated workflows still need duplicate selection or settlement logic after extraction. Consider a family package when its methods, assets and controls actually change together and can be verified apart. A public API surviving a move earns no credit by itself.

## 2. Where the current decisions live

### 2.1. Three graphs describe different obligations

Paths below are relative to `src/stratbox` unless they start with `tests/` or `scripts/`. The counts apply to the stated commit. The difference from `ba7a6cb` is confined to a research document. All measurements reported below were obtained for this study unless explicitly marked historical.

| Code | Graph and measurement | What it establishes | What remains to prove |
|---|---|---|---|
| I1 | The architecture inspection reported 1,887 modules, 12,425 imports, 13 import cycles covering 113 modules, 16 cycles in the linked view, 515 semantic links and 15 unresolved loads | Zero violations under the inspected rules. The graph includes local imports. A strongly connected group can exist without a forbidden boundary crossing | That an actual import sequence succeeds in the selected process, and that later method discovery supplies the expected result |
| I2 | Standard catalogue of 108 commands, 66 operations, 9 scenarios and 3 cascades. Five publisher domains, 412 collected rule entries | Static membership, references, parameter envelopes, statistical and placement projections and declared transitions can be assembled | Actual admission for a particular target, input, edition and use |
| I3 | 1,211 publisher-owned command bindings resolve to 111 distinct method locators. Each callable accepted three positional arguments under signature inspection [E2] | Many entries can use a small set of procedures. The largest locator group contained 66 bindings | Correct settings, physical input, behavior of the handler, typed evidence on the output and admission by the next call |

`scripts/check_internal_imports.py` resolves ordinary and relative imports, rejects retired paths, checks the independence of shared values and selected action definitions, restricts forecasting, core and domain dependencies, and imports six metadata entry points. It also invokes the functional checks in `scripts/qualification_wave_ii.py`. Those checks include further core boundaries, ownership, worker pools and cycle rules. They require the expected top-level owners. A seventh package would change the architecture contract.

`tests/architecture_target/test_final_owners.py` checks required source identities, retired owners and low-dependency imports. `test_local_boundaries.py` exercises local imports and loader edges. `test_local_contracts.py` checks the eight analytical task targets. `tests/actions_target/test_catalog_census.py` checks independent ID sets, port shapes, references, transition declarations, optional operations, domain bindings and neutral competence with subsets of publishers. An overlay for analytical retention has its own three operations. It is outside the standard 186. None of these counts is a count of working end-to-end products.

### 2.2. How much selection is visible in the catalogue

| Code | Domain | Series | Common publication entries | Calculations | Products | Command bindings | Distinct locators within owner | Series with a statistical service |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| CAT1 | CBR | 65 | 1 | 12 | 7 | 915 | 56 | 53 |
| CAT2 | FNS | 2 | 0 | 3 | 2 | 25 | 19 | 2 |
| CAT3 | Minfin | 13 | 0 | 5 | 2 | 109 | 16 | 13 |
| CAT4 | Frank RG | 14 | 1 | 0 | 0 | 115 | 8 | 14 |
| CAT5 | Rosstat | 4 | 5 | 1 | 1 | 47 | 14 | 2 |
| CAT6 | All five | 98 | 7 | 21 | 12 | 1,211 | 111 globally | 84 |

Count direct `commands` items on each record in `series`, `common.get("publications", {})`, `calculations` and `products`. This measure excludes publications embedded only in series. A zero in this column can coexist with published materials. Neutral records sit outside these five groups. The office density calculation and its table require both CBR and Rosstat in the selected catalogue. The regional product remains registered separately.

`actions/catalog/domains.py` imports the selected `DOMAIN` objects from a fixed manifest. `domains/lifecycle.py` authors rule references and checks that declarations, scopes and producer locators agree. `CatalogSnapshot` in `actions/catalog/assembly.py` validates the records and derives contracts, routes, statistics and transitions. `resolve_specialization` prefers the series method and then looks at its publication. `bind_command` selects the method, merges schemas, resolves the target, binds ports, checks applicability and carries the rule definitions into execution. A command may require a specialization or retain a default handler.

A second form of dispatch appears when a user asks for an outcome. `actions/preparation/selection.service` imports a module named in the series record. For the 84 declarations these were seven modules covering 40 workbook series, 13 other CBR series, 14 delivered reports, 10 fiscal tables, 3 fiscal documents, 2 register series and 2 population series. Different branches ask for different methods such as `plan_table`, `profiles`, `plan_fields` or `covers`. Counting the 14 series without this field as defects would assume all series promise this entrance.

### 2.3. From caller to state change

| Code | Decision | Current authority and first consumer | State or effect |
|---|---|---|---|
| O1 | Which action and target? | `sdk/client.StrategyBox` creates an intent and prepares it against a selected snapshot. `actions/preparation/compilation` expands and binds reachable work | Session owns the selected plan and its lifetime. Discovery alone runs no publisher method |
| O2 | Which edition may satisfy a named goal? | `selection.close` asks the service for demand. `sdk/space/planning/named._observe`, `_joint_edition`, `_local` and `bind` use policy, inventory, times, asset and edition constraints. The prepared graph consumes the chosen entrance | Inventory, delivery order and pins are space state. A live read can produce a new occurrence |
| O3 | Which source, date and value? | Publisher identification, extraction, interpretation and validation own native observations. FNS calendar and property methods map dates. CBR methods verify sheet evidence. The receiving port may still refuse the result | Native rows, coverage, control rows and property receipts have distinct lifetimes |
| O4 | Can a command result be used? | Preparation checks supplied inputs. `core/execution/runner/invocation` validates effective parameters. Bound methods run with restricted context. `core/execution/acceptance` checks outputs, uses, qualifications and obligations | A returned Python object, an accepted output and a retained object are three different events |
| O5 | Which facts may be related? | `actions/catalog/neutral` registers density. `sdk/space/comparison` selects and projects its operands. `shared/data/datasets/comparison` checks definitions and mappings. The calculation consumes the prepared pair | Direct evidence, reference edition, optional integration pin, derived table and parent facts |
| O6 | Which history enters a forecast? | `forecasting/facts.load_facts` checks exact reference, dates, selection and units. `forecasting/evaluate` evaluates rules. The provider of accepted facts controls the offered vintage | Accepted fact references and forecast edits or sealed revisions can advance independently |
| O7 | Which rows and books belong? | `actions/products/economic_marts` interprets the selected records, regional evidence, national coverage, layout and output set. `sdk/economic_marts` pins, invokes and installs | In-memory books and audits precede a separate installation. The installation helper expects four workbook files |
| O8 | Who may replace a release? | A caller supplies an intent. Product qualification and the selected provider enforce policy. `core/storage/evidence/products.ProductJournal` checks the expected token at commit | A current slot, prior editions, delivery attempts and notifications can have different outcomes |

### 2.4. The SDK has three different jobs today

**Direct method.** `StrategyBox.invoke` submits a specific action. `prepare` builds a plan from an intent. `ExecutionService.submit` hands work to execution. The runner resolves a `MethodRef` and supplies inputs, settings and context. Calling `method.resolve()(...)` in a unit test can demonstrate the science while skipping public input and output checks.

**Named result.** `DataSpace.prepare(Request(...))` closes the stated goal and its allowed reads. Binding observes current candidates. For eligible joint reads `_joint_edition` first finds the last suitable candidate per position, then uses delivery order across positions. It selects a source before checking whether the requested sheet survived a correction. `bind` checks sibling editions and fresh acquisition. `sdk/space/execution/named.Execution._admit` either obtains a value from a step or calls `box.prepare` and starts prepared work. A goal with an explicit `action` and a goal with only `result` follow different branches even inside one request.

**Client task.** `sdk/analytical/catalog.TaskSpec` carries defaults, dependencies and the recipe. `sdk/space/execution/dispatch` distinguishes named goals, prepared operations, source work and analytical tasks. `run_analytical` can route a period-based regional profile directly to `sdk/analytical/regional/run`. The general task route also handles reuse, staging, workspace execution, publication and receipts. Resolving a task's `run` function proves only one dispatch step.

These paths justify a common decision over comparable inputs. They also justify different lifetimes. An in-memory calculation should finish without opening a managed space. A request to resume a committed product in another process must have a durable authority to consult.


## 3. Three producer–consumer disagreements

### 3.1. A verified worksheet becomes ineligible for alignment

The combined worksheet test in `tests/integration/standard_routes/test_cbr_worksheet_goals.py` exercises a workbook with reordered, hidden and unknown tabs. It obtains native debt of 1,250.5 and overdue debt of 125.05. Its cold path gets as far as reading retained records after transfer without the original. The direct alignment method can map 1 July to 30 June and convert the amount to 1.2505. The managed pair of goals expects both a share and aligned debt. It stops at a partial outcome.

To isolate preparation, use the test module as `w`, open a fresh offline space, and obtain `(d, u), _ = w._run(space, w.workbook())`. Compare `domains/cbr/methods/records/workbooks.verify(q)` with `box.prepare("operation.observations.align", target=w.CORP, inputs={"dataset": q})`. Change only the indicated field using `dataclasses.replace`. A prepared call below makes no claim about execution.

| Code | Table supplied | Workbook verifier | Count of `source_uses` | Preparation |
|---|---|---|---:|---|
| B1 | Unchanged `d` | Pass | 0 | `source.qualified_use_required` |
| B2 | `origin=d.edition` | `cbr.sheet.identity_mismatch` | 1 | Pass |
| B3 | `origin="sha256:" + "1"*64` | `cbr.sheet.identity_mismatch` | 0 | Same refusal as B1 |
| B4 | `w.share(u)` | Pass | 0 | Same refusal as B1 |

`native_tables` writes a prefixed origin. The verifier checks the prefix, edition and source identity in semantics. `shared/data/datasets/statistical.StatisticalTable.source_uses` expects a bare lowercase digest of 64 hexadecimal characters to construct a use. It also excludes derived tables. In a separate request confined to records, the share goal returned 0.1, exactly 125.05 divided by 1,250.5, while alignment failed with B1. Unrelated arithmetic had already succeeded.

A trial in a disposable copy recognized the prefixed form only when it matched the edition and the source digest in semantics. It preserved the original origin and the derived exclusion. B1 then passed both gates and the combined request succeeded. **B2 still passed preparation.** Simply accepting two spellings leaves an invalid native claim admissible at this point. Removing a prefix everywhere would also make the original producer and its verifier disagree.

**Proposal.** Have the publisher's verification step issue a typed occurrence with material, edition and sheet role. Pass that occurrence as evidence to alignment. For a derived result require a derivation with its parent uses and method. The consumer declares which kinds it accepts. Test the B1–B4 matrix again including a valid digest from the wrong sheet. Reconstructing authority from a syntactically valid string is insufficient.

### 3.2. The same matrix gains permission when returned by the caller

Fourteen positive synthetic reports in `tests/domains_target/frank_rg/test_captioned_matrices.py` stopped at the public result check. The managed weekly case subsequently lacked its expected dataset. The useful diagnostic occurs earlier than `acceptance.coherent_outputs_missing`.

Take `target, filename = SUPPLIER_NAMES[0]`, build `raw = report(target)` once, and use `Material(raw, source_id=target, metadata={"issue_id": recognize(filename)[1].text, "filename": filename, "format": "xlsx"})`. This gives `frg.express.issuance` for 1 May 2026. Invoke `operation.series.extract_workbook` with that target and material. Wrap `domains.frank_rg.statistics.resolve` to save its last return value `g` while delegating unchanged. Wrap `actions.model.contracts.SourceRequirement.validate` to record the refused value and re-raise. Repeat using `parameters={"table_rules": g}` and the following variants.

| Code | Rule source or mutation | Observed qualification or first error | Independent check |
|---|---|---|---|
| M1 | Automatic, one 6 by 4 sheet and five anchors | `self_describing_matrix` refused by `identified` with `source.qualified_use_required` | The captured value already contains 25.125 million RUB for April and a separate dash |
| M2 | Exactly the rules computed in M1, explicitly supplied | `caller_supplied_exact_material_rules` accepted | All rows equal M1. The caller added no independent evidence |
| M3 | Same rules with `reviewed_originals=(ByteIdentity.of(raw),)` and a synthetic review string | `reviewed_layout` accepted | Same rows again. A fixture string establishes no human review |
| M4 | In M2 set every cell's scale to `Decimal(1000)` | Accepted | 25,125 RUB instead of the labelled 25,125,000 RUB |
| M5 | Replace the first anchor value with `"Bad"` | `frg.table_anchor_mismatch` | Correctly blocks a conflicting caption |

`domains/frank_rg/methods/tables/extraction._check_geometry` checks material and layout evidence. `methods/interpretation/cells.interpret` distinguishes discovered rules from those passed in the call. `SourceRequirement._matches` excludes the first qualification for this use. The problem is a choice about permission in the presence of evidence. A new parser would still face that choice.

There are two defensible policies. A product requiring reviewed tables can refuse M1 and M2 while allowing explicitly labelled inspection. A source contract may allow unambiguous declared layouts for native observations after independent checks of measures, periods, units and exclusions. Adding the missing token to the identified set restored the positive paths in the combined trial described below. M4 shows why that change alone offers too little protection. Preserve three separate facts about the bytes, the basis for their interpretation and the approved use. A caller round trip must never count as a second review.

### 3.3. Target binding can prevent the review decision

The transcription fixture in `tests/integration/space/test_anchored_readables.py` distinguishes a pending rendition with confidence 9,400 below a threshold of 9,500 from an accepted rendition. To isolate the next call, create `Material(b"abc", source_id=TARGET, metadata={"asset_id":"a", "issue_id":"2026-04-01"})`. Use the fixture's `request(src, PROFILE)`, `LocalFixture().transcribe(src.data, claim)` and `encode(..., claim)["publication"]`. Supply a review with the publication digest, reviewer `fixture` and decision `accepted`. Trace the keys entering `core/execution/runner/invocation.prepare_parameters` without changing the result.

| Code | Target of `command.readables.open` | Resolved keys | Baseline | With `source_id` admitted by the parameter contract |
|---|---|---|---|---|
| T1 | Omitted | Empty | Success | Success |
| T2 | Matching reporting form F101 | `source_id` | `parameter.unknown` | Success |
| T3 | Different form F102 | `source_id` | `parameter.unknown` | `source.context_conflict` |

`actions/preparation/binding.bind_command` binds the target. `actions/commands/readables/open.py` declares only `use`. Among 108 commands this was the sole case satisfying `source_binding.bind_target and parameters and "source_id" not in parameters`. This predicate identifies a potential conflict that the targeted calls confirm. Empty contracts, specializations and conditional parameters need separate checks. The unreviewed route can fail before the intended retention restriction is tested.

The smallest repair would declare and constrain the injected field, preserving the conflict check in `core/commands/publications.open_rendition`. A better general design gives the handler a typed bound source, separating it from discretionary user parameters. Keep unknown-parameter rejection. Exercise matching, absent and conflicting targets with pending, accepted and wrong-digest reviews. The latter matrix exceeds the three invocations above.

### 3.4. What the interventions establish

Run the sheet, three matrix/domain modules and transcription tests together. On the baseline they produced 60 passes, 18 failures and one skip. With the three local changes together they produced 78 passes and one skip. This controls for the same selected tests and environment. It gives no independent attribution of every recovered test to one edit. The record of first refusals and the negative controls above are stronger design evidence than the change in pass count. Each trial isolates a disagreement. The proposed checks above are prerequisites for any implementation decision.


## 4. Quarterly investment from two releases

### 4.1. Fix the statistical contract before choosing a package

G is fictional. Two releases describe investment by the same firms from 1 January. The first ends 31 March 2026 at 100 thousand RUB and the second ends 30 June at 260 thousand RUB. The desired flow spans 1 April through 30 June. Independent arithmetic gives `260 × 1,000 − 100 × 1,000 = 160,000` RUB, or 0.16 million RUB. The arithmetic assumes that the later cumulative amount contains the earlier one on exactly the same basis. A change to the set of firms can introduce a revision to the first quarter inside the second total. The difference then mixes that revision with second-quarter investment.

Preserve both source amounts including their original scales, footnotes, reporting intervals, editions and availability. Interpret the note into an identified population, with an explicit unknown or conflict if needed. Bind definition, method, territory, dimensions, population, currency, accumulation start and permitted revisions before conversion. Normalize a working copy to a common exact unit. Check adjacent quarter boundaries, statuses and parent references. Compute and check the inverse sum. Round only for display. If a replacement release supplies a comparable revised first quarter, select that pair explicitly and explain the change of basis.

The publisher owns the interpretation of a note and the native multiplier. Shared arithmetic can implement multiplication and differencing. The investment method owns admissible pairs. A report owns its display multiplier, precision and caption. The distinction between dimensions, measures and attributes [E6] is useful here. A note stored as an attribute may determine whether two measurements belong to a comparable group.

### 4.2. Test three entrances into one operation

Use the rows in Section 13.2. The generic call supplies `observations` and omits the target. In separate copies, target a new `SeriesSpec` or a new `CalculationSpec`. Both bind `command.calculate.flow` to the same guard followed by `shared/data/datasets/calculations.calculate_flow` under the scientific profile. Compare the last output row and diagnostics, including its assessment. Each row below changes just the stated input relative to the control.

| Code | Input and independent expectation | Generic on supplied rows | Series target | Calculation target |
|---|---|---|---|---|
| G1 | 100 and 260, comparable. Expect 160 thousand | 160, complete | 160 | 160 |
| G2 | Change only the second note to `firms-B`. Withhold the difference | 160, complete | `calculation.semantic_mismatch` | Same refusal |
| G3 | Equivalent 0.26 at scale 1,000,000 in the second row. Expect 160 thousand | `calculation.preceding_ytd_required` | 160.00 | 160.00 |
| G4 | Second interval ends 29 June. No full Q2 | 160, complete with period through 30 June | Semantic mismatch | Semantic mismatch |
| G5 | Change the definition identity. Withhold the difference | Semantic mismatch | Semantic mismatch | Unmeasured |
| G6 | Clear the second row's `reference_identity` while keeping its evidence pointer. Withhold a qualified answer | 160, assessment unknown | `calculation.applicability_unproven` | Unmeasured |
| G7 | Corrected second amount of 290 with new reference. Expect 190 thousand | Unmeasured | 190 | 190 |

Three distinct causes matter. The generic grouping includes scale in `OBSERVATION_GRAIN` and has no rule translating the free note into perimeter. Its quarterly path uses the month to construct the calendar interval. A missing reference under the ordinary path can leave a provisional value. This is a useful arithmetic primitive for rows whose meaning and boundaries have already been established. A caller selecting it cannot infer a publisher-specific guarantee from `complete`. The scientific setting alone also cannot read a population change that has never been expressed in comparable fields.

The test guard deliberately recognizes only two exact periods, two scales and one literal population. It assumes typed rows and a trustworthy assignment of source. It does not interpret real commentary, check all revision combinations, prove custody or handle arbitrary decimal precision. A real implementation needs an explicit rule for ambiguous notes, incomparable editions and precision. Preserve the native rows on refusal. The failed operation by itself did not implement a two-row explanatory response.

### 4.3. Which registration buys which right?

| Code | Promise tested in an isolated copy | Runtime files edited | Measured reach |
|---|---|---:|---|
| R1 | Plain operation on supplied observations | 0 | Existing 412 rules. Usable for G1 under narrower assumptions |
| R2 | Named calculation on a supplied pair | 2 | One calculation module and its manifest entry, 413 rules. Route identity stayed at `d92a351f5660a2` |
| R3 | Named source series under an existing publication | 3 | One series module, manifest and consumer placement on the publication's primary asset. 413 rules. Route identity changed to `7db780b47ff5c6` |
| R4 | Ask for records by issue from that new series | R3 unchanged | `goals.unregistered_statistical_service` during preparation |

In R3 the two-file attempt failed during assembly with missing source placements. Adding the synthetic consumer to `domains/rosstat/routes._family` for the existing `KEP2_PUBLICATION` primary asset was sufficient for assembly. This attachment is a controlled exercise of the registration constraint. It asserts nothing about the actual contents of that publication. No new action, SDK branch, shared type, execution service, client or product was required for R2 or the tested portion of R3. Neither experiment downloaded a workbook.

For the supplied pair, the first public consumer was `box.invoke("operation.calculate.flow", target=ID, inputs={"observations": src})`. In an offline space, `space.run(Request((Goal("q2", action="operation.calculate.flow", target=ID, inputs={"observations": src}),)))` repeated G1, G2 and G3 for R3 with the same three decisions. Replacing the explicit action with `Goal("g", result="records", target=ID, issue="2026-06", read_from=("records",))` reached R4. Naming a target and offering discovery of historical records are separate commitments.

**Recommendation.** For a supplied calculation choose R2. For a continuing source choose R3 plus the missing obligations. Register real membership in a publication, recognition and extraction, the service's supported demand and coverage, issue and edition selection, and a cold read by the same record identity. If the underlying method is also useful to supplied rows, both routes should invoke one decision function. Expose one method identity and distinguish the permissions of each route. Do not fork the guard across two declarations as in the comparison copies.

### 4.4. Another publisher can share a procedure

Construct an in-memory `DomainCatalog` containing only `alpha` and `beta`. For each, use `author_source` on a dated `PublicationSpec` with `formats={"xlsx"}`, `delivery_mode="delivered_inventory"` and `artifact_category="workbook"`. Attach one series to it and assemble a `DomainSpec` with the publication in `common["publications"]`. Reuse a single method locator. Its settings name the expected source and population. It checks both the perimeter and footnote against that population on each row before scientific differencing.

The selected catalogue had 186 actions and two rules. With the same two amounts, Alpha accepted A and refused B. Beta accepted B and refused A. Each accepted result was 160. Standard discovery knew neither synthetic target. Neither had material placement or a statistical service. These are two matching format declarations and four calls on supplied rows. The experiment establishes no ability to read an additional publisher's files.

A reusable reader may expose captions, coordinates, units and exclusions. Each publisher still needs its own authority for issue recognition, revisions, availability, fiscal boundary and population. A discriminating next fixture would give Beta an April accumulation start. A June cumulative value alone would then be its first fiscal quarter. Subtracting Alpha's March total would be invalid even if the captions matched. Share the parser only when each publisher's positive and foreign fixtures remain distinguishable. Use an explicit separate method when note interpretation or timing diverges.

## 5. How a calculation reaches its next reader

### 5.1. A valid interval and the date when it became known

The series call returned `period=("2026-04-01","2026-06-30")`, basis `period_flow`, status `derived`, scale 1,000 and cumulative parent references `a` and `b`. A forecast needs both a target period and a defensible observation vintage.

Use `StateEvidenceStore.memory()` with the acceptance pattern of `tests/forecasting/test_patch_and_revisions.py`. In independent stores, add `available_on="2026-07-12"` to each row. Keep the two interval tuples in one run. In the other, change only `period` to the labels `2026-Q1` and `2026-Q2`. Prepare and commit each value under its own identity using a synthetic accepted record with `producer_authority="none"`. Construct an exact `AcceptedUseRef`. Call `forecasting.facts.load_facts` with `FactSelection("g", ForecastPeriod(date(2026,4,1),"Q"), "RUB", {"metric":"investment"})`. If the stated availability is binding, only the later cutoff should obtain the number.

| Code | Period carried by the accepted fixture | 30 June cutoff | 30 July cutoff |
|---|---|---|---|
| V1 | Original interval tuple | `forecast.facts_invalid` | `forecast.facts_invalid` |
| V2 | Quarter label | 160,000 RUB | 160,000 RUB |

`forecasting/facts._calendar_match` recognizes supported labels and separate endpoint fields under its own conditions. A pair stored in `period` did not match here. The label exposed a second issue. A row attribute alone failed to enforce the proposed availability rule on this accepted-value path. This experiment supplies a value directly to the evidence store. It bypasses earlier selection of eligible editions and cannot establish that every managed historical request leaks later facts.

A common interval projection should check both endpoints and the time basis before producing a forecast label. A separate vintage decision should compare trustworthy availability with the cutoff for **each** contributing occurrence. The forecast should require the decision or repeat it against retained evidence. Under a historical policy, unknown availability needs an explicit refusal or an explicitly weaker mode. An exact replay can intentionally use an older pin. A revised estimate can use later information under a different label. A matching amount cannot decide which of these was performed.

### 5.2. Identical declarations can run different rules

In a fresh copy of the registered series change the note test from equality with A to membership in A or B. Keep the locator, settings, declarations and input fixed. Run both copies in fresh interpreters. This intentionally poor change accepts conflicting evidence.

| Code | Observation | Strict guard | Relaxed guard |
|---|---|---|---|
| H1 | Catalogue and rule identity prefixes | `23de2069c4a618` and `18df4c88ea05` | Same |
| H2 | Route identity prefix | `7db780b47ff5c6` | Same |
| H3 | Implementation identity prefix in the paired run | `d1d8e0bf53b5bb` | `0f959d500c02f4` |
| H4 | G2, changed note only | Refused | 160 |

`domains/lifecycle._rule_identity` and catalogue assembly describe the declared rule. `shared/build.implementation_identity` covers a different question. The execution code's `code_identity` also changed in a separate isolated-process probe. Execution reuse has a code basis. No stale cache hit was demonstrated. A catalogue-only comparison would miss H4, and treating every build difference as a scientific change could discard results after editing unrelated presentation code.

Require evidence of the selected rule, relevant implementation, normalized inputs, reference dependencies and actual use. Start with conservative invalidation where the code dependency set is uncertain. Restrict it only after an unrelated edit and a hidden behavior change have been distinguished experimentally. A source change that affects eligibility still needs an explicit scientific decision even when code comparison can detect a difference.

### 5.3. Retiring a series while keeping an old answer explainable

One process with R3 saved a small record containing source and result identities, the two ends, original amounts and scales, notes, currency, the two result parent references, the rule description, the answer and its scale. A fresh process with the unmodified catalogue had 412 rules and `catalog.target_unknown` for G. An independent reader required the two expected ends, two distinct non-empty references, matching A notes, RUB and the January-start rule. It multiplied each amount by its scale using decimal arithmetic and checked the difference against the saved result in RUB.

The reader explained 160,000. It rejected a substituted 290 with the old result, a B note and a missing second reference, each separately. The original handler was absent. The check deliberately trusts the small saved record. It cannot detect coordinated edits or independently prove that the claimed releases existed. The experiment simulates withdrawal by removing the entire experimental addition, with no attempt to reopen a managed release.

| Code | Promise after retirement | Minimum additional retention proposed | If unavailable |
|---|---|---|---|
| W1 | Explain an old cell | Stable retired ID, interpretation and unit, cell-to-observation link, parents, edition evidence, decision and dated rule, readable without current discovery | Give the surviving value and identify which justification is missing |
| W2 | Recompute an old decision | W1 plus executable method or an independently qualified equivalent, reference editions, old inputs, implementation basis and relevant settings | Limit the claim to explanation |
| W3 | Reproduce old bytes | Original artifact and verified identity, or a separately proven deterministic renderer with all its inputs | Distinguish equivalent facts from identical bytes |
| W4 | Continue new publication | Current approved successor, explicit mapping, comparability decision and permission to replace | Keep old release readable and decline new production |

Disable new selection first. Check dependent goals, profiles, forecast pins and product slots for live references. Reopen a retained answer in a process without the publisher. Only then remove executable registration if the agreed replay obligation permits it. Never reassign the retired ID. Retention horizon and permitted evidence are product decisions.


## 6. Declarations, code and generated projections

### 6.1. A source worksheet changes the evidence

The CBR workbook catalogue contains 40 books with nine role patterns and 162 role positions. Ten books use pattern D6. `domains/cbr/common/indicators` exposes 224 field entries and 320 rule entries counted across its groups. The workbook service declares demand and plans a table. `common/workbooks`, extraction settings and `methods/tables/statistics/matching` must agree on which sheet is being requested.

For book C01, take `book = BOOKS[w.CORP]` and `settings = _settings(book)` from the workbook record methods. The ordered pairs at this commit are as follows.

| Code | Variant | Economic role |
|---|---|---|
| S1 | `total` | `debt.total` |
| S2 | `table_2` | `overdue.total` |
| S3 | `rub` | `debt.rub` |
| S4 | `table_4` | `overdue.rub` |
| S5 | `fx` | `debt.source_fx` |
| S6 | `table_6` | `overdue.source_fx` |

Temporarily replace `workbooks.ROLES` with a copy whose D6 tuple appends `new.rub`. `extraction(book)` offered seven entries. `book.variant_role(settings, settings.variants[0])` failed with `cbr.sheet.declaration_mismatch`. The length guard catches one kind of disagreement. Swap just S1 and S2 instead. Length remains six. The first variant and the matching function for a total sheet with a debt heading now return `overdue.total`.

Next run `w.books.request(w.CORP, tables=("debt.total","overdue.total","debt.rub"), material=w.workbook(), retain=())` in separate offline spaces. The original yielded 1,300 for total debt, no hidden overdue total and 1,250.5 for ruble debt. After the swap, even the ruble goal lost its result. Workbook inspection reported additional conflicts. A wrong role escaped a local function, while the tested complete route stopped before a false number reached the caller. Ten books depend on the pattern. Only one was run with the swap.

An additional sheet for C01 alone should therefore extend its **own** variant-to-role relation. Change D6 for all ten only with evidence for all ten. Require a distinguishing heading, source period, unit, field binding and coverage behavior. Confirm that a hidden or duplicated sheet is handled under the stated policy and that an unrelated valid role remains usable when the common workbook identity is sound. A genuinely ambiguous workbook may require a broader refusal.

### 6.2. Price three representations of the same small decision

Use S1–S6 as an ordered relation, then add `("annex","debt.annex")`. Hold fixed the need for a forward lookup, an inverse and ordered roles. Count maintained locations for the addition, excluding the invariant validator and an independent fixture. These are counts for this comparison, separate from the number of files needed to support a real source.

| Code | Design | Manual locations per addition | Derived changes | Failure and diagnostic |
|---|---|---:|---|---|
| L1 | Three independently written assignments | 3 | None | A stale inverse survives lookup in the forward direction. A cross-check must locate the inconsistent pair |
| L2 | One ordered relation, validated and expanded in memory | 1 | Three in-memory projections | On a duplicate, report book, position, variant and role at declaration time |
| L3 | Same relation and validator, generate literal assignments | 1 | Three emitted fragments changed | Same input diagnostic, plus a regeneration check and a way to trace an emitted entry back to its input |

For L2, iterate the rows in order and reject a repeated key or value before building the two dictionaries and tuple. For L3, serialize each projection as a Python literal assignment and load the three generated assignments in an empty namespace. For both inputs L2 and L3 agreed. With the new forward map and roles but the old inverse, checking that the values equal the ordered roles and every reverse lookup returns the forward key failed. Duplicate controls reported `C01:7:rub:debt.annex` and `C01:7:annex:debt.rub`. The S1/S2 swap still passed the bijection test. An independently labelled workbook is necessary.

The simplest hand-written function remains competitive when there is one consumer or a nonuniform interpretation such as G's note rule. A single hand-written relation with programmatic inverse already has the maintenance properties of L2. A new declaration language would add an interpreter, diagnostics and another representation to review. Use ordinary typed values and small functions. Encode a new general construct only after a second concrete use demonstrates the same invariant.

### 6.3. Generated clients have a different cost

Call `scripts/build_analytical_notebooks.build(output, revision=commit)` twice into empty temporary directories. Compare output names and bytes. Then append a comment line to the in-memory `START` template and repeat. Eight notebook pairs were byte-identical on the first comparison. One shared template edit changed one cell in each of the eight outputs. This tests deterministic generation and propagation in the local environment. No kernel executed these clients.

Independent, portable client files provide a concrete reason to generate. Their tests should compare the intended task, visible options, method or goal, required dependencies and output interpretation for each task. A generator can distribute one startup error eight times just as reliably as it distributes a correction. For a lookup used within one process, L2 avoids this extra release surface.


## 7. Two registers and an office density

### 7.1. A has three dates with different owners

For two registers, 10 November 2026 and 1 December 2026 identify different source issues. Under `domains/fns/common/calendars.aligned` the 10th advances to the following first of the month and the legal register keeps its first of the month. Both comparison boundaries are 1 December. Inverting the calendar gives eligible issue candidates. Only an observed publication can establish existence. `domains/fns/methods/products/requirements.boundary` and the register contributions feed the period product. `actions/products/regional_mart/periods/inputs/real_economy._register` subtracts one day for the product slot. The November column therefore ends on 30 November. That label is unsuitable as an acquisition key.

With `tests/integration/space/fns/test_goal_matrix.py` as `f`, supply `f.publisher(f.Counters())` as the registered HTTP provider. Run `f.request(retain_legal=True)`. Close the space and reopen offline. Run `f.request(warm=True)` with only records allowed. Both requests forbid retained originals and readables. `f.check_result` produced identical panel bytes. The two aligned tables equalled their respective first-run values. The micro selection had 11 rows and the legal selection had 67. Native issues were intact. Both had the expected single aligned boundary. Partial territorial resolution was allowed in this fixture.

To vary one dependency, take the first populated territory identity in each table. Wrap `domains.fns.methods.alignment._territories` so that it maps that identity to missing and keeps all others. Call `evaluate(table)["dataset"]` on the previously aligned table. First retain the original value of `_reference()`. Then substitute a distinct marker of 64 zeros for it. Compare native rows, table identity, new property receipts and the count of true `comparable` entries.

| Code | Mapping intervention | Micro | Legal | What changed |
|---|---|---:|---:|---|
| A1 | Original | 2 | 1 | Eight property receipts per table |
| A2 | Lookup changed, advertised dependency unchanged | 2 | 1 | Same identities and no new receipts |
| A3 | Same lookup change with new dependency marker | 1 | 0 | New identities. Only `territory` and `comparable` receipts changed. Native rows were equal |

A2 demonstrates the consequence of an incomplete dependency declaration. A3 demonstrates selective reconsideration. The marker simulates a changed edition. It is neither a packaged geographic revision nor a measurement of every internal lookup. The comparison and downstream cells using the affected key need a fresh decision. Source extraction and the calendar have no demonstrated reason to change. The November label follows from the code path described above. The panel experiment checked the comparison boundary and replay, separately from that workbook projection.

### 7.2. C requires an owner outside either publisher

Use `test_qualified_regional_density_both_routes_and_immutable_derivations` in `tests/integration/space/test_universe_transitions.py`. The scope has one territory and perimeter on 1 January 2024. Three stationary components are each 10. The fixture population is 501. Independent arithmetic gives `30 × 100,000 / 501 = 5,988.0239520958…`. This artificially small population makes mistakes easy to see.

| Code | Call or perturbation | Observed outcome | Evidence distinction |
|---|---|---|---|
| C1 | `stationary_offices_per_100k(space, scope=scope, offices=offices, population=pop)` | One complete row with the expected value | Source member evidence. Zero integrated parent fact IDs |
| C2 | Integrate the same pair with `density_model`, pass `snapshot=primary` instead | Same value and scope identity | Four integrated parents. Derivation and source snapshot have different roles |
| C3 | `space.build("regional.stationary_offices_per_100k", output="records", ...)` then `open_records` | Same decimal value and office count 30 | The integration test also checks equal direct and re-rendered table bytes |
| C4 | Change only the requested perimeter to `changed` | Both C1 and C2 fail with zero rows | An unmatched coordinate cannot be repaired with a neighbouring perimeter |
| C5 | Supply each computed dataset as both operands to `operation.calculate.ratio` with the same density target | Both failed with `calculation.semantic_mismatch` | A rate cannot stand in for its two source counts |

The integration test also rejects changed values, absent parents and altered scope evidence. It requires a different derivation identity after a formula parameter change. C5 is deliberately ill-typed. It demonstrates a refusal for this calculation. A legitimate downstream transformation of a rate still needs its own signature, units, period and parent policy. To aggregate compatible disjoint regions, sum their qualified office counts and populations separately and divide once. Never count a published total alongside its components. A repeated parent reachable by two paths needs an explicit rule on overlap.

### 7.3. Changing only the denominator is a new method

Trace `sdk.space.comparison.invoke` at `operation.comparison.prepare` during C1 and retain the actual input mappings. Change the metric in a copy of each nested population observation to `population.adults`. Leave other fields fixed to locate selection by name. This is a diagnostic mutation, with no adult counts or claim of an eligible alternative dataset.

Of 87 population entries at this boundary, `sdk/space/comparison._density_rows` kept zero after the change. Calling `shared.data.datasets.comparison.prepare_comparison` on the captured original produced one match. Calling it with the renamed rows before and after the SDK filter produced no match and a gap for `population.total`. Relaxing just the SDK filter would still fail. Relaxing just preparation could leave it with no inputs.

| Code | Current decision location | Proposed authority | Consumer check to keep |
|---|---|---|---|
| C6 | Publisher labels in `shared/data/datasets/comparison._LABELS` | CBR family interprets its own labels and measurement keys | Reject unknown, duplicate or subtotal components |
| C7 | Six required components before 1 April 2022 and three thereafter in `required_office_metrics` | Named stationary-office definition using dated source classifications | Verify method date, classification and complete numerator |
| C8 | `_density_rows`, `density_model`, shared matching and `DENSITY_SIGNATURE` | An explicit cross-source calculation declares source roles, comparison grain, selected population, geography, date, scale and permitted missingness | Resolve mappings on the full cohort first. Then project the requested terms and check exact matches |
| C9 | `actions/catalog/neutral.DENSITY`, ratio command, `verified_density_terms` and `sdk/space/execution/density` | Calculation owns the relation and result identity. Execution owns proof attachment and durable derivation | Independently reconstruct terms and result from retained evidence |

A proposed adult denominator gets a distinct relation and output ID, a precise age threshold, eligible date and residence definition, coverage test and matching output unit. Keep the existing formula and its controls intact. With a synthetic 400 eligible adults the new expectation would be 7,500 per 100,000 adults. Missing, zero or mismatched adults must yield no such rate even when total residents are available. This is a specification for the next positive test. Only the refusal was exercised. The common decimal division, storage of accepted values, publication transition and client transport should remain unchanged.


## 8. A report sheet, a product and a replacement

### 8.1. Hold the observations fixed and add a view

In `tests/integration/standard_routes/test_economic_marts.py` take `_item("2026-08", VALUES)["data"]` containing six national observations. Write it to a temporary CSV. Pin it with `national.TARGET`, issue August 2026, availability 10 September, through November and cutoff 23 December. Run `build_marts(records, scenario="macro")`. The fixture independently specifies investment of 6,634.6 for Q1. This is a reported national observation, separate from G.

In an isolated copy edit only `actions/products/economic_marts/national.render`. Use an ordered list of `(role, name, selected_layout)` for the contents sheet and the three frequency tabs. Append `("quarterly", "Investment", layout[:2])` for one group and its first indicator. Feed each selected layout to `rows` for the writer and its internal verifier. Supply the five names to `inspect_layout`. Reopen using a second Excel library and locate 31 March by the date in row 6.

| Code | Comparison | Observation |
|---|---|---|
| D1 | Input snapshot and coverage | Same snapshot, same 31 layout entries and identical audit after excluding workbook entries. Both products remained incomplete |
| D2 | Original four sheets | Row-value digests unchanged. Their dimensions were 41 by 5, 41 by 88, 41 by 32 and 41 by 11 |
| D3 | Fifth tab | 8 by 32. Rows 7 and 8 matched the corresponding quarterly rows. Row 8 contained 6,634.6. B1 linked back to contents |
| D4 | Visibility | Workbook digest changed. No link from the contents sheet pointed to the new tab. The internal checks still passed |

This is a minimal local change, unsuitable for release. It selects by position. The writer and verifier use the same row plan. The existing independent test fixes the original sheet list and would require a product decision for this change. A product should own a stable tab key, metric selection, order, axis, placement, links and optionality. Projection of the tab set must enter the presentation identity. A reader test should find the expected key, date, number and bidirectional navigation independently. For a different tab over the same facts, preserve source pins and method decisions. Produce and qualify a new artifact.

### 8.2. A zero, a missing value and a derived value

Using the original `national.render` and the same CSV, edit only the second data row. Set `value_status` and `value` as shown. Render through 30 November 2026 and read back Q1 row 8. Check `coverage["quarterly"]["investment.absolute"]` as well as the cell.

| Code | Input | Cell | Satisfied out of 28 required | Latest populated date |
|---|---|---|---:|---|
| D5 | `reported` and `0` | Numeric 0 | 1 | 31 March 2026 |
| D6 | `missing` and empty value | Empty | 0 | Empty |
| D7 | `derived` and `160` | Refused by `_observation` | Not reached | Not reached |

The current admission path checks publisher, issue, grain, period endpoints, unit, allowable scale, evidence, status and applicability. D7 changed only status and value on a row otherwise matching the required national schema. Real G differs also in source, basis, perimeter, unit scale and evidence. Renaming a derived fact to `reported` would falsify its origin. A product owner must decide whether to admit a derived series, keep it alongside the reported one, or use it for an explicit gap. That requires an accepted derivation, a priority rule, calibrated units, an appropriate caption and a refusal on conflicting candidates. Merely adding the fifth view gives none of these.

The four-book integration test separately pins national and two register inputs. It checks a shared snapshot, macro-only equality with the macro result of the cascade, a preserved zero, and nonempty regional evidence. A default installation rejected incomplete output. Explicit partial permission allowed all four files in a new destination. A second installation into that destination was refused. These are local installation guarantees for this path.

### 8.3. Authority for changing the current release

Three decisions need distinct evidence. The product specifies its constituents and acceptable coverage. A caller requests a transition with an expected predecessor. A durable provider determines whether the transition actually committed.

| Code | Current mechanism | Reason to retain the boundary |
|---|---|---|
| P1 | `core/commands/releases.release_prepare` requires an accepted edition occurrence, matching identity and token scope | Possession of bytes alone gives no authority to publish them |
| P2 | `_transition` checks operation and scope, verifies the edition for a new publish or replace, binds an effect and supplies a reconciliation function | A repeated request can distinguish confirmed, rejected and unresolved effects |
| P3 | `core/storage/evidence/products.ProductJournal._commit_product_transition` resolves a previous intent, checks the current slot token under the provider lock, validates the requested change and requalifies the edition | A competing update or loss of eligibility between preparation and commit can invalidate the original decision |
| P4 | The journal checks `allow_partial_replacement` and records a successor token and receipt | Permission for partial inspection or first installation cannot authorize every replacement |
| P5 | Delivery has separate registration, member outcomes and receipts | A corrected release does not itself resend files or erase an earlier confirmed delivery |

Some duplicate checks are deliberate. A stable definition has one author. A volatile precondition has to be tested again at the point where it matters. Reusing an earlier positive verdict at P3 would give the wrong answer after a competing transition.

The regional task test `test_commit_survives_failure_before_analytical_receipt` interrupts the analytical snapshot after a successful publication. It reopens offline, makes a second publication an error, and recovers the same product references by the original input snapshot. The delivery tests separately exercise lost acknowledgement, confirmed prefixes, marker recovery and withdrawal. These paths support a general recovery rule. Resolve the specific transition first, then recover the missing receipt or delivery step. A notification failure after confirmed delivery should leave a notification pending. That final combination is a design requirement here. No live notification service was exercised.

## 9. What survives a change of implementation

### 9.1. Substitute a reader with all other decisions held fixed

Reuse M2, including the same workbook bytes and the same exact-material rules. Use the fixture `DeliveredFiles` and an alternative subclass whose `open_read(path)` records the call and returns `BytesIO(payload)`. Leave listing and metadata on the same local directory. Select `DomainCatalog({"frank_rg": DOMAIN})` and `ForbiddenHTTP` from `tests/domains_target/frank_rg/test_runtime_routes.py`. In fresh clients call `scenario.series.refresh` on the target with `inputs={"location":"."}` and `parameters={"table_rules": g}`. Alternate file and stream twice. Finally serve `report(target, second="Third")` instead of the original stream.

| Code | Comparison | Result |
|---|---|---|
| F1 | File twice and stream twice | One open per run. All four succeeded and matched M2 in rows and qualified source uses |
| F2 | Full dataset equality and identities | Four distinct identities. Field comparison isolated the difference to `lineage`, even when repeating one reader |
| F3 | Same visible file, stream returned changed material | One open followed by `frg.table_rules_material_conflict` |

This supports substitution of byte access behind a narrow contract. It refutes two convenient shortcuts. Testing just the path misses F3. Comparing full output identities as a test of statistical equivalence rejects F2. Compare the projected facts, semantics, obligations, source occurrence and qualifications, then inspect the independent history of each run. A service promising identical bytes in a saved artifact needs an additional byte-level comparison.

Only the open operation changed. Listing consistency, a failed connection, concurrent readers, large streams and nonlocal write guarantees need their own tests. The data source decides which material is admissible. A reader supplies observations about the object actually opened, including any divergence from the earlier listing. A directory label alone cannot settle authenticity, completeness or edition choice.

### 9.2. Deliver code and data to an isolated interpreter

Copy `src`, `pyproject.toml`, `MANIFEST.in` and `README.md` to a temporary build directory. Add a harmless empty `src/stratbox_example/__init__.py` beside the package to test discovery scope. In that copy stage the existing package definition with the following command.

```sh
python -B -c "from setuptools import setup; setup(script_args=['build_py','--build-lib','../staged'])"
```

Compare relative paths and bytes under `stratbox`. From outside both trees start separate `python -I -S -B` processes, insert one absolute package root at the front of `sys.path`, and assert that `stratbox.__file__` resolves beneath that root. Use the source tree, staged tree and a damaged copy of the latter. The isolated flags control ordinary environment and site influences [E3]. A package can expose resources through its import interface [E4]. Which files the build includes is a separate configuration question [E5].

| Code | Probe | Source | Staged | Staged without `geography/_resources/transitions.csv` |
|---|---|---|---|---|
| F4 | Package files | 1,969 | 1,912. All shared files byte-equal. Only 57 Markdown files omitted. Sibling package absent | One additional resource omitted manually |
| F5 | `standard_action_catalog` and `load_domains` | 186 actions, 5 domains | Same | Still 186 and 5 |
| F6 | `shared.reference.assets.load_reference` followed by `read(asset.role)` for every asset | Banks 4, geography 4, activity classification 3 | Same identities and 144,959, 149,766 and 267,352 bytes respectively | Geography failed with `reference.asset_missing` |
| F7 | `shared.build.implementation_identity()` | Digest prefix `b392c87b4c3b` | Same | `build.reference_integrity_mismatch` |
| F8 | Full catalogue and generic G1 in an isolated client | 412 rules, 160 complete | Same | Unmeasured |

The staged package comprised 1,887 Python files, 18 CSV, five JSON, one workbook and `py.typed`. No numerical or spreadsheet dependency was required by the metadata and reference probe. The build used `setuptools` 84.2.1. This tests that staging procedure, resource reading and one lightweight operation in a fresh local interpreter. It cannot certify every distribution format, spreadsheet engine or installed host.

### 9.3. Bind a run to what actually executed

A session can retain older modules after a new directory has been delivered. An acquired revision, a loaded implementation, a usable provider, an admitted operation and a committed result are five separate claims. Record the loaded origin and implementation identity for the run, verify the resources relevant to the selected method, and exercise a minimal real call in a clean process for the promised task. A later directory update should cause a new binding for new work. It must leave the prior run's basis readable.

Keep one binding for each logical resource and role. A selected input area, an expendable scratch location and an authoritative release store can have different lifetimes and permissions. If two configuration sources disagree on the destination of a write, resolve or refuse the conflict before acting. An offline reader of retained observations should need only those observations and the references required by its request. Requiring every acquisition capability at startup would turn an irrelevant outage into a refusal of valid work. These are proposed host obligations. F1–F8 establish only the local parts.


## 10. Where to put new code

### 10.1. A proposed dependency map within the current roots

Keep `actions`, `core`, `domains`, `shared`, `forecasting` and `sdk` as import boundaries for the first changes. Separate the direction of a call from the direction of a source import. A runner can invoke the method supplied by a prepared binding while remaining ignorant of publishers. The following table specifies proposed dependencies and authority over state.

| Code | Owner | May consume | Returns or controls | Decision to keep outside |
|---|---|---|---|---|
| J1 | `shared` | Standard values and independent algorithms | Immutable quantities, intervals, coordinates, evidence types, conversion and arithmetic with explicit premises | Publisher captions, chosen membership and current slots |
| J2 | `domains/<publisher>` | Shared values, action model, permitted narrow execution contracts | Publication and series declarations, native methods, calendar, qualifications and evidence for mapping | Client defaults, effects on another party and selection of a report |
| J3 | `actions/catalog` and `actions/preparation` | Declarations, candidate descriptions, demand and policy | Selected snapshot, applicability, placements, selected inputs, reasons and prepared steps | Opening a host directory or advancing a publication token |
| J4 | A named calculation assembled by `actions/catalog/neutral` | Compatible, typed source projections and explicit method settings | Economic relation, eligibility, comparable operands, expected unit, parent and gap requirements | Publisher-specific decoding and report formatting |
| J5 | `actions/products/<product>` | Admitted facts, decisions, independent coverage, chosen product profile | Membership, priorities, presentation and release requirements | Deciding which current slot is writable on a host |
| J6 | `core` and bound providers | Prepared bindings, shared values, narrow capability contracts | Execution, acceptance, resource lifetime, evidence, reservation and durable transition | Authoring population or edition preference |
| J7 | `forecasting` | Exact accepted facts, admissible vintage and period projection | Scenario assumptions, revisions and evaluation | Finding the freshest file or selecting a publisher |
| J8 | `sdk` and client adapters | Supported requests, provider observations and results from J3–J7 | Resource binding, progress, cancellation, rendering an explanation and locating prior work | Independent definitions of period, measure, density or replacement rights |

J4 is a logical owner. Implement an initial neutral definition alongside the existing neutral registration, with a separately callable evaluator and no direct import from technical core into publisher code. Make its input roles and date-dependent policy available as ordinary data. A generic matcher may consume these data from a binding. A method-specific evaluator can be resolved through the same selected method mechanism. Avoid growing the list of publisher constants in `shared`. A type is a candidate for that package only if its meaning survives replacement of the publisher, product and host.

### 10.2. What to extract from the SDK

The three entry forms are a named method on supplied evidence, a requested result within permitted reads, and a prescribed task. Use the same rule whenever two forms ask the same question. Do not force them all through inventory discovery. For a method, the supplied occurrence fixes the candidate. A goal may allow a choice. A prescribed procedure can impose an exact order, approvals or a retention requirement beyond either of the first two.

| Code | Candidate decision | Keep with the resource or client | Extract as a reusable decision |
|---|---|---|---|
| SDK1 | `sdk/space/planning/named` | Observe inventory and pin actual bytes | Rank eligible occurrences for a demand and cutoff. Reject a missing role in a selected correction or choose an explicitly permitted alternative |
| SDK2 | `sdk/space/comparison` | Open records or a pinned integration, page results and supply evidence | Interpret source labels, choose operands, match the population and explain exclusions |
| SDK3 | `sdk/analytical` and space dispatch | Translate task options, manage a session, progress and cancellation | Author required roles, mandatory steps, permissible reuse, release conditions and recovery decision once |
| SDK4 | `sdk/economic_marts` and client downloads | Bind a local destination, write or offer the selected members and report receipts | Derive the exact file set, qualification and partial policy from the product, with recheck at commit |

For SDK1, use a small pure interface first. A candidate carries publisher, release and issue, exact occurrence, availability or unknown, inventory order, roles and coverage. A demand names the method or desired role, allowed reads, pins, time boundary and policy. Return selected occurrences or a refusal, with exclusions and reasons. The caller that enumerated the inventory remains responsible for ensuring the occurrence has not changed when opened. If the read disagrees, repeat selection under the same policy or refuse. Do not quietly switch from a retained source to a network acquisition.

A useful discriminating test supplies two corrections, one arriving late and one lacking a requested sheet. Fix the cutoff, tie-break and fallback policy. Compare the chosen occurrence and missing-role decision under a method with an explicit pin, an offline goal and a prescribed task with the same pin. Then remove the pin for the goal alone. A different outcome is legitimate if the caller authorized a different question. A helper that just forwards all three paths to a session provides little benefit.

### 10.3. Four layouts, with a reason for every element

These are proposed relative module groupings, using the existing roots. Each row describes a responsibility. Adjacent small elements may live in the same file. A folder becomes worthwhile when its contents have separate authors, evidence or change triggers. Every public capability requires an independent test and a description of its scope and limits.

| Code | Simple source under `domains/<publisher>` | Purpose | When needed |
|---|---|---|---|
| LAY1 | `series/<name>.py` | Identify source, publication, grain, key, required roles, units, statuses and links to methods | Every advertised source. Embed its single publication if there is only one consumer |
| LAY2 | `series/_manifest.py` and domain assembly | Admit the exact record to discovery | Every registered source. Add the publisher to default discovery only if it belongs there |
| LAY3 | `methods/<name>.py` | Identify evidence, decode, validate and emit native rows with coverage | When a file or response must be read. Bind a common reader directly if it already enforces the contract |
| LAY4 | `routes.py` | Associate the offered material with the right publication, asset and consumer | When required by source placement. Reuse an existing family placement for one more declared consumer |
| LAY5 | `common/service.py` | Map an outcome request to supported demand and coverage | Only when discovery by outcome is promised |
| LAY6 | `calculations/<name>.py` | Attach a named scientific calculation to supplied observations | Can stand alone with its manifest for R2 when no source acquisition is offered |

| Code | Complex family under `domains/<publisher>` | Purpose | When needed |
|---|---|---|---|
| LAY7 | `common/publications.py` and `routes.py` | Shared issue rules, revision identity, primary and supporting assets | Several series, roles or editions use one release |
| LAY8 | `common/workbooks.py` and `common/indicators.py` | Explicit variant-to-role relation and typed schema with distinguishing headings | More than one layout or repeated indicator family |
| LAY9 | `series/<family>.py` and manifest | Bind each grain and selection to its declaration and publisher-owned method | Distinct series admitted from the same material |
| LAY10 | `methods/tables` and `methods/records` | Locate sheet evidence, decode values, retain original scale and distinguish missing states | Physical discovery and semantic interpretation have different failure modes |
| LAY11 | `common/calendars.py` and `methods/alignment.py` | Map issue to boundary, qualify references and derive individual properties | A or G needs a mapping beyond native extraction |
| LAY12 | Service, calculation and product bindings | Offer demand planning, a scientific use or product-specific contribution | Introduce each only for a documented consumer with positive and refusal cases |

| Code | Cross-source calculation | Purpose | When needed |
|---|---|---|---|
| LAY13 | `actions/catalog/neutral.py` or a dedicated calculation module imported there | Register relation, required providers, role signature, date, scope, output and method | Every independently named cross-source definition |
| LAY14 | Publisher projection in each `domains/<publisher>` | Turn native classifications into evidenced component keys | When a source has its own vocabulary or unit |
| LAY15 | Method evaluator plus a generic matcher | Check correspondence, exclusions, component set, denominator, missing cases and precision | Explicit evaluator for C. Share only rules with identical meaning across methods |
| LAY16 | Transition bindings, independent result verifier and retained derivation | Accept records and integration routes, bind parent facts and support replay | For each advertised materialization or use as an input to further work |

| Code | Product under `actions/products/<product>` | Purpose | When needed |
|---|---|---|---|
| LAY17 | `contracts.py` and catalogue | Name promise, roles, metric order, completeness, optionality, priority and permissible substitutions | Every independently selectable product |
| LAY18 | Input projection and coverage | Map eligible source or derived facts to product slots while retaining exclusions and evidence | More than one grain, method or candidate, or any completeness claim |
| LAY19 | Layout and renderer | Own worksheet set, labels, display units, links, styles and deterministic output | A human-readable representation is promised |
| LAY20 | Independent readback and composition controls | Verify cells, links, dates, evidence and exact member set without asking the writer for its expected answer | Every released representation, with heightened checks for multi-book sets |
| LAY21 | Release requirements and delivery declarations | Define replacement, retention and permitted external effects | Only when a candidate can become current or leave its original store |

For G, a developer can stop at LAY6 for supplied rows. Continuing publication needs LAY1–LAY5, shared release or layout elements only where present, and LAY11 for comparability. Run G1–G7 at the first receiving operation and repeat after opening retained observations. Add LAY17–LAY20 only after deciding how to distinguish a derived investment flow in the report. Require LAY21 for a replaceable release. At every stop state which rights remain unavailable.


## 11. Six changes and their actual reach

### 11.1. Planning matrix

Count one **decision** for each independently variable choice listed in the second column. Count one **check** for each distinct question in Section 11.2. A check may require several fixtures. A file can hold several decisions, and many generated files may carry a single decision. Counts are proposed minima for the stated job. They are neither elapsed time nor counts of tests already implemented. The final change deliberately has two steps.

| Code | Independent decisions | Rule and registration | Types, execution and public entrance | Expected stable parts | Description to change |
|---|---|---|---|---|---|
| X1 | 3. Sheet identity, field interpretation, missing-sheet policy | Add a book-specific variant and evidence role, schema and service selection | Existing table, source use and coverage. Extend detection and extraction. Use `books.request` with the new role | Public action, other patterns, unrelated methods and products | Source dictionary with headings, units and exclusions |
| X2 | 3. Inclusion, layout, release obligation | Product profile, metric keys, order, navigation and expected member contract | Reuse accepted facts. Extend render and readback. Select profile or use `build_marts` | Source routes, alignment, arithmetic and inputs | Report contents, applicability and optionality |
| X3 | 5. Membership, note interpretation, calendar, comparability and permitted use | G under existing publisher with manifest, placement, method and service for a records goal | Existing observation, interval and qualification types if sufficient. Bind flow, then offer a named goal for retained values | Generic action, decimal arithmetic, provider, SDK dispatch and unrelated products | Source and calculation specifications, refusal example and any date restrictions |
| X4 | 5. Authority, revision policy, observation calendar, scope and release coverage | New publisher, publication descriptor, source identity, service, routes and selected catalogue membership | Reuse workbook carrier and reader only under proven assumptions. Invoke the existing operation with a distinct target | Existing publisher's meaning, orchestration, renderer and resource access | Recognition, calendar, eligibility and corrections |
| X5 | 4. Denominator definition, eligible comparison, relation unit, parent policy | Separate neutral calculation and signature, permitted sources and transitions, role projection and verifier | Reuse ratio primitive and evidence store. Select new relation by target with exact scope. Add a product only if requested | Existing total-resident method, source transport and client protocol | Formula, valid populations, exclusions and comparability with old series |
| X6a | 2. Request defaults, presentation of results | Client task or adapter over existing public operations | Use existing requests and receipts. Call an existing goal or task and reopen its result | Science, acquisition rights, publication and delivery | Client invocation and explanations of partial, refused and pending states |
| X6b | 4. Authority, destination identity, confirmation standard, recovery rule | Bind a new delivery capability, its operation and effect declaration if existing ones are insufficient | Reuse edition and member IDs. Add typed proof only for a new observable fact. Invoke delivery against a pinned release | Statistical meaning, selected bytes and previous receipts | Destination guarantees, conflicts, proof and safe retry procedure |

### 11.2. Minimum independent checks

| Code | Count | Questions that must have separate answers |
|---|---:|---|
| X1 | 5 | Is the correct sheet recognized after reordering? Is its unit correct? Is an ambiguous sheet refused? Does a missing sibling have only the intended effect? Can a retained native result reach its first consumer? |
| X2 | 5 | Is the requested tab present exactly once? Are dates and values independently correct? Do links work both ways? Are old tabs and input pins stable? Does release verification detect a missing required tab? |
| X3 | 7 | Correct difference? Changed firms? Equivalent scales? Exact interval? Definition and reference basis? Correction and prior answer? Identical admission at supplied and promised retained entrances? |
| X4 | 6 | Right publisher? Foreign twin rejected? Correct issue and revision? Correct observation boundary? Correct coverage and note basis? Equivalent local read and authorized acquisition? |
| X5 | 6 | Correct alternative arithmetic? Wrong denominator refused? Zero or absent denominator refused? Mismatched perimeter refused? Direct and integrated parents traceable? Old method unchanged and no double counting? |
| X6a | 3 | Same request meaning? Same values and restrictions? Reopen without extra effects? |
| X6b | 5 | Authority and scope valid? Exact members confirmed? Conflict preserves completed work? Lost response reconciled? Notification failure isolated? |

The need to justify a substitution depends on what the user receives. A new scheme for showing a confirmed result belongs to X6a. An adapter that sends those bytes elsewhere or implicitly fetches missing data has crossed into a different job. Giving both the same button is harmless only if the underlying decisions remain explicit.

### 11.3. Predictions against two changes in the history

These are retrospective predictions made by applying the proposed ownership rules to known changes. Reproduce the file counts with `git show --stat 0f0ac56` and `git show --stat fd4b9e9`. Inspect the code changes to distinguish new obligations from repeated plumbing.

| Code | Planning assumption | Observed diff | What accounts for the difference |
|---|---|---|---|
| X2h | A new regional profile composing known sheets should need a product contract and sheet catalogue, a test and an explanation. Four files under this organization | `0f0ac56` touched 10 files, 32 insertions and 12 deletions. The four expected files plus six SDK files | The SDK repeated the admissible profile set in access, publication, layout audit, location, receipts and selection |
| X6h | A client using an unchanged workflow might need one generator, one test and one usage article. Three files | `fd4b9e9` touched nine files. One generator, two tests, five documentation files including the README, and an SDK helper | Regional archive discovery expanded from originals to include records. That changed the accepted inputs. The documentation also described a broader workflow |

In X2h, `sdk/space/access.py`, `execution/publication.py`, `layout/audit.py`, `location.py`, `results/receipts.py` and `results/selection.py` under the space package moved to the common `PERIOD_PROFILES` declaration. This particular duplication was already reduced. At the inspected commit `sheets_for` yields 80 sheets at each of three frequencies for `ru-core` and 90 for `ru-core-escrow`. The latter adds ten project finance sheets. The profile test checks the difference explicitly. `ru-macro` yields 92, 90 and 91. A single total tab count would make a poor membership test.

X6h gives the opposite caution. A wider diff can be correct when the newly offered client promises wider input discovery. A client reading an existing answer should leave acquisition alone. If broader discovery is required, make it independently selectable, describe it and test both permissions. Deleting its decision to meet a file budget would be a regression.

### 11.4. Predictions against isolated implementation changes

| Code | Predicted change | Observation and limit |
|---|---|---|
| X1 | Extend one relation and qualify a source role | A one-location pattern edit exposed a second declaration or silently changed a pairing. No new valid source sheet was released |
| X2 | One local renderer can show the view. A complete product also needs its contract, readback and documentation | One runtime file produced D3. D4 showed exactly what the local edit missed |
| X3 | A calculation needs a method and registration. A series should also name its material | Two runtime files worked for the calculation. A series failed at two and assembled at three. The first records goal still required a service |
| X4 | An additional publisher can use existing dispatch with independent declarations | Two in-memory publisher records and one shared procedure worked on supplied inputs. No shipped files or file acquisition tested |
| X5 | A signature change alone will leave incompatible selection and verification | Two separate refusals identified in Section 7.3. A working alternate denominator has no measured implementation cost yet |
| X6 | A shared client edit can fan out, and technical substitution should preserve the measured fact | One template edit propagated to eight outputs. A reader swap preserved the rows. A new write provider was not built |

The strongest paired evidence is X2 and X3. X2 changed output bytes with constant observations. X3 changed admissibility and, for the series, changed placement without requiring any new renderer or SDK dispatch. The first change still lacked product membership and navigation. In the other it was source placement followed by historical demand. Those differences justify separate owners even before any large move of modules.


## 12. Which restructuring is worth the cost

### 12.1. Compare on the same two extensions and one cross-source change

All alternatives must reproduce G1–G7, the independent tab checks and C's refusal of the wrong denominator. Costs below are engineering obligations. Only the small changes in earlier sections were executed. There was no competing full rewrite from which to estimate person-days or throughput.

| Code | Option | G and report tab | C and state | New risk and price of verification | Choose when |
|---|---|---|---|---|---|
| U1 | Keep packages, enforce ownership at receiving calls, extract small decisions in place | Add a domain rule and consumption tests for G. Add one product view and membership tests for the tab | Give C one registered definition and project it to readers and proof checks. Preserve provider-owned state | Remaining SDK shortcuts may diverge. Exercise each advertised entrance and guard the absence of parallel definitions | First choice while two- and three-file scientific changes need no general engine edits |
| U2 | Add a dedicated application layer for selection, planning and settlement | Supplied G can bypass inventory. Reusable selectors serve managed G and profiles. The tab stays product-owned | Orchestrate comparisons and retries over explicit resource interfaces, keeping atomic mutation at the authority | A compulsory second plan or transaction can appear. Recheck direct overhead, cancellation windows, selected bindings, imports, deployment and recovery across every moved entrance | Several independent workflows need the same selection or settlement decision and in-place functions cannot keep a single authority |
| U3 | Group complete families around publications or jobs | Keep notes, calendar, decoder and fixtures close together. A single-source tab can be local to a product family | C, forecast history and multi-book membership still need owners above a single publisher | Families may duplicate calculators, delivery and reference logic. Test cross-family import isolation, subset catalogues, common fixtures and resource delivery | Repeated independent family changes are obstructed by scattered files after shared obligations have been removed |

A decision can be extracted without introducing a global dispatcher. Let `actions/preparation` take complete immutable candidate descriptions and return a binding decision, while the host observes and opens resources. A full U2 transition changes how the six-root rule, locator identity and staged package checks are satisfied. It should earn that cost by removing real duplicate decisions. U3 is attractive for CBR layouts and their controls. Making a CBR package the owner of population coverage in C would make independent replacement of the population source harder.

U1 loses its advantage if adding the next publisher requires editing several SDK selection branches, if independent clients must reimplement recovery, or if authoring a new relation still requires synchronized changes to the common matcher and every reader. Measure that on two dissimilar additions after the initial extractions. Record where a rule is written, how many readers depend on it, which tests find a deliberate disagreement, and the number of reads, conversions and retained values. A smaller import graph alone carries little evidence about those results.

### 12.2. Sequence and stopping conditions

| Code | Work in order | Evidence required to move on | Stop or revise if |
|---|---|---|---|
| U4 | Establish the first receiving checks for B, M and T and preserve negative controls | Native, foreign, derived and pending values meet their declared permission. Wrong scale is caught independently | Positive tests recover by accepting an unverified claim or ignoring a conflict |
| U5 | Specify G's pair, unit, period, note and correction rules and execute them through the current action | G1–G7 agree at every entrance that promises the same use. A failed calculation leaves inspectable native evidence where authorized | The selected service can bypass the guard or an unknown date becomes an invented period |
| U6 | Separate source projection, relation and product membership | A2 is detectable, C retains parent proofs, D4 becomes detectable and the new tab cannot change an observation | A copied policy is still required in two clients or a render change invalidates every input |
| U7 | Extract selection and recovery decisions individually from SDK paths | Equivalent pins yield the same answer and refusal. Direct calls avoid inventory. Interruption recovers the committed result | A helper acquires ambient resources, changes read permissions or repeats a completed effect |
| U8 | Reconsider U2 or U3 using the next measured additions | Show a repeated change removed, preserved evidence, acceptable direct cost and successful clean delivery | Moving files is the only evident benefit |

No intermediate stage requires an old interface to be kept for its own sake. Historical answers have continuing evidentiary needs even when an API is replaced. Keeping the reader for a past decision and preserving the old development interface are independent choices.

### 12.3. Checks that can be automated

| Code | Check and trigger | Deliberate failing control | Limit |
|---|---|---|---|
| Q1 | Inspect static and local imports, resolve permitted dynamic locators in fresh processes and test publisher subsets on any registration change | Retired import, missing method, unavailable provider for a metadata-only load | A resolvable method can implement the wrong rule |
| Q2 | Assemble each advertised target, route, service and consumed command with required and conflicting inputs | Added consumer without placement, missing demand service, injected undeclared parameter | Existence of a route says nothing about a particular edition |
| Q3 | Execute adjacent producer and consumer with admissible, foreign and derived evidence | B2, a wrong sheet under the same material, a wrong review digest and M4 | Independent unit and label expectations must come from outside the writer |
| Q4 | Compare complete facts, restrictions and parent evidence across supplied, retained and integrated routes where promised | Changed note, scale, day, reference, denominator, perimeter and parent | Each form of parent evidence needs a check specific to its encoding |
| Q5 | Perturb one dependency at a time and inspect the decisions reused | Hidden mapping change, H4, and V2 at an early cutoff | A finite suite cannot prove that the declared dependency set is complete |
| Q6 | Generate twice, stage once, import outside the checkout, enumerate resources and exercise a real operation | Stale projection, extra sibling, omitted resource and method import from the wrong root | Local isolation cannot certify a different host |
| Q7 | Read output independently and compare exact membership, navigation and unit-aware cells | Missing required tab, zero changed to blank, invented status, mixed snapshot | Successful reconstruction from the writer's own plan is a weaker control |
| Q8 | Interrupt before commit, after commit and during delivery. Reopen with duplicate effects forbidden | Changed expected token, invalidated qualification, lost receipt and already confirmed member | Each new durable provider must demonstrate its own reconciliation guarantees |
| Q9 | Withdraw the series from discovery and open an old answer in another process | Missing parent, conflicting scope or a corrected input with the old answer | Explanation, recomputation and byte replay need separate assertions |

Choose checks by the promise changed. A formatting edit needs independent workbook verification and a check that input decisions were preserved. A numeric method needs scientific counterexamples and a downstream admission check. A new delivery method needs an interruption and reconciliation exercise even if it changes no statistical code.

### 12.4. Decisions that remain with a product owner

A source specialist must first establish what the evidence means. A product owner then decides whether automatically recognized matrices are eligible for a particular release, whether unknown availability permits exploratory use, whether a derived flow can fill a reported series, and when a partial edition can displace an existing one. The owner also decides the retention horizon, required explanation or replay, and which confirmation constitutes delivery. These decisions require explicit examples of an acceptable and an unacceptable release. A method author cannot settle them by broadening an input type.

For the next cost comparison keep G's scientific decisions fixed and measure the supplied operation, a goal over pinned records and a prescribed product separately. Distinguish unavoidable decoding, unit conversion and parent verification from repeated discovery, repeated projection and avoidable materialization. Likewise separate the cost of checking stable semantics from rechecking a volatile publication token. The result should report equivalent guarantees alongside time and memory.


## 13. Local verification

### 13.1. Baseline and independent reruns

The local runs used Linux, CPython 3.12.16, pytest 9.2.0, openpyxl 3.1.5, XlsxWriter 3.3.5, NumPy 2.3.5 and pandas 2.2.3. Use a disposable checkout of the commit at the beginning of this study and an environment with the relevant test dependencies from `pyproject.toml`. Run from the repository root with `src` first on the import path. The following commands use Bash brace expansion. Keep each group in a new interpreter. The two static scripts returned success.

```bash
export PYTHONPATH="$PWD/src:$PWD"
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 OPENBLAS_NUM_THREADS=1
python scripts/check_internal_imports.py
python scripts/check_release_integrity.py
python -m pytest -q -p no:cacheprovider tests/architecture_target tests/actions_target/test_catalog_census.py
python -m pytest -q -p no:cacheprovider \
  tests/integration/standard_routes/test_cbr_worksheet_goals.py \
  tests/domains_target/frank_rg/{test_captioned_matrices,test_runtime_routes,test_domain}.py \
  tests/integration/space/{test_anchored_readables,fns/test_goal_matrix,test_universe_transitions}.py
python -m pytest -q -p no:cacheprovider tests/forecasting \
  tests/integration/standard_routes/test_economic_marts.py tests/integration/space/test_regional_decisions.py
python -m pytest -q -p no:cacheprovider \
  tests/integration/standard_routes/test_product_{lifecycle,correction,delivery}.py
python -m pytest -q -p no:cacheprovider \
  tests/integration/standard_routes/test_product_{composition,commit_boundaries,conditional}.py
```

| Code | Group on unmodified code and fixtures | Passed | Failed | Setup errors | Skipped |
|---|---|---:|---:|---:|---:|
| N1 | Architecture and catalogue | 122 | 0 | 0 | 0 |
| N2 | Publisher and space paths | 75 | 19 | 0 | 1 |
| N3 | Forecasting, marts and regional decisions | 29 | 0 | 0 | 0 |
| N4 | Lifecycle, correction and delivery | 23 | 0 | 0 | 0 |
| N5 | Composition, commit boundaries and conditional publication | 24 | 0 | 1 | 0 |
| N6 | Total of 294 selected cases | 273 | 19 | 1 | 1 |

N2 contains one worksheet failure, 14 direct matrix failures, one managed matrix failure, two transcription failures and one register request failure. The matrix test requiring a local edition manifest was skipped. Section 3.4 excludes the FNS and universe modules from both sides of its narrower comparison. The N2 register performance test reuses two goals normalized by a broader request inside an external-only request. `actions/preparation/goals.Request` rejects the inherited reads with `goals.read_outside_policy` before the measured comparison. The baseline offers no performance result from this test.

In a separate process, give just those two goals explicit `read_from=("external",)` via `dataclasses.replace` before reusing them. Keep the unmodified third goal and the same outer restrictions. Run `test_separate_and_joined_execution_have_identical_facts_and_less_work` with a temporary path and a callback recording its counters. The separate calls each used one index, one asset and one extraction. The joined call used two of each in total and returned the same compared facts with zero retained and scratch bytes reported by the work summary. This is a count of the instrumented operations on one fixture, with no speed or memory claim. It supports sharing after agreeing on read policy. Preserve the distinction between an inherited default and an expressly selected read permission when composing goals.

N5's `test_science_invalidated_after_effect_preflight_is_refused_by_actual_commit` never reached the commit in the baseline. Its synthetic district and country inherited the regional `name` while overriding `cnt_name`. `domains/fns/methods/interpretation/sme` reports `fns.sme.geography_alias_differs` and the acquired dataset is partial. In an independent invocation wrap the test provider `SourceHTTP.__init__`, decode `self.data`, remove `name` only on rows of `cnt_level` 1 and 2, and re-encode using the fixture's `encoded`. Leave code and assertions intact. The test passed. It reached the commit once, inserted negative qualification after preflight, observed refusal, retained the expected token and found zero transitions. This is positive evidence for rechecking at P3 on the adjusted input. It leaves the setup error in the original suite intact.

For the counts in Section 2 start from `actions.catalog.catalog_snapshot()`. Count `actions.definitions.values()` by kind. Group references on the four mappings specified there by `spec.method.locator`, resolve the module and attribute, and run `inspect.signature(fn).bind({}, None, None)`. For every declared statistical service call `actions.preparation.selection.service(snapshot, series.id)` and group the returned module names. Use `sdk.analytical.catalog.resolve_task` for every key in `TASKS`. Compare with the architecture inspection emitted by N1. Distinguish string references from imports and exercised calls.

### 13.2. A small public call for G

This example runs as written on the baseline for the generic case. In the R3 copy use the supplied target as shown below. The native source rows are synthetic. All tests are local and require no network credentials.

```python
from decimal import Decimal as D
from stratbox.sdk import StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset

ID = "rosstat.fixture_investment"

def row(end, amount, ref):
    return dict(
        metric="investment", measure_kind="flow", basis="ytd", unit="RUB",
        scale=D(1000), subject="RU", subject_namespace="iso3166-1",
        perimeter="firms-A", dimensions={}, definition_identity="investment",
        methodology_identity="survey", reference_identity="geo",
        value_status="reported", frequency="quarterly", period_kind="interval",
        period=("2026-01-01", end), value=D(amount), evidence_ref=ref,
        footnote="firms-A",
    )

a = row("2026-03-31", 100, "a")
b = row("2026-06-30", 260, "b")
cases = {
    "G1": b,
    "G2": dict(b, footnote="firms-B"),
    "G3": dict(b, value=D("0.26"), scale=D(1000000)),
    "G4": row("2026-06-29", 260, "b"),
    "G5": dict(b, definition_identity="other"),
    "G6": dict(b, reference_identity=None),
    "G7": row("2026-06-30", 290, "b-new"),
}

def probe(target, keys):
    with StrategyBox(providers={"http": None}, provider_discovery=False) as box:
        for key in keys:
            src = SourceDataset(ID, (a, cases[key]), assessment=Assessment("complete"))
            with box.invoke("operation.calculate.flow", target=target,
                            inputs={"observations": src}) as run:
                if run.outcome == "succeeded":
                    ds = run.output("dataset")
                    last = ds.rows[-1]
                    print(key, last["period"], last["value"], ds.assessment.status)
                else:
                    print(key, [item.code for item in run.diagnostics])

probe(None, ("G1", "G2", "G3", "G4", "G5", "G6"))
```

The series ID in the rows is just input in this generic probe. No lookup of that ID as an advertised target is requested. The inputs intentionally make the published concept and declared scope diverge in G2. An implementation that validates only the structured perimeter will miss this case.

### 13.3. Reproduce the smallest series and calculation extensions

Use a fresh disposable source tree for each experiment. Verify `stratbox.__file__` before a run and start a fresh process whenever a manifest changes. For R3 create `domains/rosstat/series/investment.py` as follows. The narrow guard is a test instrument with the limits in Section 4.2.

```python
from dataclasses import replace
from decimal import Decimal
from stratbox.actions.model.domains import CommandSpec, ObservationSemantics, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.domains.rosstat.common.publications import KEP2_PUBLICATION
from stratbox.shared.data.datasets.calculations import calculate_flow
from stratbox.shared.errors.failures import ExecutionFailure

ID = "rosstat.fixture_investment"

def derive(inputs, settings, context):
    src = inputs["observations"]
    if src.source_id != ID or len(src.rows) != 2:
        raise ExecutionFailure("calculation.semantic_mismatch")
    admitted = []
    for r, end in zip(src.rows, settings["ends"], strict=True):
        if (r["period"] != ("2026-01-01", end) or r["footnote"] != "firms-A"
                or r["perimeter"] != "firms-A" or r["unit"] != "RUB"
                or r["metric"] != "investment" or r["scale"] not in (1000, 1000000)
                or r["value_status"] != "reported"):
            raise ExecutionFailure("calculation.semantic_mismatch")
        admitted.append(dict(r, value=r["value"] * r["scale"] / Decimal(1000),
                             scale=Decimal(1000)))
    selected = replace(src, rows=tuple(admitted))
    return calculate_flow({"observations": selected}, settings, context.parameters)

spec = CommandSpec(MethodRef(__name__ + ":derive"), {
    "semantic_profile": "scientific", "ends": ("2026-03-31", "2026-06-30")
})
G = author_source(
    SeriesSpec(ID, KEP2_PUBLICATION,
               ObservationSemantics(("metric", "subject", "period", "perimeter"),
                                    "quarterly YTD", "flow"),
               {"command.calculate.flow": spec}),
    SourceProfile("YTD investment", "Synthetic two-release exercise only.",
                  ("No extraction or release.",), quantities=("flow",)),
)
```

Import `G` from the new module in `series/_manifest.py` and append it with `SERIES += (G,)`. Assemble `catalog_snapshot()` to reproduce the missing placement. In `domains/rosstat/routes._family` change the consumer expression of `AssetBinding` only for `publication is KEP2_PUBLICATION and asset == primary` to `(consumer, "rosstat.fixture_investment")`, leaving the other cases unchanged. Reassemble and run `probe(ID, cases)` with the declarations from Section 13.2. Check the named request separately as in Section 4.3.

For R2 start again from the baseline. Place the same function and `spec` in `domains/rosstat/calculations/investment.py`. Replace the final series declaration with the following code.

```python
from stratbox.actions.model.domains import CalculationSpec
from stratbox.domains.lifecycle import author_calculation

G = author_calculation(
    CalculationSpec("rosstat.fixture_period_flow",
                    commands={"command.calculate.flow": spec}),
    scientific_scope="Synthetic two-release exercise only.",
    limitations=("No extraction or release.",), mode="scientific",
)
```

Register `G` in `calculations/_manifest.py` with `CALCULATIONS += (G,)` after importing it. Leave routes intact, preserve the original source ID on the rows and call `probe("rosstat.fixture_period_flow", ("G1","G2","G3","G4","G7"))`. The printed examples were extracted and run again in separate processes for all three variants. They reproduced the listed decisions. Compare outcomes, counts and equalities between controls. Byte-based implementation identifiers can differ when source formatting changes.

### 13.4. Limits on transfer

The selected suite and additional controls cover the paths identified in this study. Synthetic workbook captions, short decimal pairs, saved records, isolated providers, the staged package and temporary directories test different obligations. No real investment release, real publisher correction, representative complete multi-book release, nonlocal delivery, separate operating system or live concurrent deployment was certified. The missing edition manifest prevents a claim about actual supplied matrices. The trials did not add G to an official report, implement an adult denominator or establish an end-to-end vintage guarantee. Evidence from those omissions cannot be replaced by a green architecture check.


## 14. Findings for synthesis

| Code | Finding | Conditions | Evidence and counterexample | User effect | Destination after review |
|---|---|---|---|---|---|
| Z1 | Treat readiness of a producer and admission by its consumer as separate claims | Bound source, method and use are known | All 122 structural checks passed. B1, M1 and T2 failed at different boundaries | An explanation identifies the rejected evidence or parameter | Current HOW, Architecture |
| Z2 | Require a qualified material occurrence and a separate interpretation basis | A new use depends on a sheet, matrix or transcription | B2 passed preparation with invalid origin. M4 passed with a wrong scale | A recognized file can remain inspectable while a scientific use is withheld | Target WHAT, Target HOW |
| Z3 | Apply population, exact interval and scale rules before differencing | January accumulation, compatible definitions, comparable vintages and eligible operands | 160 thousand with both scales. A changed note or 29 June produced false confidence on the generic path | A defensible quarter or two native totals with a reason | Science, Target WHAT |
| Z4 | Choose a named calculation for supplied rows and register a series for continuing source responsibilities | Same method and units, different acquisition promises | Two versus three runtime files. A series with placement still lacked historical service | A simple calculation can stay small. A historical request has explicit prerequisites | Architecture, Target HOW |
| Z5 | Keep issue, comparison boundary, presentation date and availability separate | Dates serve different consumers | Two issues aligned to 1 December, November ends on the 30th. A matching forecast label admitted a late fact in a controlled store | Offline reports preserve native dates. Historical forecasts require a vintage decision | Science, Current HOW, Target HOW |
| Z6 | Put cross-source meaning in an explicit calculation, with independent verification of parents | A ratio joins different publishers at a qualified scope | Equal density via two routes. An alternative population disappeared at selection and failed matching | A different denominator gets a different name and explanation | Science, Architecture |
| Z7 | Give product authors ownership of membership, optionality and navigation | Existing observations are reused | A fifth tab preserved old values but escaped contents navigation and the layout audit | Presentation can change without revising evidence. Missing required views remain detectable | Target WHAT, Target HOW |
| Z8 | Verify loaded code, relevant resources and method behavior independently of discovery | Resource or code delivery changes | Reader substitution preserved facts. A missing resource survived discovery. A note rule changed with the same declaration identity | A user can distinguish an unavailable resource from an ineligible observation | Current HOW, Architecture |
| Z9 | Reconcile durable state before retrying and keep replacement separate from delivery | A claim can outlive the requesting session | A task recovered a prior commit. A stale scientific qualification blocked commit on a corrected fixture | An interrupted client can recover the answer without repeating the effect | Target HOW, Architecture |
| Z10 | Preserve explanation separately from new selection and exact replay | A series is withdrawn or corrected | An independent reader explained 160,000 without the target and rejected three mutations. It could not prove historical bytes | Old decisions remain intelligible within declared retention limits | Target WHAT, Architecture |

## 15. External sources

| Code | Source | Specific claim used and boundary |
|---|---|---|
| E1 | D. L. Parnas, [On the Criteria To Be Used in Decomposing Systems into Modules](https://www.cs.lafayette.edu/~gexia/cs301/resources/parnas.html), discussion and conclusion | Organizing modules around decisions likely to change motivates the comparison in Sections 1 and 12. The choice of Stratbox owners comes from the experiments here |
| E2 | Python, [Signature.bind](https://docs.python.org/3.12/library/inspect.html#inspect.Signature.bind) | Binding arguments checks compatibility with a callable's signature without executing the callable. This bounds the claim about 111 method locators |
| E3 | Python, [Command line and environment](https://docs.python.org/3.12/using/cmdline.html), options `-I`, `-S` and `-B` | Isolation excludes the usual ambient import influences described for `-I`. Suppressing site initialization and bytecode writing are separate controls in the fresh-process experiment |
| E4 | Python, [Package resource access](https://docs.python.org/3.12/library/importlib.resources.html#importlib.resources.files) | A package resource can be reached through the import system without assuming an ordinary checkout path. This motivates testing reads through the package's own interface |
| E5 | Setuptools, [Data Files Support](https://setuptools.pypa.io/en/latest/userguide/datafiles.html), package data and inclusion | Package data inclusion depends on configuration and build inputs. The measured file list in Section 9 applies to the actual staged tree |
| E6 | Eurostat, [SDMX explained](https://ec.europa.eu/eurostat/en/web/sdmx-infospace/sdmx-explained), statistical structure | Distinguishing dimensions, measures and attributes helps identify what a note might qualify. The decision to withhold G2 depends on the specified investment population |
