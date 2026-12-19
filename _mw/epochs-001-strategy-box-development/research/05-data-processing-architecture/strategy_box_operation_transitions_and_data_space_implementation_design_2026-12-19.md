# Implementing operation transitions and goal-driven DataSpace execution in Stratbox

**19 December 2026 · Engineering research · Stratbox · Implementation design, migration and verification · Proposed target**

Start with one end-to-end request. Ask for the records of form 101, keep its technical conversion, reopen the run and offer exactly the records first as files and then as a ZIP. The same test exposes errors in capability selection, material retention, proof of completeness, primary output selection and transfer lifetime. Make it pass through the existing execution engine before enabling general search. Use paired population releases as the second path. They force the design to distinguish the unit of production from the unit a reader consumes.

This design translates the functional study of operations and data roles into changes to the library. It is based on static inspection of `main` at `1eebf0e5c39829c31423b2f0f73fbb824067aa47`. Paths without a repository prefix start under `src/stratbox/`. Proposed types, modules, signatures, test names, limits and examples specify work to do. Current counts refer to declarations. Implementation, execution of tests and validation on live data remain separate work.

## Contents

1. **System boundaries.** Place each decision in one existing layer and separate the three graphs.
2. **Types and invariants.** Define the immutable vocabulary, identities and admissible transitions.
3. **Catalog compilation.** Connect operations to domains, recipes, placement, overlays and discovery.
4. **Operation migration.** Assign the 44 definitions and design the additional executable units.
5. **Managed requests.** Define direct calls, goals, selection, policy and the analytical task surface.
6. **Route planning.** Select editions, solve complete alternatives, bound exploration and explain failures.
7. **Preparation and execution.** Lower choices to Core, share work and control effects, concurrency and cancellation.
8. **Publication and results.** Commit coherent members, verify reads and preserve the goal relation across reopen.
9. **Transfers.** Implement file and ZIP operations, read-only selection, leases and confirmed handoff.
10. **Records and domains.** Qualify writers, readers, all 26 collections and recurring domain choices.
11. **Universe.** Implement integration, snapshot recovery, qualified reads and derived facts.
12. **Cross-source calculation.** Prove equivalent routes using stationary offices per 100,000 residents.
13. **Product and client behavior.** Assemble editions, expose machine contracts and preserve operational evidence.
14. **Delivery of the implementation.** Order the changes, switch existing roots and remove superseded decisions.
15. **Verification.** Specify the acceptance suite, adverse cases and release evidence.

## 1. System boundaries

### 1.1 The three graphs have different keys

| ID | Graph | Nodes and relations | Answer | Owner |
|---|---|---|---|---|
| G1 | Capability | Typed input groups, output obligations and bounded alternatives in a catalog snapshot | Can a method establish this claim for this target? | `actions/model` and `actions/catalog` |
| G2 | Fulfilment | Requested coordinates, candidate revisions, selected operations, materializations, uses and outstanding effects | Which evidence is available and which work remains in this space? | `sdk/space/planning` with neutral data contracts |
| G3 | Execution | Bound calls, ports, checks, claims, resources and acceptance scopes in a sealed plan | Which commands may run and what constitutes success? | `actions/preparation`, `actions/plan` and `core/execution` |

G1 can contain cycles. G2 is a finite decision for a request and an inventory observation. G3 is a prepared program for one executable portion of that decision. An accepted reusable R can remove an entire extraction from G3 while G2 still records the obligation, chosen key and evidence. A new publication discovered during a run can justify a new G2. It cannot change a sealed G3 behind the caller's back.

`Transition` is a declaration on an operation. Keep command, operation, scenario and cascade as the executable levels. Commands do elementary work. Operations own standalone results. Scenarios combine operations and other scenarios. Cascades organize scenarios. Keep the existing allowed-call checks, including operation calls to commands or operations. A managed run owns the obligations crossing storage and execution boundaries.

```mermaid
flowchart TD
    D["Domain profiles"] --> C["Compiled capabilities"]
    O["Operation contracts"] --> C
    I["Inventory view"] --> S["Resolve a goal"]
    C --> S
    S --> K{"Qualified result?"}
    K -->|Yes| V["Verify selected use"]
    K -->|No| P["Prepare authorized calls"]
    P --> X["Execute and accept"]
    X --> M["Commit required groups"]
    M --> V
    V --> R["Record goal outcomes"]
    R --> F["Return selected references"]
    R --> H["Open requested transfer"]
```

### 1.2 Import direction and change ownership

| ID | Existing area | Implementation responsibility | Keep outside |
|---|---|---|---|
| B1 | `shared/data/space`, `shared/data/codecs` | Closed values for positions, selectors, scope, profile references, portable evidence and result bindings | Catalog lookup, SDK objects, file handles, SQL connections |
| B2 | `actions/model`, `actions/operations`, `actions/commands` | Declare action contracts, graph bodies, possible calls, effect and reuse rules | Concrete provider access, domain imports, path construction |
| B3 | `domains/<owner>` | Series, feeds, interpretation, qualifications, dated relationships, method references and fixture expectations | SDK dispatch, directory writes and a second operation registry |
| B4 | `actions/catalog` | Join declarations once per snapshot, validate and index them | Filesystem probing or network discovery during catalog assembly |
| B5 | `actions/preparation` and `actions/plan` | Select, bind, validate and seal executable work | Imports from Core execution, calls to DataSpace or reverse imports from plan to preparation |
| B6 | `core` | Scheduling, grants, effect evidence, storage and recovery | Publisher-specific branching and SDK callbacks into a nested run |
| B7 | `sdk/space` | Normalize goals, inspect installed state, evaluate policies, prepare segments, coordinate publication, receipts and handoff | Another command executor or an independent source of scientific applicability |
| B8 | `sdk/analytical` | Typed task options and composition through injected capabilities | Imports of DataSpace or its session, replacement catalog discovery during a managed run |

Put new SQLite work behind the existing storage owners in `core/storage/space/store.py` and `core/storage/universe/database.py`. Keep worker scheduling in the Core scheduler. Add pure policy and model modules beside their current owners. Maintain the architecture graph checks for local imports, strings used by method loaders and the separation between regional products and table methods. Keep the base package usable on Python 3.10 with the existing dependency policy. Make any optional converter a declared provider requirement.

### 1.3 Definition of success

For every requested unit the caller can see the chosen source occurrence, method, checked coverage, exact accepted output or reason for its absence and the remaining effects. A warm run can prove why it used an existing member. A restart can reproduce the choice or identify exactly which evidence is unavailable. Repeating a download never silently republishes data. An unsupported method produces a bounded explanation and preserves other independently satisfied goals.

## 2. Types and invariants

### 2.1 Store a position, a value shape and a promise separately

Use the existing member role strings for the four file roots. Add a logical vocabulary in `shared/data/space/positions.py`. Leave `DATA_ROLES` in `layout.py` restricted to file roles. A universe snapshot must pass its own verifier. External assets have locators or supplied content. A consumer is a destination, never a new stored level.

| ID | Position | Minimum evidence at admission | Example of the corresponding runtime value |
|---|---|---|---|
| E | `external` | Requested provider or supplied input, allowed access and observation context | Candidate or supplied material |
| O | `originals` | Identified publisher asset and exact content. A retained instance also needs occurrence and member proof | Identified material or pinned member |
| T | `readables` | Conversion method, physical scope, loss profile and companions | Technical table plus physical evidence |
| R | `records` | Source, coordinates, interpretation, schema, accepted checks and coverage | SourceDataset, paired encoded tables or qualified record reference |
| U | `universe` | Model, matching rules, contributor chain and verified snapshot | Integration or derivation reference and qualified slice |
| W | `wiki` | Purpose, preparation basis, representation and member or edition evidence | Product, rendered member or sealed edition |

`_registry` supplies named, dated evidence. `.stratbox` holds managed control state. Neither enters the six-position enum. A calculated value, check result, receipt or transfer descriptor can have no storage position. Give it a typed value kind and explicit uses. A temporary decoded table may be a command value without any independent T promise. A CSV suffix proves none of O, T, R or W.

### 2.2 Contract shape

Put declarations in `actions/model/transitions.py`. The following type sketch shows the ownership of fields. Implement closed enums and typed references in place of illustrative strings. Use frozen, slotted dataclasses, immutable tuples, strict construction and canonical order for sets.

```python
@dataclass(frozen=True, slots=True)
class Need:
    port: str
    kind: str
    position: Position | None
    target_relation: str
    use: str
    cardinality: Bounds
    evidence: tuple[RuleRef, ...] = ()

@dataclass(frozen=True, slots=True)
class Produces:
    port: str
    kind: str
    position: Position | None
    member: str | None
    uses: tuple[str, ...]
    checks: tuple[RuleRef, ...]

@dataclass(frozen=True, slots=True)
class Transition:
    id: str
    needs: tuple[Need, ...]
    produces: tuple[Produces, ...]
    together: tuple[tuple[str, ...], ...]
    guards: tuple[RuleRef, ...]
    obligations: tuple[Obligation, ...]
    body_case: str

@dataclass(frozen=True, slots=True)
class OperationDefinition(ActionDefinition):
    kind = "operation"
    body: GraphBody = field(default_factory=lambda: GraphBody(()))
    function: Function = field(kw_only=True)
    transitions: tuple[Transition, ...] = field(kw_only=True)

    def __post_init__(self):
        ActionDefinition.__post_init__(self)
        validate_declarations(self)
```

Keep the closed functional and data enums separate. Normalize nested collections before validation and reject mutable rule payloads. Validate IDs locally at definition construction and validate the cross-definition joins during catalog assembly. Keep a single authoritative declaration per group. Where a declared co-production group maps exactly onto existing coherent acceptance, compile it to the existing acceptance rule and reject conflicting manual declarations.

1. A transition is one complete alternative. All needs in the alternative are conjunctive. Alternatives are disjunctive. Write separate cases for an O input and a T input with a mandatory companion. Normalize any authoring shorthand to independent cases before indexing. A missing input can be supplied by a declared producer. It cannot be dropped by flattening alternatives.
2. Reference existing port names and contracts. `kind` refines the semantic meaning of an accepted type. It cannot coerce an arbitrary value into the required type. For example, `bytes` plus a recognized schema still need a reader before `SourceDataset` is available. Model a whole typed package on one port when the graph already carries a complete package.
3. `target_relation` names the same target, a qualified related target, a named explicit operand, a model or a product. Check each operand. `use` names the consumer's requirement, such as physical replay, exact download, regional comparison or model projection. Bounds have a finite configured upper limit. Distinguish an optional input from a required collection allowed to contain zero elements by a signed-off rule.
4. `RuleRef` selects a bounded built-in predicate and typed operands, or the identity of a registered qualification performed by a command. Evaluate target and policy predicates at planning. Evaluate evidence predicates on verified inputs. Keep unknown pending until a specific planned check can discharge it. Never serialize a callable into a plan.
5. `together` describes co-acceptance. Store consumer projections separately. `Obligation` binds a named output or group to a trigger, stage, disposition, expected proof and dependency. Triggers include always, managed writer, requested representation, delivery and publication. Distinguish return, required retention, optional retention, visibility change and external effect. Bind a managed writer's extra parent through its profile even if the pure extraction needs no stored parent.
6. `body_case` must match a statically admissible graph or recipe case. Require a finite set even for dispatch. Define the function as one of discovery, acquisition, conversion, extraction, integration, calculation, projection, validation, persistence, publication, delivery or coordination. Secondary functions are derived facets. A check or a coordinator may have an empty set of data edges and still expose a transition with a typed outcome.

### 2.3 Example of the resulting join

| ID | Declaration | Required binding | Expected promise |
|---|---|---|---|
| JV1 | Population extraction, direct | `material` supplied and `issue` bound to the same recognized release | `regions` and `municipalities` jointly produced, `metadata` plus `assessment` required. Return checked values. |
| JV2 | Population extraction, managed | Identified O with the same issue and exact retained parent or a preceding obligation to commit that parent | Publish both R members as one group. Expose one or both according to the request. |
| JV3 | Population consumption | Certified pair manifest and verified `regions` | Permit only the regional reader. A sibling's existence proof does not give its rows to this consumer. |
| JV4 | Form conversion | Readable DBF material, explicit policy and a destination admitted by the commit commands | Both reference ports, assessment, summary and effect receipts. A managed conversion additionally seals the pair for each member. |
| JV5 | Ratio via R | Office R, regional population R and dated correspondence evidence, all qualified | Matched numerator and denominator values, exceptions and coordinate proof |
| JV6 | Ratio via U | Pinned model slice with the two measures, matching correspondence and sufficient contributor detail | The same operand contract as JV5. The arithmetic operation sees the same two typed datasets. |

At compilation, combine the base graph contract with the selected context. JV1 and JV2 can share the same graph. Their different writer obligations must be resolved from the managed request, never from a guessed filesystem path. For JV4 use a managed staging destination for both commit calls and check both receipts before publishing the group.

JV5 and JV6 belong to the operand preparation operation. They do not add a third input to the arithmetic command. Give each case an explicit entrance and a shared named pair of outputs. Cross-check that an unused optional port cannot smuggle a second source into the selected case.

### 2.4 Compile the complete matrix as a projection

| ID | Pairs | Rule applied by the compiler and resolver |
|---|---|---|
| M1 | EO ET ER OO OT OR TT TR RR RU RW UU UW WW | Potential direct transitions. Require a real admitted variant for each concrete advertisement. OO needs exact member provenance, TT needs a preservation method, WW needs a genuine representation rule. |
| M2 | EU EW OU OW TU TW | Expose a composed possibility only with a complete plan. Integration requires accepted R here. A descriptive digest may use O directly for attributed content. A quantitative product must establish its underlying observations. |
| M3 | EE | Check or discover a source. No data member required. |
| M4 | OE TE RE UE WE | Index as outward delivery for searches. Use the actual destination kind internally. UE requires a qualified snapshot query. |
| M5 | TO RO RT UO UT UR WO WT WR WU | Prohibit inference of earlier authority. Permit lineage lookup of an existing parent, independently evidenced import or a genuinely new derived product. |

Generate a test over the Cartesian square. Require disjoint sets of 14, 6, 1, 5 and 10 elements. The matrix narrows search. Authorization comes from the complete qualified alternative. A relation with multiple inputs appears once under every relevant index key with the same variant identity.

### 2.5 Identities and interchange

| ID | Canonical basis | Where equality matters |
|---|---|---|
| K1 | Catalog snapshot including definitions, bound transitions and profile references | Preparation, discovery, submission, overlays and plan freshness |
| K2 | Placement route digest, naming policy and installed space identity | Placement and migration. A method-only change leaves the layout digest untouched. |
| K3 | Target, asset, issue, edition, publisher time, receipt occurrence, observation context and content identity | Source selection, point-in-time answers and provenance |
| K4 | Relevant content, semantic scope, method dependencies, effective parameters, policy, selected schema, model or relevant mapping subset | Reuse of computation. Add occurrence details whenever they can alter the result. |
| K5 | Ordered expected units, bound outputs, admission and exact committed member keys and hashes | A release, snapshot or result manifest |
| K6 | Frozen selection, package rules, channel, destination precondition, acknowledgement level and deliberate attempt identity | A transfer or publication effect |

Use the existing canonical machinery for semantic objects and a defined, typed, length-delimited representation for digests. Normalize times with offset, preserve date-only quantities, decimal scale when meaningful, ordered sequences and the difference between absent, empty and zero. Qualify digest inputs with their object kind. Exclude machine paths, credentials, incidental timings and transient handles. Unknown method dependency coverage disables the affected persistent reuse. An explicitly empty `MethodRef.work_dependencies` has different meaning from `None`.

