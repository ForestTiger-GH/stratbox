# What belongs in each Stratbox data stage

**21 December 2026 · Functional research and proposed contracts · Source publications, AI transcription, statistical tables, integration, user products and delivery**

A user should be able to ask for the original workbook, its faithful machine-readable transcription, a statistical table, a set of integrated series or a finished workbook. Each answer makes a different promise. **Define the information that must survive each transformation, then require every route to prove the same promise for the same requested result.** A download can end any of these routes. The choice of ZIP or individual files should never change the statistics.

**From `external`, the first and only saved result may be an original, an AI transcription or a finished statistical table.** The requirements below reserve `readables` for AI transcriptions of original material, allow algorithmic and AI extraction of `records` from external inputs, originals and transcriptions, and keep statistical files free of execution details. The proposed architecture preserves direct office observations, technical DBF exports and the existing local model. Findings concern static inspection of Stratbox on 21 December 2026 and a small independent projection check. Proposed contracts, filenames and acceptance tests describe design work. They carry no claim of release, runtime qualification or approval of a database technology.

## Contents

1. **The decision for an analyst** — identify the deliverable and the information it must preserve.
2. **Where the current routes disagree** — trace mismatches through declarations, execution and outputs.
3. **Which transitions are valid** — use the complete matrix and distinguish a shortcut from missing evidence.
4. **External inputs and exact originals** — admit a publication, distinguish its dates and retain its bytes.
5. **AI transcriptions and technical conversion** — define fidelity, handoff, ambiguity and DBF replay.
6. **Statistical records** — specify filenames, column selection, precision, missing values and reversible evidence separation.
7. **Source-specific contracts** — apply the rules to the 26 collection families and four detailed table designs.
8. **Universe** — integrate records, reconcile observations and build reproducible selections.
9. **Wiki** — support custom results, analytical decisions and publication.
10. **Files, archives and series on demand** — select exact content and prove delivery independently.
11. **Commands, operations, scenarios and cascades** — assign each responsibility to a single definition.
12. **Planning and execution** — choose routes, reuse compatible work and explain partial outcomes.
13. **End-to-end decisions** — exercise demanding combinations of source, retention and delivery.
14. **Implementation and verification** — sequence changes, protect prior data and state measurable completion criteria.

## 1. The decision for an analyst

### 1.1 Ask what the recipient can rely on

```mermaid
flowchart TD
    E["external"] -->|Preserve| O["originals"]
    E -->|Transcribe with AI| T["readables"]
    E -->|Extract| R["records"]
    O -->|Transcribe with AI| T
    O -->|Extract| R
    T -->|Extract| R
    R -->|Integrate| U["universe"]
    R -->|Prepare result| W["wiki"]
    U -->|Prepare result| W
```

The diagram shows the main routes for new statistical content. Extraction can use a reviewed algorithm or AI. Delivery is available independently from every retained position, including a selection of series from U.

The most useful test for a stage is to finish a run there and give its result to a different person. What can that person safely do without knowing how the run was executed?

| ID | Position | Minimum input | Required output | Acceptance question |
|---|---|---|---|---|
| E | `external` | Publisher request, local handoff, supplied bytes or another authorized source | Identified candidate, selection or observed response with its acquisition context | Which occurrence can we inspect, and what is still unknown? |
| O | `originals` | Exact source body or exact identifiable publisher member | The unchanged bytes, source identity and acquisition evidence | Can we recover the material as received, even if its layout is unknown? |
| T | `readables` | Exact original material from E in the current run or from retained O, and the scope to transcribe | An AI-produced, machine-readable rendition of the publication, with its structure, qualifications and explicit uncertainty | Can we locate each assertion in the original and account for everything in scope? |
| R | `records` | Original material from E or O, or an admitted T, plus a source table definition. | A dated, named statistical table at one declared grain, with the evidence needed to verify it held separately | Do the fields identify the published measure, subject, period, scope and units? |
| U | `universe` | Accepted R members and applicable model, mapping and reference editions | One reproducible common view with contributors, admitted facts, gaps, restrictions and conflicts | Under what conditions can these observations be combined or compared? |
| W | `wiki` | A user objective and qualified inputs, normally R or U | A purpose-specific result such as a custom table, workbook, narrative, dashboard dataset or managed edition | Does the result answer the specified question for the stated scope? |
| OUT | Delivery | Frozen selection of existing members or a projection of a pinned U snapshot | Exact files, a temporary package or a query result, plus separate transfer evidence | Did the requested content reach the requested destination at the promised level? |

T denotes the transcription position. OUT is an effect at the external boundary. The five stored positions are O, T, R, U and W. A user can stop after any of them. A stage can also hold many files, and a request can select any named subset. The system should neither require an AI call to read a well-understood JSON file nor require a common database to create a one-source report.

### 1.2 What each transformation is allowed to lose

| ID | Change | Information that must survive | Information that can be left behind |
|---|---|---|---|
| L1 | E → O | Byte sequence, original name when supplied, delivery identity and actual source limits | Transport framing, temporary location and retry machinery |
| L2 | E or O → T | Assertions, ordering, table geometry and meaning, footnotes, units, references, uncertainty | Pagination cosmetics, font metrics and decorative layout when they carry no meaning |
| L3 | E, O or T → R | Selected observations, native dimensions, qualifications, periods, units, precision and scope | Narrative and unrelated tables, repeated headings, layout details and execution metadata |
| L4 | R → U | Economic meaning, original contributions, comparability conditions and revision choices | Source-specific arrangement and redundant labels in the common analytical view |
| L5 | R or U → W | Inputs, chosen method, coverage, relevant exceptions and the exact result requested | Unrequested detail, with rounding, filtering and aggregation controlled by the product |
| L6 | Stored file → OUT | Exact member bytes and their selection identity | Storage layout, membership of unrelated files and internal control state |
| L7 | U → OUT | Selected coordinates, values and statuses at the pinned snapshot, interpreted under the query | Unselected facts, storage engine, internal tables and unrelated evidence |

For example, suppressing a footnote in T loses part of the publication. Applying its scope restriction in R and retaining its locator separately preserves the statistical information. Omitting that restriction from U can make an otherwise perfect numerical join wrong. W can abbreviate the footnote if the resulting display still communicates the restriction.

### 1.3 Separate the decisions a request actually makes

A request for “municipal tables for 2022–2024 as a ZIP” implies at least four sets. Define the **production set** as everything a method must check together. Define the **retained set** as everything that must remain available after execution. The **primary set** answers the analyst's question. The **delivery set** contains the specific members authorized for handoff. These sets can overlap. Their cardinalities frequently differ.

For one population issue a method may need the workbook, the regional and municipal tables, validation evidence and a joint receipt. Both tables must pass. One municipal CSV can be the sole primary member and the sole file delivered. A demand for the original workbook adds a retention or delivery obligation. It leaves the numerical task unchanged. An acknowledgement failure leaves the approved tables available for another delivery attempt.

**Recommendation.** Keep one operation catalog. Give each alternative a precise rule for the information it accepts and establishes on each port. Use the same rule for discovery, planning, verification, storage, reopening and selection. Expose concise choices to users. Keep storage details and proof records inside the system.

## 2. Where the current routes disagree

### 2.1 The infrastructure already covers much of the problem

The implementation has a six-position matrix, a transition index that intersects conditions on one alternative, an execution plan, grouped output acceptance, a bounded search procedure, immutable member identities, a model with snapshots and a transfer selection that can be reopened. These mechanisms should survive the change. The material issue is that several layers independently assign meaning to the same value.

Implementation locators below refer to `src/stratbox/` unless they start with `tests/`. Line ranges identify the relevant behavior on the inspection date. Counts cover the standard declarations in `actions/{commands,operations,scenarios,cascades}/_manifest.py`. They exclude optional overlays, expanded domain bindings and generated execution steps.

| ID | Static finding | Consequence for the design |
|---|---|---|
| F1 | 98 command declarations use 16 functional stage labels. The shared processing vocabulary contains 17 data-stage labels. There are 52 standard operations in 12 functional categories, 7 scenarios and 2 cascades. | 159 declarations describe several dimensions of work. Replacing the functional vocabulary with directory names would discard useful distinctions. |
| F2 | `shared/data/space/positions.py:23–43` and `tests/actions_target/test_operation_transitions.py:24–49` cover 14 direct, 6 composed, 1 discovery, 5 delivery and 10 forbidden pairs. | Keep the topology. Change the admission conditions wherever the meaning of T changes. |
| F3 | `actions/model/transitions.py:105–154,198–257` represents input evidence, output checks, guards, joint outputs and obligations. The matrix check compares positioned pairs. `actions/catalog/transitions.py:44–71,97–137` exposes these distinctions to discovery. | Make information requirements explicit in these contracts. A positionless intermediate needs a traceable basis to prevent an unchecked change of authority. |
| F4 | `actions/operations/_transitions.py:101–201,223–263` assigns roles using operation names, port names and a list of witness names. Its standard generator leaves the dedicated evidence, check and guard fields at their defaults. | Retain checks already performed by commands, domain methods and execution. Make their relevance to each alternative inspectable and testable before selection. |
| F5 | `actions/preparation/transitions.py:12–113` checks selection and binding. `core/execution/acceptance/scopes.py:74–110,170–226` checks results and fulfillment. | Extend the existing checks through publication and reopening. The work belongs in one execution path. |

### 2.2 The same table port can have three origins

Follow the office route. `domains/cbr/routes.py:97–101` declares a live capture directly into R. `sdk/space/execution/series.py:81–116,132–143` can retain the HTML separately, writes the wide R table and reads that table for interpretation. `sdk/space/acquisition/tables.py:28–65` checks the receipt and constructs a `TableEvidenceSet`. Its next port is called `tables`.

The planner chooses the same `tables` case for this capture and for a technical DBF input (`sdk/space/planning/routes.py:49–58`). The transition helper assigns `physical`, `tables`, `csv` and `companion` to T (`actions/operations/_transitions.py:130–138`). Thus the catalog can describe a T entrance while execution is reopening R. A decoded workbook from O can reach the same port. A future transcribed table could reach it as well.

**Correction.** A table is a value shape. Preserve its origin as a separate verified binding. For the office case distinguish capture of R from interpretation of that retained R. For a decoded workbook preserve O as the source basis. Permit T only with evidence for an admitted transcription. This is a classification problem even when all numerical outputs are correct.

### 2.3 A new AI writer alone would produce a misleading result

| ID | Existing behavior | Change needed together |
|---|---|---|
| T1 | `actions/commands/_contracts.py:31–35` uses `READABLE` for material that a provider can read, including staged and immutable references. | Give this technical type a neutral name such as `ReadableMaterial` and keep it independent of the T position. |
| T2 | The neutral `publication_transcribe` in `core/commands/publications.py` returns the input physical object. `actions/commands/publication/transcribe.py` declares a readable intermediate. | Require a qualified AI result for the T promise. Report the missing capability when only the neutral fallback exists. |
| T3 | `domains/cbr/routes.py:7–21` assigns `dbf-to-csv` to T. `sdk/space/planning/goals.py:17–26,211–235` restricts the source goal for T to that purpose. | Model publication transcription and DBF conversion as two capabilities with distinct prerequisites. |
| T4 | `sdk/space/execution/series.py:31–37,108–116` dispatches T into DBF conversion. `sdk/space/acquisition/dbf.py:28–81` enforces a substantive CSV and preservation pair. | Keep these physical checks under a technical conversion contract. Provide a separate T writer and reader. |
| T5 | `sdk/space/results/uses.py:35–62` recognizes the preservation suffix and labels other T members `csv_reference`. | Bind logical output names at acceptance. A Markdown publication should come back as a transcription after restart. |
| T6 | `sdk/analytical/catalog.py:123–149` assigns `dbf_csv` to T. `tests/integration/space/test_goal_planning.py` expects cold conversion, retained pairs and warm reuse. | Move task intent, reuse and replay tests in the same change. A technical export must remain independently callable. |

### 2.4 Storage, statistical acceptance and delivery completeness diverge

