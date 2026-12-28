# Products, releases, delivery and operations in Stratbox

**RESE-006 · 28 December 2026 · Research · Statistical products, economic workbooks, acceptance, publication, delivery, recovery and client contracts**

**A consumer needs to know which obligations were met, for which edition, and what can still be recovered.** In a local four-book build, removing the last Russian value for one measure reduced the national catalogue from two rows to one. The macro result still said `complete=True`. In a separate publication experiment, two callers saw cancellation. One slot stayed empty and the other acquired an edition. Both observations are explicable once the reader knows the denominator for completeness and the point at which publication takes effect.

This study examines the public core at Git commit `f226b244760c0f9ec6235ed91f906789f9f9b660`, the product obligations of its callers and a November 2026 public workbook release. It separates implementation findings, local execution, inspection of published files, independent calculations and design proposals. Sections 1 and 2 give the operational answer. Sections 3–12 explain the evidence and its limits. Sections 13–15 propose a common model, tests and choices for later consolidation. The recommendations confer no new product guarantees.

## Contents

1. **What a consumer can safely conclude** — Read the principal findings and distinguish an absent obligation from one whose result is unknown.
2. **What to check before repeating work** — Follow the request, computation, confirmation, surviving evidence and safe next action in one matrix.
3. **Which product was requested** — Compare the catalogued products, one-shot exports, managed editions, regional tasks and the economic cascade.
4. **How an edition becomes current** — Follow independent expectations, exact content, qualification, conditional publication and correction.
5. **How far a statistical result can travel** — Compare tax-register observations and office density across raw, retained, integrated and presentation routes.
6. **How the three regional books and four economic books are built** — Locate source selection, statistical decisions, book policy and physical effects.
7. **When a Russian indicator enters or leaves the macro book** — Test zeros, missing values, revisions, contradictory inputs and the denominator for completeness.
8. **What the November release actually delivered** — Reconcile an archived release, the national row selection, a public extension and one printed number.
9. **What workbook checks and installation prove** — Distinguish structural checks, independent semantic evidence and recovery after an interrupted directory change.
10. **How delivery and notification survive failures** — Compare exact member delivery, transfer leases, durable handoff and independent notification outcomes.
11. **What clients can observe and recover** — Compare Python, a clean notebook, Jupyter, hosted Colab, machine clients and plain folders.
12. **Where repeated work costs time and space** — Measure the selected build and derive a conservative recalculation policy.
13. **A proposed common contract for products** — Specify owners, evidence, admission rules, alternatives and extension costs.
14. **How to reproduce or disprove the results** — Recreate the experiments and distinguish executed controls, regressions and unverified environments.
15. **What is ready for consolidation** — Separate findings to retain, claims to narrow and decisions that require further evidence.
16. **External evidence** — Identify the precise platform and modelling claims supported by independent sources.

## 1. What a consumer can safely conclude

### 1.1 The most useful unit of success is a promise about a named result

A user asking for the latest national table may want to inspect a value, distribute an accepted report, replace the current report for a period or establish exactly what a previous recipient received. All four requests can yield a workbook with the same name. Each needs different evidence. Treating every request as a managed release adds work to a simple export. Treating every release as a file write loses the authority to answer questions about correction, supersession and delivery.

| ID | Finding and status | Practical consequence |
|---|---|---|
| F1 | **Observed.** The economic cascade resolved regional observations once. The national stage used their evidence. A standalone national run on the same small selections reproduced the national bytes and audit. | Reuse the resolved observations and their qualifications. A spreadsheet is one projection of those decisions. |
| F2 | **Observed.** A reported zero admitted an otherwise absent series. Replacing it with a gap removed the series while leaving both national outputs complete within their respective layouts. | A complete displayed table can omit a previously promised series. Decide mandatory membership before calculating coverage. |
| F3 | **Observed in public files.** The base national book contained 40 native indicators and 78 drawn from regional evidence. A subsequent external transformation produced 163 indicators. All 12,838 populated base cells survived. Eighty-four of the 118 base rows moved. | Locate a value by meaning and period, then resolve its edition-specific row. Apply the base digest to the base file and the derived digest to the transformed file. |
| F4 | **Observed.** The same economic books were reproducible from separate compatible scenario calls. Two incompatible selections were refused. | The installation check establishes specific agreement between outputs. It does not establish that both were made during one invocation. |
| F5 | **Observed boundary.** A changed workbook alone failed the publication check. A workbook paired with its own matching hash from a different calculation passed when the rest of the caller-supplied record still described the first calculation. | Keep the local helper inside its trusted call chain. Require an independently retained binding or an independent readback if results cross a process or review boundary. |
| F6 | **Observed.** After a simulated lost return from the final rename, the destination contained four correct files. The retry refused that destination. | A failed call may require a read before any write. The expected member list and digests must survive the caller. |
| F7 | **Implemented and exercised.** A managed publication, a regional space commitment, a directory installation and a recipient acknowledgment have separate records. | Use the authority for the requested effect. A path, journal message or run status alone cannot answer all four questions. |
| F8 | **Observed.** A channel failure left a confirmed product delivery intact. A sender crash after a recipient write could be recovered using the original plan even after the visible source collection changed. | Retry the affected operation with its original identity. Preserve confirmed members and keep uncertain writes out of automatic resubmission. |
| F9 | **Observed at scale.** A verified 9,024-row bank table could be read physically. Its typed SDK reopening hit the 10,000-node reference traversal limit. The economic projection accepted the same three retained tables, and 354 national values matched the base release. | Measure the ability to reopen the promised type and profile under real input sizes. Section 14.4 traces the first failure. |
| F10 | **Observed on a full release.** The 488-input standalone and combined national builds agreed byte for byte. The only difference between the four local and archived base files was an explicitly permitted contents-row height. | Declare whether a request requires equivalent data, accepted layout or the exact historical file. |
| F11 | **Proposed.** Keep one small vocabulary for obligations and proofs. Add history, physical confirmation and notification only where requested. | Simple use stays possible from an ordinary records folder. A more demanding consumer can ask for more evidence without specifying another statistical method. |

**Verification scope.** The selected local suite had 866 passes, ten failures, three setup errors and one skip. Section 14 separates the original results from diagnostic controls, including a real corpus comparison and the limit encountered while reopening a typed record. The original failures remain open. The single-publication experiment in Section 14.4 also reproduces a separate scale limitation in a fresh data root.

### 1.2 Four independent questions about scope

**1.2.1 Was the intended population defined?** An explicit set of three monthly inputs has a closed denominator. Discovery of whichever files happen to be present can establish exactly what was scanned. It needs a separate inventory to establish what should have been supplied. A complete scan of an empty directory may be operationally successful and analytically useless.

**1.2.2 What was numerically determined?** A structural zero, a reported zero and a small positive amount displayed as zero differ. A blank may mean an unavailable observation, a suppressed value, an incomplete interval, a population outside the scope or an inapplicable frequency. Only some of these are deficits against a specified obligation.

**1.2.3 What was accepted and by whom?** The scientific method can qualify the number. The product contract can admit a partial table for a named use. A slot owner can refuse to replace a complete edition with it. A recipient may still be entitled to an explicitly identified review copy. Each answer has a different subject.

**1.2.4 What survives now?** A receipt proves an event at a time. The physical object may subsequently disappear, the slot may move, or a later correction may invalidate a use. A request to reproduce the event, restore bytes, recalculate with new facts and rerun a delivery requires four different operations.

### 1.3 The model needed for the next source

Consider a new quarterly series whose first report is late. If national membership follows observed data, the first report changes the layout. If a business requirement promised this series beginning this quarter, its previous absence was already a gap. If the series is a supplementary observation, the additional row can improve the product without changing whether its required portion was complete. The same numeric history admits all three policies. A general system must let the product specify which answer applies and preserve the decision with the release.

## 2. What to check before repeating work

### 2.1 The consumer matrix

The table describes distinct requests. A caller can combine several rows. The confirmation column names the user-visible indication and the evidence required to rely on it. Where evidence lives only in the invoking process, saving it is an explicit caller responsibility. Later sections identify the exact interfaces.

| ID | Requested | Computed or attempted | Visible result and sufficient confirmation | What survives the session | What can safely be repeated |
|---|---|---|---|---|---|
| M01 | Preview an input selection | Eligible materials, profile, dependencies and planned actions | A plan, review summary and decisions under the selected policy | Any saved plan and existing input identities. An ordinary preview may leave control state | Repeat review after the selection or binding changes. Recheck before execution |
| M02 | Calculate a value | Source interpretation, transformation and qualifications | The exact output, coordinate, operands, method and applicable finding | Only retained inputs, outputs and proofs survive by right | Recompute against the same eligible evidence, or identify the changed dependency |
| M03 | Produce an export | Render the chosen representation | Representation bytes plus assessment and format checks | In-memory material for the owner's lifetime, or a separately saved copy | Repeat rendering when content remains qualified. Recheck the new bytes |
| M04 | Retain a file once | Commit immutable material, optionally materialise a named copy | A bound reference and confirmed storage effect for that exact material | Retained bytes under the storage policy and the corresponding receipt if durable | Inspect existing receipt and bytes before repair or materialisation |
| M05 | Build a managed edition | Evaluate expected members, qualify and seal the composition | Accepted edition occurrence and manifest with matching assessment | Canonical accepted state and retained members while their roots remain available | Reopen the accepted edition. Rebuild only if scope, basis or proof requires it |
| M06 | Make a managed edition current | Conditional transition against an observed slot | Publication receipt, generation and exact current reference or historical transition | Canonical transition, relation and history in a persistent profile | Resolve the original intent first. Use a fresh transition for a new decision |
| M07 | Build a regional period product | Assemble a matrix, assess scope and prepare three books plus evidence | Execution and coverage, scope, verified seven-member edition, input snapshot and run receipt | The complete space, including control state, dictionary and data objects | Open the result by run ID, or recover the matching committed edition from its pin |
| M08 | Build the four economic books | Compute the two scenario results | Both roles, a common snapshot, coverage, country ledger bindings, layout and four verified representations | Returned mappings and bytes only, unless the caller keeps them | Repeat the build on a retained selection. An isolated national run can answer an inspection request |
| M09 | Install a local four-book set | Stage, reread and rename a directory | Four returned paths on success. After uncertainty, exact expected names and independent digests at the destination | The four files. The helper leaves audits and ledgers with the caller | Verify a matching destination, stop on conflict, create a fresh destination only for a justified new placement |
| M10 | Deliver a managed edition | Register a finite intent and copy requested members | Delivery receipt with actual member states, required coverage and marker outcome if requested | Registered intent, effects, receipt and any destination objects that remain | Reconcile the uncertain member or marker, then aggregate. Preserve the confirmed prefix |
| M11 | Offer files or ZIP | Assemble a selected payload | Offer descriptor, exact membership and readable chunks for the active lease | Durable member references if selected. Temporary files can expire on close | Recreate an offer from exact durable members. Expired transient material needs fresh production |
| M12 | Obtain acknowledgment from a recipient | Send under agreed preconditions and level | Matching handoff evidence, confirmed names, remaining names and actual level | Durable attempt plan, effect records and recipient evidence according to their respective retention | Query the same recipient and attempt first. Resume only eligible outstanding work |
| M13 | Notify a subscriber | Select committed facts, prepare intents and contact the channel | Per-intent channel outcome and exact acknowledgment if confirmed | Durable outbox and journal only when configured and retained | Reconcile the original intent. A channel failure does not justify a fresh publication |
| M14 | Reopen in another session | Rebind the task and verify retained evidence | Run ID plus matching space, snapshot, member digests and present availability | Complete retained state, or just exported files if those alone were copied | Reopen when state survives. With files alone, make the narrower claim of file inspection |
| M15 | Refresh a consumer's current report | Install the accepted base or a separately defined derivative | Exact consumer release, parent objects, transformation and final hashes | Consumer-specific history and the current set if the host keeps them | Reapply the same transformation to a verified base, then compare the candidate and the current consumer release |

### 2.2 How to read an ambiguous result

A message saying “partial” should immediately identify the missing obligation. Two of three requested observations, two of three required books and two of three recipients are three independent fractions. Combining them into one percentage makes a valid correction decision impossible. The same applies to a reported 100 percent when the denominator was discovered after the computation.

| ID | User observation | First question | Safe interpretation and action |
|---|---|---|---|
| U1 | Execution succeeded and a series is absent | Did the request require that series for this period? | Check applicability, the excluded set and the previous catalogue. Evaluate loss before declaring the report complete |
| U2 | The task failed and a file exists | Is this file a confirmed member of this attempt? | Match scope, receipt and actual bytes. Keep shared or earlier files separate |
| U3 | An operation was cancelled | Had admission closed or a durable change committed? | Inspect the relevant transition, effect or edition before classifying the result |
| U4 | The producer timed out | Can the owner distinguish refusal from lost acknowledgment? | Keep the effect unknown until a conclusive observation or qualified resolution is available |
| U5 | Delivery is confirmed and the file cannot be opened now | Which bytes were accepted at what level, and when? | Preserve the receipt. Record present availability separately and request exact repair where justified |
| U6 | The recipient has the report but no alert arrived | What happened to the channel intent? | Check subscription, selection, outbox, send and acknowledgment in that order |
| U7 | The current file differs from the base digest | Is a later recognised transformation in force? | Verify both parent and child. An unexplained change remains a conflict |
| U8 | The same numbers appear under a new snapshot | Which non-numerical premises changed? | Compare publication availability, membership, reference rules and method before reusing prior acceptance |

### 2.3 A short operational rule

Recover from the last **independently confirmed obligation**, which may be ahead of the visible call result. Look both ways. A confirmed transfer can coexist with failed execution, and a successful calculation can coexist with zero transferred files. When the evidence cannot establish whether the effect occurred, the next operation should resolve the uncertainty. A fresh request changes the question.

## 3. Which product was requested

### 3.1 Distinguish the promises inside familiar names

`wiki` is a logical position for a derived output. The fact that two objects occupy this position establishes neither a shared publication process nor the same means of recovery. The identifier `regional_mart` is especially instructive. It can name a render target for aligned observations, a catalogued product with a pilot contract or a managed task with period profiles. The standard action `scenario.regional_mart.build` is a further entry into regional preparation. Looking up one of these contracts by the name alone loses information.

| ID | Public entrance | Independent scope and policy | Result owner and consequential limit |
|---|---|---|---|
| R1 | `command.view.prepare`, `command.product.render` or `operation.product.render` | Selected dataset or columns and a representation profile | A view or representation carrying its assessment. Rendering can succeed for an incomplete selection |
| R2 | `operation.product.retain` or `operation.archive.retain` | The particular representation or archive requested, with optional named placement | The artifact store confirms physical retention. This does not open a publication slot |
| R3 | `operation.product.member`, `operation.product.build` | Independent product definition, scope, member rules, required evidence and representation | The accepted occurrence and immutable edition in the product ledger. The edition can remain unpublished |
| R4 | `operation.release.publish`, release commands and `operation.delivery.deliver` | Exact slot token and transition, then a separate destination-specific expectation | The product ledger owns the publication decision. The effect and delivery records account for physical changes |
| R5 | `scenario.regional_mart.pilot` | Closed pilot profile, geography, date range and partial variant | The action composes a qualified edition with monthly, quarterly, annual and index roles. Only the pilot's selected measures are at stake |
| R6 | `DataSpace.run("regional_mart", ...)` with a period profile | Pinned records, a closed display horizon, profile, geography and acquisition policy | The space commits a seven-member collection and a separately reopenable run receipt. The user normally downloads three files |
| R7 | `build_marts(records, scenario="regional")` | Explicit sealed selection, standard economic profile and horizon | In-memory books, regional audit, observations and gaps. No automatic space commitment |
| R8 | `build_marts(records, scenario="macro")` | Native national inputs and any selected regional inputs | One national book and audit. If regional records exist, a temporary matrix supplies the national data |
| R9 | `build_marts(records)` then `publish_marts` | Ordered two-scenario graph, exact four names and explicit permission for incomplete coverage at installation | Caller receives the audits and evidence. A new directory receives four books. No product-slot history is created by the helper |
| R10 | `DataSpace.offer`, `plan_send`, `send` and `resume_transfer` | An exact selection, packaging method, destination and requested acknowledgment level | A lease provides bounded access. The transfer journal and recipient supply stronger delivery evidence when requested |

**3.1.1 A common caller error.** If the user asks for a table of comparable observations, R1 may be sufficient. Demanding all of R6 would introduce unrelated sources. If the user asks for the current three-book regional publication from a managed space, R7 may display the same numbers but leave the reader unable to resolve the requested run. If the user asks which edition was current before a correction, even a perfect R9 directory needs a separately retained history.

