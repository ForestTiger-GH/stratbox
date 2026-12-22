# Stratbox action architecture and implementation plan for reusable statistical records

**Scope** · Source intake, statistical processing, harmonisation, calculations, products and delivery in Stratbox. **Evidence date** · 22 December 2026, `main` at `062687fb2464fd6e0e321780e3e50bfa358fc3de`. **First implementation** · Monthly Form 1-YUR and SME register statistics.

Keep the command graph, catalog and execution service. Change the way a request reaches them. A user asking for two tables, a report and a ZIP should get independently verifiable results from one plan. The decisive change is to pass accepted values between operations, attach storage to the outputs the user selects, and let each source define exactly which facts can be extracted and harmonised. Start by making the two FNS tables usable on their own, including in an empty offline session.

This is an implementation proposal based on static inspection of definitions, execution paths and test assertions. Current behavior, inferred failure modes and proposed interfaces are distinguished below. No program changes, live publisher checks, archive replay, test runs or performance measurements are reported here. Numerical examples from the monthly FNS study are candidate regression fixtures until reproduced. The plan excludes deployment, new application scenarios and a new database implementation.

## Contents

1. **Decisions** — what to keep, replace and defer.
2. **Implementation audit** — where current routes diverge, with inspectable evidence.
3. **Contracts and data positions** — which action may make which claim.
4. **Executable catalog** — every standard definition, three local operations, managed entrances and additions.
5. **Repository ownership** — placement, dependencies and deletions.
6. **Statistical handover** — parse plans, records, property evaluation and controls.
7. **FNS implementation specification** — two source plans, five table profiles and dated rules.
8. **SDK and worked requests** — independent calls and shared plans.
9. **Execution and recovery** — minimal changes below preparation, cost and failure boundaries.
10. **Other domains and hosts** — transfer of the design beyond the first two tables.
11. **Implementation sequence** — P0–P25 with dependencies, files, tests and exit conditions.
12. **Acceptance matrix** — behavioral, scientific, operational and cost checks.

## 1. Decisions that control the implementation

| ID | Decision | Consequence for the first release |
|---|---|---|
| D01 | Preserve four callable kinds and one execution service. A request may have several roots. | Two FNS goals need no named scenario or new cascade. Catalog definitions remain the contract for direct and managed calls. |
| D02 | Make one accepted result the unit of an operation. Require an explicit policy for each effect. | A fetched material, its retained source copy, a native table, comparable facts and a workbook have separate outcomes. |
| D03 | Author each transition beside the operation. Bind it to exact methods and a concrete scope. | The SDK stops inferring scientific routes from task strings. Keep the existing transition index and finite graph compiler. |
| D04 | Parse to validated source facts first. Use one evaluator for source-preserving additions and comparable selections. | Both immediate and later calls work. A reporting date can be requested alone. Full comparison requires separate evidence. |
| D05 | Make the domain the single owner of extraction scope, meaning, bilingual labels, units and alignment requirements. | A product chooses the requested indicators, language and display policy. A second consumer gets the same standard amount and date. |
| D06 | Admit source and derived tables under distinct `records` contracts. | A calculation creates a new table with parents. It never replaces a reported field. An aligned contribution has no implicit model commitment. |
| D07 | Restrict `readables` to identifiable AI transcriptions. | Mechanical DBF conversion remains usable as a technical representation. A plain CSV receives no statistical or AI claim by extension. |
| D08 | Deliver correct explicit calls before automatic optimisation. | P0–P4 establish common seams, P5–P13 deliver independently testable FNS operations, P14–P18 complete combined use. P19–P25 extend and simplify. |
| D09 | Preserve the existing optional Universe boundary. | A library user can prepare contributions and build Wiki with no model provider. No SQL work is on the critical path. |

### 1.1 Resolve incompatible design choices

The useful November distinctions are still executable requirements. Standard command IDs bind to domain methods, a caller selects within a reviewed scope, and coverage and effect receipts belong to the exact request. Use the existing `actions` package for these responsibilities. Recreating an older `capabilities` tree, an application-owned scheduler or another registration framework would split the same facts across owners.

The six-position matrix and transition types already exist. The remaining work is to make the chosen alternative control execution through preparation and result collection. Two refinements matter. First, the older source-only interpretation of R would exclude calculations. Retain its origin guarantee on **R.source** and add **R.derived** as a disjoint contract within R. Second, the stricter definition of T supersedes the older convention for DBF pairs. Preserve exact restoration through a technical port and explicit delivery. Neither decision adds another top-level data folder.

One generic `align=True` switch has too little information. Conversely, an operation for each field or property would make the action vocabulary grow with every publisher. Use a typed property set on two result contracts. Keep purpose-specific calculations independent. Charge an extra public ID only for a separately usable, checkable result with different acceptance or effect semantics.

### 1.2 What an implementer can deliver at each checkpoint

| Checkpoint | First new capability | Do not defer to a later cleanup |
|---|---|---|
| P0–P4 · Common foundation | Start from a verified material or table and explicitly choose the saved result. | Keep type, coverage, effect and origin proofs separate. |
| P5 · Domain lists | Look up an FNS concept or member in English or Russian and resolve it to native fields without reading data. | Store the harmonised list in the domain, including the actual names and limits. |
| P6–P9 · Monthly sources | Discover, acquire, parse, retain and independently reopen either series. | Preserve source dates, edition, format and scope. No dependence on original storage for replay. |
| P10–P13 · Independent alignment | Request just one property or full harmonisation, calculate separate records and render a selected output. | Make the same rule evaluator serve both the early and late calls. |
| P14–P18 · Complete FNS | Combine both sources, optional writes, Wiki and ZIP in one monitored request. | Count real work, test independent failure and enforce offline policy. |
| P19–P23 · Other publishers | Reuse the contracts for lending, forms, offices, Rosstat, Minfin and Frank RG. | Preserve unsupported scopes, specialised parsing and domain control evidence. |
| P24–P25 · Completion | Run existing scenarios and cascades through the same preparation and verify all environments. | Remove obsolete dispatch and enforce a single scientific owner per rule. |

For a developer implementing the first domain, start with the lists in 6.1–6.2, the two binding tables in 7.3–7.4 and the callable cases in 7.7. For planning changes, use the conflicting paths in 2.1, the prepared contract in 3.3, the worked graph in 8.4 and the cost tests in 9.3. Section 11 specifies when each change becomes safe.

## 2. Implementation audit by failure boundary

Paths below start at `src/stratbox/` unless they begin with `tests/` or `docs/`. Line numbers refer to the audited revision. File names in the catalog identify the definitions themselves. A test cited here describes the assertion to preserve or extend. Only running the suite during implementation can establish the outcome.

### 2.1 Contract and planning audit

| ID | State and evidence | Consequence and repair |
|---|---|---|
| A01 | **Keep.** `actions/catalog/definitions.py:9–46` composes four manifests and rejects duplicate IDs. `actions/catalog/assembly.py` builds `CatalogSnapshot` with contracts, rules, routes and transitions. `actions/catalog/domains.py:14–20,99–114` loads five explicit domains and conditional neutral records. | Use the same frozen selection for discovery, planning, execution and replay. Add statistical declarations to its construction and digest. |
| A02 | **Keep with tighter binding.** `actions/model/transitions.py:13–49,106–222` already separates function, position, target relation, needs, outputs, obligations and alternatives. `tests/actions_target/test_operation_transitions.py` explicitly expects 52 operations and all 36 position pairs. | The earlier count of 44 misses the eight standard entries O45–O52 below. Do not rebuild these types. Replace count-only acceptance by exact manifest and behavioral assertions. |
| A03 | **Replace inference.** `actions/operations/_builders.py:10–22` falls back to `declarations`. `actions/operations/_transitions.py:107–174,193–242` infers positions from names, assigns physical/tables to T, treats most datasets as R, gives alignment no position and every observation operation a broad source selector. Lines 204–220 infer managed retention from position. | A workbook cell set is physical evidence. A profile string is a control. Neither is a stored table. Make these facts explicit per alternative and require a genuine correspondence for alignment. |
| A04 | **Partial.** `actions/catalog/transitions.py:97–136,152–186,227–250` separates static availability, checks declared calls and can select `profiles[0]`. `actions/preparation/transitions.py:12–76` selects on supplied names and checks the actual body and cut. | A static match cannot prove a particular reader or a reachable issue. Match asset, method, profile, format, date and purpose jointly. Persist the chosen variant in the preparation proof and reject ambiguity. Keep both post-recipe checks. |
| A05 | **Keep.** `actions/preparation/dependencies.py:71–102` closes dependencies over outputs, checks, effects and completions. `actions/plan/models.py:297–342` carries prepared transitions. `core/execution/acceptance/scopes.py:170–226` records accepted uses. | Extend closure to property and parser plans before lowering. A cut through action calls alone saves no workbook rows. Preserve the receipt for each logical output. |
| A06 | **Partial.** `sdk/client.py:325–346,401–429,478–504` supports overlays, preparation and submission. `sdk/space/api.py:110–148` special-cases actions, rejects the source cascade, routes offers separately and permits a fixed vocabulary. `sdk/space/execution/dispatch.py:9–45` branches again. | Preserve explicit host authority for storage and offers. Replace the second business catalog and its dispatch decisions by one typed binding path. |
| A07 | **Conflicting semantics.** `sdk/space/planning/goals.py:16–34,163–238,291–316` maps specific tasks and forbids Wiki with forbidden R retention. `planning/routes.py:49–62,84–130` binds refresh as extraction and costs mandatory writes. `execution/series.py:58–104,120–144,184–218` captures O, writes R before alignment and passes R references to product publication. | A direct value route is possible in parts of Actions. Managed Wiki-only execution lacks an end-to-end zero-intermediate guarantee. Introduce separate constraints on reading, computing, retaining and delivering. |
| A08 | **Conflicting semantics.** `actions/scenarios/series/_recipe.py:10–56` silently prioritises dataset, tables, physical, material, merges multiple issues before alignment and reassigns the dataset used by retain/ingest. Managed product execution forces alignment. | Require one entrance per occurrence. Make native, standardised, aligned and product ports explicit. Product profile declares needs. Branch storage from its designated value. |
| A09 | **Partial.** `sdk/space/planning/solver.py:85–196` supports bounded alternatives and shared work. `objectives.py:227–268` only coalesces selected cold O/T/R cases. Explicit cases, Wiki, forced work and warm inputs are excluded. `execution/goals.py:141–222` loops over units, retains references/failures and exposes dataset/assessment for a single unit. `execution/batch.py:123–232` walks children. | A managed batch cannot promise shared computation for arbitrary goals. Promote compatible demands into one graph before execution. Preserve serialisation of conflicting writes. |
| A10 | **Keep with limits.** `actions/operations/processing/recipe.py:11–110` compiles bounded decisions and step bindings, with limits of 100 decisions and 12 steps per path and a full collection condition. `tests/integration/standard_routes/test_lifecycle_processing_work.py` covers this path. | Reuse its references and validation where applicable. Do not force independent optional branches into one all-required collection or schedule a decision per cell. |

### 2.2 Records, domain semantics and product audit

| ID | State and evidence | Consequence and repair |
|---|---|---|
| A11 | **Partial.** `sdk/space/planning/resolution.py:146–174` tests original members and their matching parent. `planning/objectives.py:140–176` offers a detached path specifically for DBF evidence. `sdk/space/acquisition/records.py:57–68,97–166` distinguishes verified rows from reconstruction by a saved dataset shell. | A verified CSV can remain useful after removal of originals. Supply a statistical inverse reader for each approved profile, including incoming tables with no saved shell. Missing evidence limits use. |
| A12 | **Excess invalidation.** `sdk/space/acquisition/writer.py:20–42` fingerprints nearly every source command and omits the shell for native or history-bearing payloads. Lines 96–149 include corporate lending units and escrow projection. | A change to alignment can invalidate an otherwise good native projection. Split content dependencies. Move those projections to their domains. A selected table must carry its own scope. |
| A13 | **Partial.** `actions/commands/observations/align.py:12–28` requires a certificate and returns `IntegratedDataset` and assessment. `actions/operations/universe/alignment/observations.py:9–23` exposes only dataset. `shared/data/datasets/models.py:14–51` makes both integrated and derived carriers subclasses of source. `core/execution/acceptance/qualifications.py:22–34` treats integrated mapping separately. | Check semantic kind, certificate and use instead of a broad class test. Return assessment explicitly. A calendar addition needs its own postcondition without a fabricated model reference. |
| A14 | **Keep domain anchors.** `domains/fns/domain.py:12–18`, `routes.py:5–12`, `series/sme.py:24–48` and `series/legal_entities.py:24–52` bind two series, eight common methods plus 1-YUR archive selection. `methods/publications/assessment.py:24–61` already distinguishes equal listings from equal bodies. | Extend these declarations. Preserve the cautious `unknown` on equal listings. Refresh the incomplete binding description in `docs/current-how/fns-action-migration.md`. |
| A15 | **Missing traversal and date contract.** `domains/fns/methods/publications/discovery.py:14–23,51–68` scans an input page, including broad date options. `requests.py:55–69` and `methods/interpretation/sme.py:45–68` do not jointly establish the regular tenth. `tests/integration/space/test_regional_prepare.py:113–141` supplies a direct link. | Test actual catalog-to-card topology, date-selector scope, January and contradictory evidence. Preserve supplied direct pages as an independent entrance. |
| A16 | **Avoidable work.** `domains/fns/methods/interpretation/legal_entities.py:31–76` goes through CSV and geography lookups. `sdk/space/acquisition/sources.py:227–251` uses `sme_date` in `intake/recognition.py:139–150` before ordinary JSON decoding. | Replace intermediate CSV with indexed typed rows. Share a bounded decoded JSON representation when intake and extraction coincide. Count actual decodes. |
| A17 | **Incompatible coverage.** `methods/interpretation/legal_entities.py:77–96` in FNS marks the publication partial, `products/legal_entities_regional.py:9–23` allows known partial, while the managed reader checks complete coverage. | Compute publication, request and control coverage independently. A complete Part I subset can be reusable. A missing required control still stops an affected use. |
| A18 | **Incomplete alignment.** FNS `methods/alignment/sme.py:10–19` rewrites aliases. `legal_entities.py:13–33` reads one issue date, expands legal kind and reuses input semantics. `shared/data/history/ledger.py:207–229` compares semantics. `view.py:10–11,51–56` can return a multi-issue history. | Inferred risk for several releases — issue-specific archive or field metadata can prevent merging, and a synthetic history ID cannot supply a calendar day. Qualify per issue, then union compatible results. Prove with January/February 2023. |
| A19 | **Parallel rules.** `actions/products/regional_mart/periods/inputs/economy_materials.py:92–127` directly decodes and interprets. `real_economy.py:93–204` knows wide aliases, reporting dates and SME sums. `sdk/analytical/regional/archive.py:24–67` has its own admission checks. `prepare.py:26–39` already knows the inverse tenth. | Replace these paths with shared source readers, calendar and declared calculations. Preserve the product’s end-of-month label. |
| A20 | **Two product paths.** `actions/products/regional_mart/contracts.py:3–27` defaults to `ru-macro`. `actions/scenarios/regional_mart/recipe.py:11–48` serves the pilot. `sdk/space/execution/analytical.py:91–98` dispatches the period profiles to `sdk/analytical/regional/run.py:164–204,229–268` for direct assembly and publication. | Migrate the real profiles and prove parity before removing the pilot route. An action test for the pilot alone leaves the ordinary workload unverified. |

### 2.3 Runtime, output and delivery audit

| ID | State and evidence | Consequence and repair |
|---|---|---|
| A21 | **Keep.** `core/execution/work/basis.py:134–212` and `work/owner.py:255–405` already distinguish work bases, in-flight consumers, retention and cancellation. `coordinator/engine.py:888–962,1277–1356` governs admission and completion. | Share explicit upstream values even when late joins and caches are unavailable. Keep independent admission. Prove physical work counts with caches disabled. |
| A22 | **Potential barrier.** `actions/preparation/compilation.py:274–304` propagates supplied references and input guards to child tasks. `preparation/transitions.py:96–108` verifies guards. `sdk/space/session.py:67–139` waits for and closes segment results. | Build minimal independent child scopes first. Change guard derivation and verification together only if a disjoint branch still waits on unrelated input. Hold value leases until their final consumer. |
| A23 | **Partial.** `sdk/space/results/uses.py:11–78,125–154` projects port roles partly by string conventions. `sdk/space/contracts.py:105–123` suppresses primary results under failed aggregate outcomes. `core/execution/results.py:87–124` distinguishes access, require and close. | Keep the aggregate fail-closed. Add explicit accepted per-goal retrieval. Read only eligible outputs before applying the aggregate success requirement. |
| A24 | **Keep.** `sdk/space/results/selection.py:169–259,344–453` and `results/export.py:51–127,278–338` freeze and verify a transfer. `sdk/space/results/receipts.py:24–78` records execution evidence. `core/observability/observers.py:41–121` and `core/notifications/dispatch.py:23–117` separate observers and journal-driven delivery. | Extend selection to leased values, preserve acknowledged delivery, distinguish operational receipts from data writes. Never count an offer, a notification or a renderer as recipient confirmation. |
| A25 | **Already present, optional.** `core/storage/universe/database.py`, `sdk/space/universe.py`, `actions/catalog/neutral.py:16–39` and `tests/integration/space/test_universe.py:207–228` show a model provider, coupled calculation and unmapped FNS case. | Freeze the existing integration API behind capability checks. A successful source reader does not establish a model correspondence. |

## 3. Contracts for composition, storage and statistical use

### 3.1 Four levels, one admission path

| ID | Functional unit | Author and executable form | Invocation and completion |
|---|---|---|---|
| L1 Command | One useful bounded procedure, decision or effect, e.g. interpret a selected table | One definition in `actions/commands`. A technical handler or a bound `CommandSpec` implements it. Helpers remain private. | Direct when its named inputs, authority and checks are available. Returns typed outputs, actual uses and diagnostics. Successful decode proves only decode. |
| L2 Operation | One independently useful result or inseparable group, e.g. a validated native dataset | One definition and a finite body or bounded recipe. May call commands and bounded component operations. Each alternative has jointly satisfiable needs, mandatory calls, checks and output obligations. | Invoke with a target and one compatible entrance. The goal can require either a returned value or an explicitly durable result. |
| L3 Scenario | One user purpose with potentially several distinct operation results | A recipe over operations. It may declare branch policy and choose legal entrances. It cannot implement a publisher algorithm or write directly. | Preserve named intermediate outcomes and assess its own required deliverables. Thin wrappers are expendable when they have no distinct obligation. |
| L4 Cascade | Coordination of finite scenario instances, their dependencies and joint completion | Scenario calls with separate scopes and an explicit membership and completion policy. No lower-level business shortcuts. | Report each member, the requested set, blocked dependants and the aggregate result. An edition still requires its own qualification. |

An ad hoc request is a list of goal declarations with typed references. It has no new registered action kind. A goal can invoke any callable directly or ask for an output with constraints. When an exact action is requested, execute its contract or explain why it is impossible. A result-only goal may reuse accepted evidence. Only a genuinely new effect or named outcome justifies additional catalog surface.

### 3.2 Source positions and permitted routes

E denotes `external`, O `originals`, T `readables`, R `records`, U `universe` and W `wiki`. The matrix follows `shared/data/space/positions.py:23–43`. D is an admissible direct responsibility under a suitable method, C requires a composition, S is inspection, F is outward fulfillment and X is forbidden. These are capabilities to qualify, not promises of current support for every series.

| From / to | E | O | T | R | U | W |
|---|---|---|---|---|---|---|
| E | S | D | D | D | C | C |
| O | F | D | D | D | C | C |
| T | F | X | D | D | C | C |
| R | F | X | X | D | D | D |
| U | F | X | X | X | D | D |
| W | F | X | X | X | X | D |

| ID | Positive contract and operations | Prohibited shortcut |
|---|---|---|
| R01 E | Inspect supplied pages or contact a permitted source. An admitted external table can enter R by reader and validation. E has no directory. | Treat a failed scan as absence, or infer the publisher from a local path. |
| R02 O | Accept exact bytes plus occurrence, including an independently verified archive member. O→O may reopen, select or copy exact bytes. Keep container and member distinct. | Label a generated CSV, a transcription or a local export as a publisher original. |
| R03 T | Transcribe actual source material using an admitted AI provider, preserve anchors, source identity, model/configuration, uncertainty, completeness and review. T→T only reopens or verifies the same rendition. T→R needs a qualified table method. | Relabel technical decode as AI, or correct a changed transcription without revisiting the original. |
| R04 R | Read, validate, select, partition, reconcile revisions, enrich, or calculate a separate derived table. R.source preserves native facts. R.derived requires formula, operands and origin. R→W can use native or qualified facts. | Infer source authority from calculations, side effects, a comparison or a Wiki export. |
| R05 U | Admit reviewed contributions, record gaps, resolve conflicts and query a pinned slice. U→U may create a model derivation. U→W may render a slice. | Treat a slice as source records, or grant model status on alignment. An exported slice retains model provenance. |
| R06 W | Prepare, render, verify, retain and optionally publish. W→W is a traceable rendition or edition under sufficient precision. | Reconstruct source facts from rounded displays or count a file write as publication. |
| R07 F | Select exact files, create leased files or a temporary ZIP and acknowledge delivery. U exports require an allowed representation. | Require new O/R copies just to download, or make successful transfer depend on future reuse. |

`physical`, `tables`, `technical_pair`, `aligned_observations`, `view` and `offer` are data-port meanings, independent of the directory layout. A port may have no position. A logical O material can be transient. `_registry` holds layout and supporting evidence under existing storage conventions. Operational logs, bounded scratch and temporary delivery leases do not create an extra data stage. A policy forbidding scratch as well as retention must pass a separate memory-only preflight.

### 3.3 Implementation contract for one registered alternative

| ID | Fields to bind | Check and owner |
|---|---|---|
| B01 Definition | `id, kind, function, inputs, outputs, parameters, errors, resource, effects, providers, reuse` plus handler or finite body | Extend existing definitions. Register explicitly in the corresponding `_manifest.py`. Reject duplicate IDs, missing ports and undeclared handler requirements. |
| B02 Target | `domain, series, asset, profile, schema, interval, layout, method, settings, references, purpose` | Resolve using `SeriesSpec`, `CalculationSpec` or `ProductSpec` and `CommandSpec`. Require exactly one match, or explicit disambiguation. No implicit first profile. |
| B03 Transition | `case, needs, produces, together, selector, formats, required_calls, obligations, body_case` plus kind, property gains and consumption constraints | One alternative binds every port together. Reject mixed cases, incompatible grain, missing checks, unreachable typed input, empty required member or unsupported purpose. |
| B04 Selection | `issues, editions, predicates, native_fields, controls, coverage, known_at, published_by, reference_cut` | Compile the caller selection against domain competence. Keep a union of exact predicates. Add required dependencies before cost comparison. |
| B05 Demand | `goal_id, occurrence, action_or_result, target, requested_ports, depends_on, use, required, effect_policy, limits` | A goal references inputs by typed literal, admitted reference, external selection or earlier result port. Resolve dependencies before submission. A use is primary, intermediate, supporting, evidence or diagnostic **for that goal**. |
| B06 Witness | `catalog_identity, variant_digest, chosen_inputs, evidence_cut, method_basis, references, access_scope, checks, expected_generation` | Attach to the prepared transition. Recheck at admission and before conflicting effects. A changed witness triggers an explicit new plan or rejection. |
| B07 Result | `goal_id, occurrence, port, semantic_kind, value_handle or retained_ref, assessment, accepted_uses, lineage, effects, diagnostics` | Use existing result and acceptance owners. Keep member-level restrictions, gaps and settled or unknown obligations. A typed handle is owned until release. |