| ID | Trace | What can go wrong |
|---|---|---|
| F-R1 | `sdk/space/execution/publication.py:14–103` supports general capture. `tests/integration/space/test_record_filenames.py:16–95` exercises storage using arbitrary bytes, including a coverage member. | A role and a successful write establish placement. A separate table admission decision is essential before showing an item as verified statistics. |
| F-R2 | `sdk/space/acquisition/writer.py:45–93,96–130,153–179` takes the sorted union of row keys. Corporate credit rows include raw tokens, annotations, nested dimensions and evidence references. | An internal change can add a public column. Public order depends on internal names. A typed writer still needs an explicit public projection. |
| F-R3 | `domains/rosstat/common/population/records.py:21–31,89–177` specifies 37 regional and 34 municipal fields. Its inverse checks paths, hashes, row keys, hierarchy and exact cells. | Removing those columns only on write would invalidate the reader and downstream proofs. Change the pair together. |
| F-U1 | `sdk/space/acquisition/records.py:17–27,97–121` has a generic CSV path for an external schema in model use. `sdk/space/universe.py:148–177` defaults an absent coverage field to complete in the preliminary incomplete-input test. | A parseable external row or missing coverage is insufficient for a strict fact claim. Receipt, mapping and subsequent model checks still apply today. |
| F-W1 | `sdk/space/planning/routes.py:55–58,116–135` uses extraction alternatives during refresh. `sdk/space/execution/series.py:204–217` separately aligns, prepares, renders and publishes the product. | The selected extraction identity cannot explain the entire W result. Record the actual bound chain through its final member. |
| F-D1 | `core/storage/universe/queries.py:182–206` can export a CSV header with zero rows. `sdk/space/results/selection.py:412–418` assigns a successfully generated query member the status `complete`. | File preparation can be complete while none of the requested series is present. Both outcomes should be visible. |

A durable correction has to connect the declaration, actual value, writer, reader and result. Changing folder names alone would leave these discrepancies in place.

## 3. Which transitions are valid

### 3.1 Proposed matrix for the six positions

A row is the available input and a column is the goal. **D** means one direct responsibility under a suitable method. **C** means a composition with explicit intermediate acceptance. **S** means discovery or inspection. **F** means external fulfillment. **X** means that the input alone cannot confer the destination claim. A direct responsibility may use many commands and can require several inputs. A cell grants no automatic support for a publisher or period.

| From / to | E | O | T | R | U | W |
|---|---|---|---|---|---|---|
| E · external | S | D | D¹ | D¹ | C | C |
| O · originals | F | D | D | D | C | C |
| T · readables | F | X | D² | D | C | C |
| R · records | F | X | X | D³ | D | D |
| U · universe | F | X | X | X | D | D |
| W · wiki | F | X | X | X | X | D⁴ |

The target keeps **14 D, 6 C, 1 S, 5 F and 10 X**. All three source positions are valid first persistent results. **Original material is a possible input to processing even when there will never be a file in `originals/`.** The contract verifies the material while it is available. The retained set determines which files the user can retrieve later.

1. **E → T and E → R.** A producer can read an external file, response or stream, use bounded temporary working storage and commit only T or only R. T requires AI transcription of the actual original. R requires the source table method, which can be algorithmic or AI-based. No synthetic O member is created. If a particular implementation still requires a retained parent, present that as a limitation of that route and offer a qualifying alternative or a precise conflict.
2. **T → T.** Permit verification, reopening and unchanged selection within the same AI rendition. Any change to publication content requires the original material again, from E or O. A prior transcription can supply hints for a correction. Reacquired material must match the intended source revision. A converter cannot establish a second transcription by translating the first into another syntax.
3. **R → R.** Permit checked reading, source-preserving assembly, partitioning and declared revision selection. Preserve every relevant observation and distinguish the scope of any subset. Recalculation, inference and cross-source reconciliation need their own result type.
4. **W → W.** Permit an explicitly derived presentation, a new rendition or a managed edition under a valid basis. Trace back to source inputs when a changed question needs more precision or detail than the old output retained.

**O → O** can select exact members of an original archive. **U → U** can return a slice, establish a derived snapshot or rebuild a model with pinned inputs. A read does not create an edition. A new derivation does. **U → R** remains closed even for an impeccable CSV. A file taken from a common model is a query export, possibly a W product when explicitly retained for a purpose. It lacks the source-local claim of an R file.

### 3.2 Composition, imports and exceptions

| ID | User request | Defensible route |
|---|---|---|
| C1 | Transcribe a new report from a URL | E → T directly. Use the source body once, retain only the AI rendition and its receipt. Add O only on request or under an explicitly chosen retention policy. |
| C2 | Produce integrated data from a PDF | E → R → U or O → R → U with a reviewed extraction. E → T → R → U is equally valid when a transcription is useful. |
| C3 | Build a report from a source workbook | Establish R, then produce W. The R value may be transient if the goal and method permit it. Retain its exact basis for any promised replay. |
| C4 | Import an existing AI transcription | Bind to an observed original and verify the submitted work while the original is available, or verify a trusted prior admission receipt for that exact result. Unverified material remains a candidate. |
| C5 | Import a third-party statistical CSV | Treat the file as supplied evidence. Identify its scope and schema. Grant R only after the applicable checks, even when its bytes can be shared with O. |
| C6 | Receive a previously exported W workbook back | Reopen its verified edition if identity and evidence survive. A genuine new external publication has a new source identity and its own intake. Copying an old report through E cannot restore publisher authority. |
| C7 | Produce a qualitative document summary | W may declare an explicit documentary basis in O or T for a non-statistical request. Treat it as a separate user task with cited passages. The matrix describes statistical routes. Any published numbers used as data still require R. |

The exceptional documentary task in C7 can be implemented with a scoped extraction of passages, kept as a working value with no statistical position. It must have an explicit capability declaration outside the statistical pair matrix. If a single matrix is preferred, leave that task unsupported until a documentary contract is available. The general W writer should never infer a statistical basis from the input extension.

### 3.3 Commands may operate entirely inside a transition

Decoding an OOXML worksheet, restoring DBF field order, parsing a decimal and checking a subtotal are necessary work. None requires another public stage. An accepted working value may carry a parent reference, a readable material handle and a table geometry without occupying T or R. A technical reference may live longer than a run when users request reuse. Its lifetime and its meaning are independent.

Keep `_registry/` for authored definitions, source placement, dictionaries and correspondence rules. Keep operational state, exact receipts, validation evidence, resumable work and retained technical objects in managed control storage such as `.stratbox/`. Treat temporary staging, incoming files, logs, notifications and outgoing packages according to their own lifetimes. Avoid adding another public data directory for each step.

### 3.4 Three equal starting choices and their consequences

Use one publication to test the distinction. An analyst supplies the same external PDF four times in independent empty spaces. The request names exactly which files to keep. Intermediate directories can remain absent. The examples describe target behavior with the required methods available.

| ID | Requested result | Work while the input is available | Persistent data after success | Promise after the input disappears |
|---|---|---|---|---|
| I1 | Original only | Verify the incoming asset and retain its exact bytes | O | Download the exact PDF, transcribe it later or extract tables |
| I2 | Machine-readable publication only | Verify the external body, transcribe by AI, check the selected scope against the body and release temporary material | T | Download T or extract qualified tables from it. Original bytes and new source-level verification require reacquisition. |
| I3 | One table only | Parse the external body algorithmically or by AI and validate the source table | R | Download R, integrate or build W within the accepted scope. Other tables require new input. |
| I4 | Transcription and one table, no original | Verify the input once. Build T and use T → R, or extract independently from the same external material if permitted | T and R | Reuse both. Record which route actually produced R. A common origin alone does not make T its parent. |

The same three first destinations apply to URLs, uploaded files and supplied buffers. Source-specific method support varies. A live HTML form can go directly to R. A newly supplied file can go directly to T. A publisher CSV already matching the R profile can pass through with unchanged bytes after validation. If both O and R are requested, the store may deduplicate the content while preserving two independently qualified uses.

**A parent can be a receipt for consumed input.** Retain the source identifier, occurrence, issue or capture interval, content digest and size where a finite body exists, method, checked scope, validation outcome, and whether the body remains addressable. For a live paginated form identify the request parameters, page or cursor sequence, response identities and completeness boundary. If the source cannot guarantee one consistent snapshot, describe the observation interval and resulting limitation. Never invent a path to O. A receipt can establish how T or R was made without storing a recoverable copy of the input.

Separate the promises `retain only these data positions`, `do not retain source bytes`, `no temporary disk writes` and `no external processing`. A direct route can normally spool an archive for bounded random access and remove it after acceptance, failure or cancellation. A no-disk request requires a suitable method. A no-original policy also excludes hidden permanent copies in caches, provider logs and retry queues. Keep minimal approved evidence and release temporary handles. If the user already supplied a local source file, leaving it untouched is distinct from making a managed copy. Reopening an old selection never silently acquires today's edition.

A long-running AI handoff can pin an external object by an immutable reference while processing, or verify a return against a fresh copy with the same digest. If the evidence needed for acceptance expires before verification, preserve the candidate state and identify the missing check. This constraint does not impose permanent O retention on every transcription.

## 4. External inputs and exact originals

### 4.1 E is a boundary with an admission procedure

A locator, a publication listing, an attachment, a local drop and a live response have different evidential value. A file physically below `originals/` can still be waiting for admission. A file supplied in memory can already be sufficiently identified for a permitted operation. `shared/data/space/layout.py:56–81` and `sdk/space/access.py:66–83` provide a useful existing intake path.

| ID | Required input or decision | Output and rejection rule |
|---|---|---|
| E1 | Source or feed, collection, optional asset, requested period, publication channel and historical cutoff | A finite selection or an explicit unresolved set. An empty listing alone cannot prove that the publisher had no such release. |
| E2 | Acquisition policy, supplied paths or material, allowed providers and available retained inputs | Identify what can be done offline before opening the network. A known missing local input and prohibited remote access receive different reasons. |
| E3 | Candidate recognition, carrier type, source-specific evidence, timing and selection rules | Bind one occurrence or report competing candidates. A filename can help recognition. Conflicting content takes precedence over a guess. |
| E4 | Complete response or file plus acquisition evidence | Verify body and scope before promotion. Reject a partial download or an error page presented as the expected workbook. A genuine new workbook layout can still be an O. |
| E5 | A limited or live-only source | Require evidence of the requested historical occurrence. Record a current observation under its own time. Never backdate a live response to close a historical gap. |

Keep transport outcome, availability of evidence and publication status separate. In a shared scenario, one retrieval of a catalog can support many table requests. Record which entries each request inspected and which were selected. Share a session only within the same compatible source, credentials context, policies and freshness requirements.

### 4.2 O is a byte-preservation contract

1. **Identify.** Record the publisher or supplying party, publication, asset, issue when known, original supplied name, media type, byte count, content digest and acquisition occurrence. An anonymous upload can be preserved with honest limits on attribution.
2. **Preserve.** Store the accepted body exactly. Leave encoding, line endings, workbook calculations, file metadata inside the carrier, PDF structure and archive bytes untouched. A change to any of these creates another technical or user artifact.
3. **Name.** Prefer the original filename. Permit a date prefix or a declared series naming rule for sorting, collision avoidance or portability. Keep the incoming name independently. Date precision must be supported by evidence. Existing `OriginalNaming.carrier` in `sdk/space/layout/naming.py:62–91` provides original and calendar-based choices.
4. **Handle containers.** Keep a publisher ZIP or RAR opaque when the archive itself was requested. Check member paths, duplicates, size budgets and the verified member body when extracting. A selected member can be an O with the parent archive identity and member path. Selecting a member supplies no proof that every sibling body was decoded.
5. **Commit.** Make the exact body and receipt available together. Detect a changed file between preview and admission. Keep prior accepted material addressable after a new revision. If the identical body arrives twice, share storage while preserving separate occurrences that affect a knowledge cutoff.
6. **Reopen.** A verified exact file can be issued again without domain interpretation, AI or another visit to the publisher. For direct E → T or E → R with no O goal the O retention procedure is skipped. A source receipt without retained bytes can prove an observation. It cannot satisfy a later request to download those bytes.

### 4.3 One publication may carry six clocks