**3.1.2 A graph boundary.** `scenario.analysis.prepare` distinguishes analysis, retention and managed formation. `cascade.analysis.release` can combine selected branches with an independently defined product and publication. `cascade.marts.build` instead declares two computations and their outputs. The shared word “cascade” describes their composition. Their effect obligations come from the selected calls and ports.

### 3.2 All product definitions exposed by the standard facade

Reading `StrategyBox.products.list()` with the standard catalogue and HTTP disabled returned fourteen definitions. Twelve are publisher products. Two concern more than one source or processing route. The table records the authored minimum at this boundary. A positive description says nothing about whether an arbitrary input will qualify. The evidence budget column is the declared maximum proof size in MiB, independent of the workbook size.

| ID | Product identifier | Form and composition | Scope discriminator and material qualification | MiB |
|---|---|---|---|---:|
| P01 | `cbr.escrow.history` | XLSX, content | Selection. Required workbook sheets can be tested independently of whether a file opens | 4 |
| P02 | `cbr.forms.workbook` | XLSX, content | Form and selection. Two similarly shaped forms have distinct obligations | 4 |
| P03 | `cbr.industries.issue_workbook` | XLSX, content | Selection at issue scope. A narrower industry view cannot silently stand for the whole issue | 64 |
| P04 | `cbr.industries.workbook` | XLSX, one alternative group | Selected industry content. The accepted selection and its parent constrain the claim | 32 |
| P05 | `cbr.offices.table` | XLSX, content | Selected office evidence. This is separate from the cross-source density table | 4 |
| P06 | `cbr.sors.workbook` | XLSX, content | Selected reconstruction. The scientific scope and source bundle affect acceptance beyond workbook presence | 4 |
| P07 | `cbr.statistics.table` | XLSX, content | Selection and its approved representation | 4 |
| P08 | `fns.1yur.regional` | CSV, content | Selection. The contract permits known partial content subject to the applicable rules | 8 |
| P09 | `fns.sme.regional` | CSV, content | Selection. The authored complete-content obligation matters even if selected values can be printed | 4 |
| P10 | `minfin.budget.overview` | CSV, content | Selection, including the applicable budget identity. A caption cannot settle the perimeter | 4 |
| P11 | `minfin.nwf.overview` | CSV, source balances and liquid assets | Two scientific roles. Reformatting one balance cannot provide the derived role | 4 |
| P12 | `rosstat.kep2.monthly` | CSV or XLSX, one alternative group | Selection. A consumer can require a particular profile of the same logical product | 16 |
| P13 | `regional.stationary_offices_per_100k.table` | CSV, table | The evidence for a qualified derivation carries the scope. There is no required slot axis in the declaration | 4 |
| P14 | `regional_mart` | Three XLSX profiles and an index in JSON | Pilot profile, dates and geography. Known partial is permitted within its own variant and obligations | 64 |

**3.2.1 How to use the census.** The product definitions expose contracts, including profiles and scientific obligations, through `sdk/products.py`. The catalogued regional contract has four member roles. The period task stores seven members, and the economic helper installs four Excel files. A count of four in two places hides a difference between three workbooks plus an index and four workbooks. A discovery client should report the entrance, profile and role set alongside the product ID.

**3.2.2 The apparent extra product.** The thirteen baseline profile cases in `tests/product_domain_fixtures.py` cover twelve publisher definitions. KEP2 appears twice because two representations are exercised. Conversely, the two additional definitions require dedicated cross-source or regional tests. Treating every rendering profile as a separate product would inflate one count while obscuring the other.

**3.2.3 What remains outside the catalogue.** The combined economic output is a real consumer-facing product in ordinary language. This catalogue does not issue it an independent managed product contract. A requirement for replacement history or acknowledged release of the four books needs a deliberate binding to such a contract, or a separately identified consumer record. Calling the returned dictionary an edition cannot supply that authority.

## 4. How an edition becomes current

### 4.1 Write down the expectation before looking at successes

The managed route begins with a product contract and a `ProductScope`. The latter supplies the slot policy, axes, period, variant, coverage scope and applicable knowledge policy. `products.requirements(scope)` expands this definition at a selected catalogue snapshot. The binding is checked when the work is prepared and executed. A narrowly defined, finite ad hoc composition can carry its own explicit contract.

The expected set may contain hard requirements, required positions whose known absence a policy can tolerate, optional roles and alternative groups. Its closure matters. A closed list containing three obligations and only two successes permits an exact deficit. An open search with two successes establishes a lower bound. Publishing the same text “two available” for both discards what the system learned about the third.

| ID | Concrete question | Consequence for assessment |
|---|---|---|
| Q1 | All required content arrived and one optional representation is absent | The required scope may be complete. Keep the optional absence visible |
| Q2 | CSV and XLSX are alternatives with a minimum of one | A qualified CSV can meet the group. A separate consumer rule requiring XLSX still has to be met |
| Q3 | One input must be a calculation with its own accepted parent evidence | A second rendering of a source table cannot occupy that role |
| Q4 | A source is missing under a closed known-partial policy | Check the admission policy and every hard requirement. A quantity of available cells alone cannot waive a hard rule |
| Q5 | A proof page cannot be read within the allowed budget | Record insufficient evidence for the requested claim. The value might be sound, but acceptance is unresolved |
| Q6 | Two members bear the same role and disagree on accepted origin | Reject the conflicting composition in either input order |
| Q7 | An empty product was expected | An explicitly closed empty expectation and permission for emptiness are needed. An interrupted scan cannot prove emptiness |
| Q8 | A result depends on an assumption | A permitted assumption, competent evidence and explicit permission for the requested use must agree |
| Q9 | The current request is stricter than the edition's original acceptance | Preserve historical acceptance. Evaluate the more demanding use separately |

The composition, conditional assumption, sealing and mixed-cascade contracts distinguish these cases. Section 14 identifies the tests that stopped before reaching their intended assertion. An expectation describing the product, another describing delivery and a third describing the data population are allowed to differ. For example, a recipient may legitimately request only one file of a four-member product. Confirming that delivery says nothing about receipt of the other three.

### 4.2 Three different identities can share the same bytes

A single public CSV can appear as an observed source file, a qualified member of a reviewed product and a historical copy delivered after correction. The byte digest may be identical in all three roles. To support those claims the core retains different relationships.

| ID | Object | Evidence it binds | If only its digest survives |
|---|---|---|---|
| I1 | Content occurrence | Which accepted producer observed or derived the data, with what qualifications and inputs | Equality of an available encoded value might be tested. The accepted occurrence is lost |
| I2 | Representation | Which content was rendered under which profile, format, unit, layout and limitations | A reader can compare bytes but cannot reconstruct the intended profile |
| I3 | Retention | Which confirmed effect preserved the physical material, with what reference | Location, readback and authority for reuse may be missing |
| I4 | Member | Which expected key accepts I1–I3 together | A file cannot appoint itself to the role |
| I5 | Edition | Which required composition passed against the definition, scope, policy and basis | A detached list cannot prove canonical acceptance |
| I6 | Slot transition | Which exact edition became current or was withdrawn, with prior generation, transition ID and reason | The current path cannot reconstruct the previous decision |
| I7 | Delivery | Which edition members went to which recipient scope, with what preconditions and observed outcome | Equal bytes at another destination may be unrelated to the requested send |
| I8 | Notification | Which fact was selected for which subscription, route and channel effect | Identical text can refer to another fact or another recipient |

The distinction is executable. `core/publication/authority.py` reads an accepted occurrence, checks its reference, retained payload and identity, follows the permitted proof fields and checks the retention effect. `ProductReadBudget` charges finite evidence reads. A reader can reuse already verified evidence within the permitted scope. Sharing a physical object does not identify which acceptance should be used.

### 4.3 Publication has a specific point of effect

**4.3.1 Build.** `operation.product.member` can render, retain and bind one member. `command.product.bind` provides the narrow binding step where the inputs already exist. `operation.product.build` assembles the members, evaluates the candidate and seals it using the matching accepted assessment. In `core/publication/qualification.py` the member and candidate checks include competent producers, qualifications, assumptions, representation, availability when required and cross-member rules. The accepted edition can be inspected before any slot changes.

**4.3.2 Publish.** Observe a `PublicationToken` containing the stream, slot, generation, current edition and transition information. Supply the intended edition, exact token, transition identifier, reason and evaluation time. Initial publication requires the expected empty state. A replacement names its predecessor. Two writers observing the same token cannot both make independent replacements against it after one has advanced the slot. The second caller must inspect the new state and decide whether its intent still applies.

**4.3.3 Withdraw.** Withdrawing a superseded edition can change history and suitability without disturbing a different current edition. Withdrawing the current edition clears that pointer. A withdrawal cannot make a delivered copy disappear from a recipient's device. The recipient may require a separate correction and notice. Even a slot that points to the same edition again has different history after intervening transitions. Compare the generation as well as the edition.

**4.3.4 Reconcile.** In the canonical model the transition, relation, retention roots and journal fact are recorded transactionally. A later failure accepting a command result or returning the acknowledgment may obscure this fact. Query `products.transition(intent)` and, where needed, invoke `command.release.reconcile` with the original identity. Reusing the identifier with another body is a conflict. Taking a fresh token and silently submitting a new publication would conceal the first decision.

### 4.4 Cancellation is a control request with a time boundary

The controlled test `test_cancellation_respects_publication_reservation_and_preserves_committed_fact` pauses the same publication in two places, requests cancellation and resumes execution. The first pause follows validation before the effect. The second follows the canonical commit but precedes the caller's return.

| ID | Pause | Returned outcome | Independently observed state | Correct response |
|---|---|---|---|---|
| C1 | Before the effect reservation completes | `cancelled` | No canonical transition, generation 0 and no effect record for this intent | Leave the slot alone. A later request requires fresh user intent |
| C2 | After canonical commit | `cancelled` | Canonical transition present, generation 1 and effect confirmed with that receipt | Report the committed publication. Withdrawal, if required, is a distinct authorised decision |
| C3 | Before regional publication, using `TaskProgress.close_admission` | Task cancellation | The regional test finds no committed members for that task in the empty test space | Retain any earlier outside-scope facts. Do not invent a regional edition |
| C4 | One of two consumers of one submitted extraction cancels | Cancelled goal lacks an accepted dataset | One extraction was admitted. The surviving goal can accept its dataset | Account for the surviving consumer independently |
| C5 | An analytical task is cancelled after confirming a file | `cancelled` | Confirmed file remains readable. Two expected inventory entries become unattempted | Preserve that file and the unfinished inventory. Verify any proposed onward delivery separately |

A UI that maps every cancellation to “nothing changed” would be wrong in C2 and C5. A UI that converts any confirmed effect into global success would also be wrong. The appropriate message for C2 is “Publication committed. Further work was cancelled. Review the current edition before issuing a correction.”

### 4.5 Acceptance, currentness, availability and suitability age differently

The product facade offers separate reads for an edition, current token, history, transition details, currentness, impact, availability and delivery. A past complete publication can remain historically true while a new reference edition makes a particular comparison disputed. A read failure can establish that access is currently unavailable without proving permanent loss. An earlier delivery remains a historical observation in either case.

For a byte-for-byte repair, require a trusted surviving copy, the accepted reference and the intended destination state. Verify the repaired content and record the repair separately. For a scientific correction, identify the affected dependencies, qualify a new result, decide replacement and assess who received the superseded one. A redelivery of old bytes cannot correct the science. A formula change cannot be hidden behind a physical repair.

A practical test for a new product is to publish a well-founded edition, remove one destination copy, update a classification and later withdraw the historical edition. The system should answer four distinct questions about the original acceptance, present readability, suitability under the new classification and the original recipient's exposure. A single mutable status loses at least one of these answers.

## 5. How far a statistical result can travel

### 5.1 A direct register panel and a temporary ZIP

The FNS control uses two different source dates, one comparison boundary and one displayed period. The legal register member `Y2` under FNS profile `R2` reports **243** entities in bankruptcy proceedings on 1 December 2026. The SME register member `M04` under FNS profile `R4` reports **13,169** microenterprises registered as legal entities on 10 November 2026. These are controlled examples. The source calendars map both to the boundary of 1 December. The period view shows 30 November. The delivery must preserve enough information to tell those three uses of a date apart.

| ID | Route exercised | Observation | Boundary established |
|---|---|---|---|
| T1 | Read wide registers using FNS profiles `R2` and `R4`, select the two members, invoke `operation.observations.align` and render the panel | Original periods remain distinct. Both aligned dates and territories agree. Both values are comparable | A common reporting boundary can be supplied before drawing any report |
| T2 | Submit two alignment goals, the panel and a ZIP offer under a policy forbidding retention of originals, records and wiki | The rendered representation equals the direct one. The ZIP member equals the panel bytes. The space has no retained data members | Delivery preparation can be transient. The test consumed a ZIP locally and established no external acknowledgment |
| T3 | Feed the same wide sources to a regional period matrix | The two November cells have the expected amounts and retain their own coordinates and source dates | The date presented by the book has a different role from the aligned date in the CSV |
| T4 | Retain a typed FNS `R4` group, close the space and reopen without an original | The regional method obtains 13,169 from the retained group with the original 10 November basis | A properly bound records group can support this consumer by itself |
| T5 | Request the aligned date alone, then change the geography reference and request full evidence | Date-only work avoids the geography reader. The territory and comparability receipts change under the new reference | The dependency is attached to the property used by the consumer. A geographical correction need not force a new extraction |

Tests T1–T4 are in `test_regional_parity.py`. T5 is in the domain's `test_harmonisation.py`. The agreement between routes tests preservation. The two fixed expected quantities and dates, checked separately, provide an independent anchor. The methods still share source interpretation and should also be challenged with new layouts.

### 5.2 Five requested outcomes, one broken input

A second FNS control requests a legal observation, an SME observation, a retained register, a panel and a package containing that panel and register group. The cold run admits two extractions, two alignments, one records retention, one product render and a ZIP operation. The ZIP contains three entries because the retained table has a descriptor. A warm run with both records retained opens the records twice, obtains the same panel and admits no fetch or extraction. This is a material distinction between “the user receives the same table” and “the same work ran again.”

Replacing the legal archive with an unreadable workbook makes the overall result partial. The legal goal fails or is blocked. The joint panel and package are blocked, and no ZIP operation is admitted. The register group and the SME observation still have accepted outputs. Packing only those survivors under the original package name would silently change its contract. They can support a separate, differently scoped request.

The separate-versus-joined test also contains a useful counterexample. Normalising a request attaches the effective read policy to each goal. Two goals reused from that request still permitted reads from originals and records. An outer request limited to the external position refused them with `goals.read_outside_policy` before extraction. In a separate controlled run the two reused goals inherited the new external-only policy. The three independent index, asset and extraction counts were each three. Each joined count was two, with identical facts, no retained data and no output selection. The original failing test and the controlled experiment answer different questions. Production code should keep the policy check.

### 5.3 Office density as a release obligation

The second cross-source control asks for stationary offices per 100,000 people on 1 January 2024 in a single declared perimeter. The synthetic population bulletin supplies 501 inhabitants. Three office categories supply 10 each. An independent calculation gives

```text
(10 + 10 + 10) × 100,000 / 501 = 5,988.023952095808…
```

This deliberately artificial population makes a useful test of scale. It says nothing about the real density in that territory. The three categories and the denominator must pass the date, quantity, territory and population rules. The two consumed records also carry evidence about the qualified release group to which the selected population member belongs.

| ID | Request or perturbation | Observed outcome | What an export can claim |
|---|---|---|---|
| D1 | Calculate from office and population records | One ratio, 30 offices, expected value | A direct qualified calculation on these operands |
| D2 | Integrate the same evidence, then calculate over the pinned slice | Same scope identity and ratio. The derived fact has four parent fact IDs | The number agrees and the integrated route gives a resolvable parent graph |
| D3 | Request the table from the primary integrated snapshot before deriving | Refusal requiring the completed density derivation | A model that contains the inputs has not yet supplied the table's required output |
| D4 | Save the direct derived records and reopen the saved row | Correct number and numerator. No wiki member yet | A retained analytical result can serve multiple future consumers |
| D5 | Request the direct wiki table and the table from the retained derivation | Equal bytes. The integrated table separately binds the derivation snapshot and supports reopening and offering | Byte identity is established between the first two paths. Numerical and lineage checks are the relevant comparison with the third |
| D6 | Change only the requested perimeter to an unmatched test value | Both direct and integrated calls return zero rows with a gap naming the three office roles and total population | A matching territory name or date cannot fill this gap |
| D7 | Keep the inputs and vary the formula revision parameter in the integrated derivation | A distinct derivation snapshot. Repeating the original derivation returns the original identity | A changed method declaration is part of the released basis, even if a particular result happens to agree |
| D8 | Present a wrong derived value, remove the parent IDs or alter the scope proof | Distinct refusals for value, coverage and proof mismatch | The integrated product can defend more than row count and numerical type |