Introduce compact shared `MemberPin` and `UniversePin` values for executable boundaries. Include owner space, immutable key, basis, content hash, kind and scope. Convert public `FileRef` and the current storage snapshot at validated boundaries. Register portable dataclasses with semantic type IDs and `standard_type_registry()`. Exercise canonical round trips, malformed tags and unknown types. Only semantic fields participating in comparison enter the existing dataclass canonicalization. Keep integrity fields comparable. Never make a lease, open stream, live provider, host callback or temporary path portable.

## 3. Catalog compilation

### 3.1 Build once per immutable snapshot

1. Extend `actions/operations/_builders.py` and explicit constructors to supply `function` and `transitions`. Extend `actions/model/domains.py` with typed profile bindings on the correct owner, including publication-only targets. A binding lists target family, applicable issues and formats, alternative ID, method selector, scope and calendar rules, reader, writer, allowed uses, qualification references and retention constraints. Physical layout remains in `AssetBinding` and `Route`.
2. In `actions/catalog/assembly.py` keep catalog and domain validation, `compile_routes`, qualification rule assembly and `derive_contracts`. Then call a pure `compile_transitions(actions, domains, routes, rules, contracts)` in a new `actions/catalog/transitions.py`. Include its canonical digest and the neutral calculation registry in `CatalogSnapshot.identity`. Freeze all indices. Run the same construction for a reduced catalog and each overlay. Rebuild indexes for the actual available definitions.
3. Build lookup maps by operation and case, function, target and applicable binding, input position and use, output position and kind, check, effect class and supported reader or writer. Intersect sets of **variant IDs** before grouping by operation. Treat combinations of target, port and method as bound joins. Never compute the cross-product of two lists of positions for an operation.
4. Replace the six literal pairs in `actions/route/transitions.py` with a projection of qualified entries. Remove consumers that infer correctness from the old strings `readable`, `extracts`, `integrated` and `products`. Keep `action_stage`, `data_stages`, `PortContract.role`, the processing stage model and source requirement roles independently meaningful. Keep `routes.digest` tied to placement. `SpaceSession._install_routes` must not demand physical migration after a change to an analytical method alone.
5. Give each binding a status. `defined` is structurally valid. `applicable` has a compatible target and rule context. `reachable` has an admissible plan under the observed inventory and policy. `satisfied` has all proofs for the requested use. Return unresolved prerequisites where more evidence is needed. A list of possible providers is an upper bound until preparation.

### 3.2 Fail fast where a contradiction can be proved

| ID | Validation point | Reject or narrow |
|---|---|---|
| V01 | Construction | Duplicate alternative or port, invalid kind, incompatible role, empty required group, illegal bounds, unknown rule, untyped output or reverse authority |
| V02 | Catalog join | Missing target, invalid time window, two conflicting bindings with no explicit choice, missing layout for a required file or an unknown reader |
| V03 | Graph closure | Output has no reachable producer, check, witness or mandatory effect. An operation cannot certify a U snapshot using an aligned dataset. |
| V04 | Conditional recipes | An advertised case is outside `possible_calls` or its parameter bounds. Preserve deferred constraints when only specialization can decide. |
| V05 | Capability query | One case accepts O and produces T, another accepts R and produces W. Querying for O and W must return neither case. |
| V06 | Selected graph | A recipe changed a port type, removed the paired output, selected a forbidden child or discarded a required guard. Fail before submission. |
| V07 | Submission | Mutated input, stale snapshot, changed evidence, wrong case or conflicting effect scope. Verify semantic binding even on a newly resealed plan. |
| V08 | Managed registration | Target requires a stored parent but has neither a readable pin nor a way to acquire and admit it. Mark this request blocked. Preserve the direct value case. |

Keep missing optional providers as capability conditions. Treat an unresolved declared method or malformed profile as an assembly error. Put specific stable errors in the existing error definitions and author their owners, field schemas and redaction rules. Carry machine-readable reason, affected coordinate, failed rule, recoverability and the next possible action. Never require a client to parse a human error message.

### 3.3 Close two existing gaps before extending the manifest

`scenario.analysis.prepare` currently constructs alternative ports from the operation manifest while its possible call set is narrower. Extract one finite set of admissible analysis operations. Generate input/output unions and possible calls from that set, reject requests outside it in `actions/scenarios/analysis/_recipe.py`, then specialize to the selected operation. Adding a transfer or integration definition must never expand an analysis recipe accidentally.

The preparation path currently preserves specific authored fields when resolving recipes. Extend `actions/preparation/recipes.py` with operation-only replacement of function, alternatives and constraints. Validate the selected body after substitution. Exercise a recipe that omits an evidence port and a second one whose chosen variant is genuine even though a sibling needs an unavailable provider. The first fails before work. The second runs with only the required grants.

## 4. Operation migration

### 4.1 Rules for the move

The starting catalog contains 90 commands, 44 operations, seven scenarios and two cascades. The table maps the 44 operations to the proposed code owners. Each source module is relative to `actions/operations/` and ends in `.py`. Use the existing operation ID as the canonical public name when its promise remains the same. A file move requires no duplicate catalog entry. The function column gives the main responsibility. The last column specifies what the implementation can contribute to a route.

Resolve `actions/operations/_manifest.py` explicitly after the move. Keep one standard definition per leaf, common builders at the package boundary and recipe helpers beside their owners. Module ownership never implies a data write. The register below concerns existing definitions. Additional definitions follow it.

| ID | Canonical operation | Existing module → destination module | Function | Required change or boundary |
|---|---|---|---|---|
| OP01 | `operation.source.check` | `source/check` → `external/source/check` | discovery | Emit listing scope and freshness. A successful check alone closes EE. |
| OP02 | `operation.material.acquire` | `material/acquire` → `originals/material/acquire` | acquisition | Dispatch through a declared channel. Pass on the identified value to EO, ET or ER. |
| OP03 | `operation.material.acquire_http` | `material/acquire_http` → `originals/material/acquire_http` | acquisition | Bind request, provider scope, freshness window and response occurrence. Retain O only through a writer. |
| OP04 | `operation.material.acquire_file` | `material/acquire_file` → `originals/material/acquire_file` | acquisition | Bind the supplied content and declared publisher claim. Validate independently of the filename. |
| OP05 | `operation.material.receive` | `material/receive` → `originals/material/receive` | acquisition | Require the existing destination receipt and attribution. Expose a retained entrance only when both verify. |
| OP06 | `operation.series.acquire` | `series/acquire` → `originals/series/acquire` | acquisition | Return ordered results by asset and issue. Project failed and optional units separately. |
| OP07 | `operation.dbf.export_csv` | `dbf/export_csv` → `readables/dbf/export_csv` | conversion | Bind CSV and physical companion per DBF. Distinguish two successful command effects from atomic managed publication. |
| OP08 | `operation.series.extract_workbook` | `series/extract_workbook` → `records/extraction/workbook` | extraction | Keep the three admissible material, physical and table entrances separate. Validate workbook layout. |
| OP09 | `operation.series.extract_document` | `series/extract_document` → `records/extraction/document` | extraction | Distinguish raw, converted and verified entrances. Bind provider and semantic anchors independently. |
| OP10 | `operation.series.extract_structured.json` | `series/extract_structured/json` → `records/extraction/structured/json` | extraction | Validate the content date and reviewed object shape. Preserve source evidence. |
| OP11 | `operation.series.extract_structured.csv` | `series/extract_structured/csv` → `records/extraction/structured/csv` | extraction | Bind delimiter, encoding, schema and use. Route DBF-derived CSV through its own physical adapter. |
| OP12 | `operation.series.extract_structured.dbf` | `series/extract_structured/dbf` → `records/extraction/structured/dbf` | extraction | Bind raw DBF or qualified reconstruction, deletion policy and field ordinals. |
| OP13 | `operation.series.extract_any` | `series/extract_any` → `records/extraction/select` | extraction | Use one finite dispatch table for every allowed representation. Retain through the managed obligation. |
| OP14 | `operation.series.extract_archive` | `series/extract_archive` → `records/extraction/archive` | extraction | Bind expected members, per-member qualification and assembly coverage. Exact member retention is separate. |
| OP15 | `operation.series.extract_structured` | `series/extract_structured/definition` → `records/extraction/structured/select` | extraction | Derive JSON, CSV and DBF alternatives from the same cases as explicit calls. Check the actual assessment ports. |
| OP16 | `operation.rosstat.population.extract` | `rosstat/population` → `records/extraction/population` | extraction | Preserve inspect, identify and encode. Seal the pair and its metadata. Require the exact O parent for managed R. |
| OP17 | `operation.observations.merge` | `observations/merge` → `records/assembly/merge` | extraction | Require compatible source coordinates and explicit duplicate rules. Preserve contributing parts. |
| OP18 | `operation.observations.validate` | `observations/validate` → `records/validation/observations` | validation | Return the checked dataset. Expose an assessment only if explicitly exported by the graph. |
| OP19 | `operation.observations.align` | `observations/align` → `universe/alignment/observations` | integration | Qualify one dataset against pinned mappings. Return alignment evidence before reconciliation. |
| OP20 | `operation.observations.history` | `observations/history` → `records/selection/history` | extraction | Pin choices, excluded revisions, query and clock. Admit a derived RR history only under a declared selection. |
| OP21 | `operation.calculate.change` | `calculate/change` → `calculations/change` | calculation | Require comparable period role, perimeter and quantity. Preserve the baseline. |
| OP22 | `operation.calculate.ratio` | `calculate/ratio` → `calculations/ratio` | calculation | Check both named operands and consume the bound ratio signature. Retain exceptions upstream. |
| OP23 | `operation.calculate.formula` | `calculate/formula` → `calculations/formula` | calculation | Pin actual formula, arity, dependencies, units and method selection. |
| OP24 | `operation.calculate.index` | `calculate/index` → `calculations/index` | calculation | Bind comparison and reference base. Distinguish rebasing from an already published index. |
| OP25 | `operation.calculate.flow` | `calculate/flow` → `calculations/flow` | calculation | Require adjacent cumulative periods on the same release basis. Handle annual reset explicitly. |
| OP26 | `operation.timeseries.adjust` | `timeseries/adjust` → `calculations/timeseries/adjust` | calculation | Keep estimator, fitted scope, diagnostic gates and revision vintage together. |
| OP27 | `operation.calculation.apply_table` | `calculation/apply_table` → `calculations/timeseries/adjust_table` | calculation | Bound partition fan-out. Report adjustment outcomes for each series. |
| OP28 | `operation.timeseries.aggregate` | `timeseries/aggregate` → `calculations/timeseries/aggregate` | calculation | Use the period conversion rule for the measure. Preserve coverage and rejected intervals. |
| OP29 | `operation.constraints.restore` | `constraints/restore` → `calculations/constraints/restore` | calculation | Require bounded inference and certification. Preserve inferred status and original constraints. |
| OP30 | `operation.product.prepare` | `product/prepare` → `wiki/product/prepare` | projection | Allow qualified source values or a projected U slice. Share prepared content across formats. |
| OP31 | `operation.product.retain` | `product/retain` → `wiki/product/retain` | persistence | Bind the exact entrance, renderer and resulting artifact. Split any optional destination effect from W acceptance. |
| OP32 | `operation.product.member` | `product/member` → `wiki/product/member` | projection | Associate a verified artifact with one requested member key and profile. |
| OP33 | `operation.product.representation_coverage` | `product/representation_coverage` → `wiki/product/coverage` | validation | Evaluate all ordered formats. Retain the distinction between any one and every selected representation. |
| OP34 | `operation.product.build` | `product/build` → `wiki/product/build` | projection | Bind exact admitted members and the edition manifest. Seal before publication. |
| OP35 | `operation.release.publish` | `release/publish` → `wiki/release/publish` | publication | Check prior release and destination authority. Record an independent visibility effect. |
| OP36 | `operation.regional_mart.admit_inputs` | `regional_mart/admit_inputs` → `wiki/regional_mart/admit_inputs` | validation | Replace free path selection in managed use with admitted pins and exact profile constraints. |
| OP37 | `operation.regional_mart.assemble` | `regional_mart/assemble` → `wiki/regional_mart/assemble` | projection | Preserve geography, period, matrix, exceptions and expected coordinates. |
| OP38 | `operation.regional_mart.retain_bundle` | `regional_mart/retain_bundle` → `wiki/regional_mart/retain_bundle` | persistence | Bind the three pilot books and index to their shared build. Preserve the profile boundary. |
| OP39 | `operation.dataset.retain` | `dataset/retain` → `processing/dataset/retain` | persistence | Attach type and serialization policy. Inherit authority only from qualified inputs. |
| OP40 | `operation.dataset.ingest` | `dataset/ingest` → `processing/dataset/ingest` | persistence | Check the selected writer and its receipt. A generic store does not reconcile facts. |
| OP41 | `operation.archive.retain` | `archive/retain` → `delivery/archive/retain` | persistence | Require an explicit durable package goal and manifest. Exclude from ordinary downloads. |
| OP42 | `operation.artifact.materialize` | `artifact/materialize` → `delivery/artifact/materialize` | delivery | Require an actual retained artifact and an authorized destination precondition. Do not cast an arbitrary FileRef. |
| OP43 | `operation.delivery.deliver` | `delivery/deliver` → `delivery/deliver` | delivery | Keep supported product destination semantics and per-member effects. Bind channel acknowledgement separately. |
| OP44 | `operation.processing.apply` | `processing/apply` → `processing/apply` | coordination | Restrict dispatch to certified command decisions. Delegate role claims to the producing operations. |

### 4.2 Additional standard definitions

Give each new operation a bounded body, public value contracts, actual command producers and a negative fixture before advertising it. New IDs below are design decisions. Register at the end of the owning implementation package, with no placeholder successes.

| ID | Operation and owner area | Body and completion |
|---|---|---|
| N01 | `operation.readables.restore_dbf` in `readables/dbf` | Verify paired pins and purpose, decode technical rows, reconstruct qualified physical evidence. Return a checked entrance for OP12. |
| N02 | `operation.records.open` in `records/interpretation` | Select a registered reader, verify the member and group, decode to the requested bounded observation scope. Return typed values and read evidence or a bounded prepared batch. |
| N03 | `operation.universe.integrate` in `universe/integration` | Bind accepted R, model and dictionaries, prepare contributions, reconcile, commit through the U provider and confirm the exact snapshot. |
| N04 | `operation.universe.slice` in `universe/selection` | Verify the pin and query. Project facts, lineage, exceptions and model scope. Return a typed slice or a bounded export description. |
| N05 | `operation.universe.derive` in `universe/derivation` | Bind a checked calculated dataset to exact parent facts and proof. Commit a new derived revision. |
| N06 | `operation.comparison.prepare` in `calculations/comparison` | Select one complete R or U case and prepare two compatible operands with exceptions. Bind a reviewed comparison method. |
| N07 | `operation.delivery.files` in `delivery/files` | Admit a frozen selection, verify member readiness and return an exact transfer descriptor. Complete the offer through the selected host scope. |
| N08 | `operation.delivery.zip` in `delivery/zip` | Use the same selection, add packaging policy, build and verify one temporary payload in the host scope. Return a portable descriptor. |

Add command definitions for the elementary checks, readers, provider effects and transfer preparation these bodies actually require. Reuse an existing command when its port contracts, effects, acceptance and lifetime match. Keep the two transfer actions independently discoverable even if most of their body is shared. A pure direct call can return a prepared descriptor only where the declared result is preparation. A request to download remains open until the host obligation succeeds.

### 4.3 Local definitions and reference repair

