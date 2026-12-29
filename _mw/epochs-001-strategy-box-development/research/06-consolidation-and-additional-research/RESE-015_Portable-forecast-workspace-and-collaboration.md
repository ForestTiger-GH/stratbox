# Portable forecast workspace and collaboration

**RESE-015 · 29 December 2026 · Strategy Box · Forecast ownership, launch contracts, shared decisions, source delivery and recovery**

**Recommendation for review.** Give the author a private workspace, the reviewer a direct way to open the exact submission, and both people one place to recover a recorded answer. Keep the forecast package independent of the statistical library for these actions. Use one small accepting service for binding review when it can be operated. A supervised writer can accept the same commands from a directory. Without an accepting authority, exchange a fixed copy and a proposed response. Make the difference visible before anyone clicks Approve.

**Scope and evidence.** Placement at `stratbox/src/stratbox_forecast/` with an unchanged import after extraction is fixed. The proposed contracts, service and screens remain research. In disposable copies, the Windows application layer and a direct client recovered the same three revisions across the move. A further separation let two Python interpreters reopen and recreate them without Stratbox. In a separate process experiment a lost reply left one decision on 117 and a still-open request on 115. The managed launch has independent compatibility failures. None of these trials establishes a deployed collaboration product.

## Contents

1. **What must survive a move** — Follow one forecast across two launches, a replacement and a later inquiry.
2. **The smallest independently useful package** — Choose the dependency direction and decide which actions need a statistical library.
3. **Where the current code draws the wrong boundary** — Locate import, validation, storage and output assumptions that change the answer.
4. **What extraction actually preserved** — Compare a mechanical move, a standalone implementation and staged source deliveries.
5. **How a session chooses code and resources** — Exercise the package matrix, competing providers, incompatible contracts and restarts.
6. **Two ways into the same application** — Separate a managed handoff, a local profile and the Windows compatibility failures.
7. **What each participant sees** — Specify the common operations, screen sketches, access limits and recovery messages.
8. **Where the document, numbers and facts live** — Keep originals and records portable and qualify an optional analytical handoff.
9. **Where a shared decision can live** — Compare a detached packet, an ordered directory and a small service.
10. **How to accept a decision once** — Define the transaction, identity checks, conflicting edits, receipts and issue.
11. **What survived two client exits and two writer crashes** — Reproduce the multi-process trials and challenge the single-writer assumption.
12. **Which files change and in what order** — Separate the implementation cut from the later repository move and delivery changes.
13. **What to implement and qualify first** — Set release priorities, reversal conditions and the limits of the evidence.
14. **External technical evidence** — Identify the precise import, packaging, concurrency and storage claims supported by each reference.

## 1. What must survive a move

### 1.1 The question a month later

Pat opens a link from last month. The useful answer fits on one screen. “You approved the earlier table with 117 after its replacement. You approved 115 separately. The issued copy contains 115, the alternative is 120, and this is the rates explanation you saw.” Pat can read the relevant exchange and open the issued file even if Jo has changed computers, removed the original working directory and moved the forecasting code into another checkout.

That sentence requires three independent promises. **Portable code** can run the same operation from another installation. **Portable material** can be interpreted without the author's machine. **Durable authority** can say which action counted and what is current. The first two can be delivered in files. The third requires a common order of acceptance and a trusted way to establish who acted.

| Code | Event in the synthetic lending case | What a fresh reader must recover | What can change independently |
|---|---|---|---|
| A1 | Jo captures a 2027–2029 workbook and explains the rate path | Document D, revision R1, visible packet P1, Base 117 and Alternative 120 trillion RUB at end-2028 | Source path, machine, location of the Python package |
| A2 | Jo asks Pat for a decision on both scenarios and the note | Request Q1, the exact question, authorized view, Pat's obligation and a durable receipt | Whether Jo's window stays open |
| A3 | Pat selects 117 and asks about the assumed rates | The original fragment or mapped cell, text, author, answer and whether it blocks issue | Coordinates in a later workbook |
| A4 | Jo rearranges the sheet and privately changes 117 to 115 | A draft comparison showing one direct numerical change, the unchanged 120 and a separate note change | Q1 remains current until explicit replacement or withdrawal |
| A5 | Jo replaces Q1 with Q2 for R2 and P2. Pat's Q1 approval commits afterwards | One historical response on Q1. Pat still owes Q2. Both can see the explanation where permitted | Arrival order of notifications and local clocks |
| A6 | Pat approves Q2 and Jo issues the reviewed material | The exact P2 members, issue I2, linked decision, audience, use status and delivery outcomes | A later correction to actuals, another person's forecast or the current draft |
| A7 | The checkouts separate and an authorized reader returns | Identical material and receipt references. Current use status is independently refreshed | Import origin, rendering software and cache location |

Change one event at a time. A note-only revision with the same 115 requires a fresh decision if it replaces the reviewed table and note. A second author using the same headings creates another document or a declared fork. A later observed value changes a comparison. It enters a new forecast only when the author adopts it. Neither event answers Pat's task. A revision in a private draft has no power to close a shared request.

### 1.2 Which earlier conclusions still hold

The economic boundary in RESE-005 remains essential. Knowing which observation was used and proving it was available at the cutoff are different tests. RESE-008's six areas describe the starting structure. The extraction constraint changes one specific dependency decision. The core can retain five functional subpackages and its neutral integration interfaces. Forecast takes its own public interface. Nothing here justifies moving application orchestration into the statistics SDK.

Apply the same action and recovery semantics to human and programmatic clients, as proposed in RESE-009. Use the independent reader and conditional choice from RESE-011, and the first consumer capable of disproving a claim from RESE-012. In particular, ask a second process to read the issued bytes, then change one of those bytes or the authority that selected them.

RESE-013 permits an original with a note before the author maps a range. RESE-014 distinguishes a revision occurrence, a presentation, a request, a position, an assignment and an issue. Both proposals are available. The design below supplies a place for each and tests which boundaries already work. The original ambition of a useful numerical editor survives as an authoring option. Its calendar, checks and Excel output should earn their place separately from the reviewer's ability to answer a question.

## 2. The smallest independently useful package

### 2.1 Make extraction a change in delivery

Use a regular package with its own `__init__.py`, relative internal imports, package-owned resources and a small explicit public API. The application imports `stratbox_forecast` in both layouts. It never imports through a repository name or through a forwarding attribute on the core SDK.

| Code | Component | Combined source layout | Independent source layout | Direction of use |
|---|---|---|---|---|
| C | Statistical library | `stratbox/src/stratbox/` | `stratbox/src/stratbox/` | Has no import of F, X or a GUI |
| F | Forecast | `stratbox/src/stratbox_forecast/` | `stratbox-forecast/src/stratbox_forecast/` | Owns the document, rules, review semantics and portable read models |
| X | Neutral example resource provider | `stratbox/src/stratbox_sample/` | `stratbox-sample/src/stratbox_sample/` | May implement a technical capability using a public interface. No knowledge of forecast decisions |
| W | Windows application | Existing separate surface | Same separate surface | Selects its composition at launch and calls F explicitly when present |
| L | Local application | A local entry into the application layer | Same entry | Accepts a local profile or an authorized packet. Can be a small reader |
| B | Optional bridges | Explicitly bound adapters | Same contracts and binding choices | Translate workbook evidence, statistical selections or approved output. Only a selected adapter may require C |
| H | Review authority | Independent of the author's process | Same persistent authority | Uses F's decision rules. Supplies actor binding, grants, ordering, retained material and recovery |

The application owns the choice of resources, presentation and process lifetime. A separately hosted application runtime can perform the same composition later. Avoid making a future runtime a prerequisite for the first working pair of clients. F owns the meaning of a request and the rules that validate it. H runs the authoritative check against current state. A client-side check is useful feedback and carries no authority at commit.

### 2.2 Alternatives judged by the first independent consumer

| Code | Design | Cost saved initially | First promise it cannot meet, or cost it introduces | Disposition |
|---|---|---|---|---|
| B1 | Keep `stratbox.forecasting` and re-export the public API from C | No import migration | Removing F can break SDK startup. A reader must bring the statistical release | Reject for the chosen placement |
| B2 | Move the directory, retain every C dependency | Small mechanical change, existing tests largely reusable | A cold reader fails on the first shared import even with zero actuals | Use as an experiment to expose remaining work |
| B3 | Publish a third foundational library for periods, errors, storage, schema and evidence | One implementation of general utilities | Introduces another mandatory coordinated dependency before a second independent consumer needs all those facilities | Defer. Extract a narrow common dependency only after demonstrated semantic drift or reuse |
| B4 | F owns its small values and accepts explicit capabilities | Independent review, a stable import and optional statistics | Calendar parity, data conversion and per-adapter qualification become explicit work | Recommended |
| B5 | Put all rules on a server and ship only a remote client | One authoritative deployment of every method | Prevents offline review, local preparation and direct Python use. A server outage stops even private work | Centralize acceptance only |
| B6 | Duplicate the editor and review policy in each client | Each team can tune one screen independently | Different clients can disagree about a late reply or which total the reviewer saw | Share application operations and results. Keep input devices and layout in the clients |

### 2.3 The dependency test is an action

| Code | Action | Minimum capability in the target | Need C installed? | Missing capability |
|---|---|---|---|---|
| D1 | Open a frozen presentation, read a note, inspect disclosed history | F reader, compatible view and permission to read retained material | No | Identify the unavailable member or unsupported semantics. Offer only an authorized readable copy |
| D2 | Paste by heading, edit Decimal inputs, calculate a local growth rate, compare confirmed records | F, supplied definitions, operands and calendar | No | Preserve editable inputs. Mark unknown operands or unconfirmed matches |
| D3 | Save, undo, seal or reopen a private draft | F and a writable private draft repository | No | Transient view only until the user selects storage |
| D4 | Open a new XLSX as evidence | Bounded capture and compatible decoder if inspection is requested | Only for a decoder implemented through C | Retain permitted bytes if possible. No claim to have decoded or recalculated them |
| D5 | Render a new XLSX | Qualified renderer, selected template and verified output sink | Yes for the examined implementation. Optional by design | Existing presentations remain readable. Suspend rendering |
| D6 | Ask, respond, review a change, issue or settle an uncertain response | F and a permitted connection to H for a recorded effect | No | Read the last authorized view. Save a pending proposal where allowed |
| D7 | Display a captured observation or recompute with a frozen, disclosed operand | Typed value, units, transformation and retained evidence | No | Show the recorded result and any limitation on reproduction |
| D8 | Select a new observation as known on a date | Qualified selection and availability evidence from a statistics provider | Only where the chosen implementation runs C | Disable refresh for this series. Never substitute a later value |
| D9 | Contribute issued rows to the common analytical universe | Explicit projection, target writer and receipt lookup | Only at a bridge that uses C | Keep the issue valid and mark the contribution pending |

A user may have the library, lack a facts database and still render a workbook. A recipient may have neither library nor spreadsheet decoder and still read a prepared view. Provide a small, bounded, data-only view alongside a file for recipients who need this route. If the approval proposition includes undisplayed material, require a viewer for that material or prepare a narrower request. An attachment icon is insufficient evidence of visibility.

## 3. Where the current code draws the wrong boundary

### 3.1 The public entry and its hidden dependencies

The implementation observations concern the 29 December 2026 examination of Stratbox `d3eed4092de9501077d9d34f57994a5a07298420` and the Windows surface `4348d8f3e23bd2c2787feda81d4edade282a8b6a`. All financial examples are synthetic. Labels below distinguish native behavior, edits to temporary copies and independent prototypes.

The core package initializer exports its release identifier. Importing `stratbox.sdk` goes further. It imports `ForecastWorkspace` and includes it in `__all__`. The workspace eagerly imports selection, calendar, edit, evaluation, export, storage and model code. Treating the folder as optional while leaving that initializer in place breaks unrelated consumers. Blocking the old imports in a clean process reproduced the failure. Simply importing the top-level library would have missed it.