| ID | Time | Example and use |
|---|---|---|
| D1 | Observation instant | The live page was captured at `2022-07-01T01:02:03.456789+03:00`. Its UTC representation falls on 30 June. |
| D2 | Statistical instant or interval | A stock on 1 January and the mean of the preceding calendar year can share the same workbook. |
| D3 | Issue | The edition identifier can be an annual bulletin, a monthly issue or an undated rolling asset. |
| D4 | Publisher release time | When the publisher made this revision available, if established. |
| D5 | Receipt or first knowledge | When the local system could first use this exact occurrence. A later receipt cannot enter an earlier knowledge snapshot. |
| D6 | Processing and delivery times | When a transcription, table, model, report or transfer was completed. These times belong in operational evidence. |

A table profile declares the date that identifies the file. A statistical query declares the time it filters. A revision policy determines what the analyst was allowed to know. Store an unknown date as unknown. Resolve the filename with an explicit date basis or withhold publication under the dated profile.

## 5. AI transcriptions and technical conversion

### 5.1 The positive definition of T

A readable is an **AI-produced rendition of an identified original publication in a form a machine can traverse without reconstructing the visual page from scratch**. The original can be external or retained. The content belongs to the publisher. The AI changes its representation. The default unit is one original publication or one explicitly identified member. A multi-file publication can have a named parent set and ordered component map.

The first useful implementation can accept work performed by an external AI tool. The library owns input selection, verification, acceptance, retention and reuse. A later automated provider can use the same contract. No AI provider is needed for routine algorithmic R extraction or for reopening accepted T.

| ID | Input to the transcription task | Required output or check |
|---|---|---|
| A1 | Source occurrence, content identity, ordered members, scope and an O key only when retained | A fixed input identity that survives reopening. Reject an output for an earlier revision even when both filenames match. |
| A2 | Source format and structural inventory | Account for pages, sheets, sections, notes, tables, annexes and figures. Identify absent, blank, excluded and unresolved regions separately. |
| A3 | Rendition rules for the document family | Stable reading order, hierarchy, repeated headers, units, row and column spans, table boundaries, captions, footnotes and their targets. |
| A4 | Exact visible tokens and structural context | Preserve signs, separators, significant zeros, codes, suppression marks, annotations and distinctions between visible values and formulas where relevant. |
| A5 | Unreadable or ambiguous content | Mark the affected region explicitly, for example `UNKNOWN` plus a locator. Preserve candidate readings in evidence. Never silently fill from adjacent rows or repair a published total. |
| A6 | AI production and review record | Record producer kind, method or model identity when available, task specification, source map, result digest, checks, review state and unresolved scope separately from the publication text. |
| A7 | Claimed coverage and permitted uses | Distinguish a complete rendition, an explicitly scoped excerpt, and an unresolved draft. A table may be usable even when an unrelated page is unresolved, subject to all dependencies of that table. |

A practical default is UTF-8 Markdown with structural markers and explicit table markup where necessary. Complex merged headers may need structured table blocks or HTML within Markdown. A chart should retain its title, axes, units, legend, annotations and exact labeled values. Where graphical marks carry additional information, retain the figure or a resolvable source region with an explicit limitation. A visually estimated point cannot silently become an exact observation. The format is a profile choice. Fidelity and AI origin define the stage.

### 5.2 How to accept AI work without trusting a filename

1. **Prepare the task.** Bind the source occurrence and make the original available for the required processing window, record what is in scope, supply a template and a machine-checkable description of the expected structure. Distinguish full transcription from extraction of a named table.
2. **Receive a candidate.** Bind the output to the task and exact input content. An externally produced result may have a declared producer and limited provider detail. Preserve that distinction. A Markdown file by itself cannot establish AI origin or fidelity.
3. **Check coverage.** Compare expected and accounted pages, sheets, tables and annexes. Deduplicate overlapping chunks. Verify that split tables retain their headers, units, continuation rows and notes. A missing page cannot be marked clean by majority agreement.
4. **Check content.** Compare numeric tokens, signs, codes, headings and cross-references against independently available source evidence. Test totals as diagnostics. Where reliable comparison is unavailable, record the remaining uncertainty and request targeted review of material discrepancies.
5. **Accept for a use.** Bind each downstream table to its required regions, including headers and remote footnotes. Block an affected fact if uncertainty changes its identity, unit, value or perimeter. Preserve unrelated verified work. Promote a full T only when its required scope is accounted for.
6. **Revise.** When a reader identifies a mistake, reopen O or reacquire matching material from E and produce a corrected AI rendition. If neither is possible, qualify the affected portion as unresolved. Keep the previous rendition and dependent results pinned. A human can flag, verify and approve corrections. A manually rewritten file alone cannot become T under the AI-only requirement.

For example, consider a statement headed “amounts in millions” with row code `0007`, printed value `(1.20)` and a footnote excluding one portfolio. T retains the code, parentheses, scale and exclusion. R uses a negative decimal only if the publication defines parentheses that way. It keeps the exclusion as a perimeter and the scale as part of the measure. U may apply an exact unit conversion while preserving the original observation. A missing footnote blocks a claim about the full portfolio, even if every digit is legible.

### 5.3 Technical work must remain usable independently

| ID | Material | Classification and permitted use |
|---|---|---|
| P1 | Native publisher CSV, JSON, HTML, PDF or XLSX | O when exact and admitted. Some can directly support R. Machine readability of the original establishes no T. |
| P2 | OCR text, PDF text extraction, workbook cells, DOC conversion, decoded DBF or a temporary CSV | Technical inputs to AI or domain methods, with parent, method and loss evidence. |
| P3 | DBF CSV plus preservation JSON | One verified technical conversion. Cache or retain for replay when requested, and offer it for download. It establishes neither a publication transcription nor economic interpretation. |
| P4 | AI transcription of an original table with notes | T when accepted under A1–A7. The source can be tabular. AI participation alone is insufficient if the output has already selected and normalized observations. |
| P5 | Statistical CSV produced directly by AI from E or O | R after the same table checks as algorithmic extraction. A separate T is optional. |
| P6 | Analyst-friendly annotated CSV, normalized workbook or conversion bundle retained as a user product | W under an explicit product request with its actual basis. An ordinary conversion or a temporary download needs no W edition. |

For P3, preserve the current checks on source and member identity, schema, encoding, row order, deleted records, fields, counts and file digests. Couple CSV and evidence for **replay**. Permit the CSV alone for an explicit **exact file** request with a clear statement about replay. A rejected or missing companion prevents trusted reconstruction. If raw O still exists, repeat the conversion under the requested policy. If only a historical pair survives, retain its original qualified scope and provenance. Never manufacture a missing archive.

**Storage recommendation.** Keep reproducible technical work in a bounded cache by default. An explicit retention promise upgrades the object to a cataloged durable technical result with its own lifetime, integrity checks and selection handle. Cache eviction may only affect dispensable copies. An explicitly requested stable, browsable conversion collection can be a W product with a technical purpose. This distinction preserves the existing DBF task without introducing a public processing stage or forcing a second copy into W.

## 6. Statistical records that can travel alone

### 6.1 A source table has a public schema and a private proof

Define one logical table by its source, population, measure family, grain and compatible time model. A table can be wide, with distinctly named measures for each row, or long, with an explicit measure column. Choose the most useful source-faithful shape. An observation in the internal model can contain substantially more information than the corresponding CSV field.

| ID | Table definition | Required decision before the writer runs |
|---|---|---|
| R01 | Identity | Stable table code, title, source and publication channels, allowed inputs, observation scope and owner of the source method |
| R02 | Grain | Meaning of one row, row key, observation key for wide tables, dependencies, uniqueness, permitted duplicates and total rows |
| R03 | Time | File date basis and precision, row period semantics, frequency, stocks, intervals, annual means and revision selection |
| R04 | Statistical fields | Ordered allowlist, data type, source binding, units, scale, currency, perimeter, label and permitted markers for every field |
| R05 | Representation | Codec, delimiter, decimal policy, quoting, character encoding, column order, deterministic ordering, partition rule and handling of empty results |
| R06 | Acceptance | Required rows, columns, source areas, totals, tolerances, coverage, permitted warnings, transactional group and downstream restrictions |
| R07 | Inverse reading | How to reconstruct the validated source observations, bind evidence, verify the release and stream the final row |
| R08 | Uses | Which combinations permit display, exact download, within-source calculation, cross-source comparison or integration |

**Baseline CSV recommendation.** Use UTF-8, a fixed delimiter and quoting convention, one header, deterministic row order and line endings, exact decimal text without thousands separators, ISO calendar fields and text identifiers preserving leading zeros. Establish a single documented default for the project, for example comma, double-quote escaping and LF. A locale-specific spreadsheet export is a delivery or W profile. Avoid altering the source table to work around automatic spreadsheet type inference.

A record file contains one named logical table for one declared issue, scope or period range. Splitting into multiple files is justified by distinct tables, different grains or a bounded partition contract. Sheet numbers, pages, variable parser buffers and thread counts do not determine table boundaries. Section headings with no observations can become explicit statistical dimensions of following rows. Retain the original layout map in evidence.

### 6.2 Decide whether a column belongs by removing it

For each candidate field, remove it in a trial projection. Check whether two distinct observations become equal, whether a value changes meaning, whether a legitimate missingness state disappears, or whether the recipient can no longer identify the published object. If so, preserve that information in a field, unambiguous heading or self-contained table definition. If the field explains how execution found the value, put it in evidence. Review genuine ambiguity with the domain author.

| ID | Field family | Public decision | Reason |
|---|---|---|---|
| K1 | Entity code, bank registration, territorial level, published name, sector, currency, portfolio | Keep subject to the actual grain | Distinguishes statistical objects and their populations. A bank code is a string even when all characters are digits. |
| K2 | Reporting date, period boundaries, unit, multiplier, basis, stock or flow | Keep where variable or essential to interpret the table. Encode constants in a clear measure heading or profile. | A file date cannot identify every observation in a multi-period workbook. |
| K3 | Reported value, missingness, suppression, provisional status, estimate basis | Preserve the distinctions in the least redundant form that survives export | These can change the meaning of the published statistic. A user must distinguish zero from an undisclosed amount. |
| K4 | Published total, subtotal, component, scope exclusion or category | Keep explicit roles or separate table sections as typed rows | A national total and a constituent region are different levels. Summing both doubles the count. |
| K5 | Coordinates, paths, sheets used as locators, source hashes, parser row IDs, ingestion timestamps and run IDs | Evidence only | They explain how the value was found. A sheet title defining a measure must first be translated into the actual statistical dimension. |
| K6 | Model identity, prompt, confidence, extraction warnings, check results, internal quality flags, raw evidence bundles | Evidence only | A problem that affects interpretation must be reflected in the permitted use or a statistical status. Internal diagnostic JSON never belongs in the statistical file. |
| K7 | Calculated ratios, reconciled values, analyst corrections, forecasts and presentation ranks | Derived working values, U derivations or W | R contains what the source reports. Keep a publisher's own published ratio when that ratio is the subject of the table. |

A code list used solely by the system can remain in the catalog. A source code needed to identify the observation belongs in the file. A missing annual mean for a release that never publishes one differs from a withheld mean in a release that does. A field named `status` is not automatically technical. Preserve a minimal statistical qualifier where a reader otherwise sees ambiguous blank cells.

### 6.3 Dates and table names are mandatory even in a one-table folder

Use the proposed leaf grammar `<date>_<table>[_<variant>][_<part>].csv`. The date comes first for sorting. The table code must identify the statistic in a mixed download directory. Prefer established short series names. Distinguish variants only where needed for the economic perimeter, channel, frequency or selection. Keep the existing source hierarchy for browsing. Year directories can remain a layout choice. Changing the number of tables in a collection must leave prior names meaningful.