A position alone never connects ports. For example, an R.source count cannot enter an arbitrary ratio requiring a monetary denominator. Bind the actual type, source relation, instance cardinality, definition, geography, time basis, scale, allowed use, reference edition and verification scope. A repeated same-position action must either produce an explicitly requested result, strictly gain a property, narrow a finite selection or advance a bounded recipe. Reject an unbounded same-state loop.

### 3.4 Registration procedure

1. **Declare once.** Add a command only for a separately callable procedure with its own ports, checks or provider access. Put statistical facts and exact bindings in the domain, shared mechanics in neutral code. Register errors, portable codecs and optional provider capabilities when required.
2. **Author the operation.** Attach its complete alternatives beside the graph. Use small pure builders for repeated shapes. Put late format decisions behind bounded dispatch and check the actual recipe against the selected alternative.
3. **Compile one catalog.** Validate domain parameters, references, type and expectation closure, finite bounds, alternative exclusivity, conflicting active mappings and deterministic identities. Extend the existing catalog with read-only projections for metrics and targets. Never scan folders for executable methods.
4. **Expose the truth.** `defined` is a registered ID. `applicable` has a domain binding. `reachable` additionally has permitted inputs/providers and a viable plan. `satisfied` has already accepted results for the required scope and effects. Return an explicit reason when the next level is unproved.
5. **Run through the same admission.** Direct and managed ingress produce the same selected operation body. The latter also resolves allowed storage addresses and host policies. A session overlay can add a bounded experimental definition without mutating global state.

## 4. Executable catalog and migration ledger

### 4.1 Reading the ledger

The standard manifests contain **98 commands, 52 operations, 7 scenarios and 2 cascades**, 159 distinct IDs. Three additional operation objects live outside those manifests. Counts are structural. A registered definition can still lack a particular method, provider or qualification. All rows in 4.2–4.4 exist today. Section 4.5 separates overlays and SDK tasks. Section 4.6 lists new definitions. Row numbers are document references, never persistent IDs.

Command definition paths are relative to `actions/commands/`. The handler column is relative to `core/commands/` unless an explicit owner is shown. Operation paths are relative to `actions/operations/`. Port lists describe the contract surface, including alternative and optional inputs. The declaration decides exact requiredness. The dependency column names the producer or condition needed for useful execution. A caller may supply an equivalent verified value instead of running that producer. An arrow describes logical flow and does not request retention.

| Binding | Permitted source and specialisation |
|---|---|
| G | Generic input from a prior port or an admitted caller. Validate type and requirements. |
| S | Registered publication, feed or series, with domain evidence, selector or method where applicable. |
| A | Approved calculation or dated statistical operands. Domain formula or neutral coupled calculation as specified. |
| P | Product profile, edition requirements or accepted members. The profile owns presentation choices. |
| H | Host-authorised storage, network, journal, provider or destination. A path string alone is insufficient. |
| X | Specific active implementation indicated in the row. Move its knowledge only where stated. |

### 4.2 Standard commands

#### 4.2.1 Receipt, inspection and technical evidence

| ID and definition | Purpose | Stage and handler | Binding and route | Input → output | Basis | Decision |
|---|---|---|---|---|---|---|
| C01 `command.request.prepare`<br>`request/prepare.py` | Prepare a bounded acquisition request from a locator and source selection | locate · materials | S E | locator, query, selection → request | asset or page binding | Revise for typed page role, date and body |
| C02 `command.material.list`<br>`material/list.py` | List material candidates from a caller-selected storage location | locate · materials | H E/O/T/R/W | location, query → inventory | authorised root and cursor | Keep bounded listing and failures |
| C03 `command.material.fetch`<br>`material/fetch.py` | Acquire a readable HTTP representation with exact transfer evidence | acquire · materials | H E→O | request, retained → material, evidence, request | C01, access and freshness | Revise to share exact observed bodies |
| C04 `command.material.receive`<br>`material/receive.py` | Stream a remote representation into retained storage and preserve its receipt | acquire · materials | H E→O | request, destination, retained → reference, evidence, receipt, request | C01, streaming store | Keep for explicit durable streaming only |
| C05 `command.material.select`<br>`material/select.py` | Select a bounded subset of materials by declared formats and names | acquire · materials | G O | materials → materials, assessment | eligible material collection | Keep as post-receipt filter |
| C06 `command.material.read`<br>`material/read.py` | Read a verified representation from caller-selected storage | acquire · materials | H O/T/R/W | location → material, evidence | pinned member and read access | Keep, share opened bytes |
| C07 `command.material.inspect`<br>`material/inspect.py` | Inspect physical format metadata without asserting publisher attribution | inspect · materials | G E/O | material → inspection | material and signature | Revise to expose actual carrier and conflicts |
| C08 `command.material.identify`<br>`material/identify.py` | Qualify source attribution against material, acquisition and inspection evidence | inspect · materials | S E→O | material, inspection, retained, claim, request, evidence, asset → material, assessment | C07, occurrence evidence | Revise to reuse prior inspection and parsed identity |
| C09 `command.publication.scan`<br>`publication/scan.py` | Interpret a publisher listing through the selected domain specification | inspect · publications | S E | index → listing, coverage | provided or fetched page | Extend with typed next pages and selector evidence |
| C10 `command.issue.select`<br>`issue/select.py` | Select publication assets and report the coverage of the requested issues | locate · publications | S E | listing, query → selection, report | C09 or supplied listing | Revise for bounded union and issue gaps |
| C11 `command.source.assess`<br>`source/assess.py` | Compare observed source evidence with a qualified baseline | inspect · publications | S E/O | evidence, baseline, query, acquisition_evidence → assessment | comparable evidence and prior cut | Keep listing and byte proofs distinct |
| C12 `command.archive.inspect`<br>`archive/inspect.py` | Inspect bounded archive membership before extraction | inspect · archives | G O | material → inventory, assessment | verified container and limits | Keep, share member inventory |
| C13 `command.archive.select`<br>`archive/select.py` | Select archive members using the source declaration | extract · domain selector | S O | inventory → selection | C12, source method | Keep before unpack for Part I |
| C14 `command.archive.unpack`<br>`archive/unpack.py` | Decode selected archive members while retaining physical provenance | decode · archives | G O | material, selection → members, inventory, assessment | C12–13 or explicit allowed set | Revise broad paths to unpack only admitted members |
| C15 `command.archive.pack`<br>`archive/pack.py` | Build an archive from explicit materials and report its membership | render · archives | G O/W | members, expected → material, manifest, assessment, coverage | frozen members, expected set | Keep durable packaging distinct from transfer |
| C16 `command.workbook.decode`<br>`workbook/decode.py` | Decode workbook cells with bounded physical evidence and source lineage | decode · decoding | S O | material → physical | accepted bytes, selector | Extend method selection to minimum supported scope |
| C17 `command.document.decode`<br>`document/decode.py` | Decode a document into ordered physical content and evidence | decode · decoding | G O | material → physical | material, decoder | Keep physical locations and limits |
| C18 `command.json.decode`<br>`json/decode.py` | Decode JSON values with their exact physical source | decode · decoding | G O | material → physical | accepted response | Revise for single-pass dated evidence reuse |
| C19 `command.csv.decode`<br>`csv/decode.py` | Decode a delimited table while preserving source text and coordinates | decode · decoding | G O/R | material → physical | profile and physical bytes | Keep exact tokens, no automatic statistical claim |
| C20 `command.dbf.decode`<br>`dbf/decode.py` | Decode DBF records according to an explicit preservation policy | decode · decoding | G O | material, policy → physical | DBF preservation policy | Keep raw evidence and null states |
| C21 `command.dbf.export_csv`<br>`dbf/export_csv.py` | Export DBF content into CSV and a separate preservation evidence representation | render · tabular_export | S O→technical | material, policy → csv, evidence, assessment, summary | DBF policy and source bytes | Move pair out of T, permit transient delivery |
| C22 `command.document.convert`<br>`document/convert.py` | Convert a document through a selected technical provider with conversion evidence | decode · decoding | H O | material → material, evidence | admitted converter | Keep technical and preserve loss evidence |

#### 4.2.2 Processing, interpretation and comparison

| ID and definition | Purpose | Stage and handler | Binding and route | Input → output | Basis | Decision |
|---|---|---|---|---|---|---|
| C23 `command.source.state.read`<br>`source/state/read.py` | Read source-state evidence through a precise journal horizon | locate · processing | H E/O/R | keys, stream_id, minimum_applied_through, cursor, max_bytes, scan_limit → state, checkpoint | journal cut and stream | Keep bounded checkpoint, feed inventory |
| C24 `command.processing.assess`<br>`processing/assess.py` | Assess required processing from a stated goal and observed source state | inspect · processing | G any | goal, state, evaluation_time, candidate, basis, policy, observation_cutoff, routes, max_bytes → assessment, decisions | C23, goals, policy, availability | Extend to profile- and property-level invalidation |
| C25 `command.publication.transcribe`<br>`publication/transcribe.py` | Transcribe physical publication evidence into a readable intermediate | readable · publications | H O→T | physical → publication | physical input and provider proof | Revise contract to require verified AI provenance |
| C26 `command.table.extract`<br>`table/extract.py` | Select the domain-declared tables from qualified physical evidence | extract · observations | S O/T | physical, inventory → tables, coverage | C16–20 or T evidence, parser plan | Revise for selected sections plus controls |
| C27 `command.table.interpret`<br>`table/interpret.py` | Interpret selected cells into source-specific observation semantics | extract · observations | S O/T→R | tables, issue → dataset, assessment | C26, applicable issue | Revise to typed native output, drop CSV detours |
| C28 `command.observations.validate`<br>`observations/validate.py` | Validate observation meaning, membership and scientific coverage | validate · observations | S R | dataset → dataset, assessment | native candidates, scope | Extend independent publication, request and control proofs |
| C29 `command.observations.align`<br>`observations/align.py` | Align observations under the selected domain correspondence rules | align · observations | S R→aligned | dataset → dataset, assessment | C28, applicable rule closure | Revise to shared evaluator and exact qualification |
| C30 `command.observations.merge`<br>`observations/merge.py` | Merge compatible observation histories without discarding revision evidence | align · observations | S R | datasets → dataset, assessment | compatible native datasets | Revise to isolate per-issue evidence before union |
| C31 `command.observations.select`<br>`observations/select.py` | Select observations and report expected membership coverage | extract · observations | S R | dataset, query → dataset, assessment, coverage | verified facts, predicate | Extend to preserve inverse-reader scope and checks |
| C32 `command.observations.resolve_revisions`<br>`observations/resolve_revisions.py` | Resolve publication revisions under an explicit revision policy | align · observations | S R | datasets, policy → dataset, datasets, decisions, assessment | candidates and revision policy | Keep all candidates and cut |
| C33 `command.observations.compare`<br>`observations/compare.py` | Compare qualified observation values and return meaningful changes | inspect · calculations | A R | before, after → changes, assessment | two qualified comparable selections | Keep, require equal definition or approved bridge |
| C34 `command.dataset.query`<br>`dataset/query.py` | Read selected observations from a retained dataset snapshot | acquire · datasets | H R/U | reference, query → observations | snapshot and authority | Keep typed origin on read |

#### 4.2.3 Calculations and coupled inference

| ID and definition | Purpose | Stage and handler | Binding and route | Input → output | Basis | Decision |
|---|---|---|---|---|---|---|
| C35 `command.timeseries.partition`<br>`timeseries/partition.py` | Partition a dataset into declared numerical time series | calculate · timeseries | A R | dataset → items | dataset and grouping | Keep bounded partitioning |
| C36 `command.timeseries.prepare`<br>`timeseries/prepare.py` | Prepare one numerical time series from selected observations | calculate · timeseries | A R | observations → series, assessment | selected observations | Keep declared frequency, window and basis |
| C37 `command.timeseries.validate`<br>`timeseries/validate.py` | Check the period coverage and fitness of a numerical series | validate · timeseries | A R | series → assessment | C36 or supplied series | Keep gaps and fitness as separate evidence |
| C38 `command.timeseries.adjust`<br>`timeseries/adjust.py` | Estimate a seasonal adjustment through an admitted provider | calculate · timeseries | A R | series → adjustment | C37 and estimator | Keep explicit provider and configuration |
| C39 `command.timeseries.diagnose`<br>`timeseries/diagnose.py` | Qualify an adjustment using its numerical diagnostics | calculate · timeseries | A R | adjustment → diagnostics | C38 output | Keep fit evidence with estimate |
| C40 `command.calculate.change`<br>`calculate/change.py` | Calculate changes between semantically comparable observations | calculate · calculations | A R→R.derived | observations → dataset | matched stock dates | Revise output provenance for derived records |
| C41 `command.calculate.ratio`<br>`calculate/ratio.py` | Calculate ratios with compatible dimensions, measures and denominators | calculate · calculations | A R→R.derived | numerator, denominator → dataset | compatible numerator and denominator | Revise for inclusion proof, zero and scope |
| C42 `command.calculate.index`<br>`calculate/index.py` | Calculate an index under the declared numerical basis | calculate · calculations | A R→R.derived | observations → dataset | admitted base and periods | Keep base and link operands |
| C43 `command.calculate.flow`<br>`calculate/flow.py` | Derive periodic flows from compatible accumulated observations | calculate · calculations | A R→R.derived | observations → dataset | cumulative basis and reset | Keep, require period boundary tests |
| C44 `command.calculate.formula`<br>`calculate/formula.py` | Evaluate an admitted formula with explicit operand semantics | calculate · calculations | A R→R.derived | dataset → dataset | approved formula and operands | Extend for approved FNS subtotals |
| C45 `command.model.inputs`<br>`model/inputs.py` | Bind domain observations into the selected inference model inputs | calculate · models | A R | datasets → bundle | coupled datasets and model | Keep source cuts and coupled topology |
| C46 `command.constraints.build`<br>`constraints/build.py` | Build declared numerical constraints and an initial inference state | calculate · models | A R | bundle → graph, state | C45 | Keep constraints and initial state |
| C47 `command.bounds.propagate`<br>`bounds/propagate.py` | Propagate proven bounds through a finite constraint graph | calculate · models | A R | graph, state → state, derivations | C46 or prior wave | Keep finite propagation |
| C48 `command.facts.inherit`<br>`facts/inherit.py` | Derive candidate facts from currently supported constraints | calculate · models | A R | graph, state → candidates | C46–47 | Keep candidate status |
| C49 `command.facts.reconcile`<br>`facts/reconcile.py` | Reconcile candidate facts and optimization evidence with inference state | calculate · models | A R | state, candidates, optimization → state, assessment | C48 or C52, current state | Keep reconciliation and conflict evidence |
| C50 `command.model.compile`<br>`model/compile.py` | Compile the selected numerical inference problem | calculate · models | A R | graph, state → problem | C46, reconciled state | Keep compiled method identity |
| C51 `command.model.feasibility`<br>`model/feasibility.py` | Check the feasibility of the compiled numerical constraints | calculate · models | A R | problem → feasibility | C50 | Keep explicit feasibility gate |
| C52 `command.bounds.optimize`<br>`bounds/optimize.py` | Optimize admitted bounds within a feasible numerical problem | calculate · models | A R | problem, feasibility, state, targets → optimization | C50–51, target set | Keep provider limits and target proof |
| C53 `command.values.certify`<br>`values/certify.py` | Certify reconstructed values against feasibility and inference evidence | calculate · models | A R | state, feasibility, optimization → values | C49–52 per model | Keep certification separate from inference |
| C54 `command.observations.assemble`<br>`observations/assemble.py` | Assemble certified numerical values into a qualified dataset | calculate · models | A R→R.derived | values → dataset | C53 | Revise to emit derived lineage and restrictions |

#### 4.2.4 Representation, persistence and publication

| ID and definition | Purpose | Stage and handler | Binding and route | Input → output | Basis | Decision |
|---|---|---|---|---|---|---|
| C55 `command.view.prepare`<br>`view/prepare.py` | Prepare a product view from explicitly selected dataset observations | prepare · products | P R/U→W | dataset → view | qualified dataset, view profile | Revise to request explicit accepted properties |
| C56 `command.product.render`<br>`product/render.py` | Render a qualified view into the requested representation | render · products | P W | view → product | C55 and renderer | Keep pure bytes independent of retention |
| C57 `command.value.encode`<br>`value/encode.py` | Encode an admitted typed value in the portable semantic format | retain · serialization | G any | value → representation | portable type declaration | Keep distinct from statistical CSV |
| C58 `command.value.decode`<br>`value/decode.py` | Decode a portable value using an explicit allowlist of semantic types | decode · serialization | G any | representation → value | allowed schema and C57 bytes | Keep type validation, requalify use |
| C59 `command.artifact.commit`<br>`artifact/commit.py` | Retain exact content under its immutable byte identity | retain · artifacts | H any | material, destination → reference, receipt | sealed material, destination | Keep one effect owner and receipt |
| C60 `command.artifact.materialize`<br>`artifact/materialize.py` | Deliver retained content under explicit destination preconditions | release · artifacts | H any→E | material, destination, expected_destination, retained_ancestor → receipt | retained basis, destination guard | Keep exact postcondition |
| C61 `command.artifact.reconcile`<br>`artifact/reconcile.py` | Reconcile uncertain storage effects before any retry | retain · artifacts | H any | effect → assessment | uncertain prior effect | Keep settlement only |
| C62 `command.dataset.ingest`<br>`dataset/ingest.py` | Persist a dataset through its selected writer and return a receipt | retain · datasets | H R | dataset, destination → reference, receipt | qualified dataset and sink | Keep separate from managed R and model admission |
| C63 `command.release.assemble`<br>`release/assemble.py` | Compose exact accepted members against independent product requirements | prepare · releases | P W | requirements, members, basis → candidate, manifest, coverage | required members and basis | Keep independent completeness |
| C64 `command.release.publish`<br>`release/publish.py` | Publish an exact qualified edition under the expected canonical slot token | release · releases | H W | intent → publication, receipt | C73 intent | Keep conditional publication |
| C65 `command.material.maintenance_plan`<br>`material/maintenance_plan.py` | Plan bounded maintenance with explicit preservation prerequisites | maintain · maintenance | H O | inventory, prerequisites → plan | inventory and preservation proof | Keep voluntary maintenance only |
| C66 `command.material.maintenance_apply`<br>`material/maintenance_apply.py` | Apply admitted maintenance and retain each member outcome | maintain · maintenance | H O | plan, prerequisites → receipts, outcomes | C65, current prerequisites | Keep per-member outcomes |
| C67 `command.notification.prepare`<br>`notification/prepare.py` | Derive notification intents from an acknowledged journal interval | notify · notifications | H any | facts, page → intents | accepted journal range | Keep fact-driven intent |
| C68 `command.notification.deliver`<br>`notification/deliver.py` | Deliver one admitted notification with persistent effect evidence | notify · notifications | H any | intent → receipt | C67, delivery policy | Keep external effect out of work locks |
| C69 `command.notification.reconcile`<br>`notification/reconcile.py` | Reconcile an uncertain notification without resending blindly | notify · notifications | H any | receipt → assessment | uncertain C68 | Keep reconciliation before retry |
| C70 `command.lifecycle.observe_change`<br>`lifecycle/observe_change.py` | Commit an exact evidenced source, rule or scientific result relation | maintain · processing | H any | change → change, receipt | proven change and parents | Extend changes for rules, references and profiles |
| C71 `command.product.qualify`<br>`product/qualify.py` | Assess coverage and exact scientific authority at a canonical knowledge cut | validate · products | P W | candidate → assessment | C63, pinned knowledge cut | Keep independent edition assessment |
| C72 `command.product.seal`<br>`product/seal.py` | Seal an immutable edition from exact accepted candidate and assessment occurrences | retain · products | P W | candidate, assessment → edition | C63, C71 | Keep immutability and exact inputs |
| C73 `command.release.prepare`<br>`release/prepare.py` | Prepare an explicit publication intent for the exact accepted edition | prepare · releases | P W | edition, expected_token, transition_id, reason, evaluated_at, operation, predecessor → intent | C72 or accepted edition, slot | Keep guarded intent |
| C74 `command.release.replace`<br>`release/replace.py` | Replace the selected published edition with an exact qualified successor | release · releases | H W | intent → publication, receipt | C73 and predecessor | Keep explicit replacement |
| C75 `command.release.withdraw`<br>`release/withdraw.py` | Withdraw an exact edition, preserving history and the canonical tombstone | release · releases | H W | intent → publication, receipt | C73 and active token | Keep history and withdrawal evidence |
| C76 `command.release.reconcile`<br>`release/reconcile.py` | Resolve only the exact prior publication intent from canonical evidence | release · releases | H W | intent → publication, receipt, resolution | uncertain publication intent | Keep canonical reconciliation |

#### 4.2.5 Delivery, products and specialised readers

| ID and definition | Purpose | Stage and handler | Binding and route | Input → output | Basis | Decision |
|---|---|---|---|---|---|---|
| C77 `command.delivery.prepare`<br>`delivery/prepare.py` | Check an exact delivery request and retain its pending canonical obligation | prepare · delivery | H W→E | intent → intent, members | fixed edition and request | Keep durable obligation |
| C78 `command.delivery.apply`<br>`delivery/apply.py` | Materialize the exact retained member and verify its physical postcondition | deliver · delivery | H W→E | intent, member → outcome | C77, exact member | Keep member-level confirmation |
| C79 `command.delivery.reconcile`<br>`delivery/reconcile.py` | Reconcile the exact member effect while preserving any unknown result | deliver · delivery | H W→E | intent, member → outcome | prior uncertain C78 | Keep exact destination observation |
| C80 `command.delivery.aggregate`<br>`delivery/aggregate.py` | Record the verified prefix and independently establish complete or partial delivery | deliver · delivery | H W→E | intent, outcomes, execution_outcomes → delivery | C77–79 outcomes | Keep aggregate and verified prefix |
| C81 `command.product.bind`<br>`product/bind.py` | Bind exact accepted content and representation to a verified retained artifact | prepare · products | P W | content, representation, reference, key, profile → member | representation, ref and logical key | Keep evidence for the same content |
| C82 `command.release.materialize_manifest`<br>`release/materialize_manifest.py` | Write a conditional external mirror of an exact edition manifest | deliver · releases | H W→E | edition, destination, expected_destination → receipt, identity | edition and destination guard | Keep manifest mirror independent |
| C83 `command.regional_mart.admit_inputs`<br>`regional_mart/admit_inputs.py` | Pin one completed prepared-input snapshot against its exact declared identity | acquire · regional pilot runtime | X R→W | data_root, snapshot_id → snapshot | regional input snapshot | Revise for prepared and in-memory inputs |
| C84 `command.regional_mart.assemble`<br>`regional_mart/assemble.py` | Assemble a covered regional matrix from the exact selected inputs | calculate · regional pilot runtime | X R→W | snapshot, profile_id, geography, date_from, date_to, expectation → dataset, assessment, observed_coordinates | C83, calendar and expectations | Move source interpretation out, support period profiles |
| C85 `command.regional_mart.render`<br>`regional_mart/render.py` | Render one declared projection of the monthly regional matrix | render · regional pilot runtime | X W | dataset, role → product | C84, role | Revise for all supported period projections |
| C86 `command.regional_mart.verify`<br>`regional_mart/verify.py` | Verify physical workbook bytes and issue the matrix-linked delivery index | validate · regional pilot runtime | X W | dataset, allow_partial, monthly, quarterly, annual → monthly, quarterly, annual, index | C84, three workbooks | Keep exact roles, verify scope and index |
| C87 `command.observations.escrow_coverage`<br>`observations/escrow_coverage.py` | Assess accepted publications, geographic basis and indicator membership for escrow history | inspect · domains.cbr.methods.tables.project_finance.fulfillment | X R | regions, datasets, observation_closed, publications, geography, workbook_indicators → publications, geography, workbook_indicators | CBR escrow expectations, data and closure | Move binding to CBR, merge into typed coverage command |
| C88 `command.product.representation_coverage`<br>`product/representation_coverage.py` | Observe the formats confirmed by immutable retained artifact references | inspect · products | P W | expectation, references, outcomes → coverage | expectation and retained references | Keep confirmed coverage distinct from render |
| C89 `command.timeseries.aggregate`<br>`timeseries/aggregate.py` | Convert a series to closed calendar periods | calculate · timeseries | A R→R.derived | series, conversion → series, periods, assessment | qualified series and conversion | Keep closed periods with origin proof |
| C90 `command.rosstat.population.encode`<br>`rosstat/population.py` | Qualify a January release and preserve both population record tables | extract · domains.rosstat.methods.population.extract | X O→R | material, issue → regions, municipalities, metadata, assessment | population edition, paired scope | Move implementation behind standard group extractor |
| C91 `command.readables.restore_dbf`<br>`readables/restore_dbf.py` | Recover the physical DBF table from its verified technical pair | decode · space_readers | S technical | csv, companion, claim → physical, evidence | verified pair and policy | Rename to command.technical.restore_dbf |
| C92 `command.records.open`<br>`records/open.py` | Read and qualify a complete record member for a specific use | extract · space_readers | S R | material, claim → rows, evidence | member and claim | Revise into physical verification before inverse |
| C93 `command.universe.integrate`<br>`universe/integrate.py` | Reconcile admitted observations and commit one verified model snapshot | retain · space | H R→U | request → snapshot | model request and provider | Keep optional commitment with exact mapping |
| C94 `command.universe.slice`<br>`universe/slice.py` | Project a pinned model scope with contributor evidence and gaps | extract · space | H U | request → slice | pinned query | Keep optional slice and missing rights |
| C95 `command.universe.derive`<br>`universe/derive.py` | Commit a derived revision with exact parent evidence | retain · space | H U | request → snapshot | derived revision request | Keep model derivation distinct from R |
| C96 `command.comparison.prepare`<br>`comparison/prepare.py` | Prepare matched office and population operands from records or an integrated slice | align · space | A R/U | offices, population, correspondence, scope, slice → numerator, denominator, gaps, proof | office pair or pinned slice | Move source conditions to existing neutral calculation |
| C97 `command.delivery.files`<br>`delivery/files.py` | Prepare verified files for a host-owned transfer lease | deliver · space | H any→E | selection → offer | frozen selection and host | Extend to leased representations |
| C98 `command.delivery.zip`<br>`delivery/zip.py` | Prepare a temporary ZIP for a host-owned transfer lease | deliver · space | H any→E | selection → offer | same frozen selection and host | Extend temporary ZIP to leased representations |