Across the 13 Python files of the nested forecast package, syntax inspection found 20 direct import statements from nine other core modules. The SDK forecast module adds two statements into that same set. These are counts of `from` statements crossing this boundary, excluding imports among forecast modules. They measure coupling. They do not measure runtime cost.

| Code | Present dependency | Why it matters for extraction | Target contract |
|---|---|---|---|
| E1 | `shared.errors` and the registered forecast definitions | Validation, storage and UI error handling rely on the same codes. The panel looks up a title even for a nonfatal finding | F owns its codes, bounded parameters and severity. A host may project them into a common catalog with duplicate checks |
| E2 | `shared.time.periods` | Even a stored annual label currently depends on general period generation | F owns canonical month, quarter and year coordinates. Test parity for the admitted subset |
| E3 | `shared.data.state_evidence` | The accepted reference is a concrete model type, a runtime type test and a JSON reconstruction dependency | F stores a portable basis record. An adapter converts a qualified external reference |
| E4 | `shared.data.datasets.models` and `shared.data.codecs.identity` | The selector requires a particular dataset type and fingerprints a matched row | The statistics bridge proves the source identity and eligibility. F retains the selected typed evidence |
| E5 | `core.formats.spreadsheets.workbook_bytes` and `core.runtime.dependencies` | Workbook rendering, literal cells, serialization and extra checks are technical capabilities | Bind a tested renderer when requested. Preserve its format and escaping guarantees |
| E6 | `core.storage.bytes` and `shared.evidence` | File verification and receipt typing currently reach the operational core | Use a neutral destination and result contract. Keep publisher delivery outside the renderer |

The filename move also changes who checks the code. A check that walks only `src/stratbox/` will stop examining the new package. Preserve the independence rule by walking F separately. Reject reverse imports from C, eager adapter and GUI dependencies in F, and dynamic imports that reconstruct the old path. An unconditional success after code leaves the scan would be a regression in the test.

### 3.2 A draft counter protects only its own history

The SQLite repository keeps a current draft, prior versions and sealed revisions. It checks expected versions during writes, compares the full stored draft at seal time and recomputes an identity when reading a revision. Those are useful protections for a private workspace. There is no shared assignment, actor grant, review position, conversation, active request, issue or operation receipt in that store.

**Native counterexample.** Create the same lending document ID A in two private stores. In one, enter the complete example with 117 at Base 2028 in the first patch. In the other, enter 109 at that coordinate in its first patch. Both counters are 1. Prepare a heading-based change from 117 to 115 in the first store. Apply the resulting patch against A in the second store. The second value became 115. The first remained 117. The numerical preview the user confirmed described a different change.

Bind a prepared edit to the private workspace identity, document, parent content, expected counter, mapping, scenario and exact proposed changes. Verify that basis during the write. A switch of workspace invalidates a preview even if both files have the same name. Preserve the proposed edits, fetch the new basis and offer a fresh comparison. A technical change of provider for the very same verified workspace can reopen a saved revision. It should still require a fresh preview for an outstanding mutation.

### 3.3 Equal seals, unequal files

For a stronger control, use two independent stores with identical titles, scenario names, rules, note and the same twelve annual inputs. Set corporate paths to 111, 117, 123 and 112, 120, 128. Use retail 40, 41, 42 in each. Multiply by 10¹² for the preset's RUB units. Store the paragraph “Rates stay high” with the numbers in one patch, then repeat in the other store with the note in a separate patch.

Both seals had the same identifier. Both renders used the same three-year annual selection and the same software. **The files differed in exactly one cell, `Basis!B5`, which contained 1 or 2.** Only one decompressed worksheet member differed. Repeating the first render produced identical bytes. Sending the second output to the first immutable destination returned `effect.conflict`.

The explanation is testable. `make_revision` hashes authored content without the mutable draft counter. `render_xlsx` writes that counter into the Basis sheet. This extends the usual warning about changing export options. Even a content identity plus fixed options cannot reconstruct the exact packet across workspaces. Remove local counters from future shared representations unless expressly disclosed. Keep the actual bytes and their manifest. Record a revision occurrence separately so two submissions of identical content remain distinguishable.

### 3.4 Local sealing, disclosure and agreement need separate tests

| Code | Native intervention | Observed outcome | Consequence for the consumer |
|---|---|---|---|
| N1 | Ask the SDK to seal an empty 2027–2029 lending draft with two scenarios | `forecast.seal_blocked` | Preserve the SDK's draft checks |
| N2 | In a test call the lower-level repository's seal operation on that same stored draft, then export its ID normally | The output said “sealed” with 12 error rows on Checks | The repository establishes content continuity. An importer must verify eligibility for the proposed use independently. The GUI was outside this test |
| N3 | Select only corporate Base 2028 with facts and the note excluded in a fact-backed example | One numerical value on Forecast. Four fact fields on Basis and 16 Alternative rows on Checks remained | A filter on the main table cannot serve as a recipient permission. Validate every member and auxiliary sheet |
| N4 | Offer a 2026 observation of 100 available on 8 January 2027 and, separately, 102 available on 20 February. Request 15 January as cutoff | Both matched. With 111 in 2027 the growth rates were 11% and about 8.823529%. The first reopened at 11% | Reproduction works for the captured input. The consumer did not enforce knowledge by 15 January |

N4 used a synthetic reader returning typed datasets with matching identities. The selector checks the end of the observation period, units, scale, qualifiers and match cardinality. A row field naming a later availability date did not disqualify it. This tests that consumer in isolation. An upstream selector can prevent the later dataset from reaching it. Require the proof at the bridge and reject an unsupported historical claim even if the arithmetic is exact.

The lending preset also applies a document-wide fact cutoff. An unrelated historical output can become read-only. Move protection to the adopted series, periods and roles. Mark the affected inputs and recompute only the dependent values. Preserve an unlinked row's ability to accept a correction.

## 4. What extraction actually preserved

### 4.1 Four different claims, four different experiments

The primary local environment was Linux, CPython 3.12.16, SQLite 3.55.0 and openpyxl 3.1.5. A second interpreter, CPython 3.13.5, repeated the standalone checks. All changes to product behavior in these experiments were in disposable copies. The experiments left the shipped packages unchanged.

| Code | Intervention | Actual result | What remains unresolved |
|---|---|---|---|
| L0 | Run the three forecast test modules, one Windows application test and two portable-source and provider-binding test modules against the unchanged source | 23 tests passed, including eight forecast and one Windows workspace test | No multiuser workflow or graphical runtime in this result |
| L1 | Move the nested package to a sibling. Move the SDK module into it as `api.py`, export the facade at the package root, rewrite imports in that package, its tests and Windows, and remove both eager SDK references. Retain the C helpers and error catalog | The nine authoring and Windows tests passed in every F-present cell of section 5. Without C, importing F failed in the calendar module at the shared error import | Same public name works. This copy still depends on C |
| L2 | In a second copy, localize the error types and messages, calendar and reference values. Defer statistical and rendering imports to use. Remove the forecast catalog from C | Nine tests passed with C available. The comparison of external and local references used equality of their three fields across the type boundary | A narrow demonstration. The diagnostic wrappers and late imports are scaffolding, with no clean missing-adapter response yet |
| L3 | Separately stage C from the mixed root and F from a dedicated source selection. Reopen after ZIP extraction in isolated processes | Only the intended package was visible in each. The independent F copy opened and recreated all three seals | No installation, dependency solver, deployment, GUI or complete source-release qualification |

Test cohorts overlap. Their counts are not additive evidence for independent requirements. In particular the calendar tests cannot establish a trusted approval and a working launch fixture cannot validate a real handoff.

### 4.2 A cold reader with no statistics package

Run Python with isolated mode, site loading disabled and exactly one explicit forecast source root. Check that the interpreter cannot find `stratbox`. Open the private store written in the two-client trial. For each of three seals check the Base amount for 2028, the unchanged Alternative and the distinct note. In a separate empty database apply the same three states in fewer patches. Compare the resulting content identifiers rather than the mutable local versions.

The three IDs matched in both interpreters. The Base sequence was 117, 115, 115. Retained Alternative was 120. A fresh export in the standalone experiment failed on the missing statistical library. This is the intended distinction between a portable document model and an unfinished adapter boundary. The product should translate that exception into “Excel export is unavailable here. You can still open the saved copy.” The test did not implement that message.

A separate native store was created **before** moving the code. It contained a synthetic frozen 2026 corporate value of 100, a three-field accepted reference and an entered 2027 level of 111. The staged F-only reader recovered the same revision and computed 0.11 in both interpreters without resolving a dataset. The synthetic reference tested decoding and arithmetic. It made no claim about the date of publication.

For calendar parity, compare every valid year, quarter and month label across 2000–2399, plus years 1 and 9999. The candidate used month arithmetic and the standard library's last day of month. It matched all **6,834** start, end and label triples and **2,412** child sequences (year to quarter, year to month, quarter to month). Invalid syntax, leap-day behavior and mixed partition rules also have focused native tests. This subset does not qualify week, business-day, fiscal or non-Gregorian conventions.

### 4.3 Removing the remaining reverse assumptions

The first mechanical move left exactly one violation in the inspected ownership report, `unexpected top-level owners`. The five surviving functional areas were actions, core, domains, SDK and shared. The set in `scripts/qualification_wave_ii.py` still required forecasting. This was a useful failure. A packaging change had changed architecture.

In the further detached core copy, removing the forecast definitions and their aggregator entries changed the standard catalog from 1,574 to 1,541 entries. All 33 forecast entries left it. Changing the expected functional set to five yielded 30 passing tests across the error catalog, source layout, provider binding and final-owner modules. The internal import check reported zero failures. These tests do not cover a complete new boundary around F. Add that check before considering the extraction complete.

### 4.4 Source delivery is a separate selection

The core package finder accepts `stratbox` and `stratbox.*` with namespace discovery off. Its archive inspector rejects a foreign root. Preserve this isolation. A broad `stratbox*` pattern would also capture unrelated neighbors. The include patterns apply to complete import names [S2].

With setuptools 84.2.1, run `build_py` in a temporary project containing C, F and X, using C's finder. Independently stage the portable F tree with a minimal test project selecting only `stratbox_forecast` and its descendants. Wrap each staged tree in a separate temporary ZIP, extract into an empty location, compare the non-document package inventory and import with site loading disabled. These temporary selections served only to test isolation.

| Code | Observation | Interpretation |
|---|---|---|
| Z1 | The C finder selected 345 packages, all under the single root `stratbox`. All 1,962 checked package members matched | A neighbor is discoverable in a source workspace and absent from the staged library |
| Z2 | The F finder selected one package with 16 matching Python members in this prototype | A clean selection can carry the reader separately. Real templates, schemas, translations and resources need positive checks when introduced |
| Z3 | The staging tool warned about resource directories and missing example and test globs in the reduced project | The checked file inventory matched. A full source distribution or release certification cannot be inferred |
| Z4 | The staged C SDK imported without F or X. The staged F reader imported without C | The two directions are independently testable. Module lookup alone cannot establish compatibility of optional operations |

For source delivery a host may simply select an explicitly enumerated package tree from a trusted checkout. The checkout already contains the code. An additional installer or a bundled copy of the interpreter is unnecessary for this model. A managed supplier must still establish exactly which files and dependencies reach the running process.

## 5. How a session chooses code and resources

### 5.1 Eight independent source configurations

Use C, F and X as defined in section 2. Create a fresh isolated workspace and interpreter for each row and layout. Start with only C's source root for product discovery. Call `stratbox.extensions.activate_sources()` before constructing a runtime. Verify the discovered set, unchanged search path and that F remains unloaded through a real SDK catalog query. Then add the test application's source root separately. Use the mechanical extraction L1 here so the result remains comparable to the existing nine tests.

