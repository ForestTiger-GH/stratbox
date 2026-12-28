# Component responsibilities and the cost of change in Stratbox

**RESE-001 · 28 December 2026 · Research · Statistical methods, action contracts, execution, managed data, forecasting and publication**

**The most useful unit of responsibility in Stratbox is a decision that changes what a consumer can do with a result.** A Bank of Russia worksheet passed its own identity check and failed the input check for alignment. In fourteen Frank RG examples the interpreter returned rows that the executor could not accept. In a separate five-goal run, every goal succeeded while statistical coverage remained partial. These observations reveal three different decisions behind the word “success”.

This study examines the public core at Git commit `ba5fe9512f6d78f48f1302aa0f62aec7d4f9cb1c`. It compares all six package areas, traces actual calls, reconstructs changes and tests a proposed division of responsibility. The proposed model retains standard actions, gives each substantive rule a clear author and requires evidence that the next consumer can check. Local results concern selected fixtures. Recommendations remain research, with implementation and product commitments subject to separate decisions.

## Contents

1. **Findings and their limits** — Start here to decide which parts to preserve and which agreements need repair.
2. **Where six components make decisions** — Locate the author, executor, check and consumer of each consequential choice.
3. **Which dependencies actually matter** — Compare imports, catalogue bindings, runtime services and changes committed together.
4. **How requests become usable results** — Follow direct invocation, managed planning, result acceptance and external effects.
5. **How FNS records survive reuse** — Separate source dates, property evidence, shared work and independent outcomes.
6. **Where adjacent contracts disagree** — Reproduce four failures and distinguish the first refusal from its consequences.
7. **Who owns a cross-source calculation** — Trace bank offices and population across two entrances, stored derivations and a report.
8. **What changed when four books acquired a common country series** — Compare two changes to the same product and two smaller controls.
9. **How far a result can travel** — Test the limits of forecasts, publication, delivery and client projections.
10. **How to estimate a proposed change** — Work through a worksheet, a new series, a new kind of input and a new consumer.
11. **A candidate model and tests that could disprove it** — Assign future responsibilities, compare alternatives and sequence verification.
12. **Reproduction and evidence limits** — Reconstruct the counts, local runs and controlled variations.
13. **What to retain and what remains open** — Separate usable knowledge from decisions that still need evidence.
14. **External sources** — Identify the methodological claims supported by independent sources.

## 1. Findings and their limits

### 1.1. Four conclusions that affect development

| ID | Finding | Evidence and scope | Consequence for the proposed model |
|---|---|---|---|
| F1 | A small action vocabulary can serve many source methods. | The standard catalogue contains 108 commands. Only 35 have entries in the 1,212 explicit target-to-command bindings counted here. Their method references resolve to 111 distinct locator strings. | Start a new series by looking for a method and a target record under an existing action. Introduce a new action when an independently useful promise changes. |
| F2 | The effective application logic extends into the SDK, shared values and product code. | The SDK selects compatible editions. Shared code determines which office components count. A product policy controls membership of national rows. Each affects a result without changing a parser. | Assign these decisions explicitly. A change to package names alone would leave the coupling intact. |
| F3 | Local correctness does not compose automatically. | The public alignment operation rejects an object that passes the worksheet verifier. An independent failure occurs when binding supplies a parameter that execution disallows. | Test each important producer with the next real consumer. Demand a precise diagnostic when admission fails. |
| F4 | Sharing can reduce work when the inputs and permissions agree. | On finite FNS fixtures a policy-consistent combined request reduced three index reads, asset reads and extractions to two of each. The four-book cascade resolved one regional matrix. A standalone macro run still needed regional calculations on regional input. | Compare work counts together with values, gaps and evidence. Keep publication, cancellation and retention decisions separate for each consumer. |

**Immediate implication.** Before reorganizing packages, check whether a declared choice survives its first real use. For example, preparation accepts all eight ways of supplying three optional regional inputs to the macro command. Only two combinations ran successfully in the controlled example. A single presence constraint could explain the other six at preparation time. Section 8.6 shows the comparison.

**Extent of verification.** The static analysis covers 1,887 Python files and the standard catalogue. The selected local runs yielded 455 passes, 19 failures in four groups and 12 skips. The additional controlled variations are outside those totals. Sections 6 and 12 distinguish contract disagreements, a test setup problem and missing evidence from actual releases.

### 1.2. Where the proposed model draws the line

A publisher determines what a row means. A method determines whether rows support a specified comparison. An action defines inputs, outputs and the obligations attached to them. A planner chooses among admissible routes using the evidence available to this request. Execution checks the selected contract against actual values and records the outcome. A product determines what belongs in its release. A destination can confirm receipt only for what it actually received.

These decisions often occur in different places. For example, an output port can require identified origin, the domain can supply its evidence, the runner can reject it, and a managed goal can report the refusal. Only one of those parties should define the publisher's date convention. Several parties should check that the convention they rely on was actually applied.

### 1.3. How to read the claims

**Observed** means a local invocation, count or controlled comparison at the stated revision. **Implemented** describes executable logic inspected at a named point. **Expected** identifies an assertion or advertised behavior. **Proposed** marks an architectural choice. **Open** marks a question for which the evidence allows materially different answers. Tests with simulated publishers establish behavior on those inputs. They give no estimate of success on all historical releases.

The practical criterion is whether someone adding a source or a presentation can predict the edits and the failure modes before making the change. The analysis uses the decision-based decomposition in E1 and the change-specific treatment of coupling and cost in E2. Sections 3 and 8 measure exposure to change. They make no estimate of person-hours.

## 2. Where six components make decisions

### 2.1. Responsibilities found in the implementation

Here `core` denotes the technical Python package. The public Stratbox library includes all six areas. Code locations below are relative to `src/stratbox` unless they begin with `tests/`. A function name locates the decision even when a caller has a different name.

| ID | Area | Information received | Decisions made today | Who checks or consumes the result |
|---|---|---|---|---|
| A | `actions` | Requested purpose, targets, supplied values, domain specifications and admissible entrances | Defines actions and graphs, compiles contracts, selects specializations, narrows ports, chooses work to share. Product modules also choose indicators and layout. | Catalogue validation and preparation reject inconsistent declarations. Core admission checks live inputs. Products and callers examine coverage. |
| C | `core` | Bound methods, budgets, provider grants, accepted inputs, required effects | Admits physical work, limits access, invokes the method, validates outputs, commits accepted uses and records effects. Some handlers delegate to pure value functions. | Scope contracts, evidence storage, effect reconciliation and later consumers check different claims. A finished worker alone cannot publish a product. |
| D | `domains` | Published layouts, dates, source coordinates, declared settings and supplied evidence | Defines series, roles, units, interpretation, controls, dated mappings, source-specific calculations and presentation vocabulary. | Domain validators, source requirements, property receipts, cross-source rules and product checks constrain subsequent use. |
| V | `shared` | Typed values, reference editions, rules, coordinates and arithmetic settings | Provides identities, exact conversion, calendars, qualification and dependency evaluation. Some modules also make subject-specific choices about bank offices and workbook units. | Methods, validators and replay consume the resulting values and proofs. A common import location alone gives a rule no universal validity. |
| S | `sdk` | Caller intent, local inventory, provider policy, pins, deadlines, task and destination | Exposes public calls, resolves evidence in a space, chooses execution paths, manages result lifetime and calculates goal outcomes. Some entry points also admit and physically publish a product. | The common planner, action runner, store receipts and independent consumer checks constrain these decisions. Direct callers can bypass some managed policies. |
| F | `forecasting` | Accepted observations, forecast periods, unit selections, scenarios, edits, rules and expected document state | Admits historical values, evaluates rules, resolves edit authority, stores drafts and seals revisions. | The workspace, validation findings, repository concurrency checks and reopening a revision verify distinct obligations. |

### 2.2. Decision map from definition to consumer

Each row names the point at which the answer could change. “Control” identifies the check, which can accept a narrower claim than the producer intended.

| ID | Decision | Definition | Execution or selection | Control | Consumer |
|---|---|---|---|---|---|
| D01 | Which publication may supply a series? | Domain collections, assets, `SeriesSpec` and publication references | `actions/catalog/routes.py`, `compile_routes` | Duplicate slots, unplaced sources, conflicting feed relationships | Inventory, acquisition, file placement |
| D02 | Is a requested result expressible? | `actions/model/definitions.py`, ports, cases and obligations | `actions/catalog/transitions.py`, `compile_transitions` and `actions/preparation/selection.py` | Supported case, port, target, method, selection and property closure | Direct plan or named demand |
| D03 | Which method and settings apply? | Command definition and target `CommandSpec` | `actions/catalog/resolution.py` and `preparation/binding.py` under `actions` | Applicability, parameter intersection, rule producer, missing required specialization | Bound command and runner |
| D04 | Which stored edition may be read? | Read policy, selection, issue, edition, cut and receipt semantics | `sdk/space/planning/named.py`, `_joint_edition`, `_local` and `bind` | Material agreement across siblings, inventory evidence, access digest and witness recheck | Managed graph |
| D05 | Which work can share a result? | Demands, partitions, mandatory checks and reuse contracts | `actions/preparation/sharing.py` and `lowering.py`, then separate executor reuse admission | Compatible mask, parents, context, method and dependency identity | Each goal and writer |
| D06 | Which implementation may touch a resource? | Required roles, optional roles, access requirements, environment policy | `core/runtime/resolution.py`, `ProviderScope` and scoped access | Role availability, grant, effect intent, lifetime | A command instance, later reconciliation |
| D07 | What did a source publish? | Domain table extraction and interpretation rules | The selected interpreter on supplied physical evidence | Domain validation plus actual source coordinates and output contract | Native dataset or statistical table |
| D08 | What can be compared? | Domain rules and prerequisites, permitted use, dated references | `shared/data/harmonisation/evaluate.py`, `apply` with domain callbacks | Property receipts, controls, ambiguity, scale, date and coverage | Comparison, calculation, report |
| D09 | What is a valid numerator and denominator? | `actions/catalog/neutral.py` and `shared/data/datasets/comparison.py` | `sdk/space/comparison.py` prepares records or a slice, then requests comparison and ratio actions | Same date, entity, perimeter, component set, denominator and parent proof | Density dataset and derived records |
| D10 | Can a returned value be relied on? | `PortContract`, `SourceRequirement`, `AcceptanceContract`, qualification and fulfillment rules | `core/execution/acceptance/engine.py` and `scopes.py` | Output identity, evidence, coherent group, required work, confirmed acceptance | Later action, accepted use or scope |
| D11 | Has a managed goal succeeded and is its data complete? | Goal ports, value and writer dependencies | `sdk/space/results/leases.py`, `goal_row` and `sdk/space/execution/named.py`, `complete` | Per-goal errors, selected references, cancellation, assessment and lifetime | Caller, replay and progress display |
| D12 | Which numbers and blanks belong in a regional book? | Domain sheet descriptions and `actions/products/regional_mart/periods` | `catalog.sheets_for`, `assembly.assemble`, matrix and period derivation | Applicability, expected slots, cell status, coverage and gap reconciliation | Regional books and country ledger |
| D13 | Which country series enters the national book? | `actions/products/economic_marts/catalogue.py` and `country.py` | `runtime._country`, `country.project` and `national._merge` | Selected inputs, evidence digests, lineage, numeric presence and collisions | One layout across three frequencies |
| D14 | May a four-book edition appear? | `sdk/economic_marts.py`, `publish_marts` | SDK stages and renames a directory | Roles, snapshot, country evidence, layout, hashes, completeness policy and readback | Reader of a new edition under `wiki` |
| D15 | Is a historical observation eligible for a forecast? | `forecasting/facts.py` and caller-supplied selection | `ForecastWorkspace.load_facts` and `load_facts` | Period, identity, uniqueness, unit, value and scale. Availability requires separate evidence. | Forecast document and scenarios |
| D16 | Which edits form a reproducible forecast? | `forecasting/editing.py`, `evaluate.py` and repository contract | `sdk/forecasting.py` and `forecasting/local_repository.py` | Expected version, rule findings, seal eligibility and revision readback | Reopened forecast and exported workbook |
| D17 | What can a client safely display or transfer? | `sdk/machine.py` projection bounds and managed transfer contracts | Projection or a distinct delivery request | Truncation markers, typed values, recipient evidence and restart rules | Machine client, notebook or destination |