D6 was an additional local control using the same operands as `test_qualified_regional_density_both_routes_and_immutable_derivations`. The request used a deliberately unmatched perimeter. This demonstrates refusal to carry figures into an uncovered coordinate. It does not settle how to reconcile two actual boundary reforms. D7 changed a parameter, without establishing that two mathematical formulae produce different values.

**5.3.1 Where integration pays.** A second consumer that needs to traverse the parents of a derived observation, compare historical snapshots or enforce approved correspondences benefits from the integrated graph. A consumer that only needs the confirmed density table can operate from a smaller qualified group. The product should declare the evidence it requires. A storage position by itself is a poor proxy for that evidence.

### 5.4 Why a domain-specific acceptance rule still matters

The same contract vocabulary has different scientific content in each family.

| ID | Family | One promise a generic file check cannot establish | Required disposition |
|---|---|---|---|
| X1 | Banking forms | A successfully decoded table has the right form, reporting date, dimensions and interpretation | Keep the technical representation and semantic acceptance distinct |
| X2 | Industry and agricultural lending | The calculation covers the intended industry, currency and period with every required component | Bind parent worksheets and calculation evidence. A valid subtotal need not represent the publication as a whole |
| X3 | Fiscal data | The budget perimeter and the January-to-date basis agree with the label | Preserve original cumulative intervals. Derive a period flow only under an explicit rule |
| X4 | Population | The chosen regional column belongs to the qualified issue and territorial perimeter | Retain the issue and membership evidence needed by the selected use |
| X5 | User-supplied surveys | All files in the requested survey families were supplied | Represent a missing family explicitly. A scan of the local folder proves only observed membership |
| X6 | Linked reconstruction | The result follows from a joint set of restrictions, observations and rounding rules | Identify inferred values separately. A solved subset and a complete publisher package are distinct claims |
| X7 | Historical forecasts | The specific input revision was available at the information cutoff | Bind selection evidence to the historical cutoff. A faithfully reproduced export may still embody information learned later |

The last four cases illustrate the limit of transfer. The density control establishes one qualified population use. The survey, reconstruction and historical-information examples are conditions for the proposed product contract. This study does not independently certify a live survey inventory, a full reconstruction or a historical forecasting vintage.

## 6. How the three regional books and four economic books are built

### 6.1 Four layers of responsibility in one economic report

| ID | Decision | Current place to inspect | What must remain independent |
|---|---|---|---|
| L1 | Interpret a source, its issue, coordinates, units, meaning and eligibility | Domain methods, record profiles, source calendars and the relevant alignment rules | A new colour or worksheet must not change the statistical result |
| L2 | Select the population, resolve revisions, calculate periods, count required positions and explain omissions | Regional `periods/catalog.py`, `evidence.py`, `derived.py`, `assembly.py` and the source-specific input adapters | Generic period arithmetic can be shared. The profile's chosen measures, territories and applicability are product decisions |
| L3 | Choose country series, section order, titles, output units and visible dates | `economic_marts/country.py`, `catalogue.py`, `national.py` and regional workbook projections | The layout may use proven values. It cannot infer an absent national total or silently change the time basis |
| L4 | Encode and verify the XLSX, install a package, choose its current location, deliver it and send a notice | The Excel writer and checks, the selected publication mechanism, effect owner and consuming host | Each has its own effect boundary. Verification of a workbook cannot appoint its recipient or set the current pointer |

In particular the national component obtains native national records, adds the country observations allowed by the contract and computes its own display layout. It does not read cells from a formatted regional workbook. A separate reader can still inspect the physical regional sheets as an independent control of that projection.

### 6.2 The managed regional route

**6.2.1 Scope.** `period_settings` closes the calendar at the month end before the cutoff month unless a permitted earlier month end was requested. The standard period view includes the opening comparison of 31 December 2019. Replay binds the profile, end, cutoff and territory registry. The selected sources depend on actual applicability. Counting every theoretical source for a short historic horizon would overstate what was due.

| ID | Route or profile | Source targets in full period catalogue | Distinct measures | Monthly / quarterly / annual data tabs | What a user sees |
|---|---|---:|---:|---|---|
| G1 | Pilot | Three series in the pilot specification | 3 | Pilot-specific bundle | Escrow balance, SME and territorial offices with an index. Geography and dates enter the selected pilot scope |
| G2 | `ru-core` | 20 | 80 | 80 / 80 / 80 | Three books, each with a separate contents tab |
| G3 | `ru-core-escrow` | 21 | 90 | 90 / 90 / 90 | The core plus project-finance measures |
| G4 | `ru-macro` | 22 | 93 | 92 / 90 / 91 | Default period profile. Including contents gives 93 / 91 / 92 tabs |
| G5 | Economic cascade | Regional G4 plus one native national target and nine fiscal targets in the possible input set | 93 regional candidates, 31 and 9 native national definitions | G4 plus a single national workbook with four tabs | Actual national rows depend on the selected families and country evidence |

The G1 surface includes an office position. Its existence is no reason to introduce office series in the G4 books. Similarly, `ru-macro` is the name of a regional profile. That profile alone does not request the fourth workbook.

**6.2.2 Intake and pinning.** For a new request `sdk/analytical/regional/run.py` may admit reviewed local files, import selected archives and prepare eligible missing inputs according to policy. It preserves acquisition failures, even where an earlier accepted material supports a fallback. The route seals records before period assembly. Selection can require a source edition to be qualified as a whole. A filtered derivative cannot conceal its complete parent. On pinned replay the route loads the recorded selection and settings and excludes new archive intake.

**6.2.3 Assessment.** The regional count check requires a complete measure plan for all three frequencies and consistent nonnegative totals. The number of positions required equals satisfied plus missing. The number of visible observed and calculated values equals satisfied plus supplementary. The admission decision also considers missing sources, failed acquisition affecting a required target, rejected material and emptiness. A full grid and an unresolved mandatory refresh can coexist. This differs from a request explicitly limited to already selected records.

**6.2.4 Commitment.** The decision has three cases. Complete coverage can publish into the selected profile. Known partial coverage can publish into a separate partial scope when allowed. An empty assessment or a strict refusal leaves no new scope. The period route defaults to allowing partial output. This is distinct from the economic helper's default for installing four files.

| ID | Regional member | Count | Verification role |
|---|---|---:|---|
| G6 | Monthly, quarterly and annual workbooks | 3 | Rendered, checked representations of the same selected matrix |
| G7 | `observations.jsonl.gz` | 1 | Ordered source cells and lower-frequency outcomes with method and input or coordinate evidence |
| G8 | `coverage.json` | 1 | Profile assessment, counts, qualifications, unresolved items, acquisitions and warnings |
| G9 | `regional-mart-index.json` | 1 | Input snapshot, registry, ordered measures and axes, source identities and hashes of G6–G8 |
| G10 | `COMMITTED.json` | 1 | Name and digest of G9. Requires the complete member and storage checks |

`periods/publication.py` checks the member set, profile, ordered definitions, source and coverage consistency, index digest and actual storage membership. Its coverage check reconstructs the decision. Stored references must agree on build and scope. The visible folder normally contains only the three books. The other four members are needed for the stronger edition claim. The managed route and the economic route use different evidence packages. In particular, the latter returns an additional addressable gaps ledger.

**6.2.5 A commit without a run receipt.** The run can end after the edition has been committed and before a run snapshot or receipt is saved. The exercised recovery test interrupts exactly there. After reopening, the route finds the latest matching scope, input snapshot and implementation, verifies the edition and produces a receipt without another publication. It reports `staged=False`, `committed=True`, `readable=True` and `recovered=True`. A separate test reuses product references for the same selection and records a fresh run. The two situations require different explanations to an operator.

### 6.3 The economic route starts at a different boundary

**6.3.1 Portable inputs.** `pin_records` consumes explicit entries under a direct records directory. The caller supplies relative CSV path, target, issue, availability date, optional expected digest and, where required, an approved schema and source digest. The helper validates the direct path, file size, bytes, schema, calendar constraints and uniqueness. It keeps payload bytes. If an expected digest is absent, it measures the bytes it found. That establishes what it read. A prior independent expectation is needed to detect a changed file before reading.

**6.3.2 Managed inputs.** `pin_space_records` starts from selected records references and attested availability dates. It rejects a claimed availability preceding the stored knowledge date when that date exists, filters incompatible references, refuses a period-only selection and qualifies applicable full groups. The group descriptor, digest, member identity, source edition and kind determine eligibility. Approved bank sheets can share one source edition. The caller needs an explicit rule for a different edition under the same target and issue or for a competing member.

**6.3.3 Selection identity.** `snapshot.validate` includes the horizon and cutoff, sorted input coordinates and digests, availability, group identity, geographic registry, selected native catalogue, country policy and ordered regional sheet definitions. The path contributes to this identity. Transport compression does not change the raw CSV digest. A working snapshot is a serialisable selection that can be validated again. The helper returns it in memory. A durable copy of the input bytes or independently resolvable references is necessary for later replay.

**6.3.4 Computation.** `build_marts` uses a fresh `StrategyBox` with HTTP disabled and provider discovery off. The standard cascade first runs `scenario.regional_mart.build`, then supplies the original selection, regional snapshot, audit and evidence to `scenario.macro_mart.build`. Both steps are required. The graph forwards the observation and gap evidence. The regional workbook files stay with their own result. The regional route uses temporary files and a local SQLite matrix. The national route validates the supplied snapshot, cutoff, horizon, evidence digests and source membership before using the country data.

**6.3.5 Standalone equivalence.** A standalone macro request with regional inputs calls the same regional resolver with `include_books=False`. This saves the three renderings. Source interpretation, period calculations, gap accounting and evidence generation can still dominate the cost. A native-only request can avoid that regional route. A regional-only invocation can succeed on subnational observations even when no indicator is eligible for a national workbook. Consequently, successful computation of a useful subset does not guarantee a successful cascade.

**6.3.6 Two distinct rejection rules.** A recognised layout failure can be isolated during regional ingestion. A per-publication savepoint rolls back that issue's cells, source entries, qualifications and local warnings. Other conflicts, including certain identity, unit and date errors, remain fatal. A national build consuming regional evidence explicitly rejects a nonempty regional rejection list. Permission to install a partial set is considered later. It cannot rescue an earlier failed national computation.

### 6.4 What changed in the implementation and why it matters

The initial economic cascade at `9be80a5` supplied a common route to four books. The change at `aab50f6` strengthened the placement of verified records and the use of managed groups. The national extension at `267f774` changed the graph, national input ports, regional evidence reuse, country selection, catalogue, snapshot scope, presentation and final checks. The change also supplied common flow captions. The preceding compact-layout release at `ef3189b` and the national extension have the same archived record selections and identical regional workbook digests. The national membership and national bytes changed. Section 8 quantifies this comparison.

Two interpretations are plausible for a future change in national membership. A revised figure can change the set of series with evidence. A new eligibility rule can change the set even on unchanged records. The test that separates them holds the selected records fixed and compares the rules, then holds the rules fixed and changes one observation. Both experiments are represented here. No knowledge of the author's private intent is needed.

## 7. When a Russian indicator enters or leaves the macro book

### 7.1 Start with the country as declared by the source

The identity in `actions/products/economic_marts/country.py` is `sb-ru:ru@source-declared`. The selector requires a single reference entry with the country kind, identifier and perimeter. The national projection reads the resolved Russian observation. It never substitutes a total of the visible territories. A sum of subjects could double-count overlapping perimeters, exclude adjustments and convert a missing country observation into an invented national fact. A separate authorised estimate would need its own measure, perimeter formula and scientific evidence.

The regional matrix resolves a measure, reference row and end date before the book sees them. `regional_mart/periods/evidence.py` distinguishes matching repeats, eligible later issues of the same target and contradictory cells. The later issue can replace a value and record a warning on a changed value or status. Competing claims outside the permitted order fail. The matrix treats a negative input for its additive flow rule as a parsing problem. Signed fiscal amounts belong to a different contract. A blanket ban on negative statistical values would lose information there.

Three identifiers control the interpretation of one cell. The source coordinate identifies what was read. The statistical key and period determine the meaning after calendar alignment. The layout row and column identify one occurrence in one set of workbook bytes. Only the last of these should change if another section is inserted above a series.

### 7.2 Follow the evidence from the source list into the national rows

| ID | Owner and check | What remains to be established elsewhere |
|---|---|---|
| RF1 | `runtime._country` requires all three upstream ports together when any is present. It checks the selected snapshot, cutoff, horizon and both ledger digests. A nonempty rejection list stops the projection. | Coverage and unresolved rows elsewhere in a regional book may still be partial. |
| RF2 | `country.project` subtracts each regional source by path from the selected non-native records, verifying issue and digest. An omitted or extra source fails. | Agreement on an input manifest cannot prove the publisher supplied all expected issues. |
| RF3 | `_read` accepts one country observation per metric, role and day, checks status against a finite decimal, enforces zero for structural zero and checks source, method, period start and allowable axes. | This reader relies on the internal producer and the declared coordinate. It does not retrieve the original HTML page or workbook. |
| RF4 | `_check_inputs` checks the dates and numeric input evidence for a displayed interval. A sum needs the full sequence. An endpoint needs the closing observation. A cumulative comparison needs the separately identified cumulative basis. | The reader consumes the resolved interval result. An independent arithmetic test must calculate it separately. |
| RF5 | `_coverage` determines applicability and required periods for each supported role. A planned empty cell needs exactly one explainable gap. Values outside required periods count separately. | A supplementary value cannot pay for a missing required period. |
| RF6 | `project` converts scale, selects the union of series with a displayed numeric result, accounts for every visible country observation and consumes the gaps. `national._merge` enforces disjointness with native facts. | A longitudinal requirement to retain specific series has to be authored outside this membership rule. |
| RF7 | `national.plan` assigns one ordered layout for the three frequencies and groups it for presentation. `runtime._edition` totals the missing positions of the resulting coverage groups. | A row may be blank throughout one frequency. The complete flag describes the selected groups and the associated diagnostics. |

The policy spans 93 distinct regional indicators. Definitions shared between frequencies must agree on their essential interpretation, including units, scales, targets and aggregation rule. Applicability depends on the measure and geography. For example, a district rate cannot be asserted for Russia merely because it appears in the territorial report. Separate displayed rows can also count as alternative ways to cover one territorial obligation, including special cases for Arkhangelsk and Tyumen. Counting worksheet rectangles will give the wrong denominator.

A country row is eligible when at least one supported display coordinate has a numeric value. This test includes genuine zero and can include a supplementary value. The exclusion evidence distinguishes `outside_country_scope` from `no_country_value` and preserves available gap reasons. The distinction matters even when both cases produce the same empty space in an exported table. New evidence can resolve the second. Changing the first requires a justification for a different scope.

Native rows behave differently. The presence of the selected Rosstat family brings in its 31 definitions. The fiscal family contributes nine. Missing individual native indicators can remain visible with missing coverage. The native projector can reject a family selection with no numeric national observation before merging. A combined national workbook can therefore include one family by definition and another by observed availability. A single word such as “complete” cannot communicate both membership rules.

### 7.3 Change one fact at a time

**7.3.1 Specimen.** The input was a UTF-8 wide CSV with LF line endings, `reg.csv`, target `fns.1yur`, schema `regional-archive.v1`, issue 1 January 2020, available 2 January 2020. The horizon was December 2019 and the cutoff 1 February 2020. Column order was `region_code`, `region_name`, `le_not_ceased__all`, `le_bankruptcy_proceedings__all`, `le_ceased_bankruptcy_liquidation__all` and `le_not_ceased__commercial`. The first row used an empty code, the source's Russian name for the Russian Federation and the fields 500, empty, 0, 401. The second used code 31, the source name for Belgorod Oblast and 20, empty, 1, 12. The commercial subcategory provides a useful control on the report's selected measures.

