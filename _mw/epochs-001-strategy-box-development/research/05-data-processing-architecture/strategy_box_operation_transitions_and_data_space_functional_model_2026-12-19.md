# How Stratbox operations transform, preserve and deliver data

**19 December 2026 · Functional research · Stratbox · Operations, domain methods, DataSpace, integration, analytical products and downloads**

Make the data role of each input and output searchable. Let the requested result determine which outputs count, what must survive the run and which deliveries remain due. A user who asks for form 101 observations should receive observations even when the run also saved a technical CSV. A user who asks for those same files in a ZIP should receive the selected bytes without creating a new data edition.

This study proposes a target model and evaluates it against the implementation on 19 December 2026 at `73f0a23cab4aaedeec13f2f98b0e76a2cde7c10a`. Current findings come from static inspection of declarations, execution paths and test assertions. Counts describe declarations. Worked plans, operation names marked as proposals and numerical illustrations describe expected behavior. No runtime, live source, performance or historical corpus verification is claimed.

## Contents

1. **Decisions and counterexamples.** See which distinctions change the answer an analyst gets.
2. **The six positions.** Identify what each form establishes, where it may live and which evidence it needs.
3. **The complete transition matrix.** Classify all 36 ordered pairs and determine what must be kept.
4. **Operation contracts.** Express complete alternatives, joint outputs, missing inputs and real effects.
5. **Current route mechanisms.** Locate existing functionality and the specific gaps between the mechanisms.
6. **All 44 operations.** Connect each result to transitions, direct effects and a proposed code owner.
7. **All five domains.** Trace 98 series in 26 collections and qualify the extent of support.
8. **Publication and observation cases.** Follow forms, offices, population, tax, budget and regional data through actual decisions.
9. **Integration and calculation.** Derive offices per 100,000 residents, test alternative inputs and distinguish analytical authority.
10. **Planning and reuse.** Select finite work for a goal, explain rejection, share computation and preserve historical meaning.
11. **Results and direct downloads.** Separate retained data, user-selected files, temporary ZIPs, published editions and evidence.
12. **Discovery and responsibility.** Structure the operation library and expose the same choices to people and machine clients.
13. **Acceptance and priorities.** Specify observable behavior, failure cases and the order in which the model can be established.
14. **External references.** Identify the narrow conceptual claims supported by public standards.

## 1. Decisions that change the answer

### 1.1 Ask what must be true when the run is over

A single form archive can support four orders. The bytes may be fetched once. Each order has its own test of completion.

| Order | Request | Evidence needed to close it | Insufficient substitute |
|---|---|---|---|
| G1 | Keep the exact archive | Identified issue, exact original bytes, verified retained reference | A faithful CSV containing every row |
| G2 | Make the DBF tables readable | Every selected member converted under the stated policy, CSV and matching preservation evidence | The first successfully converted DBF |
| G3 | Give me observations | Accepted source records for the specified form, date and coverage, with interpretation evidence | A successful G2, or a filename ending in CSV |
| G4 | Download selected files together | Frozen membership, verified payload and the requested level of handoff confirmation | A new archive in the project tree, or a list of server paths |

**Recommendation.** Keep two independent ways to classify operations, by work performed and by the roles of the data they consume and produce. Complete those classifications with explicit obligations for retention, publication and delivery. A transition belongs to the operation contract. It adds no callable tier to `command → operation → scenario → cascade`.

### 1.2 Six findings with immediate consequences

| ID | Finding on the examined revision | Consequence for the design |
|---|---|---|
| F1 | The managed selection of result files prefers products, then readables, records and originals. A form refresh can produce both technical and interpreted tables. | Preserve the requested port and its actual members in the run receipt. Changing the global order would just move the error to another request. |
| F2 | A DBF conversion may legitimately omit deleted rows for delivery. The subsequent analytical reader requires every physical row and the original ordinals. | Evaluate the fitness of a particular build for its next consumer. A valid output can be an inadmissible input. |
| F3 | A population release requires two tables. The regional mart reads one. A regional integration model can admit only a subset of the observations in that release. | Specify the unit of production, the unit of reading and the unit of scientific acceptance separately. |
| F4 | A source may be accessible online today and still be unable to supply a specified earlier observation. | Model historical reach separately from permission to access a publisher. |
| F5 | A territorial office parser and an office calculation exist, while the two ordinary regional profiles exclude office series. | Discoverability must include product scope. Method existence alone cannot promise a workbook sheet. |
| F6 | A read-only ZIP exporter already coexists with an operation that deliberately retains an archive. | Make direct files and temporary ZIP delivery first-class choices. Preserve durable archiving only for an explicit preservation objective. |

### 1.3 One operation can serve several routes

For a workbook, a retained original, an identified delivery in memory and already decoded physical evidence may support the same extraction. The evidence required at the point of entry differs. An operation that accepts all three as independent optional inputs would also appear to accept no input, contradictory inputs or the wrong table from another issue. Author complete alternatives. Derive search filters from those alternatives and check the selected one again before execution.

Four questions then have distinct answers. **Defined** tells us what Stratbox can do in principle. **Applicable** identifies an admitted method for this source, layout and result. **Reachable** identifies a feasible way to do it with this inventory, time and policy. **Satisfied** requires actual results and effects. A negative answer should name the first unsatisfied condition and the smallest useful remedy.

## 2. What each data form establishes

### 2.1 Five internal roles and one external boundary

Use the following short codes throughout. The code T stands for technical representation, leaving R for source records. E denotes where a source is available. The final destination of a user download will be written as `out`. Neither creates a directory.

| ID | Name | Claim that can be made | Evidence that makes it useful | Limit of that claim |
|---|---|---|---|---|
| E | `external` | A publisher, local delivery, supplied object or external store offers a candidate | Locator or delivery identity, observation time, supported issue lookup, actual source when established | A local incoming file can physically sit below the data root while still awaiting admission |
| O | `originals` | These are the exact accepted bytes of a particular source asset or an identifiable original member | Publisher or delivery, issue, asset, content identity, acquisition evidence, parent container and member if relevant | A source workbook can be genuine and still have an unknown layout |
| T | `readables` | A technical transformation made material accessible under a declared preservation policy | Source identity, converter, encoding, structure, field or cell coordinates, losses and companions | A correct conversion can omit information essential to a different task |
| R | `records` | These are named rows or observations of one source, at a declared grain | Table contract, source coordinates, statuses, units and period where interpreted, coverage, revision and interpretation | A source-specific row, even a numeric one, can lack a common entity or measure |
| U | `universe` | A frozen common model relates contributions and identifies accepted facts, gaps and conflicts | Input snapshot, model, dated mappings, dictionaries, reconciliation, fact coordinates and contributor evidence | The presence of an observation in a snapshot does not confer fact status |
| W | `wiki` | A scoped view, report or analytical release answers a defined use | Product, profile, scope, coverage, content inputs, representation and edition where promised | Display rounding, exclusions and presentation dates make a report a poor substitute for upstream evidence |

`_registry` owns reference editions, dictionaries, mappings and model definitions. Its entries can be required inputs to any relevant method, including recognition and dating. `.stratbox` holds managed control state. A run journal, a receipt, temporary memory and an outgoing directory have no place among the six data positions. Registering a dictionary, validating a mapping or opening a snapshot has its own effect or return value. None creates a fictitious seventh data layer.

### 2.2 Separate meaning, carrier and location

| ID | Question | Example for a table of bank offices |
|---|---|---|
| A1 | What does the value represent? | A wide source table by bank and territory, or an observation projected from one of its cells |
| A2 | What carries it? | HTML, UTF-8 CSV bytes, a table object, an immutable reference or a stream |
| A3 | Where can it be read? | A live page, a supplied buffer, managed records or an exact prior snapshot |
| A4 | What use has been established? | Structure checked, number interpreted, territory mapped, eligible for a particular ratio, or readable only |
| A5 | What has been promised? | Return a value, retain a file, integrate, publish, hand off files, or several of these |
| A6 | What did this request select? | The primary table for one goal, supporting input for another and an explicit file for a third |

The same CSV extension occurs in T, R and W. A publisher-issued CSV retained byte for byte is O. A transformed DBF CSV with preservation evidence is T. An accepted row table is R. A rounded report CSV is W. Identical bytes can play different roles only when the corresponding claims are independently established. The physical object can be shared.

A managed **R** result needs a finer profile. In particular, distinguish a selected source table such as the wide bank-office capture from interpreted observations such as form balances. Both can be retained as records. A downstream calculation must ask for interpreted quantities or supply the named projection that obtains them. A single flag called “structured” cannot express this.

### 2.3 Preserve source identity through changes in shape

| ID | Identity | What may change independently |
|---|---|---|
| I1 | Continuing series, publication channel and physical asset | Several series can use a single asset. A feed can expose assets for which no numerical series exists. |
| I2 | Issue, measurement interval or instant, release time and time received | A January bulletin can contain an average for the preceding year. A later receipt can bring older bytes back into use. |
| I3 | Source occurrence and exact content | Repeated delivery of identical bytes can be important to a knowledge cutoff while requiring no new decoding. |
| I4 | Interpretation build | The same bytes can produce a new result after a change in layout rules, loss policy or interpretation. |
| I5 | Logical member and grain | The same physical line can contribute to two projections with different permitted uses. |
| I6 | Common fact or product edition | A revised mapping can change integrated facts without changing the source record. A new rendering can change a workbook without changing the fact. |
| I7 | Delivery attempt | Sending a file twice can require two acknowledgements while leaving all data identities unchanged. |

An address is useful for navigation. The combination of an immutable member key, its verified content and the admission evidence establishes which result was used. Reopening a historical request by today's visible filename can change its answer.

## 3. All 36 ordered pairs and their retention rules

### 3.1 Read the grid as a decision table

The row is the available starting position and the column is the desired position. The E column records boundary behavior for completeness. An outbound handoff goes to `out`. It never turns a report into a new publisher distribution inside the source graph.

| From / To | E external | O originals | T readables | R records | U universe | W wiki |
|---|---|---|---|---|---|---|
| E external | EE · B | EO · A | ET · A | ER · A | EU · C | EW · C |
| O originals | OE · B | OO · A | OT · A | OR · A | OU · C | OW · C |
| T readables | TE · B | TO · X | TT · A | TR · A | TU · C | TW · C |
| R records | RE · B | RO · X | RT · X | RR · A | RU · A | RW · A |
| U universe | UE · B | UO · X | UT · X | UR · X | UU · A | UW · A |
| W wiki | WE · B | WO · X | WT · X | WR · X | WU · X | WW · A |

| Class | Count | Meaning in the proposed model |
|---|---:|---|
| A | 14 | A distinct responsibility can be offered as a direct contract. Internal work can involve several commands or a bound recipe. |
| C | 6 | A legitimate end-to-end goal. Make intermediate claims explicit in the plan even when intermediate files are optional. |
| B | 6 | Boundary observation or delivery. The consumer obtains evidence or bytes. The data graph gains no edition from the handoff. |
| X | 10 | The proposed conversion would attribute upstream authority to downstream material. Use the specified alternative. |

A and C distinguish responsibilities independently of the number of calls or writes. The 36 pairs include five internal self-transitions and EE. The matrix alone cannot establish that a domain supports any given pair.

### 3.2 Fourteen direct responsibilities

For each A row the output may be a transient typed value when the caller asks only for a value and the method permits it. A request to **retain** the target requires a verified commitment at the target. Named exceptions below add stronger conditions. “Current” refers to the observed mechanism, with its limits. O, T and R as start labels also cover a previously admitted value presented to the operation through a compatible carrier.

| ID | Input → promised output and typical operation | Admission and retention | Current support and remaining work |
|---|---|---|---|
| EO | Selected external asset → exact original. Receive and identify. | Check publisher, issue, asset, content and receipt. Preserve original bytes for an O goal. | Managed source acquisition and supplied files exist. A direct material call may return a value only. |
| ET | External DBF or archive → technical tables. Convert on receipt. | Retain every requested CSV and companion together. Retain O only if requested or otherwise required. | Managed DBF conversion exists. Extending to another converter requires a declared policy and reader. |
| ER | External bank-office HTML → named wide rows. Admit a direct observation. | Preserve source identity, clock and table evidence. HTML retention is optional on this route. | Bank-office capture exists. Other direct entries need their own admission method. |
| OO | Original archive → exact publisher members. Select and unpack. | Keep parent, member path, size, bytes and ancestry when retaining. An edited workbook ceases to be an exact member. | Unpack and member handling exist. A universal retained-member operation would need explicit selection and attribution. |
| OT | Original DBF → CSV plus physical evidence. Original DOC → accessible representation where qualified. | Record conversion policy, loss and all mandatory companions. The parent stays independently addressable. | Retained DBF conversion exists. A document conversion command alone gives no managed T route. |
| OR | Original workbook, JSON or archive → source tables. Identify, decode, select, interpret, verify. | Preserve method and coordinates. Retain the requested unit, including required siblings. | Generic extraction and specialized population handling exist. The supported layouts differ. |
| TT | A technical representation → another encoding or technical shape. | Prove preserved fields, order, coordinates and new loss profile. Keep the prior build if pinned. | Proposed explicit variants. Renaming or copying a file alone is a delivery or maintenance action. |
| TR | Technical CSV plus preservation evidence → interpreted form observations. | Validate companion, geometry, scope and admissible loss before interpretation. Commit records when requested. | DBF reconstruction exists. Arbitrary CSV is insufficient. |
| RR | Source parts or revisions → a reconstructed table, history or new partition of the same source. | Preserve source coordinates and revision choices. Jointly retain the new set when requested. | Merge, history and validation exist on values. A retained repartition needs an identity and an equivalence check. |
| RU | Admitted records plus model and correspondences → integration snapshot. | Pin input members and reference editions. A managed integration requires a committed snapshot and explicit accounting of exceptions. | `universe.integrate` exists as a managed task. It lacks a peer operation in the standard catalog. |
| RW | Accepted source tables → purpose-specific analysis, view or edition. | Perform required matching even if U is omitted. Commit W only under a retained product goal. | Source refresh products and regional processing exist within profile boundaries. |
| UU | Integrated facts → derived facts, aggregates or a revised projection within a model. | Preserve origins, rule, units, scenario and status. A new accepted model state requires a new snapshot. | Typed calculations exist. A general write-back contract for derived facts is proposed. |
| UW | Pinned integrated slice → analytical product. | Select eligible facts, disclose gaps, record snapshot and profile. Save an edition only if requested. | Fact reads and product operations exist separately. General automatic composition needs a qualified slice adapter. |
| WW | Accepted product content → another presentation, derivative report or edition. | State what survives conversion and identify the parent edition. Retain a new member only on request. | Representations and product lifecycle exist. A general workbook-to-PDF conversion is a potential method. |