Move `material/retain_local.py` under `originals/material` and `archive/retain_members.py` under `originals/archive` as opt-in overlay modules. Preserve the explicit admission of `operation.analytical.retain_file`, `operation.analytical.receive_file` and `operation.analytical.retain_archive_members`. Their current subset-oriented admission cannot imply a complete OO release. A full-release case must predeclare expected members, bind the parent archive, check safe names and duplicate paths, verify all selected immutable bytes and publish one complete group.

Update static imports, string `MethodRef` values, recipe loaders and error owners in the same move. Check the analytical execution context, form exports, banking forms, original reporting forms, Frank directory and history acquisition. Include the SORS test fixtures, catalog closure tests and recipe preservation tests. Remove obsolete package paths. Historical material stays untouched. Maintain a complete census test for standard and local definitions separately.

## 5. Managed requests

### 5.1 One normalized request, three ways to initiate work

Keep `StrategyBox` as the direct typed action API. Support `space.run(operation_id, ...)` for a registered managed variant with a fixed final operation. Add `space.build(...)` to select by goal. Bind both managed forms to `space.prepare`, `space.preflight`, `space.run` and `space.submit` through the same normalization. The following proposed API illustrates client intent. Explicit task names identify compositions while targets identify data.

```python
plan = space.prepare(
    "build", target="cbr.reporting_forms.f101",
    output="records", issue="2026-04-01",
    retain=("readables",), coverage="complete",
)
review = space.preflight(plan, discover=False)
result = space.run(plan)
records = result.primary()
technical = result.members(position="readables")

with space.offer(result, operation="operation.delivery.files") as files:
    host.offer_files(files)
with space.offer(result, operation="operation.delivery.zip") as archive:
    host.offer_file(archive)

pair = space.run(
    "operation.rosstat.population.extract",
    target="rosstat.population_municipalities", issue="2024",
    select=("regions",),
)
history = space.build(
    target="rosstat.population", selection="preferred_family",
    output="records", years=range(2012, 2026),
    select=("municipalities",), coverage="complete",
)
```

`rosstat.population` here is a proposed family selector over two actual series. Keep a request for one series strict. A request by operation fixes the operation and optionally the case. It allows legal prerequisites. Use `execution="allow_reuse"` by default and `execution="required"` for a caller requiring actual execution. Keep this independent of the source freshness option `reuse`. An execution-required request must reach that operation unless a pending uncertain effect requires reconciliation. Never switch to a different producer on a fixed-method request.

### 5.2 Request records

| ID | Proposed type and owner | Fields to freeze and validate |
|---|---|---|
| Q1 | `GoalSpec` in `shared/data/space/goals.py` | Goal ID, target kind and ID, optional operation and case, requested position or value kind, member or representation, requested use, retention and effects |
| Q2 | `ScopeSpec` | Issue set or range, selected assets, measured dates, geography, subject namespace, variables, period basis, expected coordinate contract, exact edition or family, receipt and publication cutoffs |
| Q3 | `RunPolicy` | Mode, provider allowlist, validation demand, execution policy, coverage, fallback, ambiguity behavior, retention bounds, restore ability and resource ceilings |
| Q4 | `SpacePlan` in `sdk/space/contracts.py` | Session binding, task, normalized options, ordered goals, children, catalog and placement identities, policy identity, request digest |
| Q5 | `ResolutionPlan` in `sdk/space/planning` | Inventory witness, candidate decisions, selected units, pending checks, operation segments, dependencies, publication groups, existing uses, effect preconditions and estimated work |
| Q6 | `GoalOutcome` | Expected, observed, verified, admitted and rejected units, output relations, execution state, coverage state, publication and transfer states |

Reject contradictory explicit requirements before inventory access. Examples include an exact historical occurrence plus forced replacement, a writer requiring O plus a prohibition on O retention, and a request for an edition with an ad hoc subset. Expand ranges once with limits. Reject unbounded iterators. Copy mutable inputs recursively. Normalize single references, sequences and mapping values under an explicit contract before hashing. The current `tuple(options["refs"])` path can accidentally freeze mapping keys. Reject ambiguous mappings, duplicate logical slots and mixed spaces. Keep ordered batch children with their original ordinals even when their computation is shared.

Retain the current `_PATHS` restriction on managed calls. Introduce explicit intake and destination types at their boundaries. Paths accepted by a local import action stay in its authorized session, represented by content and claim in canonical identity. A portable plan cannot depend on an unpinned local filename. Preview can describe an unverified intake, with a pending content probe before any commitment.

### 5.3 Policy precedence

| ID | Mode or option | Required behavior |
|---|---|---|
| Q7 | `offline` | Consult verified local inventory, supplied evidence and explicitly allowed local inputs. Never contact an external publisher. Permit derived work and separately authorized restoration. |
| Q8 | `rebuild` | Recompute affected outputs from retained inputs under the chosen method. No remote calls. Retain the original occurrence and report any unavailable prerequisites. |
| Q9 | `update` and `reuse=missing` | Reuse qualified results. Seek only missing eligible inputs. Keep the current default source policy limited to CBR. |
| Q10 | `reuse=validate` | Within permitted online scope place a freshness obligation before reuse. An inconclusive response leaves freshness unresolved unless a declared fallback permits a labelled prior result. |
| Q11 | `refresh` | Obtain a fresh observation where allowed, including for previously present assets. Identical content may reuse pure computation if receipt time has no semantic effect. |
| Q12 | Exact replay, delivery-only, local-only or historical-only | Constrain candidates first. A requested new fetch cannot satisfy an unavailable historic observation. A transfer-only request performs zero source calls. |

Resolve source authority, coverage and safety before performance. Expose the effective policy in preflight, including a network request blocked by mode or source scope. A user who explicitly requires a fresh observation must receive a blocked result when observation is forbidden. An index failure is a failed observation, never evidence of an empty publication set.

### 5.4 Consolidate managed tasks

`planning/requirements.py` currently enumerates five operation IDs and `scenario.series.refresh`. `execution/dispatch.py` has separate paths for these actions, ordered batches, Universe and analytical tasks. Replace membership checks and domain branches with a frozen `ManagedBinding` from the catalog plus a narrow SDK task adapter for compound requests. Derive normalization, preview, input resolution, required outputs and reuse from that same adapter. Preserve intentionally different direct and managed promises.

1. Bind `operation.series.acquire`, `operation.material.acquire`, `operation.material.receive`, `operation.dbf.export_csv` and `operation.series.extract_any` to their actual entrance obligations. Bind `scenario.series.refresh` to a goal composition and its final eligible output. Add the paired extraction and the new managed operations through the same checks. Host-scoped transfer operations enter through `space.offer` where the lease can outlive a command. Reject a bare `space.run` transfer with no bound host or destination.
2. Keep `sources_batch` as ordered work with child receipts and resumable ordinals. Keep the Core cascade entrance separate. Lower `universe.integrate` to N03. Remove the special synchronous branch and `submit` exclusion once progress, cancellation and commit reconciliation pass.
3. Replace independent task lists, `_PRODUCTS`, implicit `_SOURCE_TASKS` choices, special reuse lists and signature inspection with one finite `TaskSpec` projection in `sdk/analytical/catalog.py`. It names a lazy adapter, typed parameters and defaults, managed input recipe, output goals, valid modes, coverage, declared optional dependencies, product ID when applicable, reusable basis fields and client projection. It does not register additional executable actions.
4. Adapt `sdk/analytical/workspace.py` to receive a task context with the selected snapshot, provider policy, input view, capture and publication interfaces. Extend the existing narrow capture protocol in `sdk/_contracts.py`. Managed runs pass `provider_discovery=False` and the exact snapshot through `LocalProfile`. Standalone calls use an explicit local context. Verify no removed provider reappears inside a task.

| ID | Existing task | Managed projection and test |
|---|---|---|
| T1 | `cbr_originals` | Pin exact O inventory, per-asset outcomes and expected scope. A folder ZIP remains a transfer. |
| T2 | `frank_rg` | Admit a local report directory. Distinguish ignored, ambiguous, duplicate and accepted reports. Keep O as the promised output. |
| T3 | `dbf_csv` | Validate encoding rules, form and issue selection. Produce one covered T unit per selected DBF. |
| T4 | `banking_forms` | Qualify the exact form and subject selection. Separate field R from `cbr.forms.workbook` and test a valid empty selection. |
| T5 | `industry_apk` | Normalize issues and date interval once. Bind eligible sources, period evidence and `cbr.industries.workbook`. |
| T6 | `escrow_history` | Track issue inventory, layout decisions, historical rows and `cbr.escrow.history`, including profile-specific reuse. |
| T7 | `kep2` | Require the selected main workbook. Bind `rosstat.kep2.monthly` and requested formats with explicit coverage. |
| T8 | `regional_mart` | Bind `regional_mart` profile, admitted archive or current inputs, required books and index where applicable. Distinguish selection from edition. |

The lazy task list has eight entries while the current machine task catalog describes three. Require all eight projections to derive from the same declarations, including explicit unsupported options for a host. Keep managed planning independent of regional implementation imports by supplying a narrow profile reviewer.

## 6. Route planning

### 6.1 Pure resolution over an observed inventory

Extend `sdk/space/planning/inventory.py` with an immutable `InventoryView`. Populate only the requested target families, relevant slots and their dependencies in bulk. Read member identities, accepted group manifests, proof summaries, exact occurrence and visibility, current or superseded status, method basis, restore availability, declared index scope and any failed listing. Put a cap on rows and bytes. Use typed page cursors and a per-request witness for every dependency. Keep expensive content checks as explicit obligations when preview has only structural evidence.

Separate observation from choice. `preflight(discover=False)` makes no source request. `discover=True` may read allowed listings under the existing index owner, subject to bounds. Neither admits a body, restores a path, updates a visible slot, prepares an archive nor commits a snapshot. A listing that only becomes available by downloading the material leaves a named pending step.

The solver in a new `sdk/space/planning/solver.py` consumes frozen inputs and returns decisions. Reuse the same function in `planning/review.py` and execution. Represent `pending`, `missing`, `conflict`, `unusable`, `unavailable_provider`, `policy_blocked`, `budget_exhausted` and `unsupported` distinctly. A provisional branch may require a known inspection that decides between declared outcomes. Give it a finite continuation and apply the same resolver to the resulting evidence.

### 6.2 Expand expected units before searching

1. Build `ExpectedUnit` keys from the question. Examples are form × reporting day × subject scope, population family × requested year × table, or profile × period × book. Include a representation only when independently ordered. Preserve the difference between all requested dates, eligible dates under a known calendar and all observed dates. Report excluded dates separately.
2. Resolve issue coverage, publication clock, knowledge clock, pinned edition, source precedence, eligible revisions and ambiguous ties. Filter by policy before inspecting the availability of cheaper downstream artifacts. Preserve ties until an explicit revision choice or a declared dominance rule resolves them.
3. Derive a production key and a use key for each expected unit. A population year with two members has one publication key. A regional-only reader needs one use. A DBF pair has one technical completeness obligation. Each analytical form selection has a distinct subject and coverage key.
4. Ask the catalog for candidates that discharge the use and any remaining proof or effect. A valid existing R may satisfy the requested rows while an explicit request for O remains outstanding. Solve both. A valid T optimized for presentation can be unusable for analytical replay.
5. Keep open coverage open when expected units cannot yet be enumerated. Once discovery closes the scope, recompute its denominator and bind the chosen inventory witness. Report extra, missing and rejected keys. A zero denominator requires an explicit empty-scope rule.

### 6.3 Select whole alternatives

```python
def solve(need, view, policy, path, budget):
    key = canonical_requirement(need, view.witness, policy)
    if key in path:
        return blocked("cycle", path.suffix(key))
    if memo.has_complete_answer(key):
        return memo.answer(key)
    budget.enter(key)
    candidates = []
    for choice in ordered_choices(need, view):
        budget.consider(choice)
        if rejected := hard_rejection(need, choice, policy):
            record_rejection(key, choice, rejected)
            continue
        parts = [solve(dep, view, policy, path.push(key), budget)
                 for dep in distinct_requirements(choice)]
        for binding in bounded_compatible_joins(parts, choice, budget):
            candidate = bind_with_proofs(need, choice, binding)
            if candidate.dischargeable:
                candidates.append(candidate)
    return finish_frontier(key, candidates, budget)
```

An accepted leaf has no dependencies and one empty join. A blocked child invalidates that combination. A provider probe can be a pending leaf with a bounded continuation. `path.push` is immutable. Keep the active stack distinct from globally completed work. Never memoize a path-specific failure, truncated frontier or unresolved tie as an unconditional negative. The key includes scope, occurrence constraints, use, method, loss tolerance, position, representation, obligations and effective permissions. An RR edge must consume a distinct part, reduce a finite set of missing claims or move to a specifically different admitted revision.

The join checks shared publication identity, common clock, methodology, correspondence, physical policy, shape and restrictions. Two individually feasible inputs can be incompatible. Preserve more than one choice when a locally expensive alternative may be shared or matched later. Retain one alternative over another only if it dominates for every still relevant use, constraint, evidence obligation and shareable dependency. Keep the reason for every substantive rejection.

### 6.4 Cost, completeness and limits

| ID | Priority in order | Implementation rule |
|---|---|---|
| L1 | Hard constraints | Apply authority, rights, clocks, admissibility, required coverage, requested method, output type, retention and effects. Discard invalid choices entirely. |
| L2 | Semantic choice | Apply explicit family precedence, revision selection, quality and acceptable loss. A stable sort cannot decide an unresolved scientific conflict. |
| L3 | Goal fulfilment | Require every mandatory unit. If partial is explicitly allowed, compare covered units within the declared priority groups and disclose absent units. |
| L4 | Work | Compare the union of actual work keys. Prefer fewer new external effects, source requests, transferred bytes, expensive decodes and writes in that order. Treat unknown estimates conservatively. |
| L5 | Reproducibility | Use the canonical tuple of case IDs, bound target IDs and keys only for semantically equivalent choices. Preserve input order for output rendering. |

Partition by independence, join connected requirements and subtract the cost of shared work only after checking reuse eligibility. A plan for two goals with an overlapping archive pays once for the physical read and twice for two requested deliveries. Avoid claiming a global optimum after pruning. Use an iterative work stack, indexed candidates and explicit budgets. For initial tests use depth 32, 4,096 distinct requirements per connected component, 32 retained alternatives per requirement and 50,000 candidate joins per component. These are proposed tuning points. Bound total components, units, trace bytes and elapsed planning time by the enclosing request as well. Split independent histories into stable chunks without splitting one required publication group. On truncation return the limiting counter and residual requirements. Automatic execution requires a feasible plan proven correct under the declared policy.

### 6.5 Revalidate and execute in portions

A `SpacePlan` freezes the question. Preflight returns the selected decisions, evidence witness, policy and any unresolved work. Allow a caller to require that exact witness. On execution under the session gate, recheck the catalog, session, relevant occurrences, proof state, dictionary pins and destination preconditions. For an ordinary goal resolve changes before starting. For pinned preview reject changed decisions. Never promote changed bytes to an accepted pin. A mutable destination changed after admission is a precondition failure.

After a required commit, bind its verified references as inputs to the next portion. When an inspection disproves a provisional assumption, discard only unstarted dependent work, record the reason, charge the planning budget and resolve against the new view. Preserve unrelated verified outcomes. A previous uncertain effect must be reconciled first. Do not retry by selecting a different writer. At the end compare the exact requested unit set with accepted uses and outstanding effects.

### 6.6 Concrete lowering for one form and two transfer requests