| ID | Current example or situation | Proposed public name | Rule |
|---|---|---|---|
| N1 | Escrow `2022-07-01.csv` | `2022-07-01_ESCROW.csv` | Keep the table identifiable outside its folder. |
| N2 | SME `2022-07-01.csv` | `2022-07-01_FNS-SME.csv` | The source registry date identifies this snapshot. |
| N3 | `form-0409101-2022-07-01.csv` | `2022-07-01_FORM-0409101.csv` | Use the reporting issue and distinguish interpreted tables from a raw member export. |
| N4 | `main-workbook-2022-07.csv` | `2022-07_KEP2-INDICATORS.csv` | Preserve monthly precision. Name the economic table explicitly. |
| N5 | Population bulletin with two results | `2024-01-01_POPULATION.csv` and `2024-01-01_POPULATION-MUN.csv` | Here January 1 is supported by the method. Put earlier annual means under explicit period headers or fields. |
| N6 | Competing population channels | `2024-01-01_POPULATION-MUN_OPERATIONAL.csv` and `2024-01-01_POPULATION-MUN_BULLETIN.csv` | Use a fixed channel policy where both can coexist. A current alias can point at the separately chosen release. |
| N7 | Daily bank and territorial tables | `2026-04-01_OFFICES.csv` and `2026-04-01_OFFICES-REG.csv` | Distinguish bank × territory from the territorial publication. The two dates may have different bases. |
| N8 | Multiple intraday observations | `2026-04-01_OFFICES_CAPTURE-013000+0300.csv` | Preserve the declared local day, instant and offset. Provide a daily alias only under a stated selection rule. |
| N9 | Rolling `dep-corp.csv` | `2025-01--2026-03_DEP-CORP.csv` or `2026-04-02_DEP-CORP_CAPTURE.csv` | Use the proven content interval or a clearly labelled capture date. The illustrative dates assert no actual issue. |
| N10 | Annual, partitioned, restricted selection | `2024_FORM-EXAMPLE_SELECTED_PART-0001.csv` | A partial audience cannot masquerade as the full table. Use a collision-free named scope for coexisting selections. |

The filename identifies a visible statistical file. An immutable key still identifies its exact revision, build and member. When two revisions travel together, use distinct relative directories or explicit selection aliases. Never let a filesystem collision silently choose the latest. An undated source can be retained as O. For an R requiring a date, derive a justified issue, interval or labelled capture day. If none is established, keep the candidate pending. Never add a fictitious first day to a month or year.

**Bounded check.** In the eight parameterized filename cases in `tests/integration/space/test_record_filenames.py:37–52`, six expected leaf names contain both a recognizable calendar token and a non-date stem. One has the date only and one has the stem only. The separate escrow test also uses a date-only leaf. This was a structural inspection of examples. It does not certify that the six stems actually identify an economic table. The current omission rules are in `sdk/space/layout/naming.py:94–115`.

### 6.4 One acceptance rule for five ways of producing R

| ID | Source and producer | Additional checks before the common table gate |
|---|---|---|
| B1 | E → R, parser or AI | Complete input occurrence, response consistency and capture policy. Verify claims dependent on the original while it is available. |
| B2 | O → R, algorithm | Exact parent, reviewed layout, coordinates, interpretation rules and permitted field scope |
| B3 | O → R, AI | Exact parent and extraction task, binding of output cells to source regions, independent comparison of material values, review of unresolved cases |
| B4 | T → R, algorithm | Admitted rendition and scope, coverage of headers, cells and qualifications, verified parsing of the rendition |
| B5 | T → R, AI | The same T prerequisites plus an independent check against T and available original evidence. Prevent two AI passes from turning a guess into corroboration. |

All five must pass R01–R08. Prefer the least costly eligible method when the user has left the method open. If the user requests AI, a specific primary input or a fresh execution, honor it. A technical parser can assist an AI method and an AI can propose a layout for a deterministic reader. The actual producing method, checked evidence and decision remain explicit.

When two routes claim the same scope, compare normalized keys, measures, units, perimeters, exact values, statuses and coverage. Keep the route identities even for equivalent results. If they disagree, identify the first divergent coordinate and source locator. Recheck the publication and the transformation most likely to explain the difference. Publish only supported observations under the agreed completeness policy. A majority of repeated predictions cannot resolve a conflicting source token.

### 6.5 Separate verifiability from the visible CSV

A proposed storage transaction has four components. Only the first becomes visible in `records/`.

| ID | Component | Essential fields |
|---|---|---|
| V1 | Statistical table | Ordered public fields and values, portable name and member identity |
| V2 | Table descriptor | Table definition, scope, source occurrence or parent pins, channel, issue, method, exact CSV digest, size, row count, expanded observation count and explicit emptiness reason |
| V3 | Evidence map | Release, member digest, row ordinal within this immutable member and field ID mapped to source locator, original token when needed, qualification and rule results |
| V4 | Group receipt | All required members and evidence identities, acceptance decisions, restrictions and commit outcome |

Store stable evidence once per source or table. Use spans for regular row and column mappings and exceptions for unusual cells. Keep row order significant for locating evidence inside one immutable member. An ordinal alone is never a permanent entity ID. Bind it to the member digest and a checked key where possible. If a spreadsheet editor reorders rows, a changed digest invalidates the association. Import the edit as a new candidate.

For a declared public schema, write ordered fields and compact evidence in one bounded pass where possible. Reject unclassified additions or account for them under an explicit ignored-field rule. Use bounded staging for dynamic input, external sorting or cross-row uniqueness checks. Process cancellation at chunk boundaries. Bind hashes when staging closes, verify the inverse, and atomically expose the complete group. A late malformed row invalidates the proposed build. Keep the previously accepted release.

**Round-trip test.** Reading the public table with its accepted descriptor and evidence must reconstruct the same ordered set of source facts, statistical statuses and restrictions. It need not recreate an entire workbook. Reading the CSV alone must still be useful to an analyst. If private evidence is lost, the table can remain available as identifiable historical content, with any unsupported replay or integration claim withdrawn. A portable proof bundle may be requested separately.

### 6.6 A small projection that can be checked today

An independent field-level check used `tests/fixtures/universal_core/offices-basic.csv`. Parse quoted fields without numeric coercion. Remove only `source_row`, retaining the ordered evidence values `3` and `5`. Compare the reconstructed fields after reinserting those values. The two records went from nine visible columns to eight. All reconstructed fields matched, including a quoted name containing a comma.

| ID | Check on the two data rows | Result |
|---|---|---|
| Q1 | Four measure columns × two banks | Eight source cells, five numeric tokens including one zero, one dash and two empty fields |
| Q2 | Registration code `0007` | Leading zeros retained. The value differs lexically from `7`. |
| Q3 | Section label | Retained because the office projection uses it as a dimension together with region |
| Q4 | Original row numbers | Removed from the public table and recovered exactly from the separate map |

This checks the information split on a tiny fixture. It does not qualify the existing office reader for the new layout. `domains/cbr/methods/tables/service_network/bank_offices/observations.py:5–34` currently unpacks the source row and uses it for evidence. `sdk/space/acquisition/records.py:71–94` verifies the wide capture and expands measures. Both paths need the new reader.

### 6.7 Worked public file and separate evidence

Consider a synthetic source table of balances as of 1 April 2026. A bank is identified by its published registration code. Each portfolio has a balance in millions of rubles. One figure was withheld. The retained file `2026-04-01_PORTFOLIO-BALANCES.csv` can look like this.

```csv
bank_registration,portfolio,balance_rub_million,balance_status
0007,corporate,125.400,reported
0007,retail,0,reported
0042,corporate,,withheld
```

The business key is the file's evidenced reference date plus registration code and portfolio. The amount heading carries the constant unit and multiplier. The status field makes the withheld amount distinguishable from a blank, inapplicable or absent value. A multi-date table would include the reference date in its rows. The definition specifies a string for registration and an exact decimal for amount. A spreadsheet rendition should type the registration column as text.

| ID | Held separately | Illustrative content |
|---|---|---|
| EX1 | Table identity | Source occurrence, date basis, schema identity, CSV digest and three statistical rows |
| EX2 | First balance | Bound member, first data row, balance field, source sheet and cell, raw token, declared unit and approved interpretation |
| EX3 | Third balance | Bound member, third data row, suppression marker and the explanatory note establishing withholding |
| EX4 | Completeness | Three expected row keys accounted for, two numerical amounts available, one withheld, no invented fourth bank-portfolio combination |

This table has complete coverage of the three expected source rows and limited numerical availability. A sum of the two observable amounts must be labelled as a subtotal of the available figures. A calculation claiming the full portfolio remains unresolved. The same bytes can be sent independently of the separate evidence. A recipient who needs independent replay can request a supported evidence bundle.

## 7. Source-specific contracts

### 7.1 Four designs that exercise different boundaries

**7.1.1 Bank offices.** A direct live capture has a declared capture day and possibly a separately stated official date. A proposed public wide layout contains `section, region, bank_name, bank_registration, head_offices, branches, additional_offices, total_units` for the small fixture. Actual columns must follow the dated source definition. A status convention preserves blank, dash, numeric zero and suppressed tokens. When the per-file clock is insufficient, expose the date as a statistical field or a labelled capture name. A receipt records the instant, offset, observation source and table digest. A later historical request can use that receipt and retained table. It cannot replace missing history with a fresh page.

**7.1.2 Rosstat population.** Keep the two-table release initially. A useful regional profile contains region identifier where published, label, perimeter, reference date, total, urban and rural persons, the previous annual interval and its three mean measures where published. A municipal profile contains source code system and code where available, published label, territorial ancestry or disambiguating qualified names, statistical row kind, perimeter, date and available totals. Keep necessary status markers. Move worksheet addresses, source and member digests, row pointers, cell evidence and checks outside the file. Preserve statistical implications of notes and scope definitions.

For tables mixing clocks there are two defensible designs. Retain explicit dates for stocks and means in one stable row per region if both are functionally dependent on that row. Split the means into another table when their grain, coverage or revision schedule diverges. Do not silently add an obligatory third member to channels that publish only January stocks. The existing group checks in `sdk/space/acquisition/population.py:21–94` require exact O and both members. Model this as the currently qualified implementation. A direct E → R alternative can be offered after equivalent checks bind the consumed source receipt and all group evidence without a retained file.

The examples in `tests/integration/space/test_population_corpus.py:66–79` require different 2023 values for a pinned early release and the later bulletin, `309618` and `309619`. They also distinguish a blank from `64558` on an adjacent line and separate two perimeters under code `7100000000`. These are test expectations. They rule out deduplication by code alone, filling from neighboring rows and replacement of a pinned preliminary result. In `domains/rosstat/common/population/records.py:195–226`, some source rows have restricted projection into U. Preserve those restrictions when physical identifiers move out of the CSV.

**7.1.3 FNS.** For SME counters use a fixed date, geographic level, native subject code or qualified label, measure and count. The short form can pivot declared counters into columns when the resulting key remains unique. Keep the geography type because a country, district and constituent region can coexist. `domains/fns/methods/interpretation/sme.py:47–102` distinguishes reported counters from reconciliation candidates. It also produces internal definition, methodology and evidence identities. Retain the first distinction and move the latter identities to V2–V3. For legal entities, legal kind and measure remain statistical. A cell coordinate belongs to evidence. Reviewed Part I can fully satisfy a restricted request while the wider publication remains partially covered (`domains/fns/methods/interpretation/legal_entities.py:68–96`).

**7.1.4 CBR forms and corporate credit.** Bind issue, reporting institution, source account or classification, required analytical axes, currency, perimeter, measure, unit, period and exact value. Table definitions vary by form and vintage. Avoid forcing every form through a common account schema. A technically valid DBF can still lack an approved economic method. Keep a form's original physical export available independently. For corporate lending, split the semantically relevant contents of `dimensions` into named fields and retain source coordinates privately. Distinguish debt at an instant from issuance during an interval. Preserve the published scale and decimal precision. A reported blank, an unparsed amount and an unselected bank need different outcomes.

### 7.2 Coverage across all declared collection families

The five `domains/<publisher>/routes.py` declarations organize 12 CBR, 2 FNS, 4 Rosstat, 4 Minfin and 4 Frank RG collections. The following table gives **proposed discriminating tests**. A family entry establishes placement. Every member still needs an applicable method for the requested stage and vintage.