X was a synthetic, marked technical host using the public interface check and the repository's provider-test pattern. It returned a lazy routed HTTP binding. Route selection was observed under a network guard. No source was fetched. A verified route selection proves nothing about the identity or decision rights of a reviewer.

| Code | Composition | Combined, one source directory | Split, independent source directories | First useful consumer |
|---|---|---|---|---|
| M1 | C | No supplement, direct route, 8 entries in the selected publisher group | Same clean control with no additional roots | `StrategyBox` opens and lists the group. F cannot be found |
| M2 | C + F | F discovered lazily, direct, 8 entries, 9 tests passed | F discovered lazily, direct, 8 entries, 9 tests passed | Explicit import, edit, validate, save, reopen, evaluate, export and Windows application test |
| M3 | C + X | Sole X host, routed, 8 entries | Sole X host, routed, 8 entries | SDK and technical selection work with F absent |
| M4 | C + F + X | Both discovered, sole X host, routed, 8 entries, 9 tests passed | Both discovered, sole X host, routed, 8 entries, 9 tests passed | Both clients in section 6 also exercised this composition |

The C-only control is intentionally identical apart from its enclosing location. The split layout has no empty substitutes for missing packages. The four F-present cells each ran eight core-origin forecast tests and the application test with import changes. The two F-absent compositions exposed the same remaining Windows defect in both layouts. The adapted bootstrap imported the forecast application at module load and raised `ModuleNotFoundError`. A nullable field in the application runtime cannot prevent an earlier import failure.

### 5.2 The difference between a package and a host

The source discovery code accepts regular supplementary packages at defined locations, computes an identity for selected code and resources and installs a finder for the selected names. It checks already loaded origins. A package with `_stratbox_runtime.py` has the special role of supplying an environment. Only one such host can be selected. A plain package may remain unloaded until a client requests it. F should be plain. It should never claim the single environment slot to become discoverable.

`stratbox.extensions` currently exposes generation 2 and a finite set of technical capabilities. A request for `http` succeeds at that generation. A request for `forecast` does not. This is the correct reason to negotiate the forecast interface at the application boundary. Adding every business verb to a technical provider catalog would couple statistical releases to review policy. A client with no C can bind a compatible F and a review connection directly.

| Code | Controlled change in a fresh test | Observed behavior | Proposed user action |
|---|---|---|---|
| G1 | Put byte-equivalent F copies in both eligible locations | Duplicate name rejected | Select one delivery and restart |
| G2 | Give F a host marker while X is marked | Multiple hosts rejected before either can arbitrate selection | Keep F unmarked. Select one technical host |
| G3 | Run provider discovery before source activation, then try to activate X | `provider.binding_conflict` | Bind at startup before constructing or discovering a provider |
| G4 | Preload a different F origin and then discover the intended tree | Rejected as a different in-memory copy | Start a clean process. Preserve unsaved content outside the interpreter first |
| G5 | Change a resource in X after the first activation and repeat discovery | Changed source set rejected | Finish or settle work in the old session. Reopen with one coherent set |
| G6 | Try to replace the selected source factory with no factory in place | `provider.binding_conflict` | Choose a different provider on a fresh launch |
| G7 | Request generation 3 directly and in X's activation hook | Both failed with `interface.generation` | Report the incompatible interface. Discard the failed composition |
| G8 | Request a forecast capability from C's technical interface | `interface.capabilities` | Check the independent business API instead |
| G9 | Try an invented `direct_only` HTTP policy | `provider.configuration_invalid` | Use only declared policy choices and preserve the host's limits |

With all three packages present, a fresh process with discovery disabled in the provider policy and automatic HTTP selection resolved the direct route. A different launch with discovery enabled and a routed-only policy resolved X. The same three revisions opened and all three existing exports were reported as already present in both cases. This demonstrates replacement of a technical resource selection at launch. It does not demonstrate substituting a live decision store.

A failed check inside a host hook can occur after some session state has been bound. Do not retry a different host inside that process. Python also checks previously loaded modules before fresh discovery [S1]. Changing the search path or deleting a single module name is insufficient evidence that every retained object now comes from the intended code.

### 5.3 Proposed startup sequence

1. **Identify the launch.** Accept either a validated managed handoff or an explicit local profile. A malformed managed launch must stop with a precise diagnostic. Do not reinterpret it as permission for a local session.
2. **Resolve code before work.** For trusted source mode, select the intended C first if required, activate eligible sources once, then import selected supplements. For a managed payload, use its admitted bindings. Do not scan adjacent repositories. A standalone reader can take F from its sole admitted root without invoking the C discovery API.
3. **Check identity at the point of use.** Match package name, actual origin, payload contents, compatible release, interface generation, requested capabilities, view schema and supported operation. A matching module name alone establishes none of these. Keep a separate F identity because the core implementation digest traverses only its own package.
4. **Bind named responsibilities.** Choose the private draft repository, retained packet reader, workbook decoder and renderer, optional observation source, review authority, clock and permitted delivery sink independently. Select one writer per authority. If two candidates claim an exclusive role, ask for a deliberate selection before writes. Do not execute arbitrary provider code named inside a document.
5. **Negotiate use.** Establish the actor and permitted scope at H, then return the allowed operations on the selected object. A local profile can limit these further. A client cannot add a right that the authority withheld.
6. **Recover before repeating.** Read outstanding operation identities, confirm the authority and account, settle unknown effects and reload current assignments. If the authority changed, keep pending operations attached to their origin until an explicit handover proves continuity.

Optional absence and corruption deserve different treatment. A missing optional F permits a usable statistics shell. A duplicate, failed dependency, invalid payload or incompatible required F blocks the affected composition. Catching any import exception and silently hiding the menu would make these states indistinguishable. A dedicated reader that requires F should explain exactly which capability is missing before opening a file.

## 6. Two ways into the same application

### 6.1 What Windows starts today

The Windows application currently opens a managed context or takes an explicit development root. A path helper has a user-profile mode, but normal startup without a managed context or the development selector fails earlier. A new supported local launch therefore needs an explicit product entry and storage rules. Renaming a development flag would leave its assumptions about workspace creation intact.

The managed entry checks world, surface, package IDs, selected profiles and a shared environment. Context creation handles a selector, session state and workspace resolution. The bootstrap binds the forecast application only when a workspace is available. The application opens `.stratbox/forecasting.sqlite3` below that workspace on demand. The menu depends on the application object. A reader who needs only an incoming request can consequently lose all access to the feature when a draft directory is missing.

The existing editor opens a draft by ID or creates a lending preset. It supports typed editing, rectangular and heading-based paste, note blocks, numerical authority choices, undo, local seals and XLSX. The revision selector feeds export while the grid can still show the draft. The paste dialog shows indicator and period without the scenario. The panel calls the repository-facing workspace for some actions. It uses the core error catalog and can request overwrite on export. These are concrete places to intervene before adding approval controls.

### 6.2 Compatibility has several independent gates

| Code | Gate examined on 29 December 2026 | Local result | Required correction or proof |
|---|---|---|---|
| V1 | Interpreter and core dependency | Both projects declare Python ≥3.11. Windows 0.2.1 requires `stratbox[http,dataframe,excel]==26.1221.2053`. Its managed package declaration agrees. Examined core reports `26.1229.1437`. The requirement check returned false | Select a jointly qualified release and align the declaration, application requirement and import identity. An exact constraint has a precise meaning [S3] |
| V2 | Dependencies for the full desktop | requests 2.34.2, urllib3 2.8.1, NumPy 2.3.5, pandas 2.2.3, openpyxl 3.1.5 and XlsxWriter 3.3.5 satisfied the six constraints in the three selected extras. PySide6 ≥6.6 was absent | Check dependencies for the chosen role in the real execution interpreter. A reader should not need all author extras |
| V3 | Target platform | The desktop targets Windows. The examined distribution preparation route has a narrower Windows x64 CPython 3.11 builder requirement | Prove the intended delivery route on its own supported builder and runtime. Linux source execution gives no such assurance |
| V4 | Declaration and target | The Windows connector declaration passed structural schema validation. The selected bindings ordered core before desktop. Isolated module-target inspection required an import binding where Windows declared a distribution | Reconcile the target check, actual launcher and consumer together. Updating only their order cannot fix the profile mismatch |
| V5 | Context compatibility | The Windows fixture passed its reader and entry guard. The corresponding platform context schema rejected it for three missing values | Run a producer-generated fixture through both readers and the actual entry. Version labels alone missed the mismatch |
| V6 | Consumer consistency | A deliberately wrong core release passed the isolated Windows entry check. A conflicting duplicate binding was order-sensitive | Reject duplicates before lookup. Compare selected versions and loaded payloads before enabling the application |
| V7 | End-to-end startup | An explicit local development root with the basic headless operation returned success and created input and output directories. Both the development and simulated managed diagnostic paths stopped at missing Qt | Keep basic diagnostics, graphical readiness, document use and end-to-end admission as distinct claims |

The connector and entry declaration use 4.0, while the runtime context reader expects 3.0. They are separate contracts. Changing one number to match the other is unjustified. The important test is whether one producer's valid payload reaches an application that interprets the same resources.

The available-root fixture lacked `data_root_identity` and both runtime package descriptions lacked `payload_digest_policy`. Supplying a synthetic root identity and a permitted content policy on both packages made the payload pass the platform schema and isolated reader. Windows then rejected the root identity as unknown. Removing the path and identity for an unavailable root still left Windows rejecting the digest policy. A missing directory and an incompatible decoder of the launch context are different failures.

A second diagnostic replaced the desktop target with an import binding carrying a contained source root. The isolated target check then resolved the module, while the Windows entry still required a distribution binding. The later launch path can be more permissive than the earlier inspection. The Windows compatibility check also imports a target helper absent from the examined interface. Repair the validation tool before using a green result as a delivery gate. These probes used isolated contract code and synthetic declarations. A full platform build remains open.

### 6.3 Two headless runs through the Windows application context builder

Run M4 twice for each entry, first with a single source tree and then with separate roots. Use a fresh process on each transition. First resolve the synthetic routed provider in a short-lived scope and close it. The offline edits use no HTTP provider. For the managed route use the Windows application's synthetic activation fixture, build the context and then invoke the entry guard separately. For the other, pass an explicit local development selector. Use separate empty directories. Construct the adapted headless `ForecastApplication` directly for each selected workspace. The fixture still describes the Windows test contract. No managed package installation or validation of its claimed payload occurred.

1. In each combined launch create A with the lending preset for 2027–2029. Paste two scenarios with years in descending order and retail before corporate, using the amounts in section 3.3. Add “Rates stay high” and seal.
2. Close both processes. Switch to the corresponding split layout without copying either database. Reopen the prior seal. Paste Base in ascending years with corporate first and 115 in place of 117. Compare actual before and after values. Save the new path and “Rates higher” together. Seal again.
3. Change only the text to “Rates higher for longer” and seal. Reopen and export each seal. Compare full content identities and file digests with the same operation through a direct F client and a headless Windows application baseline in independent roots.

| Code | Read under test | Managed fixture | Local development entry |
|---|---|---|---|
| PAIR1 | First seal recovered after moving the code | Matched | Matched |
| PAIR2 | Direct value changes in the reordered Base selection | Exactly 117 → 115 | Exactly 117 → 115 |
| PAIR3 | Alternative at end-2028 | 120 throughout | 120 throughout |
| PAIR4 | Text-only edit | Third distinct seal, 115 retained | Third distinct seal, 115 retained |
| PAIR5 | Three content identities and three XLSX byte digests compared with the direct client | All matched | All matched |