For form 101 on 1 April 2026 assume one requested DBF under a valid archive inventory, a stored T requirement, a final R requirement and two independent offers. In this example the caller permits network acquisition and requires no retained O. Bind the available paired T when admissible. If the inventory instead contains only an acceptable archive, reuse that O. Otherwise take the authorized external route.

| ID | Input state | Selected work | What can still block it |
|---|---|---|---|
| EX1 | Empty, permitted source and known issue | Acquire and inspect, select the DBF, OP07 to staged artifacts, commit T, N01, OP12 or selected OP13, commit R, bind results | Missing publisher member, incomplete companion or failed interpretation |
| EX2 | Only verified O | Same plan starting from the exact selected archive | Unsupported layout or incompatible source scope |
| EX3 | Verified T pair | N01, interpretation and R commit | Technical loss inconsistent with the required use |
| EX4 | Verified T and R with compatible evidence | Verify ordered goals and project the accepted uses | Invalidated method or changed required scope |
| EX5 | Qualified R but missing independently requested T | Keep R accepted. Resolve T from a qualified precursor. | R cannot supply the physical DBF promise. Report the missing T if no precursor exists. |
| EX6 | Prior complete result with an interrupted ZIP offer | Reopen pins and settle any uncertain destination effect. Prepare only the outstanding ZIP obligation when permitted. | Consumed bytes may have reached a recipient that supplied no confirmation. |

For EX1 the selection retains one technical pair and one R member. Bind the `material`, `policy` and `destination` inputs of OP07, require its two references and receipts and pass the retained technical pins to N01. Feed the verified physical result to the `physical` entrance of OP13 when that case is selected. Request its `dataset` output. The writer attaches R to its exact conversion and source proof. Preflight can show conditional checks before executing them. Under both offers select just the R goal. The second offer never reopens the DBF. If the caller explicitly requests raw acquisition as a third data goal, add its O obligation before discarding the acquired body.

### 6.7 Worked decision trace

For a hypothetical population family request over 2012–2025 assume six existing O in 2012–2017, four qualified R pairs in 2018–2021, two obsolete interpretations with retained O in 2022–2023, an estimate pair plus a newly preferred eligible bulletin O for 2024 and no local publication in 2025.

| ID | Group | Selected work | Result after a successful local-only run with partial coverage permitted |
|---|---|---|---|
| X1 | 2012–2017 | Six independent paired extractions | Six accepted issues, twelve members |
| X2 | 2018–2021 | Verify four releases and the selected tables | Four accepted issues without decoding the archives |
| X3 | 2022–2023 | Check changed method dependency and rebuild two pairs | Two new releases, four members. Keep prior pinned results. |
| X4 | 2024 | Select the preferred bulletin first and extract once | One new release, two members. The estimate remains addressable. |
| X5 | 2025 | Identify the eligible channel and missing local input | One absent year. Expose a permitted acquisition or import as next action. |

The result covers 13 of 14 requested years. Nine extractions create 18 new members. Four existing pairs remain reusable. The primary projection contains 13 municipality tables if that was the request. With strict coverage, the known missing prerequisite blocks a complete claim at preflight. With an admitted 2025 estimate the family can reach 14. These counts are a fixture, independent of any actual local holdings.

## 7. Preparation and execution

### 7.1 Lower selected work into the existing action graph

Use a fixed authored operation, scenario or bounded recipe for each supported contiguous calculation. A segment boundary is necessary at a required managed publication, a verification whose decision needs fresh storage state or a host-owned lifetime. A change of data position alone requires no boundary. Keep graph-internal values in memory or the existing managed artifact transport until the next real boundary.

| ID | Owner | Change |
|---|---|---|
| C1 | `sdk/client.py` and request normalization | Convert each segment to a typed `InvocationRequest`, normalize via the normal intent path and prepare on the chosen snapshot. Bind method choice as a declared, normalized parameter if different cases share the same entrance. |
| C2 | `actions/preparation/binding.py` | Check target and qualification per named input. One source assertion against the first source cannot validate a cross-source pair. Preserve explicit target specialization for each child. |
| C3 | `actions/preparation/compilation.py` | In `Compiler.compile` select the eligible case after parameter normalization and before recipe resolution. Validate the final body. Keep caller-requested outputs separate from execution closure. |
| C4 | `actions/plan` and preparation verification | Add case, binding digest, port claims and relevant obligations to `PreparedScope`. Include these in validation and sealing. Recompute the allowable variant at catalog binding verification. |
| C5 | `core/execution/acceptance/scopes.py` | Commit the accepted outputs and their evidence under the selected scope. Preserve the existing structural binding, value identity, data or diagnostic role and `AcceptedUseRef`. Add separate transition and position facts. |
| C6 | `sdk/space/session.py` | Execute through `ManagedRun` and consume outputs before closing the result. Attach the scope and actual command run identity to each use. |

Use `InputRef` for actual typed entrances and named `OutputRef` for declared upstream ports. Carry the original port contract, acceptance guard and identity through each crossing. Do not select subfields by inventing dotted output names. Introduce a verified projection command for a packed value. Use `MapCall` only over bounded homogeneous inputs, `CollectCall` for ordered groups and `DispatchCall` with an allowlist. Keep any `RepeatUntil` bounded independently from route search.

For a composition that needs a new topology, first register a checked scenario recipe. Where genuinely necessary, synthesize a finite `ScenarioDefinition` over catalog operations using `box.overlay` on the same base snapshot. Derive its ID from topology and case bindings, record both base and overlay identity, and prepare through the same box. Inputs remain invocation values. Forbid arbitrary caller graph fragments, hidden method imports and unregistered effects. If no approved topology can represent an otherwise plausible chain, report a missing composition binding.

### 7.2 Output closure and acceptance

1. Start with requested outputs plus those the managed consumer must actually access, including the writer's siblings, receipt ports and required evidence. Preserve the original caller projection for the final result.
2. Compute the least closure of joint groups, coherent outputs, fulfilment witnesses, controlled ports, checks, predicates, required effects, completions and guards. Reject a group whose required producer can disappear under the selected condition. Rerun the same checks after graph cuts.
3. The current `acceptance.coherent_outputs` is a flat scope. Place independent admission groups in separate child scopes. Two DBFs can succeed independently, while every DBF requires both its CSV and its sidecar. A single flat all-or-nothing group across an entire batch would change that promise.
4. Keep `PreparedScope.fulfillment_ports`, acceptance assessment and publication aligned with the closure. The compiler returns only the requested projection outside the scope. Deliberately request every port needed by the managed writer before trimming for the caller. A hidden accepted sibling alone cannot supply its bytes to a later writer.
5. Associate goal purposes on the use relation after execution. Two consumers can use the same accepted scope with different purposes. Keep command acceptance, persisted file verification and model admission as separate proofs.

### 7.3 One managed run owns execution

Add `record_prepared(box, plan, stage, consume)` beside `ManagedRun.record_action`. The following schematic order also applies when `consume` raises.

```python
run.check_cancelled()
stream_id = box.session.journal.checkpoint().stream_id
handle = box.submit(plan)
row = run.track(handle, stream_id, stage)
value = None
try:
    value = handle.result()
    row.set_execution(value.outcome)
    value.require()
    return consume(value)
finally:
    try:
        run.progress.settle(handle, value)
    finally:
        if value is not None:
            value.close()
```

Implement registration and progress tracking as one guarded operation. If registration itself fails after submission, detach or cancel and settle the submitted handle before propagating the failure. Track consumption and later publication failures separately from the Core result. Use `run.open_box` and the same catalog and provider policy. Submit a prepared plan without extra input arguments. Copy owned immutable values, commit managed output or exchange it for a provider-owned pin inside `consume`. A returned generator over a closed action result is invalid. No nested `space.run` is needed.

### 7.4 Reuse, scheduling and concurrency

| ID | Scope of sharing | Key and restriction |
|---|---|---|
| H1 | Provider session | Run and allowed provider scope, credential scope, transport policy and lifecycle. Reuse an eligible connection pool. Do not promise one physical connection across hosts or reconnects. |
| H2 | Publication listing | Provider, request semantics, relevant time window and policy. Keep keys, mutation and failure sharing in `sdk/space/acquisition/indexes.py`. |
| H3 | Body observation | Identical read claim, access scope and observation window under the existing reuse contract. Never merge writes or separate required observations. |
| H4 | Decoding | Content, decoder, selected members, encoding, deletion and loss policy, physical scope and dependency identity. Keep the decoded value immutable. |
| H5 | Interpretation and comparison | H4 plus actual source coordinates, method, selected definitions, reference basis, permitted use, status and coverage. |
| H6 | Persistence and delivery | Reuse an already verified product or reconcile an identical attempted effect under its owner. Distinct deliveries retain distinct attempt identities. |

Use one producer per eligible work key and a consumer set. Reserve shared resources once, attribute logical progress to each consumer, release memory after the last consumer detaches. If one cancels, remove that subscription. Cancel the physical producer only when all consumers have left and no settlement is due. Share a failed observation only within its declared freshness window. Do not persist a transient network failure as evidence of absent history.

Keep top-level writers serialized by `SpaceSession._gate`. Use the existing Core scheduling budgets for independent command work. Keep managed staging, SQLite mutations, ordered receipt assembly and final publication on the coordinator side. Do not acquire the session gate inside workers or assume `_CURRENT` travels between threads. Provide explicit immutable inputs and narrowly scoped providers. Serialize modifications to action tracking. Copy progress facts out before invoking optional consumers. Avoid lock inversion between session, index access, store mutex and provider locks by releasing one owner's critical section before entering another. Never wait for worker completion or external callbacks with a storage transaction open.

`core/processing/assessment.py` serves command reuse. Preserve its bounded decisions and command-only action references. A repeated processing stage can hide multiple distinct goal operations. Keep its route choice local to that subsystem. Pass explicit decision inputs for multi-input commands. Do not overload `ProcessingDecision.action_id` or lift a command-level use reference to a file membership claim.

### 7.5 New effects are end-to-end contracts

For model writes and externally acknowledged transfers add specific command effect kinds, provider access declarations, intent, evidence and reconciliation. The existing dataset writer expects its own snapshot and dataset identity. A generic return value cannot certify an unrelated model commit or external acknowledgement.

| ID | Owner | Required change |
|---|---|---|
| E1 | `actions/model/access.py` and command definitions | Closed provider operations, exact input and parameter claims, required capabilities, error and evidence declarations, resource limits |
| E2 | `core/runtime/access.py`, `grants.py`, `activation.py` | Bound provider views authorizing exactly the pin, query, destination and operation. Deny a broader or foreign scope. |
| E3 | `core/execution/coordinator/context.py` and admission | Bind the granted provider and selective resources. Invoke mutations through `context.effect` with intent, resource, effect ID and reconciliation handler. |
| E4 | `core/effects/evidence.py` | Explicitly compare typed evidence against intent, provider scope, operation, input basis and result identity. Reject missing or weaker proof. |
| E5 | `core/recovery/artifacts.py`, `dependencies.py` and `restore.py` | Reopen pins and reconcile by exact intent. Distinguish absent, confirmed, conflicting and unresolved effects. |
| E6 | Profile assembly and machine preflight | Show actual access needed. Declare whether effect state survives restart. Require durable ownership for a promise of restart-safe external delivery. |

The default managed box is transient. For durable effects bind a persistent effect owner and its recovery dependencies, or fail that specific guarantee before execution. Keep effect receipts compact and bounded. For large selections store the digest of a verified manifest plus bounded counters and evidence pages. A closed provider view must never be the lifetime owner of a returned host stream.

## 8. Publication and results

### 8.1 Commit one coherent unit

Create `sdk/space/results/publication.py` for validating and coordinating accepted groups. Keep bytes, membership, intent reservation and recovery inside the existing storage owner. A `PublicationDraft` holds placement binding, independently verified parent pins, expected members, staged files or owned bytes, sizes, digests, schema and interpretation proof, coverage and display metadata. Compute addresses through installed routes only. Never let a domain implementation invent a public directory.

1. Prepare all files in bounded temporary staging. Validate member set equality, sizes, schemas, headers, counts, checks and cross-member constraints. Confirm parent identity and source digest before expensive work when possible and again before publication. A direct Core receipt for a staged artifact is insufficient for a managed member.
2. Use one `SpaceStore.publish` for a same-role, same-prefix group. Derive stable basis from the exact selected inputs, profile and output semantics. Verify every returned member against the intended group. Reconcile a duplicate basis to the existing complete edition. Treat matching intent with different content as a conflict requiring diagnosis.
3. For several prefixes, first store independently verifiable prerequisites. Use an explicit binding manifest for the complete edition. Introduce a staged visibility flag or association to a release slot for groups whose individual publication would violate the promise. Update the slot in one authoritative transaction after verification. Never imply that unrelated file operations are one filesystem transaction.
4. Distinguish pending, confirmed and projected state. Readers use confirmed catalog membership and group decisions. Human-visible file projection can lag after a crash. Build or repair it idempotently at recovery, maintaining the prior accepted slot until the replacement qualifies. A raw directory walk cannot certify completeness.
5. On cancellation before reservation discard staging. After reservation ask the store to conclude or reconcile the intent. After commit preserve admitted data and record uncompleted projections, parent results or deliveries separately. Repeating the same work must not create two new logical editions.

Current `SpaceStore.publish` supports a single parent. Keep it for a genuine parent such as population O. Add ordered typed contribution edges for multiple parents with an immutable group manifest, pin verification, reverse dependency lookup and basis coverage. Do not select one source arbitrarily to fit a scalar parent field. If a reader uses several publications, record every contributing identity and matching decision.

### 8.2 Persist the relation before deduplicating files

`SpaceResult._file_refs` currently tries W, then T, R and O. `results/receipts.py` currently deduplicates by member key before assembling the result. Replace both choices with an ordered `OutputUse` relation. Persist one row per goal use and unit. Collect the unique file set afterwards.

| ID | Field set | Invariant |
|---|---|---|
| R1 | `goal_id`, child ordinal path, unit, request order | Preserve duplicates across different children or purposes. Verify valid ownership. |
| R2 | Operation ID, variant, scope, execution or reuse origin, output port, logical member | Prove that the selected contract could have produced or reused this value. |
| R3 | Position, value kind, purpose, consumer use | Purpose is one of primary, intermediate, supporting, evidence, diagnostic. A check can have a primary diagnostic result by kind. |
| R4 | Exact member key and hash, U pin, durable value identity, report proof or ephemeral disposition | Exactly one payload kind. Session-only values disclose expiry. No fake file for a fact, receipt or check. |
| R5 | Publication group, coverage, verification reference, parents and admission status | Only accepted uses qualify for data return. A failure remains visible with reasons and surviving diagnostics. |
| R6 | Effect intent or transfer attempt reference | Track pending or failed delivery separately from production. An attempt can refer to an existing accepted result. |

Example for a managed form call with two simultaneous goals and one DBF.

| ID | Goal | Actual producer and port | Member | Purpose |
|---|---|---|---|---|
| U1 | Convert | OP07 `csv_reference` | T17 | primary |
| U2 | Convert | OP07 `evidence_reference` | T18 | evidence, required |
| U3 | Interpret | OP07 `csv_reference` | T17 | intermediate |
| U4 | Interpret | OP07 `evidence_reference` | T18 | evidence, required |
| U5 | Interpret | OP13 `dataset` through the R writer | R43 | primary |
| U6 | Interpret | Bound assessment or check witness | Diagnostic proof | diagnostic |

There are six logical uses and three unique file keys. A caller selecting the second goal sees R43. A caller selecting the first sees T17. Its replay bundle adds T18. A combined file selection preserves goal order and collapses identical keys only in the final physical delivery list. Filtering on `position="readables"` is an explicit inspection request.

### 8.3 Durable manifest and reopen protocol