### 4.3 Standard operations

The function column reports the current classification. Routes and exit conditions state the intended use. Output names cover possible cases, including evidence. The target adds an explicit assessment to selection and validation operations where the current definition hides it.

#### 4.3.1 Discovery and extraction

| ID and definition | Purpose | Function | Binding and route | Input → output | Basis | Decision |
|---|---|---|---|---|---|---|
| O01 `operation.source.check`<br>`external/source/check.py` | Observe a declared source and qualify the selected publication scope | discovery | S E | locator, query, baseline, index, listing, location, material, retained, destination → assessment, evidence, selection, material, acquisition_evidence, listing, report | C01,03,09–11 or supplied evidence | Revise bounded traversal and scoped assessment |
| O02 `operation.material.acquire`<br>`originals/material/acquire.py` | Select the declared acquisition route and identify its readable result | acquisition | S E→O | locator, query, retained, claim → material | O03 or O04 | Keep common dispatch, no forced commit |
| O03 `operation.material.acquire_http`<br>`originals/material/acquire_http.py` | Acquire and identify an HTTP representation with inspection evidence | acquisition | S E→O | locator, query, retained, claim → material | C01,03,07,08 | Keep guarded HTTP case, share checked bytes |
| O04 `operation.material.acquire_file`<br>`originals/material/acquire_file.py` | Read and identify a delivered file with physical inspection evidence | acquisition | S E→O | locator, claim → material | C06–08 | Keep local file case with occurrence claim |
| O05 `operation.material.receive`<br>`originals/material/receive.py` | Retain a remote material and validate its acquisition and attribution evidence | acquisition | S E→O | locator, query, destination, retained, claim → reference, material, assessment, inspection, evidence, receipt | C01,04,07,08 | Keep as streaming acquisition with mandatory retention |
| O06 `operation.series.extract_workbook`<br>`records/extraction/workbook.py` | Decode, select, interpret and validate workbook observations | extraction | S O/T→R | material/physical/tables, issue → dataset, assessment | C16,26–28 | Revise selectors, return scope and certificate |
| O07 `operation.series.extract_document`<br>`records/extraction/document.py` | Decode or convert a document and validate interpreted observations | extraction | S O/T→R | material/physical/tables, issue → dataset, assessment | C22 if needed, C17,26–28 | Revise to separate conversion and AI |
| O08 `operation.series.extract_structured.json`<br>`records/extraction/structured/json.py` | Interpret JSON physical evidence through the selected series | extraction | S O→R | material/physical/tables, issue → dataset, assessment | C18,26–28 | Revise to share decoded JSON and selection |
| O09 `operation.series.extract_structured.csv`<br>`records/extraction/structured/csv.py` | Interpret delimited physical evidence through the selected series | extraction | S O→R | material/physical/tables, issue → dataset, assessment | C19,26–28 | Keep explicit source CSV, distinct from R replay |
| O10 `operation.series.extract_structured.dbf`<br>`records/extraction/structured/dbf.py` | Interpret DBF records through the selected series | extraction | S O/technical→R | material/physical/tables, issue → dataset, assessment | C20,26–28 | Revise technical input case, require approved metric binding |
| O11 `operation.timeseries.adjust`<br>`calculations/timeseries/adjust.py` | Validate, estimate and diagnose a seasonal adjustment | calculation | A R→R.derived | series → adjustment, diagnostics | C37–39 | Keep estimate and diagnosis together |
| O12 `operation.calculation.apply_table`<br>`calculations/timeseries/adjust_table.py` | Apply independent adjustments across a bounded table partition | calculation | A R→R.derived | table → results, outcomes | C35, O11 | Keep table partition and independent outcomes |
| O13 `operation.constraints.restore`<br>`calculations/constraints/restore.py` | Restore and certify numerical values through bounded inference waves | calculation | A R→R.derived | datasets → dataset | C45–54, bounded waves | Keep scientific ordering, add derived output contract |
| O14 `operation.product.retain`<br>`wiki/product/retain.py` | Prepare, render and retain a product, with optional requested delivery | persistence | P R/U/W→W | dataset, destination, view, product, reference, named_destination, expected_destination → product, reference, delivery_receipt | C55–56, C59, optional C60 | Split pure rendering N13 and explicit retention. Remove optional delivery branch |
| O15 `operation.release.publish`<br>`wiki/release/publish.py` | Prepare and commit publication of an exact accepted edition with explicit preconditions | publication | P W | edition, expected_token, transition_id, reason, evaluated_at, predecessor → intent, publication, receipt | C73,64 | Keep exact publication, route replace and withdraw explicitly |
| O16 `operation.series.acquire`<br>`originals/series/acquire.py` | Acquire the complete selected set of series materials | acquisition | S E→O | selection, locator, query, transfers → materials, outcomes, observations | O02 or C01,03/04,07–08 | Revise per-occurrence results and reuse, no default save |
| O17 `operation.series.extract_any`<br>`records/extraction/select.py` | Select a supported physical route and produce qualified observations | extraction | S O/T→R | material, physical, tables, issue → dataset | O06–10 or O18, C27–28 for tables | Keep dispatcher, validate entrance and expose assessment |
| O18 `operation.series.extract_archive`<br>`records/extraction/archive.py` | Extract admitted archive members and combine their observation evidence | extraction | S O→R | material, physical, tables, issue → dataset | C12–14, C16/20 and C26–28 or O17 | Revise selective unpack and expose validation |
| O19 `operation.series.extract_structured`<br>`records/extraction/structured/select.py` | Select a declared structured format and interpret its tables | extraction | S O→R | material, physical, tables, issue → dataset, assessment | C18–20,26–28 | Merge dispatch into O17 after caller cutover. Remove redundant generic selector |

#### 4.3.2 Observations, calculations and packaging

| ID and definition | Purpose | Function | Binding and route | Input → output | Basis | Decision |
|---|---|---|---|---|---|---|
| O20 `operation.observations.merge`<br>`records/assembly/merge.py` | Combine compatible source histories through the standard merge contract | extraction | S R | datasets → dataset | C30 | Keep native union after issue-level qualification |
| O21 `operation.observations.validate`<br>`records/validation/observations.py` | Qualify a dataset through its selected scientific validation | validation | S R | dataset → dataset | C28 | Revise to expose full scoped assessment |
| O22 `operation.observations.align`<br>`universe/alignment/observations.py` | Apply source correspondence rules to a qualified dataset | integration | S R→aligned | dataset → dataset | C29 | Move to records/harmonisation, return comparable result and assessment |
| O23 `operation.dataset.retain`<br>`processing/dataset/retain.py` | Encode and retain a portable typed dataset | persistence | H any | dataset, destination → reference | C57,59 | Keep portable retention distinct from R |
| O24 `operation.dataset.ingest`<br>`processing/dataset/ingest.py` | Persist a qualified dataset through an admitted writer | persistence | H R | dataset, destination → reference | C62 | Keep optional dataset sink |
| O25 `operation.calculate.change`<br>`calculations/change.py` | Apply the declared change calculation to observations | calculation | A R→R.derived | observations → dataset | C40 | Revise lineage and storage eligibility |
| O26 `operation.calculate.ratio`<br>`calculations/ratio.py` | Apply the declared ratio calculation to compatible datasets | calculation | A R→R.derived | numerator, denominator → dataset | C41 | Revise approved denominator checks and provenance |
| O27 `operation.calculate.formula`<br>`calculations/formula.py` | Apply the declared scientific formula to a dataset | calculation | A R→R.derived | dataset → dataset | C44 | Extend for approved subtotal binding |
| O28 `operation.calculate.index`<br>`calculations/index.py` | Apply the declared index calculation to observations | calculation | A R→R.derived | observations → dataset | C42 | Keep explicit base and gaps |
| O29 `operation.calculate.flow`<br>`calculations/flow.py` | Derive periodic flows through the declared calculation | calculation | A R→R.derived | observations → dataset | C43 | Keep reset policy and source period |
| O30 `operation.archive.retain`<br>`delivery/archive/retain.py` | Pack and retain an archive, with optional requested delivery | persistence | H O/W | members, destination, named_destination, expected_destination, expected → reference, manifest, assessment, receipt, coverage, delivery_receipt | C15,59, optional C60 | Separate materialisation, keep durable user archive |
| O31 `operation.dbf.export_csv`<br>`readables/dbf/export_csv.py` | Export and retain CSV and preservation evidence as coherent products | conversion | S O→technical | material, policy, destination → csv_reference, evidence_reference, physical_assessment, summary, receipts | C21,59 | Split pair preparation from optional persistence, preserve restoration |
| O32 `operation.observations.history`<br>`records/selection/history.py` | Resolve revisions, select observations and validate the resulting history | extraction | S R | datasets, policy, query → dataset, assessment, decisions | C32,31,28 | Keep revision decisions and eligibility on selected history |

#### 4.3.3 Execution, Wiki, model and delivery

| ID and definition | Purpose | Function | Binding and route | Input → output | Basis | Decision |
|---|---|---|---|---|---|---|
| O33 `operation.processing.apply`<br>`processing/apply.py` | Compile admitted selective decisions into one finite execution graph | coordination | G any | assessment, requests → results, outcomes | C24, explicitly bound command set | Restrict to finite decisions, retain diagnostic uses. Avoid universal routing through this operation |
| O34 `operation.product.build`<br>`wiki/product/build.py` | Assemble, qualify and seal the independently specified product edition | projection | P W | requirements, members, basis → edition, candidate, assessment, manifest | C63,71–72 | Keep exact candidates and edition seal |
| O35 `operation.delivery.deliver`<br>`delivery/deliver.py` | Deliver the requested exact edition with bounded member effects and explicit partial outcomes | delivery | H W→E | intent → delivery | C77–80 | Keep durable edition delivery, distinct from short lease |
| O36 `operation.product.member`<br>`wiki/product/member.py` | Retain a requested representation and bind its exact logical product member | projection | P R/W→W | dataset, key, profile, destination → member, reference | O14, C81 | Keep binding, share a prepared representation |
| O37 `operation.regional_mart.admit_inputs`<br>`wiki/regional_mart/admit_inputs.py` | Pin one completed prepared-input snapshot against its exact declared identity | validation | X R→W | data_root, snapshot_id → snapshot | C83 | Extend to accepted transient inputs and persistent snapshot |
| O38 `operation.regional_mart.assemble`<br>`wiki/regional_mart/assemble.py` | Assemble a covered regional matrix from the exact selected inputs | projection | X R→W | snapshot, profile_id, geography, date_from, date_to, expectation → dataset, assessment, observed_coordinates | C84 | Revise for period profiles using accepted facts |
| O39 `operation.regional_mart.retain_bundle`<br>`wiki/regional_mart/retain_bundle.py` | Seal an exactly verified regional workbook bundle in retained storage | persistence | X W | dataset, allow_partial, member keys and profiles → four references and four bound members | C85–86,59,81 | Preserve coherent bundle, split rendering from writes |
| O40 `operation.product.prepare`<br>`wiki/product/prepare.py` | Prepare one accepted product view for downstream representations | projection | P R/U→W | dataset → view | C55 | Revise for qualified inputs and property plan |
| O41 `operation.product.representation_coverage`<br>`wiki/product/coverage.py` | Observe the confirmed representations in a requested set | validation | P W | expectation, references, outcomes → coverage | C88 | Keep expectation and representation proof |
| O42 `operation.artifact.materialize`<br>`delivery/artifact/materialize.py` | Deliver exact retained bytes and return the destination receipt | delivery | H any→E | reference, destination, expected_destination → receipt | C60 | Keep confirmed materialisation |
| O43 `operation.timeseries.aggregate`<br>`calculations/timeseries/aggregate.py` | Aggregate a typed series with explicit period evidence | calculation | A R→R.derived | series, conversion → series, periods, assessment | C89 | Keep period evidence and derived basis |
| O44 `operation.rosstat.population.extract`<br>`records/extraction/population.py` | Extract region and municipality records from one annual release | extraction | X O→R | material, issue → regions, municipalities, metadata, assessment | C90 plus attribution | Generalise to operation.records.extract_group, bind Rosstat pair, remove publisher ID |
| O45 `operation.readables.restore_dbf`<br>`readables/dbf/restore.py` | Recover the physical DBF table from its verified technical pair | conversion | S technical | csv, companion, claim → physical, evidence | C91 | Rename to operation.technical.restore_dbf and keep proof |
| O46 `operation.records.open`<br>`records/interpretation/open.py` | Read and qualify a complete record member for a specific use | extraction | S R | material, claim → rows, evidence | C92, new reconstruction and C28 | Split verified rows from accepted dataset by named cases |
| O47 `operation.universe.integrate`<br>`universe/integration/commit.py` | Reconcile admitted observations and commit one verified model snapshot | integration | H R→U | request → snapshot | C93 | Keep optional admission and snapshot, require reviewed contribution |
| O48 `operation.universe.slice`<br>`universe/selection/slice.py` | Project a pinned model scope with contributor evidence and gaps | extraction | H U | request → slice | C94 | Keep conditional query |
| O49 `operation.universe.derive`<br>`universe/derivation/commit.py` | Commit a derived revision with exact parent evidence | calculation | H U | request → snapshot | C95 | Keep conditional model derivation |
| O50 `operation.comparison.prepare`<br>`calculations/comparison/prepare.py` | Prepare matched office and population operands from records or an integrated slice | calculation | A R/U | offices, population, correspondence, scope, slice → numerator, denominator, gaps, proof | C96 | Revise operand binding via neutral specification |
| O51 `operation.delivery.files`<br>`delivery/files.py` | Prepare verified files for a host-owned transfer lease | delivery | H any→E | selection → offer | C97 | Keep host authority, include temporary inputs |
| O52 `operation.delivery.zip`<br>`delivery/zip.py` | Prepare a temporary ZIP for a host-owned transfer lease | delivery | H any→E | selection → offer | C98 | Keep host authority, share same selected members |

### 4.4 Scenarios and cascades

Scenario definition paths start at `actions/scenarios/`. Cascade paths start at `actions/`.

| ID and definition | Owner, route and current inputs → outputs | Purpose, dependencies and decision |
|---|---|---|
| S1 `scenario.series.refresh` · `scenarios/series/refresh.py` | S, E/O/T/R→R/W. Listing, material, physical evidence, tables or dataset → dataset, assessment, optional references and product | Revise `series/_recipe.py`. Use O01, O16, O17, O21, O22, O14 as applicable. Preserve native output and edition identity across repeated months. Replace ambiguous `reference` and Boolean flags with explicit uses. |
| S2 `scenario.analysis.prepare` · `analysis/prepare.py` | A/P, R/U→R/W. Alternative calculation inputs or managed edition inputs → selected outputs, optional product and reference | Revise `analysis/_recipe.py`. Replace the union of 16 alternatives as a user contract with the selected child contract. Keep managed O34 formation and explicit analytical result distinct. |
| S3 `scenario.release.publish` · `release/publish.py` | P/H, W→W. O15 inputs → intent, publication and receipt | Keep as a required publication scope inside K2. Generate ports from O15. Remove separate routing decisions. |
| S4 `scenario.product.member` · `product/member.py` | P, R→W. Dataset, key, profile, destination → member and reference | Keep as a required, independently diagnosable member in K2. Delegate fully to O36. |
| S5 `scenario.archive.originals` · `archive/originals.py` | S/H, E/O→durable archive. Members, selection or discovery plus expected set and destination → reference, manifest, coverage and receipts | Keep `archive/recipe.py` for a requested durable archive. Share O01/O16 bodies. Use O52 alone for temporary ZIP. |
| S6 `scenario.regional_mart.build` · `regional_mart/build.py` | P, R→W. Prepared inputs, profile and requirements → assessment, matrix, observed coordinates, edition | Revise `regional_mart/recipe.py`. Cover actual period profiles through O37–39 and O34. Support transient render without mandatory sealing when no edition is requested. |
| S7 `scenario.kep2.render` · `kep2/render.py` | P, R→W/E. Dataset, expectation, destination → selected XLSX/CSV references, optional receipts and coverage | Keep one O40 view and O41 coverage. Split rendering from O14 retention and O42 delivery. Omit unrequested representations. |
| K1 `cascade.sources.refresh` · `cascades/sources/refresh.py` | S, multiple series E/O/T/R→R/W. Members with policies → results and outcomes | Revise `cascades/_composition.py` and `_members.py`. Align explicit Call/CollectCall and MapCall forms. Preserve bounded windows, required membership, failed children and demand-specific cancellation. |
| K2 `cascade.analysis.release` · `cascades/analysis/release.py` | P, R/W→W. Accepted members or scenario requests plus basis, requirements and slot → outcomes, edition, publication, receipt | Keep `cascades/analysis/_recipe.py:13–76`. Validate each member and respect S4, S2 and S3 barriers. Block strict publication on an incomplete set even when some children succeed. |

### 4.5 Locally activated operations and other entrances

| ID | Owner and current contract | Migration |
|---|---|---|
| X1 `operation.analytical.retain_file` | `actions/operations/originals/material/retain_local.py:10–21`. H, location + destination → byte reference, receipt. C06 + C59. Used in `sdk/analytical/execution/context.py:255–267` and `frank_directory.py:161`. | Fold untyped local copy into explicit C06 + C59. Only permit an O claim after identification. Remove overlay object. |
| X2 `operation.analytical.receive_file` | Same module, lines 23–35. S, local locator + destination → identified material, reference, receipt. O04 + C59. `sdk/analytical/forms/banking.py:137`. | Compose O04 with N05 below. Remove separate overlay and retain staged leases. |
| X3 `operation.analytical.retain_archive_members` | `actions/operations/originals/archive/retain_members.py:15–34`. O, selected container + destination → member references, outcomes, inventory and assessment. `sdk/analytical/forms/exports.py:246–286`. | Fold into the bounded member case of N05 using C12–14 and C59. Preserve partial results, container lineage and limits. Delete overlay after parity. |
| M1 `build`, `sources_batch` | `sdk/space/api.py:110–148`. Goal declarations or children → managed result | Lower into the multi-root request. Eliminate the separate batch executor after policy parity. Keep transfer authority in `offer`. |
| M2 `cbr_originals` | `sdk/analytical/catalog.py:144`. Series and period → selected O and optional package | Lower to O01, O16, N05 and chosen delivery. Separate listing from validation. |
| M3 `frank_rg` | Same, line 152. Local family selection → admitted files, inventory, archive | Use local inventory and N05. Keep C65–66 opt-in and separate. |
| M4 `dbf_csv` | Line 168. Form, issue and preservation policy → technical pair | Move to O31 and technical restore, then lease or retained technical artifact. |
| M5 `banking_forms` | Line 194. Forms, periods and scope → reports | Bind explicit form eligibility and O17, approved calculations, projection and edition. |
| M6 `industry_apk` | Line 212. Industry and date choices → analytical product | Retain industry classification and portfolio rules in CBR. Move selection and calculations to declared inputs. |
| M7 `escrow_history` | Line 232. Issues and geography → history and reports | Use O32 and domain-bound coverage. Preserve historical formats and gaps. |
| M8 `kep2` | Line 249. Monthly profile and formats → selected representations | Converge on S7 for the same profile. |
| M9 `regional_mart` | Line 261. Period profiles or pilot → verified books | Converge on S6 with distinct profile requirements. |
| M10 Density and Universe short forms | `sdk/space/planning/goals.py:16–34` and `execution/operations.py:78–98`. Pair or slice → ratio, table or snapshot | Bind O50 and O26 to the existing neutral calculation. Delegate optional model calls to O47–49. Eliminate source-specific branches. |

M2–M9 are eight SDK task specifications. They express presets and host options. They do not increase the scenario count. Retire a preset's business code once all its settings are represented by typed request fields and a regression fixture.

### 4.6 New or newly standardised definitions

The proposed IDs below are design decisions. “New” refers to the callable contract. Several reuse existing readers, effects or methods. Avoid creating a new handler when one of the catalogued commands already implements the procedure.