A recurring source of confusion is the word “owner”. The method author owns the meaning of a result. The contract author defines what a caller may request. The accepting component establishes a particular use of a particular value. A consumer owns any additional requirement it imposes. D07, D10 and D14 can all be correct while giving different answers to “is it ready?”

## 3. Which dependencies actually matter

### 3.1. Static imports describe access to code

Each cell counts distinct importing Python files in the row area with at least one import from the column area, including local and conditional imports. A file can appear in several cells. The diagonal counts imports within an area. The six areas account for 1,884 files. The package initializer and two root modules account for the remaining three.

| Area | Python files | actions | core | domains | shared | sdk | forecasting |
|---|---:|---:|---:|---:|---:|---:|---:|
| actions | 408 | 284 | 5 | 18 | 203 | 0 | 0 |
| core | 306 | 25 | 217 | 0 | 214 | 0 | 0 |
| domains | 729 | 151 | 31 | 448 | 334 | 0 | 0 |
| shared | 250 | 0 | 0 | 0 | 226 | 0 | 0 |
| sdk | 178 | 58 | 56 | 44 | 123 | 130 | 1 |
| forecasting | 13 | 0 | 1 | 0 | 10 | 0 | 11 |

Three conclusions follow.

1. **Independence of imports and independence of subject matter differ.** `shared` imports none of the other five areas directly. It still knows the Russian office taxonomy, the date of a reclassification and which prefixes count as SME indicators. Changing a publisher rule can require editing this area.
2. **Reciprocal package references need interpretation.** Domains use the action vocabulary. Product definitions in `actions` import publisher semantics. Five action files import technical facilities from `core`. These file counts provide no proof of a module cycle, an execution order or a defect. The relevant check is whether a generic binder must change when a publisher changes its terminology.
3. **The SDK includes more than a call surface.** Its 44 files importing domain code include choices about eligibility and population releases as well as ordinary adapters. Five SDK files import all four of `actions`, `core`, `domains` and `shared`. A useful review starts at a decision in those files and follows its consequences. An import quota would catch useful adapters and miss policy expressed as strings.

### 3.2. The catalogue exposes dependencies that imports miss

The four standard manifests yield the following declarations in the unextended catalogue. Port counts include optional ports and count the same name again on a different definition. Recipes are callable graph specializers.

| Kind | Definitions | Input ports | Output ports | Recipes | Nonempty summaries | Nonempty descriptions |
|---|---:|---:|---:|---:|---:|---:|
| Command | 108 | 236 | 194 | 0 | 108 | 81 |
| Operation | 66 | 224 | 162 | 21 | 66 | 50 |
| Scenario | 9 | 77 | 53 | 5 | 9 | 3 |
| Cascade | 3 | 14 | 13 | 2 | 3 | 1 |

The operations declare 92 transition cases. Several cases can share the same stage pair. Actual availability also depends on the request. Overlay definitions such as the three local retention actions checked in `tests/actions_target/test_catalog_census.py` lie outside the standard 186. Descriptions can be short or repeat a summary. Presence says nothing about explanatory quality.

The next table counts target records and their explicit `commands` entries. A feed is a separately indexed entry under `common.publications`. A publication object embedded in a series need not have its own feed entry. The final column counts series with a named `statistical_service` module.

| Owner | Series | Feeds | Calculations | Products | Explicit bindings | Distinct locators within owner | Series with service |
|---|---:|---:|---:|---:|---:|---:|---:|
| CBR | 65 | 1 | 12 | 7 | 915 | 56 | 53 |
| FNS | 2 | 0 | 3 | 2 | 25 | 19 | 2 |
| Ministry of Finance | 13 | 0 | 5 | 2 | 109 | 16 | 13 |
| Frank RG | 14 | 1 | 0 | 0 | 115 | 8 | 14 |
| Rosstat | 4 | 5 | 1 | 1 | 47 | 14 | 2 |
| Cross-domain catalogue | 0 | 0 | 1 | 2 | 1 | 1 | 0 |
| All, deduplicating locators globally | 98 | 7 | 22 | 14 | 1,212 | 111 | 84 |

The 141 targets have 1,117 explicit series entries, 33 feed entries, 44 calculation entries and 18 product entries. Of the 1,212 bindings, 1,205 point into domains and seven into core arithmetic. For example, FNS stock shares, Ministry of Finance budget ratios and stationary office density can all call `calculate_ratio`. Operand selection, units and admissibility still differ. The neutral density calculation and its table appear only when both CBR and Rosstat are included. The neutral regional mart remains available independently at catalogue level.

A second pass tried the specialization resolver on each of 98 series and 108 commands, without running a graph. It selected 1,117 direct entries and 16 publication fallbacks, all 16 for Rosstat. There were 46 occasions where both levels named the command, 42 for Frank RG and four for Rosstat. The series entry wins. These counts describe the resolver before applicability, permissions, input validation or reachability. They cannot establish 1,133 successful routes.

### 3.3. Three independent mechanisms choose behavior late

| ID | Mechanism | What is bound | Empirical boundary |
|---|---|---|---|
| B1 | `MethodRef.resolve` | A module and callable for a command or recipe. Code loading can happen through `import_module` as described in E3. | 107 command definitions carry a method reference, with 98 distinct locators. Of those definitions 100 point into `core`, six into `actions` products and one into `domains`. The remaining command, `command.archive.select`, needs a specialization. |
| B2 | `actions/preparation/selection.service` | A target's statistical service for planning or projection. A method such as `project_table` can be called directly from a managed producer. | 84 series declare one of seven module paths. This includes 40 CBR workbook series and 13 survey series using different services. A missing service limits the paths that call this resolver. Other direct actions may still work. |
| B3 | `ProviderScope.resolve` and `CommandContext.provider` | A technical role with scoped operations and a lifetime. Providers can perform I/O or call a managed implementation. | 41 commands declare at least one required role, 17 an optional role and 23 effects. These sets can overlap. A binding can add provider requirements. An available role supplies no scientific authority by itself. |

Seventeen commands require a specification. Sixteen of them also carry a method reference. Reading the reference as an unconditional default would predict execution where binding must refuse. Conversely, zero static imports from `core` to `domains` coexist with observed calls from the local Python backend into FNS methods. The type of dependency matters more than the direction of a package arrow.

### 3.4. Changes committed together give a different picture

The 40 most recent first-parent commits through the study revision that changed at least one of the six areas began at `cb136bb93cf2d70b05bbe5e4c11d28572f02043f` and cover a concentrated December development period. Twenty touched one area, nine touched two, eight touched three and three touched four. Thirty-nine changed tests. Ten changed the root README or maintained documentation. An edit touching only package metadata does not add an area.

| Area | Commits touching it | Alone among six | With actions | With core | With domains | With shared | With SDK |
|---|---:|---:|---:|---:|---:|---:|---:|
| actions | 17 | 2 | — | 1 | 10 | 4 | 13 |
| core | 3 | 0 | 1 | — | 0 | 1 | 2 |
| domains | 24 | 11 | 10 | 0 | — | 4 | 12 |
| shared | 6 | 1 | 4 | 1 | 4 | — | 4 |
| sdk | 24 | 6 | 13 | 2 | 12 | 4 | — |
| forecasting | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Thirteen of 17 action changes also touched the SDK. There are two plausible causes. A new promise may require both an action and a public selection mechanism. Alternatively, a list or rule may have to be maintained twice. Compare the next two additions while holding the public request fixed. A descriptor that can supply an existing selector should leave the client unchanged. A new kind of user instruction can legitimately change both. The short window, feature mix and bundling of commits rule out a historical trend or a causal estimate. Zero forecast edits provide no evidence about the cost of a new forecasting feature.

## 4. How requests become usable results

### 4.1. Direct actions and managed requests meet at specific points

`StrategyBox.prepare` resolves an action against a selected snapshot and compiles the supplied input contract. A direct invocation has no implicit need to open a data space. A named `Request` enters `sdk/space/planning/named.intent`, which checks references and closes goal demands against the catalogue. The space examines its inventory at binding time. It can eliminate a branch before a command runs, or perform a local projection without submitting any command.

```mermaid
flowchart TD
    A["Direct action"] --> B["Prepare a bound action"]
    C["Named goals"] --> D["Inspect inventory and bind editions"]
    D --> E["Choose routes and shared steps"]
    E --> F{"What does this step require?"}
    F -->|Action| B
    F -->|Local value or write| G["Managed producer and its checks"]
    F -->|Missing input| H["Goal refusal or blocked dependency"]
    B --> I["Admit and invoke a method with scoped providers"]
    I --> J["Check outputs, effects and scope obligations"]
    J --> K["Direct result or value for a managed step"]
    K --> L["Managed goal assessment when requested"]
    G --> L
    H --> L
```

The diagram covers the named statistical branch. `ManagedExecution._dispatch` also distinguishes structured build goals, single operations, source batches, series work and analytical tasks. A notebook task can select one of those paths. An economic workbook build can invoke a direct cascade on a pinned folder. The same words in two client menus do not establish equivalence.

### 4.2. Binding restricts what can be done

1. **Resolve the target.** `actions/catalog/domains.py` loads explicit domain objects. `target_record` uses the target kind when available. Unknown and ambiguous targets have different errors. The output of discovery is a list of candidates.
2. **Select the specialization.** `resolve_specialization` checks the target first and its publication for a series fallback. `bind_command` selects the method and settings, merges parameter declarations and applies conditions on the source or format. A mandatory missing specification fails here.
3. **Preserve obligations.** `bind_ports` combines source restrictions. `preserve_port_contract` restricts recipes so that required ports, outcomes, predicates and qualifications survive narrowing. `SourceRequirement` checks the actual value at use. Parameter binding can still disagree with final validation, as section 6 demonstrates.
4. **Select feasible work.** `actions/preparation/dependencies.py` determines dependencies of a prepared action. On the named route, `actions/preparation/sharing.choose` constructs alternatives per source partition. `solver.Binding.rank` compares priority, then the summed cost vector of effects, requests, bytes, decodes and writes, then step identities. These are declared proxies. Their order expresses a policy and gives no general latency optimum.
5. **Lower once for each compatible context.** `lowering.lower` uses kind, ordered parent indices, action and context fingerprint for reusable steps. A group reference depends on the relevant writes. A dataset reference can use the value without waiting for an unrelated writer. Delivery is excluded from ordinary call sharing.

`sdk/space/planning/solver.py` re-exports the common solver. The SDK still decides which candidates reach it. In `planning/named.bind` incompatible material editions can exclude retained candidates. Multiple sibling demands can require a common external route to avoid combining a fresh asset of unknown identity with retained data. Moving the solver cannot change those eligibility decisions.

### 4.3. Actual execution has more than one acceptance boundary

| ID | Boundary | Sufficient evidence at this point | What can still fail |
|---|---|---|---|
| G1 | Preflight | Selected plan, observed inventory, access basis and outstanding checks | Inputs change before launch. The named path binds again and compares a supplied witness. |
| G2 | Physical invocation | Admitted resources, required providers, compatible inputs and effective parameters | Method exception, cancellation, unavailable scientific scope or invalid output |
| G3 | Command output | Normalized outcome, output contract, qualification and committed use where applicable | Required sibling output, scope check or promised effect is missing |
| G4 | Operation or scenario | Required work and fulfillment pass for the selected scope and coherent output group | Another goal fails or a later write fails. The data may still have restricted coverage. |
| G5 | Managed result | Per-goal values and references, scope of validity, manifest and actual writer outcomes | A transient value expires or an edition fails a consumer's publication policy. |
| G6 | Publication and delivery | Evidence appropriate to the exact release and destination | A recipient may already have committed when acknowledgment is lost. A notification remains a separate effect. |

`core/execution/runner/methods.bind_method` resolves the reference. `runner/invocation.py` validates current obligations, prepares parameters and obtains required providers before `LocalPythonBackend.execute` calls the handler. A method may submit a qualification through `CommandContext.qualify`. `Acceptance.prepare` checks candidate outputs and their basis. Publication of accepted records and confirmation of uses are later steps. The word “publication” inside the acceptance engine refers to recorded execution evidence. It does not imply a directory of workbooks exists.