The local authoring counters were deliberately the same across these clients. Section 3.3 changes that one condition and reverses the file-equality result. The paired test used confirmed text ranges. Arbitrary-workbook import remains a separate capability. The application contexts were real. The managed producer, graphical window and shared workflow were outside this test.

### 6.4 Recommended launch contracts

**Managed Windows.** Let AppDock select and activate the declared application and supply the admitted resource context. Validate it before resolving directories. Separate the right to open a request from any right to write a private draft or consult statistics. Keep activation, application health and resource acquisition at this boundary. A user who can launch the world may still have no current task.

**Local application.** Accept an explicit private profile, a file or a request reference. Offer an inbox when H is configured. Opening a permitted presentation should not initialize a statistical space, create the author's directories or import the lending editor. Selecting Create or Edit prompts for a private workspace if needed. A minimal local reader can use the same F application operations through a smaller shell. A Python caller can use them directly.

For the first desktop release use one desktop surface with a review-only route that requires no draft directory. A dedicated review surface becomes worthwhile if distribution size or permissions require separate delivery. A synthetic binding graph scoped to the desktop admitted C, F and the Windows client there, while a review surface selected F and a reader. Leaving the core binding's required-surface list empty made it global and pulled it into review. Test the resulting set, including transitive dependencies.

In a separate role-selection probe, adding write, export and preview requirements changed the selected resources. Approval, comment and append were not recognized as data-access verbs. Treat discussion and approval as application commands. Select one supported data declaration model. A default root and a set of named data roles cannot simply be superimposed. A root supplied by a host does not imply permission to create a private database beneath it.

## 7. What each participant sees

### 7.1 Share the work behind the screens

A request link carries an authority reference and an opaque request reference. It can optionally focus a permitted thread. It carries no grant, local path, executable module or asserted username. Resolve it through the selected trusted profile. When a person opens an older link, show that submission with its history and a separate link to the current request where authorized. Never redirect an action on the old number to a different one.

Use a single headless application interface for the following operations. Return data and permitted next actions so a small reader, a desktop dialog or a future mobile view need no independent implementation of the decision rules. All names in this table describe proposed responsibilities.

| Code | Operation and significant inputs | Common result | Client responsibility |
|---|---|---|---|
| U1 | List inbox, sent items or issues for a purpose, cursor and limit | Authorized summaries, outstanding responsibility, freshness and continuation | Group by action needed. Hide inaccessible items, including counts |
| U2 | Open an exact request or issue, optional focus anchor | Fixed subject, presentation references, allowed actions, current status, known limitations | Check required members can be displayed. Focus the requested detail |
| U3 | Prepare and apply an import or edit against a named parent | Mapped changes, exclusions, ambiguities, findings and a target-bound preview | Supply file choice, clipboard, locale and explicit confirmation |
| U4 | Compare two authorized revisions or presentations | Changed values, derived effects, note differences, mapping uncertainty, coverage and unresolved threads | Let the user switch between changes and the complete reviewed view |
| U5 | Prepare a share, opinion or decision request | Exact disclosed material, proposition, chosen recipient, expected predecessor and blocking checks | Show purpose, exclusions, original-file inclusion and an explicit send action |
| U6 | Submit, replace or withdraw with a stable operation ID | Recorded position in history, resulting task references and next responsibility | Keep the sent entry. Reconcile an unknown outcome before repeating |
| U7 | Ask, answer, propose, resolve, reopen or decide | Effect on this exact request, remaining requirements, immutable receipt or a specific conflict | Keep a typed reply when the target changes. Ask before retargeting |
| U8 | Settle an earlier operation and refresh current status | Original effect at acceptance, independently current state, permitted recovery | Replace “Checking” with the actual outcome. Do not recast a historical answer as current |
| U9 | Issue the eligible packet, read it or inspect delivery | Issue, exact members, mandate, status for a purpose and separate destination receipts | Download unchanged bytes. Make the next undelivered destination explicit |

### 7.2 Screen sketch for Windows through AppDock

An author comes in through the existing desktop. Retain the host's session controls. Add a forecast workspace that can open with only the capabilities needed for the selected action. These sketches specify content and focus order. Rendering and usability testing remain open.

| Zone | Forecasts · Jo · Working privately | Principal control or status |
|---|---|---|
| W1 · Left navigation | **Needs my attention 1** · Drafts · Sent · Issued | “Pat asked about 117” opens Q1 and its thread |
| W2 · Header | **Corporate lending · Private draft** · Based on R1 · Q1 still open | Open submitted copy · Compare with R1 |
| W3 · Main grid | Base · End-2028 · 117 → **115** trillion RUB. Alternative · 120 unchanged | Open workbook · Paste · Review mapping · Undo |
| W4 · Alongside | Rates note · “Rates ease soon” → “Rates stay higher for longer” | Show original fragment · Reply to Pat · Link this change |
| W5 · Bottom strip | One entered change · One note changed · Calculated effects available · No statistical connection required | Save privately · **Prepare replacement** |

Selecting **Prepare replacement** opens a confirmation sheet. Its title reads “Replace Pat's review of 117 with a request about 115?” It lists both scenarios, the paragraph, any excluded workbook areas, the retained file, unresolved questions and the reviewer. Use different verbs for Save privately, Withdraw Q1 and Replace Q1. If a replacement fails, display the saved draft and the last confirmed request separately.

| Zone | Sent · Q2 · Jo | Principal control or status |
|---|---|---|
| W6 · Header | **Waiting for Pat** · Earlier answer applies to Q1 | Open earlier answer · Refresh |
| W7 · Evidence | P2 · Table and rates note · One required position · No open blockers | Preview exactly what Pat sees |
| W8 · After approval | **Pat approved Q2** · Ready for issue to the selected audience | Review recipients · Issue unchanged packet |
| W9 · After issue | **Issued I2** · One delivery pending · Projection optional | Open I2 · Inspect receipt · Settle outstanding delivery |

The grid, exported file and decision summary must always name their subjects. When viewing P1, both the displayed 117 and Download reviewed file refer to P1. A separate action returns to the 115 draft. The display must never suggest that selecting a historical export has changed the editable grid.

### 7.3 Screen sketch for the local application and the short review route

The local entry offers **Open request**, **Open file** and **My forecasts**. A request can bypass the home screen. A reviewer does not have to create a draft, select a statistical profile, edit a formula or identify a directory. Windows can render the same review pane. A narrower display can stack the comparison, discussion and decision in this order.

| Zone | Review · Pat | Principal control or status |
|---|---|---|
| UI1 · Inbox | **Decision requested** · Corporate lending · Jo · Replaces Q1 · Due date if assigned | Open changes. Shares and advice have distinct labels |
| UI2 · Fixed header | **Q2 · R2 · End-2028** · Approve both paths for 2027–2029 and the rates note? | Open complete P2 · Inspect scope |
| UI3 · Comparison | Base **117 → 115** · Alternative **120 → 120** · Trillion RUB · One changed paragraph | Show source fragments · Show calculated consequences |
| UI4 · Thread | Pat on Q1, 117 · “Which rates support this?” Jo · “We now assume higher rates for longer.” | Ask about 115 · Confirm resolution if responsible |
| UI5 · Action area | “Your earlier answer concerned Q1. Q2 is waiting for you.” | **Approve Q2** · Object · Return for revision |
| UI6 · Confirmation | Both paths · 2027–2029 · Rates note included · Current assignment | Confirm decision · Cancel |
| UI7 · Receipt | **Recorded for Q2** · Decision reference · Issuer's action pending | Open record · Back to inbox |
| UI8 · A month later | **Issue I2** · 115 and 120 · Status for this use last checked at the displayed time | Open issued file · Show decision history |

When the local user is the author, My forecasts opens the same editable grid and confirmation as W2–W5. A user with only a detached packet sees **Prepare reply** and **Save response**. An offline reader sees the last authorized view plus “Current status unconfirmed.” Do not label a local save as a successful approval. Opening an original-only file without confirmed mappings offers a question on the retained fragment and a side-by-side view. Remove any claim of a complete numerical comparison.

Keep focus on the economic key and the original question across sorting or navigation. Show old and new values in text, including units and coverage, so color is supplementary. The answer area names the request in its button and confirmation. A changed assignment preserves the user's draft text, disables a binding reply and explains where the question now belongs.

### 7.4 States that a user must be able to distinguish

| Code | Condition | Useful action still possible | Honest screen message and limit |
|---|---|---|---|
| F1 | No network, permitted cached copy | Inspect the frozen view, prepare a response if private storage exists | “Last checked yesterday.” Show “Response pending” only after a local save. Recheck authority before sending |
| F2 | No writable draft directory, H online | Open an authorized request or a transient supplied file | “Drafts cannot be saved here.” A decision needs a recoverable operation identity, held by a permitted client store or established at H before submission |
| F3 | No store for unresolved operations and no server-prepared identity | Read and copy an allowed reference | “We cannot recover an interrupted answer here.” Hold binding actions |
| F4 | Statistics unavailable | Review and calculate from included material | “Using the captured basis. Refresh unavailable.” Never convert missing data into zero |
| F5 | Decoder or writer missing | Open an existing compatible presentation | “File interpretation unavailable” or “New Excel export unavailable.” Distinguish the two |
| F6 | Identity, assignment or visibility changed | Keep permitted history and unsent text only under policy | “Your assignment changed. Refresh before deciding.” Do not disclose a restricted successor |
| F7 | Submit timed out | Retrieve the operation receipt | “Checking whether the answer was recorded.” Disable a second conflicting action |
| F8 | Incomplete or ambiguous input mapping | Compare known portions and attach a question to the exact original | “Three rows were not matched.” Never show “No changes” for an unexamined portion |
| F9 | Previous issue withdrawn | Show historical material where authorized | “Withdrawn for this use. No replacement selected.” Do not open an older file as today's guidance |
| F10 | F absent in an optional composition | Continue statistical work | “Forecasts are unavailable in this installation.” A mandatory review entry instead stops before work |

## 8. Where the document, numbers and facts live

### 8.1 Reuse the hierarchy without sharing working state

Treat `forecasts/` as a logical forecast root separate from statistical `data/`. These names express custody and retrieval. Each can map to a private directory, a controlled object collection or a table with equivalent semantics. The review authority has its own persistent store. Never infer the authoritative outcome from the location of a file.

| Code | Logical location | Contents and lifetime | Transfer rule |
|---|---|---|---|
| FS1 | `forecasts/originals/<document>/<capture>/` | Immutable accepted bytes, original name as metadata, capture actor and time | Private by default. Share only if deliberately included for this audience |
| FS2 | `forecasts/records/<document>/<set>/` | Confirmed rows and descriptor, from direct entry, paste or interpretation of an original | Retain source, mapping, omissions, override decisions, definition and set identity |
| FS3 | Private state and drafts | Local SQLite history, edit buffers, undo and unfinished outbound requests | Never ship the working database as a review. Back up according to the promise made for private work |
| FS4 | Retained presentations | Immutable disclosed members, a bounded view, note, original excerpts and verified manifest | H must obtain durable custody or a durable verified reference before accepting Q |
| FS5 | Review and issue records | Ordered requests, grant changes, discussions, answers, blockers, receipts, issue selections and delivery intents | Serve purpose-limited projections. Keep enough history for a cold, independently authorized reader |
| FS6 | Optional analytical contribution | Explicitly admitted, issued forecast rows and their projection receipt | Send to a distinct forecast relation in the common analytical universe |

There is no compulsory `readables/` layer. A transient parsing cache can be discarded. A captured fragment used for review becomes evidence in the presentation and must survive. A generated workbook for review travels with its own identity. An issued file stays recoverable when the author removes the original and the analyst changes the renderer.

The same descriptor must admit a user-supplied records table without requiring a redundant workbook. If the person supplies both, show their origin and any differences. Choose the authoritative input per scope before applying. A later source import cannot silently overwrite a manual override. Distinguish a full replacement from a patch and missing from clear, unchanged, zero and unrecognized.