A pure validation can leave every data role unchanged and return only a finding. Classify it by the assertion it checks. Count RR only when there is a source result with its own usable content or qualification. Likewise, refreshing an existing projection from its immutable bytes restores availability while preserving scientific identity.

### 3.3 Six composed goals

| ID | Logical plan, including work that may stay in memory | Minimum durable result and conditions |
|---|---|---|
| EU | Acquire and identify → obtain source records → map → reconcile | Managed U snapshot with contributor evidence. The present integration entry requires retained R references. |
| EW | Acquire → establish the content required by the product → project | W if requested. A list of publication titles needs different evidence from a report of balances. A plain bundle of existing bytes goes to delivery. |
| OU | Interpret the selected original → R → U | Retain R under the current integration entry. A future streamed admission must give equivalent replay and row evidence. |
| OW | Select original content → prepare an annotated digest or interpret the measures → render | A descriptive product can rely on attributed excerpts. A numerical product must establish the relevant R claims. Merely wrapping originals in ZIP creates no W. |
| TU | Recover admissible physical structure → R → U | Preserve technical evidence and the R inputs required by the snapshot. Reject any loss that changes the requested grain. |
| TW | Prepare a technical table book or interpret T before analytical projection | For a technical book identify conversion and exclusions. For a numerical report add the same scientific checks as TR and RW. |

A planner may return a value in memory after a valid computation. A caller requesting an independently reopenable dataset creates a different obligation. If the caller forbids a required intermediate write, report that constraint before requesting the first body. Never silently weaken the result or turn a temporary request into a persistent one.

### 3.4 Six boundary cases

| ID | Request and accepted use | Retention and disposition |
|---|---|---|
| EE | Check a source, identify a candidate or compare listings. | Return selection and observation evidence. Retaining an index as an original is a separate EO request. |
| OE | Download the exact supplier file or a selection of originals. | Offer those files or a temporary ZIP. The original source archive stays byte-identical. |
| TE | Download converted tables, optionally as a replayable package. | Exact member delivery may contain only a CSV. A replayable DBF package also requires preservation evidence. |
| RE | Download records as named files or a selected bundle. | Frozen members only. Delivering one regional table from an accepted pair need not send the municipality table. |
| UE | Return a verified extract from a pinned common-model snapshot. | Proposed query and serialization route. Export eligible rows or a named diagnostic view. Exclude live database and internal indexes from folder download. |
| WE | Download selected product members or an exact product edition. | Hand off accepted bytes with the requested completeness policy. The download leaves the release pointer unchanged. |

For a ZIP requested solely for transport, **zero archives are added to the data hierarchy**. A temporary file outside it is allowed for bounded streaming and verification. A receipt can document the attempt. Section 11 specifies what the recipient can rely on.

### 3.5 Ten misleading reverse transitions

| ID | Why the proposed authority fails | Legitimate action |
|---|---|---|
| TO | A technical CSV cannot establish the exact archive originally received. | Resolve the pinned original, restore its identical bytes, or reacquire and compare under a new observation. |
| RO | Source rows omit parts of the publisher representation. | Follow lineage to the accepted original. Label a reconstructed workbook as derived. |
| RT | A serialization of interpreted rows cannot retroactively attest the physical input. | Keep it as an alternative R encoding or an explicit export. Reconvert O for a new T goal. |
| UO | A fact may combine several sources. | Traverse contributor evidence to each available original. |
| UT | Mapped facts cannot establish the earlier encoding, deletion flags or cell geometry. | Retrieve the technical evidence of each contributing input. |
| UR | A harmonized measure belongs to a common model, often after changing units or scope. | Retrieve original R members by key. A denormalized fact table remains a U projection or becomes a product. |
| WO | A report is an authored selection. | Resolve the report's source manifest. Admit a genuinely independent publication under a new external identity when justified. |
| WT | An XLSX export does not reconstruct the technical path of its inputs. | Render another representation in W or retrieve T from lineage. |
| WR | Reading a rounded chart can create circular evidence. | Use the underlying source records. Treat extracted report values as separately attributed assertions when independently justified. |
| WU | Approval of a presentation gives no general right to insert economic facts. | Recompute from the qualified inputs or submit a separately governed assertion with its own provenance. |

An embedded original can be recovered if its exact identity and ancestry are verified. That is retrieval of an existing O object. It does not derive original authority from a presentation. Apply the same rule to a restored projection, an offline transfer and a package imported into another root.

## 4. A transition is a complete promise over named ports

### 4.1 Keep existing responsibilities separate

| ID | Owner | Question it alone should answer |
|---|---|---|
| C1 | Command | What exact action runs, on which typed values, with which resources, effects and checks? |
| C2 | Operation | What independently useful result can be requested, and what complete input alternatives and outputs support it? |
| C3 | Transition variant | Under which conditions does one operation satisfy a specific relation between ports? This is descriptive metadata checked against the selected recipe. |
| C4 | Domain | What makes the source, layout, quantity, reference date, territory, revision and interpretation valid? |
| C5 | Scenario | Which meaningful sequence or combination fulfils one recurring objective, including required outputs and effects? |
| C6 | Cascade | Which scenarios share work and how do their independent outcomes contribute to a larger request? |
| C7 | DataSpace | Which occurrence is present, in what condition, under which immutable key, and how can the requested result be stored or recovered? |
| C8 | Planner and executor | Which feasible graph covers the obligations, and which actions and effects actually succeeded? |

### 4.2 Minimal information in an authored variant

Retain the existing typed ports, source requirements, action definitions, recipes and acceptance rules. `PortContract.role` already participates in compatibility checks. `SourceRequirement.input_role` can identify a particular source use, such as `source_dbf_csv`. Avoid overwriting either with a filesystem label. Bind the data-space claim separately to the relevant port. Add only facts that cannot be derived faithfully. For example, an output is already typed by its port. Its applicability as a population table, its joint release with another port and its eligibility for an independently requested projection need additional information.

| ID | Field group | Minimum meaning and consistency check |
|---|---|---|
| V1 | Operation, function, variant | Stable operation identity, principal activity, local variant key and direct or composed responsibility. Every variant resolves to a permitted executable route. |
| V2 | Named input group | Required and optional ports, cardinality, collection boundaries, admissible carrier, required claim and evidence. Express alternatives as complete groups. |
| V3 | Relations between inputs | Join keys, uniqueness, permitted replacements, common issue or time alignment, grain, unit, perimeter and reference compatibility. |
| V4 | Named output group | Type, semantic claim, possible durable role, table or member name, coverage grain, evidence ports, independent readability and mandatory co-production. |
| V5 | Preconditions and outcome | Qualifying rules before entry, checks deferred until bytes are available, predicates after execution, independent expectations, allowed partial outcomes and rejection reasons. |
| V6 | Obligations and effects | Minimum retention, optional checkpoints, required companions, atomic visibility group, publication precondition, permitted destinations and transfer confirmation. |
| V7 | Reuse and change | Material and method identity, semantic parameters, effective reference editions, relevant time cut, loss profile and qualified scope for each output. |
| V8 | Execution constraints | Permitted providers, finite limits, non-shareable effects and a progress condition for repeated work. Physical locations are resolved after binding. |

A role can refine a port only within its type and authority. A domain can restrict the standard variant or supply its reviewed method. It cannot grant an output that the selected body never produces. Detect unknown ports, contradictory requirements, missing witnesses, undeclared calls and mandatory outputs absent from any admitted alternative during catalog preparation. Defer file-dependent checks explicitly, with a reason and a named checking operation.

### 4.3 Population shows how one result has three different boundaries

| ID | Variant or port | Functional contract |
|---|---|---|
| P1 | Direct material | Accept supplied material plus issue context. Inspect and identify the channel and asset. Return both tables, metadata and assessment in memory. An existing O directory is unnecessary. |
| P2 | Managed source | Resolve one accepted O member and verify its content. Use the same extraction. The managed publication requires a matching parent. |
| P3 | `regions` | R table of regional rows with January stock and, where published, the previous calendar year's mean. |
| P4 | `municipalities` | R table of the source hierarchy, with source rows and status. Retain the hierarchy, including rows that must be excluded from a particular aggregate. |
| P5 | Joint acceptance | Require P3 AND P4 from the same channel, issue, source revision, method and build, plus consistent metadata. A complete pair can still carry a partial scientific assessment. |
| P6 | Independent use | Once accepted, read P3 alone for the regional product, P4 alone for a municipal table, or both for a complete release request. |
| P7 | Separate integration | Verify projection eligibility per observation. Integrating a regional subset does not certify municipal correspondences. |

A requirement to keep two files together differs from an obligation to return two files to every caller. It also differs from an obligation to interpret every row. These three scopes need independent checks in the result contract.

### 4.4 Avoid false combinations

Consider two admissible alternatives for office density. One needs territorial office records **and** regional population **and** dated correspondence rules. The other needs a single U slice that already binds both operands to the same eligible factual coordinates with compatible references. A flat list of allowed roles per port would permit half of each variant. It might even accept office records twice. Both errors can pass a carrier type check.

Represent each alternative as one group of prerequisites joined by AND, with OR between complete groups. A collection such as all DBF members is quantified over an independently established set. An optional output such as a second rendering becomes mandatory if explicitly ordered. A partial response policy may relax which complete units are returned. It cannot turn a broken indivisible unit into a valid one.

```mermaid
flowchart TD
    G["Requested regional density"] --> A{"Choose one complete input group"}
    A --> R["Source records and dated correspondences"]
    A --> U["One pinned integrated slice"]
    R --> J["Match territory, scope, date and quantities"]
    U --> K["Verify the same matches and evidence"]
    J --> C["Calculate and qualify the ratio"]
    K --> C
    C --> V["Return value"]
    C --> F["Register a derived fact if requested"]
    C --> P["Build a product if requested"]
```

The two inputs to the calculation node represent alternatives selected above. The three outputs are independently requested uses of the same accepted value. A registered integration or product can have additional required checks after that shared calculation.

### 4.5 Five relations that an ordinary arrow hides

| ID | Relation | Example | Independent check |
|---|---|---|---|
| J1 | All of a set | Every selected DBF with its own sidecar | Compare actual pairs with expected member identities, including missing members |
| J2 | Choose one complete group | Population bulletin or operational estimate under a family rule | Confirm the chosen channel and retain competing evidence |
| J3 | Co-produce then project | Both population tables, one consumed | Qualify the release once and verify the selected member on read |
| J4 | One value, several representations | KEP2 CSV and XLSX | One shared preparation, separate coverage and delivery for ordered formats |
| J5 | Several sources, one coordinate | Identical values or disputed contributions in U | Preserve every contributor and distinguish agreement, conflict and missing mapping |

### 4.6 A requested output must survive changes of entrance

The population path illustrates a potential failure. Consider a fresh, otherwise valid supplied 2024 bulletin with no stored parent. The trace follows the code of `scenario.series.refresh`. Runtime reproduction remains to be done.

| Step | With the default entry | With `representation="records"` and no `retain_original` |
|---|---|---|
| 1 | `normalize_series` keeps the O entry. | `Route.for_purpose` can accept R as the entry. |
| 2 | `_obtain` captures the supplied original and attaches its reference. | The original capture condition is false. The special R capture inside this step concerns bank offices. |
| 3 | The population writer can compare the source digest with its stored parent. | On an otherwise successful extraction the required parent is absent. The writer has a `population.parent_mismatch` guard. |
| 4 | The requested pair can be committed after the remaining checks. | A request phrased in terms of the desired records can conflict with the requirements of the selected entry. |

The appropriate target is to ask for a pair of records. The variant declares whether its managed writer needs an O parent. The planner can include that parent and disclose the write, use an existing matching one, or explain a conflict with a no-write policy. An expert asking specifically for a direct, in-memory extraction keeps the current value-only entrance.