`core/execution/acceptance/scopes.py` evaluates scope outputs, obligations and fulfillment. For example, `operation.series.extract_workbook` has an optional assessment in the bare output declaration, yet its material, physical and tables cases couple assessment and dataset. `actions/operations/_builders.py` makes the check an obligation. A client inspecting only the port's `required` flag will miss it.

### 4.4. A provider can lead back into the SDK

The managed universe offers a useful inversion. A submitted `operation.universe.slice` reaches a core command. The bound `universe` role gives access to `sdk/space/universe.Universe.execute`, which selects an admitted method and uses the storage machinery. The direct `Universe.slice` entrance joins that implementation without the same submission path. During the density fixture the runner recorded a universe slice and a derive command, and the scoped provider was requested for each.

This is why a ban on all SDK-related execution would be too coarse. A managed store has information a generic executor lacks. The architectural test is whether changing the location of that store changes the calculation or the set of valid inputs. If it does, isolate the scientific choice from the store adapter.

## 5. How FNS records survive reuse

### 5.1. One region, two issue dates and three interpretations of time

Two small source tables in `tests/integration/space/fns/test_regional_parity.py` give independent expected counts. The direct operation consumes projected records. A managed request receives the corresponding datasets. A period matrix separately ingests the wide source tables. These are three useful observations of the same two facts, with shared dependencies on the domain rules.

| ID | Input and measure | Native date | Comparison boundary | Workbook date | Expected count |
|---|---|---|---|---|---:|
| FNS-L | 1-YUR, member Y2, bankruptcy proceedings in the Tula region | 1 Dec 2026 | 1 Dec 2026 | 30 Nov 2026 | 243 |
| FNS-M | SME register, member M04, micro legal entities in the same region | 10 Nov 2026 | 1 Dec 2026 | 30 Nov 2026 | 13,169 |

`domains/fns/common/calendars.aligned` preserves the first day for the applicable 1-YUR issue. An eligible SME issue on the tenth maps to the first of the following month. `candidate` inverts the mapping to seek a release. Neither function proves publication at that time. The reporting convention then labels the preceding month end. A user reading 30 November must be able to recover the two actual source dates.

The local parity test passed. It checked the direct dataset, equality of the managed and direct panel, the exact panel bytes in the ZIP, absence of intermediate retained files, and the source coordinate and as-of date in the period matrix. The independently supplied numbers are stronger evidence for those cells than a comparison of two outputs that both call the same formatter.

### 5.2. Reference changes can matter while every number stays the same

`domains/fns/methods/alignment.evaluate` describes the dependencies and supplies the columns. For example, `_comparable` considers date, geography, perimeter, indicator, dimensions, duplicates, pending controls, reporting status, allowed use and revision alternatives. `shared/data/harmonisation/evaluate.apply` computes the dependency closure, compares each previous receipt with the current basis and reuses a column only when its required context agrees.

In a local sensitivity test, only the geography reference identifier changed. Both selected tables retained exactly the same rows and additional column values. The receipts for `territory` and `comparable` changed in each case. The resulting table identities changed. Evaluating a previously aligned table under the new reference produced the same identity as a fresh evaluation under that reference.

This establishes invalidation of dependent evidence on those fixtures. The mapping content itself stayed fixed. A changed territorial boundary still needs independent expected matches. The reusable rule is to distinguish equality of values, equality of justification and equality of eligibility for the next operation.

### 5.3. Physical calls and logical outcomes are different quantities

One cold local request asked for two aligned datasets, a retained SME register, a partial regional panel and a ZIP. The selected HTTP provider served finite fixture bytes. The preflight made zero publisher calls. The request completed with five verified goals, three restricted assessments, execution `succeeded` and coverage `partial`. The panel explicitly permitted partial content. Other consumers are free to require complete coverage.

| ID | Observation point | Actual count or choice | Meaning |
|---|---|---|---|
| W1 | Publisher fixture | 2 index reads and 2 asset reads | Four physical reads, with no production network involved |
| W2 | Managed steps | 2 extracts, 3 projections, 2 alignments, 1 records write step, 1 product write step and 1 delivery step | The two SME consumers use distinct projections of common work. This row lists selected step kinds. |
| W3 | Local backend | 41 entries, including 4 `command.material.fetch`, 1 JSON decode, 1 workbook decode and 2 `command.table.interpret` | An admitted managed step can expand into multiple commands. |
| W4 | Actual binding | `select_records` and `interpret_counters` for SME, `select_tables` and `interpret` for 1-YUR | Domain methods ran behind standard names. The archive selection and part-one workbook decoder were specialized too. |
| W5 | Provider access | `http` for material fetch, `record_store` for records commit, `transfer` for ZIP | Repeated provider lookups include preparation. Counting calls to `provider` would overstate network traffic. |
| W6 | Command acceptance | 41 returns from `Acceptance.prepare` | This counts prepared acceptance candidates. It gives no count of independent publications, retained rows or complete assessments. |

The companion warm test passed after the space reopened with network access disabled and no retained originals. It used two records reads and zero fetch, original or extract steps. In the failed-asset test, an invalid legal-entity workbook blocked the dependent panel and ZIP while the SME register group and micro dataset remained available. A separate cancellation test withdrew one or both consumers after submission and distinguished the surviving use from the submitted extraction.

### 5.4. A fair comparison required a correction to the experiment

The existing separate-versus-combined test failed at `Request.__post_init__`. Its first two goals came from a request that had already made inherited `read_from` explicit as `records, originals, external`. The new comparison request permitted only `external`. The invariant in `actions/preparation/goals.py` forbids widening a request's read policy through a child. No publisher call is needed to reproduce this error.

For a separate local experiment each goal explicitly selected `('external',)`. Every request used the same finite publishers, a fresh root and the same prohibition on retaining originals, readables, records and wiki. The register requested profile R3. The other two goals selected Y2 and M04 at the same comparison boundary.

| Request | Index reads | Asset reads | Extract actions | Retained bytes reported | Scratch bytes reported |
|---|---:|---:|---:|---:|---:|
| Legal only | 1 | 1 | 1 | 0 | 0 |
| Micro only | 1 | 1 | 1 | 0 | 0 |
| Register only | 1 | 1 | 1 | 0 | 0 |
| Separate total | 3 | 3 | 3 | 0 | 0 |
| All three together | 2 | 2 | 2 | 0 | 0 |

All three goals matched on series, issue, edition, rows, additions and coverage. The experiment recreates the work-count comparison and does not change the checked-in test result. Zero retained and scratch bytes in the returned counters do not imply zero allocation or disk I/O. There is no measured speedup claim.

Two explanations remain for the test mismatch. The API may intend normalized goals to carry their full permissions, placing the correction in the test. Alternatively, callers may expect to copy a goal while inheriting a new request's policy. A discriminator is to copy two goals, one with an explicit wider read requirement and one with an originally inherited requirement. The stored form currently materializes both. Preserve refusal of explicit widening. If rebinding is a promised feature, represent its intent explicitly and test it separately.

## 6. Where adjacent contracts disagree

### 6.1. Four failure groups in 486 selected cases

The selection produced **455 passes, 19 failures and 12 skips**. The failures fall into four groups. Parameterized cases exercise multiple inputs and can have the same cause. These numbers characterize the selected checks only.

| ID | Cases | First observed disagreement | User-visible consequence | Classification |
|---|---:|---|---|---|
| X1 | 1 | FNS normalized goal reads exceed a narrower outer request | `goals.read_outside_policy` before execution | Invalid comparison setup under the enforced contract. Copy semantics remain a design choice. |
| X2 | 1 | A valid CBR worksheet has no matching typed source use at alignment | Combined request reports `partial`. The share survives. | Reproduced disagreement between producer and consumer contracts |
| X3 | 15 | The Frank RG interpreter describes a self-describing matrix. The identified-source predicate declines that qualification. | 14 direct workbook cases lose the output group. One managed weekly case lacks `dataset`. | Reproduced disagreement over the meaning of qualification. Intended permitted uses remain open. |
| X4 | 2 | Target binding supplies `source_id` outside the effective parameter schema of `command.readables.open` | Missing coherent outputs in one call and missing `group` in the other | Reproduced parameter contract inconsistency before the handler |

### 6.2. CBR proves that a valid table can be unusable

The fixture in `tests/integration/standard_routes/test_cbr_worksheet_goals.py` creates one workbook for `cbr.corporate_lending.corp_debt_subj` with ruble debt of 1,250.5 and arrears of 125.05. It produces two native records, exports their portable ZIP, loads it into an empty space and verifies equality after reopening. Direct evaluation converts the debt quantity to 1.2505 at the reporting scale and aligns 1 July to 30 June 2026. A call to a resolved method in this test skips the full public input admission path.

The combined managed request asks for `overdue_share.rub` as records and the aligned `debt.rub`. The share is 0.1. Alignment fails in `StrategyBox.prepare`, through `actions/preparation/compilation.py` input validation and `SourceRequirement.validate`. The failing operation never invokes its alignment method. Reversing the goals preserves the failure. The share alone succeeds, alignment alone fails, and alignment fails in the first space before export. These controls distinguish the fault from scheduling, sibling interference and ZIP corruption.

| ID | Same source, changed condition | Domain verifier | Typed source uses | Public preparation or outcome |
|---|---|---|---:|---|
| X2a | Original native CBR table, `origin` equal to `sha256:` followed by its edition | Passes | 0 | `source.qualified_use_required` |
| X2b | Copy with only `origin` changed to bare edition | `cbr.sheet.identity_mismatch` | 1 | Preparation succeeds. Domain consistency has already been lost. |
| X2c | Wide FNS samples with a bare 64-character origin | Separate FNS rules | 1 each | Both prepare for alignment |
| X2d | Isolated diagnostic deriving an identified use from a consistent CBR edition while preserving the original field | Existing verifier retained | 1 for the eligible test table | The original combined and cold worksheet test passes under this diagnostic. |

`domains/cbr/methods/records/workbooks.native_tables` writes the prefixed origin. `verify` requires equality with that prefixed edition and agreement with `semantics.source_sha256`. `shared/data/datasets/statistical.StatisticalTable.source_uses` returns an empty tuple for a derived table or an origin outside the bare 64-character lowercase hexadecimal representation. `command.observations.align` requires identified input. These conditions explain X2a and X2b directly.

The diagnostic in X2d held the series fixed, checked edition syntax and equality with the source metadata and prefixed origin, and supplied the corresponding source coordinate and evidence reference in memory. It retained the exclusion of derived values. The experiment isolates the disagreement. It gives no basis for accepting arbitrary strings. A digest-shaped label by itself gives no proof of admission.

**Historical caution.** Commit `9f5a533` added the shared property. The same combined test also failed at the final outcome assertion on its parent `339713e` and on `9f5a533` itself. The current mechanism explains the present refusal. The evidence does not establish that adding the property introduced the first failure.

**Proposed agreement.** A verified producer should expose a typed occurrence carrying series, issue, edition, provenance kind and the actual evidence reference. A proof-preserving projection can inherit that occurrence within its declared scope. Keep the display or serialization of the origin separate. Test wrong edition, missing metadata, foreign series and a derived table before accepting a general correction. The survey constructor also uses a prefixed origin. That observation alone cannot establish failure of a survey route.

### 6.3. Frank RG separates source identity from scientific confidence

Each of the 14 positive captioned-matrix cases in `tests/domains_target/frank_rg/test_captioned_matrices.py` constructs a synthetic XLSX file. The examples normalize the filename suffix to XLSX even where the usual delivery name differs. File recognition, workbook decoding and table selection proceed. The interpreter returns `dataset` and `assessment`. The test expects the qualification `self_describing_matrix` and explicitly excludes `reviewed_layout`.

The output of `domains/frank_rg/methods/interpretation/cells.interpret` contains a typed source use including material identity, issue, layout and semantic fingerprint. `command.table.interpret` requires an identified dataset. In all 14 traces the expected series matched, but `SourceRequirement._matches` declined `self_describing_matrix` under identified attribution. The next validator failed by dependency. A required obligation then failed, and the operation reported `acceptance.coherent_outputs_missing` for the pair. The managed weekly case also reached the same first refusal before the missing dataset was accessed.