1. Normalize the task request, goal set and children. Bind space identity, placement digest, catalog identity, run and task IDs, selected variants, evidence references, relation rows, coverage, diagnostics, reusable basis, failures and outcome. Include the exact child snapshot and ordinal for batch receipts. Hash the canonical payload excluding self-references and independently mutable attempt records.
2. Store the digest as snapshot metadata before finalizing the run manifest. Bind all unique verified file pins under the existing space snapshot mechanism. For a U-only or value-only run use a typed result proof with a U pin or disposition and validate it through the corresponding owner. Avoid an empty file snapshot as sole proof. Attach the digest even outside `current_run`.
3. For large relations write immutable ordered pages with row and byte ceilings. The root binds count, ordered page digests, lengths and range. Verify the root and every page used before projection. Preserve the existing action-lineage split, including its out-of-line rows for larger traces. Bind all auxiliary report digests.
4. Persist the final manifest after exact confirmation. If the process stops between snapshot and manifest, recover the original intent and relation from a prepared run record. Verify and finalize or flag incomplete. Never reconstruct purposes from directory names. Separate immutable receipts from append-only related attempts so later deliveries preserve the original result identity.
5. On `reopen` verify identity, digest, snapshot, ordered keys, membership, statuses and group evidence. Verify the selected bytes before use. Detect omitted or reordered children, changed purposes, extra keys, swapped sidecars, forged diagnostics and changed output status. A historical receipt can still be inspected after a method change. Current eligibility for reuse requires a fresh comparison.
6. In `results/reuse.py` copy and rebind the full relation to the new goals after verifying the original receipt. Carry `reused_from` and the true execution origin. Derive `batch_result_keys` from verified child primary uses or remove the redundant field. Validate batch resume by ordinal and goal digest even when one member serves two children.

### 8.4 Public result projection

Offer `primary(goal=None)` for typed accepted results, `members(...)` for verified file membership, `coverage(...)` for the denominator and reasons, `evidence(...)` for the proof, and `attempts(...)` for related effects. Make `files()` use accepted primary file uses in request order. Keep explicit local materialization as an identified operation with its own policy. A direct offer always uses the read-only member view. Do not call generic result iteration to infer a download selection.

Represent execution, coverage, retained state, publication and transfer separately. A successful calculation with partial source coverage can be reported as executed, partial, retained where eligible, unpublished and undelivered. A failed transfer after complete production leaves the exact accepted result available for another requested attempt. The aggregate response must reveal all mandatory unmet obligations.

## 9. Transfers

### 9.1 Two operations with one selection contract

Implement N07 and N08 as peer operations. The user chooses existing content and the form in which to receive it. A publisher ZIP is an O member. An explicitly commissioned retained archive uses OP41. A ZIP assembled for this download exists only for this offer. A pre-existing W presentation remains the same edition after either transfer.

```mermaid
flowchart TD
    G["Verified result uses"] --> S["Freeze selection"]
    F["Visible folder or exact keys"] --> S
    U["Pinned U query"] --> Q["Qualify exported rows"]
    Q --> S
    S --> A["Check order, names and limits"]
    A --> D{"Requested operation"}
    D -->|Files| B["Prepare exact members"]
    D -->|ZIP| Z["Build temporary archive"]
    B --> L["Offer under host lease"]
    Z --> L
    L --> C["Record observed outcome"]
    L --> X["Release resources on every exit"]
```

Define `FrozenSelection(space_id, mode, proof_root, entries, completeness, naming_policy)`. An entry has a stable selection ordinal, source kind, exact member or query pin, byte identity when already materialized, logical name, final transfer name, required status, proof and optional report relation. Generated query bytes gain their identity after serialization. Bind query semantics, pin and serialization profile before generating them. Separate selection identity from packaging identity. Reuse exactly the same membership and logical names across both operations.

| ID | Mode | Freeze and verification |
|---|---|---|
| F1 | `exact` | Named immutable keys or selected primary uses. A single regional table is legitimate even if the producing release required two members. |
| F2 | `folder` | Use the catalog view of current published members under an authorized prefix, apply recursion and selection, then freeze exact keys. A later listing may differ. |
| F3 | `edition` | One sealed product or accepted release, its expected set, matching cohort, required checks and allowed attachments. Reject a mixed build. |
| F4 | `replay` | Close required companions and interpretation evidence. Include the DBF sidecar and any specifically required inventory report. Reject an incomplete reproducibility claim. |
| F5 | `query` | N04 on one verified snapshot and scope. Serialize specified columns, order, quantity and time encoding. Exclude database, journal, indexes and internal files. |

Only include optional reports by explicit selection or an agreed profile. An exact files request and a ZIP request over the same frozen selection must contain identical payload bytes per member. Do not silently add an index to only one. When the source is itself a ZIP, `files` returns its original bytes. An explicit `zip` may wrap it unchanged. No implicit unpacking, recompression of the inner contents or conversion.

### 9.2 Make inspection side-effect free

Move selection out of `sdk/space/results/export.py` into a common `results/selection.py`. Reuse `Folder` and its bounded selection checks. Resolve `SpaceResult` to accepted uses **before** its generic iterator. Special handling for CBR originals, DBF collections and the regional mart becomes typed evidence validation on the selected mode. Keep collection report names, declared processed units, source identities, counts, sizes and digests exact. Preserve the existing regional checks for the same three book identities and build. An intentional subset can use `exact`.

| ID | Existing behavior to isolate | Required path for a transfer |
|---|---|---|
| F6 | `store.path`, `verify` or `load_snapshot` can repair projection | Use `inspect_snapshot` and receipt reopen in preview mode. Require a dedicated inspection path throughout nested calls. |
| F7 | `store.snapshot` verifies and writes catalog state | Freeze by value and bind the existing proof. No DataSpace snapshot creation for a transfer. |
| F8 | An alias or visible path can now identify a different revision | Resolve by immutable key and verify space and identity. Support a recorded display alias only after proving the identical member. Preserve the frozen transfer name. |
| F9 | `check_receipts` returns bad keys | Confirm exact admitted membership first. Require an empty failure set, check availability with `probe`, then verify actual byte count and hash while streaming. |
| F10 | A public copy is missing while verified backing bytes remain | Read through `open_stream(..., fallback=True)` under the selected proof. Leave the public path missing. Fail if neither representation verifies. |
| F11 | Opening a normal session can acquire a writer lock, install routes, recover state and ensure indexes | Compare state after session initialization. For an explicitly read-only unopened root provide a separate read-only inventory and content reader that fails on required recovery. |

Use a catalog-approved name, canonical relative components and the existing safe-member checks. Reject absolute or parent escapes, hidden control paths, ambiguous separators and unsafe names. Check collisions after normalization and case folding. For two versions of one public path, introduce deterministic subpaths using issue, slot, revision and build within the transfer only. If uniqueness still fails, report the exact conflict. Validate the entire ordered name set before emission. Different keys with identical content can be separate requested members. Identical keys repeated by two goals retain both use relations.

### 9.3 Implement and own a lease

Use a host-scoped `TransferSession` opened by `space.offer`. Allocate an opaque, unguessable session-local offer ID and bind it to the authorized selection. An SDK provider implements the narrow preparation interface for that session. In Core expose only the admitted, bounded provider view. Keep the provider's host-owned resources outside the lifetime of a single command claim. The command returns a typed, portable `OfferDescriptor` containing the offer ID, selection digest, package digest, mode, counts, sizes and readiness evidence. The ID alone grants no read authority.

1. Enter the context, freeze the selected identities, capture the policy, verify destination authority if present and reserve the member, input, output and scratch budgets. Register cleanup immediately. Refuse an unavailable external scratch root. It must lie outside the managed hierarchy even if the configured temporary directory points inside it.
2. N07 can open verified member streams. If the recipient needs paths, the input can change during transfer, or the contract requires all files ready before any are offered, copy and verify each into external temporary staging first. Never return a writable path to the live catalog as a portable download.
3. N08 calls the existing `encode_zip` with verified ordered entries, a new seekable sink and cancellation checkpoints. Preserve the current starting ceilings of 10,000 members, 16 GiB input and 16 GiB output unless reduced by policy. Account for optional reports, generated query output, archive overhead, central directory, temporary storage and actual bytes. Enforce limits during writes and cleanup on exhaustion. The current collection-report read also has its own size bound.
4. Verify completed membership, payload identities, final length and archive identity. Record compression and naming policy. Reproducibility of selected member bytes is mandatory. Require binary identity of the outer archive only under a separately fixed writer, metadata, ordering and compression profile.
5. The host resolves the descriptor inside its authorized lease. Return only context-bound handles or paths. The selected payload must survive action-result closure. For asynchronous downloads keep a bounded lease until completion, explicit cancellation or expiry. Do not release an archive merely because an asynchronous send was queued.
6. Close every stream and remove staging on normal exit, cancellation, host error, timeout or failed validation. For process death use an owner-scoped scratch directory with expiry and a janitor that checks lease ownership before deletion. Persist cleanup failure as an operational incident. Never create a persistent payload cache under any role, under `_registry` or under hidden run storage.

Keep host interaction outside the session writer gate. For a stream backed by the space, hold a scoped read pin that prevents disposal of that exact backing object. If a reader cannot guarantee this pin, finish verified staging before releasing the gate. Explicitly define session shutdown as refusing new leases, draining or cancelling active reads, then closing providers. Test shutdown during both preparation and active consumption.

### 9.4 Offer, send and acknowledge

| ID | Observed event | Permitted claim | Recovery |
|---|---|---|---|
| Y1 | Manifest frozen | Selection exists | Recheck exact pins before preparing another lease |
| Y2 | Payload ready | Exact checked bytes were prepared | Expired temporary material can be regenerated from the same pins |
| Y3 | Host accepted a handle | Offer completed at the agreed interface | Report offered. Do not infer completion of a client save. |
| Y4 | Bytes consumed by managed stream | Read completed for the observed stream | Record per-member counts. A remote destination may still require an acknowledgement. |
| Y5 | Matching acknowledgement received | Destination confirmed at the contracted level | Settle only this attempt and the confirmed members |
| Y6 | Cancelled before exposure | No external handoff took place | Clean and allow a fresh attempt |
| Y7 | Interruption after possible external write | Unknown or partial | Reconcile against recipient proof. Avoid blind resend. |

A plain interactive offer has a session-only readiness obligation. It needs no external write permission and no new managed run receipt under the data root. A separately requested durable audit can append bounded attempt metadata to the authorized operational journal. Keep the data catalog unchanged. A destination send uses a typed `TransferIntent` and `HandoffEvidence` with attempt ID, manifest, provider scope, destination token, precondition, format, confirmation level and verified member coverage. Use the effect protocol in subsection 7.5. A host without acknowledgement support must not advertise confirmed delivery.

For many files, model one batch effect only if the destination confirms the batch as a unit. Otherwise keep a bounded window of member effects with exact independent proofs and residuals. Respect existing evidence and hot-state caps, including the cost of unresolved claims. Do not open thousands of outstanding effect reservations. A deliberate second download gets a new attempt. A retry of an uncertain send stays attached to the original intent until resolved.

### 9.5 Observable transfer test

Freeze a result, snapshot visible entries, receipt files, control catalog membership, current pointers, verified payload hashes and source/provider call counters after opening the session. Delete only a disposable projected copy in a dedicated fixture with valid backing, then take the comparison baseline. Offer files and a ZIP. Read both, compare the uncompressed payloads and names, close every lease and recheck all monitored state. Assert zero new data members, zero new data snapshots, zero publisher requests, zero new preparation of analytical content, unchanged release pointers and no restored projection. Inspect separately authorized operational journal events independently of data state. Repeat for failure before the first byte, mid-copy, finalization and host consumption.

## 10. Records and domains

### 10.1 One writer and a verified inverse for every reusable shape

Factor `sdk/space/acquisition/tables.py` and `sdk/analytical/execution/capture.py` around the same encoding and metadata contract. Keep neutral codecs under `shared/data`, command definitions in `actions/commands`, domain methods in existing domain method packages and managed commit code in the capture owner. Bind methods through the existing catalog and provider interfaces. Avoid creating a parallel tree of domain-level operations or a new top-level domain profile package.

The record writer receives an accepted value, verified source pins, selected scope, profile and destination binding. Preserve `accepted.value_identity` and the semantic dataset identity in distinct fields and derive the reuse key consistently. Support non-rewindable input through bounded spooling or an explicit declared header. A dynamic union of columns needs a bounded preliminary pass. Serialize with exact column order, encoding, null representation, decimal encoding, ordered coordinates and typed JSON subfields. Report row count, expanded observation count, selected periods, raw evidence and hashes. Check cancellation while staging.

| ID | Shape | Reader and admission check |
|---|---|---|
| Z1 | `source-observations.v1` | Validate target, ordered columns, raw tokens, status, typed date or interval, decimals, units, scale, perimeter, dimensions, annotations, row count and source evidence. Enforce any restricted period selection. |
| Z2 | `cbr.bank-offices.wide.v1` | Bind the capture and actual publisher date, header model, bank identity and geographic columns. Retain the loss mask when expanding cells. |
| Z3 | `rosstat.population.regions.v1` and `rosstat.population.municipalities.v1` | Resolve the named member under table-specific metadata. Verify source hash, issue, release, counts and the selected reader's full validation. |
| Z4 | `regional-archive.v1` and `regional-observations-v1` | Distinguish schema and schema ID. Bind approved regional use, exact archive origin, period and layout. Require independent authority for model use. |
| Z5 | `dbf-csv.v1` | Technical input only. Verify paired physical evidence and admission loss policy before producing R. |
| Z6 | Header-only form result | Require the explicit schema, expected selection, `no_selected_subjects`, `forms_signature` and `forms_accepted` evidence. Permit the empty selection claim. Exclude from calculations requiring numeric input. |
| Z7 | Externally described CSV | Require a declared user schema, typed binding and explicit projection authority. Otherwise retain attributed evidence only. Arbitrary columns cannot grant a model mapping or override a restriction. |

A selected table reader must finalize validation even when the caller asks for one row. Consume the selected member fully or trust an independently verified complete index with the same digest and scope. Validate field and row bounds incrementally. A late malformed row invalidates the batch. A paired release can prove joint admission without decoding the second member on a warm read. Check the sibling body's integrity when that body is consumed or a full audit is explicitly requested.

### 10.2 Collection implementation register

The current denominator is 26 collections, 98 series, seven separate publication feeds, 20 calculation declarations and 12 product placements including the neutral regional mart. Generate a fixture for every actual series and feed ID, with cases for each method and its boundary. Verify exact sets in addition to totals. A collection-level binding is a default only for members whose declared conditions match.