## 5. What the current mechanisms actually establish

### 5.1 The callable catalog and the managed interface answer different questions

The four standard manifests contain 90 commands, 44 operations, 7 scenarios and 2 cascades, a total of 143 callable definitions. The counts come from the members of each `DEFINITIONS` tuple. They exclude helper modules and managed task names. For the stage counts below, inspect explicit nonempty declarations in the imported definitions and check the constructors for defaults.

| ID | Observation | Functional consequence |
|---|---|---|
| M1 | All 90 command definitions name an action stage across 16 activities. Exactly 44 commands explicitly map 46 output ports to the 17 semantic data stages. | The 44 commands with output annotations and the 44 operations are two different populations. An unannotated command can still be executable. |
| M2 | None of the 44 operation modules explicitly sets `action_stage` or `data_stages`. The base definition permits an empty mapping. The operation builders preserve that default. | Supplying a search facet for operations requires explicit intent or a checked derivation from recipes. The gap affects discoverability. Direct execution can still work. |
| M3 | `actions/route/transitions.py` exports six pairs using originals, readable, extracts, integrated and products. They include products to products. | This vocabulary cannot encode external entry, distinct inputs, retention, evidence or joint results. Derive a summary from bound variants and retire a separately authored summary. |
| M4 | `actions/route/processing.py` relates compatible producer and consumer types and records matched port names and a union of possible input stages per command output. | Use the index for candidates. It loses which combinations of stages must arrive together. |
| M5 | `core/processing/assessment.py` chooses a path to an eligible ancestor by stage. It skips a self-edge, removes ambiguous same-stage ancestors and ranks by path length, cost and action IDs. | This supports the next selective action. General joins, same-role revisions and input groups need an additional planning decision before compilation. |
| M6 | `actions/catalog/routes.py` compiles physical bindings, shared slots and product placements. `Route.for_purpose` can also accept a source role directly. | A computable path proves where a result could live. A domain method and a compatible input prove how to obtain it. |
| M7 | `sdk/space/planning/requirements.py` recognizes five operation IDs plus `scenario.series.refresh` on the series path. Other managed entry points include analytical tasks, `sources_batch` and `universe.integrate`. | The set of operations directly invocable through the action engine differs from the set of DataSpace tasks. Preserve that distinction in discovery. |
| M8 | The managed selection and writer both call `resolve_series`. Derived candidates on this path specifically cover DBF readables, bank-office tables and population pairs. | Generalize the existing inventory checks by variant. A folder full of arbitrary CSVs is not a cache of qualified answers. |

Two useful execution boundaries already exist. `StrategyBox.assess_processing` evaluates a finite state view and `prepare_processing` compiles selected work. The current `processing.apply` recipe accepts explicit bindings between steps and decisions, with limits of 100 decisions and 12 steps per path. Use those capabilities where applicable. A goal with larger coverage must be split into bounded units without losing the parent expectation or presenting a completed subset as the whole.

The five operation IDs on the managed series path are `operation.series.acquire`, `operation.material.acquire`, `operation.material.receive`, `operation.dbf.export_csv` and `operation.series.extract_any`. For example, a direct invocation of `operation.rosstat.population.extract` and a managed `scenario.series.refresh` can use the same domain method, yet owe different outputs. The DataSpace task name can select a managed adapter that performs several calls. It should not be treated as an execution trace.

### 5.2 A stage name, a role and an authority can disagree for good reasons

In the declaration of `command.dbf.export_csv` both CSV and evidence are tagged `representation`. A rendering command also produces a representation. The former pair belongs to T when retained under a conversion contract. The latter can become W after qualification. Similarly, `READABLE` in command contracts accepts materials and references. It specifies what a decoder can open. It does not assert membership in the technical directory.

`command.rosstat.population.encode` produces two byte streams, metadata and an assessment while declaring an empty output-stage map. `command.observations.align` also lacks such a map. Inferring all routes exclusively from staged producer ports would miss meaningful outputs. Conversely, `command.observations.assemble` can finish a numerical reconstruction. Its observations label does not make inferred numbers publisher observations.

### 5.3 Reuse the contract machinery already present

| ID | Existing mechanism | Narrow extension |
|---|---|---|
| H1 | `PortContract`, `SourceRequirement`, entrance references and source binding | Add role and semantic prerequisites to a named variant. Use the existing checks for types, evidence and attribution. |
| H2 | `GraphBody`, recipes, possible calls and finite bounds | Compile the chosen variant to existing commands and operations. Reject recipes whose outputs or dependencies differ from the declaration. |
| H3 | `AcceptanceContract.coherent_outputs`, checks and predicates | Use these for values that must settle together. Add a separate durable visibility rule for committed member sets. |
| H4 | `FulfillmentRule`, independent expectation sets and coverage witnesses | Evaluate delivery, retention and acceptance at the right phase. Do not infer the expected set from the items that happened to arrive. |
| H5 | Domain command specifications, scientific scope and retained entrances | Bind variants to the exact series, asset, layout, period and supported semantic use. Require a verified reopening method for retained inputs. |
| H6 | Immutable references, snapshots, lineage and run receipts | Add the many-to-many relation between a requested goal, output port and confirmed members or values. |

One concrete check concerns `scenario.analysis.prepare`. Its alternative ports are projected from all 44 operations. The explicit possible-call set names 35. These are different questions, yet a discovery view assembled from the wider union could advertise the population pair or period aggregation here. Derive the projected ports from exactly the allowed alternatives for that scenario, and validate the bound recipe. Expanding it to every operation would change the intended scope.

## 6. What all 44 operations contribute

Each definition appears once by primary responsibility. The proposed owner is a code grouping, independent of stored location. The route column identifies the transformation an operation can support, often as one step within a composition. It does **not** assert that the current direct call takes file paths or commits the final role. In particular, RW, UU and UW in calculation rows indicate possible uses of a typed result. An eligible input adapter and an explicit writer or product operation complete those routes.

### 6.1 Source inspection and acquisition · 6

| ID | Registered operation | Proposed owner | Route or effect | Input, result and limit |
|---|---|---|---|---|
| OP01 | `operation.source.check` | `external` | EE | Locator, query or listing → assessment, evidence and selection. Discovery may read a source. |
| OP02 | `operation.material.acquire` | `originals` | EO, ET, ER | Acquisition request → identified material via the chosen route. May feed another operation directly. |
| OP03 | `operation.material.acquire_http` | `originals` | EO, ET, ER | HTTP request → identified material. Inspection and request evidence support use of the body. |
| OP04 | `operation.material.acquire_file` | `originals` | EO, ET, ER | Delivered location and claim → identified local material. No new publisher fetch required. |
| OP05 | `operation.material.receive` | `originals` | EO | Remote request and destination → retained reference, material, inspection, evidence and receipt. Confirm attribution separately from the write. |
| OP06 | `operation.series.acquire` | `originals` | EO, ET, ER | Selection or locator → ordered materials and per-unit outcomes. The managed adapter may additionally realize a requested first role. |

### 6.2 Technical conversion · 1

| ID | Registered operation | Proposed owner | Route or effect | Input, result and limit |
|---|---|---|---|---|
| OP07 | `operation.dbf.export_csv` | `readables` | ET, OT | DBF material, policy and destination → CSV and evidence references, assessment, summary and receipts. Both commits matter. |

### 6.3 Source extraction · 9

| ID | Registered operation | Proposed owner | Route or effect | Input, result and limit |
|---|---|---|---|---|
| OP08 | `operation.series.extract_workbook` | `records` | OR, ER | Workbook or qualified physical/table entrance → validated dataset and assessment. Domain selects sheets and semantics. |
| OP09 | `operation.series.extract_document` | `records` | OR, TR | Document, optionally converted, or admitted intermediate → dataset and assessment. Reviewed anchors remain mandatory. |
| OP10 | `operation.series.extract_structured.json` | `records` | OR, ER | JSON, physical evidence or selected tables → interpreted dataset and assessment. Apply the source issue rule. |
| OP11 | `operation.series.extract_structured.csv` | `records` | OR, TR | Delimited source or eligible technical representation → dataset and assessment. A technical DBF CSV requires its own reconstruction. |
| OP12 | `operation.series.extract_structured.dbf` | `records` | OR, TR | Raw DBF or compatible physical/table evidence → source dataset and assessment. Replayed T needs the physical evidence adapter. |
| OP13 | `operation.series.extract_any` | `records` | OR, TR, ER | Material, physical evidence or tables → dataset. Select a finite representation route. No automatic persistence in the direct call. |
| OP14 | `operation.series.extract_archive` | `records` | OR | Admitted archive members → combined dataset. Keeping exact original members would be OO. |
| OP15 | `operation.series.extract_structured` | `records` | OR, TR | Choose a structured JSON, CSV or DBF route → dataset and possibly assessment. Format must be bound before dispatch. |
| OP16 | `operation.rosstat.population.extract` | `records` | OR, ER | Material and issue → regions, municipalities, metadata and assessment. Direct bytes and managed paired release have different effects. |

### 6.4 Observation processing · 4

| ID | Registered operation | Proposed owner | Route or effect | Input, result and limit |
|---|---|---|---|---|
| OP17 | `operation.observations.merge` | `records` | RR | Compatible datasets → merged dataset. Cross-source joining requires distinct scientific authority. |
| OP18 | `operation.observations.validate` | `records` | RR check | Dataset → checked dataset. The outer operation exposes no separate assessment port. It can qualify an existing value. |
| OP19 | `operation.observations.align` | `universe` | RU input | One qualified dataset and selected correspondences → aligned dataset. An aligned value alone supplies no committed U snapshot. |
| OP20 | `operation.observations.history` | `records` | RR | Datasets, revision policy and optional query → history, decisions and assessment. Preserve excluded alternatives. |

### 6.5 Calculations and time series · 9

| ID | Registered operation | Proposed owner | Route or effect | Input, result and limit |
|---|---|---|---|---|
| OP21 | `operation.calculate.change` | `calculations` | RW, UU, UW | Observations → change dataset. Check comparable periods, basis and quantity type. |
| OP22 | `operation.calculate.ratio` | `calculations` | RW, UU, UW | Numerator and denominator → ratio dataset. Require unique matched operands, approved units and multiplier. |
| OP23 | `operation.calculate.formula` | `calculations` | RW, UU, UW | Dataset and selected formula → derived dataset. Bind the actual method and its applicability. |
| OP24 | `operation.calculate.index` | `calculations` | RW, UU, UW | Observations → index dataset. Pin reference base and comparison meaning. |
| OP25 | `operation.calculate.flow` | `calculations` | RW, UU, UW | Observations → interval flows. Check accumulation, calendar and common revision basis before differencing. |
| OP26 | `operation.timeseries.adjust` | `calculations` | RW, UU, UW | Series → seasonal adjustment and diagnostics after validation, estimation and diagnosis. |
| OP27 | `operation.calculation.apply_table` | `calculations` | RW, UU, UW | Table → bounded partitions, adjustment results and unit outcomes. This operation specializes in adjustment. |
| OP28 | `operation.timeseries.aggregate` | `calculations` | RW, UU, UW | Typed series with period conversion → series, period evidence and assessment. A frequency label cannot choose the economic rule. |
| OP29 | `operation.constraints.restore` | `calculations` | RW, UU, UW | Model datasets → bounded inference and certification → derived dataset. Keep restored values distinct from published amounts. |

### 6.6 Products and publication · 9

| ID | Registered operation | Proposed owner | Route or effect | Input, result and limit |
|---|---|---|---|---|
| OP30 | `operation.product.prepare` | `wiki` | RW, UW | Dataset → reusable view. A U slice must first become an eligible dataset. |
| OP31 | `operation.product.retain` | `wiki` | RW, UW, WW | Dataset, view, product or retained entrance → representation and reference as applicable. Optional delivery is a separate effect. |
| OP32 | `operation.product.member` | `wiki` | RW, UW, WW | Dataset, key, profile and destination → bound product member and retained reference. |
| OP33 | `operation.product.representation_coverage` | `wiki` | W check | Expectation and representation evidence → coverage. Compare each requested representation. |
| OP34 | `operation.product.build` | `wiki` | W assembly | Specified members → candidate, assessment, manifest and sealed edition. The release slot is a later decision. |
| OP35 | `operation.release.publish` | `wiki` | W publication | Qualified edition with explicit preconditions → intent, publication and receipt. Changes release state. |
| OP36 | `operation.regional_mart.admit_inputs` | `wiki` | RW input | Pilot data root and optional snapshot identity → pinned input snapshot. The profile constrains what that snapshot means. |
| OP37 | `operation.regional_mart.assemble` | `wiki` | RW | Pilot snapshot, geography, profile, period and expectations → matrix, assessment and observed coordinates. |
| OP38 | `operation.regional_mart.retain_bundle` | `wiki` | RW, WW | Pilot matrix → render, verify, retain and bind three books and index. These are pilot members. |

### 6.7 Persistence, archives and delivery · 5