A positive control using exact supplied cell rules tied to the original bytes passed through `scenario.series.refresh` in `test_runtime_routes.py`. It read from the chosen file store and preserved a high-precision decimal. This limits the conclusion to a specific qualification path. It would be incorrect to describe Frank RG ingestion as universally unavailable.

Two defensible interpretations lead to different product decisions.

1. The source can be identified while its inferred layout has limited authority. Permit a native result with a visible limitation and demand stronger evidence before any use requiring a reviewed layout.
2. Identification for this particular output is intended to include independent layout review. Reject earlier, give a specific reason and change the advertised positive case.

A decisive check would use identical bytes and compare a self-describing matrix, an independently reviewed mapping and a deliberately conflicting caption. Ask separately for source inspection, native records and a reviewed analytical product. The intended answers form a decision table for those uses. Adding a token to a global list would silently decide more than this case warrants.

### 6.4. A successful transcription can fail before the reviewer decision is checked

In `tests/integration/space/test_anchored_readables.py` a local provider returns one block at confidence 9,400 against a threshold of 9,500. Generation reports a pending review. One route deliberately omits review to check refusal. Another supplies an accepted review to a named build. Both reach `operation.readables.open`. In both, `command.readables.open` receives the effective key `source_id` and declares only `use`. `prepare_parameters` calls `effective_parameters`, which rejects the extra key as `parameter.unknown` before the handler runs.

Across 108 standard commands this is the only definition with target binding enabled, a nonempty parameter schema and no `source_id` in that schema. This static filter is a warning. A real request still determines whether the extra parameter is present.

A local experiment added the existing typed `source_id` parameter contract only to this command at final parameter preparation. Both unchanged test functions passed, including review refusal, retained acceptance and reopening without a provider. The experiment establishes the specific mismatch. An implementation decision still has to choose whether bound context should travel separately from caller parameters or be declared explicitly. In either design the command must compare the claim, target, asset and actual material. Unknown caller fields should still be rejected.

### 6.5. How to preserve the earliest useful explanation

The failures in X3 and X4 share a secondary symptom and have different primary causes. `RunResult.require` raises one failure occurrence. `Execution._failed` records a state and a short code. `GoalResult.output` can raise a missing-port error when the caller tries to read a value the goal never delivered. A summary should preserve a link to the earliest actionable diagnostic for that dependency, alongside the failed obligation and unavailable output.

A minimal regression check should verify all three layers. The first refusal identifies the offending command or preparer and the violated condition. The scope explains which guarantee that refusal blocks. The caller sees the unavailable port and any still-valid sibling outputs. On independent simultaneous failures, retain each cause with its affected goals instead of picking one global first error.

## 7. Who owns a cross-source calculation

### 7.1. A ratio needs an explicit comparison before the arithmetic

The stationary office indicator asks for the number of eligible offices per 100,000 permanent residents in the same reporting territory on 1 January. A bank network can describe offices by the publisher's territorial labels. Population data can use the regional registry. A matching string and a matching year are insufficient to establish the common perimeter.

| ID | Choice | Current implementation | Consequence of changing it |
|---|---|---|---|
| O1 | Which office categories count on the date? | `shared/data/datasets/comparison.py`, `office_metric` and `required_office_metrics` | Before 1 April 2022 six stationary components are required. From that date three are required. Mobile categories stay outside the numerator. |
| O2 | Which observations can meet? | `sdk/space/comparison.py` validates members, builds or selects correspondence and filters population measures. Shared comparison verifies individual operands. | A different registry or cohort can change eligibility even if the labels agree. |
| O3 | Which quantitative rule applies? | `actions/catalog/neutral.py` binds the coupled calculation to `DENSITY_SIGNATURE` and the decimal arithmetic profile. | A new multiplier changes the indicator's method and unit. A different display precision need not change its value. |
| O4 | Who calculates? | `operation.comparison.prepare` supplies operands. `operation.calculate.ratio` selects the neutral target and `core.commands.calculations.calculate_ratio`. | The same arithmetic service can support other compatible indicators with different source requirements. |
| O5 | Who accepts a saved derivation? | `sdk/space/derivations._requalify` and `shared/data/datasets/comparison.verified_density_terms` | Recomputed proof, parent identities, components, scale and value must agree. Changing only a claimed result cannot establish an accepted fact. |
| O6 | Which output can appear in a report? | `actions/products/office_density.py` and `sdk/space/execution/density.py` | A primary integrated snapshot and a complete density derivation carry different claims. The former alone cannot satisfy the table request. |

### 7.2. An independent number and an integrated replay

The small arithmetic control supplies components 10, 15 and 5 with 150,000 residents. The expected value is `(10 + 15 + 5) × 100,000 / 150,000 = 20`. The direct and integrated fixtures give 20. The integrated row carries four distinct parent facts. A zero numerator remains zero. A zero population leads to a gap. Replacing a January stock with an annual mean or changing the population perimeter produces no usable operands in the negative cases.

The managed test `test_qualified_regional_density_both_routes_and_immutable_derivations` uses a different fixture. Three categories of 10 offices for Adygea meet an artificial January population table. The calculation from exact records and the calculation from a pinned integration agreed on the scope identity and the value, approximately 5,988.023952 per 100,000. The magnitude reflects test data only. Replacing just the requested perimeter with `alternative` in an additional run returned zero rows and a gap naming the three office roles and population. No synthetic zero replaced the absent match.

The fixture also established the following boundaries.

1. Reopening derived records preserved the numeric value and numerator of 30. A direct report and a report replayed from those records were byte-equal. The comparison with the integrated publication checked a snapshot reference, a date and transfer bytes. It did not assert equality of every report byte across all paths.
2. The derived snapshot had four linked parents. Replacing a value with 999, emptying its parent list or changing the scope proof caused separate refusals. Changing the stored parent data was detected on readback.
3. Changing the supplied `formula_revision` parameter produced a distinct derived snapshot while the original remained available. This demonstrates sensitivity to the declared basis. It does not show that a new formula was executed. A real formula-change test needs an input on which the old and new equations differ.

### 7.3. What to generalize

**Proposed.** Keep publisher labels and classification history under the relevant domain. A cross-source definition should select dated components, denominator, perimeter compatibility, loss policy and arithmetic signature. Common facilities should support exact coordinate matching, cardinality checks, calculation, proof construction and storage. The records adapter should supply source observations. The integrated adapter should supply the same required facts and expose conflicts, gaps and parent links.

There are two reasons to keep an independent arithmetic check at derivation. It can detect corrupted values and prevent a method from certifying its own output. There is also a maintenance cost. The multiplier 100,000 appears in the shared signature and the verification calculation. A future ratio must specify which constants are shared scientific inputs and which calculations are independently implemented checks. A useful test changes the multiplier under a new definition, verifies a hand-computed value and rejects an old proof presented as the new definition.

The integrated store adds value when several releases, conflicts, saved mappings, repeated queries or independently pinned derivations matter. The successful direct path shows that a mandatory integration step would add work to a simple exact comparison. A second coupled indicator with a different period basis is the test of whether the proposed split generalizes.

## 8. What changed when four books acquired a common country series

### 8.1. Cost is a vector of affected decisions

The comparisons below use each commit against its first parent. “Other” includes documentation, project metadata and the package initializer. Path counts include new initializers and tests. The last column identifies the reason to inspect a change. It is an interpretation of the diff and the required behavior, with no claim about author intent.

| ID and commit | Actions | Domains | SDK | Shared | Tests | Other | Total | Reason to inspect |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| H1 `9be80a5` | 23 | 3 | 3 | 0 | 3 | 0 | 32 | Add an independently callable economic cascade and preserve a diagnostic route |
| H2 `aab50f6` | 9 | 1 | 5 | 0 | 7 | 3 | 25 | Connect managed records and enforce verified inputs across more than one entrance |
| H3 `267f774` | 8 | 1 | 1 | 0 | 3 | 2 | 15 | Reuse country observations across two scenarios |
| H4 `48fc6e8` | 0 | 1 | 0 | 0 | 1 | 1 | 3 | Correct a publisher-specific municipal hierarchy |
| H5 `f4c2ea3` | 0 | 1 | 0 | 0 | 1 | 0 | 2 | Preserve authored alignment while inheriting standard selectors |

A large file count can reflect independent guarantees. A small one can reach 40 workbook series. For planning, record separately the scientific rule, dependent products, action and target registrations, public contract changes, proof checks and operational effects. A numerical score would conceal which agreement needs attention.

### 8.2. H1 introduced two independently useful projections

**Requirement reconstructed from the intended behavior.** Supply a selected set of records without contacting publishers, build three regional workbooks and one national workbook, allow inspection of either scenario, and prevent an incomplete or mixed edition from being installed by accident. The initial solution placed the macro step first. It returned proof of the selected records identity for the regional step. The initial integration test explicitly asserted that order.

| ID | What the first change did | Required by the outcome | Cost attributable to this design |
|---|---|---|---|
| H1a | Pinned records, a reporting horizon, a knowledge cut, byte digests and a regional and national emitter | A reproducible common selection and separate reporting promises | Passing a proof from the first output serialized the scenarios. Shared input identity alone could have been checked before both. |
| H1b | Added two commands, two operations, two production scenario paths and a cascade. The prior regional purpose received a pilot name. | The compositions make independently callable results possible. | Four manifest edits, a transition edit, packaging and forwarding declarations reflect the chosen registration scheme. Several paths are package initializers. The number of paths is sensitive to how declarations are grouped. |
| H1c | Added product machinery and adapted regional workbooks. Defined national Rosstat captions and accepted further KEP heading variants. | A national measure needs meaning, frequency and display rules. | Recognition of new headings is a separable source improvement. It should be tested independently from cascade order. |
| H1d | Added `sdk/economic_marts.py` and moved the analytical machine descriptor and pilot caller to `scenario.regional_mart.pilot` | Callers need an unambiguous product and publication decision. | Repurposing the old scenario identifier caused coordinated caller edits. Choosing distinct purposes at the outset would have avoided that particular ambiguity. |
| H1e | Updated catalogue, transition and economic integration tests | Names, admissible inputs, output equality, refusal and publication require evidence. | Asserting order directly protects an implementation detail unless a real data dependency requires it. |

The 23 action paths divide into three under cascades, four under commands, five under operations, five under scenarios and six under products. H1's test used a national release and a regional SME observation. It established a common snapshot, standalone macro parity, refused ordinary publication of an incomplete set and checked the four-file installation under explicit partial permission. It did not establish the later country-data dependency.

H2 matters because a folder of selected CSVs and a managed records group present different evidence. `pin_space_records` examines retained metadata, rejects a partial period selection, checks the group and carries its descriptor into a sealed snapshot. A plain `pin_records` caller supplies issue, availability and files explicitly. The same product consumes both after admission. Their upstream guarantees differ.

### 8.3. H3 reversed the dependency for a substantive reason

A national reader should see an existing numeric country observation even when that observation was first resolved for a regional report. Summing subjects can double-count overlapping territories or invent a missing Russia total. Reopening the regional workbook would also lose information about gaps, source coordinates, native units and calculated periods.

The earlier planning estimate of 78 additions to 40 national indicators described one data selection. The implementation uses a conditional set. At this revision `sheets_for` exposes 93 regional metric identities in the default union, with 92 monthly, 90 quarterly and 91 annual sheets. Ninety identities apply to all three plans and three occur in just one plan each. The native national catalogue depends on the selected sources. Regional candidates enter the national book only when at least one eligible displayed frequency supplies a numeric country value. A fixed count of 118 would be a poor general acceptance test.