### 8.2 A minimally useful portable packet

| Code | Required meaning | Smallest useful representation and validation |
|---|---|---|
| K1 | What is being reviewed | Authority, D, revision occurrence and ancestry, content identity, P, purpose, scope, visible limitations and the requested action. Bind Q and its assignment separately when sent |
| K2 | What the recipient can inspect | Member names, length, type, content digests, exact view or permitted fragments and identified note blocks. Verify the complete declared set |
| K3 | What the numbers mean | Optional confirmed rows with stable local definitions, scenario, dates, time basis, dimensions, unit, scale, decimal text or explicit state and origin |
| K4 | Why a difference was reported | Old and new keys, mapping basis, direct versus derived origin, changed note spans, exclusions and unresolved ambiguities |
| K5 | What a reply addresses | Original Q, assignment, presentation, scope and anchor, one operation identity and the proposed action. Authority derives actor and checks grant independently |
| K6 | What proves acceptance | Returned receipt tied to the accepted body, decision position and order. The current head and current eligibility are separately refreshable |

For a ZIP handoff, place data and permitted content inside a bounded envelope with an explicit member list. A recipient checks uniqueness including normalized names, relative containment, declared sizes, total expansion, schema support and actual bytes before opening. Treat embedded formulas, references and attachments as data under the reader's policy. Do not load executable objects, follow links automatically or trust a sender label. An expected digest supplied through a trusted authority identifies the bytes. A replacement file carrying its own new digest cannot authenticate itself.

Use a small display model so the reader need not recompute the workbook. Preserve original precision, explicit display scale, decimal separators, rounding rule and any hidden precision relevant to the question. A formula with unverified cached output remains visibly qualified. A captured fragment supports “this is what was shown.” It cannot justify a verified recalculation. If approved scope requires verified calculation, resolve that limitation before requesting a decision.

### 8.3 Minimal integration with actuals

The local time key for the example is the closing stock at 31 December 2028. A 2028 flow, average balance, differently consolidated portfolio or value in a different scale needs an explicit conversion or a different comparison. Scenario is part of the forecast coordinate. An observation can supply a common comparison for two scenarios without becoming either one. A registered series is unnecessary to check that 117 divided by 105 minus one is about 11.43%, while 115 over 105 gives about 9.52%.

| Code | Use of an observation | Minimum evidence | Effect of a later revision |
|---|---|---|---|
| O1 | Show a reference alongside an authored number | Selected series, definition, dimensions, period basis, unit, scale, value, source issue, availability and comparison time | Refresh the side panel explicitly and label the newer reference |
| O2 | Derive a forecast from a selected base | O1 plus transformation, information cutoff, independently qualified availability, adopted value and method | Keep the earlier operand. Propose a separate draft and preview the dependent changes |
| O3 | Evaluate an issued forecast against an outcome | Exact issue and scenario, mapped target, observation vintage policy, evaluation date and error definition | Keep each score with the observation used. A revised outcome can produce a new score |

For the first bridge, return a finite, typed selection or an explicit reason such as ambiguous, incompatible, late or unavailable. Require the precise period and dimensions, including any filter that identifies the requested series. In the current selector the local indicator ID labels the result. Row matching depends on period and the supplied predicates. Never rely on a local title to select an observation. Verify availability for every contributing value. Distinguish a period cutoff from an information cutoff even when both are shown as dates.

The default contribution to the shared universe contains only authorized issued records. A minimum key is origin authority, document, issue, projection, scenario, local measure and full dimensional and time coordinate with its effective value role. Carry the selected revision, mapping, units, timing, eligibility, scope and permitted derivation evidence. Keep ordinary facts queries observation-only. An independent forecast with identically named rows has a different lineage. A selected synthesis names its constituents and rule and receives its own document and decision.

Start with an explicit comparison join over a frozen selection. Materialize a forecast relation only for repeated authorized queries. Accept a complete projection against declared membership, produce a separate receipt and record withdrawals so a delayed retry cannot reinstate obsolete material. A valid original-only issue may contribute zero rows. Projection failure leaves an issued packet available and an outstanding analytical action. Do not copy drafts, private titles, source directories or discussion transcripts into the analytical store.

## 9. Where a shared decision can live

### 9.1 Apply the same tests to three delivery models

An agreement must survive the author's exit, distinguish two responses to the same obligation, reveal that a submission has been replaced and support a second reader a month later. A method that satisfies only the first test is still useful for consultation. State exactly what it provides.

| Code | Test | Portable packet and reply | Directory with one accepting writer | Small service with an ordered store |
|---|---|---|---|---|
| T1 | Who sees the current edition? | Recipient sees the edition sent. A disconnected copy has no reliable succession information | Readers see the last verified accepted index or receipt, qualified by its freshness | Authorized readers query the current request and immutable earlier subjects |
| T2 | Who sent it? | A sender field is an assertion. Use an admitted channel and independent identity verification at import | Bind an authenticated drop or validated envelope to a principal. Folder and filename alone are insufficient | Authenticate the session and resolve the actor, responsibility and grant when processing the command |
| T3 | Who can decide? | Anyone can prepare text. A binding effect requires an accountable importer with current grant data | Only the designated writer checks assignment, subject and prior state and accepts the response | Every accepted mutation goes through one conditional decision path |
| T4 | What survives author exit? | Transferred bytes and independently retained replies. Reconciliation may wait for an importer | Stored proposals, committed state and retrievable receipts if custody outlives the author. Work pauses if the writer is absent | Independent store and service recover accepted work, pending notices and outcomes |
| T5 | How do simultaneous changes behave? | Preserve both candidates. No independent shared order | Compare the expected parent inside the writer. Quarantine conflicts and retain both proposed bodies | Compare the parent and grant in a transaction. Return the winning head and a conflict |
| T6 | How does a lost reply settle? | Reimport the same identified proposal and ask the accepting party for its receipt | Query the accepted ledger by operation ID. The writer can regenerate a missing receipt file | Retrieve the durable receipt or replay the unchanged operation under the same identity |
| T7 | What is the operating cost? | Least infrastructure. More manual tracking, stale copies and reconciliation | Intake, quarantine, writer custody, freshness, handover, recovery and independent inspection | A running endpoint, identity integration, backup, access review, support and recovery |
| T8 | Best initial use | Informational share, disconnected reading and prepared advice | Supervised binding pilot where one writer and reliable handover can be demonstrated | Default for an inbox that must accept decisions while authors are away |

**The recommended minimum for binding review is one logical writer for a request history.** A compact service is the simplest default product experience. It does not need a calculation farm, a messaging platform, always-on clients, a separate search system or a complete analytical database. Start with one process, one transaction store local to that process and retained packets. A controlled directory can carry the same commands to a supervised writer. If nobody can own such a writer, make the first deployment useful for file review and advice and label its limits accurately.

### 9.2 Why a shared folder is more work than a shared name

A credible directory pilot has four roles. An intake collection receives immutable proposals. A writer reads complete submissions, verifies membership, establishes actor and scope, and orders acceptance in its own durable store. A receipt collection exposes authorized results. A read projection lets recipients recover views and succession without opening the writer's database. One writer can operate on demand if users understand the delay.

1. Give each proposal a stable operation ID and a complete manifest. Transfer to staging and expose an explicit ready signal only after verification. Repeated appearance of the same signal is harmless. A partial set remains inadmissible.
2. Discover proposals in any order. Never use modification time, sorted filenames, clock time on the sender or directory enumeration as acceptance order. If a necessary predecessor is missing, keep the proposal pending with a visible reason or reject it explicitly.
3. Accept the decision and record its receipt in one transaction at the writer. Publishing a receipt file is a separate recoverable projection. Re-create that file by identity after failure. The absence of a file alone cannot prove rollback.
4. Publish the exact read projection for its audience. A cached index can describe the last confirmed state. It cannot grant an exclusive right to act. A second party must be able to verify that the referenced packet is complete.
5. Before changing writers, stop old acceptance, exclude further writes from the old owner, reconcile pending operations, verify the last order and grant state and test the successor. If exclusion cannot be proven, pause decisions. Two writable restorations can both be locally consistent.

Keeping the transaction store next to the writer avoids making independent users depend on locking behavior of a remote database file [S4]. A shared folder can still carry immutable bytes. Qualify its actual visibility, conditional creation, readback, failure and handover behavior separately. The local directory experiment below does not establish those properties on any remote filesystem.

### 9.3 Why a small service earns its place

The moment a colleague must know whether a replacement arrived while the author is offline, somebody other than the author must answer. Once a directory needs a continuously active receiver, assignment checks, freshness queries, conflict handling and receipt lookup, much of a service is already operating. A small explicit service makes that responsibility visible. Start with request, view, response, issue and receipt operations. Polling a bounded inbox is sufficient. Notifications can lag or fail without changing a decision.

Choose the directory instead when one named operator can process batches, delayed decisions are acceptable and the storage contract has passed the same failure tests. Choose detached exchange when recipients cannot reach any shared authority and the task is reading or returning advice. Consider a replicated service only after demonstrating a recovery or availability objective the single writer misses. Replication must preserve one accepted order per scope, including during failover.

### 9.4 Keep the inbox small

A separate size experiment used a real output from the paired Windows context test, wrapped as a compressed ZIP containing the workbook and a small view description. The initial workbook was 9,816 bytes and the packet 9,336 bytes. The replacement workbook was 9,813 bytes and its packet 9,329 bytes. The check compared an independently retained expected digest, required the two declared members and checked the workbook digest. It accepted each original, rejected a truncated packet and rejected the replacement presented as the original. It did not validate all possible archive formats or authorize a sender.

| Code | Synthetic inbox | Inline packet in each JSON row | Summary rows only | Summaries plus one requested raw packet |
|---|---|---:|---:|---:|
| QL1 | One entry | 12,622 bytes | 161 bytes | 9,497 bytes |
| QL2 | 100 entries | 1,262,191 bytes | 16,091 bytes | 25,427 bytes |

Use distinct decimal-string IDs starting at zero, a document ID, a 64-character view digest, action, period and short note label. Serialize compact sorted JSON and compare with adding the same Base64 packet to each entry. This isolates payload duplication. It measures serialized bytes before transport compression, without caching or protocol overhead. The 100 entries reuse one small packet. It is not a forecast of production traffic. In real summaries omit any sensitive note content the viewer cannot see.

List the minimum permitted metadata first. Fetch a fixed presentation once on demand, cache subject to policy and recheck current rights before actions. Page long discussions by a stable cursor. Keep large files outside frequently read events. If members live outside the transaction store, stage and verify them first, then commit durable references. Retain referenced bytes and clean up unreferenced staging only after checking in-flight operations.

## 10. How to accept a decision once

### 10.1 Model the obligation separately from the answer

Use distinct identities even when a small implementation stores several in one row. A local content seal can be shared by multiple revision occurrences. A presentation can be shared by successive requests. A position survives reassignment. An issue may remain usable while a different revision is under review.

| Code | Record and uniqueness scope | Invariant the writer must preserve |
|---|---|---|
| H1 | Authority and history generation | A fresh reader can identify which writer and continuity proof govern this history. A restored fork cannot inherit live rights merely by copying an ID |
| H2 | Document D, revision occurrence R, content identity | Stable lineage and parent. A new author's independent path never overwrites another D |
| H3 | Presentation P, exact members and approved scope | The retained material belongs to R. Changed visible content receives a new presentation identity |
| H4 | Request Q, purpose, proposition, predecessor, roster, rule and current selection | One current request per declared decision scope in the simple route. Explicit replacements only |
| H5 | Required position S and assignment T | Current actor and grant generation are verified at acceptance. One effective terminal decision per Q and S in this route |
| H6 | Thread, original anchor and blocker status | A mapped successor links back to the original. The person entitled to close a blocker is known |
| H7 | Operation, actor, canonical body and receipt | Same identity and body return the original result. Reusing an identity for changed intent is a conflict |
| H8 | Issue, mandate, exact presentation and purpose | Issue references the decision set and packet it relied on. Current-use selection can change without rewriting that history |
| H9 | Notice or delivery intent and separate receipt | A retry can recover a pending effect without repeating the originating business decision |