| ID | Registered operation | Proposed owner | Route or effect | Input, result and limit |
|---|---|---|---|---|
| OP39 | `operation.dataset.retain` | `processing` | Role-preserving | Typed dataset → encoded retained reference. The approved destination determines the durable purpose. |
| OP40 | `operation.dataset.ingest` | `processing` | Writer effect | Dataset → reference through a selected writer. Common-model reconciliation requires additional rules. |
| OP41 | `operation.archive.retain` | `delivery` | Explicit retention | Members plus expected inventory → committed archive, manifest, coverage, assessment and receipt. Use only for an independent archive objective. |
| OP42 | `operation.artifact.materialize` | `delivery` | OE, TE, RE, WE | Retained reference and explicit destination → materialization receipt. Requires an actual compatible artifact reference. |
| OP43 | `operation.delivery.deliver` | `delivery` | WE | Exact delivery intent → bounded member effects and aggregate result. Confirm covered members individually. |

### 6.8 Selective orchestration · 1

| ID | Registered operation | Proposed owner | Route or effect | Input, result and limit |
|---|---|---|---|---|
| OP44 | `operation.processing.apply` | `processing` | Control | Processing assessment and requests → results and outcomes of admitted decisions. The delegated steps establish the actual roles. |

### 6.9 What should be consolidated and what should remain distinct

The eight group counts sum to 44. Every operation has one proposed home. The split between reusable work and purpose-specific decisions is more significant than directory names.

| ID | Similar-looking actions | Resolution |
|---|---|---|
| D1 | Generic acquisition, HTTP, file and receive | Share identification and admission. Keep explicit effects and channel constraints. A deliberate retained receive has a stronger promise than a buffered read. |
| D2 | Generic, structured and format-specific extraction | Keep one set of decoders, table selection, interpretation and qualification rules. Expose a selector and explicit methods where independent control is useful. Derive accepted alternatives from one source. |
| D3 | Generic population dataset and paired population release | Preserve distinct expectations for grain, years and members. Share the recognized source and compatible decoding work. |
| D4 | Merge, history, alignment, ingestion and integration | Split the five decisions into row union, revision choice, correspondence, writer effect and common-model reconciliation. Only the last establishes an integration snapshot. |
| D5 | Product preparation, retention, membership, sealing and release | Prepare content once. Bind exact renderings independently. Check composition before changing the publication slot. |
| D6 | Retained archive, source archive and transfer ZIP | Preserve an archive supplied by the publisher as O. An explicitly commissioned durable package has its own objective. Direct transfer creates no durable data member. |

Expose managed U integration and temporary export as standard operations backed by the existing implementations.

## 7. Domain coverage by collection, method and intended use

### 7.1 Count the right objects

| ID | Publisher or scope | Collections | Series | Separate publication feeds | Calculation definitions | Product placements |
|---|---|---:|---:|---:|---:|---:|
| CB | Bank of Russia | 12 | 65 | 1 | 12 | 6 |
| FN | Federal Tax Service | 2 | 2 | 0 | 2 | 2 |
| FR | Frank RG | 4 | 14 | 1 | 0 | 0 |
| MF | Ministry of Finance | 4 | 13 | 0 | 5 | 2 |
| RS | Rosstat | 4 | 4 | 5 | 1 | 1 |
| XM | Cross-domain regional mart | 0 | 0 | 0 | 0 | 1 |
| ALL | Total | 26 | 98 | 7 | 20 | 12 |

These counts follow collection bindings and domain series, calculation and product declarations. The assertions in `test_data_space_routes` independently specify the expected counts of collections, series, separate feeds and placements. A zero in the feed column means the source is attached to individual series. An explicit calculation definition can declare itself unsupported. The cross-domain product is a consumer, never a sixth publisher.

### 7.2 Locate each of the 98 series in the matrix

This is a functional classification by collection. The first identifier labels the domain and collection. DataSpace supplies the complete filesystem address. In the series column concatenate the printed prefix once with **each** suffix. The route column identifies the applicable family of work and a condition for accepting it. EO covers local intake as well as a permitted network. OR indicates where to bind a source method, without certifying every historical file or every downstream calculation.

| ID | Domain / collection | Series | Series keys or common prefix + suffixes | Transition and qualification boundary |
|---|---|---:|---|---|
| S01 | `cbr/banking-sector-structure` | 1 | `cbr.banking_sector_structure.obs_table_20s` | EO → OR by reviewed table. Preserve row and header scope of the structure series. |
| S02 | `cbr/corporate-lending` | 20 | `cbr.corporate_lending.` + `corp_debt_a`, `corp_debt_c`, `corp_debt_subj`, `corp_new_loans_a`, `corp_new_loans_c`, `corp_new_loans_subj`, `debt_0105a`, `fd_okved2`, `issuance_0104a`, `sme_borrowers_info`, `sme_by_activity`, `sme_debt`, `sme_debt_activity`, `sme_debt_subj_f`, `sme_debt_subj_i`, `sme_fd_okved2`, `sme_ie_debt_activity`, `sme_new_loans_subj_f`, `sme_new_loans_subj_i`, `structure_by_benchmark_interest_rate_type` | EO → OR. Distinguish day-specific and rolling assets, balances and issuance. Preserve industry, activity and geography. Specific agricultural calculations have narrower inputs. |
| S03 | `cbr/exchange-rates` | 1 | `cbr.exchange_rates.exchange_rate` | EO → OR subject to method. Qualify quotation unit and effective date before arithmetic. |
| S04 | `cbr/external-debt` | 3 | `cbr.external_debt.` + `debt_cur-mat_new`, `debt_maturity`, `debt_new` | EO → OR by layout. Preserve original versus remaining maturity and sector definitions. |
| S05 | `cbr/funding` | 9 | `cbr.funding.` + `budget_all`, `dep_corp`, `dep_entrepreneur`, `dep_ind`, `dep_ind_no_escrow`, `escrow_accounts`, `funds_all`, `funds_clients`, `funds_org` | EO → OR. Keep client perimeter and escrow inclusion explicit. A wide total and its subset overlap. |
| S06 | `cbr/household-finance` | 2 | `cbr.household_finance.` + `households_bm`, `households_om` | EO → OR by layout. Bind the actual measure and units before cross-table comparisons. |
| S07 | `cbr/household-lending` | 11 | `cbr.household_lending.` + `mortgage_debt`, `mortgage_debt_ind`, `mortgage_full`, `mortgage_ihc`, `mortgage_new_loans`, `mortgage_quantity`, `mortgage_scpa_debt`, `mortgage_scpa_full`, `mortgage_scpa_new_loans`, `mortgage_scpa_quantity`, `new_loans_ind` | EO → OR. The identifier alone can mislead about the economic perimeter. Separate counts, new flows and outstanding amounts. |
| S08 | `cbr/monetary-statistics` | 6 | `cbr.monetary_statistics.` + `annex_survey_dc`, `balance_odc`, `monetary_agg`, `survey_cb`, `survey_dc_new`, `survey_odc` | EO → OR. Bind sector, consolidation, stock date and aggregation rules before combining surveys. |
| S09 | `cbr/project-finance` | 1 | `cbr.project_finance.escrow` | EO → OR → RR or RW. Preserve issue-specific escrow layout, history selection and metric-specific period rule. |
| S10 | `cbr/reporting-forms` | 8 | `cbr.reporting_forms.` + `f101`, `f102`, `f123`, `f134`, `f135`, `f802`, `f803`, `f805` | EO or ET, OT → TR. Raw DBF extraction can also contribute to OR. The eight analytical series constrain interpretation separately from physical discovery. |
| S11 | `cbr/securities` | 1 | `cbr.securities.debt_securities` | EO → OR when qualified. Keep security category, issuer perimeter and measure basis. |
| S12 | `cbr/service-network` | 2 | `cbr.service_network.` + `bank_offices`, `territorial_offices` | ER by default for bank captures, EO available. Territorial releases enter EO → OR. Scope and dating differ. |
| S13 | `fns/sme` | 1 | `fns.sme` | EO → OR JSON → counters. Register date and geography are required for use. A regional product exists. |
| S14 | `fns/1yur` | 1 | `fns.1yur` | EO → OR workbook or archive → legal-entities. Only the reviewed part and layouts qualify. |
| S15 | `frank_rg/express` | 5 | `frg.express.` + `issuance`, `issuance_cards`, `issuance_weekly`, `passives`, `portfolios` | Local EO. Weekly and dated selection need different period evidence. No general built-in numerical admission. |
| S16 | `frank_rg/rbm` | 3 | `frg.rbm.` + `portfolios_q`, `volumes_cards_q`, `volumes_q` | Local EO. Quarterly filename recognition cannot certify flow accumulation or units. |
| S17 | `frank_rg/regional` | 5 | `frg.regional.` + `issuance`, `issuance_cards`, `issuance_mortgage`, `portfolios`, `portfolios_mortgage` | Local EO. Region labels must be interpreted from a reviewed delivered workbook before RU. |
| S18 | `frank_rg/special` | 1 | `frg.special.mortgage_refinancing` | Local EO. A recognized report family supplies insufficient evidence for a refinancing series of observations. |
| S19 | `minfin/fedbud` | 3 | `minfin.fedbud.annex3.` + `monthly`, `quarterly`, `annual` | EO → OR. Pin annex 3, reporting boundary and cumulative basis before period conversion. |
| S20 | `minfin/conbud` | 3 | `minfin.conbud.` + `monthly`, `quarterly`, `annual` | EO → OR. Pin annex 8. Consolidation prevents naive addition to federal figures. |
| S21 | `minfin/subbud` | 3 | `minfin.subbud.` + `monthly`, `quarterly`, `annual` | EO → OR. Pin annex 6 and the territorial perimeter of the selected budget. |
| S22 | `minfin/nwf` | 4 | `minfin.nwf.` + `flows`, `volume`, `preferred_shares`, `veb_deposits` | EO → OR subject to layout. Workbook and three reports have different semantics. A DOC may require conversion and explicit anchors. |
| S23 | `rosstat/socioeconomic-russia` | 0 | Feed only | EO at publication scope. A PDF or annex can be addressable before any reviewed numerical series exists. |
| S24 | `rosstat/socioeconomic-regions` | 1 | `rosstat.socioeconomic_regions.industrial_production` | EO → OR for selected archive content. Industrial index support is limited to reviewed editions and comparison bases. |
| S25 | `rosstat/short-term-indicators` | 1 | `rosstat.short_term_indicators` | EO → OR or OW through the monthly view. Historical attachments do not inherit main-workbook applicability. |
| S26 | `rosstat/population-municipalities` | 2 | `rosstat.` + `population_municipalities`, `population_operational` | EO → OR for the managed pair. Distinct slots for bulletin and estimate. Regional RW and scoped RU consume qualified members. |

The physical reporting-form feed also accepts a correctly formed asset such as `form-0409099`. It adds neither a ninth reviewed form series nor a numerical model. Conversely, both population series share one collection. Selecting by collection alone collapses distinctions that the year-specific choice needs.

### 7.3 Which transition families actually need publisher work?

| ID | CBR | FNS | Frank RG | Minfin | Rosstat |
|---|---|---|---|---|---|
| EE, EO | Fixed pages, dated and rolling indices, supplied files | Register or archive identity, supplied or permitted remote | Delivered inventory and local material | Rolling attachments and document identity | Monthly and annual families and asset selection |
| ET, OT, TR | Managed DBF pair with strict analytical re-entry | No standard retained T converter established | No standard retained T converter established | DOC conversion exists within processing, retained T needs a contract | Physical decoding inside extraction, no general persisted T promise |
| ER | Bank-office wide capture is a declared default | JSON direct processing possible as a composition under an admitted method | An identity match cannot authorize numerical records | Only after method-specific interpretation | Direct paired values from supplied material exist, managed paired output requires O |
| OR, RR | Form fields, time histories, territories and layout-specific tables | Register stocks and Part I histories | Reviewed cell mappings required for numerical use | Cumulative budget and fund quantities | Two population members, KEP2 and limited industrial releases |
| RU | Wide-office adapter or suitable observation tables plus model | Qualified table and explicit measures and entities | Requires eligible numerical records first | Preserve period basis, currency and quantity | Regional correspondence exists, municipal mapping remains separate |
| RW, OW, TW | Forms, escrow, industry and other bounded products | Regional representations | File delivery has no analytical product requirement | Budget and fund views | Monthly product, regional inputs, scope-specific projections |
| UU, UW | Common adapter and model needed | Same, with stock/event distinction | Depends on earlier qualification | Same, with explicit scale and calendar | Same, with population and index basis preserved |

For all five domains, OO requires exact identifiable members, TT requires preservation rules, and WW requires an approved product transformation. EU, EW, OU and TU compose the preceding duties. The ten reverse exclusions apply across domains. Outgoing file operations share infrastructure and receive their membership and companion requirements from the selected result. A domain-specific ZIP implementation would add no economic meaning.

### 7.4 Coverage is a question with parameters

Query by source or product, scope, desired measure, representation and purpose. Return eligible variants and outstanding checks. An unsupported numerical interpretation, missing external file, disallowed network, uninstalled converter, unknown layout and unresolved correspondence are six distinct outcomes. The remedy must match the reason.

For a new series the publisher supplies identity, admissible entrances, issue and asset rules, the physical-to-semantic method, result profiles, retained readers and the limits of coverage. The library then projects all applicable operations. Completeness means that each relevant objective has an executable path or an explicit reason for its absence. It would be misleading to implement every one of the 36 cells for every series.