Each variant was pinned separately. The temporary source files were removed before calculation. The cascade and standalone national route were then run against the same in-memory variant. A second reader opened each national workbook and checked the rows and data columns. This demonstrates independence from the source directory once pinned. It gives no persistence guarantee after process exit.

| ID | Controlled input and snapshot prefix | Observed national output | Observed regional output |
|---|---|---|---|
| V1 | 500 and 0, `3145bae16fa5` | Rows 8 and 9 contain 500 and 0 on all three sheets. Six required positions, six satisfied, three numeric zeros. Complete. | 12 of 22,317 required positions satisfied, 22,305 missing. |
| V2 | Clear only the national 0, `e7d20f9c269a` | Row 8 alone remains. Three of three positions satisfied. Complete. The number of eligible-scope exclusions rises from 76 to 77. | Nine satisfied, 22,308 missing. The positive territorial value is still present. |
| V3 | Correct only 500 to 501, `e942e9b61a99` | Same two keys and positions as V1. Three cells change to 501. All four workbook digests change. | Same coverage totals as V1. |
| V4 | Remove the Russian row. Add one native retail value of 1,023.7 for December, issue January 2020, available 21 January. `ba767c46a3d1` | 31 native rows, no inherited row, 89 missing positions. Of the 93 country candidates, 78 have no value and 15 are outside scope. | Six satisfied, 22,311 missing. |
| V5 | Move availability only to 5 January, `9a5a371873a1` | All four files identical to V1. Both audits and the selection identity change. | Same values and obligations as V1. |
| V6 | Retain Belgorod alone without the native input | No usable national observation. Both the national call and the combined call fail at the outer boundary with `ExecutionFailure` and `internal.error`. | The regional-only call returns a regional result. |
| V7 | Add a competing CSV with 700 instead of 500 for the same target and issue | Pinning refuses competing releases. | No computation starts. |
| V8 | Put the input availability on 2 February, beyond the cutoff | Pinning refuses the publication outside the approved cut. | No computation starts. |

For V1–V5 every returned national field matched between the two routes, including the snapshot, completeness, workbook bytes, audit bytes and evidence mapping. Equality of the national evidence mapping alone is weak because that output carries the country trace inside the audit. The regional result owns the full compressed ledgers.

**7.3.2 Interpretation.** V2 is a counterexample to inferring fulfilment of yesterday's promise from today's complete flag. V3 establishes a correction in a new selection. V7 tests simultaneous competition inside a selection. V5 disproves the converse claim that identical files establish identical evidence. V6 identifies an actionable messaging problem. A user should see “no eligible national value for this selection” and whether an independent regional request remains possible. An internal execution code hides that distinction.

### 7.4 Revisions, sums and bases of comparison

The small register specimen tests endpoint replication. Independent tests cover other kinds of intervals.

| ID | Control | Result and reason to preserve it |
|---|---|---|
| INT1 | `test_country_projection.py` uses eleven monthly amounts of 12 and a final 0 in millions. | Quarter four is 24 million and the year is 132 million. Display in billions gives 0.024 and 0.132. A genuine zero contributes an input to the sum. A blank would break the required interval. |
| INT2 | The same route converts 1,234.56 million and separates previous-month and cumulative indices. | The display value is 1.23456 billion. A monthly reading of 85.3 does not supply an annual index. The annual reading of 101.1 comes from the cumulative series. |
| INT3 | `test_regional_derived.py` varies a sequence from 1 to 12 with February absent, May blank, September negative and December 13.25. | Only quarter four is complete at 34.25. There is no annual sum. In the separate zero control, replacing February's 2 with 0 in the original sequence yields 76 for the year. |
| INT4 | `test_economic_marts.py` selects two native releases for the first quarter of 2026. | The quarterly amount changes from 15,347.7 to 15,347.8. The three monthly values 4,912.1, 4,844.4 and 5,591.4 total 15,347.9. The reported quarterly fact has its own identity and survives the discrepancy. |

The native projector orders eligible issues, rejects duplicate keys in one issue and records revisions to a given interval. An explicit eligible blank can supersede an earlier value. Silence in a later issue supplies no replacement for that key. Competing fiscal observations are refused under their own rule. All three are legitimate policies for different publication contracts. A global “take the last row” rule loses the distinction between an explicit correction, an omission and a conflict.

### 7.5 Count promised membership separately

For each release let **P** be the promised series, **A** the actually admitted series and **L** the previous accepted set under a comparable policy. Report missing promises `P − A`, additions `A − L` and removals `L − A` before counting positions. For each promised key and supported role, determine required periods from the agreed calendar and cutoff even if there is no display row. Show observed, calculated, explicitly zero, missing with cause, supplementary and outside-scope positions. Zero is a property of a value. It must not be added again when counting satisfied obligations.

A discovery workbook can intentionally leave **P** empty and publish **A** plus an exclusions report. A recurring distribution can require a stable minimum, allow evidence-based additions and demand an explicit reason for removals. When comparable history is unavailable, state that fact. Treating the previous edition as the entire future contract would perpetuate past omissions and prevent legitimate retirement. Section 13 proposes the decision point for accepting a scope change.

## 8. What the November release actually delivered

### 8.1 A frozen public selection and two independent questions

The public Tabularium release through November 2026 records a cutoff of 24 December 2026. Its source selection consists of 488 CSV entries. The two FNS registers contribute 84 each. The banking material includes 15 rolling tables, 83 debt tables, 94 issuance tables and 83 escrow tables. Another 28 entries carry native short-term indicators, nine fiscal material, six population and two regional industrial data. The counts describe selected inputs. Several inputs can belong to one publication or contribute to a single series.

Every selected CSV was available locally and matched its declared digest. The rebuilt selection produced `19f56cd34521c328f618d7389c6958e077718c952a54a90ad5094478f169d978`. The execution used the reviewed Stratbox tree. The implementation and packaging paths examined were unchanged from `267f7745bab95be3a2b0cee536f40c9849cf217b`. No new retrieval from statistical publishers entered the calculation.

The first question was whether the implementation could reproduce the published statistical decisions from these records. The answer was yes for the measured outputs. The regional coverage, totals, both compressed evidence digests, national coverage, country evidence references and national layout agreed with the archived record. The national audit included 1,964 revision entries. The second question was whether this environment would emit exactly the archived XLSX files. All four raw file digests differed. Section 9 isolates the difference.

### 8.2 Reconcile every coverage total

| ID | Projection | Required | Satisfied | Missing | Supplementary | Numeric values |
|---|---|---:|---:|---:|---:|---:|
| N1 | Regional monthly | 672,635 | 662,071 | 10,564 | 4,445 | 666,516 |
| N2 | Regional quarterly | 218,995 | 217,696 | 1,299 | 1,480 | 219,176 |
| N3 | Regional annual | 55,707 | 55,325 | 382 | 361 | 55,686 |
| N4 | **Regional total** | **947,337** | **935,092** | **12,245** | **6,286** | **941,378** |
| N5 | National monthly | 9,221 | 9,060 | 161 | 0 | 9,060 |
| N6 | National quarterly | 3,099 | 3,068 | 31 | 0 | 3,068 |
| N7 | National annual | 780 | 710 | 70 | 0 | 710 |
| N8 | **National total** | **13,100** | **12,838** | **262** | **0** | **12,838** |
| N9 | Of N8, inherited country measures | 8,592 | 8,521 | 71 | 0 | 8,521 |
| N10 | Of N8, native national measures | 4,508 | 4,317 | 191 | 0 | 4,317 |

The accounting identities hold separately on each axis. Required equals satisfied plus missing. Numeric values equal satisfied plus supplementary. Using 941,378 as covered regional obligations would understate the deficit by 6,286. Adding the regional and national counts to estimate unique facts would count many of the same observations twice.

The rebuilt regional audit records zero rejected inputs and 503 distinct unresolved entries with 1,317 occurrences. Among the distinct entries, 168 concern each of the two FNS series families and 166 concern escrow perimeters. One further escrow entry is unmatched. A missing perimeter is a request to establish which geography was measured. It cannot safely be answered by choosing the first matching place name. An entry can affect several positions or coexist with a value from a different permitted perimeter. Adding 503 or 1,317 to 12,245 would mix units of account.

All 270 in-scope regional measure sheets have values. Three annual sheets are empty. These figures can coexist with 12,245 missing required positions. At the national level the 71 inherited gaps occur on the monthly axis, with 6,042 of 6,113 positions satisfied. Quarterly and annual coverage is 1,979 of 1,979 and 500 of 500 respectively. The missing monthly records do not imply that every interval containing such a month is missing. Endpoint indicators can close on a different observation.

### 8.3 Compare the physical national cells to the regional books

I used a separate XLSX reader against the archived originals. For each frequency I matched the regional sheet to its metric, verified the country label in the seventh row, read the dates in the sixth row and required the same date vector in the national book. I then compared the full value vector by the edition's national row map. When the frequency had no regional sheet for a selected metric, I checked the corresponding national span for emptiness. For every other regional sheet I tested whether the Russian row contributed any value. This check is independent of the national cell writer. It shares the reviewed definitions for mapping regional sheet names to metrics.

| ID | Axis | Dates | Matched coordinates | Both blank | Numeric | Of which zero | No regional sheet for this role | Outside selected 78 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| PAIR1 | Monthly | 84 | 6,468 | 426 | 6,042 | 67 | 84 | 1,260 |
| PAIR2 | Quarterly | 28 | 2,100 | 121 | 1,979 | 18 | 84 | 420 |
| PAIR3 | Annual | 7 | 532 | 32 | 500 | 2 | 14 | 105 |
| PAIR4 | **Total** | **119** | **9,100** | **579** | **8,521** | **87** | **182** | **1,785** |

All 9,100 paired positions matched, including the blanks. All 182 additional positions were blank in the national layout. Of 9,282 positions in the inherited rectangle, 761 are blank. Exactly 71 are deficits against the actual obligations. The other 690 fall outside required coverage. All 1,785 inspected positions for the 15 excluded series were empty. The excluded set comprises twelve SME series, one population series and two district rates in this selection. The union of regional measures with a numeric country value equalled the set of 78 admitted national keys.

**A visible zero can still be a poor answer.** There were 314 paired nonzero amounts or indices with absolute value below 0.5. Their visible precision depends on the individual format. For example, `credit.households.issued.source_fx` has a stored January 2023 value of 0.072 billion rubles at `AP78` in the base monthly sheet. Its whole-unit format displays zero at that precision. The underlying amount is 72 million rubles. The count of 87 actual zeros uses numeric values, independent of display formatting. A reader needs the unit, the stored value and the source of the figure. A screenshot cannot establish the count.

### 8.4 Trace one real number across two products

The first data row of the 1-YUR CSV with digest `29ef507fc2da899b017d19485f511c9272d2b5103ab8b163d5a164b522fb84c7` contains `3032391` in `le_not_ceased__all`. The rebuilt audit identifies source index 358, row 2 including the header, direct observation, source date 1 December 2026, comparison period 1–30 November 2026 and country perimeter `sb-ru:ru@source-declared`. The measure is `fns.1yur.all.not_ceased`. The selected availability date for this file was 24 December. Neither the November label nor the December issue alone proves availability to an earlier forecast.

| ID | Latest displayed endpoint of this series | Regional country cell | Base national cell | Extended national cell | Value at all three locations |
|---|---|---|---|---|---:|
| END1 | 30 November 2026 | `CH7` | `CJ56` | `CJ93` | 3,032,391 |
| END2 | 30 September 2026 | `AD7` | `AF56` | `AF93` | 3,058,737 |
| END3 | 31 December 2025 | `I7` | `K56` | `K93` | 3,162,828 |

Each line uses its own closing observation. September and December 2025 do not derive from the November 2026 amount. Correcting November alone would change the monthly display in this cut. It would leave the already closed September quarter and 2025 endpoint alone. Changing the country row's last value to empty need not remove the series when older numeric observations remain. It can instead move the last observed date backwards and open a gap. This is the history-dependent case that the single-period V2 deliberately removes.

### 8.5 Two changes of membership with different owners

**8.5.1 A change in the core policy.** The preceding compact release and the expanded base release record the same 488 selections and the same three regional workbook digests. The former national set had 40 native keys. All remained. The latter gained 78 country keys and reached 118. A record-only fingerprint would miss a substantive expansion of the report. The catalogue, projection policy and implementation belong in the reproducibility record.

**8.5.2 A downstream transformation.** The public consumer subsequently combined the base workbook with a separately supplied appendix. I retrieved the base matching the archived digest, repeated the consumer's combination in memory, compared it to the later file and repeated the combination on the result. Both byte comparisons succeeded. The digests below identify both inputs and the derived output independently of mutable locations.

| ID | Object | SHA-256 |
|---|---|---|
| H1 | Archived base national book | `d96dc8aaf5d8639c90747ad6f515795bd27d7485aaebeb5c89586c62cee49c49` |
| H2 | Supplied appendix | `b357bdea9883d1ecbbf6fbf4082ff5f52916dfa44b63991cdbc0df8b3d626b54` |
| H3 | Extended national book | `fb13f806b0e0f343096d4bf8d6ad6fdc5242cc0c07193ce00f841c398f2f6be2` |

The extended product contains 163 indicators. Its 45 new rows add 3,686 monthly, 1,226 quarterly and 307 annual numeric positions. One quarterly whitespace entry remains distinguishable from a number. The resulting 18,057 numeric positions equal 12,838 preserved plus 5,219 added. Removing the supplied insertion rows and section headings from each layout, then matching base titles in order and comparing all 14,042 base coordinates, yielded zero changed values or blanks. Eighty-four of the 118 base rows moved on every sheet. This comparison checks preservation of the supplied cells. It does not adjudicate the methodology, comparability or accuracy of the appendix.

**8.5.3 An operational consequence.** A verifier following the original four hashes to the later public display will find three matches and one mismatch. The correct explanation requires both the earlier file and the subsequent transformation record. Treat the extension as a derived product with two inputs, an insertion map, a specific preservation test and its own receipt. A new complete distribution can compose three unchanged regional members and the new national member explicitly. Reusing the base receipt for the resulting set would make an accurate change look like damage.

The public consumer's staging, readback, comparison with previous membership, preference for fixed visible names and replacement in a repository revision are host choices. Its compact publication record retains useful totals and hashes while the detailed traces require separate retention or reconstruction. In particular, the observed date when this host first selected certain bytes is evidence of their availability to that host. It cannot independently establish their first release by the statistical authority.

## 9. What workbook checks and installation prove

### 9.1 Four levels of agreement

| ID | Question | Appropriate test | What this test alone can miss |
|---|---|---|---|
| W1 | Are the facts justified? | Independently recompute selected operands, source coordinates, statuses, intervals, scales, perimeters and coverage. | A well-formed sheet can reproduce a calculation made on the wrong population. |
| W2 | Does this layout express the intended product? | Verify membership, grouping, labels, dates, source names, applicable frequencies, unit and display policy against the product requirement. | The writer and checker can share a mistaken row plan. |
| W3 | Did the file express that layout faithfully? | Close the package, reopen it and check the emitted cells, formats, links, relationships and controls against the plan. | Two permitted encodings can differ byte for byte. |
| W4 | Is this the exact object that was accepted or delivered? | Compare size and digest to an independent retained reference and verify member identity. | Matching the original file alone cannot prove suitability for a new use or continuing availability at another destination. |

`actions/products/excel_layout.py` and `excel_checks.py` implement a substantial part of W3. The data sheets reserve column A, locate the return control at B1 and freeze six rows with the appropriate columns for the regional and national panels. Row six carries the dates. Data start below it, with national section headings occupying their own rows. The contents sheet has its own outline, merges and links. These decisions affect lookup and usability. Their location in a sheet specification keeps them independent from the meaning of the underlying data.

The reader checks the closed ZIP package, expected parts and limits on expanded size. It checks ordered visible sheets, the date system, approved external report relationships on the contents page where applicable, the internal drawing relationships and return control, styles, cell values, merges, splits and links. It can detect mistakes such as a changed destination, wrong cell type or extra populated position. The plan and the output checker share some definitions. Independent tests should therefore include a separate reader and a small set of numbers calculated outside the row generator.

The writer preserves integral values with absolute magnitude at least 10 to the power 15 as text when the exact-integer rule applies. A downstream importer that counts only numeric cells could miss them. For fractional values the cell check uses the finite floating representation formatted to 16 significant digits. Exact decimal evidence should remain available for calculations and investigations. Rounding a workbook display is a product choice. Rounding a retained statistical operand changes a different contract.

### 9.2 Why all four regenerated files had different hashes