| ID | Collection | Series | Profile | Mandatory specialization and negative test |
|---|---|---|---|---|
| S01 | `cbr/banking-sector-structure` | 1 | structure | Require the approved table and header scope. Reject a neighboring structural table with similar row labels. |
| S02 | `cbr/corporate-lending` | 20 | corporate grid | Check dated versus rolling assets and selected periods. Distinguish point debt from interval issuance, source hierarchy, industry and geography. |
| S03 | `cbr/exchange-rates` | 1 | quotation | Retain effective date, unit multiple and currency. Reject a comparison of incompatible quotation bases. |
| S04 | `cbr/external-debt` | 3 | maturity | Distinguish remaining and original maturity. Test two identical numeric values under different sector definitions. |
| S05 | `cbr/funding` | 9 | funding | Bind client perimeter and escrow policy. Reject addition of a total and a component already included. |
| S06 | `cbr/household-finance` | 2 | household finance | Qualify the measured object and scale. Exercise two similar headers with different units. |
| S07 | `cbr/household-lending` | 11 | household lending | Separate mortgage amounts, counts, new flows and stocks. Reject summing monthly balances. |
| S08 | `cbr/monetary-statistics` | 6 | monetary survey | Bind consolidation perimeter, sector and stock date. Prevent double counting across surveys. |
| S09 | `cbr/project-finance` | 1 | escrow | Pin issue, history choice, method, layout and metric-specific reporting basis. Reject a reused regional input with a mismatched layout. |
| S10 | `cbr/reporting-forms` | 8 | forms | Enumerate physical assets separately from eight series and six workbook models. Exercise the DBF policy and calendar gates below. |
| S11 | `cbr/securities` | 1 | securities | Verify issuer, category and valuation basis. Reject a geography or sector inferred solely from filename. |
| S12 | `cbr/service-network` | 2 | network | Bind bank captures and territorial bulletins to different temporal profiles. Exercise historical-only rejection and exact replay. |
| S13 | `fns/sme` | 1 | SME | Validate the register date from JSON, the nine counters and geographic scope. Reject conflicting request date. |
| S14 | `fns/1yur` | 1 | legal entities | Select reviewed Part I and layout from XLS, XLSX, ZIP or RAR where decoding is available. Keep counts at date separate from events. |
| S15 | `frank_rg/express` | 5 | express | Classify local reports and their date basis. A weekly interval and a file date are separate claims. |
| S16 | `frank_rg/rbm` | 3 | retail banking | Preserve quarter and issue. Fail a numerical request without an approved sheet and unit rule. |
| S17 | `frank_rg/regional` | 5 | regional reports | Retain the exact delivered report. A region-like label grants no territory mapping. |
| S18 | `frank_rg/special` | 1 | refinancing | Bind the report family and revision. Reject numerical use without a reviewed reader. |
| S19 | `minfin/fedbud` | 3 | federal | Select annex 3, unit, year and cumulative or annual basis. Refuse differencing across a reset. |
| S20 | `minfin/conbud` | 3 | consolidated | Select annex 8 and consolidation perimeter. Reject addition to a federal subset. |
| S21 | `minfin/subbud` | 3 | subnational | Select annex 6 and dated territory. Reject a mismatched geography before aggregation. |
| S22 | `minfin/nwf` | 4 | fund | Separate the workbook from three document methods. Exercise DOC conversion, required anchors, flow and volume distinctions. |
| S23 | `rosstat/socioeconomic-russia` | 0 | federal publication | Expose feed-only selection and O for the PDF or annex. No series is needed to download it. |
| S24 | `rosstat/socioeconomic-regions` | 1 | industrial index | Bind the reviewed June and August 2026 layouts. Keep monthly year-on-year separate from cumulative comparisons even in January. |
| S25 | `rosstat/short-term-indicators` | 1 | short-term indicators | Identify the KEP2 main workbook with the correct issue. Historical attachments do not inherit its method. |
| S26 | `rosstat/population-municipalities` | 2 | population | Use separate bulletin and estimate series with a family-level rule. Assert pair integrity, dated applicability and projection. |

Assert the domain vectors in the order collections, series, feeds, calculations, products. CBR has (12, 65, 1, 12, 6), FNS (2, 2, 0, 2, 2), Frank RG (4, 14, 1, 0, 0), Minfin (4, 13, 0, 5, 2) and Rosstat (4, 4, 5, 1, 1). The neutral product adds one placement. Adding the neutral density calculation later must be an explicit change to that baseline. A registered unsupported model remains visible with its reason and cannot satisfy an arithmetic goal.

### 10.3 Form 101 as the first executable slice

1. Bind target `cbr.reporting_forms.f101`, issue, source asset, calendar and expected DBF selection. Separate inventory of publisher archives from analytical series and financial methods. A physical form such as `form-0409099` can be addressable without an analytical series. Avoid inventing one.
2. Convert `dbf-to-csv` from a special case in `planning/requirements.py` into a purpose binding with OP07 and N01. Consult exact R first for a records goal under normal reuse. Otherwise consider admissible T, then O or permitted external material. If T and O are both independently ordered, retain the two obligations. A newly produced T cannot discharge an O request.
3. For direct ET, acquire and inspect one authorized archive, check inventory, choose members and pass each admitted DBF to the converter. Keep the source content hash, source member, issue and access occurrence even when the archive is transient. For OT, reopen the exact O. A direct raw OR case may run without T where the selected qualified method accepts raw physical input and no T is due.
4. Bind encoding defaults and overrides per member. Preserve field descriptors, record size, physical count, selected rows, deleted-row treatment, source order, lexical tokens and conversion loss. Pair the CSV with its `.preservation.json`. Verify all pairs before claiming a complete collection. Use common generation identity and per-member digests, including a direct binding of the sidecar to the actual CSV.
5. Extract the physical reconstruction behind `sdk/space/acquisition/dbf.py` into the N01 method. Preserve the count and geometry checks in the existing reader. Before TR compare required use with actual loss. A 97-row export from 100 physical rows can be valid for a selected subset and inadequate for a consumer requiring all ordinals. Check `0001.20`, deletion markers and physical ordinal independently of decimal equality. A foreign companion invalidates the pair before interpretation.
6. Reuse OP12 or the selected OP13 recipe on the verified physical entrance. Require a reviewed target method, then write R through the shared writer. Return the records as primary. Keep technical members and their proof separately accessible. Reopen and assert the same logical relation. An execution with warm R and a later ZIP request performs zero DBF work.
7. For workbook tasks, scope the supported forms to 101, 102, 123, 135, 802 and 805. Test the group namespace for 802 and either admitted bank or group scope for 805. Forms 134 and 803 can have field interpretation while the financial model remains unsupported. A status of unsupported must survive discovery, preflight and execution.
8. Test the diagonal inventory with 101 in April and 123 in May under a request for both forms on both dates. Report the two missing pairs. Use the actual quarterly calendars for 102 and 802 and keep an open 803 denominator open. Distinguish a missing archive, missing member, no selected subject, rejected interpretation and unqualified model.

### 10.4 Population as the joint-publication slice

The current managed path can normalize supplied population material to `representation="records"`, bypass the O branch in `execution/series._obtain` and encounter the paired writer's parent check after doing work. Replace this with a profile-level obligation. A managed R request for supplied bytes first resolves an exact existing O or admits one under the correct channel and slot. If retention is forbidden, refuse before extraction. A direct call with material and issue remains usable without a root. Bind the operation’s `issue` port to `{"issue_id": issue, "source_name": filename}`. Preserve the format parameter, verified parent and source digest through every stage.

| ID | Stage | Required behavior |
|---|---|---|
| POP7 | Recognition | Assert channel, issue, archive member set, supported layout, publisher evidence and occurrence. Treat repacked containers and identical inner files as distinct provenance questions. |
| POP8 | Resolution | Apply receipt cutoff and publisher cutoff to their respective evidence. Handle unknown dates explicitly. A pinned release wins within the requested replay scope. Resolve preferred eligible bulletin before estimate. An ambiguous eligible bulletin blocks silent fallback. |
| POP9 | Execution | Preserve OP16's inspect, identify and encode path. Verify one parent digest, channel-year layout, actual interpretation and dependency identities, consistent issue and the named members. |
| POP10 | Publication | Commit both named CSVs under one revision and build with per-table metadata, coverage, row checks, status and source identity. A failed second header publishes neither. |
| POP11 | Reopen | Verify group and release identity, then read the selected member. Regional comparison may inspect group proof without reading municipality bytes. Full integrity audit checks both. |
| POP12 | Use | Keep annual averages separate from January stocks, geographic levels separate from special groupings and municipal hierarchy separate from the regional projection. |

Generate applicability from the recognized layouts. Correct the descriptive bulletin start of 2019 against the reviewed 2012 start. The paired method has 13 bulletin issues for 2012–2024 and six estimates for 2020–2025. The single-dataset method covers 2022–2024. The overlap of five years yields 14 family issues or 19 channel issues. With every eligible input present, test 26 members under a strict bulletin request covering 13 of 14 years, 28 under preferred family and 38 under all channels. Prior-year means from 2018–2024 bulletins refer to 2017–2023. A request for 2026 must be governed by an explicitly admitted layout and input evidence.

### 10.5 Two office routes and additional policy splits

For `cbr.service_network.bank_offices` register a live-only external method and separate historical local intake. Normalize `issue` and `observed_at` to the same UTC instant and reject disagreement. Keep the publisher's date, actual UTC observation, business-day interpretation and receipt time separate. A fresh live fetch can establish its actual time. A supplied historical body needs a dated claim. Never attach the current clock to an old manual file to make history appear complete.

Default live capture can go directly to wide R. Explicit O retention adds the exact HTML or source bytes. A dated historical request without admissible input is `historical_input_required` before any HTTP call. `cbr.service_network.territorial_offices` uses a publication issue and an O-to-R interpretation. It is the numerator source in section 12. Cross-checking a bank-wide capture against it requires a separate equivalence proof.

For FNS and Minfin, retain the semantic quantity type at extraction. A stock change does not establish a count of registrations. January–March accumulated expenditure less January–February can yield March expenditure only on a common comparable basis. For Frank RG and publication-only Rosstat assets make exact files and ZIPs available as soon as O is accepted. Unavailable numerical interpretation is a separate outcome. Keep optional DOC decoding, source anchor recognition and numerical admission independently diagnosable.

## 11. Universe

### 11.1 Turn the managed task into an executable operation

Keep `sdk/space/universe.py` as the public access and registration facade. Use N03 for managed integration and for an explicit operation call given the required providers. Move domain decoding out of `Universe._rows`. Let the catalog choose typed readers and let `core/storage/universe` own relational state. A consumer can register models, mappings and dictionaries explicitly and pin the resulting edition identities. The default promise is attributed observations with explicit reconciliation outcomes. A goal requiring facts must name or resolve a suitable model and minimum accepted scope.

| ID | Stage | Input and result | Owner |
|---|---|---|---|
| I1 | Normalize | Unique exact R members, expected unit set, reference editions, requested strictness, scope and limits | SDK boundary and shared validation |
| I2 | Verify | Typed member and group proof, schema and profile, input selection snapshot, mapping and model content pins | Space and registry providers |
| I3 | Decode | Bounded approved records with restrictions, source ordinals, observed columns and coverage | N02 and target readers |
| I4 | Qualify | Entity interval, measure, unit, quantity, scale, dimensions, value status and source evidence | Bound domain method and `Review` |
| I5 | Reconcile | Accepted candidates, conflicts, unmapped observations and expected coverage | Storage service under N03 |
| I6 | Commit | Verified integration snapshot, content digest, immutable manifest and effect proof | Universe provider |
| I7 | Read | Closed, scoped query with provenance and exception sets | N04 |

The current lazy integration path can call the office extractor from an iterator consumed inside a SQLite write transaction. Remove that dependency first. Never construct a nested `StrategyBox` in the reader or call a domain parser while holding the U writer lock. Decode and validate into a bounded spillable stream under a run-scoped owner, finish all count checks, then pass a verified staging pin to the transactional writer. A pin identifies scope, content and length, never an arbitrary user path. Clean up after settlement. Use a recoverable input snapshot to reconstruct staging when an interrupted run has no committed write.

### 11.2 Binding, staging and reuse

1. Preserve the current starting bounds of 10,000 input members, 128 MiB per file and 5,000,000 expanded observations. Add total input, scratch, decoded field, rejected-row evidence, time and memory limits. Validate raw records and expanded observation counts separately. One population row can supply multiple measures. A header-only valid subject selection can still fail an observation requirement.
2. Before expensive decode compute a prospective basis from sorted exact member pins and the order-sensitive selection where relevant, input snapshot, source occurrences needed by the question, selected schemas, reader and projection identities, effective method dependencies, model and dated reference pins, units, scope and incomplete inputs. Keep display aliases as frozen labels and out of scientific equivalence. Pin any registry content used by a reader separately from the common model.
3. On a hit verify basis, snapshot content, manifest, input proofs, scope, coverage, integrity and the current request's policy. Apply limits and strictness even if the storage lookup bypasses the observation iterator. Use stored audited counts or revalidate when absent. A cached diagnostic integration cannot automatically satisfy a strict facts request.
4. On a miss emit a stable observation identity comprising member key, physical row reference and expansion ordinal. Preserve the current stable per-member sequence ordinal as the storage join key where appropriate. Carry the original row and expansion evidence explicitly. Keep restrictions outside user-supplied columns. Exhaust checked inputs and persist counts and the digest of staging before the write.
5. Reject overlapping entity mappings, unknown entities, invalid periods, undefined measures, nonpositive scales and inconsistent measure signatures at their respective boundaries. A mapping must cover the whole measurement interval. Crossing a boundary needs an explicit transformation, never silent selection of the last matching day.

### 11.3 Reconciliation and storage design

Preserve `source_observation`, `fact_version` and `fact_evidence`. Under the existing model, lookup uses target and metric, then source namespace and subject over the whole interval. The fact coordinate includes entity, measure, unit, quantity kind, scale, period kind and bounds, perimeter and dimensions. Value equality is tested within the coordinate. Only reported values qualify for the ordinary reported path.

Add a qualified measurement definition when methodology, frequency, basis or reporting status can distinguish two otherwise identical coordinates. Include its canonical identity in the appropriate comparison key or in separate model measures. Preserve the actual source definitions on the evidence side. Do not mix reported, reconstructed, inferred and forecast amounts because they share dates. Do not split valid agreement merely because two independent publishers contributed.

| ID | Inputs at one coordinate | Stored outcome | Strict use |
|---|---|---|---|
| I8 | Values 7 and 7, compatible definitions | One value version, two contribution edges | Accepted with both sources |
| I9 | Values 7 and 8 | Two versions and their evidence, conflict on that coordinate | Block disputed coordinate and any strict request requiring it |
| I10 | Unknown entity or restricted status | Preserve the observation and reason | Block the required unqualified scope |
| I11 | Valid regional mapping and missing municipal mapping | Regional facts available for the declared regional subset | Strict combined scope remains unresolved. Select the subset before integration. |
| I12 | Expected unit absent altogether | Persist a coverage gap independent of row restrictions | A zero count of conflicts cannot certify this unit |

For strict integration, reject unresolved mandatory units before exposing a new accepted snapshot. In diagnostic mode preserve attributable observations and conflicts with a limited-use label. An incomplete result can support investigation. Only independently qualified subsets can feed a defined calculation. Reusing the same snapshot with a stricter caller requires proof of the requested subset.

### 11.4 Transaction and recovery

Inside `core/storage/universe/database.py` acquire the bounded write transaction after staging. Recheck basis and existing state inside it. Insert the exact contributions, count and verify, compute the ordered content fingerprint, apply policy and commit. Publish the immutable manifest after SQL commit using the existing single-publication behavior. Return the confirmed result only when content and publication agree.

| ID | Recovery observation | Authorized action |
|---|---|---|
| I13 | Neither committed database row nor manifest and no uncertain prior writer | Reverify pins and restart the transaction if permitted |
| I14 | Database row and verified content, manifest missing | Compare the stored basis and write just the same manifest once |
| I15 | Verified database and matching manifest | Return the exact existing pin and settle the original effect |
| I16 | Missing database row with manifest, mismatched digest or unknown authority | Quarantine the claim logically, surface a conflict and withhold automatic overwrite |

An interrupted registry or input-selection snapshot can exist independently of a successful U commit. Keep these identities separate from the U result. A manifest is a recoverable projection of verified state. A corrupted database cannot be repaired by trusting manifest text alone.

### 11.5 Read and derive