## 8. Publication cases that discriminate between plausible designs

### 8.1 Form 101 has three data goals, plus independent delivery

Take `cbr.reporting_forms.f101` for 1 April 2026. A publisher archive can contain several DBFs. One logical request can require any subset of the following outcomes.

| ID | Order | Eligible starting points | Primary output | What remains independently due |
|---|---|---|---|---|
| B1 | Keep the publication | Exact saved O or reachable E | Original archive reference | An existing T pair cannot satisfy B1 |
| B2 | Convert to technical CSV | Qualified T pair, O or E | CSV for every selected DBF | Matching preservation companion for each CSV, even if hidden from the default list |
| B3 | Interpret the form | Eligible R, analytically complete T, O or reachable E | `form-observations` | Field, issue, layout and value checks. Some routes can require a new T build. |
| B4 | Calculate a financial indicator | Qualified observations plus a reviewed model for the exact form | Derived value and assessment | Formula authority, scope and units |
| B5 | Give me the B2 files as a ZIP | Selected committed B2 members | Temporary handoff | No publication, integration or additional archive retention |

In `sdk/space/acquisition/dbf.py`, conversion verification accounts for the policy on deleted rows. The analytical reader subsequently requires physical row count, exported row count and CSV row count to agree, together with strict decoding, exact field definitions, deleted ordinals, source and CSV identity and compatible issue and asset. If 100 physical rows contain three deleted rows, a policy excluding them can produce a valid 97-row export. That pair satisfies B2 for that policy. It cannot satisfy B3 through this reader. Rebuild under full preservation from O, or report the missing input. Never infer the missing rows.

The test for analytical readables in `test_series` expects the physical ordinal of the surviving record and the token `0001.20`. Numerical equality to 1.2 is weaker than preservation of the publisher representation. A second example is the independent treatment of forms 134 and 803. Published fields can be available while the corresponding financial model declares `mode='unsupported'`. A good discovery result offers the fields and explains why it cannot calculate the model.

The preparation of B3 should prefer eligible R under the proposed model. The observed general series resolver has specialized reuse paths and does not provide universal reuse of arbitrary prior R. This distinction matters when comparing a proposed plan with the behavior of the present library.

### 8.2 A coverage grid can look complete from both margins

Suppose forms 101 and 123 are required for April and May. An inventory containing two valid issues has the following shape.

| ID | 1 April | 1 May | Confirmed |
|---|---|---|---:|
| F101 | Present | Missing | 1 of 2 |
| F123 | Missing | Present | 1 of 2 |
| All | 1 of 2 | 1 of 2 | 2 of 4 |

Both form names and both dates occur. Coverage is still 50% of the four declared pairs. `test_dbf_reuse` specifies this diagonal case. Its other cases distinguish quarterly expectations for 102 and 802 from an open inventory for 803. Calculate a percentage only when the denominator is known. A partial set of verified results can be delivered explicitly without relabelling it complete.

### 8.3 Office captures expose a gap between permission and reach

The bank-by-territory page is a live source. A capture at `2026-10-12T23:11:12Z` belongs to 13 October under the capture clock at UTC+03. The publisher's official reference day may be 1 October. These three coordinates answer different questions. A replay of accepted wide records checks table identity, row count and observation receipt. It cannot establish that the original HTML has been retained.

A specific static counterexample follows from the present decision rules. With no supplied or retained input, network permitted and a past capture instant requested, the general availability rule can propose `fetch`. The bank-office descriptor resolves to `fixed_url`. This follows from `Policy.needs_remote` and `resolve` in `sdk/space/planning/resolution.py`, the office page declaration and `_download` in `sdk/space/acquisition/sources.py`. The download path refuses a specified historical issue for a live endpoint. The plan should instead explain that the requested past capture needs a retained occurrence or a dated local delivery. Fetching today's page would change the question.

The intake paths also deserve a common time rule. `select_capture` requires an observation instant for an undated manual file, while `source` can fall back to the current time for supplied material without an instant. Require explicit evidence for a historical capture. A fresh observation made by the application can use the clock it actually observed.

Make historical reach a predicate on the source variant. Examples include a live capture only, a dated issue identified by an index, a rolling replacement, a closed archive and an externally delivered item. Record the time at which a supplied file was received separately from any evidence of when its content was originally observed.

### 8.4 Rosstat population, 2012–2025

The paired route recognizes thirteen bulletin layouts for 2012–2024 and six operational layouts for 2020–2025. The intersection contains five years. A narrower single-dataset workbook method covers 2022–2024. The descriptive `historical_layouts` text in the domain still starts the bulletin series in 2019. The extraction layout map begins in 2012. A capability report should be generated from the applicable method, issue map and named output. An inconsistency check should flag the stale description.

| ID | Publication group | How the same two R roles are obtained | What the year does and does not identify |
|---|---|---|---|
| P12 | 2012 bulletin | Project regional and municipal rows from one municipal workbook in an archive | One physical origin may support two logical projections |
| P13 | 2013–2017 bulletins | Bind the historical municipal member and balance sheets for regional closing stocks | Subject counts and availability of codes vary. Regional and municipal subject sets can differ. |
| P18 | 2018–2021 bulletins | Bind separate regional and municipal archive members under reviewed sheet rules | Regional averages concern the previous calendar year |
| P22 | 2022–2024 bulletins | Select the two appropriate sheets from the workbook | Layout, first data row and availability of codes still vary |
| P20 | 2020–2025 operational estimates | Derive the subject projection and the complete hierarchy from the same sheet | January stock, with no automatic annual mean |

The counts below follow from the layouts **assuming one eligible complete release per listed channel and issue**. Actual availability depends on the selected inventory.

| ID | Exact objective | Accepted issues under that assumption | Consequence |
|---|---|---:|---|
| Y1 | Strict `rosstat.population_municipalities` for 2012–2025 | 13 of 14 | 26 members possible. The 2025 bulletin lacks an admitted layout. An estimate cannot silently fill it. |
| Y2 | One preferred population release per year, explicit fallback allowed | 14 of 14 | 13 bulletins and the 2025 estimate give 14 pairs and 28 members. |
| Y3 | Preserve all supported channel issues | 19 | 38 members with both channels kept in each overlap year. Revisions would add more occurrences. |
| Y4 | Read only regional January counts from Y2 | 14 projections | 14 regional members read or offered, backed by 14 accepted pairs. |
| Y5 | Return prior-year regional means from eligible bulletins | 7 measurement years | Bulletin issues 2018–2024 cover means for 2017–2023. A stock is no substitute. |

Prefer the bulletin within the authorized family after applying the publisher cutoff and the local knowledge cutoff. An eligible bulletin whose records are missing triggers paired extraction. An ambiguous higher-priority revision, missing time evidence under a cutoff, or an unsupported chosen layout calls for an explicit restriction. Automatic fallback is appropriate only where the family policy permits it and absence under that policy is established. An explicit revision choice must match its actual digest. A pinned result reopens its recorded members instead of rerunning precedence rules.

The current selector iterates the discovered years when no issue set is supplied. For a completeness claim over 2012–2025, construct the fourteen expected years independently. The paired managed writer checks the parent content and captures both members under one source revision and build. Its basis includes the method label and channel-year layout identifier. A change to interpretation logic can leave that identifier unchanged. Include the effective method identity and semantic parameters in the eligibility decision.

A practical separation concerns `source_path`. The encoding method constructs a collection-relative name even on direct invocation. The reader validates that logical name. Treat it as naming evidence. The fact that material resides in a particular storage location should come from the retained reference. The long-term contract should identify channel, asset, source content and member coordinates independently of collection naming.

### 8.5 Four additional domain tests

| ID | Case | Decision that protects the result |
|---|---|---|
| X1 | FNS SME JSON and legal-entity tables | Obtain the register issue from the JSON. For legal entities distinguish Part I from similar material and preserve stocks separately from event counts. A difference of stocks can include exits and corrections. It cannot be labelled registrations. |
| X2 | Minfin accumulated budget inputs | Match budget level, unit, year, scope and revision basis. January–March less January–February yields March only when those bases agree. Do not difference across the January reset or subtract incompatible revisions. Treat fund stock and fund flow separately. |
| X3 | Delivered Frank RG books | Preserve recognized weekly, quarterly or dated originals, allow selection and delivery, and report missing reviewed cell rules for interpretation. Adding a parser for a workbook format cannot by itself close the scientific gap. |
| X4 | Rosstat KEP2 and industrial indices | One monthly KEP2 view can support CSV or XLSX, or both when ordered. The regional industrial method recognizes June and August 2026 issues. Monthly year-on-year and cumulative comparisons can share January dates and still represent different measures. |

At the current managed boundary, the simple refresh product path requires one representation profile. The KEP2 product has two. Its specialized scenario prepares a shared view and evaluates requested representations. This is a useful basis for generalizing output groups without forcing every product through an inappropriate single-format path.

## 9. Integration and the office-density calculation

### 9.1 What a common space must preserve

A record describes the source's statement. Integration asks whether one or more statements concern the same economic coordinate. The proposed public integration operation should accept exact eligible members, an explicit model, dated mappings and dictionaries as required by the intended use, and a policy on gaps. Return the snapshot identity, observations, eligible facts, unmapped contributions, conflicts and their evidence as separately addressable results. A large snapshot can expose bounded readers for these sets.

The current Universe already distinguishes these outcomes. In the assertions for `test_universe`, two agreeing source rows can support one fact. In a conflicting case there is no eligible fact at that coordinate. A separate wide-office example expands two input rows to eight observations, all unmapped in the absence of the required model. Installing reference editions alone cannot choose the correspondence.

The synthetic population test in `test_population_consumers` makes the point quantitatively.

| ID | Input to the regional model | Observations | Facts | Unmapped | Strict outcome |
|---|---|---:|---:|---:|---|
| U1 | Regional member only | 87 × 6 = 522 | 522 | 0 | Accepted |
| U2 | Both members, diagnostic integration | 522 + 90 × 3 = 792 | 522 | 270 | A strict request over the same pair is refused |

These counts describe synthetic test cases. They also show why a single “percent processed” is ambiguous. A complete release, a fully read input, an exhaustive mapping and a sufficiently covered product each have different denominators. For U, count participating observations separately from distinct fact coordinates. Two agreeing observations can produce one fact, so subtracting the number of facts from the number of observations cannot measure unmapped rows.

`operation.observations.align` applies correspondences to a dataset. `operation.dataset.ingest` invokes an admitted writer. The managed `universe.integrate` freezes records, resolves reference editions and commits a snapshot. Preserve the differences. The proposed `operation.universe.integrate` should expose the existing integration semantics to standard planning and result handling. An implementation should share one integration engine.

### 9.2 Define the quantity before selecting an input

**Proposed indicator.** For a reporting territory and its exact perimeter, measure stationary banking offices per 100,000 permanent residents as of 1 January of year Y. This is a new analytical objective. Offering total service points including mobile facilities would require a separately named measure.

| ID | Input | Eligibility |
|---|---|---|
| N | `cbr.service_network.territorial_offices` | One dated sector observation per required component and reporting perimeter. The bank-by-territory capture is a different scope and clock. |
| D | Selected population `regions` | Published total permanent population in persons for the same January instant and reporting perimeter. Require an admissible value status and a strictly positive denominator. |
| K | Dated territory correspondence | One unambiguous common territorial row, applicable on the source date. Distinguish an inclusive parent, an exclusive remainder and each autonomous area. |
| M | Method and reference evidence | Approved component list, period convention, source revisions, units, scale, intended use and cross-source comparability decision. |

For a date before 1 April 2022, the examined office method includes headquarters, branches, additional offices, operating cash desks outside the cash unit, credit and cash offices, and operating offices. From 1 April 2022 it uses the first three. Mobile facilities are separate, with a distinction at 1 October 2023 between mobile cash points and mobile offices. Apply the rule effective on the source date. Never add a published total to its own components. Missing or suppressed components leave a gap.

The region should match the same perimeter on both sides. A Tyumen total including its autonomous areas cannot be joined to a population excluding them. The same issue arises for Arkhangelsk. A subject name or code alone may admit more than one reporting row. An ambiguous join has no defensible ratio. The territorial crosswalk used for that decision belongs in the evidence of the result.

### 9.3 Two complete ways to obtain the same operands

| ID | Direct source route | Integrated route |
|---|---|---|
| Q1 | Select R office components, R regional population and the effective correspondence. | Select a single pinned U slice containing both quantities with compatible contributor evidence. |
| Q2 | Enforce exact dates, one numerator and denominator per perimeter, component method and unit scales. | Verify that integration applied the same decisions and retained the required statuses and granularity. |
| Q3 | Register a common comparison method that justifies the match while preserving both source methods. | Verify model, references, method, cutoff, revisions and unresolved status against the request. |
| Q4 | Calculate on matched operands. Keep unmatched coordinates as named findings. | Calculate only where the same eligibility holds. If the slice lost needed distinctions, choose another allowed route or report the gap. |