| ID | Change in H3 | Semantic necessity | What the structure added |
|---|---|---|---|
| H3a | `cascade.marts.build` now calls regional first. The macro command accepts `regional_snapshot`, `regional_audit` and `regional_evidence`. | Macro now consumes resolved regional observations. | Three optional ports encode one logical group. The runtime has to check all-or-none presence and matching identity. |
| H3b | `runtime._country` checks the snapshot, horizon, cut and ledger digests, or computes regional evidence with `include_books=False`. | Standalone and cascade use must agree on country selection. | The macro path knows how to obtain a regional matrix even though its consumer needs only evidence. |
| H3c | `country.project` reconciles sources and gaps, validates intervals and lineage, preserves actual zeros and scales values. | The transferred quantity must retain its method and basis. | The reader depends on compressed JSON lines, field names and internal regional helpers. A format-only edit can require changes at both ends. |
| H3d | `catalogue._policy` assigns groups, frequency roles and common captions. `national._merge` checks collisions and builds a single row plan. | Row membership, unit and order are visible promises. | A family name and a flow caption can become prerequisites even for a sheet with no eventual country values. |
| H3e | `snapshot.validate` includes the country policy. `publish_marts` checks country evidence and the national layout. | Different evidence or layouts must remain distinguishable. | A single snapshot digest mixes source selection and product description. Some purely presentational edits can invalidate that aggregate identity. |

The six product paths changed in H3 cover catalogue, country selection, regional generation, national generation, runtime and snapshot. One command and one cascade changed. Operations and scenarios already derive their exposed ports from the lower definitions. They required no source edit, although the effective interface changed. A review restricted to the changed files would miss that fact.

### 8.4. What the current cascade actually shares

```mermaid
flowchart TD
    S["Pinned records and reporting cut"] --> R["Regional matrix and resolved periods"]
    R --> B["Three regional workbooks"]
    R --> E["Observations, gaps and audit"]
    E --> C["Verified country values"]
    S --> N["Native national values"]
    C --> L["One national row plan"]
    N --> L
    L --> M["National workbook"]
    B --> V["Verify the four-book edition"]
    M --> V
    E --> V
    V --> W["Publish to a new directory when permitted"]
```

This is a diagram of dependencies. The implemented cascade waits for the regional scenario, which also renders its three books. The country decision depends on the ledger. It has no mathematical dependence on Excel formatting. A future plan could let national and regional rendering proceed independently after the ledger is ready. That change would need a resource budget and evidence that added parallelism improves elapsed time without duplicating matrix work or increasing peak memory excessively.

On a one-row national 1-YUR fixture, the cascade made two backend calls, `command.marts.regional` and `command.marts.macro`. Regional rendering was entered once with books enabled. Standalone macro made one backend call and entered regional rendering once with books disabled. No call to `CommandContext.provider` occurred in these runs. Regional processing still created temporary files. A count of provider calls is not a storage audit.

### 8.5. Changing one cell exposed three independent contracts

The prepared input used one `fns.1yur` wide row for Russia, issue and availability 1 January 2020, closed horizon December 2019 and cut 23 December 2026. A second national count stayed at 500. Only `le_ceased_bankruptcy_liquidation__all` changed. The tests compared each standalone macro result with its corresponding cascade.

| ID | Variable value | Country rows in national layout | Standalone and cascade workbook bytes | Macro complete and missing | Paired with regional output from the zero case |
|---|---|---:|---|---|---|
| M0 | 0 | 2 | Equal | True, 0 | Four files installed with explicit partial permission |
| M1 | Empty field | 1 | Equal | True, 0 | Rejected for mismatched evidence |
| M2 | 9 | 2 | Equal | True, 0 | Rejected for mismatched evidence |

The variable row disappears in M1 because it has no visible number in any frequency. The unaffected country row remains. The macro completeness flag is true even after the set of expected rows shrinks. It answers a question about the admitted layout. If a reader expects every indicator present last month, that reader needs a separate stable coverage requirement and an explicit list of departures. The country audit already records exclusions.

Mixing two independent invocations on the same evidence succeeded. Mixing the zero-case regional result with either differently sourced national output failed. The observed condition is agreement of supplied evidence and edition checks. It is weaker than an assertion that both objects were emitted by one process. A same-attempt requirement would need an explicit additional identifier and a user reason.

A further control added the national KEP test data for 2026 while keeping the horizon at December 2019. `national.project` rejected the selection with “No national records in scope.” before merging the valid country contribution. The public action raised `internal.error` in this experiment. A profile that requires at least one in-scope national figure whenever a native family is selected can justify refusal. A profile allowing independent contributions might instead retain the country rows and qualify the empty family. Either choice deserves a specific public diagnostic.

### 8.6. Three optional inputs turn out to be one choice

The zero case M0 provides three valid inputs for `command.marts.macro`. Hold the packed records fixed. Independently include or omit the regional snapshot, audit and evidence, using their values from the same regional result. Compare `StrategyBox.prepare` with actual invocation of that command. Bits below stand for presence in the order snapshot, audit, evidence.

| ID | Presence | Preparation | Invocation | Interpretation |
|---|---|---|---|---|
| I1 | `000` | Accepted | Succeeded, identical national workbook bytes to the cascade | The command can obtain the regional observations on its own. |
| I2 | `001`, `010`, `100` | All three accepted | Three failures with `internal.error` | Each individual input is insufficient. |
| I3 | `011`, `101`, `110` | All three accepted | Three failures with `internal.error` | No pair suffices either. |
| I4 | `111` | Accepted | Succeeded, identical national workbook bytes to the cascade | The complete matched group can be supplied. |

This is a difference between the expressiveness of preparation and a condition enforced later by `runtime._country`. The six incomplete combinations are knowable from port presence before reading a workbook. The digest and date checks still require actual values. A grouped constraint could diagnose the six cases early while leaving those checks in place. The result applies to this direct command. The registered cascade already forwards the three together.

A separate change touched only the title of `credit.corp.debt.total` in the country policy used by `snapshot.validate`. The FNS-only M0 selection contained no such metric. The snapshot identity changed, while the actual national row layout and workbook bytes stayed identical. This isolates what contributes to the identity. It makes no claim that a cache actually missed or that a parser ran again. If identities are separated later, retain an overall release identity capable of rejecting mismatched evidence.

### 8.7. Two smaller changes limit the inference

**H4, a local change.** Rosstat municipality headings with spelling variants could attach the town of Nevel to the previous district. The change adjusted classification and hierarchy handling in `domains/rosstat/methods/population/values.py`. Its synthetic regression checks that Nevel is qualified under its own printed district, keeps several locality categories distinct and leaves an ambiguous label unknown. That test passed. The full publisher corpus was unavailable. The change did not require a new action, SDK option or generic geography rule.

**H5, a small edit with broad reach.** `domains/cbr/common/service.declare` stopped replacing the authored alignment specification merely to supply the standard selectors. The common schema already supplied them. All three workbook activation tests passed, including binding checks for alignment and standardization across 40 books and rejection of a scalar language selector. X2 still failed. Parameter binding and acceptance of a real table measure different properties.

These cases suggest a practical priority. Eliminate redundant authoring of a decision before reducing the number of files that expose it. Preserve independent tests where they guard different claims.

## 9. How far a result can travel

### 9.1. A stored worksheet can support one use and fail another

The regional period adapter provides an important control for X2. In `test_all_64_positions_preserve_values_gaps_and_periods_after_restart`, 17 synthetic workbook inputs produced 73 retained records with zero retained originals. The test deleted the workbook files. After restart the adapter selected 64 references without opening their bodies. It opened each selected reference exactly once during evaluation. There were 55 native worksheets and nine industry derivations. The compared values, gaps and periods agreed across workbook, in-memory and reopened entrances.

The companion correction test changed the latest worksheet so that controls remained pending. Implicit selection then found no eligible worksheet. An explicit prior snapshot still admitted the earlier edition. Mixing that edition with the newer original was refused. These are three meaningful answers to three requests.

The period adapter knows how to use these records. The alignment entrance in X2 requires an additional source property. A blanket statement that worksheet storage or reopening is broken would be false. Equally, a successful period comparison gives no assurance that every alignment input satisfies its own source contract. The comparison shares the period algorithm across entrances. It is strong evidence for preservation and limited evidence for the economic correctness of the algorithm itself.

### 9.2. A reporting date does not establish historical availability

`ForecastWorkspace.load_facts` in `sdk/forecasting` delegates admission to `forecasting/facts.py`. The caller supplies an accepted-use reference, bounded reader, cutoff and selections. The logic checks the referenced dataset and its identity, period eligibility, unambiguous row matching, unit and magnitude. The forecast document subsequently owns scenarios, editing rights, rules and revision identity.

The executed lending fixture admitted corporate and retail values of 100 and 50 million rubles for 2026. A cutoff of 30 December failed. A cutoff of 31 December admitted the values. Entering 110 and 125 million for corporate lending in 2027 implied growth of 10% and 25% in two scenarios. Entering retail growth of 7.5% and 15% yielded 53.75 and 57.5 million. Those four numbers can be checked by hand. Reopening the sealed revision reproduced the cells and note. Separate checks rejected a stale draft write and admitted only one of two concurrent changes against the same expected version.

An extra control held the observation at 100 million and added `available_on = 2027-01-15` to its row. With the same acceptance fixture the 2026 year-end cutoff returned 100,000,000. The preceding day still failed. The loader does not infer a general release calendar from an arbitrary extra column. The fixture commits a value under a test producer. It cannot establish that an official publication path would admit that observation as known in December.

This matters because the economic snapshot validator checks supplied availability against the as-of date and dated issues against availability. Managed input can add checks on stored knowledge times. A product can impose stricter conditions than a generic accepted value provides.

| ID | User question | Minimum supporting evidence | Decisive test |
|---|---|---|---|
| T1 | What is the best restatement of 2026 today? | Admitted revision, observation period and applicable method | A later correction can change a new report while preserving the previous edition. |
| T2 | What might the analyst have forecast on 31 December 2026? | T1 plus evidence of availability by the cutoff for every selected input and revision | Publish in January, backdate the observation to December and try the historical entrance. Refuse or mark an unverifiable date explicitly. |
| T3 | Can the exact earlier forecast be reopened? | Sealed document, pinned facts, rule identity and scenario state | Change the source and draft independently. Reopen the original revision and compare its values and references. |

A T3 pass provides reproducibility even if the original user supplied late information. T2 requires a separate assurance. The unresolved choice is whether T2 belongs to a dedicated selector before fact admission or to mandatory forecast admission itself. A caller that starts with an arbitrary accepted reference can bypass a selector. A general historical guarantee would therefore have to survive that entrance as well.

### 9.3. Making four files visible is a second decision

The local economic interface in `sdk/economic_marts.py` exposes three separable commitments.

1. `pin_records` or `pin_space_records` freezes selected input and checks its representation. The first caller owns the truth of the dates it supplies. The second can also consult existing space descriptors.
2. `build_marts` validates the selection, runs with HTTP disabled and provider discovery off, and checks the output names and snapshot identity. The caller can inspect a partial result. A single scenario is a legitimate result here.
3. `publish_marts` requires both results and a new destination under `wiki`. It checks the expected sets of one and three files, audit identities, regional evidence digests, national layout digest and workbook bytes. Explicit partial permission affects the completeness gate. The evidence and byte checks still apply.

The function writes the four files into a temporary directory next to the destination, reads the bytes back, checks the destination again and renames the staged directory. It returns paths. The returned in-memory audits are outside that four-file write. A user who needs to explain a cell after the process ends therefore needs a retained audit or an independently recoverable reference. This code alone establishes neither preservation of that explanation nor replacement of a previous directory nor a general guarantee for remote destinations.

The regional assessment in `actions/products/regional_mart/periods/qualification.py` also considers required targets and coverage. Its publication decision has its own treatment of partial results. A consumer promising a stable four-book release has to specify which product assessment it accepts and where the supporting evidence will live.

### 9.4. Recovery depends on the recipient

`test_recover_after_recipient_commit` terminated a child with exit code 47 after the simulated recipient had recorded delivery. The visible latest selection changed. Resumption used the saved plan and the recipient's lookup for the original keys. Single and ZIP modes issued zero new writes. In the three-member set only ordinal 2 still needed a write. Repeating recovery left those write counts unchanged.

A local retry counter would have given the same answer for a failed send and a lost acknowledgment. The recipient distinguished them. This is a reason for keeping physical delivery capabilities and their evidence specific to the destination. For a recipient with no reliable lookup, an indeterminate outcome may be the only defensible answer. The fixture provides no assurance about arbitrary external services.

### 9.5. A client sees a projection