Implement a typed `SliceQuery` with closed predicates on measure, entity, period, status, scope and explicit handling of conflicts. Resolve exact snapshot and minimum evidence, verify once per bounded read transaction and join `fact_version` to `fact_evidence` and `source_observation` in pages. Fetch conflicts, unmapped rows and missing expected coordinates explicitly. Avoid calling the existing full verification path anew for every fact. Use a stable composite cursor, one read view and a proof tying every page to the same selection. A subsequent page under a changed pin is invalid.

For N05 add separate immutable derivation tables in the same storage owner. Define a derivation header keyed by basis, parent snapshot IDs and their content digests, method, parameter and reference identities, result schema, calculation status, scenario, knowledge cutoff and coverage. Store child values with their calculation terms and every contributing parent fact identity **and value**. Store gaps separately. Bind a source-derived result to its R evidence through an admitted parent projection before a U write. Never manufacture a reported row to satisfy `Review.project`.

Extend schema ownership, foreign keys, content enumeration, `_CONTENT` or an equivalent typed derivation projection, verification, snapshot kind, closed reads and manifest recovery together. Enforce acyclic parent references. A revised result receives a new identity. A forecast additionally pins training window, information cutoff, model specification, horizon and scenario, and distinguishes forecast from later realization. Register the capability only for an implemented qualified method. U storage alone supplies no forecasting method. No automatic W publication follows a U commit.

## 12. Cross-source calculation

### 12.1 Define the question and its owner

Implement one neutral calculation, proposed ID `regional.stationary_offices_per_100k`. Its observation is the number of stationary banking offices per 100,000 permanent residents of a reporting territory with a specific perimeter on 1 January of year Y. Keep published values, aligned operands and the derived ratio distinct. A current bank-office capture, a different day, a regional annual mean or a mobile facility changes the question.

Add `neutral_calculations` alongside `neutral_products` in `actions/catalog/domains.py`. Implement lookup, duplicate protection across domains, loading, target validation, specialization, `parameters_for`, overlay preservation and catalog identity. Place the cross-source declaration in a neutral analytical owner alongside the existing neutral composition logic. Each publisher owns its source projection and reviewed semantic facts. The comparison method consumes their contracts without importing private table helpers.

| ID | Candidate | Complete entrance to N06 | Mandatory proof |
|---|---|---|---|
| D1 | Source records | R for `cbr.service_network.territorial_offices`, R `regions` for the chosen population issue, dated geography and comparison rules | Source rows, component applicability, publication choices, measurement dates, statuses, definition identities and crosswalk edition |
| D2 | Common model | N04 on one pinned U snapshot containing the required facts plus evidence and exceptions | Equivalent measure definitions, dates, source choices, exclusions, reference evidence and territory interval. Supply additional reference pins if the slice lacks them. |
| D3 | Existing ratio | A verified prior calculation or derived U revision | Same scope, method, input decisions, reference identities, accepted status and coverage. Verify before returning. |

### 12.2 Prepare operands before division

1. Freeze the expected territory, perimeter and 1 January coordinate set. Pick the reviewed source release for each side. The **measurement date** must agree. Independent publication dates may differ if both satisfy the specified knowledge cut. Retain the issue and measurement date separately.
2. Before 1 April 2022 require headquarters, branches, additional offices, operating cash desks outside the cash unit, credit and cash offices, and operating offices. From 1 April 2022 require the first three. Track the mobile category change on 1 October 2023 for audit and exclude mobile facilities throughout this measure. Avoid adding any published total to its own components. Missing or suppressed mandatory components yield a gap.
3. Bring the territorial projection and wide-reader loss rules into agreement for this use. A structurally unidentified column blocks that column. An isolated unparsed `4**` with a known header and row identity blocks only the affected coordinate. Preserve the raw token. Valid adjacent rows must survive. Do not silently strip the marker and treat it as a valid four.
4. Select the corresponding **total** permanent population stock in persons. Exclude urban or rural subcomponents when the total is the denominator. Preserve the published status. Exclude zero, negative and missing denominators from eligible pairs. A reported zero numerator is valid.
5. Map `cbr.published_territory` and the regional population identity to a common dated entity and exactly matching perimeter. Check Tyumen and Arkhangelsk including or excluding their autonomous areas. Use section and neighboring rows as evidence when needed. A bare territory label cannot resolve ambiguity. Prevent aggregation of overlapping territories.
6. Build one canonical comparison coordinate including namespace, entity, perimeter, as-of date, annual frequency and consistent dimensions. Preserve source-specific dimensions such as section in evidence. Establish two genuine operand definitions, one reviewed comparison methodology and a matching dated reference identity. Retain original methodology and source definitions. Never assign a shared identity solely to bypass an equality check.
7. Validate **both** operand key sets for duplicate coordinates. The current `calculate_ratio` builds a unique denominator index. Add symmetric validation before calling it. Compare expected, left, right, rejected and matched key sets. Build two ordered `SourceDataset` values for matched keys and a typed gap report covering all excluded keys. With no matches return explicit insufficient coverage.
8. Compare D1 and D2 on keys, source evidence, units, status, exclusions and matching rules. Compare lineage through normalized source pins independently of incidental run IDs. If a U slice lost the evidence of a dropped row, that alternative is ineligible for this comparison even when all remaining values agree.

### 12.3 Use the standard calculation contract

Bind a scientific `CalculationSpec` to `command.calculate.ratio` via `author_calculation` and the current `stratbox.core.commands.calculations:calculate_ratio` method. Select it with a typed `CalculationTarget`. Supply a typed `RatioSignature` in method settings, including numerator count in office units, denominator count in persons, normalized unit scales of one, output unit identifying offices per 100,000 persons, output scale one and `Decimal(100000)` multiplier. Use the actual controlled unit vocabulary in the two projections. Normalize office count to the supported count unit explicitly. Keep the output metric distinct from its source measures.

OP22 currently has two dataset inputs and an empty parameter contract. Bind the definition, multiplier and scientific settings through specialization. Reject unreviewed call-time arithmetic overrides. Verify direct invocation, preparation, portable round trip and execution through the actual command, including an unknown qualification under the scientific profile. Keep the outer coverage and gap report when the matched calculation itself succeeds. Use decimal arithmetic and postpone presentation rounding.

| ID | Stationary offices | Residents | Expected value or exception |
|---|---:|---:|---|
| D4 | 30 | 150,000 | 20 |
| D5 | 10 | 50,000 | 20 |
| D6 | 20 | 200,000 | 10 |
| D7 | 0 | 50,000 | 0 |
| D8 | 3 | 0 | Undefined denominator, retained gap |
| D9 | Incomplete | 70,000 | Missing mandatory component, retained gap |
| D10 | 5 | 20,000 | Reject if the numerator and denominator use different perimeters |

D4–D6 together give 60 / 400,000 × 100,000 = 15 for disjoint complete territories. Averaging the three displayed rates gives approximately 16.67 and answers a different question. A wider published total requires its own completeness and overlap check. Add fixtures at both sides of each component change, plus a duplicated numerator, a disputed U value and a denominator with an incorrect annual-mean basis.

### 12.4 Route the same result to different consumers

Use the accepted calculated value directly in a notebook or bind it to a downstream operation. For reusable common-model publication call N05 with full parent evidence. For an analytical book prepare a separately named W profile through OP30–OP34. A subsequent handoff uses N07 or N08. The ordinary `ru-core` and `ru-macro` profiles exclude office series. Keep their source expectations unchanged. The separate pilot is evidence of a possible composition, independent of the new density measure. Preserve actual January dates when displaying values at prior December closes and never forward-fill a point into twelve monthly facts.

## 13. Product and client behavior

### 13.1 Preparation, editions and publication

| ID | Requested result | Execution shape | Required outcome |
|---|---|---|---|
| W1 | One KEP2 monthly view in an accepted format | Select the qualified main workbook and prepare the view once. Choose one supported renderer. | One admitted representation and its effective format |
| W2 | The same view in CSV and XLSX | Share preparation and render independently. Evaluate OP33 against both expectations. | One success and one failure means 1/2. Keep the successful file available under explicit partial policy. |
| W3 | Regional analytical edition | Pin accepted inputs, geography, profile, period and expectations. Assemble the matrix. Render, verify and bind each contracted member. | One edition with exact expected keys and coherent build evidence |
| W4 | W to W transformation | Pin a parent edition and a real conversion method. Declare any loss of detail or interactive features. | A new representation or edition with its own acceptance. File copying alone goes to delivery. |
| W5 | Publish an accepted edition | OP35 with expected current release and authorized destination | A visibility receipt for the exact edition and prior state |
| W6 | Download | Select a verified member or complete edition | A lease or destination proof, with unchanged edition state |

Use each product profile's own member contract. The three-book pilot and its index are distinct from the period-specific regional recipes. The latter also check their three contracted books, exact period profile and any required coverage member. Equal book counts alone cannot identify the profile. Carry a required coverage report when the selected profile demands it. A folder containing three independently produced workbooks is a file selection. It becomes a certified edition only through an authorized composition with matching inputs and outcomes.

Keep product reuse local to the relevant content basis. A changed rendering style rerenders the affected representation. A changed comparison method invalidates its downstream values and products. A new mapping changes dependent alignment and model facts. A different filename policy changes placement or presentation according to the promise. A new transfer name changes packaging alone. A change to an unrelated domain can invalidate an old prepared plan without invalidating the evidence of a reusable R member.

### 13.2 Public discovery and machine projection

Extend `StrategyBox.discover` and `sdk/machine.py` with typed filters for function, input position, output position, target, use and availability level. In documentation use `input_role` and `output_role` as the user-facing filter names, resolved to the independent position fields. Apply filters to the same transition before pagination. Preserve deterministic order, bounds of 1–200 items, counts, next offset and byte limits. If a complete detail does not fit, provide a bounded summary and stable detail identifier under the same snapshot.

```python
available = box.discover(
    kind="operation",
    input_role="originals",
    output_role="records",
    target="rosstat.population_municipalities",
)
preview = space.preflight(plan, discover=False)
```

Describe exactly what each response can guarantee. The portable client should be able to answer three questions in sequence.

| ID | Question | Response fields |
|---|---|---|
| M6 | What capabilities exist? | Snapshot, action, function, each complete alternative, port shapes, expected outputs, target families, conditional providers and effect bounds |
| M7 | What works for this target and inventory? | Requested use, admissible cases, policy, selected issue and edition evidence, existing verified units, gaps, unavailable readers, missing mappings, unresolved checks and possible next action |
| M8 | What will be executed? | Frozen request and witness, exact goals, proposed or prepared cases, work dependencies, publication groups, required effects, remaining conditional effects, costs and reasons for rejection |

Keep `static_potential`, target-specific potential, selected work and realized effects distinct. Do not expose local paths, sensitive locators, raw evidence bodies, settings, credentials or callable providers in discovery. Use opaque session-bound references for host actions. A machine client can request an allowed operation or a goal, compare preview and actual results, inspect gaps and explicitly request selected files. Catalog visibility grants no authority to operate a provider.

### 13.3 Evidence, progress and notifications

Use current journals and acceptance facts. Add bounded structured events for resolution, candidate rejection, verified reuse, group admission, snapshot confirmation, transfer preparation, exposure, acknowledgement, failure and cancellation. Link request, goal, unit, case, child, Core run and scope, storage identity and attempt where applicable. Keep user-facing high-cardinality detail in paged evidence, with aggregate counts on the hot path.

Emit facts through their owning journal before forwarding optional notifications. Associate a rule with the declared command, operation, scenario, cascade or managed goal and the relevant outcome. Deduplicate deliveries by event, subscription and channel. Track consumer checkpoints and failures independently. A stalled observer must not run inside a storage transaction or block the scheduling critical section. Preserve the committed fact when a notification fails.

Expose logical units requested and completed, physical reads, shared work saved, decoded bytes, staged bytes, elapsed time by stage, reuse reasons, pending effects, current coverage denominator and unresolved work. Count a reused unit as satisfied with zero execution work. A partially known denominator stays explicitly open. Emit a terminal summary after settlement even when a host closes early.

## 14. Delivery of the implementation

### 14.1 Change packages and dependencies

Build and verify in the order below. Each package is a reviewable change to existing owners. A package may take several commits. Keep each intermediate catalog usable with complete declared cases for every exposed action. Enable a new route only when its proof, writer where required, reader, query projection and failure handling agree.

| ID | Depends on | Work and principal files | Exit evidence |
|---|---|---|---|
| P00 | Baseline | Capture manifest IDs, domain maps, graph baseline, current request normalization, representative receipts, form and population fixtures. Inventory catalog consumers and method strings. | Reproducible baseline with known mismatches stated separately from permitted results |
| P01 | P00 | Add `shared/data/space` values, semantic codecs, operation model, builder and complete function and alternative declarations for existing operations and local overlays. | Every declared case has valid ports and typed outcomes. Portable types round-trip. No path moves. |
| P02 | P01 | Compile binding indexes, distinguish layout digest, validate recipes and constrain the analysis scenario. Add operation discovery filters and count projections. | Catalog and overlay contradictions fail early. A same-variant query has no false matches. |
| P03 | P02 | Bind chosen alternatives, execution closure, plan verification, acceptance facts, `record_prepared` and new provider interfaces in their existing layers. | Forged and missing proof cases rejected. Direct calls work without a root. |
| P04 | P01–P03 | Implement output-use relation, group commit, receipt proof, reopen, batch and reuse ownership. Add read-only member inspection and shared record writer. | OP07 receipts can name both technical outputs. A single physical key has two independent goal uses. |
| P05 | P02–P04 | Introduce normalized goals, inventory witness and bounded resolver. Lower the form 101 path, N01 and required N02 reader through the existing series and capture owners. | Cold and warm ET, OT, TR and qualified OR produce exact coverage. R wins its own primary projection. |
| P06 | P03–P05 | Implement frozen selection, N07 and N08, scoped transfer provider, lease, scratch cleanup and explicit acknowledgement recovery. | First complete end-to-end test passes from form goal through reopen, files and ZIP. |
| P07 | P04–P05 | Implement the paired population binding, edition resolver, mandatory O, separate use projection, complete member checks and regional reader. | Direct and managed cases, historical selection, ambiguous revisions and cancellation verified. |
| P08 | P05, P07 | Migrate the remaining collection, feed and record profiles, including historical office dating, form models, FNS, Frank RG and Minfin. | Exact catalog coverage for all S01–S26 and bounded unsupported results. |
| P09 | P04–P08 | Move analytical normalization, product goals and reuse to task specifications. Wire all eight task views, exact W manifests and publication policy. | Same catalog through all hosts. Paired formats, pilot versus ordinary profile, edition checks and partial coverage verified. |
| P10 | P03, P04, P07, P08 | Implement N03 and N04 with typed grants, staged inputs, immutable U commitments, recovery, slice query and export selection. | Cache-hit policy, conflict accounting, snapshot verification, bounded SQL reads and UE transfer verified. |
| P11 | P07, P08, P10 | Add the neutral calculation registry and N06. Bind both operand routes to the scientific ratio and compare their results and exceptions. | Matching evidence from direct and integrated routes. Deliberately different perimeters and gap masks rejected. |
| P12 | P09–P11 | Implement N05 with a dedicated derivation schema, dependency-aware reuse and an optional separate W profile for the qualified calculation. | Derived values replay with all parents. Neither source observations nor ordinary regional profiles change. |
| P13 | P06–P12 | Complete compound plans, shared work, cancellation, progress, durable effect settlement, client surfaces, migration and restart drills. | Cross-domain mixed requests, failure isolation and reopened deliveries pass the full matrix. |
| P14 | P13 | Move definition modules according to section 4, repair loaders and test owners, remove superseded branches and projections, update public examples and maintained product documentation. | Clean imports, catalog, graph, local checks and full suite. No second route authority remains. |