A full rebuild using XlsxWriter 3.3.5 produced matching statistical ledgers and four different XLSX digests. Comparing uncompressed package members by name revealed identical member order and exactly one differing member in each workbook, the contents worksheet. There were 378 package members in the monthly book, 370 in the quarterly, 374 in the annual and 21 in the national book. All other uncompressed parts agreed byte for byte.

Both row specifications request a height of 34 points for the contents title. The change at `f59e0e6` explicitly made the verifier account for pixel conversion. The archived files encoded 34. This environment encoded 33.75. `excel_checks._height_matches` explicitly permits the requested points or the corresponding whole-pixel height. For 34 points its calculation yields 45 pixels and therefore 33.75 points. This is a declared tolerance with a narrow domain. It says nothing about tolerating a numerical cell difference.

In a temporary in-memory ZIP copy, I replaced only the title height literal on that sheet, retained each entry's original metadata and order and compared the resulting bytes to the archived object. **All four matched exactly.** No archive or accepted workbook was modified. The exercise isolates the observed byte difference. It does not identify which historical library build made the archived choice, and it gives no authority to alter a file on receipt.

A user can reasonably request a statistically equivalent regeneration, a layout-compatible rendering or an exact copy of a delivered object. This experiment distinguishes all three. For the last request the best recovery material is the original object. If a rebuilt file has a new hash, record it as a new representation with its own checks, even when W1–W3 pass.

### 9.3 Exercise the local publication boundary

`sdk/economic_marts.publish_marts` requires a new direct destination under `wiki`, excludes certain input and control paths, requires both roles, checks the expected file names, common snapshot, audit references, regional ledgers, national layout digest and workbook digests. The default checks the reported completion and top-level deficits. The explicit partial option relaxes that coverage decision. The method stages all four files beside the intended destination, reads each back and renames the staged directory after rechecking the destination.

| ID | Local experiment on disposable copies | Result | Interpretation |
|---|---|---|---|
| J1 | Submit V1 under default policy, then under explicit partial permission | Default refusal. Four files under a fresh destination with permission. | A complete national result cannot compensate for a partial regional one. |
| J2 | Submit one scenario, reuse the destination or mix V1 with V2 or V5 | Refused. The changed date alone suffices to invalidate the combination. | Scope agreement is stronger than interchangeable file contents. |
| J3 | Assemble two fresh, separate calls for the same V1 input | Four files accepted under the partial policy. | Matching evidence suffices here. The calls may be separate. |
| J4 | Change only one workbook, one recorded layout coordinate or the gap ledger | Each failed its corresponding check. | The helper detects these differences against the other returned information. |
| J5 | Change a nested national missing count to 123 while keeping the summary unchanged | Partial installation succeeded. | The installation code does not reconstruct the detailed coverage arithmetic. |
| J6 | On V1 report zero regional missing and a complete regional result while retaining the original detailed deficits | Strict installation succeeded in the isolated control. | The strict check consumes the returned summary. It presumes the original producer supplied a coherent record. |
| J7 | Supply the national workbook and matching file digest from V3 with the other evidence still describing V1 | Partial installation succeeded. The affected amount is 501 in one book and 500 in its regional counterpart. | Agreement between a file and an accompanying digest is insufficient for independent acceptance of the statistical binding. |
| J8 | Raise an exception immediately after the second real staging write | No destination, neither staged file remained after exception handling. | This covers a caught exception. Sudden termination can leave scratch to inspect separately. |
| J9 | Perform the real directory rename, then raise before returning | The call failed. All four expected files were present with exact bytes. Retrying the same destination was refused. | Inspect the destination before deciding whether work is still required. |
| J10 | Submit the full November rebuild | Strict publication refused the macro deficit without creating the destination. Explicit partial publication installed four files. | A real release can be useful with measured gaps, provided a named policy accepts that use. |

J5–J7 test mutable local return values on disposable copies. The independent public-release comparisons in Section 8 found no such discrepancy. The function provides a useful last consistency check in the same trusted computation. An independent reviewer should retain the original expectation separately and verify a single binding over scope, selected evidence, assessment, ordered layout and exact members. For a stronger scientific claim, the reviewer should reproduce the arithmetic on a defined sample or on all affected series. A digest over unexamined assertions cannot establish their truth.

### 9.4 Decide what to do after a failed installation

**9.4.1 Expected destination absent.** Check the operation's state and ensure another writer is not still active. If the expected bytes and selection remain valid, a new attempt may stage the same set. A residual temporary directory alone does not establish an accepted installation.

**9.4.2 Destination present and exact.** Compare the complete member set with independently retained names, lengths and digests. Recover confirmation of physical presence under the relevant owner's rules. Record the uncertain original return. Avoid inventing an earlier receipt or concluding that a separate publication slot moved.

**9.4.3 Destination present with different, missing or additional material.** Preserve both observations and prevent automatic replacement. Distinguish an intentionally derived product, another writer's destination and incomplete material. A later authorised correction should have its own transition and predecessor.

**9.4.4 No independent expectation survives.** The most that can safely be recovered is a new inventory of present files. Reconstruct the expected selection and compare again, or issue a new explicitly qualified result. The installation helper stores the four books only. It returns paths and leaves the audits and ledgers with the caller.

The local staging arrangement makes use of rename semantics [E1, E2]. On a compatible POSIX filesystem a successful rename is atomic with respect to the namespace operation. Transactions across stores, conditional slot updates across concurrent owners, power-loss durability and recipient acknowledgment require additional mechanisms. The tests did not simulate power failure, remote filesystem caching or concurrent directory replacement.

## 10. How delivery and notification survive failures

### 10.1 Three operations have different evidence owners

A product delivery instructs Stratbox to place defined members from an accepted edition under a named destination policy. A data-space transfer offers selected files or an archive to a recipient that participates in a handoff protocol. A notification informs a subscriber of a committed event. These requests may concern one analyst's report. A successful answer to any one of them leaves the others undecided until their own evidence is present.

**10.1.1 Product delivery.** The product intent binds the edition, expectation, member identities, destination scope and any currentness condition. The implementation separates registration, physical member effects, an optional set marker and the canonical delivery receipt. `core/publication/delivery.delivery_aggregate` reads the actual effects again. It rejects a submitted confirmation inconsistent with the observed effect and computes coverage from confirmed keys. This makes the list of expected members consequential after the file writes.

**10.1.2 Data-space transfer.** A lease controls temporary access to selected bytes. An attempt identifies an agreement with a recipient. `sdk/space/results/handoff.plan_send` records durable source keys, order, byte identities, package, compression, target, recipient scope, requested acknowledgment level and preconditions in a separate journal before allowing any mutation. A merely leased selection is insufficient for this durable plan. A second offer of the same durable inputs can serve the original plan. A fresh attempt can legitimately send the material again.

**10.1.3 Notification.** An event selection binds the subscription, source stream, committed fact, channel route and payload. The channel cannot decide whether a product was accepted. An acknowledgment establishes only the level the channel actually reports. Human reading, agreement and action require separate observations.

### 10.2 Delivery can be confirmed while one requested member failed

In the managed implementation, required coverage and the requested marker decide completion. The aggregator gives confirmation priority when those conditions hold. If they do not hold, unresolved effects take precedence over a simple partial or rejected outcome. With no remaining uncertainty, a confirmed or unattempted member can leave a partial result. A set of definitive rejections can yield rejection.

| ID | Situation exercised in `test_product_delivery.py` | Authority after the event | Correct response |
|---|---|---|---|
| B1 | A valid required member arrives. An optional member fails. | Required coverage can be complete and delivery confirmed. The optional failure is still visible. | Report the exception separately. Change the expectation if this member must become mandatory. |
| B2 | A later destination conflicts after an earlier member was confirmed. | The prefix remains confirmed. The whole requirement is unresolved or partial according to the actual observations. | Preserve the prefix. Resolve the specific destination condition. |
| B3 | The edition is withdrawn between writes. | An earlier write remains a historical fact. A new send can be refused, leaving another member unattempted and the set marker absent. | Reconcile existing effects and require a new eligibility decision for a new send. |
| B4 | A physical acknowledgment is lost and the edition is subsequently withdrawn. | The provider can still establish the earlier write by exact identity. | Read the existing effect. Reconciliation of history does not authorise another delivery. |
| B5 | The set marker's acknowledgment is lost. | The individual confirmations survive. The outstanding effect belongs to the marker. | Reconcile that effect without copying confirmed data again. |
| B6 | The canonical record committed but the caller missed its response. | The registered delivery identity can recover its committed record. | Read or replay that exact identity and compare the receipt. |
| B7 | A caller asserts success without the observed physical evidence. | Aggregation refuses the unsupported claim. | Investigate the physical owner. A report assembled by the caller is insufficient. |

The marker makes sense for a reader that understands the marker protocol. A consumer that reads the first available file can still see an incomplete set during member-by-member delivery. For such a consumer, immutable edition directories and a conditional update to a current pointer are preferable when the host can provide that operation. Where the destination only supports independent writes, describe the actual exposure window.

### 10.3 The sender dies after the recipient has committed

`tests/integration/space/test_transfer_restart.py` contains a stronger test than an ordinary exception. A child process writes to a controlled recipient which persists the member and intent, then exits with code 47 before the sender obtains a normal return. A later source becomes visible. Recovery removes the disposable payload after advancing the cleanup clock, opens the data space read-only, retrieves the original plan and resolves the interrupted member against the recipient. The test deliberately disallows restaging when no bytes remain to be sent.

| ID | Original selection and form | Test interruption, zero-based | First lookup | Recipient writes during recovery | Repeated resume |
|---|---|---|---|---|---|
| K1 | January as one file | After member 0 | 0 | None | Same confirmation, no write |
| K2 | January–March as individual files | After member 1 | 1 | Only member 2 | Same confirmation, no write |
| K3 | January–March as one compressed ZIP | After payload 0 | 0 | None | Same confirmation, no write |

All three delivered exactly the original plan at level `stored`. The subsequently added April file was excluded. The tests also check removal of disposable payloads and the absence of an accidentally retained ZIP in the data root or transfer journal. Recovery depends on the durable selection and a recipient capable of answering the relevant question. It does not follow from a retry counter.

For `accepted` the sender requires valid evidence at the agreed level after the payload has been consumed. For `stored` it additionally compares an independent recipient lookup, including the stable receipt identity. A lower acknowledgment, different recipient, missing consumption, wrong length, digest or attempt cannot establish storage. A failed lookup after an uncertain send does not prove that the write was absent. The operation must remain unknown until the evidence changes. This distinction also applies when designing an HTTP adapter. RFC 9110 restricts automatic retries of non-idempotent methods without additional knowledge [E3]. The tested handoff is an application protocol with its own evidence.

The destination can advertise an atomic batch or a succession of member operations. The former binds one condition and all payloads. The latter preserves progress per member. The recipient must enforce the expected condition at the mutation itself. A preliminary check on the sender cannot prevent another writer changing the target in between. The transfer tests include that race, changed destination identity, foreign acknowledgments and an invalid plan rejected before recipient access.

### 10.4 A successfully delivered file can accompany a failed or cancelled run

The analytical workspace tests inject narrow task implementations to isolate lifecycle behaviour. These are tests of the host contract, independent of the financial content of the supplied tables.

| ID | Experiment in `test_analytical_run_lifecycle.py` | Observable result | Why it matters |
|---|---|---|---|
| A1 | Declare two issues, process one, allow the other to be missing, deliver a book. | Partial execution, partial coverage, readable book. | The report can be useful under a declared partial policy. |
| A2 | Process both issues, deliver one book, fail another required product. | Failed execution, complete issue coverage, one confirmed and one failed delivery. | Repeating acquisition would target the wrong problem. |
| A3 | Cancel after a confirmed write and before a new calculation phase. | Cancelled execution, readable confirmed file, two unattempted issues. | The cancellation prevented future work and preserved earlier evidence. |
| A4 | Exit process 73 after physical delivery and before registering its confirmation locally. | The product record initially says initiated and the final manifest is absent. Reopening confirms the same effect and bytes. Execution remains failed. | Repairing one effect cannot retroactively complete unfinished task obligations. |
| A5 | Raise in the logical caller after the physical operation returns its receipt. | Failed run with a confirmed download, also visible after reopening. | A valid artifact must remain discoverable even when the final orchestration fails. |

The product record, journal and accessible file answer related but different questions. A missing manifest can be repaired from stronger evidence in these routes. A copied manifest detached from the underlying state cannot be assumed to provide the same authority.

### 10.5 Notification failure is an independent result

`test_product_notifications.py` publishes one edition, replaces it and withdraws the historical edition. The current reference remains the second edition. Preparing a subscription against the journal page yields three intents in event order, linked to the first, second and first edition respectively. Preparation makes zero channel calls. Replaying the same page reproduces the same intents.

The first delivery loses the channel response. A second call for that intent also returns unknown. The channel was contacted once in total. All three intents are still pending in the test state. A changed route or changed payload conflicts with the original intent. A generic subscription over the notification-only execution produces no recursive notices. A separate control retains a confirmed product delivery and a materialised external manifest while a notification fails.

The desired UI can therefore say **“The report was delivered. Notification has no confirmed receipt.”** The client should identify the committed event and offer channel reconciliation. If the recipient cannot resolve the uncertain contact, an intentional new message needs a new, explicit decision about possible duplication. Republishing the report to generate a second notification would create a false release history.

## 11. What clients can observe and recover

### 11.1 The execution surface changes the lifetime of the evidence

| ID | Surface and entry | Runtime, dependencies and access | Where the result and journal live | Recovery after session loss |
|---|---|---|---|---|
| S1 | Direct Python using `StrategyBox`, an analytical workspace or `DataSpace` | Python 3.11 or newer per the reviewed package. Choose the active extras and providers for the operation. HTTP is optional for local inputs. | A service session may be temporary. Persistent workspace, space or managed service profiles retain different evidence. Result or offer lifetimes matter. | Use the matching persistent owner, run ID and effect references. In-memory-only selection and scratch may require recomputation. |
| S2 | Clean notebook executed from the first cell | Identify the kernel and actual code location, fix task, input mode and root, then check active requirements and run preview. Source bootstrap and publisher access are separate choices. | Variables, printed text and cell output describe one kernel. The underlying SDK owns run evidence. Preview can initialise control files. | Re-establish the environment and root, then use the recorded run ID. A saved output cell alone cannot recover a lease. |
| S3 | Jupyter with a local source and data root | The kernel's Python and filesystem permissions decide access [E4]. The public template starts in preview outside the hosted quick path. A local checkout and local materials permit an offline request. | Persistence depends on the mounted directory and host retention. The server, kernel and user workstation may see different files. | Reopen the same retained state with compatible code. A second kernel must respect active writers, host policy and directory binding. |
| S4 | Hosted Colab using the public example | A fresh online bootstrap can fetch the pinned source. A publisher may be unreachable even after bootstrap. The regional quick selection is a first check with deliberately limited input. | A hosted runtime has finite life [E5]. Local runtime paths, scratch and kernel memory can disappear while the notebook document remains. | Keep an independently retained root or export the intended deliverable and receipt before losing the runtime. Recreate the environment and reopen the root where possible. |
| S5 | Machine client using SDK descriptions, prepared plans and progress or result views | Resolve target, action, access and provider requirements. A client can request an offline task. Viewing a description need not perform a source acquisition. | Bounded views reference underlying runs, effects, pages and revisions. The application owns its transport and any cache. | Resume a valid continuation, reopen the exact result or requery by identity. Missing pages or truncated fields cannot be counted as empty. |
| S6 | Plain records folder with `pin_records`, `build_marts` and optionally `publish_marts` | Explicit CSV manifest, local Python, relevant readers and XLSX writer, enough temporary space. The build disables HTTP. No space initialisation is required by these functions. | The pinned mapping, full audits and evidence are caller-owned. Local installation writes the four workbooks. A durable run journal for this operation is a host decision. | Preserve manifest, sources, selection policy and audit alongside immutable member references. With only files, validate present bytes and narrow the claim accordingly. |

A notebook is a client document. Jupyter and Colab are execution environments. The same template can run under either while using a different code origin, selection and storage lifetime. Conversely, a Python process and a machine client can operate against exactly the same durable state. Designing a new statistical pipeline per surface would obscure these differences and duplicate the rules that ought to agree.

### 11.2 What a clean kernel actually needs

The reviewed package declares no unconditional third-party dependencies and specifies optional groups. That statement covers the base installation. Workbook and archive tasks can require third-party libraries. `sdk/notebook_requirements.py` and `tests/integration/notebook_tasks/test_kernel_requirements.py` provide a request-specific distinction.