The machine tests preserved `1.000000000000000001` as an exact decimal string, described a three-byte payload without returning its body, bounded a long collection and refused an unrecognized handler field. The progress test observed an active operation and a finished state, retrieved the value while allowed and retained the final progress view. These checks cover representation, controls and lifetime. They do not measure an actual client deployment.

A client can offer a shorter selection list or a more useful progress display. The authoritative check of a selected source, a data-space write, a projection's completeness and a transfer's receipt each stays with the component able to establish it. A useful client should preserve enough information to tell the user which of those things happened and how to obtain the retained evidence when the projected body is abbreviated.

## 10. How to estimate a proposed change

### 10.1. Start with the difference a user will observe

“Add a sheet” has at least two meanings. A publisher can supply new evidence or a product can present a new view of existing evidence. “New input” can mean another transport, another encoding of the same observations or a different class of evidence. Estimate them separately. The table gives a first inspection order and a limit to the proposed edits. The examples below are design exercises except where a local control is identified.

| ID | Change and rule to author | Registration and execution to inspect | Evidence to add | Description and public interface | Expected stable parts |
|---|---|---|---|---|---|
| C1 | Output worksheet from an existing metric or related observation. Set scope, display basis and period rule. | Domain display vocabulary, regional profile, period inputs and evidence, country admission and layout | Opening and closing dates, missing versus zero, totals, parity of standalone and cascade, national exclusion if applicable | Revise the workbook specification and example. A new named selector is needed only if authoring a new choice. | Source parser, provider and ordinary action signatures |
| C2 | Additional published worksheet. Establish its meaning and relation to existing roles. | Workbook declaration, extraction candidates, method, controls, profile, target selectors and qualified uses | Unknown and duplicate headings, distinct editions, identity, replay and correction | Publish the selectable role and limits. Extend a public enumeration if the user can request it. | Existing presentation and unrelated worksheet roles |
| C3 | New series using familiar XLSX. Author release selection, semantics and controls. | Target catalogue, feed or asset, placement, method binding and optional managed service | One valid release, conflicting candidate, amended issue, direct and cold access, unavailable operation | Series entry, dated example, error and coverage meaning. New target or feed ID is observable. | Existing workbook decoder, common runner and standard operation vocabulary when contracts match |
| C4 | New encoding of the same table. Define decoding, physical limits and source coordinates. | Format dispatch, native format declarations, evidence types, decoder and capabilities | Wrong format, corrupt input, limits, same observations from two formats, anchored replay | Document the accepted format and dependency. Expand the input contract if callers can supply it. | Economic interpretation, calendar rules, calculations and output layout |
| C5 | New kind of evidence. Decide what can establish and consume it. | Role, input and output contracts, admissible transitions, evidence storage and projection | Unsupported promotion, denied provider, missing review, lost reference and exact replay | Define the assurance, capability and lifetime at the public entrance. An independently callable promise may warrant a new action. | Existing routes which require no new evidence |
| C6 | New read-only consumer of an existing result | Public descriptor, request adapter, permitted projections and result lifetime | Exact decimals, unknown control, bounded payload, expiry, partial result and replay | A worked request, response and limitation. Extend the public projection only for missing information. | Publisher rules, action selection semantics and accepted facts |
| C7 | Consumer that also writes to a new destination | C6 plus provider grants, effect identity, receipt, lookup, outcome and recovery | Lost acknowledgment, duplicate request, changed latest selection, denied capability | Describe authorization, uncertain outcomes and retry behavior. A destination capability becomes public. | Data derivation and the product's membership decision |

### 10.2. C1 and C2 diverge before any workbook is written

**C1.** Suppose a second corporate balance measure is already available in regional inputs. Identify its series and field, choose a stock rule, check the scale in `shared/data/indicator.Sheet`, select applicable frequencies in `regional_mart/periods/catalog._catalog` and ensure that the inputs bind the right measure. Check coverage, country policy and the audit. Adding a display declaration alone can produce an empty sheet if no code supplies the value. A second presentation of the very same metric also needs a decision about identity, since the national policy matches metric IDs across plans.

A controlled variation copied the descriptor for `credit.corp.debt.total`, changed name and title, and made it visible in every call to `sheets_for` used by `economic_marts/catalogue._policy`. The following results are about policy construction only.

| ID | New key | Rule | Result | Dependency exposed |
|---|---|---|---|---|
| L1 | `credit.corp.extra` | `END` | Policy grew from 93 to 94 entries | Existing family and unit conventions sufficed for this stage. |
| L2 | `local.extra` | `END` | `KeyError` for `local` | `_family` and `_GROUPS` require national grouping even before any row has been selected. |
| L3 | `credit.corp.extra` | `SUM` | `KeyError` for the new metric | A flow needs the common title in `domains/cbr/common/national_display.FLOW_TITLES`. |

The module builds `COUNTRY_POLICY` on import. The experiment called the same builder in isolation. It did not import a modified package, render a workbook, establish a new supply of observations or validate the scientific sense of summing a balance. L3 deliberately changes just one variable. The catalogue also checks consistency of units, scale, publisher, rule and targets across frequencies.

A useful design would make the relationship explicit for each output measure. A regional-only measure can be excluded for a stated reason. An eligible national measure requires a group, common title, basis and frequency mapping. An unclassified measure should fail a focused catalogue check with its ID. This allows strict checks without forcing incidental knowledge of the naming convention on each new publisher.

**C2.** For a new source worksheet, begin with `domains/cbr/common/workbooks.py`, `indicators.py` and `service.py`. Check the printed role, label candidates, units, reporting date, compatible layouts and required controls. Determine whether the role is native or requires a derivation. An overdue role can cause a share to be offered. An industry layout can also expose calculated tables. Review `calculated_tables`, `profiles` and `alignment_scope` before extending the list of roles.

Use the actual `native_tables`, `project` and `verify` path. Request the new role and an existing sibling in one run. Compare identities and coverage to separate calls. Delete the original in an isolated test space, reopen by reference and run the first intended consumer, including alignment if claimed. Refuse an edition with conflicting roles or an ambiguous heading. Only a separate decision to place the resulting measure in one of the books leads to C1.

### 10.3. C3 separates a new series from a new publisher

For another book issued under an existing publisher, inspect five obligations in order.

1. **Identity and acquisition.** Define the series, owning collection and asset or feed, issue convention, amendment policy and placement. Compile the catalogue. Confirm that each publication has a legal placement, that slots remain unique and that sibling series are still discoverable.
2. **Interpretation.** Author the semantic rules and bind supported commands, applicability and settings. Reuse an existing locator only if it can interpret the supplied schema and preserve required coordinates. Reject layouts outside that scope with a source-specific explanation.
3. **Managed access.** If the series promises named worksheet goals, supply the relevant service behavior for discovery, dependency planning, extraction, projection and reuse. A direct decoder can work before that surface exists. Test both separately.
4. **Comparison and retention.** Specify the resulting record profile, controls, unit, calendar and any reference edition. Verify one publisher fact independently of the parser. Test a new issue, an amended issue, a missing dependency and cold reuse with the publisher unavailable.
5. **Use and communication.** State which operations actually accept the output, show one request and one refusal, and decide explicitly whether to include it in a calculation or product. A series can be useful with no workbook consumer.

A genuinely new publisher also needs an owner reachable from `actions/catalog/domains.DOMAINS` and its own rules for source identity, collection and placement. A familiar extension says little about captions, revisions, historical coverage or statistical meaning. If the same target must be added by name to multiple general SDK switches, record the missing service capability before repeating those switches. A new HTTP source with an existing access contract should have no reason to change arithmetic or forecast storage.

### 10.4. C4 and C5 test where generalization stops

Consider a publisher supplying the same observations in a columnar encoding. Check `actions/operations/records/extraction/_representations.py` for recognition and routing, `_extraction.py` for selection, `actions/operations/_builders.py` for advertised native formats and `actions/commands/_contracts.PHYSICAL` for allowed evidence types. A new decoder in `core/formats` can use an existing evidence representation if it preserves physical coordinates, exact values, nulls and budget information. Inspect the provider route when decoding requires an optional service. Declare only supported entrances in the catalogue. Compare source coordinates as well as economic values across two encodings, allowing different byte identities.

If a new delivery channel supplies identical bytes, the change may stop at acquisition, receipt and permissions. If a reviewed transcription is required, the change goes further. The method must explain what the proposed reading means. The contract must distinguish the proposal from an accepted reading, preserve the original anchor and specify any required reviewer evidence. X4 shows why reopening matters even when creation works. A format name alone provides no reason to add another data stage.

The minimum discriminating example is one ambiguous cell. Send it first as native evidence and then through an approximate reader. If an ordinary decoder can silently promote the second result to the same usable claim, the evidence contract is too weak. If a lossless encoding requires a new review procedure solely because of its extension, the distinction is too broad.

### 10.5. C6 and C7 separate consumption from effects

For a read-only consumer, send one identical resolved request through the reference entrance and the new adapter. Compare selected editions, values, missing reasons, policy, run outcome and retrievable evidence. Compare after reopening if persistence was promised. Allow different labels and progress granularity. If the adapter cannot express an existing qualifier, extend the descriptor or reject that request. Never silently choose the latest edition to make the view easier to display.

A consumer asking for delivery adds C7. Reuse the same admitted result, then test permission and recipient behavior independently. An aborted delivery should leave a reproducible answer to “which result was being sent?” even when the answer to “did it arrive?” is unknown. A new user interface supplies no independent reason to duplicate a source method or a result store.

For any of C1–C7, an estimate is useful when it names the changed decision, the registrations required to expose it, the first affected consumer, the negative check and the public promise that changes. Compare that estimate with the eventual diff. Unexpected edits provide better evidence of misplaced responsibility than raw file counts alone.

## 11. A candidate model and tests that could disprove it

### 11.1. Assign one author to each rule and make every use explicit

The proposed unit of reuse is an identified value together with the evidence needed for a particular use. A value can be shared by two consumers with different requirements. It can meet both, meet one or meet neither. This is already visible in worksheets, approvals, regional evidence and forecast facts. A single status attached to a file cannot encode those differences.

A practical division of responsibility follows. The rows describe decisions that can coexist in today's packages. No new top-level package, universal runtime object or mandatory store follows from this proposal.

| ID | Owner of a rule | Inputs it is entitled to interpret | Answer it supplies | What a different owner must be able to check |
|---|---|---|---|---|
| P1 | Publisher domain | Specific releases, source coordinates, roles, dates, amendments and controls | “This observation means this, under these conditions.” | Source occurrence, extraction basis, native unit, unresolved controls and evidence reference |
| P2 | Statistical method, in the domain or a coupled definition | Required observations, reference editions, calendar, perimeter and unit policies | “These observations can be compared or transformed this way.” | Admissibility, operand identities, exact conversion, gaps and method basis |
| P3 | Standard action contract | Target kind, allowed inputs, evidence requirements, declared alternatives, requested effects | “This request is legal and these outcomes would fulfill it.” | Bound parameters, admissible ports, obligations, required specializations and scope |
| P4 | Space and common planner, with different inputs | Space reports factual inventory and permissions. Common planner receives admissible alternatives and costs. | “These inputs are available and this is the selected work.” | Pins, excluded alternatives, common evidence, read limits, sharing key and reason for fallback |
| P5 | Executor and scoped providers | Bound work, current grants, resources, cancellation, live values and effect receipts | “This attempt ran under these conditions and these outputs passed.” | Earliest refusal, actual accepted uses, partial work, cleanup and evidence of each requested effect |
| P6 | Analytical consumer, including a product or forecast | A named use of the admitted values plus the consumer's own scope and policy | “This is the answer, its coverage and its permitted use.” | Expected population, actual membership, missing reasons, as-of basis, revision or release identity |
| P7 | Retention and delivery | Explicitly selected values or release, destination and recovery policy | “These exact objects can be reopened or were received.” | Persistent reference, membership, bytes, destination state and unresolved delivery |
| P8 | SDK entrance or client | Intent, capabilities, public controls and previously established results | “This is what was requested, achieved and still available.” | Faithful projection of P1–P7, explicit omissions and no expansion of authority |

`shared` supplies value types, exact arithmetic and reusable checks across these decisions. Its useful test is substitution. Can the facility check a different publisher's contract by receiving a different rule as data? Where it embeds a reclassification date, metric prefix or language-specific unit list, give the relevant domain or product responsibility for that policy. The generic machinery can remain shared. A pure cross-source definition may legitimately be shared by multiple adapters, provided the author of its economic meaning remains clear.