The existing `calculate_ratio` method in `shared/data/datasets/calculations.py` checks unique denominators and matching grain. A missing match is an error at that boundary. A zero denominator produces an undefined result. A typed ratio signature can declare distinct units, scales, quantity kinds and a multiplier. Applicability still checks subject, perimeter, time, methodology and reference identities. Office counts and resident counts therefore require a reviewed common comparison method. Preserve the native method identities. Copying an identifier from one side to the other solely to pass equality checks would fabricate comparability.

For a partial regional product, qualify and partition the pairs **before** calling the calculation. Keep rejected coordinates in coverage evidence. A strict complete request must fail its completeness check when any required pair is absent. Rounding occurs only in the presentation.

### 9.4 Numerical example and a falsifiable equivalence test

The formula is `100000 × stationary offices / permanent residents` with counts normalized to offices and persons. The following invented territories are disjoint and measured on the same day.

| ID | Offices | Residents | Offices per 100,000 | Interpretation |
|---|---:|---:|---:|---|
| A | 30 | 150,000 | 20 | Valid |
| B | 10 | 50,000 | 20 | Valid |
| C | 20 | 200,000 | 10 | Valid |
| ABC | 60 | 400,000 | 15 | Ratio of totals. The unweighted mean of the three rates would be 16.67. |
| D | 0 | 50,000 | 0 | Reported zero is a value |
| E | Unknown | 50,000 | — | Missing numerator |
| F | 3 | 0 | — | Undefined denominator, investigate the perimeter |

The two routes are equivalent for this purpose only if the coordinate set, accepted values, scales, statuses, eligibility, missingness, effective methods and underlying contributors agree. The execution traces can legitimately differ. A global promise of equivalence based on identical rendered numbers would be too strong.

A concrete stress case is a token such as `4**` for territory A and a valid integer for territory B in the same component column. The territorial source projection checks the entire column and can exclude it on one unrecognized token. The wide regional reader records a cell-level parse error and can preserve the neighboring value. Compare `territorial_observations` with `_count` and `_sector_wide`. This code-level divergence matters if those routes are offered as substitutes. Choose a common loss policy or expose distinct applicability. For the proposed density measure, preserve valid neighboring cells where the header and row identity are certain and flag the affected coordinate. Reject a structurally ambiguous column as a whole.

### 9.5 Where the result can go

| ID | User objective | Outcome and persistence |
|---|---|---|
| C1 | Inspect the ratios in a notebook | Return a typed dataset with values, gaps and evidence. No automatic U or W write. |
| C2 | Use the result as an operand | Supply the typed result to another approved calculation for the duration of its consumption. |
| C3 | Build a reusable integrated series | Commit derived facts to U under a separate method and parent snapshot. Preserve status as derived. |
| C4 | Produce a regional analytical book | Add a named product profile and its coverage, display calendar and limitations. Retain the requested W edition. |
| C5 | Download the book | Deliver the chosen members directly or as a temporary ZIP. Retrying delivery reuses that edition. |

In the active regional period catalog, the default `ru-macro` and the `ru-core` profiles exclude all office series from acquisition, expectations and publication. A separate pilot uses offices, escrow and SME inputs. Presence of an office processor in the code does not add this ratio to either ordinary profile. For the existing regional population scope, six January observations for 2020–2025 correspond to the displayed December closes of 2019–2024. Keep the actual January date and avoid spreading the point value over twelve months.

### 9.6 Forecasts and reconstructed values need their own authority

A forecast uses a historical cutoff, selected facts, assumptions, scenario, horizon and model. The current forecast workspace has its own draft, validation, revision and export lifecycle. It is not automatically a UU operation. A future U integration would need separate coordinates for scenario, forecast origin, horizon, method and revision. Keep reported, reconstructed, estimated and forecast values distinguishable. A sealed forecast workbook can be a W product, and downloading it adds no new forecast revision.

The same applies to constraint-based restoration. A certified range, an exact inference under assumptions and a publisher-supplied value can occupy the same economic coordinate but support different uses. A downstream formula must state which kinds are admissible. A result returned only to an analyst needs no invented R directory for inferred data.

## 10. Building a plan from an objective

### 10.1 Freeze the question before looking at availability

Separate the static catalog of possible transitions, a decision over a particular inventory and the eventual execution record. The catalog can contain cycles such as TT, RR and WW. An executable plan can be finite and acyclic between named occurrences. The trace then records what happened, including failed attempts and effects with an uncertain outcome. Treating the three as one graph would confuse possibility with evidence.

| ID | Input to planning | Example |
|---|---|---|
| G01 | Target, source family or specific series | Preferred annual population family versus bulletin only |
| G02 | Scope and expected coordinates | Fourteen January dates, regional members only, selected reporting perimeters |
| G03 | Result and proof | R table, accepted paired release behind each table, permitted quality statuses |
| G04 | Clock and choice | Knowledge time, publisher cutoff, explicit revision or pinned snapshot, precedence and coverage policy |
| G05 | Permitted work | Local only, network by source, provider access, maximum cost, no acquisition or no unrequested writes |
| G06 | Effects | Return, retain, integrate, publish, offer individual files, or offer one temporary archive |
| G07 | Independence | Required goals versus optional goals, all-or-nothing groups, eligible subsets, companion policy and requested confirmation |

Define the expected set before counting what was found. A goal can refer to an explicitly enumerated set, a calendar justified by the source, or an observed open set. Unknown coverage is meaningful for the last case. Absence of discovered issues never proves that the expected set was empty.

### 10.2 Search backwards by obligation and validate forwards

| Step | Decision | Evidence or refusal produced |
|---|---|---|
| 01 | Normalize the request, separate data goals and delivery goals, freeze policy and identify an expectation for each. | A stable request with independent success tests. |
| 02 | Bind eligible domain alternatives, source reach, method, layout and profile. | Reasons such as excluded profile, unreviewed issue or insufficient source evidence. |
| 03 | Inspect the inventory and permitted external observations at the chosen cut. | Exact local candidates, missing members, conflicts, restorable bytes and open questions. |
| 04 | Resolve precedence over eligible occurrences before comparing work costs. | Selected revision, justified fallback or a named conflict. |
| 05 | For each unsatisfied output group enumerate complete producer variants and prove every required input recursively. | Candidate plans with all prerequisites, auxiliary inputs, effects and still-deferred checks. |
| 06 | Eliminate prohibited or scientifically inadequate candidates. Compare feasible plans for the whole request. | A selected plan, a supported partial plan or the smallest reported blockers. |
| 07 | Merge equivalent pure work. Bind each consumer to exact values, coverage and independently owed effects. | A finite graph with fan-out, joins, cancellation boundaries and explicit publication gates. |
| 08 | Recheck inputs at consumption and destinations at commitment. Validate the selected recipe and actual output groups. | Confirmed results, changed-input decision, refused output or need for reconciliation. |
| 09 | Settle every goal independently and preserve the decision record. | Stable result selection, reasons, lineage, committed effects and possible retries. |

**Termination.** Track active requests by target, required claim, scope, revision basis, qualification and output policy. Refuse a recursive branch that revisits the same unresolved requirement without a stricter bound or a demonstrable change. An RR step must reduce unresolved parts, select a finite subset or produce a different required partition. Repeated numerical inference belongs to an explicitly bounded convergence method. Limit candidate count, depth, fan-out and bytes. Report search exhaustion separately from proven unavailability.

**Choice.** Apply hard constraints first. Honor pins, domain precedence, revisions, accepted quality, allowed effects and coverage before optimizing time or disk use. Among semantically equivalent plans prefer reuse of verified results, then bounded local recovery or computation, then permitted retrieval as justified by cost. A policy requiring current validation can override local reuse. Stable tie-breaking is appropriate for equivalent plans. Different substantive answers require an explicit selection rule or a reported ambiguity.

**Shared cost.** Suppose three outputs can each be produced with four units of separate work or by one shared decode costing six units plus one per output. Independent choices cost twelve. The shared plan costs nine. For one output the separate plan costs four against seven. This illustrative arithmetic explains why costs should be compared after finding shared prerequisites. It provides no measured runtime guarantee. A bounded planner should disclose when its search used a heuristic.

### 10.3 A complete mixed plan for 2012–2025

Assume a family-level goal with authorized operational fallback, both members retained per selected year, valid layouts, one accepted issue per chosen channel and the hypothetical inventory below. This example uses an invented inventory to illustrate planning decisions.

| ID | Years | Observed condition | Proposed action | Closing evidence |
|---|---|---|---|---|
| H1 | 2012–2017 | Six accepted originals only | Extract six pairs from the relevant historical layouts | Six complete releases, twelve members |
| H2 | 2018–2021 | Four current, compatible pairs | Verify eligibility and reuse them | Four releases, eight existing members, zero new decodes |
| H3 | 2022–2023 | Two pairs with an obsolete interpretation and usable originals | Rebuild two pairs and preserve former keys | Two new builds, four members |
| H4 | 2024 | Operational pair ready, eligible bulletin original present | Select the bulletin and extract its pair | One bulletin pair, estimate remains addressable |
| H5 | 2025 | No local issue, admitted estimate layout | With default network policy ask for local supply. If permitted and reachable, acquire the estimate and extract. | One pair if supplied, otherwise one explicit gap |

With H5 blocked, compatible local work covers 13 years. Nine pairs require extraction, four can be reused. That gives 26 available members under a policy permitting partial work. A strict preflight promising all years and forbidding partial writes can stop before producing anything. Once H5 becomes eligible the full plan accounts for ten freshly extracted pairs and four reused pairs, or 28 members. A regional-only delivery selects 14 of those members. A later request for the same complete release set as a ZIP requires zero new extractions.

### 10.4 Reuse follows the earliest changed meaning

| ID | Change | Work to retain | Earliest necessary action |
|---|---|---|---|
| R1 | Public filename or root changes | Immutable occurrences, if fully verified | Rebind the projection. Preserve historical identity. |
| R2 | A published path is absent, exact stored bytes survive | Content and qualification | Restore the requested projection. A read-only download can use verified bytes directly if supported. |
| R3 | Visible bytes disagree with the registered identity | Prior verified occurrence, if still available | Report conflict and reconcile. Avoid overwriting a possible manual delivery. |
| R4 | DBF encoding or deletion policy changes | The admitted original | Reconvert affected members and evaluate analytical suitability. |
| R5 | Interpretation changes for one issue family | Compatible O and T | Rebuild affected R and invalidate only dependent results. |
| R6 | Territory mapping changes for a bounded date interval | Source-local rows with unaffected semantics | Re-evaluate the affected alignments, projections and products. Rebuild R only if that mapping contributed to R itself. |
| R7 | Formula or forecast assumption changes | Unaffected source and integrated facts | Recalculate dependent derived values. Preserve historical results. |
| R8 | Workbook layout changes with the same accepted content | Qualified observations and reusable view | Render affected representations and qualify the new edition. |
| R9 | User changes compression or download destination | Every accepted source, record and product member | Repeat only packaging or transfer. |
| R10 | Release slot advanced during work | Sealed candidate, if valid | Re-evaluate the publication precondition. Do not silently overwrite a different edition. |

The reusable identity should include the inputs that influenced the claim, the method and semantic options, the scope and relevant effective references. Keep ambient settings out when they cannot change the value. Preserve distinct reasons for re-reading a source, recomputing a value, reassessing its qualification, committing a missing effect and repeating a delivery. A historical replay uses pinned inputs and results. A reconstruction “as known then” re-evaluates the time-qualified candidate set. Applying today's interpretation to yesterday's inputs is a third, explicitly labelled request.

### 10.5 Shared execution and observations

The current index pool can share neutral index material by locator and let individual source methods perform their own selections. The managed batch dispatches its top-level children in order. Existing action graphs can express parallel work. These facts support sharing without implying that one physical network connection or one response is sufficient for every request.

Under the proposed model a common source observation may serve many consumers under compatible request scope, access, freshness and delivery conditions. Distinct asset bodies, credentials or response variants can require separate requests. Decode identical bytes once only if decoder configuration and limits are compatible. Share the decoded evidence across interpretations without transferring a conclusion from one series to another. Keep a value available until its last authorized consumer has finished. A cancelled download should release its claim on the value while another calculation continues.

Observe the finite logical work and the physical work separately. A common decode completed once can satisfy several dependencies. A journal entry should carry the run, goal, selected variant, input and output keys, branch, decision, status, reason and effect identity as applicable. Preserve which source rows actually influenced a result. Inspection of a rejected alternative is decision evidence. It is not necessarily a contributor to the value.

An external observer or notification consumer reads confirmed events through a bounded delivery mechanism or the journal. Keep user-interface latency outside the result commitment. A failed notification can be retried independently. It affects the run's completion only when notification itself was ordered as a required effect. A notification that a ZIP is ready must respect the actual lifetime of the download handle.

## 11. The result the caller receives and the files the user downloads

### 11.1 Select results by the requested goal

In `sdk/space/contracts.py`, `SpaceResult._file_refs` selects the first nonempty family in the order W, T, R, O. It subsequently filters metadata and markers. Explicit roles and saved batch keys follow separate rules. The form refresh test in `test_series` supplies a concrete combination of T companions and R observations. With both present and no W, the default chooses the technical file. A user who requested interpreted rows has to know which role to ask for a second time.

A change to the sort order cannot solve this. A batch builds `batch_result_keys` from each child's default selection, so flattening can preserve an earlier wrong choice. The proposed remedy is to record, at settlement, the following many-to-many relation.