| ID | New contract and owner | Source, input → output | Dependency, acceptance and first stage |
|---|---|---|---|
| N01 | `command.inventory.inspect` · common storage command | H, O/T/R/W or U metadata, route + cut + page → typed candidates, gaps, cursor | Existing index, bounded read authority, distinguish missing from inaccessible. P3 |
| N02 | `operation.inventory.inspect` · discovery | S/H, requested series/profile/issues/use → local availability and qualification plan | N01 + C23–24, optional content verification, no HTTP. P3 |
| N03 | `operation.processing.assess` · validation | G, goal + observations + policy → decision set, reasons and required work | C23–24, independent of performing the work. P3 |
| N04 | `operation.originals.open` · acquisition | S/H, pinned O ref or selected slot → identified material and evidence | C06–08, check selected occurrence and identity. E file import remains O04. P3 |
| N05 | `operation.originals.retain` · persistence | S/H, accepted material or selected exact members + destination → O refs, outcomes and receipts | C59 after identification, optional bounded C12–14 member case. No fetch. P3, X3 migration P20 |
| N06 | `command.records.encode` · domain profile via common codec | S/A, validated R + profile and projection → sealed table group and descriptor | Validate scope, grain, order and proof. Reuse shared codecs. P4 |
| N07 | `operation.records.encode` · projection | S/A, R → independently exportable verified table group | C28 or verified result certificate, N06 and structural verification. No write. P4 |
| N08 | `command.records.commit` · common storage effect | H, verified group + slot and expected generation → accepted references and receipt | Existing managed store, coherent group visibility and reconciliation. Use C59 for immutable bytes where appropriate, one effect owner per logical write. P4 |
| N09 | `operation.records.retain` · persistence | S/A/H, dataset or encoded group → managed R refs and receipt | N07 when needed, N08. No implicit O or normalised copy. P4 |
| N10 | `command.records.reconstruct` · domain reader | S/A, C92 rows + evidence + profile → candidate dataset, restored scope and losses | O46 calls C92 → N10 → matching validator. Require exact identity only on a lossless profile. P4/P9 |
| N11 | `command.observations.standardise` · shared evaluator | S, validated native R + property set → enriched source dataset, assessment and application proof | Preserve all native fields. Evaluate only declared closure. P10 |
| N12 | `operation.observations.standardise` · harmonisation | S, R → requalified R with permitted additions | N11 + native and new grain checks. Standalone early/late call. P10 |
| N13 | `operation.product.render` · projection | P, qualified dataset or prepared view → verified leased representation | O40 where needed, C56, product verifier. Supply O14, O51 or O52 without intermediate retention. P13 |
| N14 | `operation.publication.transcribe` · conversion | S/H, E/O material + declared AI profile → T value, anchors and review status | C16/17 as applicable, qualified C25, checks and optional explicit storage. Capability gated. P20 |
| N15 | `command.coverage.observe` · domain-bound coverage | S/P, expected groups + actual evidence → per-group observations | Replace C87 with the escrow binding as first case. Keep C88 for physical representations. P19 |
| N16 | `command.records.extract_group` and `operation.records.extract_group` · grouped extraction | S, material + issue → declared named table group, metadata and assessment | Generalise C90/O44 only where a release has dependent outputs. Preserve the region/municipality atomic contract. P22 |
| N17 | `command.technical.restore_dbf` and `operation.technical.restore_dbf` · conversion | S, exact CSV, companion and claim → physical evidence | Replace C91/O45. New identifiers, existing restoration algorithm and checks. P20 |
| N18 | `operation.readables.open` · verified AI rendition | S/H, T ref or admitted transcription and descriptor → anchored transcription with verification, limitations and source evidence | C06 plus profile validation. Admit direct parsing without reacquiring O. P20 |
| N19 | `operation.readables.retain` · persistence | S/H, admitted AI transcription and exact source evidence → T ref and receipt | Validate anchored content and review status, commit through existing artifact/space authority. No original copy presumed. P20 |

No separate FNS command vocabulary. Extend O01 for discovery-only, listing comparison and checked material cases. Expose metric resolution as a pure catalog query. Expose a single property with N12 and comparative qualification with O22. Acquire a particular HTTP material with O03. A registered direct stream to durable storage remains O05. A model candidate is an output projection of O22 with explicit model restrictions, without invoking O47.

## 5. Repository ownership after migration

### 5.1 Files and dependency direction

Paths in this table are target locations. Create a listed file only when its assigned behavior first lands. Maintain existing owners wherever they already supply the behavior.

| ID | Package or file | Sole responsibility and migration |
|---|---|---|
| F01 | `shared/data/datasets/`, `shared/data/selection.py`, `shared/data/expectations/`, `shared/data/qualifications/` | Keep typed values, predicates, source/derived/aligned identities, scope proofs and exact comparison. Add `datasets/statistical.py` and `datasets/coverage.py` for missing neutral types. |
| F02 | `shared/data/harmonisation/{specs,selection,evaluate,quantity,proof}.py` | New immutable statistical types, property dependencies, exact numeric conversions, application receipts and pure evaluator. No imports from SDK, domain packages or physical parsers. |
| F03 | `shared/reference/geography/`, `shared/data/space/`, `shared/data/codecs/` | Dated territory resolution, storage positions, profile types, portable schemas, safe inverse decoding. Reference content is pinned independently of display strings. |
| F04 | `actions/model/{domains,transitions,parameter_profiles}.py`, `actions/catalog/{assembly,transitions,validation,statistics}.py` | Link series to declarations, compile invariant-checked lookup and transition indexes. New `statistics.py` projects domain-owned lists. |
| F05 | `actions/commands/{inventory,records,observations,technical}/` and corresponding `_manifest.py` at commands root | Typed definitions for N01, N06, N08, N10, N11, N17. Keep effect handlers in `core/commands`. Source methods are bound by `CommandSpec`. |
| F06 | `actions/operations/{originals,records,processing,wiki,delivery,technical,universe}/` | Place definitions beside local recipes. Add `records/harmonisation/{standardise,align}.py`. Remove the old alignment module after changing imports. Replace `_transitions.py` name switches by typed constructors and owned cases. |
| F07 | `actions/preparation/{goals,selection,sharing,lowering}.py` with existing `compilation.py`, `dependencies.py`, `transitions.py` | Pure goal normalisation, finite alternatives, sharing and lowering. Move the reusable pure solver from `sdk/space/planning/solver.py` here. Read observed inputs through values. |
| F08 | `actions/plan/`, `actions/scenarios/`, `actions/cascades/` | Preserve sealed graph, typed uses, explicit member policies and registered purpose. Narrow recipes. No direct file or network access. |
| F09 | `core/processing/`, `core/commands/`, `core/storage/space/`, `core/formats/` | Keep assessment, physical inspection, storage transactions and command adapters. Add technical inventory and record handlers. Move generic managed read/write mechanisms here from SDK. |
| F10 | `core/execution/`, `core/effects/`, `core/observability/`, `core/notifications/` | Schedule, admit, own resources, settle effects, retain facts and dispatch optional consumers. No publisher switch or statistical rule. |
| F11 | `domains/<domain>/common/indicators.py` or `common/indicators/<family>.py` | Author the **actual harmonised indicator lists**. Use one file for simple domains. Split CBR by lending, reporting forms, network and other families. Export one immutable sequence per domain. |
| F12 | `domains/<domain>/series/`, `common/`, `methods/{publications,tables,interpretation,validation,records,alignment}/` | Declare input profiles, parser maps, field-to-indicator bindings and dated requirements. Implement irregular parsing and inverse formats through standard methods. |
| F13 | `domains/<domain>/{calculations,products}/`, `actions/catalog/neutral.py`, `actions/products/regional_mart/` | Own approved source calculations, product requirements and multi-source policies respectively. Products consume statistical IDs and accepted values. |
| F14 | `sdk/{client,machine,processing}.py`, `sdk/space/{api,session,contracts}.py`, `sdk/space/results/` | Freeze client intent, bind a root and host, submit plans, return typed results, expose discovery and leases. Remove secondary business routing, scientific aliasing and implicit writes. |

### 5.2 FNS layout and ownership

| ID | Paths below `domains/fns/` | Action |
|---|---|---|
| F15 | `domain.py`, `routes.py`, `series/{legal_entities,sme}.py` | Keep the two registered targets. Bind the lists, extraction plans, readers, property requirements, applicable dates, capabilities and error contracts. |
| F16 | `common/indicators.py`, `common/bindings.py`, `common/record_profiles.py`, `common/calendars.py` | Create canonical entries, dated field bindings, R1–R5 layouts and bidirectional date rules. Keep the existing `common/mappings.py` as the layout authority. Reduce `semantics.py` to native definitions and derived views of the lists. |
| F17 | `common/publications.py`, `methods/publications/{requests,discovery,selection,assessment}.py` | Extend typed page discovery and asset identity. HTTP and permissions stay with common providers. |
| F18 | `methods/tables/{legal_entities,legal_rows,sme}.py` and `methods/interpretation/{legal_entities,sme}.py` | Return native tokens, coordinates, observation evidence and validation inputs. Eliminate the temporary CSV and duplicate JSON passes. |
| F19 | `methods/validation/{observations,sme}.py`, `methods/records/{legal_entities,sme}.py` | Keep arithmetic checks and profile-dependent revalidation. New reader/writer bindings replace FNS branches in product and SDK code. |
| F20 | `methods/alignment/{legal_entities,sme}.py` | Replace ad hoc row rewrites with bindings to one evaluator. Keep a domain callback only for a documented irregularity. |
| F21 | `calculations/{stock_share,stock_change,register_subtotals}.py`, `products/{legal_entities_regional,sme_regional}.py` | Retain real IDs, register approved subtotal formulas, set input needs by use. Update `_manifest.py` and `errors/` with each change. |

The intended import direction is from SDK and clients to public preparation and the execution service. The catalog loads explicit domain declarations. Domain code consumes shared types and action contracts. Runtime resolves bound methods through the existing method references. Neutral types never import concrete registries. A new simple source should require a series record, parser binding, statistical declarations and fixtures. A new action or an SDK edit needs a separate functional reason.

## 6. Statistical handover and the distributed indicator catalog

### 6.1 Domain lists define the statistical vocabulary

**Author a finite list of Stratbox indicators in each responsible domain.** A list of source column aliases, workbook titles or output sheets cannot answer “which indicators does Stratbox know?”. The first-class object is an economic concept with a stable ID and an explicit definition. A second list binds dated source fields to a concept and dimension values. A third, generated view exposes available series and display choices across domains. Only the first two are authored.

| ID | Authoritative proposed entry | Required meaning and axes | Initial binding or restriction |
|---|---|---|---|
| I01 | `cbr.credit.portfolio` · Loan portfolio | Outstanding debt stock at a date. Borrower perimeter, loan segment, currency basis, territory, lender scope, rights treatment and valuation perimeter. | Corporate `01_05_D` total with reviewed perimeter. Mortgage total is another permitted slice only after its rights treatment is identified. |
| I02 | `cbr.credit.overdue_portfolio` · Overdue loan portfolio | Overdue component of the debt stock, same applicable axes. Preserve the precise delinquency definition. | Corporate `table_4` means overdue rouble debt. Mortgage `table_6` supplies the corresponding local label. Verify definitions before comparison. |
| I03 | `cbr.credit.issuance` · Loans issued during the period | Flow over an interval with explicit start, end and accumulation basis. Include borrower, sector and denomination. | Activity issuance tables only after the contradiction in `sme_by_activity.py` is resolved. |
| I04 | `cbr.credit.overdue_share` · Share of overdue debt | Ratio I02/I01 at a matching cut and perimeter. Denominator must be positive. | A separate declared calculation. Record the ratio and percentage display policy. Never sum ratios. |
| I05 | `fns.1yur.not_ceased` · Legal entities that have not ceased activity | Stock of legal entities by territory and legal kind. | Y1. Includes entities in proceedings. |
| I06 | `fns.1yur.bankruptcy_proceedings` · Legal entities in bankruptcy proceedings | Stock, definition-specific status population, legal kind. | Y2. Preserve breaks and availability limits. |
| I07 | `fns.1yur.ceased_bankruptcy_liquidation` · Legal entities liquidated through bankruptcy | Published count with unresolved accumulation interval. | Y3. Restricted time operations. |
| I08 | `fns.sme.registered` · Registered SME subjects | Stock with entity class and size as two separate axes. | M01–M09 and three qualified calculated slices. Each selectable member has a distinct catalog key. |
| I09 | `rosstat.population.resident` · Resident population | Stock by source date, territorial level, boundary and population definition. | Keep preliminary and bulletin contributions apart until edition policy selects one. |
| I10 | `minfin.budget.revenue` · Budget revenue | Flow by budget perimeter, classification and interval. | A cumulative amount and an individual month have different time bases. |
| I11 | `frank_rg` · initially empty reviewed list where meaning is unknown | Recognised file families remain discoverable as source material. | Add only after inspection of the particular delivered table and its meaning. |

These are proposed catalog entries, not a declaration that all example sources have already been qualified. In particular I01 and I02 get separate IDs because a principal statistical question changes. Region, currency and borrower segment vary independently within them. Whether a change merits another ID is tested by asking whether two values answer the same economic question under an explicit axis value. A stock versus an issuance, or entities in a procedure versus completed liquidations, fails that test. A microenterprise versus a small enterprise is a size selection. Keep the distinction between an aggregate and an unspecified dimension. One is an explicit published population and the other is a gap.

An indicator under one domain has one definition authority. A second domain that can measure the same concept references its ID through an explicitly reviewed correspondence, keeping a separate source binding, definition and evidence. Resolve cross-domain references during catalog assembly. Do not import one domain's parser into another. If equivalence is uncertain, expose related but separate concepts. A neutral formula or cross-source correspondence belongs beside the existing neutral calculation specifications. Do not duplicate the original indicator text in a central register.

### 6.2 What developers must put in the lists

| ID | Record and location | Required fields and invariant |
|---|---|---|
| I12 | `IndicatorSpec` in `common/indicators.py` or a family module | `id, owner, definition_id, meaning, population, measure_kind, time_basis, frequency, allowed_dimensions, required_dimensions, unit, scale, aggregation, allowed_uses, titles, short_titles, unit_titles, aliases`. Explicit Russian and English entries for titles and units, including population restrictions. One active definition per qualified scope. |
| I13 | `MemberSpec` by a concept, generated from explicitly admissible coordinates | Stable key of concept plus sorted axes. Full and short RU/EN names or reviewed templates and localised dimension terms. Reported, computable and unavailable cases are visible. Never generate a Cartesian product of impossible members. |
| I14 | `FieldBinding` in `common/bindings.py` or family equivalent | `series, asset, schema, layout, effective_span, native_role, qualifiers, native_unit, native_scale, indicator_id, definition_id, dimension_values, calendar_rule, territory_rule, quantity_rule, restrictions`. Distinct from physical coordinates. |
| I15 | `ExtractionSpec` bound from the series | `part, member_patterns, layout_guards, sheets, sections, row_keys, column_roles, native_dates, controls, exclusions, parser_method`. A simple JSON source can supply a literal mapping. |
| I16 | `RecordProfile` | `id, kind, schema, order, key, projected_roles, status_encoding, evidence_requirements, writer, inverse, loss_policy, eligible_uses`. Specify exactly what an isolated table can prove. |
| I17 | `RuleSpec` | Property ID, prerequisites, method, effective scope, actual references, application shape, output kind, exact arithmetic, required checks and conflict policy. Source bindings provide the one approved target unit and scale. |
| I18 | `CatalogProjection` in `actions/catalog/statistics.py` | Immutable indexes by ID, domain, language, synonym, source role, dimensions and date. Emit bindings and limitations. Rebuild from domain declarations at snapshot creation. No separately edited master list. |

An example source binding in design notation follows. Literal strings in a production `titles` mapping must be reviewed in both languages. Here `titles` references the single localised card so that two sources cannot drift in wording.

```python
IndicatorSpec(
    id="cbr.credit.overdue_portfolio",
    owner="cbr", definition_id="overdue_principal_at_reporting_date",
    titles=credit_titles.overdue_portfolio,
    measure_kind="stock", time_basis="as_of", unit="RUB", scale=10**9,
    required_dimensions=("borrower", "denomination", "perimeter", "territory"),
    aggregation="same_cut_disjoint_populations_only",
)
FieldBinding(
    series="cbr.corporate_lending.corp_debt_subj",
    asset=debt_subject_asset, layout=reviewed_layout, native_role="table_4",
    qualifiers={"component": "overdue", "denomination": "rub"},
    native_unit="RUB", native_scale=10**6,
    indicator_id="cbr.credit.overdue_portfolio",
    quantity_rule="exact_scale", territory_rule="dated_reporting_perimeter",
)
```

The numeric target above is a proposed reviewed-field example. It does not impose billions on all CBR amounts. Bind the definition only after confirming the publisher’s coverage. Keep the target standard on the concept or its explicit effective definition. A field binding may state a stricter input guard but cannot select another target for the same definition. A domain can configure common defaults once and override a field only through an unambiguous dated definition. Reject contradictory active requirements at assembly.

Search by name returns candidates with ID, meaning, dimensions, unit, period, qualification and available sources. A search for bankruptcy returns I06 and I07. A selector for registered legal microenterprises resolves to I08 plus `entity_class=legal_entity, size=micro`. Save that resolved key in products. Test that changing a label alters only lookup/display dependencies. Keep a retired concept resolvable for pinned evidence, with a successor relationship and no automatic statistical substitution.

### 6.3 Two maps and one inspectable handover

1. **Compile demand in reverse.** Resolve concepts and axes to admissible native roles by source date, identify alternatives and missing coverage, and build an exact union of required observations, controls and section anchors. This lookup applies no statistical transformation to a workbook.
2. **Parse forwards.** Inspect the actual material. Resolve layout, select archive members and sheets, decode, locate native fields, preserve raw tokens and labels, and interpret the publisher's date, kind, unit and scale. Validate the native grain. The result is a standalone native table. Do not require a common territorial registry to obtain it.
3. **Run post-parse rules on the table.** N12 may add source-preserving properties. O22 may directly consume a validated native or enriched table and produce comparable candidates with restrictions. A prior N12 call is optional. Reuse an existing property only under a matching receipt. A permission to omit persistence never waives a scientific check.
4. **Fork by purpose.** N07/N09 encode or save approved R, a calculation produces R.derived, O40/N13 render W, and a future model consumes qualified contributions. A product can relabel, sort, display in another scale or use a closing date within its own specification. It may never change the domain standard or write its private interpretation back into source records.

| ID | Property requested independently | Minimum direct prerequisites | Result and guard |
|---|---|---|---|
| H1 | `role` | Validated native schema, issue and native field | Stable source role with its definition. Unknown fields retain original tokens. |
| H2 | `dimensions` | H1 and dated field qualifiers | Expand legal kind, entity, size, currency, classification or perimeter. Recheck uniqueness at the expanded grain. |
| H3 | `indicator` | H1 and the necessary H2 axes | Stable concept and definition. Check the effective population. Refuse ambiguous bindings. |
| H4 | `territory` | Native code, level, label, parent, perimeter and native date | Resolved ID and dated coverage from the pinned geography registry. Ambiguity produces an explicit unresolved fact. |
| H5 | `quantity` | H3, native unit, magnitude, numeric status and declared rule | Standard amount, unit, scale and exact conversion evidence. Incompatible dimensions or currency exchange require a different calculation. |
| H6 | `aligned_date` | Supported native date, series calendar and any declared role prerequisite | Additional date and rule identity. For SME no indicator names or geographic matching are required. |
| H7 | `names` | H3, needed H2 terms and languages | Resolved long and short labels and unit labels. Load names once per dictionary, join only for requested projections. |
| H8 | `comparable` | Purpose-specific required properties plus grain, coverage, conflict and use checks | Qualified contributions, unresolved members and explicit gaps. Full FNS requests require H1–H6 and the requested H7 languages. A single aligned date proves only H6. |

Support `properties=(...)` for N11/N12 and C29/O22. For O22 always add the minimum required for its declared comparison purpose. If the caller wants a limited property without comparative use, N12 supplies that exact contract. Internally compute a topological closure, batch compatible rules by schema and release, and retain separate proof for each property. No scheduler task per cell. A domain callback must declare inputs, added properties, dependencies and limits and return deterministic values and findings. Common mappings need no callback.

### 6.4 Statistical value, evidence and idempotence

| ID | Persisted or in-memory contract | Required behavior |
|---|---|---|
| V1 | Native key = series, issue, edition, table, territory namespace/level/code/perimeter, native measure, applicable axes and native instant or interval | Retain source label, token, native value, unit, scale, frequency, quantity kind, time basis, definition, locator and status. Revisions are candidates, never overwrites by coordinate. |
| V2 | Source-preserving addition = immutable native basis + property columns or side value + receipt | Original field, magnitude and time remain accessible. Revalidate grain and scope. No destructive in-place replacement. A profile that omits an addition must declare the omission. |
| V3 | Comparable key = concept, applicable definition or approved equivalence, complete axes, dated territory and perimeter, native instant/interval, quantity basis and compatible unit | Aligned date is an additional index. Keep multiple contributions and their native keys. Resolve revisions before selecting a unique display cell. Do not overwrite collisions. |
| V4 | Derived table = new calculation ID, method/configuration, output definition, coordinate, input occurrences, values and qualification | Preserve exact parents or their verified identities and receipts, required precision, missingness and origin. A derived result cannot masquerade as reported. |
| V5 | Property receipt = native content identity, subject subset, property, method/settings digest, effective definition, actual reference editions, input/output unit and basis, coverage and output identity | Same input and proof allow reuse. A changed rule requires recomputation from native inputs. If the native basis is missing, return `native_basis_required`. Reject circular or forged evidence. |
| V6 | Coverage = publication scope, expected request members, observed, explicit exclusions, missing, disputed, withheld, unavailable by design, controls and allowed uses | Unknown denominators remain open. No unrequested control becomes a primary observation. A subset certificate must cover the subset and its controls. |

Compute a same-currency conversion as `native_value × native_scale / standard_scale` using exact decimal or integer/rational arithmetic. For `1,250.500` million RUB the standard value at scale `10^9` is `1.250500` billion RUB. Repeating H5 leaves it unchanged. Keep both scale fields and the token. Converting a ratio to percentage points requires explicit quantity semantics. Conversion from EUR to RUB would require a rate, date and calculation. Preserve source precision, forbid silent rounding, reject conflicting row and header unit evidence, and pass missing or protected statuses without numerical substitution.

Separate the validity of the content from the right to reuse a live result. A new geography edition invalidates H4 and dependent outputs. Changed layout parsing invalidates affected native evidence. Changed RU text invalidates requested names and downstream presentations. A new date rule leaves source records valid. A formula change invalidates only its derived branch. Each decision still rechecks access, publication cut, effect preconditions and environment capability. A cached semantic identity is never an access grant.

### 6.5 Reopen records in a clean session

Use the existing storage owner for placement and atomic group publication. Resolve a registered route, edition, profile and selection identity. Store the clean statistical table and supporting admission metadata separately. A managed descriptor identifies schema, content digest, table group, profile, issue, edition, native key, units, declared scope, controls, origin, methods, reference uses, status encoding and parent evidence. Store operational details in supporting metadata. Preserve the visible table's statistical columns.

| ID | Input to O46 | Acceptance |
|---|---|---|
| R8 | Managed table with matching exact shell | Verify content, claim and group. Restore exact native identity when lossless. Verify the certificate scope or revalidate. Opening the parent file is unnecessary. |
| R9 | Approved wide profile plus sufficient column and issue evidence | Validate header, field order/aliases, code text, date, integer grammar, statuses and duplicate key. Invert only the admitted projection, attach row/column provenance, revalidate and declare losses. |
| R10 | Isolated table without side metadata | Accept only when an explicit profile and the table or provided claim establish enough identity for the requested use. Record the weaker evidence. A filename can propose a date, never certify authorship. Reject missing critical context. |
| R11 | Derived profile | Verify calculation signature and operand evidence. Restore the derived kind. Do not route into a source-only validator. |
| R12 | Incompatible or damaged table | Produce a precise defect and eligible alternatives. Rebuild only with explicit source permission. An offline request cannot cause a network retry. |

Inspect once, pass the sealed bytes to decode and validate, and reuse the resulting value. Distinguish exact round-trip identity from statistical equality over the declared projection. Preserve missingness explicitly, using a status field or an unambiguous companion. Never silently flatten withheld and absent into the same empty field. Store mutually dependent members together and expose the group only after verification. A failure leaves the prior visible generation intact.

## 7. First production target — two monthly FNS sources

### 7.1 Source cards and callable routes