| ID | Task | Default optional groups in addition to `notebooks` | Input-dependent change |
|---|---|---|---|
| DEP1 | `cbr_originals` | `http` | Local acquisition avoids the publisher client. |
| DEP2 | `escrow_history` | `http`, `dataframe`, `excel`, `excel-legacy` | Local books still require their readers and the output writer. |
| DEP3 | `industry_apk` | `http`, `dataframe`, `excel`, `excel-legacy` | Source dates and retained files constrain the request. |
| DEP4 | `frank_rg` | None in this selection contract | Require the supplied local material and a suitable root. A missing user file is a missing prerequisite. |
| DEP5 | `dbf_csv` | `http`, `rar` | A direct DBF or ZIP-only selection can omit RAR. |
| DEP6 | `banking_forms` | `http`, `dataframe`, `excel`, `dbf`, `rar` | ZIP or DBF can omit RAR. The semantic reader still needs DBF support. |
| DEP7 | `kep2` | `excel` | Supply the local input set. |
| DEP8 | `regional_mart` | `http`, `dataframe`, `excel`, `excel-legacy`, `rar` | The three-measure pilot uses only `excel` here. Local preparation or a selected snapshot removes HTTP from the managed request. |

Local requests remove the HTTP group while preserving the needed readers. Reopening through the notebook selection projects only `notebooks`. This distinction concerns the requirement check. A compatible runtime, accessible state and a usable code source are still needed. A RAR package import does not prove that the host can decode a compressed member. The applicable reader must be available for that format.

The public examples check prerequisites. A clean runtime that lacks them can stop before any statistical work occurs. The reviewed public cells do not install dependencies automatically. A host may provision them beforehand or enforce a stricter installation policy. Record the interpreter, loaded code and selected distribution versions after any environment change. A successful package operation in a different interpreter is weak evidence about the running kernel.

### 11.3 A local notebook experiment with a real session boundary

**11.3.1 Conditions.** I executed the six code cells of `examples/notebooks/Stratbox_Regional_Mart.ipynb` in order in three fresh Python subprocesses. Each started an `ipykernel.inprocess.manager.InProcessKernelManager` and executed the original cell text through the kernel shell. The harness assigned the test settings after the first configuration cell. There was no prior notebook variable state. The code source was the reviewed local checkout, the host policy offline and the data root an absolute temporary directory. The environment had the required packages. This is a local kernel test. Socket restrictions prevented the separate transport experiment, so it establishes neither browser behaviour nor hosted execution.

The selected profile was `ru-core` with one worker, cutoff 1 February 2020 and end date 31 December 2019. The initial data root held only `regional-archive/2020-01-01_1-YUR.csv`, using the first five fields of V1 and the country row with 500, empty and 0. No other input was supplied.

| ID | Fresh process | Observed outcome |
|---|---|---|
| O1 | Preview with `PREFLIGHT_ONLY=True` | Closed review with 31 decisions, one admitted and 30 missing. No run ID or books. The root now also contained `_registry` and `.stratbox`. |
| O2 | Execute with the same input and preview off | A partial result, one run ID and three readable local books. Their SHA-256 prefixes were `313850066e16`, `55ffc5d6107f` and `f997accb9076`. The list of externally published paths was empty. |
| O3 | After closing, copy the complete root to a different directory, remove the original test root, start a new process and set `OPEN_RUN_ID` | Same run ID, outcome and all three full digests. The reopened result required no second acquisition. |

The initial inspection attempted to call `result.downloads()` after the notebook had closed its space. It raised a closed-space error. `sdk/notebook_tasks.run_regional` obtains the returned book paths while the space is open. Reading the existing `books` paths or reopening by run ID exercises the intended lifetime. This is a concrete distinction between a still-readable file and an expired service handle. The relocation test covers a closed, internally consistent local root. It does not justify copying live state between active writers.

### 11.4 Three sources of misleading success messages

**11.4.1 Code origin.** The regional template embeds source revision `0db2bf2c28e6455faaa27b417838fcf0ff53f253`. This predates the economic route reviewed here. The local test explicitly loaded the reviewed source. An online run fetching the template pin and a local run against a newer checkout must report their actual loaded revisions separately. A notebook title cannot prove that the code includes a particular route.

**11.4.2 Profile.** In hosted quick mode the template selects `ru-core-escrow` and requests `cbr.funding.funds_org` as its network target. That can validate acquisition and the path to a partial regional edition. It cannot certify the full national cascade. Likewise `sdk/analytical/machine.analytical_task_catalog` describes the offline regional pilot at the outer action while the managed entry describes period profiles and their inputs. A form that reads just one of these fields could expose the wrong operation.

**11.4.3 Publication.** `sdk/notebook_client.py` treats external sending separately from local result presentation. It checks the report for the matching run, a positive number of expected files, all confirmations, a release and primary paths of the expected role among the reported paths. Partial sending can expose a list of confirmed paths and still raise `PUBLICATION_UNCONFIRMED`. Failed, cancelled and unknown computation are handled separately. A partial computation can be admissible under a particular policy while a partial transfer of required members cannot fulfil a complete delivery request.

Machine clients should expose the same distinctions. `sdk/analytical/machine.analytical_result_view` differentiates execution outcome, coverage, product delivery, current availability and primary status. It pages products with a default of 50 and a maximum of 200 per request. `sdk/machine.py` bounds ordinary projections and marks capacity limits. The tested machine views preserve exact decimal descriptions, distinguish truncation from absence and avoid inferring a successor or a complete dependency set from an incomplete view. Fetch the relevant continuation under its binding before offering an operation that depends on the full selection.

## 12. Where repeated work costs time and space

### 12.1 Measure the full and standalone calculations separately

Two fresh processes read the same 488 local CSVs, compressed the selection, verified its identity and called the reviewed SDK. Each used a maximum plan size of 512 MiB, admitted plan and retained limits of 1,024 MiB each and configured parallelism of four, matching the public consumer settings. An additional preparation under the ordinary settings returned a prepared plan. I did not execute that plan and draw no conclusion about which limits are minimally necessary. The following times are monotonic wall-clock intervals on this Linux host. The peak is the process high-water resident set reported in KiB.

| ID | Call | Pin from local files | Build from validated selection | Peak KiB | National result |
|---|---|---:|---:|---:|---|
| Z1 | `build_marts(records, scenario="both", settings=settings)` | 29.7 s | 647.3 s | 678,828 | 137,442 workbook bytes, 5,608,636 audit bytes |
| Z2 | `build_marts(records, scenario="macro", settings=settings)` | 27.3 s | 446.0 s | 679,300 | Exactly the same workbook and audit bytes |

The two local national workbook hashes were `60bb2d9f744f4b1bb1abe175a22d46682751e7eaff9388545e7cfa5fe1f99e1f`. Both audit hashes were `0675f736e6a0b7ae85a39584e1e6264d117c46ef24eea48e4a1a7fcdb7bdc732`. I also compared the byte streams directly. This agreement includes the trace and exclusions. It is a much stronger route-equivalence test than opening the two sheets and looking at the last value.

The table excludes data retrieval from the original publishers, checkout, imports, extra validation between pin and build, inspection and publication. There was one measured build of each kind. They overlapped with other local work, used different temporary storage, including memory-backed scratch for the standalone call, and may have benefited from different filesystem caches. The difference therefore combines several effects. Both routes did substantial common work and had similar process peaks. Memory-backed files, caches and other processes are outside that single-process number.

### 12.2 What to retain before trying to optimise

| ID | Measured material | Bytes | Use on a later request |
|---|---|---:|---|
| Z3 | Raw selected CSVs | 3,397,192,365 | Reinterpret or verify a changed eligibility, classification or calculation. |
| Z4 | Payload fields after optional compression, 302 compressed tables | 101,784,331 | Reuse a validated selection with the manifest and original identities. This excludes object and serialisation overhead. |
| Z5 | Compressed regional observations | 23,473,912 | Trace facts, including the national projection. |
| Z6 | Compressed gap records | 87,398 | Explain required positions for which no value was admitted. |
| Z7 | Regional and national audits combined | 10,521,876 | Establish selection, diagnostics, membership, coverage and representation references. |
| Z8 | All four locally rendered XLSX files | 6,561,730 | Inspect, restore or distribute these exact representations. |

The compressed payload fields are approximately 3 percent of the original CSV bytes for this selection. The two compressed ledgers and two audits together occupy 34,083,186 bytes, about 5.2 times the four books. This ratio helps explain the temptation to keep only the visible files. Retaining those files alone discards the cheapest existing evidence for answering many later questions. A compact public summary can coexist with a retained detailed record under a separate policy.

The writer's constant-memory mode flushes rows sequentially [E6]. It bounds a particular part of XLSX writing. Pinning, decompression, parsing, the temporary matrix, evidence, output buffers, checking and the executor still consume resources. The observed standalone peak is a counterexample to assuming that requesting one book instead of four necessarily divides working memory by four.

### 12.3 Recalculate only the decisions that could have changed

This table is a proposed invalidation policy. Current complete rebuild and existing replay routes remain the baseline against which any finer reuse must be tested.

| ID | Change | Earliest decision to revisit | What may remain valid, subject to proof |
|---|---|---|---|
| Z9 | Recipient response lost | Exact recipient effect | Accepted edition, source material, computations and previous confirmed members |
| Z10 | Notification channel unavailable | Notification intent and channel observation | All reported product and delivery events |
| Z11 | One stored book lost | Availability, then retrieval of the accepted bytes | Scientific assessment and publication history. A newly rendered representation needs its own identity check |
| Z12 | Caption, colour or permitted row height changes | Product layout, render and closed-file checks | Selected observations, coverage if eligibility is unchanged, and the original accepted file as history |
| Z13 | Units of display change | Scale conversion, format and product checks | Raw amounts and native-unit facts. Ratios using rounded output require separate review |
| Z14 | One monthly flow corrected | Affected source observation, overlapping quarter and year, subsequent calculations and consumers | Other periods with disjoint dependencies. Any changed series membership requires replanning the layout |
| Z15 | One stock closing observation corrected | Endpoints that use it and downstream lagged or growth calculations | Other endpoints whose operands did not change |
| Z16 | Geography or perimeter classification changes | Every affected assignment, comparison, derived operand and territorial obligation | Physical source bytes. Previously accepted historical editions remain identifiable |
| Z17 | Availability moves across a forecasting cutoff | Knowledge eligibility, then dependent inputs, series membership and assessment | Later descriptive books may remain numerically identical, as in V5 |
| Z18 | Observation ledger and gap ledger come from different selections | Evidence binding | Stop reuse. Obtain one coherent pair or resolve the affected selection again |

The first proposed optimisation is an explicitly verified reuse path for the resolved regional evidence when a national projection is requested later. The graph already passes this evidence in a combined run. The ordinary standalone SDK entry recomputes when given regional records. A future reusable result needs the selection, source membership, coverage, both ledger digests, method and reference identities and the projection contract. A digest hit alone cannot establish compatibility.

Test the optimisation against a full rebuild on the November selection and V1–V8. Compare numerical values, statuses, gaps, layout, source trace, coverage and outcome before timing it. Add a changed reference, an omitted contribution to a flow and an altered cutoff. Count source reads, temporary bytes, CPU, peak process and total host memory and time to the first useful answer. If the cache lookup costs more than a native-only request, bypass it for that request.

## 13. A proposed common contract for products

### 13.1 Choose a contract by the consumer's decision

A universal model can be small if its common part describes obligations and evidence. The selection, scientific method, representation, decision to accept, storage and delivery remain separately replaceable. The proposed common part is an interpretation layer over existing authorities. It creates no additional source of truth for a product already managed by a ledger or a space.

| ID | Approach | What it handles well | Limiting case | Decision proposed for review |
|---|---|---|---|---|
| ALT1 | Always emit files and a success flag | Small exports, temporary exploration, easy integration | V2 loses a series. J9 leaves installed files after a failed return. | Retain as a presentation convenience only for a stated file-level request. |
| ALT2 | Require a managed edition and current slot for every result | Correction, withdrawal, history and centralised review | A one-time panel, anonymous preview or offline folder can require substantial unused state. | Make these mechanisms mandatory when promising managed history or currentness. |
| ALT3 | Route all consumers through an integrated database | Repeated analytical joins and reusable derivations | Direct FNS alignment, retained records and the full four-book build already work without that dependency. | Allow an integrated snapshot to be an evidence source when useful. Keep direct qualified routes. |
| ALT4 | Keep each client responsible for its own rules | Fast adaptation to local storage and presentation | Different clients can silently pick different dates, coverage denominators or retry behaviour. | Give the host control of capabilities, placement and retention. Keep shared statistical and effect semantics in the core. |
| ALT5 | Declare the required outcomes explicitly and bind each to its competent evidence | Simple and managed use, independent progress, recoverable effects and a common client explanation | Requires typed adapters and comparison tests across existing routes. | Preferred candidate. Start with existing receipts and probes. Add new persistent records only for missing promises. |

The decisive question is what the user must be able to do tomorrow. For a one-time extraction the answer might be “open this CSV”. For a recurring report it might be “prove which observations were accepted, correct them and tell me which recipients saw each edition”. Those requests share source interpretation and can share rendering. Only the latter requires a historical publication and distribution contract.

### 13.2 Keep seven evidence-bearing objects distinguishable

The following names describe logical responsibilities. They propose responsibilities that existing SDK types and storage can often cover. A small operation can hold several objects in one in-memory value. A managed implementation can bind existing references instead of duplicating their contents.

| ID | Object | Minimum information needed for the stated decision | Existing place to seek authority |
|---|---|---|---|
| OBJ1 | Product request | Product and use, scope, required and optional roles, alternatives, membership policy, due periods, allowed gaps, representation and requested effects | Target, profile, independently authored expectation, explicit goals and host choices |
| OBJ2 | Resolved selection | As-of cutoff, display horizon, ordered source issues and digests, availability basis, reference and method identities, rejected candidates and selection rule | Pinned records or space snapshot, domain evidence and qualifications |
| OBJ3 | Statistical result | Stable metric, territory and perimeter, time coordinates, units, value or status, parent coordinates, calculation and gap evidence | Domain data, aligned observations, derived records, matrix or integrated facts |
| OBJ4 | Representation | Intended member, content reference, profile, layout identity, mapping to coordinates, file name, size, digest and reader check | Product member, rendering assessment or checked economic output |
| OBJ5 | Acceptance decision | Exact requested scope, selection and member bindings, assessed denominators, scientific and operational findings, permitted use, policy and decision time | Managed edition acceptance, verified regional commitment or explicit external review |
| OBJ6 | Publication decision | Slot if applicable, observed predecessor and generation, transition intent, new reference, time and relation to earlier editions | Canonical product transition, space commitment or named host publication authority |
| OBJ7 | Distribution record | Exact parent object, target, payload and acknowledgment level, precondition, stable attempt, member effects, marker, evidence and remaining work | Managed delivery, recipient transfer journal or separate notification state |

A channel intent and a file transfer can both be represented as distribution records, but they have distinct subjects, evidence and retry policies. The channel payload refers to a committed fact. The file transfer refers to exact member bytes. The event that triggers the message must never depend on a successful message about itself.

Only the obligations explicitly requested should be required. If no edition was requested, publication is **not requested**. If an edition was requested but execution never reached that phase, publication is **not attempted**. If the operation might have committed, publication is **unknown**. These three answers have different next actions. An adapter that provides no observation should state that limitation instead of deriving an answer from silence.

### 13.3 A concrete acceptance rule for the economic report

**13.3.1 Freeze the expectation before the numerical run.** Choose horizon, cutoff, source requirements, country perimeter, native families, minimum national key set and authorised additions. Specify three regional roles and one national role. State whether gaps are acceptable for inspection, distribution or replacement. Record any comparison basis for the prior edition. A promise to include “all available Russian series” is an explicit discovery rule. A promise to maintain a standing panel requires a separately approved list.

**13.3.2 Resolve and explain every relevant position.** Keep facts and dispositions distinct. A suppressed position, an unpublished closing date and a missing input to a required sum all produce an empty spreadsheet cell. A user resolving the problem needs different responsible parties. When a new series is first admitted, assess its effective start and applicable frequencies. Do not generate a retroactive backlog merely because the display begins in December 2019.

**13.3.3 Verify the binding before making the set available.** Reconstruct counts from the detailed coverage and check the gap and value evidence for the policy's required scope. Reconcile all projected national keys to the regional ledger and native families. Compare the prepared and emitted layouts. Bind the four exact members and the decision to one independently retained expectation. J5–J7 show why an incoming mutable summary cannot be the only source of that expectation.