| ID | Example goal | Actual output port and member | Use in that goal | What a default handoff selects |
|---|---|---|---|---|
| J1 | Convert form 101 | `csv_reference` → technical member T17 | Primary | T17 |
| J2 | Convert form 101 | `evidence_reference` → companion T18 | Required evidence | T18 only in an explicitly replayable package or evidence request |
| J3 | Interpret form 101 | T17 and T18 as inputs | Intermediate and evidence | Neither by default |
| J4 | Interpret form 101 | `dataset` → `form-observations` R43 | Primary | R43 |
| J5 | Keep exact archive too | `original` → O9 | Primary for retention, separate from the records goal | O9 if selected as a file goal |
| J6 | Check interpretation | Assessment and warnings | Diagnostic, potentially primary for a validation request | Findings through a diagnostic view |

T17, T18, R43 and O9 are illustrative immutable member identifiers. Each relation also needs the particular issue, build, member, confirmed status and order within the goal. The same key can be primary for one request and intermediate for another. Use `supporting` for context the consumer may find useful without treating it as proof. Use `evidence` for material needed to verify a claim. Use `diagnostic` for findings including failed attempts. A single global classification on the file cannot express those relations.

The proposed default file list is the stable ordered union of confirmed primary **file** members for the selected goals. Preserve membership per child even when the bytes are deduplicated. A value-only result can legitimately have no files. A U snapshot has a snapshot handle. A failed operation may have diagnostics and zero primary files. Never fall back to an earlier data role merely to return something.

Store and verify the goal-to-member relation with the immutable snapshot and lineage. Reopen using those bindings. The current generic reopen path restores member selection and verifies the receipt, with special handling for a population assessment. It does not generally reconstruct every in-memory dataset or assessment. A new contract should state which results can be reopened, which require an eligible reader and which expired with their run.

### 11.2 Two explicit download operations

The user can choose separate files or one ZIP **after** the scientific work. Make both operations independently discoverable. Let them share one selector, one validation of frozen membership and one definition of delivery evidence. The following names are proposals.

| ID | Proposed operation | Input and output | Required effect | Forbidden implicit consequence |
|---|---|---|---|---|
| DL1 | `operation.delivery.files` | Frozen selection → one or more exact files or readable handles and member outcomes | Make each requested member available to the selected host or explicit destination | Acquire new source data, recalculate, create a product, move or delete an original |
| DL2 | `operation.delivery.zip` | The same selection, naming and packaging options → one temporary ZIP handle, content identity, size and member list | Assemble, verify, offer and clean up the temporary payload | Commit the ZIP into O, T, R, U, W or a hidden permanent archive store |

A direct transfer and a temporary ZIP share the same logical membership unless the user chooses a different companion policy. Packaging changes how the files travel. The contents of accepted members remain unchanged. Extracting a new subset of **rows**, converting an Excel workbook to CSV, or synthesizing a report requires an upstream transformation followed by delivery. These tasks can form one user request while still recording two distinct results.

```mermaid
flowchart TD
    S["Choose folder, members, run or edition"] --> F["Freeze exact keys, names and scope"]
    F --> V{"Selection verified?"}
    V -->|No| X["Report unavailable or conflicting members"]
    V -->|Yes| M{"Requested form"}
    M -->|Files| D["Offer exact members"]
    M -->|ZIP| Z["Build and verify temporary archive"]
    D --> H["Host consumes payload"]
    Z --> H
    H --> R["Record actual handoff outcome"]
    R --> C["Release handles and temporary storage"]
    Z -->|Failure or cancellation| C
    H -->|Interrupted| C
```

### 11.3 What already works

`DataSpace.folder` freezes visible registered members. A new folder selection sees the new current state. A previously frozen selection can still refer to the old bytes even if a public name is reused. `Folder.select` narrows this set. `DataSpace.read` can return exact bytes for a pinned member. `SpaceResult.files` returns paths and `downloads` currently delegates to it. A path on the execution host is different from confirmation of a user's download.

In `sdk/space/results/export.py`, `DataSpace.export_zip` delegates to a context manager that already implements the essential temporary archive lifecycle. It checks selections against the active space, derives member names, disambiguates colliding revisions, reads verified content, applies limits and provides a `Download` inside a context. It writes `selection.zip` to a temporary directory, with no catalog entry. The host must finish reading before leaving that context. The tests in `test_zip_delivery` cover old and new content under a shared name, cross-folder selection, rejected duplicates, modified files, limits, failure, cancellation and cleanup.

This existing usage illustrates the lifetime boundary. The callback belongs to the calling application and must consume the payload before returning.

```python
def offer_sme_archive(space, send_and_wait):
    selection = space.folder("originals/russia/authorities/fns/sme")
    with space.export_zip(selection) as download:
        return send_and_wait(download.path, download.size, download.sha256)
```

A callback that merely queues the path and returns can leave the downloader with an expired file. A host that needs asynchronous transfer must own a bounded lifetime until it has finished reading, then release the payload. This is a delivery contract. It requires no change to the scientific edition.

### 11.4 What exactly belongs in the selection?

| ID | Selection mode | Required behavior |
|---|---|---|
| S1 | Current folder | Freeze registered visible members at selection time. Respect shallow versus recursive selection. Exclude unadmitted local files and hidden service state. |
| S2 | Explicit members | Validate every member against its originating space and exact key. Distinguish separate revisions sharing a display name. Reject accidental duplicates. |
| S3 | Result of a run | Select requested primary file ports by default under the proposal. Offer intermediates, supporting files, evidence and diagnostics by explicit choice. |
| S4 | Complete edition | Require the product's exact membership, scope and common build. A single workbook remains downloadable as an explicitly named subset. |
| S5 | Portable replay package | Add all required companions, manifest and lineage scope promised by that package. Reject a claim of replayability if evidence is missing. |
| S6 | Integrated result | Require an authorized query of a pinned snapshot, chosen observations or facts, scope and format. The extract may exist for transfer only. |
| S7 | Mixed selection | Freeze eligible members across public roles. Preserve distinguishing relative paths. State that the bundle is a selection unless a complete-edition test has passed. |

The generic current folder selector admits `originals`, `readables`, `records` and `wiki`. It excludes `universe`, `_registry` and `.stratbox`. A future query-based U export should preserve this boundary. Specialized export of a regional run checks three books from one build and can include coverage. The DBF and CBR collection run paths include their verified collection report. Retain these explicit package meanings when giving file and ZIP operations a common selector.

There is a subtle distinction between a run and a selection. For a general run the current ZIP path can iterate the complete `SpaceResult.selection`, while `files()` applies the default result rule. A form run can therefore offer a technical CSV by one interface and a larger set by the other. The target should expose a preview listing exact names, member purposes, size, missing requirements and the identity of the selected edition before the two transport choices diverge.

### 11.5 Three meanings of an archive

| ID | Example | What survives in the hierarchy |
|---|---|---|
| AR1 | A ZIP or RAR was itself the publisher's original form release | Exact O when its retention is requested. Downloading this single archive as a file needs no additional wrapping. |
| AR2 | A user requests ten existing files in one ZIP | The same ten data members and their previous history. The transport archive disappears after handoff or expiry. |
| AR3 | An independently commissioned archival package has a defined scope, preservation obligation and acceptance criteria | Only the explicitly commissioned artifact under its own retention contract. Selecting “download as ZIP” never chooses this case. |

`operation.archive.retain` packs and commits an artifact. `scenario.archive.originals` can acquire and retain a bounded package. `operation.artifact.materialize` delivers a copy of verified content to an explicit destination. `operation.delivery.deliver` concerns an exact product intent and member outcomes. None should be silently substituted for a temporary folder download. Reuse their compatible primitives where useful and preserve the existing temporary exporter.

### 11.6 A download order from beginning to end

Suppose an analyst wants the regional population tables for 2023, 2024 and 2025 in one archive. Six records members underpin the three selected releases. The caller deliberately orders three regional files. A separate complete-release request would select both tables for each year.

| Step | Decision | Visible result |
|---|---|---|
| 1 | Resolve the three preferred releases once and freeze the corresponding regional keys. | Preview three files with the selected channel, issue, build and size. |
| 2 | Offer “files” and “ZIP” against that same selection. | Three byte-identical streams or one temporary archive containing those streams. No other tables. |
| 3 | While the transfer is pending, a new eligible bulletin replaces an earlier estimate in the current view. | The pending handoff still identifies the older selection. A fresh request can show the change. |
| 4 | The user cancels the archive halfway through packaging. | No completed archive is offered. Release the temporary bytes, retain the accepted data and distinguish cancellation from a failed extraction. |
| 5 | The user retries the frozen selection as files. | Reverify and hand off the same three regional members. A request to refresh the selection would instead create a new decision. |

For a combined build-and-download order, compare the state immediately after the build with the state immediately after handoff. The O, T, R, U and W member sets, their current editions and the reference registry must match across those two moments in the absence of independent writers. Transfer evidence may differ. This is a practical test for an accidental persistent ZIP, hidden republishing or a repeated acquisition.

### 11.7 Failures and confirmation

| ID | Event | Decision and recovery |
|---|---|---|
| L1 | The selection changes between preview and handoff | Recheck the frozen keys. Use the originally selected bytes when available. Ask for a new selection if they cannot be verified. |
| L2 | A duplicate name survives relative naming | Disambiguate deterministically with issue, slot, revision and build when justified. If ambiguity remains, reject before transfer. |
| L3 | The selection is empty, crosses a prohibited boundary or exceeds limits | Return a precise reason. Do not silently drop members. |
| L4 | One of several direct file transfers fails | Preserve the outcome of each member. Report partial handoff only under an allowed subset policy. Retry just the outstanding members. |
| L5 | A ZIP member fails to read, or packaging is cancelled | Close all resources, discard the temporary output and record failure. A strict archive is never offered incomplete. |
| L6 | A host takes the stream but provides no final acknowledgement | Record the strongest fact observed, such as offered or consumed by the host. End-user receipt remains unknown. |
| L7 | A user requests the same ZIP again | Repackage the pinned members. Guarantee their exact contents. Promise byte-identical ZIP containers only with a specified deterministic encoder and verified settings. |
| L8 | A process dies while holding temporary storage | Recover or expire abandoned transfer resources under the host's bounded cleanup policy. Do not publish leftovers as data. |

Delivery evidence may include the goal, attempt, immutable member keys, names, sizes, digests, destination class and confirmation state. Keep operational evidence separate from the payload. If a browser offers no proof that a human saved a file, an analyst should see “offered” or “sent to host”. A successful download changes neither the scientific state of the dataset nor the history of the publication.

## 12. Discovery, standard actions and ownership

### 12.1 Keep function and result independently searchable

The user should be able to ask for a kind of work or for a desired form. Use one controlled vocabulary for the discovery interface. Preserve the more specific command stages required for execution. The mapping below is a proposed grouping. A composite can use several stages without exposing every subordinate command as another primary function.

| ID | Discovery function | Relevant command stages | Functional test |
|---|---|---|---|
| D01 | Discovery | `locate`, `inspect` | Which publications, issues and assets could satisfy the selection? |
| D02 | Acquisition | `acquire`, `inspect` | Which identified body or set of bodies was actually obtained? |
| D03 | Conversion | `decode`, `readable` | What accessible representation was produced and what did it preserve? |
| D04 | Extraction | `extract`, `validate` | Which source rows or observations were established? |
| D05 | Integration | `align`, validation and snapshot effects | Which correspondences and facts are accepted, disputed or unmapped? |
| D06 | Calculation | `calculate`, `validate` | What new quantity was derived by what justified rule? |
| D07 | Projection | `prepare`, `render` | Which view, product or representation answers the stated use? |
| D08 | Validation | `inspect`, `validate` and qualified assessments | Which exact claim was checked for which scope? |
| D09 | Persistence | `retain` | Which independently verifiable occurrence survived the call? |
| D10 | Publication | `release` | Which accepted edition became visible under which precondition? |
| D11 | Delivery | `deliver` and any packaging steps | Which inputs were offered or transferred to which class of recipient? |
| D12 | Coordination and maintenance | Graph decisions, `maintain`, `notify` | Which work, recovery or observed event was coordinated? |

Publication deserves a distinct function. A sealed book can be delivered privately without changing a published slot. A release can be published without a download. Notifications concern observed events and should remain separately identifiable even when grouped for navigation.

### 12.2 A physical home for each operation

Use the main independent result to choose a code owner. If the operation is genuinely neutral with respect to the data form, use the function. The following grouping implements the crosswalk in section 6. The counts allocate current definitions to proposed homes, before adding any new ones.

| ID | Proposed area under `actions/operations` | Count | Internal organization and boundary |
|---|---|---:|---|
| O1 | `external` | 1 | Source inspection and selection. Its result tells the caller what can be obtained. |
| O2 | `originals` | 5 | Material acquisition, inspection and exact retention. Acquired values can flow directly into T or R. |
| O3 | `readables` | 1 | Technical conversion and preservation. Add retained reopeners only where a genuine technical product is required. |
| O4 | `records` | 12 | Extraction by carrier or joint table set, assembly, validation and revision selection. |
| O5 | `universe` | 1 | Current alignment responsibility, with snapshot integration and qualified slices proposed as additions. |
| O6 | `wiki` | 9 | Views, members, representations, coverage, edition assembly, publication and domain-independent product orchestration. |
| O7 | `calculations` | 9 | Numerical and time-series methods, adjustment and model-based inference. Reusable from several data forms. |
| O8 | `processing` | 3 | Selective coordination, neutral encoding and writer invocation. |
| O9 | `delivery` | 3 | Explicit retained packaging, exact materialization and product transport. Separate temporary file and ZIP operations are proposed. |