| ID | 1-YUR | SME register |
|---|---|---|
| FNS1 Series, asset, table | `fns.1yur`, `main`, `legal-entities` | `fns.sme`, `statistics`, `counters` |
| FNS2 Registered prefix | `russia/authorities/fns/1yur` | `russia/authorities/fns/sme` |
| FNS3 Native issue | First of the month, from 2012-01-01. Use the actual report date. | Tenth of the month with separately recognised 2016-08-01. Use `stat_date`. |
| FNS4 External material | GET of selected XLS/XLSX or ZIP/RAR containing Part I | Read-only POST to the registered `statistics-proc.json` endpoint, form `statDate=DD.MM.YYYY` |
| FNS5 Native coverage | Reviewed Part I, legal form and geography. Exclude registration entries and unrelated sections. | Published register counts for levels 0, 1, 2. Employees, social enterprise and new registration fields outside this profile. |
| FNS6 Product | `fns.1yur.regional`, or selected regional period sheets | `fns.sme.regional`, or selected regional period sheets |
| FNS7 Independent quantity | Entity counts at scale 1, with Y3 restrictions | Count at scale 1, stock on the observed date |

The following is the proposed **per-source action surface**. IDs refer to the exact definitions in section 4. Each row is callable from its stated entrance independently of the earlier rows when the caller provides verified inputs. The same selection can drive both columns.

| Step | Public operation and command dependency | 1-YUR binding | SME binding | Exit and required checks |
|---|---|---|---|---|
| FN01 | Catalog `metrics.resolve` plus selected `SeriesSpec` | Y1–Y3, legal kind and dated applicability | M01–M09, entity class and size | Native roles, controls, coverage, issue candidates and unsupported combinations |
| FN02 | N02 via N01, C23, C24 | Check O and R1/R2 independently | Check O and R3/R4/R5 independently | Local inventory, validity, missing scopes, no publisher lookup |
| FN03 | O01 via C01, C03 if permitted, C09, C10 | `scan_legal` on index and bounded cards | `scan_sme` on the date control | Listing, typed selection, coverage and unresolved pages |
| FN04 | O01 comparison via C11, N03 via C24 | Link or exact asset comparison by occurrence | Compare list or exact POST response for the issue | Distinct updated-source and required-work decisions |
| FN05 | O03 or O16 via C01, C03, C07–08 | Actual selected attachment | Dated read-only response | Identified material, evidence, no implicit write |
| FN06 | O04 for local input, N04 for stored O | Verified workbook or container | Verified JSON or admitted local response | Exact source identity, stated versus verified date |
| FN07 | N05 via C59, or O05 for a requested stream | Preserve original archive unchanged | Preserve original response bytes | Reference and receipt, no statistical parsing unless independently requested |
| FN08 | O18 via C12–14 for containers | `select_archive_members`, one Part I worksheet file, then C16 | Inapplicable, reject archive alternative | Member evidence bound to container, no Part II decode |
| FN09 | O06 or O08 through O17, C16 or C18, C26 | `select_tables`, sheet and column plan | `select_records`, record and field plan | Selected native tables with coordinates and controls |
| FN10 | C27 then C28, standalone O21 | `interpret` then native validation | `interpret_counters` and `reconcile` | Validated R.source plus scope and conflicts. O17 includes these obligations. |
| FN11 | N07 via N06, N09 via N08 | R1 or R2 with applicable roles | R3, R4 or R5 with source dates | Table bytes or a separately committed table group |
| FN12 | O46 via C92, N10, C28 | Invert native or mapped wide fields by dated layout | Invert declared counter aliases and levels | Native dataset with available uses, scope and losses, no O lookup |
| FN13 | N12 via N11 | Individual role, legal kind, H3–H7 | Individual role, class, size, H3–H7 | Requested properties plus prerequisite proof on a source-preserving result |
| FN14 | O22 via C29 | Comparable entities by legal kind, definition and territory | Comparable registered subjects by class, size, territory and aligned date | Accepted and unresolved contributions, restrictions, consumed references |
| FN15 | O25, O26, O27 where authorised | `fns.stock_change`, `fns.stock_share` under reviewed comparability | Same plus approved subtotal calculation | R.derived with parents, optional independent N09 |
| FN16 | O40, N13, O14 or S6 | Native-date regional file or aligned period selection | Native-date regional file or aligned period selection | View, rendered representation, optional retained file or edition |
| FN17 | O22 with model eligibility assessment | Preserve Y3 restrictions and definition breaks | Require full grain and mapped perimeter | Candidates and gaps for a future model. O47 only for an explicitly active mapping and commitment. |
| FN18 | O51 or O52, optionally O30/S5 | Selected original, native table, calculated table or product | Same choices independently | Identical member set for files and transfer ZIP. A retained archive requires its own request. |

### 7.2 Discovery, presence, revisions and efficiency

1. **Check the request.** Expand an aligned range to candidate native dates per source. Apply publication bounds, access policy and knowledge cut. Inspect the necessary local slots once. Distinguish inventory, integrity, scientific eligibility and publisher freshness. A local-only request can establish the first three even when the last is unknown.
2. **1-YUR discovery.** Traverse a supplied or retrieved index and only relevant annual cards. Include the previous year's card for January. The 2026-01-01 observation is a regression case for the 2025 card. Each scan is pure. C09 emits verified candidate attachments and typed next pages. O01 performs bounded retrieval using declared hosts, visited keys, cancellation and page/byte budgets. Cache the same observed card across requested months. A direct, supplied official attachment can bypass traversal when its identity is qualified.
3. **SME discovery.** Restrict discovery to the register date selector. Ignore unrelated date-shaped options. A user-supplied issue may be requested directly under a known asset rule. Key a request by method, authorised origin, path, normalised form body, representation headers, policy/access partition and observation window. Never reuse November for December because the endpoint is identical.
4. **Verify occurrence.** Reconcile requested, listed, declared and embedded dates. Preserve publication time and retrieval time independently. Equal links establish no byte identity. Use the comparison semantics below. A response obtained to check content can feed the parser and the O writer without a second fetch.
5. **Resolve revisions.** Group by series, issue and asset. Collapse repeated sightings of identical bytes only for permitted work sharing, keeping separate observations. For changed content retain a new edition with predecessor and selection evidence. When order is unproved, preserve competing candidates. Require a pin or an explicit defensible policy. A second processing attempt must not overwrite an earlier edition merely because it has the same date.

| ID | Observation | Work decision |
|---|---|---|
| U1 | No local data and network forbidden | Missing with the required series, profile, issue and input choices. No implicit discovery or download. |
| U2 | Qualified local R covers all fields and controls, current publisher proof unrequested | Read R once. Do not list original directories or contact the publisher. |
| U3 | Valid O, missing R and offline | Open and parse O once. Save only if requested. |
| U4 | Complete index equal to previous index | Unchanged listing can still imply unknown file status. For strict content freshness obtain verifiable validation or bytes. |
| U5 | Incomplete listing, timeout or competing attachments | Preserve unknown status or conflict. Never conclude absence from a failed scan. |
| U6 | Verified identical content for same occurrence | Reuse accepted native scope under matching rules. Re-run only invalid downstream properties, or return content if requested. |
| U7 | New bytes at same locator or new issue | Create a candidate revision or a new issue. Compare qualified facts separately. Byte changes alone do not prove numerical changes. |
| U8 | Verified table with inadequate selection or controls | Widen only from an eligible source. Return an explicit coverage gap when that is impossible. |
| U9 | Two releases with identical content but different claimed dates | Keep occurrence identity separate. Reject a mismatching embedded issue even if a cached hash matches. |

### 7.3 Form 1-YUR — dated parser plan

Use `common/mappings.py:16–28,72–107,121–185` for the dated definitions and `methods/tables/legal_entities.py` for Part I. The following are printed indicator codes. Physical row or column offsets require separate evidence. The reviewed C3 sample ends in December 2026. A later date is only a candidate for the layout.

| Layout ID | Inclusive monthly issues | All / commercial / nonprofit sheet IDs | Y1 | Y2 | Y3 |
|---|---|---|---|---|---|
| A | 2012-01 to 2013-04 | 1010 / 1020 / 1030 | 01 | absent | 11 |
| B | 2013-05 to 2019-02 | 1010 / 1020 / 1040 | 01 | absent | 11 |
| C1 | 2019-03 to 2021-01 | 1000 / 1100 / 1200 | 01 | absent | 12 |
| C2 | 2021-02 to 2023-01 | 1000 / 1100 / 1200 | 01 | 09 | 13 |
| C3 | 2023-02 to 2026-12 | 1000 / 1100 / 1200 | 01 | 08 | 12 |

| ID | C3 all-forms role → wide alias | Indicator, status and permitted use |
|---|---|---|
| Y1 | `c01_1000` → `le_not_ceased__all` | I05. Entities that have not ceased activity. Avoid the narrower interpretation of actively trading businesses. |
| Y2 | `c08_1000` → `le_bankruptcy_proceedings__all` | I06. Proceedings at the report date. Overlaps Y1. Before C2 the measure is unavailable by design, never zero. |
| Y3 | `c12_1000` → `le_ceased_bankruptcy_liquidation__all` | I07. Liquidation through bankruptcy. Retain the published reporting date and unresolved interval. Forbid automatic differencing, interpolation and summation across months. |

**Implementation algorithm.** Inspect the signature before dispatch. A ZIP container and an OOXML workbook need different checks. Include a fixture for the reported 2016-09-01 RAR under a ZIP suffix. Allow a documented mismatching carrier only after signature and decoder verification. Reject ambiguity, a missing decoder or a Part II-only package with a precise diagnostic. Preserve the intact container and an independently addressed verified member. For a single unmarked workbook require the same semantic checks.

Resolve the applicable sheet family and printed code by date. Verify section, heading anchors, native unit, national summary, territorial rows and field captions. Reject registration-record counts. Build one row index and one column map per required sheet. Emit typed source observations directly from cells. Retain sheet, row, column, raw token, published labels, source codes as text, legal kind code and actual date. Read all required identifiers to catch duplicates. Decode additional sheets only for the chosen kind or mandatory controls. Reuse the same native cells for compact and archive exports.

Keep `methods/tables/legal_rows.py:156–248,274–365,379–398` controls, but distinguish total workbook geometry from selected coordinates. A minimum full-book sheet count is invalid when applied to a one-sheet selection. Validate the transposed presentation when available and unambiguous. Check commercial plus nonprofit against the all-forms count only under a complete partition. Preserve published national and district totals. A local disagreement limits the affected facts. Do not discard an otherwise valid independent request.

Special cases to freeze in domain tests include the 2019-06-01 incomplete kind sheets (only 1000 complete, 32 sheets missing Novgorod Oblast) and the older B-layout 1023 population excluding additional-liability companies. Keep a restricted all-forms result and explicit gaps for unavailable kinds. Never generalise the exception by date-free resemblance. The 2022 and 2026 descriptions of proceedings cover status sets 114–117 and 113–117 respectively in the FNS study. The date of the classification change requires independent evidence. Do not infer it from the move of column 09 to 08. Qualify per-release display and block unsupported comparisons across a break.

### 7.4 SME register — native counters, controls and approved results

| ID | Native field | Wide alias | `entity_class` | `size` | Full English member name |
|---|---|---|---|---|---|
| M01 | `cnt_total` | `total` | all | all | All registered SME subjects |
| M02 | `cnt_ul_total` | `ul_total` | legal_entity | all | Legal entities in the SME register |
| M03 | `cnt_ip_total` | `ip_total` | individual_entrepreneur | all | Individual entrepreneurs in the SME register |
| M04 | `cnt_ul_micro` | `ul_micro` | legal_entity | micro | Microenterprises registered as legal entities |
| M05 | `cnt_ul_mini` | `ul_small` | legal_entity | small | Small enterprises registered as legal entities |
| M06 | `cnt_ul_normal` | `ul_medium` | legal_entity | medium | Medium-sized enterprises registered as legal entities |
| M07 | `cnt_ip_micro` | `ip_micro` | individual_entrepreneur | micro | Registered individual entrepreneurs in the micro category |
| M08 | `cnt_ip_mini` | `ip_small` | individual_entrepreneur | small | Registered individual entrepreneurs in the small category |
| M09 | `cnt_ip_normal` | `ip_medium` | individual_entrepreneur | medium | Registered individual entrepreneurs in the medium category |

Bind the reviewed Russian statistical titles and dimension terms in F16, using the existing labels in `actions/products/regional_mart/periods/catalog.py:108–126` as the initial source for review. Expand short labels to mention the population. Store separate short labels for presentation. Tests must inspect the returned Russian and English titles for each Y and M member. `mini` means small, `normal` means medium. A selection of legal microenterprises must never include M07.

**Parse once.** Obtain lexical evidence and decoded JSON together. Check one `stat_date` in the expected format across the response, agreement with issue and the admitted calendar. Require integral levels 0 (subject), 1 (publisher grouping) and 2 (country) when expected by the selected profile. Retain `ssrf` as text for level 0. Keep `cnt_name` and `name` when supplied, record disagreement, and require a reviewed alias rule. Preserve one-to-three-digit source tokens and leading zeroes. A stricter export grammar is a profile guard. Never turn numeric coercion into a territorial match.

Only interpret selected counters and control dependencies. Verify unique (level, native identity, perimeter, date). Require exact non-negative integers, excluding booleans. Distinguish absent, withheld, invalid and unrequested. Record new unrelated fields as publication evidence. Fail dependent uses on renamed required fields or changed population. Preserve raw token and row/field locator. An O-only intake may inspect the response to establish identity. Pass that evidence forward when extraction is also requested.

| ID | Control or formula | Required action |
|---|---|---|
| Q1 | M02 = M04 + M05 + M06 | Check corporate subtotal. R3 reads these four counters even when only M04 is displayed and this check is required. |
| Q2 | M03 = M07 + M08 + M09 | Equivalent independent check for individual entrepreneurs. |
| Q3 | M01 = M02 + M03 | Require exact same issue, geography and population. |
| Q4 | M01 = M04 + M05 + M06 + M07 + M08 + M09 | Check the grand total independently of reported subtotals. |
| Q5 | All micro, small and medium = (M04+M07), (M05+M08), (M06+M09) respectively | Three optional derived observations. Preserve class and size axes and exact operands. |

Use `methods/validation/sme.py:6–58` for reconciliation. A verified published value wins. A conflicting published value blocks affected acceptance. A missing subtotal can be derived by the declared `fns.register_subtotals` calculation only when the profile authorises it and all disjoint components are present and unrestricted. Protected or unexplained blank fields stay unavailable. No residual reconstruction of individual cells. A diagnostic candidate from reconciliation is not itself a published source value. Durable derived output has its own identity and slot.

### 7.5 Independent table profiles and storage

| ID | Authorised projection | Export example and inverse requirement |
|---|---|---|
| R1 | Compact all-forms Part I. `source_date, level, region_code, region_name` and applicable Y1–Y3 aliases | `2026-12-01_1-YUR_ALL.csv`. Restore the dated printed codes and qualification. Do not fill earlier Y2 with zeros. |
| R2 | Archive Part I. Source territorial keys and all directly mapped fields admitted by that layout | `2026-12-01_1-YUR.csv`. Invert only unique dated aliases. Unknown or excluded kinds require named omission reasons. |
| R3 | Compact corporate SME. `source_date, level, region_code, region_name, ul_total, ul_micro, ul_small, ul_medium` as available | `2026-11-10_SME-REG_LEGAL.csv`. Recheck Q1. If total is unreported, treat it as missing in R.source. |
| R4 | Existing regional archive. Level 0, `region_code, region_name, total, ul_micro, ul_small, ul_medium, ip_micro, ip_small, ip_medium` | `2026-11-10_SME-REG.csv`. The admitted descriptor preserves source date. Reconstruct only the seven reported fields. Q4 is possible, M02/M03 are absent. |
| R5 | Full approved register. `source_date, level, region_code, region_name` and M01–M09 aliases, with a source key for aggregates | `2026-11-10_SME-COUNTERS.csv`. Restore levels and every available counter. Check Q1–Q4 with explicit control coverage. |

Use UTF-8, comma separators, a single deterministic header, standard quoting, LF, integer lexical values and text identifiers. Include source date explicitly in new profiles. For an older one-issue archive carry the native date in the verified descriptor and preserve it in the reconstructed rows. An unaccompanied export intended for standalone use must include its native date and sufficient schema context, or ship with its descriptor. No aligned date replaces the source date in any R profile. Saving an enriched alternative requires its own declared layout. The pilot saves the native table by default **when R retention is requested**.

Resolve managed paths through `sdk/space/layout/naming.py:94–115` and the existing registered prefixes. A single primary table can currently lose the table discriminator. Extend the logical slot with profile and selection identity and the public stem with an unambiguous profile token where collisions are possible. Keep the existing year partition. For example, a proposed compact member is `records/russia/authorities/fns/sme/2026/2026-11-10-SME-REG-LEGAL.csv`. Bind a distinct slot or suffix for a partial selection and for calculated tables. Export names above describe user transfers. Preserve exact existing archive imports regardless of managed naming. Name collision, stale generation and a truncated group fail before replacing visible data.

### 7.6 Time, territory and joining

| ID | Native issue | Additional `aligned_date` | Optional closing display |
|---|---|---|---|
| T1 | 1-YUR 2026-12-01 | 2026-12-01 | 2026-11-30 |
| T2 | SME 2026-11-10 | 2026-12-01 | 2026-11-30 |
| T3 | SME 2026-12-10 | 2027-01-01 | 2026-12-31 |
| T4 | SME 2024-02-10 | 2024-03-01 | 2024-02-29 |
| T5 | SME 2016-08-01 | Unassigned pending a reviewed exception | Native view only |
| T6 | Unexpected SME day | Reject regular mapping and record the conflict | No inferred closing date |

For a requested first-day boundary B use B as the 1-YUR candidate and `(B - one day).replace(day=10)` as the regular SME candidate, subject to existence and the exceptional calendar. Forward SME mapping takes the first of the next calendar month. Reject a non-first boundary unless the purpose declares a separate display-date adapter. Keep `source_date`, `aligned_date`, `published_at`, `observed_at` and `display_date` distinct. A closing product may use B minus one calendar day. Quarter and year stock displays use the exact closing snapshot, with no sum of monthly stocks. The December 2026 close requires the January 2027 1-YUR release. On a 22 December cut the joint close remains open.

Resolve geography on the native date, using native namespace, level, code, name, parent and perimeter. Check `shared/reference/geography/_regional_match.py:137–164` for the nested-territory questions around codes 29 and 72. Preserve a composite and a constituent with historical code 50 separately. Missing 83 cannot prove inclusion elsewhere. A matching code with different population coverage is a conflict. For a combined view use (aligned date, resolved territory, perimeter, level) as panel keys and keep the full indicator and axes as column keys. First check uniqueness and revision policy. Preserve missing cells and actual national totals. Never infer that two stocks are simultaneous, additive or appropriate operands for a ratio because they share an aligned date.

A worked check from the monthly FNS study uses Tula, code 71. Y2 on 2026-12-01 has value 243 and M04 on 2026-11-10 has value 13,169. Both map to 2026-12-01. Expect two observations, two dates of origin, two definitions and a single panel row. Use these as independent expected values only after pinning the two input fixtures. There is no automatic calculation between them.

### 7.7 Exact alternatives and failure behavior for the pilot

The following cases complete the callable contracts in 7.1. All references carry a scope and a binding to the same target unless a product or calculation explicitly admits different targets. Use named inputs for actual values, typed parameters for selectors and settings, and output masks for requested return ports.

| Case | Required inputs and exclusions | Internal path and public ports |
|---|---|---|
| FC1 `inventory.local` | Series, native issues or reversible aligned interval, allowed positions, profile and purpose. No URL required. | N01 lists candidate identities. N02 qualifies structural evidence and returns `inventory, gaps, verification_needed`. C24 reports the remaining work. |
| FC2 `check.page` / `check.remote` | Exactly one supplied index, listing, local inventory or permitted remote locator plus query. Baseline optional. | Supplied listing skips C03 and C09. Supplied index skips C03. Remote index uses bounded C01/C03/C09, then C10 and C11. Return `selection, evidence, assessment, report`. Do not fetch an asset just to list dates. |
| FC3 `check.content` | Identified material or selected asset and prior material/qualified validator. Forbid a listing-only basis for byte equality. | C03 when needed, C07–08 and C11. Return `material, acquisition_evidence, assessment`. Forward accepted bytes to extraction. |
| FC4 `extract.material` / `extract.physical` / `extract.tables` | Exactly one material, admitted physical evidence or selected table set, plus the same issue and parser scope. Archive selection requires a container. | O17 delegates to O18/O06 or O08. Supplied evidence skips the corresponding earlier steps. Always C27–28 for table entry. Return `dataset, assessment` with validation witness. |
| FC5 `records.open.rows` / `records.open.dataset` | One pinned reference or a material and matching claim. Require profile and scope for inversion. | The rows case returns C92 `rows, evidence`. Dataset case adds N10 and revalidation, returns `dataset, assessment, losses`. A derived profile must maintain its origin. |
| FC6 `records.retain.dataset` / `records.retain.group` | One validated dataset or one sealed group plus profile, selection and slot. Reject a destination with a wider claim. | Dataset case invokes N07 once. Both call N08. Return `group, references, receipt`. A named group can feed an offer without reopening the managed file. |
| FC7 `standardise` / `align` | Validated native or source-enriched dataset, property IDs, scope and purpose. Languages only for name resolution. | Share H1–H7 work. N12 returns `dataset, assessment, applications`. O22 returns `dataset, assessment, unresolved, gaps, applications` with the qualified purpose. Keep the two dataset contracts distinct. |
| FC8 `render` / `retain` | Qualified native or comparable observations for an accepted product profile, or its already prepared view. | O40 → N13 returns `representation, assessment`. O14 takes the result as its product input. A complete edition uses O36/O34/O15 under explicit obligations. |
| FC9 `files` / `zip` | Frozen members or goal ports, required companions, packaging policy, enabled host scope. | C97/C98 yield `offer` under O51/O52. A consumed offer receives a separate acknowledgment. An expired offer can be recreated only from available verified inputs. |

A consumer of `operation.observations.validate` must be able to request `assessment` explicitly. The current `actions/operations/records/validation/observations.py` forwards only dataset despite C28 having both ports. The same issue arises for O17 and O18. Add these ports at P2 and use them for P7–P13. Scope-specific validation must not require reopening a held input. The FNS validator in `methods/validation/observations.py` currently checks a key containing legal kind and exact non-negative counts. Extend the validation contract to include SME class and size on expanded data. Otherwise different M members mapped to I08 could collide.

**Wire format for runtime evidence.** A property application records the source observation IDs or a proven scope digest, rule ID, effective definition ID, consumed inputs, reference IDs, property name, added fields, prior and output identities, checks and permitted uses. For H6 store both native date and aligned date. A new execution ID does not alter statistical identity. For H5 a conversion receipt reports the exact scale ratio. A property failure returns the source key, affected use and reason. A successful property on the same row remains available to a consumer that requires only that property.

| Failure class | Minimum scope and behavior |
|---|---|
| FE1 Ambiguous carrier, Part I or changed required header | Stop the affected issue before emitting native facts. Preserve any independently accepted original and identify the conflicting candidates. |
| FE2 Ambiguous definition, unsupported historical period or incorrect unit | Block the affected concept/use. Preserve inspectable native values and their explicit limitations. |
| FE3 Incomplete required controls or arithmetic contradiction | Reject affected aggregate eligibility. A subtotal must never convert a failed source check into a successful reported value. |
| FE4 Changed reference or missing native basis | Invalidate dependent properties. Re-evaluate only with eligible source data. Return the missing prerequisite rather than shifting an already shifted date. |
| FE5 Delivery or commitment unknown | Preserve original intent and effect identity. Reconcile before retry. Never rerun acquisition merely to resolve a receipt. |

## 8. Proposed public API and worked requests

### 8.1 Invocation vocabulary