| ID | Source collection | What a useful record or admission test must distinguish |
|---|---|---|
| S01 | CBR `reporting-forms` | Physical DBF replay, interpreted form table and qualified financial calculation are independently selectable. |
| S02 | CBR `banking-sector-structure` | A neighboring table with the same row labels but a different population fails recognition. |
| S03 | CBR `corporate-lending` | Preserve currency, portfolio, industry or geography and distinguish stock from period issuance. |
| S04 | CBR `exchange-rates` | Retain quotation unit, currency and effective day. A rate for 100 units cannot be compared as a rate for one. |
| S05 | CBR `external-debt` | Preserve sector and original versus remaining maturity. |
| S06 | CBR `funding` | Keep client type and inclusion of escrow explicit. Reject adding a total to a component it contains. |
| S07 | CBR `household-finance` | Keep the measured object and scale attached to each amount. |
| S08 | CBR `household-lending` | Separate volumes, counts, new lending and outstanding balances. Preserve the mortgage perimeter. |
| S09 | CBR `monetary-statistics` | Bind sector and consolidation perimeter before combining surveys. |
| S10 | CBR `project-finance` | Name the escrow table explicitly and detect a methodology break before constructing history. |
| S11 | CBR `securities` | Keep instrument, balance basis and issue period distinct. |
| S12 | CBR `service-network` | An observed bank-by-region capture and an official territorial series have separate keys and uses. |
| S13 | FNS `sme` | Use the registry date and published counters. A missing month stays missing. |
| S14 | FNS `1yur` | Select the correct workbook and part. Keep legal kind, territorial level and measure distinct. |
| S15 | Rosstat `socioeconomic-russia` | An accepted PDF or a faithful T does not imply a verified table reader. |
| S16 | Rosstat `socioeconomic-regions` | Bind the correct archive member, base of comparison and geography. A replacement archive can revise prior months. |
| S17 | Rosstat `short-term-indicators` | Keep source KEP2 indicators distinct from calculated monthly measures and workbook formatting. |
| S18 | Rosstat `population-municipalities` | Preserve the release pair, channel, stock date, annual interval and territorial changes. |
| S19 | Minfin `fedbud` | Distinguish cumulative actual execution from the approved annual plan. |
| S20 | Minfin `conbud` | Retain consolidation boundaries and test overlapping budgets before aggregation. |
| S21 | Minfin `subbud` | Check territorial codes, period basis, attachment and revision together. |
| S22 | Minfin `nwf` | Separate movements, balances and instrument disclosures. Require declared fields and text where a document supplies a value. |
| S23 | Frank RG `express` | Preserve native weekly scope, daily issue or reporting interval. A delivery date alone cannot supply them. |
| S24 | Frank RG `rbm` | Quarterly portfolio stocks and quarterly volumes require different aggregation rules. |
| S25 | Frank RG `regional` | Preserve geography and lending category. Reject an unqualified national-to-regional allocation. |
| S26 | Frank RG `special` | Require reviewed table rules for the specific report. Preserve the delivered file independently of interpretability. |

Frank RG bindings specify local inputs and table rules. The four families can use the same local acquisition path while retaining independent recognition and interpretation. A future AI route must respect the same source and environment constraints. Discovery should explicitly say when only O is available.

## 8. Universe as one queryable economic space

### 8.1 Define the logical database before choosing its final engine

A useful mental model is a single table of comparable observations. The physical implementation can use several relations, partitions or stores. A single flat table that repeats a fact for every source risks double counting. Keep a fact, the observations supporting it and the rules that connect them separately addressable.

Stratbox already implements a local SQLite model with registered dictionaries, mappings, snapshots, query and derivation support (`sdk/space/universe.py:78–110,148–197,232–269`). Treat that implementation as a working profile of the wider database role. Preserve its model semantics independently of a future choice of engine.

| ID | Logical object | Input and output invariant |
|---|---|---|
| U1 | Source contribution | Each selected observation comes from an admitted R member and exact source coordinate, with its native value, status, unit, period, grain and restrictions. |
| U2 | Correspondence | A dated rule maps a native entity, measure, unit or classification into the common model with explicit applicability. Ambiguous correspondences stay unresolved. |
| U3 | Fact | Identified by economic entity, measure, time kind and interval, perimeter, relevant dimensions and compatible unit basis. Value and contributor identity remain separate from this coordinate. |
| U4 | Resolution | Several agreeing observations can support one fact. Different admissible values at one coordinate remain competing alternatives until a declared resolution applies. |
| U5 | Expected scope | The requested population of coordinates makes absence measurable. An absent observation, an unmapped observation and a suppressed observation require different treatment. |
| U6 | Snapshot | Pins exact R members, expected scope, reader definitions, model, mapping and dictionary editions, selection rules and resulting facts and exceptions. |
| U7 | Derivation | An explicit calculation with its rule, parent coordinates, units, scope and output status. A new accepted derivative is attributable to its parent snapshot. |
| U8 | Query | Returns a reproducible projection and coverage against a fixed snapshot. A query result can be consumed in memory, delivered or used as the basis of W. |

All source facts enter through R. A definition or dictionary can guide integration without becoming a statistical observation. A commentary file, AI guess or technical CSV cannot enter as a fact by matching column names. A U derivation is identifiable as calculated and preserves the chain to R. It cannot replace an observation in the source record.

### 8.2 Admission and conflict rules

1. **Verify the input selection.** Resolve one immutable build for each selected table. Verify complete-group evidence even when using one sibling. `sdk/space/acquisition/contributions.py:3–34` illustrates why a population table currently needs both group evidence and the exact parent. Extend proof handling to equivalent source receipts only for qualified direct methods.
2. **Interpret the source.** Consume the full selected member or a certified complete index. Expand wide tables into distinct observations. Track input rows and observation counts separately. Account explicitly for excluded headings, restricted totals and missing measures.
3. **Map under a specified date.** Preserve territorial changes, currency, unit scale, institutional perimeter, balance versus flow and any required dimension. A one-to-many historical split needs a justified allocation rule. Otherwise preserve the contribution with a restriction.
4. **Group only comparable observations.** Two equal source contributions for the same measure produce one supported fact. A conflicting value requires evidence of revision, scope or an approved precedence rule. A later receipt alone cannot establish publisher precedence.
5. **Account for expected coverage.** Keep missing or ambiguous coordinates visible. Require explicit known scope for strict completeness. Treat absent coverage as unknown until proved. Permit a limited snapshot for exploration with restrictions identifiable at query time.
6. **Commit once.** Verify counts, unresolved outcomes and model identity before publishing the snapshot. Reuse an existing snapshot only after the current request's policy and limits are checked. Cancellation or an invalid last row must leave the previous snapshot readable.

**Example.** Two channels supply a population count. If 309,618 and 309,619 describe the same perimeter and date, adding them is invalid. A specified final-release policy may select the later bulletin if precedence is established. An as-known request before that bulletin preserves the earlier estimate. An all-channel comparison retains both contributions. A territory with two different perimeters under one code creates two coordinates, even when the numbers match.

### 8.3 Compare R-based and U-based calculations

For stationary offices per 100,000 residents, use the reviewed territorial office components and permanent population on the same January date under the same perimeter. A daily bank capture may answer another question. Require explicit equivalence before substituting it. Either bind compatible records directly or select the same coordinates from U. The result should agree in operands, scope, status and value.

For two illustrative disjoint territories with 10 offices for 50,000 residents and 20 for 200,000, the combined rate is `(10 + 20) × 100000 / (50000 + 200000) = 12`. Averaging the two rates gives 15. A reported zero numerator is a valid zero. A missing component, a suppressed value or a zero denominator gives a gap. Do not interpolate a January population observation into a monthly series without a separate method.

The assertions in `tests/integration/space/test_universe_transitions.py` cover agreement, conflict, missing expected facts, qualified subsets, late-row rejection and agreement between the direct and integrated calculation. Use that comparison pattern for other methods. Check upstream coordinates and revision choices as well as equality of the final number.

## 9. Wiki as a flexible space for user results

### 9.1 Let the question determine the output

A saved W result can be a custom filtered table, cross-domain workbook, chart dataset, research note, machine input for another application, rendered dashboard extract or a collection of several related files. Folder organization should follow purpose, audience and edition. The user can choose the desired shape and amount of explanation. W can include operational details when they are specifically part of the question.

| ID | Request | Preferred input | Result and boundary |
|---|---|---|---|
| W1 | “Show the published escrow history in my workbook layout” | R with compatible vintages | W with a declared historical selection, units and any method breaks |
| W2 | “Compare regions and calculate office density” | U when complete and suitable, otherwise explicitly matched R | W with inputs and scope, valid denominators, gaps, aggregation and display rules |
| W3 | “Save this recurring filtered series collection with annotations” | Pinned U projection | W with query, transformation, refresh policy and named output |
| W4 | “Send me the existing report again” | Exact W edition or member | OUT only, no rebuild |
| W5 | “Give me the ten source tables in one ZIP” | Exact R members | OUT only, no W edition |
| W6 | “Preserve a custom annotated document package” | Explicitly declared documentary or technical basis | W with a limited non-statistical purpose and identifiable source inputs under the exception in section 3.2 |

Prefer U only when its mappings, vintage, scope and precision meet the request. Direct R → W can be preferable for native classifications or a domain method that already handles comparison. If a necessary mapping is missing, a fallback to raw labels must not silently broaden eligibility. When a report begins with E or O, expose where the R contract was satisfied, even when the validated table remained in memory.

### 9.2 A useful result and a published release have different commitments

Define the question, output members, cutoff, source selection, method, permitted exclusions, formatting and failure policy. Validate data and coverage before rendering. Then validate what was actually encoded, including required worksheets, units, date labels, formulas, member names and completeness. Record the provenance of each product member. For a one-off product, stop after the requested persistence. For recurring publication, prepare an immutable edition and move the current pointer conditionally after the complete group passes.

A region workbook can request monthly, quarterly and annual outputs. `actions/products/regional_mart/contracts.py:3–18` defines these roles and an index. `sdk/analytical/regional/inputs.py:97–114,156–165` selects from originals and records. Identify the admitted source tables between intake and assembly. A complete edition and one requested workbook are valid distinct outputs. Partial editions need explicit scope and a separate publication identity so a limited result cannot replace a complete release implicitly.

The generic `publish_product` permits an empty parent list (`sdk/space/execution/publication.py:105–126`). A U-backed product can carry a snapshot in metadata instead. The density implementation verifies the derived snapshot, dates and parent facts (`sdk/space/execution/density.py:18–62`). Generalize the *basis check* to accept typed alternatives for R members, validated transient observations with replay evidence, U snapshots, prior W members or an explicit documentary task. A single rule requiring file parents everywhere would reject valid U products.

## 10. Files, archives and series on demand

### 10.1 Describe the selection before deciding how to send it

The user should be able to select one or several files under any data position that owns files, a particular historical revision, all current members of a registered folder, one report, a whole release or a set of series. U normally offers a query result. A database backup has a distinct administrative purpose. No ordinary series download needs the physical database, private evidence store or source registry.

| ID | Selection | Required behavior |
|---|---|---|
| X1 | `exact` | Deliver exactly the selected bytes, including an optional single sibling from a larger accepted group. |
| X2 | `folder` | Resolve visible registered membership once, with explicit recursion and filters. Keep portable relative names and reject collisions. |
| X3 | `edition` | Verify that all required members belong to the same qualified release. |
| X4 | `replay` | Include the additional evidence needed for a supported replay, such as a DBF preservation pair. State exactly what can be reconstructed. |
| X5 | `query` | Pin U, the query, column order, rendering rules and coverage. Export only the requested projection. |
| X6 | Mixed selection, proposed | Freeze exact file groups and one or more bounded query projections in a common plan with an ordered manifest. Resolve name collisions before generating the package. |

The five existing modes have concrete restrictions in `sdk/space/results/selection.py:193–260,344–448`. `sdk/space/access.py:12–63` exposes selection, offers and recovery. The current query branch creates one CSV for a snapshot. A heterogeneous plan combining generated queries and stored members is a proposed extension. Preserve existing exact selection for ordinary combinations of file references.

There are three different reasons to encounter ZIP. A publisher ZIP can be an unchanged O. A ZIP deliberately saved as a recurring user artifact can be W. A temporary ZIP is packaging for OUT. A user asking for the publisher ZIP should receive the original archive bytes. A package containing it should treat those bytes as an opaque member.

### 10.2 A series export must specify which numbers it promises

The default `SliceQuery` selects contributions and includes conflicts (`shared/data/space/universe.py:15–47`). This is valuable for investigation. The general exporter includes internal fields such as snapshot and fact IDs (`core/storage/universe/queries.py:35–38`). Add a **statistical series** preset for the ordinary user request and a separate **evidence** preset for investigation. Preserve the general API for deliberate diagnostic use.