The SDK needs a similarly precise division. Public argument handling and projection belong at the entrance. A managed application needs live inventory, binding, cancellation and retention. That responsibility can stay close to the data space. A rule that changes eligibility solely because of an indicator's publisher belongs with the domain or coupled method. A solver operating only on declared alternatives should give the same answer wherever it is called with the same constraints. This distinguishes three possible improvements without a package-wide move.

### 11.2. What must survive a handoff

The following compact questions specify the evidence a consumer should request. They can usually be answered by existing references, receipts, descriptors and audits. A consumer that only needs the answer to one question should not have to load every workbook or replay every provider.

| ID | Question | Example of evidence | Invalid shortcut |
|---|---|---|---|
| Q1 | What was observed? | Source, issue, edition, coordinate, native quantity and an anchored occurrence | Treat a formatted origin label as the entire admission proof. |
| Q2 | What was established? | Named property, method, reference basis, achieved scope and limitations | Infer reviewed layout from identified bytes. |
| Q3 | What did the consumer require? | Requested series and members, cutoff, period, review and comparison requirements | Derive the expected set only from the rows that happened to arrive. |
| Q4 | What happened in this attempt? | Attempt and scope, first refusal, accepted outputs and effect state | Infer complete statistics from successful execution. |
| Q5 | What can be reproduced later? | Exact retained inputs, derivation and release references, exclusions, revision or destination receipt | Assume a visible file or an expired progress view carries its own explanation. |

For a concrete example take the SME count of 13,169. Q1 identifies M04 and the November issue. Q2 records the territory basis and December comparison boundary. Q3 gives the regional reporting date of 30 November and the requested category. Q4 separates a returned dataset from a successful write. Q5 distinguishes a retained observation from an installed edition. A worksheet label and its displayed number answer only part of Q3. The same trace can explain why a corrected reference requires reconsideration even when the displayed count is unchanged.

### 11.3. Recompute only what the changed assumption can affect

A proposed strategy is to distinguish selection, interpretation, analytical use, presentation and delivery when deciding what to repeat. It is safe only when the dependency is known. A coarse rebuild remains justified when the implementation cannot prove independence. H3's combined snapshot digest is a concrete example of that limitation.

| ID | Controlled change | Work that must be reconsidered | Work potentially reusable | Check before claiming a saving |
|---|---|---|---|---|
| R1 | Same issue, corrected source bytes | Edition, affected interpretations, dependent facts and products | Previously pinned edition and unrelated inputs | Implicit latest selection respects pending controls. Old pinned result remains reproducible. |
| R2 | Same FNS rows, changed territory reference | Territory and comparable properties and consumers requiring them | Exact native extraction if independent of the mapping | Changed receipt and identity, equal raw cells, correct replay and no stale join |
| R3 | Same evidence, change country caption or group | Layout, affected workbook and release audit | Previously resolved economic observations | Distinguish a cosmetic caption from a changed unit, population or reporting rule. Compare cell semantics and file identities separately. |
| R4 | Same underlying values, new historical cutoff | Eligibility of every relevant edition and its dependencies | Physical reads or native facts whose source identity still matches | Include one later correction and one release with unknown availability. |
| R5 | Same accepted edition, lost delivery acknowledgment | Receipt lookup and any provably missing writes | Original pinned selection, arithmetic and rendering | Change latest membership before recovery and verify the actual keys sent. |
| R6 | Two goals, different allowed reads or obligations | Feasibility and sharing of specific work, then each independent outcome | Common work only under a compatible policy and context | Deny one read, cancel one goal or fail one write. Compare both goal outcomes to independent runs. |

A shared computation can reduce physical work while increasing memory or coupling cancellation. A fair comparison records the same requested results and permissions, then counts fetches, decodes, matrix builds, bytes, writes and retries. Measure elapsed time and peak memory separately on cold and warm runs with bounded concurrency. Report omissions and altered refusal behavior before any performance gain. The FNS experiment measures the first kind of saving. It has no evidence about the optimum scheduler.

### 11.4. Where a different design could win

| ID | Explanation A | Explanation B | Discriminating check and consequence |
|---|---|---|---|
| U1 | SDK dependencies reflect legitimate stateful application work. | Source decisions have leaked into an adapter. | Freeze inventory, permissions and intent. Change only the caller. A changed scientific result locates a rule to extract. A changed display alone is expected. |
| U2 | Several checks independently defend different uses. | Two components author incompatible meanings of one field. | Pass X2's same object through source verification and alignment. Vary only origin serialization, then vary the actual edition. Preserve the refusal of foreign evidence and eliminate sensitivity to equivalent encodings. |
| U3 | Three independently optional regional inputs aid flexible invocation. | They encode one indivisible witness. | Only two of eight presence combinations executed in section 8.6. Favor a grouped constraint. Keep independent checks for inconsistent digests and dates within the full group. |
| U4 | A book is complete for the selected population. | A book promises a stable reference list over time. | Compare M1 with the zero case and a previously published expected list. Keep both assessments if both questions matter. |
| U5 | One combined identity makes release checks easier to reason about. | It can cause avoidable re-extraction after a layout change. | Section 8.6 establishes sensitivity to an unused caption. Trace actual reuse and test cross-edition rejection before splitting identities. |
| U6 | Central generation would prevent repeated cataloguing errors. | Explicit registrations express distinct permissions or user purposes. | Add a standard series and log repeated facts. Derive identical lists from their declaration. Retain separately justified admission and delivery choices. |
| U7 | Scheduling both renderers earlier reduces elapsed time. | The second renderer contends for memory or duplicates the regional matrix. | Compare the existing schedule with two consumers of one frozen ledger under fixed memory and I/O limits, including cancellation and an incomplete regional result. |

Two extreme designs are poorly supported by the evidence. Requiring every consumer to use the same persistent integration would add a dependency to working direct paths. Allowing every consumer to implement its own domain interpretation would recreate the disagreements seen in X2 and X3. A common contract with multiple admissible entrances is a stronger candidate. Two entrances can legitimately produce different answers when they promise different cutoffs, coverage or retention. The difference must be expressible in their inputs and observable in their outcomes.

### 11.5. Order of verification before structural change

1. **Establish compatibility at the first consumer.** Preserve X1–X4 as distinct reproductions. Check the effective parameter set at binding and invocation. Separate occurrence identity from layout confidence. Require a positive and a negative use for each changed source contract.
2. **Expose the actual request and outcome.** Compare direct and managed entrances with fixed source bytes and explicit read policy. Include a lost output group, a pending correction and a refused effect. Preserve the first diagnostic through the outer result.
3. **Test two changes with different owners.** Try a new native worksheet without a product edit and a new display measure without modifying extraction. Check all affected descriptors and the first downstream consumer. Record unexpected edits to the SDK, shared values and product catalogues.
4. **Only then factor repeated decisions.** Start with a duplicated rule whose independent copies have demonstrably disagreed. Keep a check that can fail if the shared rule itself is wrong. Repeat on a second publisher before promoting a pattern to general infrastructure.
5. **Measure execution costs on equivalent requests.** Retain the simpler path when the proposed change saves neither measurable work nor predictable future edits. Preserve explicit recovery and publication evidence even when a shorter path would make a successful demonstration faster.

The proposal would lose support if ordinary new series repeatedly needed unique execution semantics, if genuinely independent consumers always required incompatible value representations, or if maintaining explicit evidence cost more than recomputing it under the same required guarantees. Those observations would favor narrower families of contracts. The same decision map would still identify which rule each family should own.

## 12. Reproduction and evidence limits

### 12.1. Static, dynamic and historical counts

At `ba5fe9512f6d78f48f1302aa0f62aec7d4f9cb1c`, enumerate every `*.py` below `src/stratbox`, including initializers. Parse each with Python's `ast`. Resolve relative `ImportFrom` nodes against the containing package with `importlib.util.resolve_name`. For `from stratbox import name` count the imported name. For nested imports count the first component after `stratbox`. Add the importing path once to each destination set. Include conditional and function-local imports. This produces the file matrix in section 3. It cannot observe executed string locators, provider callbacks or arbitrary late imports.

For the history window, traverse `git rev-list --first-parent` from that revision. Use `git diff --name-only REV^ REV` against each first parent. Include the first 40 changes touching a path under one of the six package areas. Count each area once per change. Count test and documentation paths independently. For H1–H5 count all paths in each selected diff, including initializers, tests and other changes. The requirements are reconstructed from the visible behavior, commit descriptions and corresponding assertions. Attribution of avoidable effort is a design judgment.

The following read-only query produced one line for each of 186 definitions and 141 target records. Use the same source path as the local runs below. It distinguishes declarations and callable references from executed cases. Empty bindings can be legitimate.

```python
from stratbox.actions.catalog import catalog_snapshot

catalog = catalog_snapshot()
actions = catalog.actions.definitions
domains = catalog.domains

for key, action in actions.items():
    ref = getattr(action, "method", None) or action.recipe
    if ref:
        assert callable(ref.resolve())
    print(action.kind, key, tuple(action.inputs), tuple(action.outputs),
          ref.locator if ref else "inspect binding or graph",
          bool(action.summary), bool(action.description))

for owner, domain in [*domains.domains.items(), ("neutral", None)]:
    groups = ((domain.series, domain.common.get("publications", {}),
               domain.calculations, domain.products) if domain else
              ({}, {}, domains.neutral_calculations, domains.neutral_products))
    for kind, entries in zip(("series", "feed", "calculation", "product"), groups):
        for key, entry in entries.items():
            assert entry.id == key
            bindings = {}
            for command, binding in entry.commands.items():
                assert command in actions and callable(binding.method.resolve())
                bindings[command] = binding.method.locator
            print(owner, kind, key, getattr(entry, "statistical_service", None), bindings)
```

Count input and output mapping lengths by kind. Count recipes and nonempty text fields independently. For every series, call `actions.catalog.resolution.resolve_specialization(command, series)` for each of the 108 command objects. Classify a selected specification by whether its returned owner is the series or its publication. Check overlaps against publication command keys. Import each nonempty statistical service path separately. All inspected method and recipe locators resolved to callables, and all seven service modules imported. This establishes loadability in the study environment. No claim follows about arbitrary parameters or provider availability.

### 12.2. How much evidence accompanies a declaration?

The following supplementary scan measures **exact literal mentions**. It helps select candidates for human review. For each identifier from the preceding query, use case-sensitive token membership with `[a-zA-Z0-9_]+(?:\.[a-zA-Z0-9_]+)*`. The three text sets are the root README plus Markdown below `docs`, Python and notebook files below `examples`, and `test_*.py` below `tests` excluding `test_catalog_census.py`. In the fourth set, parse the same tests and keep tokens from `ast.unparse` of test functions containing `pytest.raises(`. The last column means no literal hit in the first three sets.

| Kind | Total | Descriptive text | Example | Test | Test function also uses an exception assertion | No hit |
|---|---:|---:|---:|---:|---:|---:|
| Command | 108 | 84 | 26 | 79 | 44 | 19 |
| Operation | 66 | 49 | 17 | 56 | 29 | 5 |
| Scenario | 9 | 8 | 4 | 5 | 4 | 1 |
| Cascade | 3 | 3 | 1 | 2 | 1 | 0 |
| Series | 98 | 73 | 15 | 63 | 33 | 11 |
| Feed | 7 | 5 | 3 | 6 | 3 | 0 |
| Calculation | 22 | 14 | 4 | 16 | 11 | 5 |
| Product | 14 | 9 | 8 | 14 | 8 | 0 |

An identifier can occur in an assertion unrelated to a nearby exception. A parameterized test can exercise a method without naming its ID. `command.marts.macro` has no literal hit in those three text sets and was nevertheless observed executing. Conversely a mention in documentation can be stale. Accordingly the evidence level for an arbitrary entry is a declaration and its resolved references, with a possible text lead. Only the cases explicitly exercised support claims about behavior. Independent review of publisher facts for every target remains open.

### 12.3. Selected local tests