The examples are interface sketches for future implementation. The current `StrategyBox` already has discovery, preparation, `invoke`, `submit` and result access. The statistical index, properties, scope selectors, new operations and multi-goal request methods below are proposed. `box` is an open StrategyBox with suitable authorised providers. `space` is an open DataSpace with the same catalog. `ref`, `body` and `page` denote already admitted typed inputs. Actual host setup is outside the statistical API.

| ID | Interface | Contract |
|---|---|---|
| API1 | `box.discover(kind=..., target=...)`, `box.describe(id)`, `box.sources.describe(id)` | Bounded, paged capability metadata. Surface the precise variant, methods, applicable properties, allowed direct/managed/host contexts, and reasons for absence. |
| API2 | `box.metrics.list(domain=...)`, `search(text, language)`, `resolve(id, dimensions, at, use)` | Read-only catalog. Return definition, names, aliases, units, supported coordinates, source candidates, constraints and required controls. No data downloads. |
| API3 | `box.invoke(id, target=..., inputs=..., parameters=..., outputs=...)` | Standalone typed action, explicit operations, scenarios or cascades. Use prepared plans and run handles for asynchronous work. |
| API4 | `space.prepare(request)`, `space.preflight(plan)`, `space.run(bound_plan)` | Pure normalisation, bounded observation under stated permission, then execution under the same plan witness. No action-specific SDK logic. |
| API5 | `result.goal(id, occurrence=...)`, `accepted_use(port)`, `output(port)`, `selection(...)` | Scope-specific outcome and accepted results. Keep receipt and diagnostics after session values expire. |
| API6 | `space.offer(selection, operation=...)` | Host-bound delivery of a frozen member set. A temporary file or ZIP stays within its verified lease. |

### 8.2 Inspect, check and acquire without incidental processing

```python
from contextlib import ExitStack

members = box.metrics.list(domain="fns", language="ru")
micro = box.metrics.resolve(
    "fns.sme.registered", at="2026-11-10", use="regional",
    dimensions={"entity_class": "legal_entity", "size": "micro"},
)

with box.invoke("command.publication.scan", target="fns.1yur",
                inputs={"index": page}) as scan:
    listing = scan.require().output("listing")

with box.invoke("operation.inventory.inspect", target="fns.sme",
                inputs={"scope": micro.scope, "positions": ("originals", "records")}) as inv:
    local = inv.require().output("inventory")

with ExitStack() as stack:
    def call(action, target, inputs, **params):
        result = stack.enter_context(box.invoke(
            action, target=target, inputs=inputs, parameters=params))
        return result.require()

    check = call("operation.source.check", "fns.1yur",
                 {"listing": listing, "query": {"as_of": "2026-12-01"}},
                 comparison_scope="selected")
    acquired = call("operation.series.acquire", "fns.1yur",
                    {"selection": check.output("selection")})
    original, = acquired.output("materials")
    saved = call("operation.originals.retain", "fns.1yur",
                 {"material": original, "destination": original_slot})
    receipt = saved.output("receipt")
```

`original_slot` is a resolved destination from the authorised root. A managed call supplies a slot intent. Supply a qualified `baseline` to check revisions. For a strict material comparison, invoke C11 with the observed material and the previous material. Omit the N05 call to avoid writing. If a listing is incomplete, inspect its assessment before selecting one asset. `require()` in these examples assumes fully successful fixtures. On partial outcomes inspect the exact accepted uses as in section 8.4.

### 8.3 Existing O, native records, independent rules and model candidates

```python
with ExitStack() as stack:
    def run(action, target, inputs, **params):
        return stack.enter_context(box.invoke(
            action, target=target, inputs=inputs, parameters=params)).require()

    book = run("operation.originals.open", "fns.1yur", {"reference": ref})
    y = run("operation.series.extract_any", "fns.1yur",
            {"material": book.output("material")},
            as_of="2026-12-01", selection=y2_all_forms)
    s = run("operation.series.extract_structured.json", "fns.sme",
            {"material": body}, as_of="2026-11-10", selection=micro.scope)
    native = s.output("dataset")
    dated = run("operation.observations.standardise", "fns.sme",
                {"dataset": native}, properties=("aligned_date",))
    full = run("operation.observations.align", "fns.sme",
               {"dataset": dated.output("dataset")},
               properties=("indicator", "dimensions", "territory",
                           "quantity", "aligned_date", "names"),
               languages=("ru", "en"), use="regional")
    facts = full.output("dataset")
    gaps = full.output("assessment")
    candidates = run("operation.observations.align", "fns.1yur",
                     {"dataset": y.output("dataset")}, use="model_candidate")
    encoded = run("operation.records.encode", "fns.sme",
                  {"dataset": native}, profile="R3", projection=micro.scope)
    stored = run("operation.records.retain", "fns.sme",
                 {"group": encoded.output("group"), "destination": record_slot})
```

Here `y2_all_forms` is the resolved I06 selection with `legal_kind=all`. A compact R3 projection of one field has its own scope and cannot claim a complete four-field archive. `record_slot` includes that projection. The same calls can request `("dimensions",)`, `("territory",)`, `("quantity",)` or `("names",)`. Quantity takes no caller multiplier. `use="model_candidate"` returns eligibility and gaps even when the storage provider is absent. It must not grant an unreviewed integration.

A new offline session can use `operation.records.open` with `reference` or an admitted `material, claim, profile` combination. The validated dataset result has the same permitted statistical uses as the corresponding projection. An execution that requests only verified rows can stop before reconstruction. Selective replay must not contact the publisher.

```python
with box.invoke("operation.records.open", target="fns.sme",
                inputs={"reference": verified_r4}, parameters={"profile": "R4"},
                outputs=("dataset", "assessment")) as opened:
    source = opened.require().output("dataset")
    with box.invoke("operation.calculate.formula", target="fns.register_subtotals",
                    inputs={"dataset": source},
                    parameters={"member": "legal_entity.all"}) as total:
        calculated = total.require().output("dataset")
        # A separate records.retain request can persist the derived table.
```

### 8.4 Two sources, three deliverables, shared computation

```python
req = Request(
    network="registered", retain=(), known_at=cut,
    goals=(
        Goal("legal", target="fns.1yur", result="aligned",
             aligned_date="2026-12-01", select=(y2_all_forms,)),
        Goal("micro", target="fns.sme", result="aligned",
             aligned_date="2026-12-01", select=(micro.key,)),
        Goal("register", target="fns.sme", result="records",
             issue="2026-11-10", profile="R3", retain=("records",)),
        Goal("panel", target="regional_mart", result="wiki",
             inputs={"columns": (Ref("legal", "dataset"), Ref("micro", "dataset"))},
             profile=two_column_view, retain=("wiki",)),
        Goal("package", action="operation.delivery.zip",
             inputs={"selection": Members(Ref("register", "group"),
                                          Ref("panel", "representation"))}),
    ),
)
intent = space.prepare(req)
bound = space.preflight(intent)
with space.run(bound) as result:
    for key in ("legal", "micro", "register", "panel", "package"):
        row = result.goal(key)
        inspect_outcome(row.outcome, row.assessment, row.diagnostics)
    if result.goal("register").accepted("group"):
        selected = result.selection(("register", "group"))
        with space.offer(selected, operation="operation.delivery.files") as files:
            consume_verified_members(files)
    if result.goal("package").accepted("offer"):
        consume_verified_members(result.goal("package").output("offer"))
```

`cut` is a fixed knowledge instant. `two_column_view` denotes an authorised selection of the existing regional product with two selected facts and requested period, not a new scenario. Materialise only the retained R3, W output and the temporary offered package. The aligned values are available within the result lifetime. `Members` resolves primary files and mandatory companions under an explicit profile. Host transfer authority remains mandatory in a composite. If the panel fails, a strict package is blocked while the register remains independently available.

| ID | Change to the request | Physical plan |
|---|---|---|
| API7 | Keep only `panel` with nested demands for its two inputs, `retain=("wiki",)` and forbid O/T/R writes | Acquire each selected issue once if local inputs are absent, parse and align in memory, render and commit W. Preserve parent evidence without invented file references. |
| API8 | Set every retain set empty and request only the rendered panel | Return verified representation with no managed O/T/R/W writes. A later caller may offer it during its lease. |
| API9 | Set `network="offline"` and restrict inputs to R | Open each requested profile once. Perform supported alignment and rendering. A missing input produces a gap, never an internet fallback. |
| API10 | Add an O request to a cold SME R request | One dated POST, one verified response. Save exact JSON and encode R concurrently after their separate prerequisites. |
| API11 | Request only O, only inventory or only an existing file ZIP | O stops after identification and optional persistence. Inventory has no fetch. ZIP of fixed files has no scientific parser. |
| API12 | Request both `operation.delivery.files` and `operation.delivery.zip` | Freeze once, reuse membership and validated bytes, prepare two separate offers and track two acknowledgements. |

## 9. Execution plan, cost control and recovery

### 9.1 Lowering one request

| ID | Implementation step | Invariant |
|---|---|---|
| G01 | Freeze request, catalog, root binding, access policy, knowledge cut, explicit operations, result-only goals, output uses, budgets and effect targets. | Stable goal IDs and per-occurrence keys, no I/O while normalising. |
| G02 | Resolve indicator and product needs to dated native predicates. Add obligatory controls, history windows, parent fields and eligible formulas. | A requirement outside competence becomes an explained gap. Scope never widens silently. |
| G03 | Observe relevant inventory in bounded pages. Distinguish stale evidence, absent material, illegible tables and potential candidates. | Offline plans create no transport. Only required authority is checked. |
| G04 | Enumerate alternatives from one catalog. Match all ports jointly. Resolve R replay, O/T inputs, supplied values and permitted external choices. | A forbidden save removes that effect, not the transient producer. Explicit actions cannot be substituted without permission. |
| G05 | Reject impossible, unsafe, ambiguous and over-budget alternatives first. Partition independent components, then compare the union of work in each. | Keep `Work` and `Binding.rank` from `sdk/space/planning/solver.py:12–85`. Apply hard retention, authority, freshness and quality constraints before cost. |
| G06 | Share common ancestors and compatible read masks. Compile scope-specific projections and acceptance. Resolve format choices with guarded dispatch. | Each logical result retains its own success criteria. A common task has no dependency on a sibling's unrelated output. |
| G07 | Lower typed calls, output references, bounded maps and checks. Close dependencies and seal the plan. | Keep mandatory validation, completions, publication and effects even when their value ports are unrequested. |
| G08 | Run independent work through the existing coordinator. Admit dynamic children after bounded index or format evidence. | One logical plan can have finite discovery and execution waves. No unbounded data-driven execution or untracked nested SDK runs. |
| G09 | Observe actual input use, validate output and requested status separately for each scope. Release values after the last consumer. | A failed consumer cannot revoke a sibling's accepted output. A cached result cannot settle an unperformed effect. |
| G10 | Commit coherent groups through the existing authority. Emit receipts, final goal states, progress and optional journal-driven notifications. | Replay uses confirmed state and the original witness. Uncertain effects require reconciliation. |

For a plan over observed inventory retain bounded AND/OR search over choices with conjunctive prerequisites. The current defaults bound depth, requirements, alternatives and joins at 32, 4,096, 32 and 50,000 respectively. Partition by independent occurrence and shared resources before enumeration. For widespread series use hashed grouping, interval intersections and bounded windows, not a global Cartesian enumeration. Preserve a deterministic tie-break. If the exact search budget expires, report `budget_exhausted` with unresolved requirements. A deterministic feasible fallback is permitted only under an explicit bounded policy and must state that optimality is unknown.

### 9.2 What counts as one piece of work

| ID | Share only when these facts agree | Required counterexample |
|---|---|---|
| G11 Discovery | Normalised page request, permissions, observation cut, representation and validated completeness | Same feed with a different required horizon cannot reuse an incomplete listing as complete. |
| G12 Acquisition | Method, locator, normalised body, selected headers, provider and access partition, validation policy and freshness window | Two SME months have different POST bodies. Mutable URLs may produce different revisions. |
| G13 Decode | Material identity, decoder and loss policy, supported physical scope | Same archive bytes can have different allowed members. Never expose a wider unauthorised result. |
| G14 Parse | Native occurrence, layout, method, selection closure, controls and admissible union | Requests for (region A, micro) and (region B, small) are two predicates, not four combinations. |
| G15 Properties | Native key and identity, rule, applied references, effective interval, exact property closure and validated subset | H6 can be shared across a date-only call and full alignment. Different geography editions split H4 only. |
| G16 Calculations | Actual ordered operands, cut, formula, parameters, basis, precision, required controls | Different denominators, revision choices or annualisation policies are different work. |
| G17 Presentation | Accepted inputs, language, product definition, filters and format | Common view can feed CSV and XLSX. Their render jobs remain separate. |
| G18 Persistence and delivery | Same authorised idempotent intent, destination generation, exact member group and required postcondition | Two distinct destinations or publication slots need separate outcomes even for identical bytes. |

First share explicit upstream ports in the prepared graph. Then let the existing work owner join eligible in-flight physical commands and use permitted caches. Use scoped projections only when projecting the union produces the same data, checks, coverage and permitted uses as separate invocation. An invalid optional member must not poison an unrelated independent subset. If a parser has all-or-nothing validation, split its semantic steps while sharing safe physical evidence. Do not rely on a late cache hit for single-pass behavior.

### 9.3 Example physical schedule

With cold inputs, pinned asset descriptors, no retries and the section 8.4 request, the following are exact acceptance counts. Publisher discovery pages have separate counters.

| ID | Work | Count and downstream consumers |
|---|---|---|
| G19 | 1-YUR attachment acquisition | One GET. If archived, inspect once, unpack one selected Part I member, decode one workbook and interpret one compatible scope. |
| G20 | SME acquisition | One POST for 2026-11-10, one JSON decode, one compatible native extraction for R3 and the microenterprise selection. |
| G21 | Post-parse work | One evaluation per shared property and native scope, with per-consumer projection. No repeated date shift or reference lookup for an identical key. |
| G22 | Outputs | One R3 group commit, one panel render and one W commit, zero managed O/T commits, one temporary ZIP preparation. No reread of a just-written intermediate to continue processing. |
| G23 | Branch coordination | Overlap the two acquisitions where provider and worker limits allow. R3 commit can proceed before 1-YUR finishes. Only the panel waits for both aligned contributions. The strict ZIP waits for its requested files. |

If actual storage or transfer protocols require a verification read, account for it explicitly as verification. It must never become a second parsing pass. If O retention and R production are independent goals, a failed O commit can coexist with a successful R. If a compliance or domain policy explicitly requires durable O before release, it becomes a visible prerequisite. A plan with a contradictory prohibition must fail preflight for that goal.

### 9.4 Minimal runtime changes

- **Keep the execution service.** No new task pool, event bus or parallel mutable cache. Keep one writer for conflicting managed slots. The session gate in `sdk/space/api.py:183–212,229–262` protects host state. Move computation into the plan rather than running concurrent mutations against one DataSpace.
- **Scope the guards.** Use narrowly supplied child inputs. Test the current full-input propagation first. If it blocks disjoint branches, derive task-local reference closure plus an explicit set of mandatory common guards. Change compiler, verifier and plan sealing together. Reject a tampered omission of either kind.
- **Handle result lifetime.** Give a sealed carrier a producer, dependent scopes and an explicit lease. Enforce retained bytes, scratch bytes, concurrent decodes and provider windows. Apply backpressure before opening another workbook. Forbid untracked paths or live iterators crossing workers. Release on last consumer, cancellation or closed offer. A restarted session may have a receipt but no transient bytes.
- **Keep scientific admission precise.** Submit actual dependencies via `context.use` and scoped assessments via `context.qualify`. Respect the bound in `core/execution/context.py:147–163`. Record set-level qualifications with member evidence, never thousands of per-cell context entries. Introduce a source-addition qualification and a comparable-result qualification beside existing model checks. A mere `IntegratedDataset` instance or a dummy reference is insufficient.
- **Preserve settlement.** Use existing effect authority for prepare, commit and reconcile. An unknown write stops new dependent effects. After restart reconcile the same intent and generation before retry. Carry accepted siblings through partial and cancelled aggregates. Reuse an existing successful commitment only for its actual destination and generation.

### 9.5 Observable outcomes

| ID | Event or outcome | User-visible interpretation |
|---|---|---|
| G24 | `succeeded` | Required ports, coverage, checks and requested effects are confirmed for this goal. |
| G25 | `partial` | An explicitly permitted subset was accepted. Missing and disputed members remain visible. A strict edition cannot be published in the complete slot. |
| G26 | `failed` or blocked dependency | Explain the failed obligation and upstream cause. Preserve accepted siblings. A blocked dependant is a reasoned state of its goal, not a new global success state. |
| G27 | `unknown` | Commitment or delivery cannot yet be confirmed. Stop affected effects and reconcile. Never silently retry. |
| G28 | `cancelled` | Withdraw the consumer's demand. Stop shared work only after the last eligible consumer leaves. Confirm or reconcile effects already in flight. |
| G29 | Reused result | Show basis, source issue, covered scope, plan decision and accepted use. Do not invent a fresh command invocation. |

Report planned logical goals, completed, remaining, failed, blocked, reused and unknown counts separately from physical requests, decoded bytes, sheets, parser calls, rule evaluations, joins, reads and writes. Unknown discovery totals stay open until the candidate set is closed. `core/execution/work_accounting.py:19–53` distinguishes starts from joins and cache hits. Count work removed during planning separately. Persist a trace from goal to action scope, physical invocation, value identity, supporting evidence and effect receipt. A subscriber can follow any command, operation, scenario, cascade or goal through journal facts. Filter by stable scope and event identity. Keep notification retry and acknowledgement independent of data acceptance. A slow observer may fall behind and resume from a cursor.

## 10. Scaling to other sources and execution environments

### 10.1 Size of the source catalog

These are declarations, not qualified workflows. `actions/catalog/domains.py:99–114` adds the regional product and, with CBR and Rosstat loaded together, the neutral density calculation and table. The calculation and product counts below follow the domain `calculations/_manifest.py` and `products/_manifest.py` tuples or the empty declarations in Frank RG.

| ID | Owner | Series | Calculations | Products | Evidence for series membership |
|---|---|---:|---:|---:|---|
| D1 | CBR | 65 | 12 | 6 | `domains/cbr/domain.py` and `tests/domains_target/cbr/test_routes.py:53–62` |
| D2 | FNS | 2 | 2 | 2 | `domains/fns/series/_manifest.py` and `tests/domains_target/fns/test_static_domain.py` |
| D3 | Rosstat | 4 | 1 | 1 | `domains/rosstat/series/_manifest.py`. Five publication records include a national PDF without a numerical series. |
| D4 | Minfin | 13 | 5 | 2 | `domains/minfin/series/_manifest.py` and `tests/domains_target/minfin/test_static_domain.py:57–64` |
| D5 | Frank RG | 14 | 0 | 0 | `domains/frank_rg/domain.py:10–17` and `tests/domains_target/frank_rg/test_domain.py:55–61` |
| D6 | Neutral | 0 | 1 | 2 | `actions/catalog/neutral.py` and `actions/catalog/domains.py` |
| Total | Full domain selection | 98 | 21 | 13 | Count series separately from the equally numerous commands. |

### 10.2 Domain migration tests that can disprove a design

| ID | Existing implementation evidence | Required design and migration test |
|---|---|---|
| D7 CBR loans | `domains/cbr/series/{corporate_lending,household_lending}/_manifest.py`, `corp_debt_subj.py:8–30` and `mortgage_debt.py:8–30` in their respective families. Six regional corporate variants versus twelve mortgage variants. | Author I01–I04 and role bindings. Corporate `table_4` is overdue in roubles, mortgage `table_4` is total including acquired rights. Choose by series, layout, caption, perimeter and applicable date. Reject a bare variant ID. |
| D8 CBR issuance | `corporate_lending/sme_by_activity.py:10–29` uses a flow variant and quantity yet labels semantics and measurement `credit_debt_stock`. `corp_new_loans_c.py:10–29` uses `credit_issuance_flow`. | Quarantine this conflicting binding for automated comparison. Verify the source header, time interval, unit and borrower perimeter, then correct the declarations and add a build-time contradiction test. The declaration conflict alone says nothing about published numerical accuracy. |
| D9 CBR selection | `domains/cbr/methods/tables/statistics/extraction.py:27–38` works over decoded sheets. `core/formats/spreadsheets/decoding.py:24–71` supports method-selected OOXML but broader XLS/XLSB reads. `actions/products/regional_mart/periods/inputs/finance.py:223–243` has a product selector. | Build section plans with anchor sheets, repeated headers, validity windows, rows, unit exceptions and control totals. For supported OOXML assert skipped sheets are not decoded. For broader readers report actual scan cost, limit interpreted rows and avoid false pruning claims. |
| D10 CBR forms | `domains/cbr/routes.py:7–21` assigns DBF conversion to T and excludes 134/803 from calculation. `series/reporting_forms/f101.py:67–71` limits IITG to stock. | Keep feed, form, period, bank, account and edition separate. Preserve deleted-record ordinals, encoding, nulls and companion identity. Test archive selection, direct DBF→R, temporary pair→R and exact pair restoration. Do not infer turnover from balances. |
| D11 CBR offices | `domains/cbr/routes.py:97–102` distinguishes live `bank_offices` capture directly into R from dated `territorial_offices`. `sdk/space/execution/series.py:112–143` includes a special managed branch. | Live capture records its actual instant. Historical requests never substitute today's listing. Process accepted bytes once. Qualify stationary components, population and perimeter through O50/O26, preserving the 2022-04-01 composition boundary in `actions/catalog/neutral.py`. |
| D12 CBR other | `domains/cbr/domain.py` enumerates project finance, funding, banking sector structure, exchange rates, external debt, household finance, monetary statistics, securities and the preceding families. `calculations/_manifest.py` includes SORS and its crosswalk. | Transfer one family at a time. Preserve HTML and workbook alternatives for escrow, rolling versus dated snapshots, valuation currency, scale, classification and gross/net distinctions. Separate disclosure/reconstruction from reported values. Require exact prerequisites for SORS, coupled bounds and certified results. |
| D13 Rosstat KEP/SEP | `domains/rosstat/domain.py:14–24`, `routes.py`, `methods/tables/extraction.py:8–22`. `tests/domains_target/rosstat/test_tables.py:122–142,285–301` contains selective and percentage checks. | Extend the existing KEP2 list and contents-based selector. Keep monthly, cumulative, comparison base and section markers distinct. Test a moved section, duplicate year, percentage format and missing indicator. For regional SEP start with June/August 2026 industry blocks. National PDF stays physical until a table method is approved. |
| D14 Rosstat population | `domains/rosstat/common/population/editions.py:40–75`, `selection.py:32–65`, `sdk/space/planning/requirements.py:75–84`. Bulletin and operational releases have separate layouts, pair policy and priority. | Keep bulletin priority and explicit competing revisions, native territorial codes and two related tables. Move the paired-output rule to a group binding. Separate need for verified original identity from mandatory durable O when the profile permits. Do not assert TERSON-MO/OKTMO identity. |
| D15 Minfin | `domains/minfin/series/fund_movement.py:15–22` describes stocks despite `minfin.nwf.flows`. `methods/alignment/{budget,documents}.py` largely repackage inputs. `tests/domains_target/minfin/test_static_domain.py` tests YTD intervals and deaccumulation. | Create separate reviewed budget and fund lists, cover all three budget frequencies and perimeters and four fund series. Use aliases only for navigation. Converting YTD to a period flow is O29, with year reset, not H5. Require actual unit and currency per row. |
| D16 Frank RG | `domains/frank_rg/domain.py:10–17` declares local file identity, limited numeric competence and no public-site acquisition. `sdk/analytical/frank_directory.py:39–55,161–202` handles inventory and maintenance. | Keep local-only inventory, recognition, bounded archives and explicit cleanup. Admit statistics only after a reviewed workbook, dated definition and inverse test exist. A name match alone may only select material. |
| D17 AI and mechanical conversion | `core/commands/publications.py:31–32` returns the physical input as `publication`. `actions/commands/publication/transcribe.py` lacks AI provider evidence. C21 and O31 implement a different, technical transformation. | Require an actual provider and transcription proof for N14. Without one, report unavailable. Use existing immutable artifact storage or a W technical export for the pair, with a technical claim only. Allow verified one-time import of existing DBF pairs under the new contract, no implicit deletion or recoding as T. |