For one approver, keep one required position. Advice creates an advisory assignment with a return recipient. It never fills the decision position. Asking someone to prepare a conclusion leaves the original holder responsible. Delegating the decision is a separate authorized operation that advances the assignment generation. If that path is unsupported, leave it unavailable. A participant cannot delegate merely by forwarding a link.

### 10.2 A minimal command with an explicit target

An illustrative body for the first late approval is shown below. Short values stand for opaque references. The authenticated principal comes from the connection or a verified intake channel. The authority resolves the retained assignment and packet. The client cannot grant itself access by filling fields in this object.

```json
{
  "authority": "A",
  "operation": "answer-71",
  "action": "approve",
  "document": "D",
  "revision": "R1",
  "presentation": "P1",
  "request": "Q1",
  "position": "S1",
  "assignment": "T1",
  "grant": "G1",
  "scope": "both-paths-and-note",
  "reason": "Agreed on the submitted assumptions"
}
```

An example receipt records operation `answer-71`, sequence 5, Q1, its exact subject and `historical` as the effect at acceptance. A separate refresh shows active request Q2 and Pat's outstanding position. A later receipt lookup can give the same immutable answer even when Q2 has itself been issued. Record both authoritative acceptance time and order. The sender's stated composition time is optional context.

### 10.3 The acceptance transaction

1. **Prepare the client operation.** Persist the exact body, intended authority, account and an opaque operation ID before sending. With no client write permission, a server-created, retrievable intent can fill this role. A new ID is a new intent. If no recovery route exists, hold the binding action.
2. **Resolve the caller and target.** Authenticate, check current permission to use this endpoint and delimit the authority. Bound and validate the representation before computing a canonical request identity. Reject duplicate fields and incompatible meanings. Do not include retry timestamps or transport headers in the business body.
3. **Look for an accepted operation.** Within the authoritative transaction, use authority, authenticated actor and operation ID. Same body returns the original receipt to an authorized caller, even after assignment or head changes. A different body returns a conflict. After access loss disclose only the permitted status or refer settlement to an authorized operator.
4. **For a new operation, recheck all conditions.** Verify document, request, R, P, scope, position, assignment, grant and applicable policy. Check the expected parent on replacement. Reject a genuinely revoked grant or wrong actor. Distinguish a valid response to a superseded request from an unauthorized action. A stale response can be retained as history only under a policy that permits it.
5. **Decide the effect.** An eligible live answer can fill the open position once. A permitted late response is historical. A new operation attempting the same occupied position cannot create a second result. An objection, return or blocking question must affect issue eligibility according to the declared rule.
6. **Commit one change.** Atomically advance the applicable state, append the ordered event, store the canonical operation and receipt, and add any notification intent. A conflicting head update or occupied position aborts the new effect. Where supported, use a conditional update and a uniqueness constraint in addition to the application checks.
7. **Acknowledge after commit.** Return the recorded result and a separately identified current projection. Materialize inboxes and send notices from recoverable state. A notice failure is an outstanding communication task. Never repeat an approval to repair it.

The local prototype uses an immediate SQLite write transaction to order checks and updates. A competing writer can encounter a busy result [S5]. Apply a bounded retry policy to a known uncommitted attempt. A dropped connection around commit has a different remedy. Query or replay the same operation at the same authority. Over HTTP, a strong conditional request can prevent a stale update [S6]. An HTTP precondition alone cannot recover the earlier response or recognize a new operation ID as a second answer to the same obligation.

### 10.4 Transitions that change the user's next action

| Code | Event | Guard and effect | What remains to do |
|---|---|---|---|
| J1 | Share for information | Authorized audience can inspect P. No position created | No decision owed |
| J2 | Ask for advice | Advisory task and return recipient recorded | Return advice to its requester. Original authority stays put |
| J3 | Request approval | Explicit Q, P and independent decision holder, scope and predecessor checked | Holder reviews the fixed material |
| J4 | Ask or propose | Keep the thread on its original revision and anchor. Show blocking status and who can resolve | An author may reply or change a private draft. A proposal does not change R |
| J5 | Replace | Atomically check active predecessor and outstanding blockers. Create new Q and assignments, mark predecessor superseded | Review changes. Carry relevant questions with original text. Do not transfer a vote |
| J6 | Withdraw or revoke | Withdraw ends the live request. Revocation removes authority within its scope | Retain history under access policy. A revoked grant cannot authorize a new decision |
| J7 | Object or return | Record the applicable terminal response. Hold issue | Author addresses reasons and explicitly resubmits if appropriate |
| J8 | Approve | Fill the eligible position. Check other required decisions and blockers independently | Show exactly who or what is outstanding. Issuer still acts |
| J9 | Issue | Recheck current subject, decisions, open blockers, audience and exact complete members at commit | Retain the issue. Track delivery and any analytical contribution separately |

The narrow first route uses one author and one independent reviewer. For parallel review, serialize updates to the affected positions and re-evaluate the whole rule before issue. One approval and one objection cannot satisfy unanimity. For sequential review create the next live task only after the prior condition is satisfied. Treat deadlines and reopening as explicit rules. A blocker accepted after preview must prevent issue until it is resolved. If issue committed first, route the later concern to a correction case.

A lost response and a lost request can look identical on the client. The UI should say “Checking answer” for both. If the authority is unavailable, keep the pending record. Absence from a stale replica, a missing notification or an empty directory never establishes non-acceptance. Retain operation identities for the supported recovery horizon. After that horizon, archive the decision with a retained lookup or require explicit reconciliation. Avoid silently creating a new intent after expiration.

## 11. What survived two client exits and two writer crashes

### 11.1 Reproducible local experiment

This test joined **actual exports from the moved forecast code** to **a separate experimental authority**. It did not add shared review to the existing SDK. The trial deliberately separated preparing the material, accepting a decision and recovering it.

**Material.** In an isolated process, use the L1 combined layout to create one annual stock indicator in trillion RUB for 2027–2029. Use Base 105, 117, 130 and Alternative 106, 120, 135 with a rates paragraph. No actuals, external reader or calculations are necessary. Seal and export. Start another process with the split layout, reopen the same author database, export again and require byte equality. Change the middle Base value to 115 and the paragraph from “Rates ease soon” to “Rates stay higher for longer.” Seal and export again.

An independent workbook read checked `Forecast!E2`, `Forecast!E3`, `Basis!B6` and `Note!C2` against the intended values, revision and text. The files contained 7,716 and 7,723 bytes. Retain the two byte strings in memory and delete this temporary author directory, including its database and files, **before** the review processes start. This is a different fixture from the larger lending preset in section 6.

**Execution.** Run a standard-library-only controller and spawn an authority plus two clients. Give each client an independent private root and SQLite outbox. Send line-delimited JSON over separate local named pipes, with a synthetic actor fixed to each channel. Only the authority opens its history database. The test uses no statistical data service. The controller controls failure timing and compares results. It makes no claim to authenticate a real person.

**Persistence.** The one-document prototype used a head row, rounds with fixed subjects and packet material, events with an integer order, decisions unique by request and position, receipts unique by actor and operation within this authority, issues and notice intents. Store the exact canonical body alongside the receipt. Each client commits its outgoing body before transmission and marks it settled after a known result. In this small fixture the workbook is embedded in the presentation. Larger deployments should use separate verified members.

The accepting loop can be reproduced from these operations. The compact pseudocode deliberately leaves policy details to section 10.

```text
begin immediate
    read active request
    if receipt exists for actor and operation
        compare stored canonical body
        return prior receipt with separately read current request, or conflict
    check actor, request, presentation, scope and assignment
    on send, conditionally replace the expected head and insert the round
    on vote, require a free position and classify live or historical
    on issue, require the current approved round and its retained packet
    append event and record the affected decision or issue
    insert receipt and one notice intent
    interrupt here for the rollback trial
commit
interrupt here for the lost acknowledgement trial
return receipt
```

All conflict and early-return paths end the transaction without adding an effect. The real product must check current disclosure rights even on replay. The prototype assumed standing read permission for the two synthetic participants and one fixed grant. It did not implement full revocation, delegation, permission changes or blocker resolution.

### 11.2 What each fresh process found

| Order | Request | Intervention | Observed state |
|---|---|---|---|
| 1 | Q1 | Jo sends R1 and P1 with 117 and 120 | Pat's inbox contains Q1. Jo has no incoming decision |
| 2 | Q1 | Pat asks “Which rates support 117?” as a nonblocking question. Jo exits | A fresh Jo process and Pat see the same two ordered events and retained question |
| 3 | Q1 | Jo answers that rates are expected to stay higher for longer | The reply points to the original question |
| 4 | Q2 | Jo explicitly replaces Q1 with R2 and P2 for 115 and 120 | Q2 is current |
| 5 | Q1 | Pat approves Q1. The writer exits immediately after commit and before acknowledgement | The client sees unknown. After both restart, the outbox still has the intent. One historical decision already exists. The identical retry returns receipt 5 and Q2 remains due |
| 6 | Q2 | Pat approves Q2. This time the writer exits immediately before commit | After restart the history still ends at 5. Retrying the stored body records one live approval at 6. Pat's inbox clears |
| 7 | Q2 | Jo issues the approved packet. Pat repeats the earlier Q2 operation | One issue exists. Pat receives the original approval receipt at 6. No extra event is added |

After another writer restart, two clients with **empty personal roots** retrieved the same seven events and bodies, seven accepted receipts, seven notice intents, two decisions and one issue. The retained Q1 file and issued Q2 file matched the original byte strings and passed ZIP member integrity checks. An intent in this trial only records work to be done. It does not show that a notification was delivered.

The workbook run kept E2 fixed. A separate data-only run used D5 and C6 as the original and successor anchors. The heading-reorder experiment in section 6 exercised real edits. Together these establish persistence and separation of the two targets. They do not establish automatic recognition of an arbitrary moved workbook cell.

### 11.3 Seven attempts that must leave the ledger unchanged

Immediately after recovery of receipt 5, run these attempts and compare head, history, decisions, receipts and notice counts before and after the group.

| Code | Attempt | Observed refusal |
|---|---|---|
| X1 | Same actor and operation, changed reason | Body conflict |
| X2 | New operation, same vote on the occupied Q1 position | Position occupied |
| X3 | New operation, opposite vote on that position | Position occupied |
| X4 | Author tries to approve the reviewer's position | Wrong actor |
| X5 | Submit an answer naming Q2 but P1 | Target conflict |
| X6 | Issue the replaced Q1 | Issue blocked |
| X7 | Issue Q2 before the live answer | Issue blocked |

All seven were refused. State remained identical. The first refusal exercises command identity. The next two exercise business uniqueness. Removing either check leaves an independent failure mode.

### 11.4 Three ways to challenge the ordering guarantee

**Concurrent authors.** Two author processes used a barrier and submitted different successors of the same expected predecessor. Repeat 100 times, using the accepted head as the next predecessor. Exactly 100 sends won and 100 conflicted. Both sides won some races. The losing bodies remained in their own outboxes and a separate reviewer's inbox named the winning successor every time. The writer serialized intake. This tests racing clients against one writer. Concurrent database throughput was outside the experiment.