The five acquisition definitions are placed near the claim “identified original material” even when a caller chooses no O persistence. Search by EO, ET or ER should still find the corresponding variants. A workbook decoder remains a command. Rosstat sheet recognition, form economics and regional correspondence rules remain with their domain or reference owner. A class of operations earns a new directory when it has a distinct result and maintenance boundary. No directories for every ordered pair are required.

Keep the standard hierarchy for composition. For instance, a request to refresh the annual population set and deliver its regional tables can combine the existing series-refresh intent with selection and a delivery operation. The user can also invoke delivery alone against last month's saved selection. No new scenario should be required for every possible archive choice.

### 12.3 Turn repeated SDK conditions into declarations

| ID | Present decision split | Proposed single owner | What the SDK should do |
|---|---|---|---|
| A1 | First role, conversion purpose and source-specific branches in normalization and execution | Source binding plus eligible variant and its preservation policy | Resolve once against an inventory, then recheck on write |
| A2 | Source-specific date inference for delivered material, incoming files and network observations | Domain issue and temporal-reach contract | Supply the channel, actual clocks and provenance |
| A3 | Hard-coded record table names, special wide-office and population readers | Named R profiles with producers, validators, readers and permitted projections | Dispatch by profile and verify the referenced member |
| A4 | Special handling for population release, DBF companions and workbook bundles | General output groups plus domain-specific content checks | Commit and reopen the same group under one scope |
| A5 | Separate managed integration entry | Standard operation backed by the common-model service | Expose qualified inputs, effect, snapshot and outcomes consistently |
| A6 | Different defaults for paths, result references and ZIP selection | Per-goal result relation and shared file selector | Show one explicit selection and execute the chosen transport |
| A7 | Manually coordinated possible calls, port unions and profile eligibility | One finite set of admissible alternatives for each recipe | Project discovery results from the same alternatives used in preparation |

Generalize only the common decision. A universal selector can require all named members from a single build. Only the source method knows which balance sheet supplies January population. A universal correspondence check can require a unique match. Only a dated geography rule can decide whether a reporting perimeter includes an autonomous area.

### 12.4 Direct invocation, goal planning and download are separate verbs

The present direct interface includes `StrategyBox.invoke`, while managed work includes `DataSpace.prepare`, `preflight` and `run`. The following filters, `build`, family name and delivery operation IDs are proposals.

```python
# Proposed discovery. No source body or output is written.
variants = box.discover(
    kind="operation",
    input_role="originals",
    output_role="records",
    target="rosstat.population_municipalities",
    issue="2024",
)

# Proposed objective. The family policy is explicit.
annual = space.build(
    target="rosstat.population",
    channels=("bulletin", "operational"),
    precedence="bulletin_first",
    years=range(2012, 2026),
    output="records",
    primary=("regions",),
    retain="complete_release",
    network="offline",
)

# Proposed delivery. Reuse an exact selection without reopening discovery.
selection = annual.select(purpose="primary", confirmed_only=True)
with space.offer("operation.delivery.zip", selection=selection) as payload:
    send_and_wait(payload)
```

A direct request fixes the operation and narrows eligible alternatives. The planner can still bind the right accepted entrance. A goal request fixes the output and allows the planner to choose a method within the declared policy. A delivery-only request fixes accepted members and permits no data construction. If a user orders both build and delivery, represent them as two linked goals with independently reportable outcomes.

### 12.5 What a machine client must be able to ask

| ID | Query | Minimum useful response |
|---|---|---|
| Q1 | What can produce R from O? | Each relevant operation, variant, required companions, domain scope, possible outputs and checks. Distinguish a direct variant from a composed route. |
| Q2 | Can I obtain 2025 population for the bulletin series? | No reviewed 2025 bulletin layout in the examined catalog. Offer the operational series as a distinct alternative subject to authorization. |
| Q3 | What can I compute offline now? | Eligible local inputs, blocked dependencies, scope, limitations, and the absence of planned network effects. |
| Q4 | What changes if I choose ZIP? | Same frozen logical selection, proposed paths, size bounds, packaging, expiry and confirmation. No new data edition. |
| Q5 | Why was an existing result rejected? | An exact reason, such as a different loss policy, missing companion, stale interpretation, wrong perimeter or insufficient coverage. |
| Q6 | Which outputs were actually delivered? | Confirmed selection, transfer status, uncertainty, outstanding members and safe retry scope. |

A future desktop-owned MCP interface can project these same questions. A notebook, desktop and machine client should see the same applicable variants and result identities under the same policy. Discovery should describe privileged or unavailable actions as such. A planning request does not authorize network access, publication, export or transfer beyond the specified policy.

## 13. Acceptance criteria and priorities

### 13.1 Establish meaning before relocating definitions

| Priority | Functional package | Completion criterion |
|---|---|---|
| P0.1 | Goal, result and transfer selection | Form extraction, technical conversion, source preservation and delivery select the correct outputs in a single run, batch and reopened result. |
| P0.2 | Temporary delivery as standard operations | Direct files and ZIP consume one verified selection, have separate handoff evidence and leave the data hierarchy unchanged. |
| P0.3 | Applicability and reach | Preflight reports unsupported layouts, live-only historical requests, missing providers and excluded product series before unnecessary effects. |
| P1.1 | Operation variants and output groups | Each registered operation declares its functional responsibility and admissible variants or an explicit control or effect purpose. All variants agree with their executable alternatives. |
| P1.2 | Domain-owned interpretation and reuse | Each declared series has a precise source entrance and eligibility statement. Changing a domain method invalidates only the affected descendants. |
| P1.3 | Integration and qualified slices | A standard RU operation preserves current evidence, mapping, conflict and strictness behavior. The proposed U reader can supply typed operands. |
| P2.1 | Multi-input goal planning | One requested result can be satisfied by alternative complete plans. Independent coverage, exact selections, cancellation and repeated work remain auditable. |
| P2.2 | Derived model and product availability | Demonstrate the density calculation through two scientifically equivalent paths and identify exactly which profiles expose the result. |
| P2.3 | Reorganize operation definitions | Move definitions according to section 12 after their contracts are explicit. Generate search and matrix views from the same authoritative declarations. |

Verify behavior before moving definitions. Replace duplicate routing decisions at their source to avoid maintaining a second taxonomy.

### 13.2 Acceptance situations for a future implementation

These are prospective acceptance cases. Several extend existing tests. The combined list has not been executed.

| ID | Given and requested | Required observable outcome |
|---|---|---|
| A01 | A supplied workbook and direct population extraction without a root | Both byte outputs, metadata and assessment. No implicit root creation. |
| A02 | A managed population extraction with a broken second header | No newly visible half-release. A prior complete release remains available under its key. |
| A03 | A complete accepted pair and a warm regional query | Verify release identity and consume only regional data. No archive reparse or municipal body read for the calculation. |
| A04 | An estimate pair exists and a preferred eligible bulletin has arrived | Report the bulletin's missing records and build them if permitted. Preserve pinned prior results. |
| A05 | Two different eligible revisions of the same bulletin without a choice | Explicit conflict, no automatic preference by filename or file modification time. |
| A06 | A bulletin-only 2012–2025 request compared with a family-level request | Different expected eligibility for 2025, no concealed substitution. |
| A07 | An observed issue list omits one interior year | Explicit year range detects the gap even if every discovered file was processed. |
| A08 | Form 101 extracted through T with no retained O | R is primary for extraction. Reopening preserves that decision. An independent original request remains open. |
| A09 | Conversion omitted deleted rows and the next step requires physical order | Export remains valid for its declared use. Analytical re-entry is refused or recomputed from a superior input. |
| A10 | A DBF companion is replaced by one from another issue | Verify and refuse the pair before interpreting or committing R. |
| A11 | Two forms across two dates on the diagonal | Two of four pairs, precise missing coordinates, no inference from the margins. |
| A12 | Historical bank-office capture absent with a live-only endpoint | Report local history required. No current fetch masquerading as historical recovery. |
| A13 | Register date differs from requested date or stock and events share a name | Refuse conflicting identity or use the correctly typed quantity. No synthetic registrations. |
| A14 | Delivered report recognized with no reviewed cell mapping | Preserve and offer O. The numerical route explains the absent mapping. |
| A15 | A DOC is identified but a converter or semantic anchor is missing | Identify the correct missing dependency. Preserve any independently requested O. |
| A16 | A form has field interpretation but an unsupported financial model | Offer fields. Withhold the unsupported financial calculation. |
| A17 | The same coordinate has agreeing contributors, then conflicting values | Preserve all contributions. The disputed coordinate is excluded from accepted facts until resolved. |
| A18 | Strong regional model and unmapped municipal rows | Strict regional subset can succeed. Strict integration of both members fails until mapping is established. |
| A19 | Direct and integrated inputs share values but differ in perimeter or source date | Refuse interchangeability. Identify the conflicting coordinates. |
| A20 | One questionable office token and an unaffected neighboring row | Compare full coordinate and status coverage before treating the two routes as equivalent. |
| A21 | User requests two renderings, only one succeeds | Report one of two confirmed representations. Do not treat a general format alternative as fulfilment of both. |
| A22 | Existing records requested once as files and once in a ZIP | Same selected member keys and bytes. No new data member, edition or reprocessing. |
| A23 | Two revisions share a public name and a third delivery restores older bytes | A new folder view follows current visibility. Frozen transfers retain the original selections and disambiguate names. |
| A24 | User requests a complete regional edition assembled from unrelated builds | Reject the mixed set as an edition. Offer a clearly labelled selection only under a different explicit request. |
| A25 | User cancels packaging or the consuming host raises an error | Close the temporary payload. No durable archive appears and no confirmation is invented. |
| A26 | User requests only a U export | Query the pinned data view. Exclude live database files and internal state from generic downloads. |
| A27 | A shared decode has two consumers and one cancels | Complete the remaining work, with separate logical outcomes and one physical decode when eligible. |
| A28 | An observer stalls or a notification fails | Preserve the committed data, retain the event and track notification independently. |
| A29 | A recipe advertises an output without an allowed producer | Reject the contradictory capability or constrain the search result before any user run. |
| A30 | A plan can re-enter an identical unresolved RR requirement | Stop that branch. Distinguish an exhausted search budget from unsupported work. |
| A31 | A destination changes after preview or a prior transfer is uncertain | Recheck the precondition and reconcile effects before retry. Never manufacture a successful receipt. |
| A32 | A combined processing and download request is reopened after a failed transfer | Reuse the committed data identity and retry only the outstanding transfer. |
| A33 | A supplied population bulletin is requested as managed R with no prior parent | Plan the necessary parent before extraction, or explain the policy conflict. Requesting the output must not bypass a prerequisite of its writer. |

### 13.3 How to judge the design in practice

Measure unnecessary publisher requests per distinct eligible observation, decodes per compatible material, bytes reread for a projection, reuse rejected for a documented reason, unresolved coverage by expected coordinate, effects repeated after confirmed success and orphaned temporary payloads. Compare cold, warm, changed-method, offline and interrupted runs against the same objectives. An apparent speedup achieved by skipping required members or hiding conversion loss fails the functional test.

The decisive experiment is to ask for the same source four ways. Keep it, interpret it, include it in a calculation and download the chosen files. Then change just the transfer format, just the interpretation method and just the common mapping. The first change should affect only delivery. The second should change dependent records and their consumers. The third should leave source-local evidence intact wherever the mapping was not used. If the system can explain these differences by goal, output and evidence, the data hierarchy has become a useful part of the operation model.

## 14. External references and the claims they support

The following standards provide checks on individual conceptual distinctions. The transition classes, source-specific choices, persistence rules and proposed operations are Stratbox research recommendations. They do not imply adoption of a particular interchange format.

| ID | Reference | Specific supporting point |
|---|---|---|
| E1 | [W3C, PROV-DM, entities, activities and derivation](https://www.w3.org/TR/prov-dm/) | A resource used during an activity need not contribute to every output. This supports separating candidates inspected during selection from data that affected a result in section 10. |
| E2 | [W3C, Constraints of the PROV Data Model, constraint 37](https://www.w3.org/TR/2013/REC-prov-constraints-20130430/) | The generation of an entity precedes its use. This supports distinguishing the cyclic catalog of possible transformations from the actual ordering of individual occurrences. |
| E3 | [W3C, The RDF Data Cube Vocabulary, data cube model](https://www.w3.org/TR/vocab-data-cube/) | Dimensions identify observations, while measures and attributes have separate functions. This supports testing grain, time, territory and measurement semantics before the join in section 9. |
| E4 | [W3C, DCAT 3, distribution](https://www.w3.org/TR/vocab-dcat-3/) | A distribution is a representation of a dataset and different representations can vary in format and detail. This supports keeping representation choice distinct from content eligibility and checking loss before substituting a technical export. |