**13.3.4 Select the appropriate disposition.** A structural conflict such as incompatible selections blocks a coherent four-book edition. A known missing observation can be accepted for a specifically authorised partial use. An open inventory requires a claim bounded to what was observed. An unknown write requires reconciliation. None of these decisions can be implemented safely as a generic “continue anyway” switch.

**13.3.5 Preserve the current edition deliberately.** A review copy can be distributed with explicit limitations and its own identity without moving a recurring production slot. A correction that should replace the slot requires its own transition against the observed predecessor. A historical reproduction should preserve both the knowledge cutoff and the original selection. A correction to statistical content, a display-only replacement and an enriched product from two inputs deserve distinct relations. The distinction between a revision and a more general derivation also has a precedent in PROV-DM [E7]. No adoption of an external provenance schema is required.

### 13.4 A release record small enough to use from a folder

For an ordinary folder the minimum useful durable record can be a single retained manifest with references to large evidence objects. It need not appear beside the four visible books. A host that keeps only four visible names can keep review evidence in its own retained publication history. Use the edition identity to resolve separately stored evidence even after the visible current path has changed.

| ID | Record group | Example for the examined base release | What the client must withhold if missing |
|---|---|---|---|
| REC1 | Selection | November 2026 horizon, 24 December cutoff, 488 selected digests, snapshot beginning `19f56c` and actual implementation | Reproducibility and any claim about historical availability |
| REC2 | Membership | 40 native keys, 78 admitted country keys, 15 exclusions with causes and an explicit prior-set comparison | Assurance that the recurring panel is unchanged |
| REC3 | Obligations | 947,337 regional positions, 13,100 national, deficits 12,245 and 262, unresolved entries and no rejected input | Complete coverage or a policy-specific exception |
| REC4 | Files | Three regional roles and a national role with independent names, lengths and digests, exact layout and evidence references | Claim of exact material identity |
| REC5 | Decision | Which use admitted the partial result, what remained unresolved, who or what owned the decision and when | Claim of acceptance for that use. The observed partial override alone establishes only the installation choice |
| REC6 | Effects | Per destination and attempt, actual members, marker if required, confirmed level and pending evidence | Confirmation of delivery or contact |
| REC7 | Relations | An extended book points to H1 and H2, preserves the mapping and records H3 | Attribution of the extension to either input alone |

If two consumers expect different memberships, use distinct scopes. If they need the same accepted facts in two formats, bind two representations to one qualified content occurrence when allowed. If one adds its own indicators, issue a derivative with the extra input. If one merely places the same bytes elsewhere, retain a delivery record. These four decisions avoid turning a change of destination into a new scientific method.

### 13.5 How a new developer would extend the system

| ID | Change request | Decision owner and minimum changes | Discriminating acceptance test |
|---|---|---|---|
| ADD1 | Add a Russian value for an existing territorial metric | Verify domain country evidence and perimeter. Check regional role, catalogue policy, display scale and ordering. The national selector can reuse the resolved row. | One fixture with zero, one with only a subject, one with history but a missing latest month. Compare both routes and the membership delta. |
| ADD2 | Add a measure available only nationally | Define native series, issue selection, units and frequency eligibility. Specify heading, group and expected membership under the relevant family. | A quarterly publisher figure differs from the sum of months. An explicit revision differs from a later omission. |
| ADD3 | Add a derived density or growth measure | Give the domain or shared calculation a typed result, formula, operand scope, period, denominator and gap rule. Persist reusable derivation evidence where requested. | Change perimeter or formula while keeping names fixed. The previous derivation cannot silently satisfy the new scope. |
| ADD4 | Insert a consumer-specific table | Define a separate projection or derivative, bind upstream members and additional sources, keep a row map and check preservation. | Reapply the same appendix, then change one source row. Detect duplication and an unexpected modification of the base. |
| ADD5 | Add another recipient | Declare capability, target scope, preconditions, acknowledgment level and lookup semantics. Reuse accepted member references. | Stop after the recipient commits, change the visible source set, then recover with zero duplicate confirmed sends. |
| ADD6 | Add another presentation client | Consume bounded views, explicit continuations and durable result identities. Keep local placement and access in the host. | Preview in one session, reopen in another, then remove a member. Preserve execution history and show changed availability. |
| ADD7 | Add a notification channel | Bind subscription, exact source fact, destination route, payload and acknowledgment or lack of lookup. | Lose the first response. Replaying a journal page must neither republish nor silently duplicate an uncertain notice. |

A shared contract is successful if these additions have local consequences. For example, an extra destination should not affect the national catalogue, and a new source unit should not require special code in every notebook. A test demonstrating that the common route changes an unrelated published value is grounds to narrow or reject the proposed abstraction.

### 13.6 Recommended order of investigation before implementation

1. **Establish the product expectation.** Agree the minimum national set, effective dates, allowed removals and partial-use policy. Replay V1–V8 and the two public membership changes. This decides what a later implementation should protect.
2. **Make the existing evidence comparable.** Prototype a read-only common view over one managed product, a regional space result and the four-book return. Compare request, coverage, availability, effect identity and recovery. Preserve fields that have no counterpart.
3. **Test independent admission.** Verify retained bindings and the full set of required cells for the economic route. Include J1–J10 and the height variance. Establish which claims require byte equality.
4. **Test recovery across owners.** Combine a corrected edition, interrupted recipient write and failed alert in one controlled scenario. Prove that the user can distinguish the old recipient copy, the corrected current edition and the unresolved alert.
5. **Optimise after equivalence.** Measure retained evidence reuse against a fresh build. Keep it only if the semantic checks remain valid, the performance benefit persists and the retention requirement is acceptable.

These are proposed validation steps. They create no new rollout requirement for the already working one-shot or managed routes.

## 14. How to reproduce or disprove the results

### 14.1 Local scope and selected tests

The reference implementation is the commit in the introduction. Compared to `ba5fe9512f6d78f48f1302aa0f62aec7d4f9cb1c` the five changed files are research documents. This permits comparison on a common implementation. All calculations, tests, controlled interruptions and temporary installs described here ran locally. No remote workflow, live recipient, production publication or real notification was used.

The environment was Linux, CPython 3.12.16 and pytest 9.2.0. The calculation environment included XlsxWriter 3.3.5, openpyxl 3.1.5, pandas 2.2.3, NumPy 2.3.5 and HiGHS Python bindings 1.16.1. Additional packages in an isolated import directory for the notebook and follow-up checks included requests 2.34.2, urllib3 2.8.1, ipykernel 7.4.0, jupyter-client 8.10.0, legacy spreadsheet and DBF readers. Optional requirements differ by task.

| ID | Selection, counted once | Passed | Failed assertions or exceptions | Setup errors | Skipped |
|---|---|---:|---:|---:|---:|
| RUN1 | A, standard managed product routes, shared and core contracts | 212 | 9 | 3 | 0 |
| RUN2 | B0, FNS harmonisation in a separate process | 10 | 0 | 0 | 0 |
| RUN3 | B, goals, evidence, integration, transfer, journal and notifications | 224 | 1 | 0 | 0 |
| RUN4 | C, regional and economic projections and recovery | 196 | 0 | 0 | 1 |
| RUN5 | D, notebook requirements, generation and analytical workflow | 190 | 0 | 0 | 0 |
| RUN6 | E, machine projections, preflight, evidence and supersession | 34 | 0 | 0 | 0 |
| RUN7 | **Selected runs, 880 cases** | **866** | **10** | **3** | **1** |

The selection covers the relevant routes and leaves the rest of the repository untested here. The ordinary commands below use Bash expansion from the repository root with the selected packages available. Separate invocations matter because two FNS test packages can collide in one import namespace. B0 was separated after a collection error. A first run of D with missing HTTP dependencies had 179 passes and eleven failures. Repeating D with the dependencies available gave the result above. Those retries, diagnostics, additional corpus probes and in-memory controls are excluded from RUN7.

```bash
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
A=(tests/integration/standard_routes/test_product_*.py
   tests/core_target/products tests/actions_target/test_product_contracts.py
   tests/unit/shared/test_product_lifecycle_contracts.py
   tests/integration/standard_routes/test_statistical_products.py)
B0=(tests/domains_target/fns/test_harmonisation.py)
B=(tests/integration/space/test_{transfer_*,zip_delivery,universe_transitions}.py
   tests/integration/space/fns/test_{goal_*,regional_parity,detached_records,reference_routes,shared_execution}.py
   tests/core_target/test_{notification_*,recovery_notification_review,journal_retention}.py
   tests/integration/standard_routes/test_journal_delivery.py)
C=(tests/integration/standard_routes/test_{economic_marts,country_projection,regional_*}.py
   tests/integration/space/test_regional_*.py)
D=(tests/integration/notebook_tasks/test_{generated_notebook_cells,kernel_requirements,source_delivery,task_routes,dependency_report,analytical_run_lifecycle,parallel_admission,progress_diagnostics,notebook_shared_directory}.py
   tests/sdk_target/test_notebook_progress.py
   tests/integration/standard_routes/test_notebook_task_equivalents.py)
E=(tests/sdk_target/*machine*.py tests/core_target/lifecycle/test_supersession_machine_view.py)
python3 -m pytest -q -p no:cacheprovider --tb=short -rs "${A[@]}"
python3 -m pytest -q -p no:cacheprovider --tb=short -rs "${B0[@]}"
python3 -m pytest -q -p no:cacheprovider --tb=short -rs "${B[@]}"
python3 -m pytest -q -p no:cacheprovider --tb=short -rs "${C[@]}"
python3 -m pytest -q -p no:cacheprovider --tb=short -rs "${D[@]}"
python3 -m pytest -q -p no:cacheprovider --tb=short -rs "${E[@]}"
```

### 14.2 Account for all thirteen unsuccessful cases

I isolated the first disagreement and then varied only the relevant synthetic input or definition in a separate interpreter. No test or production file was edited. A successful control can localise the disagreement. It cannot turn the original failing test into a pass.

| ID | Unaltered result | Diagnostic control and result | Scope of conclusion |
|---|---|---|---|
| FAIL1 | Six failures in `test_product_domains.py` for SME and fiscal products. `source.context_conflict` occurred in the material transition before the intended scientific assertions. | The fixture asserts asset `main`. `actions/model/transitions.check_value` compares it with `statistics` for SME, `annex3_monthly` for the monthly federal budget annex and `movement_workbook` for NWF flows. Using the three declared asset IDs in the in-memory fixture let five cases pass. The positive SME baseline then failed qualification. | The asset-coordinate disagreement occurs before the liquid-assets calculation. The two independent NWF role tests reached their assertions under the corrected fixture. |
| FAIL2 | The positive SME case from FAIL1, the mixed retained/acquired cascade failure and three setup errors in product commit and reliance checks have a further concern in common. | The SME fixture reports `fns.sme.geography_alias_differs` and partial coverage. In the baseline with the corrected asset, substituting `complete_sme()` produced complete coverage and a passing test. Substituting that material for the finite `SourceHTTP` data also let the mixed case and all three blocked checks pass. | One of the six failures above has two causes. Count only the additional mixed failure and three setup errors here. A complete-content policy cannot be tested as a positive case using an already partial dataset. |
| FAIL3 | Two SORS failures, a baseline product entry and fresh-process native reopening. `definition.invalid_transition` occurs while creating the synthetic operation. | `tests/product_domain_fixtures.py` replaces the original inputs with `bundle` while inheriting declarations for the original ports. `validate_ports` refuses them. In memory, describing the test-only operation as unclassified with `function=None` and `transitions=()` let both controls pass. | The control reaches the narrow reconstruction and reopening assertions. It omits automatic planning classification and cannot validate the original production entrance. A proper fixture should declare the test operation's real ports. |
| FAIL4 | One FNS separate-versus-joined comparison fails with `goals.read_outside_policy` when the new external-only request is constructed. | Reset inherited per-goal `read_from` values to `None` in the external-only control so that fresh goals inherit that request. Facts agreed. Index, asset and extraction counts each changed from three separate to two joined. | A previously normalised goal can carry an effective policy. The control demonstrates sharing under equal policies. It does not establish that the wider original request is valid. |

The initial failures are reproducible disagreements between particular fixtures and the reviewed contracts. They deserve maintenance attention even when the stricter behaviour is desirable. The production adequacy of a specific publisher dataset cannot be inferred from a synthetic positive test. Equally, a decoder refusal before an assessment cannot be cited as evidence that the final product policy rejected a scientific result. These limits apply in particular to P06, P09–P11, Q3 and X6.

### 14.3 Replay the economic release

Use the H1 base release's archived selection, with each relative path resolved against the corresponding records directory. The horizon, cutoff, source count, total raw bytes and full snapshot in Section 8 are acceptance checks on the specimen. The public file visible after extension is H3. A comparison against H3 as if it were the base would begin with the wrong object.

The following is the essential Python invocation used in separate processes for the two scenarios. It takes a JSON release record, the selected directory and either `both` or `macro` as arguments. The helper validates the snapshot. The independent physical comparison in Section 8 requires the archived books separately.

```python
import json
import sys
from hashlib import sha256
from pathlib import Path
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.sdk.economic_marts import build_marts, pin_records, validate

release = json.loads(Path(sys.argv[1]).read_bytes())
root = Path(sys.argv[2]).resolve()
entries = release["records"]
assert len(entries) == 488
assert sum((root / row["path"]).stat().st_size for row in entries) == 3397192365
records = pin_records(root, entries, through=release["through"],
                      as_of=release["as_of"], compress=True)
assert validate(records) == release["snapshot"]
settings = ExecutionSettings(
    max_plan_bytes=512 * 1024**2,
    max_admitted_plan_bytes=1024 * 1024**2,
    max_retained_bytes=1024 * 1024**2,
).with_parallelism(4)
edition = build_marts(records, scenario=sys.argv[3], settings=settings)
for role, item in edition.items():
    audit = json.loads(item["audit"])
    assert audit["coverage"] == release["coverage"][role]
    print(role, item["complete"], audit["missing"], sha256(item["audit"]).hexdigest())
    for name, book in item["workbooks"].items():
        print(len(book), sha256(book).hexdigest() == release["workbooks"][name]["sha256"])
    for name, ledger in item["evidence"].items():
        assert sha256(ledger).hexdigest() == release["country"]["evidence_sha256"][name]
```

For the small register test, substitute the V1–V8 specimens in Section 7, pin each before removing the temporary inputs and run the two modes on each pin. For V4 the native row is constructed by `tests/integration/standard_routes/test_economic_marts._item` with key `retail`, monthly frequency and period 1–31 December 2019. For the physical tests use only disposable new destinations and copies of the in-memory results. An exception after a successful operation is different from raising in place of it.

To repeat the notebook test use `STRATBOX_LAUNCH=local`, the checkout as `STRATBOX_HOME`, the chosen temporary `STRATBOX_DATA_ROOT` and `STRATBOX_HOST_POLICY=offline`. Read the six code cells from the public notebook JSON. Execute cell one, assign `PROFILE`, `MAX_PARALLEL`, `AS_OF`, `DATE_TO`, `PREFLIGHT_ONLY` and `OPEN_RUN_ID` as in Section 11, then execute the remaining cells. Capture `run_id`, `result.outcome` when present, hashes of `books` and `len(PUBLISHED_PATHS)`. Compare the reopened result in a fresh process. Kernel shutdown produced background task warnings in this local harness. No conclusion about a live notebook transport was drawn from those warnings.

### 14.4 What the original banking workbooks reveal about calculations and reopening

**14.4.1 Three different experiments.** The skipped test in RUN4 requires `STRATBOX_CBR_REGIONAL_CASES`. The ordinary synthetic counterpart in the same file ran successfully. It supplies 17 workbooks, retains 73 records, removes the original temporary files, reopens the space and resolves 64 references, 55 native and nine derived. It checks values, gaps, periods, coverage and exact sibling attribution. The cold read opens each required reference once. Two independent expected values in the opening column are 174 for the agricultural issuance total and 40 for its ruble debt measure.

For a separate real-input check I selected all 15 rolling banking workbooks, plus the two industry publications for 1 November 2026. Together these original files contain 4,081,268 bytes. Each original's SHA-256 matches exactly one selected records entry for the same target in the November release. Sorting the 17 inputs by series identifier, concatenating their lowercase hexadecimal file digests with no separator and taking SHA-256 of that ASCII string gives `c21d3f627895ed206d32d702b91e2931eda55a3f0492cac1504d548e0cebb4eb`.