**Directory intake.** Place a replacement and two identical copies of the old approval into synthetic actor-specific intake directories. Give files names in reverse order of processing. In a separate database for each permutation, process one item at a time through the same acceptance function with a freshly opened handle. All six orders left one Q1 answer and Q2 outstanding. In two, replacement came first and the answer was historical at acceptance. In four, a copy of the vote arrived first and the original receipt remained live at acceptance. A repeat never changed that effect. This was controlled local file intake with synthetic mapping, without a production watcher, remote locks or automated failover.

**Two independent copies.** Copy a one-request authority into independent in-memory stores immediately after order 1. In one, approve. In another, object. Each accepted its own outcome at order 2 and rejected the opposite vote afterwards. Both local uniqueness constraints held. A third copy accepted replacement first and classified the identical Q1 vote as historical at order 3. In the first store, replacing after approval and replaying the old vote returned its original live receipt at 2 alongside current Q2. These histories cannot be reconciled by picking the greatest counter. The required property is exclusive acceptance for the scope.

### 11.5 Handover and recovery beyond this trial

For a real replacement of H, first stop or fence the old writer. Capture a consistent state including the current index, assignments, canonical bodies, operation receipts, issue selections, pending intents and every referenced member. Verify membership against an independently retained checkpoint. Restore into an isolated location without write authority. Open old Q1, current Q2 and I2 from a different client. Replay a known operation, try a conflicting successor and check that no external effect is re-sent. Establish the new authority's continuity before enabling writes. Reject the old writer in a deliberate test.

A processor with the right database and missing presentations cannot reproduce the review. A copy with intact files and missing decisions cannot establish issue rights. If neither candidate can prove which operations were accepted after the last common checkpoint, expose the last verified read-only history and require reconciliation. Do not retry unknown decisions against the new endpoint on speculation.

## 12. Which files change and in what order

### 12.1 Move by responsibility

This is a proposed migration map within Strategy Box. The paths in the first table are relative to `stratbox/src/`. F denotes `stratbox_forecast/`. Destination names describe the proposed cut and can be implemented with small modules. Prefer one public facade and direct imports. Do not keep a second forecast API inside C for compatibility.

| Step | File or responsibility today | Disposition and destination | Required acceptance test |
|---|---|---|---|
| 01 | `stratbox/forecasting/__init__.py` | Replace with F's intentional public exports. Keep import free of provider selection, GUI and database opening | Import F with isolated standard library, no C and no writable workspace |
| 02 | `stratbox/shared/errors/definitions/forecast.py` | Move the 33 domain diagnostics into `F/errors.py`. Use stable codes and structured local errors. Distinguish invalid inputs, store failure, conflict and unknown outcome | Trigger parse, conflict, unavailable store and uncertain reply. Inspect safe user-facing reasons |
| 03 | `stratbox/forecasting/calendar.py` | Move to `F/calendar.py`. Replace internal period generation for admitted coordinates or supply a narrow independent implementation | Calendar parity, invalid labels, extrema, leap days, period partitions and negative shifts |
| 04 | `stratbox/forecasting/models.py` | Move to `F/models.py`. Replace concrete accepted-use references with portable, validated basis values. Separate captured, authored, derived and displayed roles | Reopen one pinned basis and one document with none. Preserve a row unrelated to a linked series |
| 05 | `stratbox/forecasting/validation.py` | Keep findings and detailed coordinates in F. Add validation scope, rule and intended use | An unknown result cannot become a passed check or block an unrelated original-only review |
| 06 | `stratbox/forecasting/rules.py` | Keep the finite rule vocabulary, units, weights, economic calendar and tolerance policies in F | Stock close, flow sum, compounded change, weighted rate, ratio, level, incompatible units and zero denominator |
| 07 | `stratbox/forecasting/evaluate.py` | Retain dependency-aware calculation in F. Isolate evaluation caches by full basis and rule identity. Freeze disclosed results in P | Full versus incremental parity after edits. New rules cannot silently change a retained presentation |
| 08 | `stratbox/forecasting/editing.py` | Move locale parsing, rectangle and heading previews to F. Replace free-standing patches at the user boundary with an identified target and prepared change | Reject the 109/117 counterexample, stale draft and cross-scenario paste. Keep zero, skip and clear distinct |
| 09 | `stratbox/forecasting/presets.py` | Retain lending as one optional template. Remove its control of the only creation route | Open a workbook or create direct records without selecting lending first |
| 10 | `stratbox/forecasting/schemas.py` | Keep deterministic value encoding in F. Separate content ID, occurrence, packet manifest and supported data-format readers | Decode a retained sample after extraction. Reject a changed member or unsupported mandatory meaning |
| 11 | `stratbox/forecasting/repository.py` | Retain a small draft-store protocol. Define review commands and receipt queries separately | An implementation that can only save a draft cannot be used to approve |
| 12 | `stratbox/forecasting/local_repository.py` | Move as the private SQLite adapter under F. Retain conditional writes, history, readback and integrity checks | Reopen from a fresh process, race two expected versions and verify the saved winner |
| 13 | `stratbox/forecasting/facts.py` | Split portable selection and evidence from a statistics adapter. Keep accepted-dataset access, fingerprinting and type translation behind that adapter | Reject a later vintage, multiple matches or wrong scale. Read saved operands without resolving C |
| 14 | `stratbox/forecasting/export.py` | Keep selection and representation rules in F. Move workbook, dependency and output helpers behind optional render and write adapters | Verify the whole disclosed workbook, deterministic reads, literal text and immutable destination conflicts |
| 15 | `stratbox/sdk/forecasting.py` | Move workspace use cases to F's facade. Keep create, load, preview, apply, undo, evaluate, seal and export. Add explicit private and shared operations | Call the same API from the Windows application layer and a direct client |
| 16 | `stratbox/sdk/__init__.py` | Delete the eager import and the `ForecastWorkspace` export together. Remove the vacated module and old nested directory once consumers switch | Import C, create a client and discover real catalog entries with F physically absent |
| 17 | `stratbox/shared/errors/definitions/__init__.py` | Remove the forecast import and expansion with step 02 after consumers use F's diagnostics | Recheck catalog consistency, duplicate handling, host error display and C-only startup |

Treat steps 01–17 as a coordinated source cut. Develop and verify in disposable compositions, switch the dependent imports together and release one coherent selection. Avoid shipping an intermediate state where a missing catalog can turn a recoverable warning into a UI exception.

New F responsibilities need a small amount of genuinely new code. A document intake module should capture and preview workbook and direct records. A comparison module should align approved definitions and preserve ambiguities. A presentation module should prepare and read bounded packets. A review module should define requests, responses, positions and transitions. Use ports for actor, authorization, ordered storage, receipts and rendering. Keep network listeners, process supervision and application shells with the selected host. A service and clients may share validation rules while the service performs the final check.

### 12.2 Migrate the current Windows consumer

Paths below are relative to the Windows surface, with application modules relative to `src/stratbox_windows/`. The second launch should reuse the application operations. It need not copy the existing widgets into a different repository.

| Step | Windows file | Keep, replace or remove | Verification |
|---|---|---|---|
| 18 | `application/forecasting/workspace.py` | Keep a small adapter between the UI and forecast operations. Replace hardwired database construction and eager core forecast imports. Inject a forecast session and capabilities. Move reusable edit and unit checks into F | Cold application test with two roots. A reader never constructs the draft database |
| 19 | `runtime/bootstrap.py` | Remove module-level dependence on F. Compose the reader separately from the private editor and live review connection | C-only application startup, optional F missing, valid F with no workspace, broken F diagnostic |
| 20 | `__main__.py`, `runtime/context.py`, `runtime/paths.py` | Add a supported local profile and direct request entry. Resolve the effective root and its identity together after any override. Avoid creating input and output on a review-only launch | No selector, local reader, denied root, changed profile and explicit development controls |
| 21 | `adapters/appdock/runtime_contracts.py`, `adapters/appdock/entry.py` | Align strict context decoding, required field combinations, unique bindings, versions, environment and target profile. Verify before effects | Producer-generated positive payload and a one-field reversal for each gate |
| 22 | `presentation/qt_desktop/forecasting/panel.py` | Separate editable draft, submitted view and issued copy. Replace direct list, preview and export calls with bound actions. Present F diagnostics without a core-only lookup | Displayed revision, note, exported member and decision target agree |
| 23 | `presentation/qt_desktop/forecasting/table_model.py` | Keep grid rendering, selection and clipboard integration. Restore focus by semantic key, including scenario | Sort or reorder and confirm the question still points to the original value |
| 24 | `presentation/qt_desktop/forecasting/paste_dialog.py` | Keep preview. Show destination, scenario, scale, changed and skipped values, ambiguity and pending clear actions | Two scenarios with identical labels produce distinct confirmations |
| 25 | `presentation/qt_desktop/forecasting/note_editor.py` | Use F's note types and stable block IDs. Add read-only comparison and source-fragment links | A text-only replacement requires review of the new note |
| 26 | `presentation/qt_desktop/shell/top_bar.py`, `presentation/qt_desktop/shell/main_window.py` | Expose Inbox and Open request independently of editor availability. Keep new review panes thin | Open a request without a lending template, statistics space or author directory |
| 27 | `application/operations/handlers/diagnostics.py` | Report the active launch, role, compatibility, failed prerequisite and next useful action | Distinguish a missing optional decoder, invalid handoff, missing GUI and unknown decision |

Do not reuse a local task list as the authority for another person's assignment. It can project authorized tasks from H. A locally closed reminder cannot resolve a blocker or transfer a decision right. A mobile client could reuse the same operation results and event identities while implementing its own navigation and input.

### 12.3 Verification, packaging and documentation changes

| Step | File or group | Required change |
|---|---|---|
| 28 | `tests/forecasting/test_calendar_rules.py` | Move numerical cases with F. Add cross-implementation fixtures for the supported period subset |
| 29 | `tests/forecasting/test_patch_and_revisions.py` | Move edit, conflict and reopen cases with F. Split out the accepted-dataset bridge test. Verify independent field equality and actual availability |
| 30 | `tests/forecasting/test_export.py` | Keep selection rules independently testable. Run the existing rendering and receipt contract on the selected adapter. Add full packet and disclosure negatives |
| 31 | `scripts/qualification_wave_ii.py`, `scripts/architecture_graph.py`, `scripts/check_internal_imports.py` | Adjust the surviving owner set, relocate the special local-repository rule, remove retired nested assumptions and scan the F package independently. Explicitly forbid C → F |
| 32 | `tests/architecture_target/test_local_boundaries.py`, `test_wave_ii_boundaries.py`, `test_final_owners.py` in that directory | Change artificial owner trees alongside the checker. Test an illegal reverse dependency and a failing F-only import. Keep meaningful cross-boundary checks |
| 33 | `tests/unit/test_portable_source_layout.py`, `tests/unit/test_source_provider_binding.py`, `tests/unit/shared/test_error_catalog.py` | Preserve discovery, host collision and catalog controls. Add the actual removable package and a cold-session test |
| 34 | Core `pyproject.toml`, `MANIFEST.in`, `scripts/inspect_reference_wheel.py`, `scripts/installed_provider_matrix.py` | Keep the strict C selection. Verify no foreign package or F-only tests enter a C-only delivery. Qualify F independently and check the chosen application's combined payload |
| 35 | Windows `tests/unit/test_forecasting_workspace.py`, `tests/conftest.py`, `tests/contracts/test_appdock_entry.py`, `test_runtime_contracts.py`, `test_data_root.py` in the same contracts directory | Update imports, replace self-confirming launch fixtures with producer parity and preserve invalid context controls |
| 36 | Windows `scripts/check_appdock_contract.py`, `scripts/check_internal_imports.py`, `tests/smoke/test_repository_contract.py`, `tests/smoke/test_external_core_dependency.py` | Validate the actual entry, optional feature boundary and compatible application delivery. Keep separate tests for a source checkout and an admitted runtime |
| 37 | Core and Windows `README.md`, Windows `docs/development.md` and `docs/appdock-integration.md` | Replace the six-owner and installation assumptions where applicable. Explain supported source roots, independent reader, optional capabilities, clean restart and recovery |