The runs used Linux, CPython 3.12.16, pytest 9.2.0, openpyxl 3.1.5 and XlsxWriter 3.3.5. Source came from the working tree. Test dependencies were locally available through a temporary dependency directory. No live publisher was needed for these fixtures. No remote workflow was started. The four reports contained 486 distinct pairs of test class path and case name.

| Selection | Cases | Passed | Failed | Skipped | Elapsed | Relevant limit |
|---|---:|---:|---:|---:|---:|---|
| 1 | 182 | 172 | 2 | 8 | 179.18 s | X1 and X2. The checked local population releases were absent. |
| 2 | 221 | 202 | 17 | 2 | 69.33 s | X3 and X4. One local edition manifest and one reviewed workbook collection were absent. |
| 3 | 80 | 78 | 0 | 2 | 261.10 s | Regional publisher data and the reviewed cells and native XLSX files for thirteen survey families were absent. |
| 4 | 3 | 3 | 0 | 0 | 8.18 s | Activation and binding checks only |
| Total | 486 | 455 | 19 | 12 | — | Selected tests, with no inference about the pass rate of the entire project |

Run the following Bash commands separately from the repository root in an environment with the test dependencies. Set `DEPS` to the temporary dependency directory if needed. The first two test invocations are expected to return a failure status on the study revision. The report filenames are arbitrary. A warning about recording properties in the first XML report has no bearing on the assertions.

```bash
export PYTHONPATH="$PWD/src${DEPS:+:$DEPS}:$PWD/tests:$PWD"
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
reports=$(mktemp -d)

python -m pytest -q -p no:cacheprovider --junitxml="$reports/selection-1.xml" \
  tests/actions_target/test_catalog_census.py \
  tests/actions_target/test_operation_transitions.py \
  tests/architecture_target/test_final_owners.py \
  tests/integration/space/fns \
  tests/integration/space/test_universe_transitions.py \
  tests/integration/space/test_population_corpus.py \
  tests/integration/space/test_managed_providers.py \
  tests/integration/space/test_transfer_restart.py \
  tests/integration/standard_routes/test_country_projection.py \
  tests/integration/standard_routes/test_economic_marts.py \
  tests/integration/standard_routes/test_cbr_worksheet_goals.py \
  tests/forecasting

python -m pytest -q -p no:cacheprovider --junitxml="$reports/selection-2.xml" \
  tests/unit/shared/qualifications/test_office_comparison.py \
  tests/core_target/test_scoped_provider_access.py \
  tests/core_target/test_acceptance_commit_protocol.py \
  tests/core_target/test_logical_acceptance.py \
  tests/actions_target/test_provider_declarations.py \
  tests/actions_target/test_recipe_contract_preservation.py \
  tests/domains_target/frank_rg \
  tests/domains_target/minfin/test_static_domain.py \
  tests/domains_target/minfin/test_matrix.py \
  tests/domains_target/sors/test_command_states.py \
  tests/integration/space/test_fiscal_goals.py \
  tests/integration/space/test_anchored_readables.py \
  tests/integration/space/test_dbf_exchange.py \
  tests/integration/standard_routes/test_cbr_worksheet_editions.py

python -m pytest -q -p no:cacheprovider --junitxml="$reports/selection-3.xml" \
  tests/sdk_target/test_machine_projection.py \
  tests/sdk_target/test_resolved_machine_contracts.py \
  tests/sdk_target/test_direct_service.py \
  tests/sdk_target/test_notebook_progress.py \
  tests/actions_target/test_named_goals.py \
  tests/actions_target/test_declared_recipes.py \
  tests/actions_target/test_catalog_contracts.py \
  tests/core_target/test_product_provider_grants.py \
  tests/integration/space/test_regional_worksheet_parity.py \
  tests/integration/space/test_regional_decisions.py \
  tests/integration/standard_routes/test_cbr_survey_goals.py

python -m pytest -q -p no:cacheprovider --junitxml="$reports/selection-4.xml" \
  tests/unit/cbr_catalog/test_workbook_activation.py
```

### 12.4. Additional experiments outside the test totals

The controls below used separate temporary roots. Instrumentation wrapped existing callables in the running process, recorded observations and restored the original callables after each comparison. Interventions are listed explicitly. These experiments do not change the reported outcomes of the unchanged tests.

| ID | Starting point | Intervention and comparison |
|---|---|---|
| V1 | `tests/integration/space/fns/test_goal_matrix.py`, its finite publisher, counters and request | Record `LocalPythonBackend.execute` by action and resolved callable, `Acceptance.prepare` by command, and `CommandContext.provider` by role. Compare recorded activity with admitted work. For section 5.4 take the first two goals and add the R3 register. Set every goal and request to external reads, forbid retention at the four stated stages and use a fresh space per request. |
| V2 | `test_regional_parity.py` sample wide tables, `read_wide` and `project` | Evaluate each projected metric, substitute 64 lowercase b characters as the FNS alignment reference, evaluate again and replay the old aligned result. Compare rows, additions, property receipts and identities. |
| V3 | `test_cbr_worksheet_goals.py`, `workbook`, `_run` and `test_combined_and_cold_worksheet_routes` | Compare ordinary and reversed goal order, single goals and same-space alignment before export. Run `verify` and `StrategyBox.prepare` on the original and a copy with only origin replaced. For X2d supply the verified edition as evidence reference, the series and issue as source coordinate, native identity where present and identified qualification only for the matching non-derived corporate fixture. Repeat the unchanged combined test. Separately run that test on the two historical revisions in section 6.2. |
| V4 | Frank RG captioned and weekly fixtures, anchored readable tests | Observe failed `SourceRequirement._matches` calls with series and qualification. Trace `RunResult.require`, parameter names at `invocation.prepare_parameters` and dependent obligations. For X4 only, extend the command's parameter contracts in memory when the sole excess key is `source_id`, using `parameter_contracts(('source_id',))`. Rerun both readable tests. |
| V5 | `test_qualified_regional_density_both_routes_and_immutable_derivations` | Wrap the comparison and provider calls. Copy the first exact-input scope, change its first coordinate's perimeter to `alternative`, retain the same inputs and examine rows and gaps. |
| V6 | `test_economic_marts.py` wide schema under a temporary records root | Use a Russia row with empty region code, the published country label, `le_not_ceased__all` equal to 500, empty `le_bankruptcy_proceedings__all`, the varying field from 8.5 and `le_not_ceased__commercial` equal to 401. Pin each variant with the stated dates, count regional renders, compare workbook mappings and try publication to fresh locations with partial permission. Add the August 2026 KEP fixture available 10 September 2026 for the out-of-scope control. |
| V7 | `tests/forecasting/test_patch_and_revisions.py` acceptance fixture | Retain only the 2026 corporate observation, set unit to RUB and scale to one million, add the late field in section 9.2 and request that exact metric at the two cutoffs. |
| V8 | `economic_marts/catalogue._policy` | Wrap its local `sheets_for` lookup to append a copied descriptor with name `Sample` and title `Example` in the union and each frequency. Change one key or rule as in section 10.2. Compare policy size or the first missing key. |
| V9 | M0 from V6 | Call `prepare` and then invoke `command.marts.macro` on `pack(records)` for each subset of regional ports. Separately substitute only `snapshot.COUNTRY_POLICY` in memory, replacing the unused corporate debt title. Revalidate and compare the resulting standalone national layout and bytes with M0. |

The most independent numerical checks here are small counts, explicit gap cases and hand-computable ratios. Agreement between routes sharing an evaluator tests preservation. Matching workbook bytes tests the specific rendering and inputs. Neither establishes historical publisher accuracy. The missing release collections, actual deployment conditions, real receipt semantics and representative performance measurements remain material limits.

## 13. What to retain and what remains open

### 13.1. Knowledge worth keeping

The standard command, target-specific method, shared planner and scoped execution model already supports substantial variation. The clearest evidence comes from following an actual use across two or more components. A general action can call a specialist. One extraction can serve multiple independent goals. A retained input can survive the loss of the original. A report can consume an existing country observation without reading its neighbor's workbook. Each of these statements has a demonstrated example and a boundary.

Three expectations deserve refinement.

1. **One SDK entrance** is a useful description for a caller. It omits the managed selection, in-process production, delivery and release decisions that a developer must understand. Keep the public description and add a separate map of application responsibilities.
2. **A stage identifies a form of data.** Whether an object at that stage can satisfy a particular request depends on its origin, evidence and intended use. The two worksheet paths and the Frank RG qualification demonstrate why a directory name cannot carry that promise.
3. **A common series has a common meaning only within a declared scope.** FNS dates, bank-office classifications and national row membership each need a rule with a named author. Their reuse depends on preserving the basis, including exclusions and unresolved observations.

| ID | Possible destination after review | What the evidence supports | What still requires a decision or a stronger test |
|---|---|---|---|
| K1 | Science | Distinguish observation, evidence, eligibility, scope and release. Separate source date, comparison date and knowledge date. | Test a second calculation with a different period basis and a late correction. |
| K2 | Current HOW | Record the actual selection paths, publication fallback, managed inventory checks, tested sharing, admission failures and local publication limits. | Refresh affected claims after any correction and check representative publisher releases. |
| K3 | Target WHAT | Specify user-visible distinctions between a completed run, partial coverage, a retained selection, a published edition and confirmed delivery. | Decide stable membership, historical cutoff guarantees and permitted uses for lower-confidence layouts. |
| K4 | Architecture | Preserve the decision map, explicit method and provider roles, and the difference between authoring a rule and checking a use. | Test whether the proposed split predicts actual edits for C1–C7. |
| K5 | Target HOW | Consider typed source occurrences, grouped evidence, explicit consumer requirements and separate evidence for reusable intermediate results. | Compare the simplest repair with proposed generalization on two families, including recovery and cost. |
| K6 | Detailed design where ambiguity matters | Use X1–X4 as exact compatibility cases and M0–M2 as a decision table for membership and publication. | Choose the contract before prescribing types, storage or migration. |

### 13.2. Five independent questions for further work

| ID | Unresolved question | Smallest useful next comparison |
|---|---|---|
| N1 | What is promised equally by a direct action, a managed goal and a notebook task? | Hold the source and grants fixed. Introduce a change between preflight and launch and compare selection, earliest refusal and visible result. |
| N2 | Which evidence must remain when a value outlives the original or its process? | Reopen the same corrected and pinned worksheet after restart, then request the period view, alignment and audit independently. |
| N3 | Which statistical properties have the same meaning across domains? | Compare native, self-described and independently reviewed layouts with identical source identity. Request native inspection and comparable use separately. |
| N4 | Which facts were admissible at an earlier forecast date? | Admit a correctly dated period with a late first release and a later correction. Compare restatement, historical selection and a sealed revision. |
| N5 | What survives a partial build or interrupted delivery? | Remove a previously visible country row, lose the process after recipient commit and recover the exact edition, audit and outstanding effects from a new session. |

**The first engineering priority suggested by the evidence is a test of the agreement between each producer and its first intended consumer.** A passing decoder, a resolved method or a successful write establishes only its own part of the promise. Keeping that distinction visible makes it possible to extend Stratbox with a familiar source cheaply, explain a changed number and decline work that would yield an unsupported result. The division of responsibilities in section 11 is a candidate for that purpose. Its value will be measurable when the next changes arrive.

## 14. External sources

1. **E1.** D. L. Parnas, [On the Criteria To Be Used in Decomposing Systems into Modules](https://www.cs.lafayette.edu/~gexia/cs301/resources/parnas.html), 1972. Organizing modules around difficult or changeable design decisions can localize the consequences of changing those decisions. Sections 2 and 10 apply that criterion to rules that cross processing stages.
2. **E2.** F. Bachmann, L. Bass and R. Nord, [Modifiability Tactics](https://www.sei.cmu.edu/library/modifiability-tactics/), Software Engineering Institute, 2007. Coupling, cohesion and the costs of making a change help explain modifiability. The history window and the separation of scientific, registration and verification work in sections 3 and 8 are specific to this study.
3. **E3.** Python Software Foundation, [The import system](https://docs.python.org/3.12/reference/import.html), Python 3.12 language reference, section 5. Calling `importlib.import_module` can invoke the import machinery without an import statement for the destination. This limits the conclusions that section 3 can draw from static imports alone.