When an existing method returns unchanged rows wrapped in a different type, advertise only the properties it actually proves. This affects Minfin, `domains/frank_rg/methods/alignment/observations.py:7–13` and `domains/rosstat/methods/alignment/geography.py:8–22`. Preserve useful dated checks and reference evidence in `domains/cbr/methods/alignment/observations.py:9–59`. A shared implementation must accept specialised algorithms while requiring the same receipt and conflict semantics.

### 10.3 Storage and host boundaries

| ID | Environment | Bindings and test |
|---|---|---|
| H01 | Tabularium | A finite update selects series, dates, profiles and permitted destinations. Read accepted inventory and process only stale or missing coverage. A subsequent scheduler may submit this same request. The library stores no schedule or repository policy. Test repeated execution in a clean checkout-shaped directory. |
| H02 | Google Colab | Bound temporary space and memory. Return leased values and files or a ZIP before session shutdown. Persist only to explicitly authorised storage. Test expiration and re-openable retained results. |
| H03 | Isolated Jupyter | Use existing local source packages, root, pinned dictionaries and installed decoders. Set offline policy at admission. No implicit package download, public lookup or missing-provider fallback. Fail a missing optional decoder only on affected goals. |
| H04 | Local application | Use handles, cancellation, paged discovery, journal replay, progress and host-owned file offers. A disconnected observer cannot stall the execution service. |
| H05 | Programmatic clients | Serialize typed intent, readable preflight, catalog identity, goal outcomes and accepted-use references. Reject stale or unauthorised references. Test client projection against the Python call. |

A test harness can simulate all five bindings within this repository. No other repository or infrastructure change is required. Publication URLs and mutable host permissions are observed at execution under the selected authority. The current session defaults restrict network use to CBR, so network-enabled FNS tests must explicitly bind registered access (`sdk/space/session.py:158–185,350–355`). The ordinary regression suite should use deterministic supplied pages and counting transports.

## 11. Implementation sequence and engineering gates

**Recommended order.** Follow P0–P18 to deliver the complete FNS route. P0–P4 are the minimum common foundation, P5–P13 implement the two sources and the reusable rules they require, P14–P18 complete joint planning, managed execution and acceptance. P19–P23 migrate the remaining domains. P24–P25 finish cross-cutting simplification. Each stage ends with an independently inspectable behavior. The order prevents bulk rewriting of 159 IDs before the first representative result works.

Each stage specifies dependencies, concrete edits, tests and a completion decision. Paths labelled new are proposals. Add new tests beside the cited suites under `tests/`. Every change of a public callable includes its definition, manifest, parameter/error contracts, portable schema if applicable, preparation checks, machine projection and an executable direct-call example. Remove obsolete IDs in the same cutover as their last callers and tests. Do not retain aliases purely for source compatibility.

### 11.1 Common requirements for the FNS pilot

#### P0. Freeze contract evidence and the independent reference route

**Depends on** the audited main revision or a refreshed equivalent. **Decision** — begin with observable outcomes and representative failures, so that later optimisations have an independent comparator.

- Add `tests/actions_target/test_catalog_census.py`. Enumerate the four manifests, overlay objects, domain bindings, product and calculation targets, and task presets. Compare exact ID sets, declared ports, roles and method resolution. Cover conditional neutral targets.
- Add `tests/integration/space/fns/fixtures.py` with small reviewed page, ZIP, raw workbook, JSON and wide table fixtures. Include both historical layouts and new/unknown layouts. Add counting providers for index, asset, decode, parse, rules, open, commit, offer, receipt and cancellation. Build expected facts independently of the parser.
- Record current conflicting outcomes as named reproductions. Keep the existing `test_operation_transitions.py`, `test_source_lifecycle.py`, `test_goal_planning.py` and `test_series.py` as baselines. Separate observed failure from inferred risk.

**Gate and result.** The current source enumerates 98/52/7/2 plus three explicit overlays. Fixtures exercise each independent entrance and reproduce at least the Wiki write restriction, archive versus JSON path and inadequate detached R case. The team can see which assertions a later change is intended to reverse.

#### P1. Define the table, evidence and indicator contracts

**Depends on** P0. **Decision** — one statistical vocabulary and explicit native, enriched, aligned and derived results.

- Extend `shared/data/datasets/models.py` and add F01–F02 neutral types. Keep semantic kind explicit on ports and stored descriptors. Represent raw statuses, exact scale, source/time keys, origin, property receipts, selection denominator and permitted uses.
- Add optional domain declaration fields to `actions/model/domains.py` and property/selection profiles to `actions/model/parameter_profiles.py`. Compile I12–I18 via `actions/catalog/statistics.py`. Provide immutable lookup and reference collection in `assembly.py` and `validation.py`.
- Register portable payloads and diagnostic references under `shared/data/codecs/` and `shared/errors/`. Keep references content-addressed at their actual use boundary. No FNS token enters shared code.

**Tests and gate.** Add `tests/unit/shared/test_statistical_contracts.py` and `tests/actions_target/test_statistical_catalog.py`. Round-trip native and derived payloads. Reject conflicting IDs, missing bilingual labels, unknown dimensions, ambiguous dated mappings, cycles and type promotion by inheritance. A synthetic source with one field must require only a single mapping and standard method.

#### P2. Make explicit alternatives executable and verifiable

**Depends on** P1. **Decision** — reuse the transition compiler and add property and representation checks.

- Revise `actions/model/transitions.py`, `actions/operations/_builders.py` and `actions/catalog/transitions.py`. Add a harmonisation function distinct from integration. Provide reusable case constructors for native extraction, restored tables, additions, comparison and persistence. Start with the FNS path. Keep remaining cases enumerated until their migration.
- In `actions/preparation/transitions.py`, `compilation.py` and `actions/plan/models.py` bind one case to the asset/profile and digest. Validate the selected method and actual inputs after dispatch. Enforce required calls, grouped outputs, mandatory validation and permitted effects after cutting.
- Replace blanket managed persistence on migrated alternatives by explicit obligations. Keep physical evidence out of T. Distinguish no capability, unsupported profile, unknown reachability and unmet evidence.

**Tests and gate.** Extend `tests/actions_target/test_operation_transitions.py` and `test_preparation.py` with ambiguous same-port alternatives, wrong source, mixed profile, stale witness, missing check, invalid guard and hidden write. A compatible source and a valid requested subset prepare through exactly one variant. An unsupported profile fails before I/O.

#### P3. Expose read-only inspection and independent original handling

**Depends on** P2. **Decision** — select acquisition, local open and retention independently.

- Introduce N01–N05. Adapt source state, inventory and availability code from `sdk/space/planning/` and `core/processing/`. Return typed candidate sets, coverage, verification obligations and comparison limits. Separate local presence, publisher assessment and processing decisions.
- Refactor `sdk/space/acquisition/sources.py`, `execution/series.py` and `core/commands/materials.py` so an accepted material can feed C59 and a parser concurrently. Keep O05 as the intentional streaming-retention case. Resolve allowed destinations through existing storage profiles.
- Add tests for an admitted local file, a stored O, a missing issue, a contaminated claim, an unknown directory and a failed retention while parsing succeeds.

**Gate and result.** `tests/integration/space/fns/test_materials.py` proves inventory makes zero HTTP calls, read-only plans make zero managed writes, O-only makes zero statistical parses and retaining a supplied material performs no second fetch. Confirmation and presence are separately visible.

#### P4. Build reversible, independently usable records

**Depends on** P1–P3. **Decision** — share the inverse reader between managed and direct callers.

- Implement N06–N10 and the two O46 cases. Split `sdk/space/acquisition/writer.py` into pure encoding and controlled commitment. Split `records.py` into physical verification and semantic reconstruction. Move common code to F03/F09. Introduce profile-specific digest inputs and independent selection slots.
- In `sdk/space/planning/{resolution,objectives}.py` allow a direct R entrance without choosing O first. Recheck content, profile, selection and actual controls. Make exact and projection replay separate contracts. Extend `sdk/space/layout/naming.py` for multiple profiles and partial scopes.
- Add failure injection before member verification, before group publication and after publication before acknowledgement. Test independently stored R.source and R.derived examples with and without a shell.

**Gate and result.** `tests/integration/space/{test_transition_readers,test_record_filenames}.py` plus new `fns/test_detached_records.py` prove typed restoration in a fresh root with no source directories or network. A lost basis is diagnosed precisely. Partial writes never replace a complete visible group.

### 11.2 Two FNS sources and the shared post-parse mechanism

#### P5. Publish the domain’s harmonised list and source plans

**Depends on** P1–P2. **Decision** — define the requested statistical answers before rewriting parsers.

- Create F16 and update F15. Enter I05–I08, Y1–Y3, all nine M members and three calculated size totals with exact populations, RU/EN names, dimensions, quantities, units, eligibility and comparison restrictions. Add a controlled synonym table and reject ambiguous direct resolution.
- Declare the A–C3 plans, one native JSON schema, R1–R5 profiles, Q1–Q5 dependencies and T1–T6 rules. Derive alias projections from one binding table. Link supplied wide fields to the native roles. Keep sheet geometry separate from definitions.
- Expose `metrics.list/search/resolve` in `sdk/client.py` and `sdk/machine.py`. Provide a dry selection explanation with required native fields, control-only reads, candidate dates, profiles and gaps.

**Tests and gate.** `tests/domains_target/fns/test_indicators.py` resolves corporate microenterprises to M04, distinguishes Y2/Y3, returns both language variants and identifies missing pre-C2 Y2. Against a deny-all provider set, resolving the 2026-12-01 comparison yields exactly two candidate dates and no I/O.

#### P6. Complete publication discovery and change assessment

**Depends on** P3 and P5. **Decision** — preserve one occurrence identity throughout discovery, acquisition and verification.

- Update F17, `actions/operations/external/source/check.py` and `originals/series/_acquisition.py`. Add next-page candidates to C09, page budget and cycle guards to O01, and query-specific comparison to C11. Support provided pages and previous-year cards.
- Constrain the SME date selector and enforce regular/exceptional request rules. Bind POST bodies, actual dates and validator evidence. Share a received body across check, save and parse. Do not infer publication dates from filename timestamps.
- Exercise U1–U9 using synthetic transports and pinned publisher excerpts where available. Keep the low-level distinct-body test in `tests/domains_target/test_selective_comparison.py` valid by using different admissible months.

**Gate and result.** `tests/domains_target/fns/test_publication_graph.py` verifies bounded January discovery, irrelevant options, duplicate links, edited bytes at a constant URL, partial listing and independent local import. One body check plus extraction performs one asset transaction per required occurrence.

#### P7. Implement selective 1-YUR extraction

**Depends on** P2 and P5. **Decision** — a typed iterator replaces the intermediate CSV.

- Revise `methods/tables/{legal_entities,legal_rows}.py` and `methods/interpretation/legal_entities.py`. Select Part I before unpacking. Compile required sheet codes, captions, columns, territory keys, supporting controls and exclusions. Read each required geographic index once.
- Pass bounded selection to C16 and `actions/operations/records/extraction/_extraction.py`. Preserve a safe broader physical scan for unsupported formats. Emit source tokens, actual coordinates, header and issue evidence. Separate static shape from per-release metadata.
- Extend `methods/validation/observations.py` and `tests/domains_target/fns/test_static_domain.py` with A/B/C1/C2/C3 boundaries, changed captions, wrong Part, duplicate members, sparse 2019, disputed and national controls, and a one-field request.

**Gate and result.** Selected extraction equals the independent full parse projected to the same fields, statuses and controls. Zero Part II decodes and zero CSV round trips. Valid Part I coverage is reported independently from the full publication. A future changed layout produces a diagnostic.

#### P8. Implement single-pass SME extraction

**Depends on** P2 and P5. **Decision** — use the same physical JSON evidence for identity and interpretation.

- Update `sdk/space/intake/recognition.py`, `acquisition/sources.py`, `core/commands/decoding.py` and F18. Transfer token-preserving evidence to the parser when intake already decoded the body. Preserve an O-only lightweight path.
- Implement selected counter and control masks, level and alias rules, source-date consistency, text-code checks and Q1–Q4 diagnostics. Keep published values separate from the candidates in `methods/validation/sme.py`.
- Extend `tests/domains_target/fns/test_static_domain.py` and add `test_sme_selection.py` covering level 0 alone, duplicate subjects, mixed dates, 2016, nine roles, extra fields, booleans, negative values, zero, protected missing cells and an inconsistent grand total.

**Gate and result.** A combined receive, R3 and M04 request decodes one response once. The result carries the tenth unchanged, no calculated subtotal in source output, no incorrect individual-entrepreneur contribution and no unnecessary interpretation of unrelated measures.

#### P9. Bind and prove all five FNS record profiles

**Depends on** P4, P7 and P8. **Decision** — guarantee independent native replay before attaching alignment.

- Implement F19 and bind each profile to C92, N06 and N10. Move relevant archive schema checks from `sdk/analytical/regional/archive.py` and wide parsing from `periods/inputs/real_economy.py`. Preserve projection losses and stable issue/edition identity.
- Define mandatory columns, nullable and protected cells, exact aliases, table naming, native periods and side evidence. Implement `source`, `projection` and `derived` verification branches. Allow narrow R1/R3 without unrelated archive-required columns.
- Test original → native → encode → reopen → selected native, supplied archive → native and incoming CSV without shell. Delete or deny O access in a disposable fixture, restart, and repeat the same query.

**Gate and result.** `tests/integration/space/fns/test_record_profiles.py` passes for R1–R5, including conflicting dates, mismatched claim, unavailable Y2, Q4 without subtotals and partial-scope rejection. No raw read or HTTP on a qualified warm R path. R1 cannot overwrite R2 or R3 overwrite R4.

#### P10. Implement one post-parse property evaluator

**Depends on** P1, P2 and P5. **Decision** — share rule execution between N12 and O22. Develop against native test tables without a parser.

- Implement F02, N11/N12 and the new typed C29/O22 surface in F05–F06. Add property gains to planning. Support explicit property subsets, topological closure, deterministic batches, applied-reference evidence, exact arithmetic and incremental reuse.
- Update `core/execution/acceptance/qualifications.py` and shared codecs. Check native integrity, actual grain, complete property proof, conflict and coverage. Move the old `universe/alignment/observations.py` definition and make the operation assessment public.
- Add `tests/unit/shared/test_harmonisation.py` for all H1–H8 independently, combinations, repeated application, missing native basis and changed reference. Include an exact millions-to-billions test before applying to any real monetary series.

**Gate and result.** Running additions immediately and after replay yields the same projected facts. Reapplying H5 or H6 with unchanged inputs is idempotent. Date-only evaluation never requests the geography service. No global orchestration or per-cell task is necessary.

#### P11. Implement FNS alignment and multi-release composition

**Depends on** P9 and P10. **Decision** — evaluate the release-specific interpretation before merging comparable contributions.

- Replace F20 alias rewriting with typed H1–H8 requirements from F16. Bind effective definitions to actual occurrences. Add territory checks, calendar inversion, restricted Y3 use, bilingual terms and collision checks.
- Modify `shared/data/history/{ledger,view}.py` and `actions/scenarios/series/_recipe.py`. Separate invariant statistical schema from per-release provenance. Preserve all revision candidates. Merge compatible qualified issues or return a typed collection with explicit breaks. Never call a date parser on a synthetic history ID.
- Add `tests/domains_target/fns/test_harmonisation.py` covering T1–T6, codes 29/72/50/83, all legal kinds, January/February 2023, conflicting definitions and two editions of one release.

**Gate and result.** The Tula pair appears with two preserved native dates and one common boundary. Full and property-only results agree on their shared properties. A changed definition blocks unsupported arithmetic without erasing permitted source display.

#### P12. Make calculations independently reusable as records

**Depends on** P4 and P11. **Decision** — retain calculation facts under their own identity.

- Add `calculations/register_subtotals.py` and register `fns.register_subtotals`. Reuse verified component checks. Require approved disjoint formulas, usable statuses and exactly matched source keys. Retain the guards of `fns.stock_change` and `fns.stock_share`.
- Extend `core/commands/calculations.py` and N06–N10 only for generic lineage and profile handling. Bind operation outputs to their actual formula, evidence and operands. Preserve reported and calculated alternatives separately.
- Test complete components, conflicts, withheld totals, valid zero, missing denominator, period changes, definition breaks and a formula change invalidating only derived tables. Compare with `tests/integration/standard_routes/test_regional_register_checks.py`.

**Gate and result.** M02 from R4 is retrievable as calculated with three named parents. The original R4 remains unchanged. A missing component blocks the result. A reported M02 from R5 retains its original status.

#### P13. Complete direct FNS calls and one real downstream consumer

**Depends on** P6, P11 and P12. **Decision** — prove independent operations and a complete explicit path before adding general planning.

- Implement N13. Adapt both FNS product contracts and their generic rendering input. Wire native, standardised and aligned values separately. Resolve required properties from the product. Remove automatic alignment for every product.
- Migrate the FNS portions of `actions/products/regional_mart/periods/inputs/{economy_materials,real_economy}.py` to qualified input adapters. Remove duplicate arithmetic, geography and issue inference for migrated slices. Keep sheet names, order and display ends in the product.
- Exercise independent typed calls from section 8 and an explicit graph with two columns. Include a non-workbook consumer of aligned observations. Use existing `test_regional_economy.py` and `test_source_lifecycle.py` for comparison.

**Gate and result.** One can call all FN01–FN18 components in their proper direct or host context, with controlled storage and no required SQL. Native R, standalone aligned facts and rendered output can coexist. This is the first usable explicit FNS implementation. Managed multi-goal acceptance follows.

### 11.3 Managed composition and FNS completion

#### P14. Compile all requested goals into one dependency plan

**Depends on** P2–P4 and P13. **Decision** — make the managed API an adapter to the action compiler.

- Implement F07. Extract the pure solver and normalisation from `sdk/space/planning/{goals,objectives,routes,solver}.py`. Replace task-to-route switches for migrated targets with catalog-bound alternatives. Pass observed inventory and budget as immutable values.
- Support named multi-root goals, typed references, per-output roles, explicit action obligations and separate read, retention, access and effect policies. Integrate eligibility of detached R, date inversion, property prerequisites and exact predicate unions. Reuse O33 for compatible decision sets.
- Lower E→W via transient accepted data. Replace the prohibition on Wiki with forbidden R retention by a check that a viable producer and acceptable proof exist. Add bounded discovery continuation, variant witnesses and deterministic rejection reasons.

**Tests and gate.** Extend `tests/integration/space/test_goal_planning.py` and `tests/actions_target/test_preparation.py`. Demonstrate all three cold entrance choices, warm R, a cheaper invalid alternative, incompatible facts, overlapping predicates, cycles, changing inventory, empty selection and exhausted search. An explainable plan identifies every required write, mandatory control and shared producer before execution or marks the remaining evidence as pending.

#### P15. Run independent branches with shared values and failures

**Depends on** P14. **Decision** — exploit the existing coordinator and shorten the managed serial path.

- Replace sequential migrated paths in `sdk/space/execution/{goals,batch,series}.py` and `sdk/space/session.py` with submission of the common graph. Keep an ordered effect boundary for each conflicting slot. Use existing owned references and release on final demand.
- Add an isolation test for unrelated supplied guards. If necessary, implement the narrowly scoped compiler and verifier change in 9.4. Keep `core/execution/work/{basis,owner}.py` admission and cancellation invariants intact. Include missing content dependencies only where a counterexample proves a false hit.
- Instrument physical calls, unioned selections, retained/scratch bytes, planning eliminations, joins, peak active work and deferred effects. Bound input windows for large releases. Test disabled cache, one worker, multiple workers and a consumer that stops early.

**Gate and result.** `tests/integration/space/fns/test_shared_execution.py` reproduces G19–G23. A deterministic two-worker barrier proves overlap without timing assumptions. One failed source blocks its own dependants only. `tests/core_target/{test_member_outcomes,test_value_lifecycle,test_work_accounting}.py` still pass. No second executor was introduced.

#### P16. Unify acceptance, leases, file delivery and observability

**Depends on** P14–P15. **Decision** — retain independent uses until every consumer has finished.

- Revise `sdk/space/contracts.py`, `results/{uses,selection,export,receipts}.py` and `core/execution/results.py` as needed. Derive roles from accepted ports, expose goal results under failed aggregates, and identify expired transient values without false recovery.
- Extend O51/O52 to accept frozen groups of leased or durable representations. Reuse one verified membership decision. Validate names, lengths, checksums, companion relationships, collisions, expiration, acknowledgement and interruption. Keep O35 for durable delivery obligations.
- Preserve mandatory journal facts and aggregate progress. Subscribe through existing dispatchers at command, operation, scenario, cascade and goal scope. Report partial, failed, cancelled and unknown independently of notification delivery.

**Tests and gate.** Extend `tests/integration/space/{test_transfer_selection,test_zip_delivery,test_result_bindings,test_managed_run}.py`, `tests/core_target/test_optional_observer_dispatch.py` and `tests/integration/standard_routes/test_journal_delivery.py`. A confirmed single file and temporary ZIP agree on bytes. A stalled observer never blocks the producer. Unknown writes reconcile after restart without duplicate effects.

#### P17. Migrate ordinary FNS product paths and the SDK

**Depends on** P13–P16. **Decision** — remove the alternate source pipeline for both monthly tables.

- Make `sdk/space/{api,execution/dispatch,execution/analytical}.py` and `sdk/client.py` accept common request intents for FNS. Remove hardcoded inference of an FNS product ID. Supply host capability explicitly. Keep direct and managed previews consistent.
- Bind the ordinary regional period path in `sdk/analytical/regional/{prepare,archive,run}.py` and `actions/products/regional_mart/periods/` to FNS operations. Move all FNS calendar, aliases and totals out of the product. Review pilot and prepared-input paths for residual raw counter access.
- Add strict and partial FNS view profiles with no unreviewed statistical fallbacks. During the broader product migration, other inputs may stay behind their current typed adapters. Verify their unaffected output.

**Gate and result.** `test_regional_economy.py`, `test_regional_register_checks.py`, `test_regional_derived.py` and `tests/integration/space/test_regional_edition.py` prove identical selected values, origins and calendar labels through direct, managed and period routes. No FNS token-to-indicator logic remains in SDK or Wiki. Wiki-only and memory-only paths work with no R file.

#### P18. Accept the first end-to-end implementation

**Depends on** P0–P17. **Decision** — require reproducible scientific results and measured work, independently.

- Run all FNS and common checks in section 12. Compare separate runs to a single combined run with the same input identities, access, selection and cut. Include an independent hand-calculated oracle and the paired historical fixtures.
- Test cold source, O-only, R-only, warm restart, same-date correction and changed reference. Collect observed physical counts and memory bounds. Test isolation with an empty root and denied network. Replace the obsolete FNS instructions in `docs/current-how/{fns-data-pipeline,fns-action-migration,operation-transitions,data-reuse}.md` with the working contract and examples.
- Record remaining unreviewed layouts as capability limits. Remove superseded FNS-only methods and test-only bypasses once all callers have moved. Do not equate missing historic evidence with successfully tested coverage.

**Gate and result.** A reviewer can reproduce both monthly series individually and together, request any supported property, save and reopen the same statistical scope, obtain only Wiki and independently transfer exact files. Every non-optional FNS assertion passes. Performance claims include measured counts. Additional publisher migrations may now begin.