1. **Select the snapshot and coordinates.** Specify measures, entities, perimeter, other variable dimensions, date range, time kind, unit basis, allowed revisions and desired precision. Resolve the meaning of “latest” once.
2. **Select facts deliberately.** For accepted observations request `projection="facts"`, `statuses=("accepted",)` and a declared conflict policy such as `conflicts="reject"`. Request `derived` explicitly for calculated series. Check gaps and excluded contributions against expected coordinates before reducing the result. A filter that hides conflicts is insufficient evidence of their absence.
3. **Select columns that preserve identity.** Export entity, measure, date or interval, perimeter, unit and scale, value, needed dimensions and any statistical qualifier. Flatten named variable dimensions under a declared schema. Keep technical identifiers out of the statistical preset. Reject a projection that collapses distinct facts unless an explicit aggregation or pivot was requested.
4. **Compute coverage.** For two requested series over twelve monthly coordinates each, one missing month gives 23 of 24. Return the exact gap. Strict delivery fails the complete-set claim. An explicitly partial result can transfer 23 rows. An empty result can be valid for an exploratory predicate. It cannot satisfy a request for two populated histories.
5. **Package the projection.** A direct CSV or ZIP leaves the data hierarchy unchanged. Save a reproducible W product only when requested. Preserve query identity and final row count separately from file contents.

The low-level export currently writes a header before iterating the selection. The resulting file can be perfectly valid when no data rows follow. Evaluate at least four properties separately — successful execution, observation coverage, membership completeness and transfer status.

### 10.3 The same selection must survive either packaging choice

The following example uses existing interfaces. The caller supplies accepted references from one open space and two host functions that finish consuming the content inside each context.

```python
def deliver_both(space, refs, consume_file, consume_archive):
    frozen = space.freeze(tuple(refs), mode="exact")
    with space.offer(frozen, operation="operation.delivery.files") as files:
        for name in files.identities:
            consume_file(name, files.chunks(name))
    with space.offer(frozen, operation="operation.delivery.zip") as archive:
        consume_archive(archive.path, archive.sha256)
```

Compare names, byte counts and content digests of the unpacked members with the individual-file selection. ZIP container bytes can vary with packaging settings. An identical source revision must survive a later update of its visible alias. Freeze an explicit set of exact references when historical builds are intended. Folder selection describes the visible membership at freeze time.

Current transfer limits include 10,000 members, 16 GiB and a 64 MiB auxiliary query bound (`shared/data/space/transfer.py:14–16` and `sdk/space/results/selection.py:18–19,412–420`). For larger queries propose a bounded streaming writer using one snapshot and stable ordering, deterministic parts, checked boundaries, per-part identities and final aggregate coverage. Reject an oversized single-file request unless the caller permits partitioning. Avoid silent truncation.

### 10.4 A transfer can fail after every data task succeeded

Distinguish prepared, available, consumed and acknowledged. For a recipient-aware provider track the promised level, such as accepted, delivered or stored. Record the destination, attempt and member evidence. On uncertainty, reconcile the specific attempt before repeating an irreversible effect. A changed destination or packaging request starts new transfer work while retaining the same selected data.

A host may offer a browser download without evidence that the final file was stored on the user's device. Report precisely the last proven step. On cancellation, timeout or closure remove temporary packages under the lease. Leave accepted files and snapshot identities intact. A failed transfer must be retryable without rebuilding any statistical result.

## 11. Organizing the callable hierarchy around acceptance

### 11.1 Give each level one responsibility

| ID | Callable | What it receives | What it must return or prove |
|---|---|---|---|
| H1 | Command | Typed input, applicable method, checked context and bounded resources | One specific transformation, decision or effect, including evidence for the outputs it actually produced |
| H2 | Operation | One complete input alternative, requested outputs, source or product binding and obligations | A useful accepted result or inseparable group with a precise origin, scope, permitted uses and effects |
| H3 | Scenario | An objective, policy, selected data and permitted operation alternatives | A coherent solution to that objective with intermediate acceptance points and named deliverables |
| H4 | Cascade | A finite set of scenarios, dependencies, shared resources and completion criteria | Individual outcomes and an aggregate decision over the exact requested set |

Tie the transition to **each operation alternative**. The module directory only helps developers find the code. Keep the command vocabulary for physical and computational work. Derive a scenario's input needs and result guarantees from its selected operations. Derive a cascade's obligations from its scenarios, including shared work and independent failures.

A scenario can realize an E → R goal through several bound operations. One operation can also accept different entrances through separate alternatives. A service operation may check, reopen, calculate, publish or deliver while leaving every stored position unchanged. Forcing every command to move a file would produce artificial copies and would greatly complicate recovery.

### 11.2 What the standard commands need to prove

The counts group the 98 standard command definitions by their declared `action_stage`. Identifiers omit `command.`. The last column is a target review rule. A command can participate in several routes.

| ID | Functional stage · count | Command identifiers | Required interpretation |
|---|---|---|---|
| CM01 | `locate` · 4 | `request.prepare`, `material.list`, `issue.select`, `source.state.read` | Return candidate identity, selection, prior state or request. Crossing a locator never proves admission. |
| CM02 | `acquire` · 6 | `material.fetch`, `material.receive`, `material.select`, `material.read`, `dataset.query`, `regional_mart.admit_inputs` | Distinguish receiving content, reading a dataset and admitting existing inputs. Establish O only for an accepted original. |
| CM03 | `inspect` · 9 | `material.inspect`, `material.identify`, `publication.scan`, `source.assess`, `archive.inspect`, `processing.assess`, `observations.compare`, `observations.escrow_coverage`, `product.representation_coverage` | Keep inspection, comparison and coverage evidence attached to their subject. They may change permitted uses. |
| CM04 | `extract` · 7 | `archive.select`, `table.extract`, `table.interpret`, `observations.select`, `rosstat.population.encode`, `records.open`, `universe.slice` | Qualify the result per port. Source table candidates, decoded evidence, reopened R and U slices are different outputs. |
| CM05 | `decode` · 9 | `archive.unpack`, `workbook.decode`, `document.decode`, `json.decode`, `csv.decode`, `dbf.decode`, `document.convert`, `value.decode`, `readables.restore_dbf` | Preserve carrier identity, loss policy and scope. No decoder alone creates an AI rendition. |
| CM06 | `render` · 4 | `archive.pack`, `dbf.export_csv`, `product.render`, `regional_mart.render` | Bind the encoded result to its inputs. Keep DBF conversion, packaging and user representation distinct. |
| CM07 | `readable` · 1 | `publication.transcribe` | Replace the neutral pass-through with verified AI production or explicit unavailability for T. |
| CM08 | `validate` · 4 | `observations.validate`, `timeseries.validate`, `product.qualify`, `regional_mart.verify` | Issue a decision scoped to the exact value and intended use. Keep the original value addressable. |
| CM09 | `align` · 4 | `observations.align`, `observations.merge`, `observations.resolve_revisions`, `comparison.prepare` | Check source compatibility, revisions and operands. Only a separate model commitment establishes a durable U snapshot. |
| CM10 | `calculate` · 21 | `timeseries.partition`, `timeseries.prepare`, `timeseries.adjust`, `timeseries.diagnose`, `calculate.change`, `calculate.ratio`, `calculate.index`, `calculate.flow`, `calculate.formula`, `model.inputs`, `constraints.build`, `bounds.propagate`, `facts.inherit`, `facts.reconcile`, `model.compile`, `model.feasibility`, `bounds.optimize`, `values.certify`, `observations.assemble`, `regional_mart.assemble`, `timeseries.aggregate` | Require operand grain, qualification, units, formula and a derived outcome. Preserve the difference between a reported and an inferred value. |
| CM11 | `prepare` · 5 | `view.prepare`, `release.assemble`, `release.prepare`, `delivery.prepare`, `product.bind` | Bind view, release or delivery intent and requirements. A prepared intent is still pending. |
| CM12 | `retain` · 7 | `value.encode`, `artifact.commit`, `artifact.reconcile`, `dataset.ingest`, `product.seal`, `universe.integrate`, `universe.derive` | Prove the specific write. The model commands commit U. Generic commits inherit only the approved content basis. |
| CM13 | `release` · 5 | `artifact.materialize`, `release.publish`, `release.replace`, `release.withdraw`, `release.reconcile` | Check exact publication or materialization and state preconditions. Observe the actual outcome. |
| CM14 | `maintain` · 3 | `material.maintenance_plan`, `material.maintenance_apply`, `lifecycle.observe_change` | Preserve protected members, pins and relevant state transitions. |
| CM15 | `notify` · 3 | `notification.prepare`, `notification.deliver`, `notification.reconcile` | Consume journal facts with independent delivery state. A notification never qualifies a statistical result. |
| CM16 | `deliver` · 6 | `delivery.apply`, `delivery.reconcile`, `delivery.aggregate`, `release.materialize_manifest`, `delivery.files`, `delivery.zip` | Keep the requested member set, destination and level of fulfillment distinct. |

The labels `acquire` for a dataset query, `retain` for model integration and `render` for a DBF export illustrate why a command label cannot determine a data position. `action_stage` describes work. `data_stages` describes intermediate value roles. A managed position needs a qualified information claim. A producer can supply one of these distinctions without supplying all three.

### 11.3 Review of all standard operation families

The following grouping uses the standard operation manifest and `actions/operations/_transitions.py`. Identifiers omit `operation.`. The three opt-in acquisition and retention definitions tested in `tests/actions_target/test_operation_transitions.py:51–62` remain outside the standard 52. Extension methods must pass the same admission checks.

| ID | Function · count | Operation identifiers | Target responsibility |
|---|---|---|---|
| OP01 | `discovery` · 1 | `source.check` | E → E. Identify candidates and availability, preserving unknowns and evidence. |
| OP02 | `acquisition` · 5 | `material.acquire`, `material.acquire_http`, `material.acquire_file`, `material.receive`, `series.acquire` | Receive original material from E. Preserve exact identity independently of whether O retention is requested. |
| OP03 | `extraction` · 13 | `series.extract_workbook`, `series.extract_document`, `series.extract_structured.json`, `series.extract_structured.csv`, `series.extract_structured.dbf`, `series.extract_any`, `series.extract_archive`, `series.extract_structured`, `observations.merge`, `observations.history`, `rosstat.population.extract`, `records.open`, `universe.slice` | Distinguish E/O/T → R, R reading or compatible source assembly, and U querying. Explicitly qualify each output. |
| OP04 | `calculation` · 11 | `timeseries.adjust`, `calculation.apply_table`, `constraints.restore`, `calculate.change`, `calculate.ratio`, `calculate.formula`, `calculate.index`, `calculate.flow`, `timeseries.aggregate`, `universe.derive`, `comparison.prepare` | Use accepted R, U or typed operands. Preserve the calculation and its proof. Only the explicit derivation commit writes a new U state. |
| OP05 | `persistence` · 5 | `product.retain`, `dataset.retain`, `dataset.ingest`, `archive.retain`, `regional_mart.retain_bundle` | Keep the input basis. Technical storage, dataset ingestion, product retention and archive persistence require different receipts. |
| OP06 | `publication` · 1 | `release.publish` | Change visibility of an exact verified release. Protect the current pointer. |
| OP07 | `validation` · 3 | `observations.validate`, `regional_mart.admit_inputs`, `product.representation_coverage` | Check the correct subject and scope. Return evidence. Preserve the input's established origin. |
| OP08 | `integration` · 2 | `observations.align`, `universe.integrate` | Alignment returns a mapped value. Integration accounts for R contributions and commits U under a pinned model. |
| OP09 | `conversion` · 2 | `dbf.export_csv`, `readables.restore_dbf` | Move the DBF pair and restoration to technical work. Add distinct AI transcription from E and O. |
| OP10 | `coordination` · 1 | `processing.apply` | Keep each selected child promise and its outcome. No generic position covers every child. |
| OP11 | `projection` · 4 | `product.build`, `product.member`, `regional_mart.assemble`, `product.prepare` | Require declared product inputs from R, U or an admissible derived value. Distinguish an in-memory view from retained W. |
| OP12 | `delivery` · 4 | `delivery.deliver`, `artifact.materialize`, `delivery.files`, `delivery.zip` | Freeze existing or generated content. Distinguish preparation, materialization and confirmed delivery. |