The corpus manifest is a JSON list of rows with `series`, `issue`, `file` and `sha256`. Use `rolling` for the first 15 series and `2026-11-01` for the dated pair. The direct side of the conditional test constructs the `ru-core` matrix through 31 October 2026. Its source readings can start before the first displayed endpoint. For a comparison against actually published records, select entries by the 17 target and source-digest pairs, call `pin_records` through `2026-10` as of 24 December 2026, pass `economic_marts.regional._sources` to the same test's `_publication_matrix` in a new directory and use `_compare_rows` on both databases. These private names identify test instrumentation only.

| ID | Real comparison | Rows on each side | Matched rows | Composition |
|---|---|---:|---:|---|
| RAW1 | Monthly source matrix, 64 measures | 454,598 | 454,598 | 452,489 observed, 864 calculated, 1,245 suppressed |
| RAW2 | Resolved quarter and year rows | 185,990 | 185,990 | 145,145 observed, 40,320 calculated, 525 suppressed |

The monthly query orders by metric, territory and day and compares these fields plus status, source date, number and method. The interval query orders by frequency, metric, territory and day and compares every returned field, including interval start, operand dates and missing inputs. Numbers are compared as decimals when present. A separate join checked equal key counts and zero differences in stored numeric strings, status and method. The monthly query omits carrier-specific coordinates, raw spelling and source ordinal. These can legitimately differ between an XLSX worksheet and a CSV. Equality here establishes agreement of two source representations under the same downstream method. It cannot detect an error common to both implementations of that method.

The additional real-corpus invocation was `python3 -m pytest -q -p no:cacheprovider --tb=short -rs tests/integration/space/test_regional_worksheet_parity.py::test_regional_publisher_parity` with the manifest variable set. It completed the direct matrix. I interrupted the separate, much longer regeneration of the full typed store after the first three retained worksheets, to bound this extra diagnostic. That invocation has **no passing result**. RAW1–RAW2 use the existing published observation CSVs. They must not be reported as a successful regeneration and reopening of all 73 typed records on the real originals.

**14.4.2 Check a real flow without relying on the shared aggregator.** In the original corporate issuance book with digest `3e02e731d79ff2a7615b2c8cd1469658232560dc87a53b5642950f36ae0da5d9`, I independently read the Russian row on all three sheets at `CN3`, `CO3` and `CP3`. The national book uses billions of rubles. The supplied amounts below are in millions until the final column.

| ID | Series | July 2026 | August | September | Sum of three months | Base national Q3, billions |
|---|---|---:|---:|---:|---:|---:|
| FLOW1 | Published total | 8,139,930 | 7,183,059 | 7,663,124 | 22,986,113 | `AF66` = 22,986.113 |
| FLOW2 | Ruble component | 7,596,759 | 6,688,568 | 7,170,822 | 21,456,149 | `AF67` = 21,456.149 |
| FLOW3 | Foreign currency component | 543,171 | 494,492 | 492,302 | 1,529,965 | `AF68` = 1,529.965 |

The July and September components sum exactly to their published totals. The August components sum to 7,183,060, one million above the published 7,183,059. Adding the two quarterly components therefore gives 22,986,114. The quarterly total correctly preserves the sum of the three published monthly totals, 22,986,113. Across the 94 numeric monthly triples in that raw row the total minus the two components was zero 75 times, positive one ten times and negative one nine times. These data are consistent with independently rounded figures. The comparison cannot establish why the publisher supplied them.

Two different checks are warranted. A discrepancy between a projected total and its declared three monthly operands would be a calculation problem. A discrepancy between the published total and independently supplied components belongs to the source consistency assessment. Substituting the component sum would silently alter the first contract. This example also illustrates the difference between a quarterly value derived from monthly totals and a native quarterly value such as the one in Section 7.4.

**14.4.3 A real retained group exposes a limit hidden by the small fixture.** After closing the interrupted test, the space contained all three corporate issuance tables from the same original in FLOW1–FLOW3. I tested preservation on separate closed copies, choosing the same series `cbr.corporate_lending.corp_new_loans_subj` and explicitly opening an offline space with `create=False`. The selector found `issued.rub`, `issued.source_fx` and `issued.total`. This establishes that discovering the files is possible. It does not settle which operations can consume them.

| ID | Request and scope | Observed result |
|---|---|---|
| OPEN1 | `space.open_records(ref)` for `issued.rub`, without the typed projection | Physical open returned 9,024 rows and evidence of 9,024 verified rows. The CSV had 11,360,962 bytes. |
| OPEN2 | `space.open_records(ref, profile=ref.metadata["profile_id"], selection="full", purpose="regional")` | The operation failed. The outer exception was `acceptance.coherent_outputs_missing`. The first detailed diagnostic was `value.input_metadata_limit` at `command.records.reconstruct`. |
| OPEN3 | Repeat OPEN2 with `max_retained_bytes` increased from 256 MiB to 1,024 MiB | Same first failure. The reported dimension was nodes, with 10,001 encountered against a 10,000 limit. |
| OPEN4 | `pin_space_records` with the same three full groups, actual local retention date 28 December 2026 as availability and cutoff, and horizon October 2026. Invoke the standalone national scenario with Section 12 settings. | Three national series, no missing requirement in this narrow selection. Independent readback matched the archived base on all 249 monthly, 84 quarterly and 21 annual numeric cells within the shared horizon. |

The later local availability date in OPEN4 is deliberate. These newly retained groups cannot be presented as evidence that they had already been committed to this space four days earlier. The shared dates and values are comparable. The selection identities and knowledge claims differ. A completed national projection of three series supplies no confirmation for any of the other products.

**Control for the interruption.** I repeated the single publication in a fresh, empty data root without interruption. Using the original workbook identified in Section 14.4.2, I ran the test's `_records` helper for this one target, retained its three requested tables and closed normally. This took 195.4 seconds in the local process. The store held three records and zero originals. All three file digests matched their counterparts from the interrupted run. After an offline reopen, the ruble member with digest `522356277f8f227624a92d05ba389b924045986a629c269031c6700475aa684d` reproduced the same first failure, including the 10,001 count and traversal path. Recording the detailed action diagnostics before `result.require()` was essential. The failure is reproducible without an interruption.

**14.4.4 Where the typed path fails.** `actions/operations/records/interpretation/open.py` adds reconstruction and validation to the physical read when a profile is supplied. The read emits `rows` as a tuple and the reconstruction command consumes the tuple. `actions/model/contracts.canonical_input_refs` walks ordinary mappings, tuples and lists to identify explicit references and treats typed scientific objects as opaque. It counts distinct object identities, including scalar leaves, before deciding whether another reference is present. The data rows cross that boundary as a nested generic container.

I called the reference scanner directly on the verified OPEN1 tuple with the `rows` input contract from `actions/commands/records/reconstruct.py`. One row produced 45 visited objects in a separate traversal following the same identity and child rules. The first 100 rows produced 4,401 and the first 200 produced 8,801. All three scanner calls returned no references. On the full tuple the independent traversal visited 396,993 distinct objects in this process. The ordinary scanner failed at 10,001 with the same path and dimension as OPEN2. Identity sharing can vary between processes. **The limit applies to visited objects.** Even a table with fewer than 10,000 rows can exceed it. The prefix checks diagnose the traversal and confer no acceptance on the full table.

The failed reconstruction blocks validation. The unmet required child then leaves the joint `dataset`, `assessment` and `losses` outputs unavailable. Exposing only the final acceptance error hides the actionable cause. In contrast, `economic_marts.regional._restore` checks the statistical group through `verify_group` and the domain verifier. It does not route the decoded tuple through the same generic reference walk. The difference explains how a valid physical table can contribute to one projection while another path cannot yet reopen it at this scale.

There is a second relevant design choice in `economic_marts/snapshot.py`. Its `pack` function serialises each descriptor to a bounded encoded body and keeps the CSV payloads separate. `unpack` enforces pairing, a 16 MiB limit per encoded descriptor and a separate restoration budget. This is a working precedent for isolating data size from the reference control structure. A corresponding typed table design must keep declarations of executable references inspectable and check decoded data against their own schema and resource limits.

**14.4.5 Implication for design.** Keep finite limits on user-authored reference structures. Represent a validated statistical row set explicitly at the read-to-reconstruct boundary, or declare an equally precise data-only port whose producer and contents can be checked independently. Preserve verification of the full count, group identity, row identity, qualifications and coherent outputs. A regression test should combine a real 9,024-row table, incorrect descriptor and content cases, an ordinary nested reference input that must still be bounded and the same three projected series. Increasing a general memory budget or dividing an accepted table into arbitrary parts does not address the distinction. The proposed remedy requires implementation review and has not been applied.

### 14.5 Boundaries of independent verification

The evidence varies in strength. Directly reading the source row and recomputing the amount tests arithmetic outside the application. Matching an archived decision proves reproducibility under the recorded inputs. Comparing routes with shared definitions establishes preservation between routes. Checking a local fault against the recipient's independently stored state tests the recovery mechanism with that recipient contract. Reading code or a test expectation identifies the intended boundary when execution evidence is absent. None of these alone validates every underlying publisher method.

The study did not test a live hosted notebook, production recipients, human receipt of notifications, physical power loss or every platform's filesystem. The historical dates attest the selected records within the evidence available to this consumer. The study did not independently verify every historical publication timestamp. These limits prevent a broader guarantee of historical first availability, end-to-end remote recovery or unconditional byte-identical reproduction.

## 15. What is ready for consolidation

### 15.1 Findings worth retaining and their limits

| ID | Conclusion to preserve | Boundary or counterexample | Suggested destination after review |
|---|---|---|---|
| KEEP1 | Define expected membership and applicable positions independently of successful output. | Discovery is legitimate. It must state what was scanned. V2 can be complete after losing a row. | Science, Target WHAT |
| KEEP2 | Preserve observation, publication, comparison, display and knowledge dates when they differ. | The November register value has a December source and a later attested availability date. | Science, Current HOW |
| KEEP3 | Reuse qualified observations across products and keep the original perimeter and basis. | The country total cannot be inferred by summing subjects. Published components can disagree with their supplied total. | Science, Architecture |
| KEEP4 | Separate statistical decisions, layout, file verification and physical effect. | The height experiment changes byte identity without changing numerical or layout acceptance. J7 changes the numerical binding while local digest checks pass. | Current HOW, Architecture, selected LDD |
| KEEP5 | Keep exact accepted content, a current edition and what a recipient received independently addressable. | A historical withdrawal does not erase the current successor or a previous delivery. | Target WHAT, Current HOW |
| KEEP6 | Reconcile uncertainty at the owner of the actual effect before any further mutation. | A cancelled caller can coexist with a committed publication. A terminated sender can coexist with stored recipient bytes. | Science, Target WHAT, selected LDD |
| KEEP7 | Treat recipient confirmation and notification as independent obligations. | A delivered report can have an unknown notification. A notification alone cannot prove storage. | Architecture, Target WHAT |
| KEEP8 | Treat clients as consumers of the same evidence with different access, presentation and retention capabilities. | Notebook variables disappear. A complete closed space can be reopened. A folder of files alone cannot recover the full journal. | Current HOW, Architecture |
| KEEP9 | Preserve a route from ordinary records to workbooks without a mandatory integrated database. | Some derived products legitimately require integration or accepted parent references. | Current HOW, Target HOW |

### 15.2 Disagreements that need a precise resolution

| ID | Observation | Classification | Decision or missing evidence |
|---|---|---|---|
| DEC1 | The managed pilot, period task and economic route all have regional outputs with different compositions. | Legitimate profiles with ambiguous naming for clients | Identify the route, profile, expected roles and effect in the catalogue view. |
| DEC2 | The national native family and inherited country series use different membership rules. | Implemented difference and unresolved product choice | Decide whether any inherited country keys must remain visible or mandatory without a current value. |
| DEC3 | A local partial installation, a managed edition and an externally maintained current set are all commonly described as publication. | Different authorities for separate effects | Require each client to name the achieved effect and the evidence it can read back. |
| DEC4 | The installation helper trusts several producer assertions. | Bounded local check with a missing independent review capability for other uses | Specify the trust boundary. If the consumer accepts detached results, require the independent binding and semantic comparison in Section 13. |
| DEC5 | A national request with only subnational data yields a generic execution failure. | Incomplete explanation at the client boundary | Decide whether a named refusal or an explicitly empty national report best fulfils that request. Preserve a usable independent regional result when actually requested. |
| DEC6 | Some positive test fixtures conflict with declared asset, geography, transition or read policies. | Reproduced verification disagreement | Align the positive fixtures with the selected contract and retain the original disagreements as separately named negative cases. Review any intended exceptions before changing the implementation. |
| DEC7 | The template pin, locally loaded code and selected quick profile can refer to different capabilities. | Deployment and communication issue | Present the effective code origin, profile, network target set and supported operation before execution. |
| DEC8 | A file with the same visible role can later contain 45 additional rows. | Consumer-owned derivation | Bind both parent digests, the transformation and the resulting member set. A prior receipt cannot qualify new rows. |
| DEC9 | The complete physical member is readable but typed reopening hits a reference traversal limit. | Reproduced scale limit at an execution boundary | Distinguish qualified data payloads from authored reference containers. Keep both bounded and test the promise to reopen the full selected profile. |

### 15.3 What remains open

**The principal outstanding product question is which obligations may become weaker when a recurring report is replaced.** A discovery report can shrink when a source no longer contributes any value. A standing panel can retain its rows, expose the gap and refuse replacement. A hybrid can protect a signed-off minimum and admit additions dynamically. The choice should be made per use and scope. No measurement of current row counts settles it.

The most informative next decision exercise is to give the report owner three candidates for the same period. One drops the only zero for a previously selected country indicator. One corrects a material figure but has a new geographic gap. One preserves all base numbers and adds a consumer appendix. Ask which candidate may replace the standing product, which may be distributed for review and which needs a separate product identity. Record the reasons, the minimum keys and the allowed deficit categories. Replay those decisions against the historic membership changes and enforce them in the acceptance tests before declaring a guarantee.

The first engineering priority is to resolve the real reopening limit in OPEN2 before promising general recovery from typed records. A separate engineering question concerns the evidence that must survive outside the process. The minimum depends on whether the user requires viewing, exact restoration, numerical reproduction, scientific review, recovery of delivery or all five. A practical experiment should remove, one at a time, the source folder, retained ledger, receipt, current pointer and recipient lookup. The correct result is the strongest claim still supported and a clear statement of which claims have become unknowable.

Only after those decisions would a detailed contract for the product view and transition record justify a Low-Level Design. A Low Code Design example could specify the handoff input and the rules for comparing coverage and membership, with tests for V2, J7, J9 and K2. The proposed common model is a research result awaiting those choices. It does not change the supported runtime, the maintained articles or the status of earlier assurance work.

## 16. External evidence

| ID | Independent source | Specific claim used in this study |
|---|---|---|
| E1 | [Python 3.12, Path.rename](https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.rename) | The path operation follows the guarantees of the underlying rename operation. Target behaviour can vary by platform. Section 9 therefore treats local installation as a filesystem effect. |
| E2 | [Python, os.rename](https://docs.python.org/3/library/os.html#os.rename) | Rename can fail across filesystems. A successful rename has the POSIX atomicity guarantee. These properties motivate sibling staging without implying durable publication across stores. |
| E3 | [RFC 9110, section 9.2.2, Idempotent Methods](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) | Automatic retry of a non-idempotent request requires knowledge about the semantics or whether the original was applied. Section 10 uses this distinction when considering an HTTP recipient. |
| E4 | [Jupyter, Kernels](https://docs.jupyter.org/en/latest/projects/kernels.html) | A kernel is the process that executes user code and communicates with frontends. Section 11 distinguishes the active interpreter and its state from the notebook document. |
| E5 | [Google Colab, Frequently Asked Questions](https://research.google.com/colaboratory/faq.html) | Hosted virtual machines have idle and lifetime limits. Section 11 therefore requires a separate retention decision for files or evidence expected to survive the runtime. |
| E6 | [XlsxWriter, Working with Memory and Performance](https://xlsxwriter.readthedocs.io/working_with_memory.html) | The constant-memory writer flushes prior rows and requires sequential row order. Section 12 restricts the memory claim to the writer's row handling. |
| E7 | [W3C PROV-DM, section 5.2.2, Revision](https://www.w3.org/TR/prov-dm/#term-revision) | Revision is a specialised derivation. Section 13 uses this distinction to explain why an enriched result with an additional source needs an explicit relation to its parents. |