### 11.4 Scale without changing the FNS design

#### P19. Migrate CBR credit tables and escrow

**Depends on** P18. **Decision** — validate the indicator model against overlapping workbook names, mixed units and different quantities before bulk conversion.

- Create `domains/cbr/common/indicators/{credit,project_finance}.py` and family bindings. Inventory all 20 corporate and 11 household lending declarations. Qualify I01–I04 first. Resolve D8 with reviewed header and interval evidence. Bind one real verified monetary field to the exact H5 conversion test.
- Move the selectors from `periods/inputs/finance.py` and projections from `sdk/space/acquisition/writer.py` into `domains/cbr/methods/{tables,interpretation,records,alignment}/`. Extend physical selector evidence in `core/formats/spreadsheets/`. Move escrow checks into N15 and retain HTML and workbook alternatives.
- Test `table_4` collisions, changing sheet order, merged headers, repeated annual blocks, currencies, inconsistent units, stocks versus flows, authority over escrow dates and independent history coverage. Compare selective and complete decoding on representative OOXML and legacy inputs.

**Gate and result.** Two different lending workbooks can supply selected portfolio and overdue facts without ambiguous binding. One declared million-to-billion conversion occurs once across two consumers. Every remaining family member has a supported scope or an explicit blocker.

#### P20. Separate forms, mechanical conversion and genuine T

**Depends on** P4, P16 and P19. **Decision** — preserve technical utility and correct overstated data positions.

- Revise `domains/cbr/routes.py`, `series/reporting_forms/`, `actions/operations/readables/dbf/`, `core/commands/{tabular_export,space_readers,publications}.py` and `sdk/analytical/forms/`. Introduce N17 and split O31's pure pair from retained artifact or requested W export. Remove X2/X3 overlays after moving their callers.
- Audit existing pair locations read-only. Verify CSV/companion identity before explicit controlled import into the technical contract. Preserve originals and unclassified files. No automatic mass rename or deletion. Ensure `_registry` retains indexes and proofs rather than large primary datasets.
- Implement N14 as an optional capability with real provider evidence, source anchors, confidence, review and typed T admission. Remove the physical pass-through claim. Bind N18 and N19 to the same transcription profile. Open existing renditions offline without requiring a generation provider. With no provider, discovery shows unsupported. Exercise this with a deterministic test provider.
- Test form 101 balances and turnover separation, independently reviewed 102/123/135/802/805 scopes, 134/803 restrictions, archived DBF ordinals, companion corruption, standalone conversion and T-only retention.

**Gate and result.** Mechanical CSV cannot satisfy T. Verified technical pairs can still be exported and restored. A source may produce only R, only T where supported, or only technical files. A transcription cannot supply statistical facts without a reviewed parser and validation.

#### P21. Migrate office observations and coupled calculations

**Depends on** P18–P19. **Decision** — use the existing neutral calculation to demonstrate multi-source contracts.

- Move `sdk/space/derivations.py` and `execution/operations.py` operand-specific knowledge into the bindings of `actions/catalog/neutral.py` and domain-owned series. Keep a common comparison command plus specialised eligibility.
- Accept direct live captures into R with an explicit observation instant. Replace immediate managed rereads with accepted values. Match January population to dated territorial office definitions and reject wrong perimeters, missing controls and denominator zero.
- Test direct R, historical cut, future-only live capture, component changes on 2022-04-01 and parity with a pinned model slice only when the optional provider is installed.

**Gate and result.** The same published operands give identical values and restrictions through the R and eligible U routes. No model is necessary for the R route. A live listing never fabricates historical coverage.

#### P22. Migrate Rosstat publications and paired releases

**Depends on** P18 and P20. **Decision** — test irregular sections and inseparable outputs under declared bindings.

- Extend `domains/rosstat/common/kep2.py` and `common/population/`, `methods/tables/extraction.py`, `series/` and `routes.py`. Turn current indicator definitions into domain-owned entries. Bind per-section markers, periods, native units and reviewed industrial layouts.
- Generalise C90/O44 into N16, preserving the specialised population method, priority decisions and both outputs. Remove population switches from `sdk/space/planning/requirements.py`, `execution/series.py` and acquisition after parity. Make durable parent requirements explicit in the applicable binding.
- Exercise `tests/domains_target/rosstat/test_tables.py`, `tests/integration/space/test_population_records.py` and `test_goal_planning.py` with missing sheets, conflicting revisions, bulletin priority, percentage scaling, historical member changes and unreviewed national tables.

**Gate and result.** A narrow KEP2 selection agrees with full interpretation including evidence. Source-only regional or national materials cannot claim unsupported R. Both population tables become visible coherently. A user may retrieve one accepted member without discarding its group proof.

#### P23. Complete Minfin, Frank RG and remaining CBR families

**Depends on** P18–P22. **Decision** — close scope gaps without manufacturing domain competence.

- Move Minfin budget and fund definitions, period restrictions and reversible formats into `domains/minfin/{common,methods,series,calculations}/`. Separate YTD, interval, point-in-time and valuation treatments.
- Migrate `sdk/analytical/frank_directory.py` to explicit local inventory, declared families, optional maintenance and bounded transfers. Remove X1 after the final import in `sdk/analytical/execution/context.py` is replaced. Keep recognition-only families explicit.
- Complete D12 family-by-family, including reconstruction calculations and qualifications. Use a generated series × action × profile × level report. Review every missing binding as intentionally unsupported, awaiting evidence, or defect with an owner.
- Extend `tests/domains_target/{minfin/test_static_domain,frank_rg/test_domain,cbr/test_routes}.py`, existing SORS tests and direct/managed parity tests.

**Gate and result.** All active declarations appear in capability discovery with actual limits. A simple file family needs no new planner code. At least one irregular example per migrated supported family has native, replay and negative tests. Unknown layouts stay blocked.

### 11.5 Final consolidation

#### P24. Converge existing scenarios, cascades and the regional mart

**Depends on** P17 and P19–P23. **Decision** — keep the seven purposes and two coordination contracts only where they carry distinct obligations.

- Finish S1–S7 and K1–K2 changes in section 4.4. Route required children, optional siblings and edition publication through ordinary graph scopes. Keep thin S3/S4 as contract projections without independent business logic. Replace the S2 catch-all union by an exact selected variant.
- Move period assembly and publication from `sdk/analytical/regional/run.py` into S6 with `ru-core` and `ru-macro` profiles. Preserve S7's one-view pattern. Map M2–M9 to typed presets, migrate remaining clients inside Stratbox, then remove duplicate loops and pilot-only defaults.
- Compare complete/partial slots, dependent membership, frequency bases, annual close, closure after cancellation, and all workbook contents. Cover `tests/integration/space/{test_regional_scope,test_regional_archive,test_regional_edition}.py` and `tests/integration/standard_routes/test_regional_derived.py`.

**Gate and result.** Direct and managed profiles use the same registered graphs. The existing `ru-macro` fixture still yields 93/91/92 sheets and `ru-core` 81/81/81 where the fixture demands them. Required release failure never publishes a complete edition. Optional failure stays visible.

#### P25. Remove obsolete routes and prove host-independent operation

**Depends on** P24. **Decision** — finish the migration by deleting the superseded owners and locking the invariants with tests.

- Delete migrated ID switches from `actions/operations/_transitions.py`, hardcoded SDK task-to-operation maps, X1–X3 objects, redundant structured dispatch, duplicated product parsing, stale blanket alignment flags and superseded handlers. Keep genuinely distinct caller entrances and controlled experimental overlays. Check every reverse import including notebook examples.
- Complete tests for the five environments, journal recovery, forecasted versus observed work, packaging-independent discovery and missing optional providers. Update the maintained architecture and user guides in `docs/architecture/` and `docs/current-how/` as standalone explanations. Update only the examples owned by Stratbox.
- Run the local package integrity and import checks, the targeted suites, then the full test suite. Reconcile all baseline definitions against keep/change/replace decisions and all additions against actual independently callable contracts. Publish a measured acceptance report for the implementation, separate from this plan.

**Gate and result.** Every supported entry has a typed, traceable route and no shadow business implementation. All applicable acceptance rows pass. Deferred capabilities report explicit limits. The optional model provider remains isolated and no new scheduler or database is required.

### 11.6 Scheduling, removal and restart policy

| ID | Earliest parallel work | Required join |
|---|---|---|
| J1 | After P1, author FNS cards alongside transition and storage work. | Freeze interface agreement before P6–P8. |
| J2 | P6, P7 and P8 use independent fixtures. P10 can use native hand-built rows after P5. | P9 requires both parsers. P11 requires P9 and P10. |
| J3 | Instrumentation and host fixtures can evolve before the multi-root path. | Compare explicit and automatic plans only after P13. P18 gates wider migration. |
| J4 | After P19, independent domain teams may prepare inventories and tests while forms are being migrated. | Complete paired and technical contracts before deleting SDK exceptions. |
| J5 | Remove superseded paths at each proven cutover. | Preserve source artifacts, issued receipts and identifiable archived formats. A reader for a legitimate historical source format is a data requirement even when the previous SDK is retired. |

For a failed phase, halt its cutover, keep the last accepted data generation and replan from verified evidence. Do not run two effect-producing paths in parallel for a comparison. Compare prepared plans or execute against separate disposable destinations. Any migration of existing physical material requires an inventory, an explicit destination plan and verification of the copied group before retirement of old data.

## 12. Acceptance matrix and release evidence

### 12.1 Test conditions and independent oracles

Use a fresh disposable root per comparison. Freeze the catalog, fixture editions, geography edition, evaluation time, selection, access partition, worker and byte budgets. Test sequential independent requests and one combined request. Compare canonical observations by all key fields, native and standard values, unit, status, permitted use, source locator, scope and reference evidence. Compare effects by intended group and verified postcondition. Exclude incidental execution IDs and timestamps. Require byte equality for exact originals and deterministic CSV, semantic cell and manifest equality for workbook renderings.

A small synthetic SME fixture can define M04/M05/M06 = 70/20/10 and M07/M08/M09 = 40/8/2. Then M02 = 100, M03 = 50, M01 = 150 and the three cross-class sizes are 110, 28 and 12. R4 omits M02 and M03. Treat a published 101 for M02 as a conflict. Treat a protected M02 as protected even when the arithmetic is possible. Add a second region with a genuine zero and another release with a changed value. The reference expectations must be literal fixture facts, independent of the functions under test.

In the table below the stage is the earliest mandatory gate, with reruns at P18 for common and FNS rows and P25 for everything. External calls in counters are measured at provider boundaries. Decode, parser and alignment counters are measured inside their implementations, so hidden SDK work is visible.

### 12.2 Catalog, definitions and standalone invocation

| Test ID | Stimulus | Pass criterion | Stage |
|---|---|---|---|
| AT-A01 | Enumerate standard manifests and local overlays | Exact P0 membership and a single disposition per ID. Later removals and additions match the migration ledger. | P0 |
| AT-A02 | Discover in a clean process with network, scientific engines and writers disabled | Metadata available, no provider activation for discovery. A missing provider affects only reachability. | P2 |
| AT-A03 | Mixed case inputs, wrong target, overlapping rules, missing method, invalid guard | Preflight rejects before side effects, with the exact failing contract. | P2 |
| AT-A04 | Same command directly and through an operation | Equal typed value, scope and accepted uses where equivalent. Parent adds its own checks. | P2 |
| AT-A05 | All positions and data kinds including technical and transient ports | 14 D, 6 C, 1 S, 5 F, 10 X. No physical input automatically becomes T or statistical R. | P2 |
| AT-A06 | Ask for metric list, bilingual names, synonyms and ambiguous bankruptcy search | Stable IDs, two distinct bankruptcy candidates, approved members and restrictions. Missing translations rejected. | P5 |
| AT-A07 | Rename a display label, move a column, change a definition | Only dependent presentations, parser evidence or affected statistical uses respectively are invalidated. | P11 |
| AT-A08 | Explicit action versus result-only request | Exact requested action is executed or rejected. A result-only request may reuse accepted work with an explanation. | P14 |
| AT-A09 | Tampered plan, stale inventory, changed target binding | Reject or explicitly replan. No execution under a stale witness. | P14 |
| AT-A10 | Invoke each scenario and cascade independently and through the managed binding | Same selected definitions and accepted outcome semantics, including bounded member policies. | P24 |

### 12.3 Routes, retention and replay

| Test ID | Stimulus | Pass criterion | Stage |
|---|---|---|---|
| AT-B01 | Inventory for one period and two sources | Zero HTTP, zero commits. Missing, unreadable, stale, unverified and eligible returned separately. | P3 |
| AT-B02 | E→O only, then N04 | One selected payload acquisition, exact returned bytes, one requested O commit, no statistical parse or other data file. | P3 |
| AT-B03 | Existing O→R offline | One read of selected O for computation, zero network, no O rewrite. | P9 |
| AT-B04 | E→R only | One asset receipt per occurrence. R is the only retained data output. | P13 |
| AT-B05 | E→W only | No O/T/R group commits, one requested W publication or retention as specified, valid transient input proof. | P17 |
| AT-B06 | E→rendered value only | Zero managed data writes. Value usable through lease. Receipt does not imply later byte recovery. | P17 |
| AT-B07 | R-only clean process without originals, registry of original files or internet | Reconstruct with admitted profile and available evidence. No attempt to list or verify original members. | P9 |
| AT-B08 | R1–R5 exact and projected replay | Native key/value/status equality on admitted scope. Projection explicitly identifies exclusions. Lossless restoration also verifies identity. | P9 |
| AT-B09 | Corrupted checksum, wrong header, conflicting date, truncated companion, incomplete group | Reject invalid use. No overwrite of last verified group or silent reacquisition offline. | P9 |
| AT-B10 | Two projections of same issue, narrow after full, altered revision | Distinct identities and physical slots. No false full coverage from a narrow result. | P9 |
| AT-B11 | R→R.derived→W and independent derived reopen | One explicit calculation basis, retained parent identities, native input unchanged, no model service. | P12 |
| AT-B12 | Existing files→files and ZIP | Same keys, member bytes and required companions. No source parsing or extra managed ZIP. | P16 |
| AT-B13 | E/O→T and T→R using test provider | Verified transcription identity and anchors. Absent provider blocks only T. Changed transcript requires underlying source. | P20 |
| AT-B14 | Technical DBF pair and missing metadata | Round-trip under stated preservation policy. No AI claim. Missing companion blocks exact restoration. | P20 |
| AT-B15 | Model disabled then enabled with pinned fixture | FNS R/W paths run unchanged. Optional integration requires mappings. Slice preserves model origin and cannot overwrite R.source. | P21 |
| AT-B16 | Memory-only policy with oversized input | Explicit limit or approved bounded path. No unrequested scratch, hidden spill or partial visible file. | P15 |

### 12.4 FNS, calendar and scientific controls

| Test ID | Stimulus | Pass criterion | Stage |
|---|---|---|---|
| AT-C01 | January on preceding card, direct page and repeated link | Correct issue, one read per necessary page, cycle and page bounds observed. | P6 |
| AT-C02 | Unchanged listing, new bytes at same locator, incomplete listing | Listing alone never certifies unchanged bytes. Revised and indeterminate outcomes remain distinct. | P6 |
| AT-C03 | Same endpoint for two SME months | Two distinct requests with correct form bodies. Duplicate same-month goals share one body. | P6 |
| AT-C04 | ZIP, RAR, bare workbook, nested ambiguous Part I, Part II only | Verify actual carrier. Decode one eligible Part I or report specific conflict. | P7 |
| AT-C05 | Last and first months around each A/B/C1/C2/C3 transition | Correct sheet and printed codes for Y1–Y3. Pre-C2 Y2 unavailable. New geometry cannot inherit acceptance by date alone. | P7 |
| AT-C06 | Narrow all-forms query and 2019-06 exception | Correct all-forms scope and explicit unsupported kinds. No application of full-book minima to selected rows. | P7 |
| AT-C07 | Mixed dates, repeated code, one-digit token, leading zero, conflicting labels | Enforce actual response and profile grammar. Preserve text keys and unresolved conflicting geography. | P8 |
| AT-C08 | Nine counters plus unrelated JSON keys | Correct entity/size axes, exact integers and statuses. Unknown auxiliary keys tracked, zero retained. | P8 |
| AT-C09 | Six components with missing subtotals and inconsistent grand total | Q4 still detects conflict. No inferred missing component. | P8 |
| AT-C10 | Synthetic 70/20/10 and 40/8/2 fixture | Q1–Q5 yield 100, 50, 150, 110, 28 and 12. Calculated and reported origins remain distinguishable. | P12 |
| AT-C11 | Profile-authorised omission, protected total, unexplained blank | Only the permitted omission can yield a derived value. Protected, missing, zero and invalid remain distinct. | P12 |
| AT-C12 | Request H1–H7 individually, then as a union and directly via O22 | Same accepted facts for shared properties. No unrelated property evaluation. Only a fully qualified purpose receives H8. | P11 |
| AT-C13 | Evaluate H6 immediately and on reopened R | T1–T6 exactly. Preserve the source date including leap year, December rollover and the initial exception. | P11 |
| AT-C14 | Two consecutive 1-YUR editions across the 2023 shift | Correct per-release Y2 roles, no parse of a synthetic issue identifier, no implicit proof of methodology continuity. | P11 |
| AT-C15 | 29, 72, historical 50, absent 83 and overlapping totals | Dated geography and perimeter proof or unresolved status. No double assignment or fabricated totals. | P11 |
| AT-C16 | Y2 plus Y1, Y3 change, ratio with bad perimeter or zero | Block double counting, unsupported interval operation and invalid division. Keep valid source display. | P12 |
| AT-C17 | Repeated 1,250.500 million RUB conversion, then change rule | First and repeated results equal 1.250500 billion. Recompute from native on change or reject missing basis. | P10 |
| AT-C18 | Tula pair, sparse comparison, missing January release | Two native dates joined at the correct boundary, no forced ratio, no fabricated complete annual close. | P13 |
| AT-C19 | Repeat with another language or view-only scale | Native and standard identities stable. Only local presentation differs. | P13 |
| AT-C20 | Same-date revision at earlier and later knowledge cuts | Earlier result reproducible. Later competing candidates require approved selection or explicit conflict. | P14 |

### 12.5 Combined execution and operational acceptance

| Test ID | Stimulus | Pass criterion | Stage |
|---|---|---|---|
| AT-E01 | Cold joint request from 8.4 with pinned asset descriptors | G19–G23 exact physical counts, identical independent logical results, no extra intermediate reads. | P15 |
| AT-E02 | Same request with warmed R and original access denied | Zero payload requests and raw parses. Open each necessary R group once for computation. Execute requested late properties. | P15 |
| AT-E03 | Distinct regions and sizes, overlapping predicates, disjoint access scopes | Union only allowed predicates plus controls. No cross-product leakage or unauthorised work reuse. | P15 |
| AT-E04 | Disable caches, issue two consumers of one dataset | One shared producer by graph structure. Distinct outcomes and eligible uses remain. | P15 |
| AT-E05 | Force 1-YUR failure with successful SME R and strict combined product | SME R retrievable. Product and strict ZIP blocked. Shared failure observed once. Aggregate reflects actual obligations. | P16 |
| AT-E06 | Fail O write after verified receipt | Independent R can succeed. Mandatory O goal remains failed. Explicitly dependent branches wait or fail. | P15 |
| AT-E07 | Cancel one consumer during shared work, then cancel last consumer | First cancellation retains the other demand. Last cancellation stops eligible work and releases storage exactly once. | P15 |
| AT-E08 | Two workers and deterministic barriers, then one worker | Independent branches overlap when allowed. One worker completes without nested wait deadlock. Same scientific outcome. | P15 |
| AT-E09 | Slow observer, overflow, reconnect, failed delivery | Journal remains complete, replay from cursor, no duplicated acknowledged notification, no observer blockage. | P16 |
| AT-E10 | Crash before commit, after commit before acknowledgement, restart | Prior generation intact or new generation reconciled exactly once. No blind resend of an unresolved effect. | P16 |
| AT-E11 | Offer expiry, destination collision and partial transfer | Accurate per-member state, no false delivery confirmation. Temporary files released on close. | P16 |
| AT-E12 | Identical file used as primary for one goal and evidence for another | Correct role per use, no double file, independent progress and accepted access under failed aggregate. | P16 |
| AT-E13 | Wide workload, exhausted graph limit and partial page | Bounded memory and concurrency, explicit residual demands, no success for a truncated frontier. | P15 |
| AT-E14 | Standard direct call, DataSpace, isolated notebook, transient host and machine request | Equal facts under equal permissions. Missing optional capabilities fail precisely and locally. | P18 |
| AT-E15 | Physical accounting cross-check | Planned eliminations, joins, hits, invocations and effect counts reconcile with instrumented providers. Completed and remaining counts close on the original denominator. | P18 |

### 12.6 Expansion and final release

| Test ID | Stimulus | Pass criterion | Stage |
|---|---|---|---|
| AT-X01 | Corporate and mortgage `table_4` and conflicting issuance semantics | Distinct bindings and verified units. Contradictions block quantitative use before publication. | P19 |
| AT-X02 | Selective OOXML versus broad legacy decode | Selected observations, controls and evidence agree. Unsupported savings are reported honestly. | P19 |
| AT-X03 | DBF forms, stock and turnover, excluded form | Preserve ordinals, explicit frequency and bank identity. Reject unqualified calculations. | P20 |
| AT-X04 | Office capture history, January density and changed territorial membership | No current-for-past substitution. Denominator and composition match the selected date and perimeter. | P21 |
| AT-X05 | KEP2 contents, duplicate year, changed SEP heading and percentage | Correct selected section or contained ambiguity. No second percent scaling. | P22 |
| AT-X06 | Operational population and bulletin for the same year, competing revisions | Bulletin priority under admissible cut. Conflict diagnosed. Paired files qualify together. | P22 |
| AT-X07 | Minfin January reset, rolling replacement, fund stock and Frank RG unreviewed delivery | No automatic YTD reinterpretation or filename-based numeric qualification. Local-only access respected. | P23 |
| AT-X08 | Regional strict/partial outputs, two profiles, mixed member cascade | Exact workbook roles and counts, valid selected data, distinct partial slot, no false full edition. | P24 |
| AT-X09 | Remove superseded imports and run clean catalog construction | Every disposition traceable, no hidden SDK business routes or implementation-only source dependencies. | P25 |
| AT-X10 | Full local verification and optional provider isolation | Integrity and import checks, targeted tests and full suite pass with documented optional skips. All required acceptance rows have evidence. | P25 |

### 12.7 Evidence required before declaring the plan implemented

For each acceptance row retain fixture identity, catalog and provider configuration, selected action/case, expected and actual values, counters, effect receipts or precise failure, and test location. For performance run at least the cold, warm, changed-reference, one-revised-release and failure cases at fixed budgets. Compare separate runs, the combined graph and a minimal independently written reference route using the same physical primitives. Use medians and tail observations across repeated runs. Report peak memory, scratch, decoded sheets, bytes, provider calls, critical path and queue time. Avoid hard-coded machine-independent seconds. A wall-time improvement cannot excuse a duplicate fetch or weaker validation.

Run the following checks locally during implementation from the repository root, with the selected environment recorded.

```bash
python scripts/check_release_integrity.py
python scripts/check_internal_imports.py
python -m pytest -q tests/actions_target tests/domains_target/fns tests/integration/space
python -m pytest -q
```

P18 closes the first usable end-to-end migration. P25 closes the wider architectural work when the full applicable matrix passes and all remaining limitations are discoverable. An absent provider, an unreviewed source layout, a statistical definition break or an unresolved effect is recorded as such. None is evidence of successful processing.