**Concrete changes to the catalog.** Apply these as changes to the existing families. The names below are proposed interfaces. The final implementation can reuse existing identifiers where meaning is unchanged.

| ID | Change | Inputs, result and decisive check |
|---|---|---|
| OP-A | Add `operation.publication.transcribe` | Alternatives for E material and O members. Bind a source occurrence, AI task and acceptance rules. Return T plus scoped evidence. |
| OP-B | Add `operation.publication.admit_transcription` for external AI work | Original input or a verifiable prior task, returned content and origin evidence. Verify scope, fidelity and unresolved regions. Reuse OP-A's acceptance method. |
| OP-C | Move `readables.restore_dbf` to a technical `dbf.restore` responsibility | CSV, preservation record and source claim → verified physical table. Keep `dbf.export_csv` independently invocable. Remove T from both operations. |
| OP-D | Extend source extraction alternatives | Select E, O or T plus algorithm or AI according to the actual table binding. Keep technical physical input with its verified basis. Reopening an existing R is a separate read. |
| OP-E | Make record acceptance and commitment explicit | A typed table candidate plus table definition, evidence and required siblings → verified R value, with optional or required managed retention. Apply the same gate to general capture, special writers and imported files. |
| OP-F | Bind product inputs explicitly | Distinguish R, U, computed values with exact origins and W representations. A generic `dataset` port cannot prove R. |
| OP-G | Export statistical series through frozen selection | Reuse U slicing and delivery. Introduce the statistical projection and coverage checks. A W writer is selected only when a lasting product is requested. |

The reusable business rule is the **table definition**. A new domain typically declares its issue policy, methods, schema and limits. It needs a new operation only for a genuinely different responsibility or joint outcome. A paired release is such a case. Adding another workbook with a familiar table definition usually requires a new binding.

### 11.4 Scenarios and cascades stay goal-oriented

| ID | Existing composite | Check on its externally visible result |
|---|---|---|
| SC1 | `scenario.series.refresh` | Accept existing R, original material, a qualified T or a new acquisition through separate cases. Retain the requested forms and show whether optional alignment and product work ran. |
| SC2 | `scenario.analysis.prepare` | Bind only the requested history, operands, calculations and representations. Keep the existing limited operation set. Calculations may finish with a value. |
| SC3 | `scenario.release.publish` | Require one qualified edition, its exact destination and conditional publication result. |
| SC4 | `scenario.product.member` | Bind one logical product member to the correct content basis, rendition and retained bytes. |
| SC5 | `scenario.archive.originals` | Preserve original assets without requiring a statistical method. Treat later ZIP download as its own selection. |
| SC6 | `scenario.regional_mart.build` | Record the accepted input scope of every table, its vintage, any gaps and the complete output group selected. |
| SC7 | `scenario.kep2.render` | Share one accepted analytical view across formats with independently verifiable representations and explicit format coverage. |
| CA1 | `cascade.sources.refresh` | Freeze the list of sources and issues, share compatible physical work and keep per-source acceptance and failures. |
| CA2 | `cascade.analysis.release` | Build and check requested members, assemble the exact edition and publish only when the chosen completion rule is met. |

Current `actions/scenarios/series/_recipe.py:7–58` accepts several entry shapes, including existing datasets. On a fixed URL, the check's evidence can supply extraction material. Require a verified producer binding at that join even when no original file is saved. `actions/cascades/sources/refresh.py` keeps both results and outcomes. Preserve both when a shared operation serves requests with different retention requirements.

### 11.5 One declared alternative must explain the whole execution

A compact implementation can extend the existing `Need`, `Produces`, `Transition`, `TargetSelector` and `Obligation` structures. Avoid a second mutable registry. Domain table definitions supply the scientific details, including which qualifications are required. The executable graph supplies the calls. The transition supplies the promised relationship. The compiler checks their agreement.

| ID | Binding | Declare once and verify again at acceptance |
|---|---|---|
| J1 | Entrance | Position or verified underlying source for a working value, carrier, target, occurrence, input cardinality, exact pin or consumption receipt, required evidence and permitted use |
| J2 | Method | Domain rule, table, time/layout applicability, algorithm or AI, provider resources, admissible loss and restrictions |
| J3 | Result | Named port, data position when established, logical table or member, public schema, required checks and group membership |
| J4 | Effect | Return, retain, publish or deliver. Include when it becomes mandatory, the expected destination and what proves completion. |
| J5 | Actual result | Bound operation and case, input identities, accepted value, check decisions, exact output identities, primary and supporting uses, scope and outstanding obligations |

The following **proposed declaration** uses illustrative labels to show how a live capture can declare its obligations.

```yaml
operation: source_table
case: live_bank_offices
input:
  position: external
  carrier: html_response
  evidence: [source, observed_at, response_identity, complete_table]
method:
  producer: algorithm
  table: bank_offices
  checks: [dated_layout, native_key, value_tokens, row_coverage]
outputs:
  - port: offices
    position: records
    public_schema: bank_offices_wide
    group: capture
  - port: observation_receipt
    purpose: evidence
    group: capture
effects:
  records: retain_when_requested
  originals: independent_request
```

An AI rendition case for the same source would name T, the transcription rules and the AI producer. An R reader would name R, the selected table and its reading permissions. The same decoded table type can appear downstream of each case. The consumer sees its established basis.

Compile the declarations with checks that every evidence reference resolves, every mandatory output is produced, every obligation has a reachable owner and each alternative is executable with its declared form of input. Forbid a generic fallback from silently bypassing an unsupported domain method. On execution bind the observed origin to the selected variant. On reopen use the saved output assignments and writer evidence. A renamed file, a changed catalog or a coincidentally similar port name cannot change the prior result.

### 11.6 Align the managed clients with the same contracts

The existing task catalog in `sdk/analytical/catalog.py:123–250` provides a useful check on whether a client has its own hidden meaning for a position. Treat each task as a preset selecting the common rules.

| ID | Task | Proposed primary result and independent options |
|---|---|---|
| CL1 | `cbr_originals` | Exact O members. Choose an optional collection report or ZIP at delivery. |
| CL2 | `frank_rg` | Identified local O members. Keep original admission independent of table-rule coverage. |
| CL3 | `dbf_csv` | A technical conversion set for exact use or replay. Make retained original, preservation packet and archive delivery explicit. |
| CL4 | `banking_forms` | W workbook based on qualified statistical content. Make the form records separately selectable. |
| CL5 | `industry_apk` | W analytical output. Preserve observed, calculated and constrained values under their own statuses. |
| CL6 | `escrow_history` | W history with coverage by period and layout. Offer source R tables independently. |
| CL7 | `kep2` | W representations for the selected indicator scope. Distinguish the published indicators from the transformed monthly measures. |
| CL8 | `regional_mart` | One W release or an explicitly requested member, with per-table evidence and a separate transfer selection. |

A caller who wants the source tables alone should be able to request R directly without first producing a workbook. The same rule allows an analyst to request the full report while retaining only the intended data positions. One client may choose different defaults for local retention or host download. It cannot change which material qualifies for T, R or U.

## 12. Planning, reuse and completion

### 12.1 Plan from a goal and make the first retained result explicit

The user should normally choose a source or question, period, desired result and optional delivery. Advanced constraints can select an exact method, limit retention, pin a revision or demand fresh execution. An effective plan separates the following questions.

| ID | Planning choice | Example |
|---|---|---|
| G1 | Goal and coverage | All municipal tables for three years, with one decision per year |
| G2 | Source qualification | Bulletin preferred, explicit fallback to an operational release, cutoff and selected revision |
| G3 | Production | Direct parser, AI extraction, AI transcription followed by parsing, or qualified reuse |
| G4 | Persistence | Keep only R, keep T and R, also keep O, or use a transient validated value for a later goal |
| G5 | Restrictions | No remote acquisition, no external AI, no retained source bytes, maximum footprint or fixed execution |
| G6 | Delivery | Select an exact subset, a whole edition or an explicit U query. Choose files or ZIP and required acknowledgement. |

Distinguish **unspecified** from **forbidden**. For a new ordinary request with no explicit retention policy, a useful default is to retain the requested end result and disclose any other persistence required by the source method. An explicit “save only R” instruction disallows hidden permanent original or transcription copies. A user requesting separate O and R goals normally expects both. If one goal globally forbids retaining the very body another goal must retain, return the precise conflict before creating side effects. A request that merely omits O can share another goal's O.

### 12.2 Search only among eligible alternatives

1. Normalize and freeze the objective, requested units, cutoffs, allowed methods and retention policy. Reject unsupported combinations before contacting a publisher.
2. Resolve source and table bindings. Separate a catalog definition, an applicable method, an executable route with available inputs and an already satisfied objective.
3. Check current inventory, exact earlier results and evidence. A reusable R may answer a table request even if O has expired. It cannot satisfy a new original or T request. A retained T can supply R only within its checked scope.
4. Enumerate complete alternatives per goal. Close required checks, groups and effects. Compare facts and revision policy before costs. Disallow combinations assembled from the input of one case and the output of another.
5. Reject forbidden retention, incompatible evidence, missing provider, unreviewed layout, historical substitution, forbidden retransmission or insufficient coverage. Record a precise reason. A budget exhausted while searching means the answer is undecided.
6. Rank the eligible plans by requested priority, avoiding unnecessary external calls, AI work, decoding, writes and transfers. An explicit method requirement remains binding. Prefer a deterministic reviewed parser when two methods provide equal eligible results at lower cost.
7. Present the chosen route, saved files, optional and prohibited retention, required temporary storage, reused work, coverage, missing units and final handoff. Bind a reviewed plan to its inventory witness. Revalidate changed inputs before action.
8. Execute through the existing engine. Record actual checks and effects. Verify receipts before exposing visible aliases. Keep a separate outcome for each selected unit and a final decision for the request.

The solver tests in `tests/integration/space/test_goal_planning.py` already exercise compatible shared work, competing identities, bounded search, changed previews, exact reexecution and historical captures. Extend the same expectations to the three E entrances, AI use and new public schemas.

### 12.3 Reuse only the level that is still equivalent

| ID | Changed condition | Reusable work | Work to repeat |
|---|---|---|---|
| Y1 | Different ZIP or destination | Exact selected content | Packaging or transfer with a new attempt |
| Y2 | New display precision or workbook layout | Compatible R or U and validated calculations | Affected representation, edition and publication if requested |
| Y3 | Revised territory mapping | Underlying R and source evidence | Affected U correspondences, comparison and products |
| Y4 | Revised table definition or interpretation | Available E material, O or eligible T with sufficient evidence | Re-extraction or reprojection, acceptance, impacted U and W |
| Y5 | Corrected transcription | Unchanged source and independently produced R | Only T-dependent tables affected by the correction and their descendants, conservatively all if dependency scope is unknown |
| Y6 | Same issue, changed source bytes | Earlier pinned results remain valid for their exact historical question | Evaluate the new occurrence under revision policy and rebuild affected outputs |
| Y7 | Same bytes, changed knowledge date | Compatible physical decode | Reassess eligibility under the cutoff and selection policy |
| Y8 | New AI engine or instructions | Existing admitted outputs remain identifiable | Recompute only when the requested method, evidence policy or fresh-work requirement makes prior results ineligible |

Group external work by authorized session and equivalent request. Share exact material by content with separate occurrence identities. Share decoding by content, carrier, selection and loss policy. Share AI work only when scope, input, task, provider policy and method identity agree. Share R only when the table definition, selection, parent evidence, producer constraints and method agree. A model snapshot additionally binds model and reference editions. One site's ten publications can share a session while still requiring ten responses.

For large runs, bound concurrency and memory separately for acquisition, decompression, parsing, AI requests, table writing and model transactions. Use bounded queues, chunked staging and cancellation checks. Keep a shared input alive until its last authorized consumer finishes. Cancelling one consumer must release its own demand without terminating work still required by another.

### 12.4 Explain completion in the user's terms

Report independent states for the data, the requested coverage, persistence, release and delivery. For example, “Three tables verified. Two saved. One write failed. No archive offered because the request requires all three.” A failure to retain T can coexist with a successful R when the two were independent. If the R method explicitly requires an accepted T that failed verification, R must wait or select another permitted method.