Before building P05, finish the acceptance contract for a single form and expected outputs. Before P06, verify that a missing projected copy can be read without repair. Before P10, every R profile used for integration must have a qualified reader. Before P11, characterize the office loss discrepancy with a failing alternative-equivalence fixture. These checkpoints prevent a superficially working path from concealing missing evidence.

### 14.2 Remove duplicated decisions at their source

| ID | Current site | Replacement and deletion condition |
|---|---|---|
| J1 | `actions/route/transitions.py` literal pairs | Indexed view after complete semantic projection tests |
| J2 | `planning/requirements.py` task sets, target branches and representation inference | Managed bindings, temporal profile, typed selector and writer obligations after policy parity tests |
| J3 | `planning/resolution.py` and `execution/series.py` repeated route decisions | One resolution with verified continuations. Keep input access and publication adapters thin. |
| J4 | `sdk/space/api.py` and `execution/dispatch.py` task-name checks | Validated managed request and its selected adapter, including Universe and ordered batch types |
| J5 | `sdk/space/results/reuse.py` hard-coded product set and signature exclusions | Explicit goal content, presentation and delivery keys on tasks |
| J6 | `SpaceResult._file_refs` priority and path-derived metadata heuristics | Verified output uses, explicit evidence-purpose binding and goal projection |
| J7 | `sdk/space/results/export.py` interpretation of selected tasks | Pure common selector plus profile-specific proof validators and two transfer operations |
| J8 | `sdk/space/universe.py` target-dependent row branches | Typed readers, projection binding and the existing storage owner |
| J9 | Duplicate record serialization and analytical profile selection | One writer basis, declared reader and injected snapshot, verified for direct and managed paths |

Keep small adapters where they represent a genuine lifetime or transport boundary. Remove the old decision rule in the same change that establishes its authoritative replacement. Keep public IDs where their meaning is correct. Drop obsolete imports, parameter aliases, guessed purposes and alternate planners. There is no permanent compatibility layer.

### 14.3 Existing data and cutover

The target design deliberately changes persisted result meaning. Preserve evidence and bytes while making admission explicit. Provide a one-way, independently testable migration utility with plan, apply, verify and resume stages. Normal discovery and download must never run migration implicitly.

1. In a read-only assessment inventory space identities, layout, current and historic members, group manifests, snapshots, aliases, run receipts, reports, references, U databases and unresolved effect state. Estimate free space including staging. Produce counts by disposition with reason and expected checksums. Stop when recovery or outstanding writes make the view unstable.
2. Quiesce writers and settle uncertain effects. Obtain a verified recoverable copy of the exact pre-cutover root and consistent database state. Test on a disposable copy first. Use an exclusive migration token, bounded checkpoints and one stable migration identity. Keep temporary copies outside the active data hierarchy.
3. Reuse an O member only after verifying exact content and occurrence. Admit T only with verified conversion and linked evidence. Admit R only under a matching reader, scope, group and basis. Keep an unqualified retained file identifiable as historical material without granting scientific reuse. Never rewrite a historical assertion to look newly accepted.
4. Reconstruct old result purposes only from unambiguous original requests, producer evidence and accepted member bindings. An old receipt that merely lists T and R is insufficient. Preserve it for audit and require an explicit new selection or rebuild. Never infer primary output by file order. Apply the same rule to old batch children.
5. For a U schema change build the target state from the admitted pinned inputs, verify source observations, fact counts, conflicts, restrictions, digests and evidence joins. Keep historical manifests and a verified mapping of old-to-new snapshot identities as migration evidence. Block publication if a required input cannot be proved. Never replace an old snapshot under its existing identity.
6. Verify all manifest and member counts, aliases, parent edges and recovery tests. Switch the authoritative root or layout marker once the target is complete and verified. For a method-only change skip layout migration and invalidate only affected claims. Use explicit storage format identifiers where persistence requires them. Use content and dependency identities for method eligibility.
7. Test interruption after each checkpoint. Resume idempotently. Before opening the new writer, rollback can select the untouched pre-cutover copy. After new writes, preserve and reconcile every new occurrence and external effect before any rollback. Avoid switching two writable histories independently.

### 14.4 Change boundaries

Work directly on the current development line. Keep research, executable changes, migrations and product documentation independently reviewable. During implementation publish the resulting behavior in the maintained product documentation with its own examples, constraints and evidence. Keep that documentation usable independently of the research workspace. Include direct calls, managed requests, notebook use, client discovery, errors, migration and operator recovery. Update package exports and build inclusion only for real public contracts.

## 15. Verification

### 15.1 Acceptance register

Each case below is a proposed executable test obligation. IDs match the functional cases. Place integration tests with the owning feature and keep the case ID in the test metadata. Give each test an isolated disposable root, a controlled clock, explicitly counted providers and deterministic synthetic fixtures. A test that claims no side effect must examine both catalog state and actual access counters.

| ID | Package | Proposed test | Fixture and decisive assertion |
|---|---|---|---|
| A01 | P03, P07 | `test_direct_pair_without_root` | Invoke OP16 on supplied material. Obtain both tables, metadata and assessment with zero space initialization. |
| A02 | P07 | `test_pair_second_header_failure` | Corrupt the second header. No new visible group. Reopen the prior accepted pair. |
| A03 | P07 | `test_region_use_after_pair_commit` | Read the regional projection on warm inventory. Count zero archive decodes and zero municipal body reads. |
| A04 | P07 | `test_prefer_new_bulletin_over_ready_estimate` | Introduce an eligible bulletin after an estimate pair. Select the bulletin, expose its missing R and preserve pinned estimate replay. |
| A05 | P07 | `test_conflicting_bulletin_revisions` | Supply two eligible revisions with no ordering rule. Return conflict regardless of enumeration order or modification time. |
| A06 | P07 | `test_strict_channel_vs_family` | With complete eligible material, compare 13/14 strict bulletin years, 14/14 family years and 19 channel issues. |
| A07 | P07 | `test_missing_interior_year` | Remove one issue from an observed listing. The explicit range still reports the missing year. |
| A08 | P05 | `test_records_primary_without_original` | ET then TR. Reopen R as primary while T remains available. A later O request is still open. |
| A09 | P05 | `test_projection_loss_blocks_physical_replay` | Export 97 of 100 rows under permitted loss. Reject full-order replay or select a qualified superior input. |
| A10 | P05 | `test_wrong_companion` | Swap companions between two issues. Refuse before invoking interpretation or publishing R. |
| A11 | P05, P08 | `test_form_date_diagonal` | Select two forms and two dates with two diagonal matches. Assert 2/4 and the exact missing keys. |
| A12 | P08 | `test_live_only_cannot_backfill` | Missing historical capture and a live-only endpoint. Assert a dated-input requirement and zero HTTP calls. |
| A13 | P08 | `test_register_clock_and_quantity` | Reject conflicting FNS content date. Separate legal entity stocks from dated events. |
| A14 | P08 | `test_report_identity_without_mapping` | Recognize a Frank RG delivery. Offer O and explain absent numerical authority. |
| A15 | P08 | `test_document_provider_and_anchor` | Test unavailable DOC decoder and missing reviewed anchor independently. Keep any requested accepted O. |
| A16 | P08 | `test_fields_without_financial_model` | Offer qualified 134 and 803 fields. Explain the unsupported calculation separately. |
| A17 | P10 | `test_agreement_and_conflict_evidence` | Add two agreeing contributors then a conflicting value. Preserve all evidence and exclude disputed fact from accepted reads. |
| A18 | P10 | `test_strict_regional_subset` | Unmapped municipality data blocks a strict combined scope. A strictly selected qualified region succeeds. |
| A19 | P11 | `test_operand_scope_mismatch` | Equal values with different perimeters or measurement dates fail comparison. Check the exact failed coordinate. |
| A20 | P11 | `test_office_loss_mask` | A `4**` token and valid neighbor keep the neighbor and the gap. Assert equal complete status maps across eligible routes. |
| A21 | P09 | `test_two_ordered_renderings` | One renderer fails. Assert one shared preparation and 1/2 coverage, with the accepted output accessible under partial policy. |
| A22 | P06 | `test_files_zip_same_selection` | Compare exact uncompressed members, names and hashes. No added data, snapshots, recomputation or projection changes. |
| A23 | P06 | `test_frozen_names_across_redelivery` | Two revisions share a name, then older bytes return. Compare a fresh view and both frozen selections with deterministic names. |
| A24 | P09 | `test_mixed_regional_builds` | Reject an alleged edition mixed across builds. Permit an explicitly requested ordinary file selection. |
| A25 | P06 | `test_transfer_cleanup` | Cancel packaging, exhaust scratch and raise in the consuming host. Close leases and retain zero durable archive payloads. |
| A26 | P10 | `test_snapshot_only_export` | Serialize a pinned query. Assert exact row order and proof, zero access to unrelated snapshots and no database files in the result. |
| A27 | P13 | `test_shared_decode_cancellation` | Two eligible consumers share one decoder. Cancel one. The other finishes with its own progress and acceptance. |
| A28 | P13 | `test_slow_observer_and_failed_notification` | Stall a consumer and fail notification. Preserve the journal fact and committed data. Other scheduling and settlement can proceed. |
| A29 | P02, P03 | `test_impossible_recipe_case` | Contradict potential producer and body. Reject the declaration or unavailable variant before execution. |
| A30 | P05 | `test_repeated_rr_requirement` | Reenter an identical unresolved need alongside a valid branch. Reject the cycle only. Distinguish a separate budget failure. |
| A31 | P06, P13 | `test_changed_destination_and_unknown_attempt` | Change destination after preview. Recheck precondition and reconcile an uncertain transfer before any repeat. |
| A32 | P06, P13 | `test_resume_delivery_without_rebuild` | Fail the transfer after production. Reopen the same data and retry only the outstanding confirmed-safe obligation. |
| A33 | P07 | `test_supplied_pair_parent_obligation` | With supplied bytes and no O, admit the exact parent first or fail before encoding when retention is forbidden. |

### 15.2 Adversarial and generated cases

| ID | Area | Additional release test |
|---|---|---|
| B01 | Catalog | Iterate all existing standard definitions, local overlays, newly added cases, 36 position pairs, 98 baseline series and seven feed bindings. Compare expected key sets. Build a reduced overlay missing one provider. |
| B02 | Selection | Enumerate small AND/OR graphs independently and compare admissible results to the bounded solver when budgets are ample. Permute candidate order. Ensure stronger restrictions never silently expand rights. |
| B03 | Seal | Mutate a nested input after preparation. Substitute a foreign case, digest, witness or named operand. Recompute the outer seal and verify semantic rejection. |
| B04 | Receipt | Remove a required relation, change the primary, reorder a child, splice two pages, change a report or reuse another space's key. Fail integrity checks before offering bytes. |
| B05 | Concurrency | Close the session during active staging, cancel the last subscriber and stop the process at every admission, SQL and manifest boundary. Reopen twice with the same outcome. |
| B06 | Transfer | Test name collision, changed backing bytes during copy, cleanup after host error, exhausted output quota, duplicate acknowledgement and different selections with identical outer filenames. |
| B07 | Integration | Repeat a cached non-strict integration under strict policy. Change one mapping, reader or source scope at a time. Verify scoped invalidation, late invalid rows and content-fingerprint mismatch. |
| B08 | Derivation | Use two parents and change one value. Check that the old derivative stays pinned and a new one has a new identity. Reject missing parent value, inconsistent status and circular lineage. |
| B09 | Cutover | Interrupt inventory, copy, verification, marker switch and first projection. Verify identity counts, unresolved dispositions and no fabricated acceptance after restart. |
| B10 | Machine client | Cross-check paginated filters against direct catalog queries. Test byte ceiling, invalid offset, mixed cases, sensitive settings and a disabled provider in a nested analytical task. |

### 15.3 Verification owners and local commands

Use `tests/actions_target/test_catalog_contracts.py`, `test_data_space_routes.py`, `test_recipe_contract_preservation.py`, `test_output_readiness.py` and `test_intent_and_plan_seal.py` for structural invariants. Extend `tests/unit/shared/test_portable_catalog_matrix.py` and `tests/unit/shared/qualifications/test_relation_signatures.py` for portable scientific contracts. Keep source-specific fixtures close to their domains. Split solver, receipt, migration and handoff tests by owner and run time.

Exercise `tests/core_target/test_stage_facts.py`, `test_effect_evidence.py`, `test_scoped_provider_authority.py`, `test_destination_fulfillment.py`, `test_execution_progress.py` and `test_recovery_adversarial.py`. Include process-death and lifecycle processing cases under `tests/integration/standard_routes/`. Expand `tests/integration/space/test_series.py`, `test_dbf_reuse.py`, `test_zip_delivery.py` and `test_universe.py`, the SDK typed discovery and resolved machine contracts, and the architecture boundary tests. Do not rely only on direct helpers when an operation requires a real typed target and grant.

Run locally in the configured development environment. The following proposed command sequence uses two separate temporary output locations outside the checkout. Capture the first graph on the unchanged starting revision. Retain the same baseline for the final comparison.

```sh
python scripts/qualification_wave_ii.py --output "$BEFORE" --graph-output "$GRAPH_BEFORE"
```

Run focused suites as each owner changes. At completion run the full checks from the repository root.

```sh
python scripts/check_internal_imports.py
python scripts/check_release_integrity.py
python scripts/qualification_wave_ii.py --output "$AFTER" --graph-baseline "$GRAPH_BEFORE" --graph-output "$GRAPH_AFTER" --check
pytest -q tests/actions_target tests/architecture_target tests/sdk_target
pytest -q tests/core_target tests/integration/space tests/integration/standard_routes
pytest -q
```

Check the architecture evidence for new dependency cycles, invalid local imports, method strings, task loaders, domain-owned infrastructure, direct SQLite imports and accidental worker pools. Verify a clean base install and optional-provider configurations separately. Keep deterministic local tests independent of live source availability. Report actual executed checks and explicit skips during implementation.

### 15.4 Performance and final readiness

Measure identical fixtures on the same host and interpreter before and after each relevant package. Record cold and warm runs separately. Capture elapsed time, peak process memory, staged bytes, SQL statements and full digest scans, provider requests, archive opens, decoded members, committed groups and outstanding effects. Record workload sizes and repeat counts. Set wall-time thresholds only after measuring the baseline. The following behavioral budgets are directly testable.

| ID | Workload | Required accounting |
|---|---|---|
| G01 | Warm accepted form R plus two downloads | Zero source requests, zero DBF decodes and zero new data editions |
| G02 | Two compatible products from one archive within one run | One eligible acquisition and one compatible decode per unique member and policy, independent product obligations |
| G03 | Fourteen warm regional uses | No municipal body reads or archive decoding for the regional calculation. Explicit full audits are measured separately. |
| G04 | Large integration and a page of facts with lineage | Bounded staging and reads. Full verification count must follow read transactions, never the number of returned facts. |
| G05 | Maximum permitted transfer and cancellation | No unbounded in-memory payload, no leaked leases or retained archive and no invented acknowledgement |
| G06 | Partial batch resumed with an unresolved attempt | Confirmed effects preserved, uncertain work reconciled and only eligible residual work submitted |

Release the feature when one catalog answers discovery, one resolution accounts for every requested unit, the existing executor verifies every selected case, stored results reopen with their original meanings and a host can receive files or a temporary ZIP without changing data history. The decisive demonstration combines a form extraction, a paired release, a cross-source comparison and a failed then resumed delivery. The evidence must show exactly what was calculated, what survived the run, which files the user received and what remains unresolved.