This map describes future changes. The research itself makes no changes to any of these files. Existing checks for individual statistical publishers with forecast-related names remain with those publishers. They are a different responsibility from collaborative forecast authoring.

### 12.4 What physically moves on extraction day

Complete the dependency cut while the repositories are still together. A practical proof is to copy the F package and its resources to an empty checkout and run its independent tests with no other project directory visible. If the last step of extraction still involves changing a domain import, a review rule, a stored path or a caller's source code, the earlier cut is incomplete.

| Code | Owner at the later move | Move or create | Expected effect |
|---|---|---|---|
| MV1 | F runtime | Move the complete `stratbox/src/stratbox_forecast/` tree to `stratbox-forecast/src/stratbox_forecast/` unchanged. Include `__init__.py`, the facade, all subpackages, validators and any schema, template or localization resources that the reader or editor actually opens | Import name, operation meanings, resource lookup and data identities stay fixed. Remove the old runtime copy from the active selection |
| MV2 | F verification | Move independent tests under the new project's `tests/` together with synthetic workbook fixtures, expected records, baseline presentations, schema-reader fixtures and failure tests | Verify F without C. Keep a separate optional bridge test group and an application-owned cross-project test |
| MV3 | F project | Supply its own `pyproject.toml`, `README.md`, test configuration, explicit resource selection and applicable license material. Add a manifest only if the chosen build process needs it | Source import needs the regular package. An independently maintained project needs its own dependency and verification declaration |
| MV4 | C project | Retain `src/stratbox/`, C-only tests, public statistical contracts and rejection of foreign payload roots | No forecast shim, no forecast requirement and no change of the statistical data root |
| MV5 | Client and supplier only | Change selected source, revision, allowed content root, package declaration, environment binding, dependency set and release verification. Align Windows `pyproject.toml` and `appdock/manifest.json` | Select one F payload and verify actual origin. Product calls stay identical |
| MV6 | User and review data | Leave existing private stores, accepted presentations, history, grants, operation IDs and issue references with their custodians | A code move alone requires no database copy, document reissue or fresh approval |

For direct source use, optional project metadata and tests stay outside the runtime folder. `src/stratbox_forecast/` is the reusable unit. A later source archive may contain just that package under the agreed source root plus the minimal project metadata needed by its host. No private workspace, credentials, dependency binaries, additional installation scripts or neighboring providers belong in it.

For managed delivery, keep the same logical selection before and after the repository move. Today the supplier must be able to select F from the shared checkout without pulling it into C. Later it selects F from its own checkout. Prefer an admitted source import profile with isolated roots and separately provisioned, verified dependencies when the host supports that route. A shared `src/` that exposes C, F and X indiscriminately defeats the selection. Stage a narrow tree per binding or prove equivalent import isolation. A source import binding cannot be assumed to install declared extras.

If the host requires project-level metadata, have the delivery process select the F tree into an isolated project context with the appropriate metadata. Keep one authored F implementation. Do not copy it permanently into the Windows application or widen C's package finder. A user working with local source directories should not have to build a distribution. A managed supplier has a separate obligation to resolve the interpreter, requirements, package identities and entry target before launch.

### 12.5 Migrate private work separately from moving code

The current Windows location under the selected workspace is unsuitable as an implicit shared decision store. When changing to an independent forecast root, close or quiesce the local writer, take a consistent snapshot, inventory the draft heads, retained versions and seals, and choose one destination. Verify that every supported seal decodes and compare the recorded numbers and notes with the originals. Keep a recoverable original until that check succeeds. Open the former location read-only during reconciliation, or keep it offline.

An existing ID belongs to its original workspace lineage. Two private databases with identical document IDs must enter distinct lineages unless an explicit import establishes a common origin. A local seal can become material for a new review. It cannot be upgraded automatically to a historical approval. Where no reviewed file was retained, any new render is a reconstruction. Label the missing evidence and ask for a decision on the material now available.

The experiment proved continuity for specific compatible values. It does not impose indefinite backward support. If the product deliberately changes a schema, provide one explicit validated conversion for retained items or a read-only archive route. Preserve the old byte identities and record the relation to the new representation. Separate this decision from relocating source code.

## 13. What to implement and qualify first

### 13.1 Deliver a complete human exchange before expanding the editor

| Priority | Increment | Demonstration required before relying on it |
|---|---|---|
| P0.1 | One independent F import, a private repository and a read-only presentation reader | Run C alone, F alone, both together and the X combinations. Reopen after extraction without a statistical database. Make missing optional features precise |
| P0.2 | Open an ordinary workbook, paste or accept direct records. Keep an identified note and optionally confirm ranges | Capture an unmapped fragment. Reorder a mapped range. Show exactly 117 → 115, unchanged 120, text-only changes and a separate author's variant. Retain the actual permitted presentation |
| P0.3 | One short route through a shared writer | Jo sends to Pat for information, advice or approval. Pat asks, Jo answers, explicitly replaces, Pat decides. Each can reopen after the other exits. Show pending and historical effects accurately |
| P0.4 | One independently verified issue | The intended recipient opens the unchanged approved table and note without the author directory. Check membership and scope. Recover from the two interruption points. Demonstrate withdrawal and unresolved delivery |
| P0.5 | A supported local entry and a compatible managed Windows entry | Begin contract repair in parallel with P0.1. On each real route open the same Q, compare, reply, display the correct receipt and reopen I. Test an unavailable workspace separately |
| P1 | Better mapping, optional per-series actuals, richer checks and explicit comparison | A later fact cannot enter an earlier information set. A changed operand creates a reviewed difference. An unrelated series stays editable |
| P2 | Further workflow and analytical integration | Add parallel positions, delegated decisions, collections, richer delivery, common projections or a separate reader surface only where a specific workflow requires them |

The local author route and direct review link can be useful before managed delivery is qualified. Ship each with its actual scope. A portfolio of editor improvements cannot compensate for a reviewer who cannot tell whether an answer was recorded. Retain Excel as the principal modelling tool. Spend the first interface work on a reliable intake preview, clear comparison and short response route.

### 13.2 Acceptance matrix for the first supported pair of clients

| Code | Claim | Evidence from this study | Remaining test that can disprove readiness |
|---|---|---|---|
| AC1 | C is independently usable | Eight composition cells, detached catalog and owner tests, clean import | Run the complete supported C verification with all mandatory metadata, resources and actual delivery inputs |
| AC2 | F moves unchanged | Stable consumer import and matching seals across two layouts. Independent staged reader passed | Move the final package with its real resources and no C visible. Check every declared standalone action and negative capability |
| AC3 | A host chooses one provider | Direct and routed selection, session-change rejection and generation controls | Qualify the actual admitted provider in the intended environment, including replacement during an unresolved operation |
| AC4 | Both launch routes produce the same user outcome | Two application contexts and identical observed files. Separate compatibility failures | Real Windows, target interpreter, graphical interaction, actual managed activation, local profile and package-absent startup |
| AC5 | Review needs no author database | Standard-library clients and authority recovered two real XLSX packets after source removal | Independent recipients with real identities, restricted views, rejected members and direct request navigation |
| AC6 | One decision survives uncertain execution | Process exits before and after commit, receipt replay, seven refusals, 100 competing pairs | Real network interruption, access revocation, expired operations, storage failure, concurrent service requests and full restore |
| AC7 | A folder is an admissible transport | Six controlled orders with a single local acceptor. Divergent independent copies as a negative control | Demonstrate controlled intake, missing chunks, delayed receipts, actual directory semantics and exclusion of a retired writer |
| AC8 | The recipient sees the correct scope | Byte equality for selected examples and a counterexample in auxiliary sheets | Verify every permitted and prohibited field, hidden content, formula evidence and audience on the final packet |
| AC9 | Issued information remains usable later | Fresh readers reopened a frozen issue and decisions after repeated process restarts | Time-based retention, account change, replacement, withdrawal, old-reader behavior and a disaster recovery exercise |
| AC10 | Optional observations preserve meaning | Native late-vintage counterexample and independent reading of a pinned operand | Real qualified availability, transformations, partial coverage and a controlled analytical contribution with withdrawal |

### 13.3 A short validation session with users

Give one person an ordinary Excel workbook and a paragraph. Give the second person a clean profile with no statistical access. Ask the author to send the two paths and the note, then close the application. Ask the reviewer to locate the relevant 2028 value and leave a question. Bring the author back, change the assumption and replace the submission while the reviewer still has the old view. Interrupt the reply. Repeat with an original-only file and with a changed paragraph but identical numbers.

Before revealing the history, ask each person to name the figure they approved, the remaining task, the scope of comparison and the file they would circulate. Ask a third permitted reader to find the issued copy from a fresh device. Record incorrect target choices, unnecessary configuration steps, time to the first meaningful comparison, repeated submissions, unresolved operations and inability to locate the issued file. A wrong claim of approval or disclosure outside scope is a release blocker even if average task time is short. No user trial was conducted here.

### 13.4 Boundaries of the recommendation

The local results support the feasibility of an independently extractable package, the value of a frozen presentation and the use of one accepting authority. They also show that a mechanical package move, a passing source test and a syntactically valid connector declaration each leave important obligations open. The proposed screens, portable envelope, rights model and service contract still require product implementation. The investigation covered focused tests and disposable probes. Full product qualification remains open.

Native Windows execution, interactive Qt use, a deployed AppDock installation, production transport, external account verification, real provider integration, remote filesystem qualification and full disaster recovery are still untested. Process termination is a narrower fault than loss of a disk or a machine. A cold read on the same day tests dependency independence and persistence. Month-long retention remains unverified. The synthetic review process is not a production service or a measurement of production capacity.

**Decision to take forward.** Give the user a forecast that can be read independently, an answer that can be recovered independently and an issue that points to the exact material agreed upon. Put mathematical interpretation and review semantics in F, operational authority at one accepting writer, and host choice in the application. Moving a package should change how it is found. It should leave the answer to “What did we agree on?” intact.

## 14. External technical evidence

| Code | Specific claim and limit | Reference |
|---|---|---|
| S1 | Python consults its module cache before the finder search. Removing a cache entry does not remove all references to the original module. This supports the clean-process recommendation in section 5 | [Python 3.12 import reference, the module cache](https://docs.python.org/3.12/reference/import.html#the-module-cache) |
| S2 | Setuptools applies inclusion and exclusion patterns to fully qualified package names. A parent selection alone does not determine inclusion of every descendant. Section 4 tested the actual selected roots separately | [Setuptools, package discovery and custom discovery](https://setuptools.pypa.io/en/latest/userguide/package_discovery.html#custom-discovery) |
| S3 | A plain equality requirement without a wildcard uses the specified release matching rules. The two dates in section 6 represent different release segments | [Python packaging specification, version matching](https://packaging.python.org/en/latest/specifications/version-specifiers/#version-matching) |
| S4 | SQLite describes remote database file hazards and the alternative of keeping database access local to a process on the storage machine. This supports the directory boundary in section 9 and certifies no particular filesystem | [SQLite over a network, caveats and considerations](https://sqlite.org/useovernet.html) |
| S5 | An immediate transaction attempts to start a write immediately and can encounter an active writer. Application receipts and position uniqueness are additional design requirements | [SQLite transaction control, deferred, immediate and exclusive transactions](https://www.sqlite.org/lang_transaction.html#deferred_immediate_and_exclusive_transactions) |
| S6 | HTTP If-Match uses strong comparison for a state precondition. Section 10 uses this only as an example of conditional replacement. Replay receipts remain an application responsibility | [HTTP Semantics, section 13.1.1](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1) |