Write the execution fact before notifying observers. Track command, operation, scenario, cascade, goal, unit and attempt. Expose ordered status, evidence handles and retry scope through the same SDK in notebooks and other clients. Notification filters subscribe to facts at the requested level. Queue delays, subscriber failures and retries remain independent of statistical acceptance. Keep private operational fields out of R and ordinary download payloads.

## 13. End-to-end decisions under realistic requests

### 13.1 A live form with three independent products

One collection is published as an HTML form. The analyst first requests today's table only. A second request asks for a faithful machine-readable rendition of the same captured publication. A third asks for the original. The order and source identity matter.

| ID | Situation | Outcome |
|---|---|---|
| Z1 | All three goals arrive together, no restrictions conflict | Share one compatible response. Bind its occurrence once. Commit O, produce T with AI and create R using the chosen extraction method. Report each goal independently. |
| Z2 | Only the table is requested, with no source retention | E → R. Verify the form and persist the table and minimal receipt. No O or T file is present. |
| Z3 | A later request asks for T from that exact observation | Resolve an authorized matching external body or retained O. If unavailable, report the missing historical input. The R table lacks the omitted page content. |
| Z4 | Only a T was saved earlier and covers the table, headers and notes | T → R is admissible under a qualified method. The system can produce a new table even when the external site no longer offers the report. |
| Z5 | A later response from the same URL differs | Acknowledge a new occurrence. Offer it for a fresh request while preserving the original historical result and the unresolved historical goal. |

For Z2 the absence of the original is intentional. A readiness report should distinguish “source not retained by request” from “retained source missing or damaged.” These cases require different recovery actions.

### 13.2 A direct AI extraction with an ambiguous footnote

A report contains two identically labelled balances. One is gross and one net of provisions. The goal asks for gross outstanding balances for all banks in a stated perimeter. A valid parser or AI must trace the requested column to the multi-row header and its footnote. An AI candidate supplies a plausible numeric value but has lost the header distinction.

* If the external original is available, check the header before releasing the temporary source. Verify the amount, unit, date and perimeter together.
* If only a retained transcription is available and the header is unresolved, block that observation. Keep the known coverage of unrelated rows. Reject the complete-table claim if the requested column itself is ambiguous.
* If a caller permits a restricted output, label the exact omission. Keep unresolved material out of admitted numerical values. A later correction produces a separately identified build.

The same gate applies if an algorithm selected the wrong column. A high-confidence transcription, an arithmetically balanced table and a valid CSV can all coexist with an incorrect economic meaning.

### 13.3 Form 101, three distinct deliverables

An analyst requests the original archive, a technical conversion kit and interpreted observations for a selection of institutions. Receive the archive once. Verify the selected DBF members and encoding policy. Build the technical pair. Interpret the approved fields using the institution selection and date rules. Keep the economic observations in R, the archive in O and the kit under its declared retention promise. No AI transcription is implied.

If one kit companion is lost, the observations can remain available under their own evidence. Reconstruct the kit from a verified original if present. If an institution is absent after a complete, validated search, record a verified empty selection for that institution. A missing input member cannot prove that the institution was absent. The analyst can request any combination of the three deliverables without changing their identities.

### 13.4 A municipal batch with mixed publication channels

A user requests municipal records for three years in a single ZIP. For each year, bind the required channel policy and availability cutoff independently. Resolve the release, check the two-table group and accept its evidence. Return the municipal member for that year. Build one frozen selection from the three primary members.

| ID | Event | Required decision |
|---|---|---|
| M1 | All three releases qualify | Six accepted statistical members for this two-table method, three requested CSV files, one ZIP. The release evidence stays outside the ordinary package. |
| M2 | The third year's regional sibling fails structural validation | Neither new member of that release becomes visible. The first two years remain usable. A complete delivery remains outstanding. |
| M3 | A limited delivery is explicitly allowed | Return the two accepted municipal members and separately state two of three years with the reason for the missing year. |
| M4 | A final bulletin replaces an earlier estimate after the package was frozen | Deliver the frozen three members for the pinned request. A new current selection can choose the final bulletin. |

### 13.5 A model export and a recurring workbook

A user selects three measures for ten territories over two annual dates. If every combination is expected, the denominator is 60. Two source rows supporting the same fact contribute one coordinate. A conflict at one coordinate and a missing value at another leave 58 accepted coordinates if all remaining coordinates qualify. The requested export can be blocked for strict completeness or delivered as 58 observations under an agreed partial policy. Show both exceptions.

A second request makes the same selection a recurring workbook with a ranking and notes. Reuse the pinned selection for the first edition. Define the tie policy, missing-territory handling and precision of ranking independently of displayed rounding. Commit W. Subsequent refreshes can select newer eligible snapshots. Downloading an old workbook always reopens the exact saved edition. The CSV export itself remains a delivery, with no new source table or model revision.

## 14. Implementation order and verification

### 14.1 Change one complete route at a time

| ID | Work package | Exit condition |
|---|---|---|
| P0.1 | Establish explicit position, producer, input occurrence, storage and output-use contracts in the existing transition machinery. Compile bindings from the standard and domain definitions. | Discovery, preflight, execution receipt and reopened result agree on the same case, origin, required evidence and output. The office table port no longer implies T. |
| P0.2 | Implement the three E entrances, the minimal external AI handoff with source verification and independent retention constraints. Separate technical DBF work from T across routes, planner, task adapters, manifests, naming, caches, replay and exports. | Original-only, AI-transcription-only and table-only tests finish with precisely the promised positions. The technical form workflow still supports standalone conversion, replay and exact download. |
| P0.3 | Connect accepted T to table extraction. Introduce the common R gate, explicit public schema and evidence writer together with inverse readers. | A checked transcription can produce R. Algorithmic and AI table results meet the same contract. No generic capture bypasses the visible R gate. |
| P0.4 | Prove complete vertical cases for bank offices, population, FNS SME and a reporting form. Update naming, source profiles, integration readers and result selection together. | Check direct capture, grouped release, typed counter table, archive replay, dated names, offline reopening and download. |
| P1.1 | Apply the collection tests in section 7 to remaining methods. Declare exact unsupported combinations. Add automatic AI providers only through the same acceptance path. | The catalog can answer which stage and method are available for each target, time and input form, with concrete reasons for gaps. |
| P1.2 | Strengthen U admission, W input alternatives, completeness and statistical exports. Add mixed selections and bounded partitioning where justified. | A user can select verified series and exact files with separate claims for statistical fulfillment, content and transfer. |
| P1.3 | Align scenarios, cascades and every SDK entry point. Remove duplicate interpretation of positions from callers and adapters. | The same accepted request yields the same primary members and qualifications in direct calls, managed work, notebooks, batches and reopened sessions. |
| P2.1 | Qualify storage alternatives, throughput, provider behavior and operational budgets against representative datasets. | Storage changes preserve facts, evidence, query semantics, selection identities and documented recovery properties. |

Start with the three direct requests against a single controlled publication and the existing office route. They reveal whether a downstream operation still assumes that a parent must be an ordinary file. Treat P0 as one coordinated release boundary for affected routes. Avoid exposing a new T label while the old planner still equates T with DBF conversion.

### 14.2 Move existing data without inventing evidence

1. **Inventory a closed source space.** Pin the visible aliases, exact members, receipts, outstanding effects, dependencies and unknown files. Identify explicitly retained technical kits. Preserve an unchanged recovery copy.
2. **Classify by established origin.** Keep original bytes and their supplied names. Verify historical DBF pairs under their original policies, then register eligible pairs as technical results. Preserve uncertain cases for inspection. A directory move cannot prove AI production.
3. **Project and prove R.** Read the old rich tables under the appropriate old reader in the migration tool. Write the new statistical file and separate evidence. Compare all normalized observations, native statuses, restrictions, membership, digests and row counts. A digest is expected to change when the public CSV changes. Verify semantic equivalence and each new digest separately.
4. **Rebind downstream work.** Rebuild model snapshots from verified inputs where necessary. Compare contributors, admitted facts, gaps and conflicts. Keep prior W bytes, queries, original historical reports and transfer receipts attached to the editions they actually describe.
5. **Verify and switch.** Dry-run the plan, inspect unresolved items, stage the new layout separately, rehearse interruption and resume, and activate only the verified space. Preserve a clear route back to the untouched source. Remove obsolete runtime cases after the transition. A one-time migration reader can remain isolated from the new public API.

`sdk/space/migration.py` already separates planning, verification and application for a closed root. The semantic checks above extend that discipline to new contracts. They describe future migration work. No existing data should be relabelled simply because the proposed matrix keeps the same six strings.

### 14.3 Tests that could disprove the design

| ID | Test | Required observation |
|---|---|---|
| V01 | Same external body, independent empty roots, O-only, T-only and R-only | Exactly the requested persistent data in each space. Temporary material released and no hidden durable source copy for T-only or R-only. |
| V02 | Same URL, different content on a second visit | A new occurrence cannot substantiate the original historical observation. |
| V03 | Change a permitted original name | Identical file bytes and preserved incoming name. A one-byte edit breaks identity. |
| V04 | Supply OCR text, a neutral pass-through, a DBF conversion or an unverified AI response as T | Each fails the T claim for the appropriate missing evidence. Technical operations remain callable. |
| V05 | Supply an AI rendition with a missing page, a merged heading and an unresolved remote footnote | Scope check identifies dependent fields. Only unaffected, qualified uses remain available. |
| V06 | Extract a known table from E, O and T via all supported producer combinations | Identical source facts and statuses when the inputs are equivalent. A seeded sign, scale, unit or perimeter disagreement is isolated. |
| V07 | Add an internal field or reorder an input dictionary | Public R columns and order remain fixed. Unknown statistical fields receive an explicit disposition. |
| V08 | Alter one evidence block or exchange proofs between equal-sized files | Reopening detects the mismatch. A late invalid row blocks visibility of the new group. |
| V09 | Test one-table, multi-table, rolling, intraday and multi-part releases | Every leaf carries an evidenced date and meaningful table code. No accidental overwrite follows an added sibling or a timezone conversion. |
| V10 | Fail the second population sibling, then request only the first | No new half-release. A previously verified full pair can supply one requested file. |
| V11 | Compare zero, blank, dash, withheld, unavailable, unknown and absent observations | No automatic substitution or loss of distinctions. No technical diagnostics in the statistical payload. |
| V12 | Integrate equal contributions, conflicts, unmapped inputs and missing expected coordinates | Agreement produces a single fact with several contributors. Each unresolved category is separately measurable. |
| V13 | Change a mapping without changing R, then rerun the density calculation | Reuse R. Re-evaluate the affected snapshot and compare coordinates, operands and values under the same rules. |
| V14 | Export a header-only CSV for a nonempty requested series set | Technical rendering can succeed. Requested statistical coverage fails. |
| V15 | Freeze a selection, change the current alias, then offer files and ZIP | Identical frozen member names and digests. No W edition or database copy appears merely due to delivery. |
| V16 | Cancel a shared request, expire an offer and retry an uncertain transfer | Independent consumers survive, temporary storage is reclaimed and unknown effects are reconciled before resend. |
| V17 | Run a command, operation, scenario and cascade that share one verified input | One eligible physical task, separate logical uses, consistent origin and truthful per-goal outcomes after restart. |
| V18 | Disable AI or network access after a successful run | Existing eligible outputs remain available. New work reports precisely which capability or original evidence is missing. |
| V19 | Ask for a model slice containing duplicate projection keys | Retain the distinguishing dimensions or require a declared aggregation. A lossy projection cannot be passed off as full series. |
| V20 | Fail a migration after staging but before activation | The old space remains usable. A resumed plan checks the same inventory and never guesses an unsupported parent or table meaning. |

### 14.4 The final acceptance criterion

For any request, ask the system to explain **what entered, which meaning was established, what was retained, what remains recoverable and what the user actually received**. A satisfactory answer names the source occurrence, method, exact scope, surviving data, omissions and relevant delivery evidence without requiring the user to know the internal graph.

The decisive demonstration is deliberately simple. Point an empty space at a publication. Save only its AI transcription. In a second empty space save only its statistical table. Disconnect the source. Both results should be downloadable. The transcription should support eligible later extraction. The table should support eligible integration and reporting. Neither space should pretend it can return the original file. Repeat with explicit original retention and verify exact recovery. These outcomes give the entire callable hierarchy a concrete and testable purpose.
