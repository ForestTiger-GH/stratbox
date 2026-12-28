# Data versions, storage and reuse in Stratbox

**RESE-003 · 28 December 2026 · Research · Data positions, identity, retained evidence and selective recomputation**

**Two files can be identical and describe different releases. Two calculations can agree to every stored digit and depend on different evidence.** Both occurred in local experiments. A 143-byte register table represented two months. Two ways to calculate regional office density produced the same CSV and different retained revisions. In a third case an entire indicator disappeared from a workbook while the macroeconomic result still reported complete coverage. A useful answer to “can I reuse this?” has to name the consumer, the scope, the date and the evidence that will travel with the result.

The implementation examined is the public Stratbox core at `ba5fe9512f6d78f48f1302aa0f62aec7d4f9cb1c`. The 36 logical pairs were checked against the constructor and the standard catalog. Selected paths were then exercised with controlled inputs, including cold restarts in separate spaces. Of 1,202 selected local tests, 1,170 passed, 12 failed, five stopped during setup and 15 required separate publisher corpora. Section 13 separates those results from targeted experiments. Proposed rules below are research conclusions. They do not change current product behavior.

## Contents

1. **What can be claimed** — Distinguish the facts a result proves from the rights a consumer still needs.
2. **The 36 transitions** — Compare the logical matrix, defined alternatives, bound methods and actual entrance conditions.
3. **What a source can do** — Audit the denominators behind advertised capabilities and the values between positions.
4. **What survives conversion** — Test a DBF pair, a reviewed transcription and a statistical table against each other's requirements.
5. **How copying changes the answer** — Transfer a register, reopen it offline and compare the four storage choices.
6. **How to name a release** — Separate a publication, revision, receipt, build, selection and delivery.
7. **What was known at the time** — Compare a historical display, a frozen decision and a later reconstruction.
8. **How far a correction travels** — Vary the register issue, operands, reference edition and available inputs.
9. **How a calculation changes position** — Reconcile direct calculation, retained records, integrated facts and a product.
10. **How a book can lose an indicator** — Follow a zero, an omission and a mixed release through two publication paths.
11. **What to recompute** — Locate the earliest changed dependency and determine where work can stop.
12. **A model for new series** — Assign ownership, budget storage and decide when to reuse, rebuild or decline.
13. **How to check the findings** — Reproduce the census, controlled interventions and test selection.
14. **What to preserve and what to decide** — Separate stable conclusions, needed corrections and unresolved choices.
15. **External sources** — Scope the independent terminology used for versions, provenance, tabular descriptions and transport.

## 1. What can be claimed

### 1.1 Start with the next decision

Suppose a colleague hands over a table headed “November” and asks for the November report. Three reasonable requests follow. Show the best numbers available today for November. Reproduce the numbers a previous report actually printed. Estimate a forecast using only information available by the end of November. A current, fully checked table can answer the first request while being inadmissible for both others.

| ID | Claim | Smallest useful witness | What would defeat the inference |
|---|---|---|---|
| 1.1a | These are the bytes previously selected | Independently retained digest and length for the intended member, compared on read | Both the file and its only alleged digest were supplied together by an unverified party |
| 1.1b | These bytes belong to this issue and asset | Source identity, issue rule, member selection and witnessed acquisition or qualified admission | A stable URL, a filename date or identical content shared by two issues |
| 1.1c | This rendering preserves the requested structure | A named preservation contract, checks and loss report over exact parents | A valid CSV that omitted deleted physical rows or an unreviewed transcription |
| 1.1d | These rows express these observations | Admitted schema, interpretation method, native coordinates, value status and scope | A number read without scale, denominator, perimeter or missing-value convention |
| 1.1e | These observations support this comparison | Receipts for the required properties and reference editions over the requested population | A matching display label with different coverage or an unresolved territorial mapping |
| 1.1f | This was the information set at a cutoff | Dated evidence of availability, selection policy and sufficient retained history or a witnessed frozen selection | A retrospective file dated in the past, or an incomplete stream treated as complete |
| 1.1g | This was the delivered edition | Ordered membership, exact representations, decision and destination-specific confirmation where delivery is claimed | Successfully building a workbook or opening a download stream |

These are separate predicates. A publisher workbook can be excellent evidence of printed text and a poor source of comparable statistics. Retained statistics can support analysis after the original is gone while no longer supporting a new extraction. A delivery receipt can establish that an obsolete edition reached a destination. Its status as the current edition is another decision.

### 1.2 Five independent dimensions

| ID | Dimension | Question | Example |
|---|---|---|---|
| 1.2a | Logical position | What kind of assertion is being consumed or produced? | Received publication, anchored rendition, observations, integrated facts, product |
| 1.2b | Representation | Which decoder and loss contract apply? | DBF, UTF-8 CSV, canonical transcription, workbook, typed in-process value |
| 1.2c | Role in this operation | Which output fulfils the goal and which other outputs qualify it? | A primary table, an intermediate decoded sheet, supporting correspondence, evidence of preservation, diagnostic findings |
| 1.2d | Storage and lifetime | Who can resolve it, for how long and after which restart? | Borrowed staged material, returned value, loose file, managed reference, pinned group |
| 1.2e | Obligation | What must be returned, retained, published or confirmed together? | Preview rows, commit both members, expose a release, verify a destination write |

The names `primary`, `intermediate`, `supporting`, `evidence` and `diagnostic` describe use relative to a goal. They are useful for design even where the implementation only declares ports, dispositions and conditions. An intermediate may be deliberately retained. An evidence member can be compulsory. Diagnostics about one failed goal cannot authorize publishing the rest. The store's `role`, transition positions, and an output's contribution to a result answer different questions.

### 1.3 Evidence conventions

**Declared** means a definition, condition or test expectation can be inspected. **Observed** means execution on the identified local corpus or a controlled intervention. **Inference** identifies the limited generalization supported by those observations. **Proposed** describes behavior worth adopting. A local pass gives evidence for the exercised example. No claim below estimates the reliability of live publisher releases. Implementation locators below are relative to `src/stratbox/` unless they start with `tests/`.

### 1.4 Decisions supported by the evidence

| ID | Question | Finding and practical recommendation | Evidence |
|---|---|---|---|
| 1.4a | Can the planner promise every permitted step? | Ten of fourteen direct pairs appear as positioned alternatives. Check actual methods and consumption before making a promise. | Sections 2–3, full catalog |
| 1.4b | What should travel to another machine? | Send the smallest group that the receiving contract can verify. Include the manifest for full replay and distinguish it from a visible-file offer. | Sections 4–5, positive and negative transfers |
| 1.4c | Can a past forecast be reconstructed from today's records? | Only with evidence of availability at the requested time and sufficient selection history. One dated goal passed despite absent timestamps. | Sections 6–7, cutoffs and restart |
| 1.4d | Can integrated results become records again? | The density calculation already emits derived records from a snapshot. Restrict this to explicit, traceable derivations while preserving the prohibition on promoting a projection to native source data. | Section 9, two independent entrances |
| 1.4e | When is a report complete? | Fix the required set independently or explicitly disclose a dynamic denominator. A blank can remove an indicator before missing cells are counted. | Section 10, national cells and release controls |
| 1.4f | How much must be recalculated? | Trace the first changed dependency and stop when all remaining consumer claims are re-established. Numerical work, proof renewal and delivery can stop at different points. | Sections 8 and 11–12, controlled changes and proposed rules |

## 2. The 36 transitions

### 2.1 Read the columns independently

`shared/data/space/positions.py` gives six positions. E is `external`, O `originals`, T `readables`, R `records`, U `universe` and W `wiki`. T denotes a transcription in this notation. E is a logical boundary. A received publication may exist as O for the duration of a call even if no original is ever saved. W includes prepared product values as well as visible files.

In `actions/model/transitions.py`, a synthetic single-input, single-output definition for every pair admitted 14 direct, one discovery and five delivery cases. All six composed pairs and ten forbidden pairs were rejected as single transitions. A deliberately generic value port sufficed for this check. It tested the relation guard alone.

In the tables **D** counts unbound operation alternatives with both facets, **B** counts applicable catalog bindings of such alternatives, and **N** counts distinct target identifiers among B. A target can represent a feed, calculation or product. B counts multiple assets and cases, including alternatives for the same work. Optional ports and selected position sets participate. Zero means no matching entry in that query. The right column explains the additional check, a specific witness or the reason for absence. Names omit the common `operation.` prefix.

### 2.2 Direct pairs

| Pair | D | B | N | Operation cases and conditions for a successful use |
|---|---:|---:|---:|---|
| EO | 7 | 705 | 105 | `material.acquire`, `acquire_file`, `acquire_http`, `receive` in the material family and `series.acquire` by request, selection or transfers. Supply an allowed locator, file or closed transfer matching the asset. A registered remote method still needs permission and a usable response. |
| ET | 0 | 0 | 0 | Permitted as an entrance. In the tested provider route a transient source material precedes OT. Saving only T would meet a storage preference. It would still need source anchors, a suitable provider and any required review. No direct bound case was found. |
| ER | 0 | 0 | 0 | A structured external response could directly supply observations under an explicit interpreter. The FNS run retained only R while still reading source material. No directly positioned ER case proves an independent live-table reader. |
| OO | 2 | 276 | 105 | `originals.open.pinned` and `originals.retain.material`. Exact bytes, source claim and readable reference or authorized destination. Reopening does not establish remote freshness. |
| OT | 1 | 138 | 105 | `publication.transcribe`. Actual run needs a suitable local provider, a profile, source identity and admissible anchors. A draft can be returned with review pending. |
| OR | 9 | 216 | 98 | `series.extract_any`, `extract_archive`, `extract_document`, `extract_structured` and its CSV, DBF and JSON specializations, `extract_workbook`, `records.extract_group`, all material cases. Select issue, members and semantic method. The CSV specialization has zero material bindings. |
| TT | 2 | 276 | 105 | `readables.open` and `readables.retain`. Verify claim, canonical bytes, threshold and use. The bound managed path failed in the form 101 probe even for accepted input. |
| TR | 0 | 0 | 0 | A reviewed rendition would still need a series interpreter mapping anchors to a typed dataset with coverage. No such positioned alternative was found. Decoded workbook tables do not establish this route. |
| RR | 11 | 1095 | 117 | `calculate.formula`, observations `align`, `history`, `merge`, `standardise` and `validate`, plus records `encode.dataset`, `open.dataset`, `open.rows`, `retain.dataset` and `retain.group`. Require the exact row or dataset contract, operands, policy and permitted use. |
| RU | 1 | 0 | 0 | `universe.integrate` is generic. An actual model, qualified inputs, identifiers, coverage and scope are required. The office calculation admitted sources but refused a derived table as a replacement source. |
| RW | 8 | 58 | 14 | `marts.macro` and `marts.regional` are generic. Product `member`, `prepare`, `render.dataset` and `retain.dataset` bind to 14 targets each. Regional `admit_inputs` and `assemble` bind once each. Pin the expected scope and evaluate product eligibility separately. |
| UU | 2 | 0 | 0 | `universe.derive` and `universe.slice` use a model or query on an identified snapshot. Source qualification and cursor compatibility still matter. |
| UW | 0 | 0 | 0 | A managed density product consumes an integrated result through special preparation and publication. It works for a complete child snapshot. No general two-position UW case follows from this example. |
| WW | 7 | 85 | 14 | `product.build`, `render.view`, `retain.product`, `retain.reference`, `retain.view`, `regional_mart.retain_bundle` and `release.publish`. Enforce required members, rendition policy, predecessor and action-specific publication conditions. |

Ten of fourteen direct pairs appear as positioned alternatives. Eight have positive binding counts. These statements have different meanings. An unbound integration method can operate successfully. A transcription alternative can have 138 bindings and fail before acceptance. A result-only view of storage would count routes that the position index cannot see.

### 2.3 Composed pairs

| Pair | D / B / N | Candidate path | What has to be proved between the endpoints |
|---|---|---|---|
| EU | 0 / 0 / 0 | EO, OR, RU or a future ER, RU | The source claim must survive acquisition, observations must qualify for the model and the model must admit the selection. |
| EW | 0 / 0 / 0 | EO, OR, RW | The FNS route needs native dates, aligned coordinates and a product scope even when only the product is delivered. |
| OU | 0 / 0 / 0 | OR, RU | Extraction and model admission have separate failure modes. Availability of a workbook alone is insufficient. |
| OW | 0 / 0 / 0 | OR, possibly RR, then RW | Bank form observations and calculated records may succeed while rendering fails. |
| TU | 0 / 0 / 0 | TR, RU | Requires interpretation of the reviewed rendition. The first step lacks a demonstrated standard alternative. |
| TW | 0 / 0 / 0 | TR, RW | Same gap. Displaying a draft for review is a different task from issuing a statistical product. |

### 2.4 Discovery and delivery

| Pair | D / B / N | Boundary action | Evidence retained or needed |
|---|---|---|---|
| EE | 1 / 105 / 105 | `source.check` | An index, listing or locator may yield a selection and acquisition evidence. Discovery does not imply a verified body. |
| OE | 2 / 0 / 0 | `delivery.files` or `delivery.zip` | Close an original selection. Preserve publisher issue and member identity for replay. |
| TE | 2 / 0 / 0 | Same selection cases | Include claim, review decision where required and source anchors if verification is promised. A text export alone is weaker. |
| RE | 2 / 0 / 0 | Same selection cases | Offer one CSV for inspection or a qualified group for typed import. These are observably different offers. |
| UE | 2 / 0 / 0 | Same selection cases | Resolve a supported selection. A bounded query export proves only the chosen projection. A generic facet does not promise a portable database. |
| WE | 3 / 14 / 14 | Same selection cases plus `delivery.deliver` | A product delivery intent, a byte offer, completion of a transfer and acceptance at the destination are distinct events. |

The two generic selection cases recur in five rows. Adding the counts across rows double-counts cases. A ZIP collects members. The receiving contract still has to verify their authority.

### 2.5 Forbidden pairs and plausible lookalikes

All ten have D / B / N equal to 0 / 0 / 0 and failed the synthetic direct constructor. The exceptions below concern adjacent activities or a discrepancy in a specialized path.

| Pair | Tempting shortcut | Defensible treatment |
|---|---|---|
| TO | Promote a transcription to the source | Reacquire or recover the actual pinned publication. |
| RO | Recreate a publisher sheet from observations | Treat the exported reconstruction as a new representation with declared losses. |
| RT | Treat clean CSV as reviewed text | Retain row semantics. A transcription needs its own source claim and anchors. |
| UO | Export a database and call it the original | Preserve the query, snapshot and export identity. |
| UT | Regard a projection as source testimony | Preserve the integrated lineage and distinguish a later transcription of a new source. |
| UR | Substitute integrated facts for native records | The managed density path actually writes new derived R from U. Section 9 resolves the scope of this conflict and tests a return attempt. |
| WO | Recover a publication from a delivered book | Only an independently pinned embedded original can be recovered as such. |
| WT | Promote a report's narrative to an anchored source | A later, independently acquired publication starts another source history. |
| WR | Feed displayed values back as native observations | Reopen the pinned inputs. A separately contracted ingestion of a new publication requires a new origin. |
| WU | Make the reporting projection the integrated population | Return to the model's admitted inputs or an authenticated snapshot. Missing rows, rounding and display dates may be irreversible. |

## 3. What a source can do

### 3.1 Count at the right level

The standard instance contained 66 operations with 92 defined alternatives. Applying the standard bindings yielded 4,793 more entries on 74 alternatives of 50 operations, spanning 141 distinct targets. Those 4,885 entries are a search index. The domain series denominator is 98. There are also seven publication feeds, calculations and products. A publisher, an asset and a table can have different cardinalities. The placement catalog has 133 entries and five numbered routes. None of these counts is a substitute for the number of sources processed successfully.

| ID | Family | Series | HTTP acquisition | Any material extraction | Group extraction | Alignment | Standardisation | Open rows | Generic dataset opening | Series declaring record profiles |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3.1a | Bank of Russia | 65 | 65 | 65 | 0 | 65 | 40 | 65 | 65 | 53 |
| 3.1b | FNS | 2 | 2 | 2 | 0 | 2 | 2 | 2 | 2 | 2 |
| 3.1c | Ministry of Finance | 13 | 13 | 13 | 0 | 13 | 0 | 13 | 3 | 10 |
| 3.1d | Frank RG | 14 | 0 | 14 | 0 | 14 | 0 | 14 | 14 | 0 |
| 3.1e | Rosstat | 4 | 4 | 3 | 2 | 3 | 0 | 4 | 4 | 0 |
| 3.1f | Total distinct series in each query | 98 | 84 | 97 | 2 | 97 | 42 | 98 | 88 | 65 |

“Any material extraction” here means the literal `series.extract_any.material` query. Group extraction covers both `rosstat.population_municipalities` and `rosstat.population_operational`. The latter is missing from the first query. Together the two cover 98, with one overlap. The returned regional and municipal tables must remain associated with their particular parent and population edition. A missing table in a new issue cannot be patched silently with an old sibling.

The declared profile column counts series, while the registry contains twelve profile definitions, four for the Bank of Russia, six for FNS and two for the Ministry of Finance. In `records.open.dataset` there are 128 applicable bindings on 95 targets but only 55 bindings carrying a nonempty `record_profiles` collection, one each for 53 Bank of Russia series and two FNS series. A compatible externally supplied contract may still work. Empty advertised profiles are insufficient evidence of an automatic writer and inverse for that series.

The ten Ministry of Finance exceptions are annual, monthly and quarterly matrices for consolidated, federal annex 3 and subnational budgets, plus fund flows. Their `minfin.matrix` conventions include blank and dash handling. The generic inverse in `shared/data/space/statistical_csv.py:73–85` expects matching `statistical_csv` writer and inverse, explicit value status and required columns. Fiscal matrices have a dedicated route. Likewise, a local Frank RG input is a supported entrance even though the HTTP column is empty. A method for receiving a file and evidence of the file's actual period, origin and delivery remain separate.

### 3.2 Which pieces are invisible to the matrix

| ID | Positioned facets in the same alternative | Defined alternatives | Applicable bindings | Example or interpretation |
|---|---|---:|---:|---|
| 3.2a | Both | 54 | 2,968 | The alternatives seen in section 2 after deduplication |
| 3.2b | Input only | 14 | 30 | A DBF conversion consumes O and returns technical material. A comparison prepares operands and proof. |
| 3.2c | Output only | 14 | 1,358 | An extraction from decoded physical data or tables produces R. |
| 3.2d | Neither | 10 | 437 | Inventory assessment, restoration of DBF evidence and some processing controls |

Only 46 operations have a positioned pair at definition level, 38 at binding level. The remaining operations still do consequential work. For example, `calculate.ratio` consumes two R operands and returns an unpositioned dataset. `calculate.formula` exposes an R output. A caller that assumes every calculated value is already a reusable record skips the evidence for the formula, operands and resulting scope.

A concrete inconsistency occurs in `actions/scenarios/regional_mart/recipe.py:39–41`. The recipe passes `admit.snapshot` directly to `assemble.snapshot`. The annotations in `actions/operations/_transitions.py` assign W to the output of the first call and R to the input of the second. They even assign R to date and geography options. The program passes a selected input snapshot. This is a classification problem in the metadata, with no demonstrated reverse transformation of a report. A proposed correction is to type the admitted input set explicitly, keep control parameters outside positions and check every producer-consumer connection after binding.

### 3.3 Three questions after the relation check

1. **Is there a coherent method?** Intersect target, asset, date, format, reader, profile and requested effect on one alternative. An archive reader from one case and an unrelated table writer from another cannot make one supported operation.
2. **Can this request reach it?** Resolve required ports together, verify member availability, source and model identity, network policy, provider availability and destination rights. The transition index at `actions/catalog/transitions.py:105–113` returns an empty result for both `reachable` and `satisfied`. These require additional evidence from planning and execution.
3. **Did the result close?** Check the semantic assessment, selected coverage, coherent companions and required effects after execution. Retest the exact inputs at use. A reachable request can still lose an input, fail an independent control or obtain only a partial result.

**Proposed lifetime rule.** Ordinarily carry HTTP responses, archive member streams, physical DBF records, decoded sheets, temporary pivots, comparison operands and candidate views only until the last consumer finishes. They may be in memory, on a borrowed staging file or behind a bounded reader. Preserve evidence of member selection, interpretation, loss and scope before discarding them. Retain the intermediate itself when it is the requested result, the only reproducible input, or materially cheaper than a permitted and equivalent recovery. A prohibition on saving O does not eliminate the need to identify the transient bytes consumed.

## 4. What survives conversion

### 4.1 DBF to technical CSV

The form 101 probe supplied a two-row DBF with lexical codes `001` and `002`, tokens `0001.20` and `0002.30` and the second record marked deleted. In `actions/operations/technical/dbf/convert.py` the operation requires an explicit preservation policy. Its call exports CSV, preservation evidence, assessment and a summary. The declared coherent group comprises the first three. `dbf.export_csv` adds a different obligation covering two references, physical assessment, summary and receipts. The staged path in `sdk/space/execution/staged.py` checks distinct confirmed effects and member identities.

| ID | Observed policy and placement | CSV bytes | Evidence bytes | What a subsequent reader obtained |
|---|---|---:|---:|---|
| 4.1a | Include deleted, default placement | 35 | 1,604 | Two `StagedMaterialRef` values, zero effects. Both digests matched the buffered case. |
| 4.1b | Include deleted, buffered | 35 | 1,604 | Two `Material` values, zero effects. Restored lexical fields, ordinals 1 and 2, deletion flag on ordinal 2. |
| 4.1c | Exclude deleted, buffered | 23 | 1,605 | Conversion succeeded. Evidence still listed ordinal 2. Physical restoration failed with `dbf.table_invalid`. |

The operation description specifies an in-memory result. The default in `core/formats/tabular_export.py` can return staged references whose owner must stay alive. Absence of a durable write obligation is the reliable guarantee. A file containing the second row without its deletion evidence is particularly dangerous. Reading every line as active would change an analytical total even with perfect lexical preservation.

`core/formats/dbf_restore.py:15–80` binds both member digests, member name, issue, target, asset, publication and source identity. It checks encoding, field layout, physical order, counts, ordinals and deletion policy. This route limits CSV to 512 MiB, companion to 64 MiB, rows to five million, fields to 2,048 and cells to fifty million. The result is physical table evidence. It does not reconstruct every byte of the original DBF, the enclosing archive, a publication timestamp or statistical meaning.

In `sdk/space/acquisition/dbf.py`, `verify_edition` checks a complete cohort and compatible policy. `analytical_fit` applies a stronger condition. `technical_physical` restores the pairs. `technical_dataset` extracts tables, invokes the series interpretation and validates the result. That chain explains how useful analytical rows can survive loss of O without inventing a T stage.

### 4.2 Four meanings of “send me the CSV”

The offline `dbf_csv` run on an archive containing main and names tables retained four technical references and zero O, T or R references. The offers below were opened against that run. They establish membership, independently of any later recipient action.

| ID | Selected object | Offer mode | Members | Consequence |
|---|---|---|---:|---|
| 4.2a | One CSV reference | `exact` | 1 | Can inspect the displayed tokens. Deletion evidence is absent. |
| 4.2b | The same reference | `replay` | 4 | Both CSVs and both companions travel. The collection report is absent. |
| 4.2c | The run | `exact` | 2 | Both visible CSVs travel without companions. |
| 4.2d | The run | `replay` | 5 | The four technical members and `dbf_collection_report.json` travel together. |

The independent import test rejected a missing report and a missing companion, then imported the restored collection, reused four references offline and reported a separate orphan as unclaimed. Its last inventory assertion failed. Listing the technical role gave four entries, while the verified query gave zero total and zero ready. Import, named reuse and visibility through a filtered inventory therefore need separate acceptance checks.


A fresh conversion without any import reproduced that discrepancy. The requested series was `cbr.reporting_forms.f101`, the asset was `form-0409101`, and the technical members recorded `cbr.reporting_forms.publications` as target and publication. `sdk/space/access.py:157–206` allows a route-equivalent original but filters other roles on exact target equality before building candidates. This explains the empty candidate set. A narrowly qualified owner and asset match for shared technical material deserves testing against a second form. Relaxing target checks indiscriminately could admit a valid pair for the wrong form.

### 4.3 The reviewed transcription and the failed restart

Making a source easier to read covers two needs with different evidence. DBF preservation is mechanical and testable at the field level. A provider interpretation is a claim about source fragments. The implementation separates technical material and anchored renditions. That distinction should survive even if both files contain easily readable text.

In `shared/data/transcription.py` a claim ties source digest and length to target, asset, issue, profile, model, provider and confidence threshold. Blocks carry bounded, ordered, non-overlapping byte ranges. Gaps can remain. Valid ranges cannot prove the correctness of a reading or complete source coverage. The review identifies the exact canonical rendition and records a reviewer and decision. The string naming a reviewer alone supplies no independent proof of who performed the review.

**Observed positive and negative controls.** A local fixture transcribed the form archive with confidence 9,400 against 9,500. Block zero was below the threshold. Pure verification reported pending, then accepted with a matching review. A changed issue, foreign digest, appended byte and out-of-range block were rejected. Inspecting a rejected review is allowed in the low-level check. Retention requires acceptance. Two named goals shared one provider call and produced equal drafts.

| ID | Boundary tested | Actual outcome on the baseline | What it isolates |
|---|---|---|---|
| 4.3a | `DataSpace.retain_readable` with no review and with an accepted review | Both raised `acceptance.coherent_outputs_missing` | Execution stopped before the managed decision on review status. |
| 4.3b | Named `build` of the reviewed draft | Goal failed, no accepted group or stored rendition. Looking up `group` raised `KeyError`. | The missing port was a consequence. |
| 4.3c | Direct command and wrapping operation, same valid bytes without target binding | Each succeeded with empty parameters and with `use=retention`. The unbound operation also accepted the asset parameter. | Canonical decoding and acceptance can succeed for these bytes. |
| 4.3d | Bind either call to the form target with otherwise empty parameters | Command failed with `parameter.unknown`. Operation added two coherence findings. | Binding alone sufficed to trigger failure. |
| 4.3e | Storage-only experiment with already checked outputs supplied to the internal publisher | A fresh space read the retained bytes without a provider. Public `open_readable` failed again. | Durable byte recovery was working. This control bypassed the failed entrance and cannot count as a public success. |
| 4.3f | Isolated copy of the source tree, add `source_id` to the command's parameter declaration alongside `use` | All four anchored tests passed, including provider-free reopen. Baseline had two passes and two failures. | Strong evidence of a contract mismatch. Ownership of the injected identity still requires a design decision. |

The trace ran through `sdk/space/acquisition/transcription.py:24–77`, `actions/preparation/binding.py:115–126`, `core/execution/runner/invocation.py:21–24,93` and `actions/model/parameters.py:104–110`. At the final parameter check the supplied key set was `{source_id}` and the declared set was `{use}`. The retention guard added in change `cb7431a` supplied a nonempty parameter contract. The runner rechecks such contracts. These facts explain the failure without assigning intent to the change.

**Proposed correction.** Give the framework one explicit rule for binding-owned context versus user parameters. Validate that rule at catalog construction and test bound and unbound invocation, accepted and refused review, cold reopen and a hostile caller-supplied identity. Preserve the acceptance guard. Report the first failing command next to any missing output group. Merely making the group optional would hide the defect.

### 4.4 Statistical groups and deliberate substitutions

The general statistical writer in `shared/data/space/statistical_csv.py:121–284` checks profile kind and key, selection, eligible purpose in both profile and coverage, required controls, evidence, formula and projected roles. It stores a table digest, column order, type runs or wide-table instructions, row count, profile identity, basis, source and projected identities, coverage, loss policy and losses. Group verification first binds the descriptor to its identity, then verifies table bytes and reconstructs under the requested profile and use. A lossy projection can establish its declared projection. It cannot restore discarded distinctions.

| ID | Substitution tried | Observed refusal | Scope of the result |
|---|---|---|---|
| 4.4a | Technical CSV reference as a transcription | `space.transcription_required` | Role and schema matter. |
| 4.4b | Capture a DBF-marked CSV as a readable | `space.dbf_is_technical` | A renamed storage role cannot grant review authority. |
| 4.4c | Technical reference as records | `records.pin_mismatch` | Technical membership is insufficient for this reader. |
| 4.4d | Feed technical CSV to the FNS R4 wide interpreter | `statistics.profile_invalid` | Shape and subject matter also matter outside the store. |
| 4.4e | Replace the DBF companion with an anchored rendition under the original pair claim | `dbf.table_invalid`, cause `dbf.member_identity` | Exact member binding fails before structural interpretation. |
| 4.4f | Supply only a CSV body to the typed opening operation | `invocation.input_required` | Material alone leaves required ports unresolved. |
| 4.4g | Request universe use of the transferred FNS group | `records.ineligible_use` | Valid source use does not grant every downstream use. |

**Inference.** The cheap first check should identify the exact family, member set and basis. Then run its inverse and purpose checks. A successful format sniff, a directory name or a successful review answers only part of that sequence.

## 5. How copying changes the answer

### 5.1 A transfer with the source unavailable

A named offline `fns.sme` goal retained only R3 records for 10 November 2026 from `complete_sme()`. Space A registered one file and no original. Offering its reference returned a single CSV. Offering `result.selection(('r','group'))` returned a 533-byte CSV and a 27,374-byte descriptor envelope for 44 statistical rows. The group offer materialized the sidecar through `sdk/space/results/membership.py`. A borrowed in-session payload expires when its owner closes, so freeze the required bytes while the lease is live. It need not appear as a second visible source file in A.

A separate empty space B had only the copied bytes. The old reference failed as unconfirmed, and the old local snapshot ID raised `KeyError`. Registering the bare table through `capture` preserved every byte. The resulting reference failed eligibility and typed opening raised `records.basis_required`.

Joining the decoded sidecar to the CSV under `data`, checking `verify_group` with the R3 profile and exact selection, then using `retain_records(group=...)` succeeded. The new reference had the same textual key, table digest and group identity as the first, but a different space identity. After closing and reopening B with creation disabled and networking off, `open_records` recovered the same dataset identity. B contained zero originals. The receiving space could establish the transferred dataset under the admitted interpretation. It could not prove the sender's history, reconstruct the publisher archive or infer additional permissions.

The descriptor envelope was about 51 times the CSV size in this small example. This ratio reflects a wide, compact table and a detailed basis. It is not a scaling law. Measure total bytes per release, including descriptors, companions, retained content, indexes and duplicate visible projections. Compress or share repeated definitions only when the exact immutable dependencies remain resolvable at the destination.

### 5.2 Four storage choices

| ID | Available evidence | What remains demonstrable | What requires more | Suitable task |
|---|---|---|---|---|
| 5.2a | One loose file | Present bytes, parseable structure and literal tokens. Equality to an independent pin if available. | Context, authoritative issue, missing rows, prior use and delivery. A domain inverse can establish a narrower claim. | Inspect or explicitly import. |
| 5.2b | Qualified group | Declared membership, internal consistency, profile, selected scope, known losses and the inverse's permitted claims. | Trust in origin, omitted material, supersession, first availability and the sender's accepted choices. | Reuse offline in a compatible space. |
| 5.2c | Managed space with history | Confirmed references, retained appearances, builds, receipts and recoverable earlier bytes within retention. | Events never observed or pruned, independent publisher order and the actual selection of a past run if unrecorded. | Resolve competing releases, repair a projection and answer change questions. |
| 5.2d | Frozen set of inputs | Exact membership and attached selection evidence. A self-contained set can also carry bytes. | Completeness of the candidate universe, decision policy, code and environment, effects or lost external objects unless separately included. | Recompute a report or replay a recorded decision. |

The fourth choice is independent of the third. A space can retain twenty versions without recording which three a particular report used. A packed input set can reproduce that report after the space has disappeared while saying nothing about the other seventeen.


### 5.3 When the bare file is enough

The receiving contract determines the answer. In `tests/integration/space/test_fiscal_goals.py` the declared detached route uses a canonical directory, target-specific filename, issue, matrix inverse, metric and selected period. The expected expenditure for February 2011 is 11. This is a useful counterexample to a universal sidecar requirement. Even here the path, declared schema and question are inputs. It cannot establish when those bytes first entered an organization.

There is also a separate source-observation path. `sdk/space/acquisition/writer.py:21–38` fingerprints the source, asset, source profile, lifecycle, writer, interpretation methods, settings, semantic rules and parameters, excluding listing and acquisition commands. `sdk/space/acquisition/records.py:54–71` requires the right schema, table digest, dataset identity and reconstruction basis, suitable coverage and matching method for ordinary source reuse. A narrowly named fiscal partial-grid exception exists. Forms and period selections require their own treatment. Testing one predicate across all CSV families would create both false refusals and false confidence.

### 5.4 Recovery options after loss

| ID | Loss | What can be recovered | What the recovery cannot establish by itself |
|---|---|---|---|
| 5.4a | Named copy missing, managed object and membership intact | Rematerialize the exact member, verify bytes and preserve identity | That a previous user actually received it |
| 5.4b | Named copy modified | Isolate the discrepancy and read the confirmed object through an authorized historical path where available | Authority to overwrite the changed file or treat it as a new release |
| 5.4c | CSV or descriptor lost, exact O and methods retained | Re-extract the native table and reconstruct the descriptor if all selection, rule and reference inputs are fixed | Equality to the old output without a surviving identity, its review, or its delivery |
| 5.4d | O lost, complete technical pair or qualified R survives | Reopen within the inverse's scope. Recompute eligible downstream products. | Reparse omitted sheets, inspect unrecorded layout, change the acquisition boundary or prove the old publication was complete |
| 5.4e | Provider unavailable, accepted T and its evidence survive | Recheck a retained rendition without generation in the intended contract, demonstrated in the isolated correction only | Renew a review against different bytes or recover missing source regions |
| 5.4f | Earlier revisions and sightings lost | Evaluate a surviving pin or current table within its own evidence | Prove absence of alternatives, derive first availability or reproduce an unrecorded historical choice |

A later download from the same address supplies a new observation. Matching an independently retained old digest recovers those bytes. It does not backdate the download. Rerunning an interpreter establishes a new calculation under the supplied rules. To assert equality to the previous result one needs the prior pin or another independent comparison.

## 6. How to name a release

### 6.1 Identities that must remain distinct

A release has at least two owners here. A publisher issues source material. Stratbox can issue a product assembled from several such materials. Between them are local observations, extractions and decisions. W3C Data on the Web Best Practices 7 and 8 distinguish identifying a version from providing its history [S1]. PROV-DM treats revision as a specific form of derivation [S2]. This supports reserving “revision” for an identified relationship. It leaves the business boundaries to each source.

The following is a **proposed logical key design**. It specifies information that must be resolvable. Fields may be embedded, inherited from an immutable parent or referenced through a retained catalog. These tuples describe meaning, without prescribing a physical schema or claiming one current identifier already covers every row.

| ID | Entity | Identify by | Distinction that must survive |
|---|---|---|---|
| 6.1a | Publication stream | Publisher, publication or feed, asset and native issue rule | One archive can supply several series. One source series may consume multiple assets. |
| 6.1b | Issue | Stream and exact native occurrence token with precision, timezone and partition rule where relevant | March and April may contain identical bytes. A rolling locator alone names neither. |
| 6.1c | Source revision | Issue, revision scope, qualified publisher token if available, exact carrier or closed member manifest and provenance | A changed body under the same token is a candidate correction. An unexplained conflict remains unresolved. |
| 6.1d | Observation or receipt | Revision, acquisition channel, observation or receipt time with precision, local sequence and evidence | A previously seen revision can reappear. Receipt order need not follow publisher order. |
| 6.1e | Physical object | Exact digest and length for each byte sequence, plus membership for a set | Storage deduplication can span issues without merging them. |
| 6.1f | Interpretation or build | Exact parents, selected members, method and effective parameters, input contract, output profile, scope and material dependencies | Same source interpreted differently, or a new interpretation yielding identical rows |
| 6.1g | Observation and qualified use | Native grain, metric, entity, period, perimeter, unit, status, value, evidence and applicable property decisions | Published zero, absent value, suppressed value and calculated zero remain distinct. |
| 6.1h | Input selection | Ordered membership, intended scope, completeness expectation, policy, cutoff and decision evidence | Same rows picked from different candidate sets may support different claims. |
| 6.1i | Product and rendition | Product slot and scope, membership requirements, content and evidence, then format, renderer, style and exact file identities | An unchanged calculation may have a new workbook edition. |
| 6.1j | Publication and delivery | Transition, predecessor and reason, selected product edition, destination, effect identity and confirmation | Publishing once and delivering twice are separate facts. |

A durable foreign identifier should include its issuing scope and kind. Preserve the source issue as a structured value even if a directory uses a safe abbreviation. In `shared/data/space/occurrences.py` rolling, capture, native, delivery and calendar partitions follow different rules. Offset-bearing capture times convert to UTC for placement. A source may keep a local calendar at the same time. Neither partition text nor filesystem modification time defines the business date.

### 6.2 What the current store actually guarantees

`core/storage/space/store.py:62–85,392–506` uses local revision labels such as `r000001`, builds such as `b000001` and wiki editions such as `e000001`. A confirmed member is resolved in a specific space. Publication intent incorporates role, prefix, added members and byte identities, source, applicable basis and parent key. Originals omit the build basis. Named originals and rolling issues have special handling. Arbitrary metadata outside this identity does not automatically invalidate work. A material method dependency buried only in a note may therefore be missed.

The catalog reserves membership and finishes publication under its local writer model. Pending reservations and public projections have different visibility. An interrupted projection can be completed from retained bytes. The local guarantee should not be extended to independent stores, consumers watching a directory in mid-copy or remote destinations without separate evidence.

| ID | Exercised control in `tests/integration/space/test_store.py` | Observed implication |
|---|---|---|
| 6.2a | One prefix, changed original, then first original again. Build twice from the first source with different bases. | Different source bytes get another revision. Returning to the first recovers its reference. The second basis produces another build under that parent. |
| 6.2b | Same rolling workbook bytes for 1 March and 1 April 2026 | Same content digest, different revision addresses. Looking up March again recovers March. |
| 6.2c | A at t1, A at t2, B at t3, A at t4, renamed A at t5 | Two stored originals. A has sightings at t1, t4 and t5, sequences 1, 3 and 4. Consecutive duplicates can coalesce. |
| 6.2d | Pin B and its build, redeliver A, later add a newer issue and restart | Ordinary resolution within the older issue follows redelivery. The pin still resolves B. The overall newer issue remains selected. |
| 6.2e | Omit a named projection, change a copy, interrupt publication or redeliver only a subset | Repair, conflict, recovery and a new source occurrence have distinct tests. Re-extracting a subset need not advance the carrier's delivery order. |

A local revision number consequently cannot stand in for “the newest release according to the publisher”. A sighting log that coalesces duplicates also cannot serve as a count of network calls.

### 6.3 A selection can be weaker or stronger than its name

`SpaceStore.snapshot` verifies references, deduplicates by key in insertion order and records membership, metadata, layout and space identity. Swapping different members changes the ordered set. Repeating one member does not encode two operand roles. Preserve role-to-member assignments separately when the same object serves twice. A moved intact space and an unrelated new space with the same relative paths have different resolution properties.

In `commit_record_group` an exact repeated basis must agree on group identity. A competing generation, unavailable previous generation, changed denominator, loss of prior completeness or removal of previous controls can prevent replacement. In `publish_record_snapshot` the candidate and accepted pointers advance together only for a complete candidate. A partial candidate can coexist with the prior accepted pointer. These are scoped safeguards. They do not prove that the declared expected set was correct.

A record selection, an integrated snapshot and the economic marts' packed input snapshot have different portability. The first references a space, the second binds a model and facts, and the third can carry the actual input bytes. A consumer should ask what resolves the members, whether that resolver travels and which evidence it verifies.

## 7. What was known at the time

### 7.1 Dates answer different questions

| ID | Coordinate | Selection it can support | Limit |
|---|---|---|---|
| 7.1a | Period or instant of the observation | Which economy, balance or interval does a row describe? | May end before publication. |
| 7.1b | Issue key and revision | Which release claims this observation? | May contain multiple prior periods and later corrections. |
| 7.1c | Comparison coordinate and display label | Which observations can appear together? What should a user see? | Neither dates the arrival of the observation. |
| 7.1d | Publisher release time | Which releases are evidenced as public by a cutoff? | Precision and revision scope must support the requested cutoff. |
| 7.1e | First witnessed local availability | Could this environment have used this revision? | An imported last-modified date is weak evidence. Later discovery cannot establish earlier local possession. |
| 7.1f | Knowledge stream and decision sequence | What had the system admitted when the decision was made? | A cut in one stream has no automatic ordering against another stream. |
| 7.1g | Product publication and receipt time | Which result had been issued or delivered? | A product can remain available after its sources have been superseded. |

The file-delivered Frank RG fixture in `tests/domains_target/frank_rg/test_runtime_routes.py` used an exact workbook identity and explicit table rules with HTTP forbidden. Its text token became the exact decimal `10.1234567890123456789012345`. The observation period was 30 April 2026 and the issue was 1 May. A local file is a valid acquisition channel. Period, issue and evidence of receipt still need separate fields.

### 7.2 A controlled forecast counterexample

**Observed.** Create the R3 group of section 5 in a fresh space on 28 December. Its issue was 10 November 2026. The retained reference carried none of the top-level `known_at`, `observed_at`, `published_at`, `published_on` or `received_at` stamps. Close the space. With `read_from=('records',)` and offline networking, request the same target, issue and profile.

| ID | Requested cutoff in UTC | Outcome | Defensible reading |
|---|---|---|---|
| 7.2a | None | Succeeded, dataset accepted | Current local replay is possible. |
| 7.2b | 9 November 2026 at 00:00 | Failed, dataset unaccepted | The dated issue is still in the future. |
| 7.2c | 11 November 2026 at 00:00 | Succeeded, dataset accepted | The issue date passed the filter. This experiment supplies no evidence of local possession by that date. |

The result in 7.2c does not show that the real publisher released the table late. It shows that the request can succeed in the absence of the relevant dated evidence. `shared/data/space/occurrences.py:after_cutoff` only rejects demonstrably future periods. `sdk/space/planning/named.py:39–63,123–138` uses `_eligible_at` for this dated demand. It checks stamps when present and otherwise admits the candidate. A table-specific or rolling demand can use `_local_at`, which falls back to a receipt and rejects absent evidence. The Bank of Russia worksheet control explicitly compares a local receipt with one second before it.

There is a second, stronger facility. `shared/data/history/policy.py` and `tests/core_target/test_temporal_revision_selection.py` distinguish explicit order, latest qualified revision, as published, as locally known and exact pins. The exercised cases separate the following decisions.

1. With publisher orders 1 and 2, acquiring order 1 later does not displace order 2 under qualified latest. Equal values still leave a selected revision and an alternative.
2. With knowledge sequences 5 and 15 and a cut at 10, the earlier candidate wins. Another stream, an unclosed history or a positive retained floor prevents that historical claim under the tested policy.
3. A date-only publication can support a suitable daily cutoff. It cannot settle an intraday boundary requiring more precision.
4. A whole-issue replacement containing A after a former A+B leaves B missing. Separately authorized asset-level selection can retain B. These are different source contracts.
5. Exact pinned replay can name the earlier revision even after later observations. Unknown chronology gives no qualified latest ordering.

### 7.3 Proposed policy for reports and forecasts

For **restated history**, resolve the best eligible revision for each required coordinate under today's explicit policy. For **an exact past run**, prefer its saved membership and process evidence, preserving any gaps and recorded qualifications. For **a simulated historical forecast**, require evidence that each source revision, reference edition, training feature and method input was knowable under the chosen public or local cutoff. Freeze the evaluation target separately so that later outcome revisions cannot leak into training.

A pin proves what was chosen. To prove that the choice represented everything available then, also retain the candidate denominator, observation coverage, policy and any exclusions. Distinguish “unknown availability”, “known too late”, “available but excluded”, “selected”, and “selected but no longer retrievable”. If a forecast asks for historical availability and only the period is known, return an explicit gap or offer a separately named retrospective run. Recording a flag named `known_at` on a successful request is not sufficient.

## 8. How far a correction travels

### 8.1 A register can change meaning without changing bytes

In the R4 experiment `read_wide` interpreted the same undated 143 bytes under two source issues. A third interpretation used the first issue with two compensating changes. `encode_group` used the actual coverage scope, and `subtotal` calculated M02 from three operands. Identity prefixes below are for comparison only. Reproduction requires the full identities.

| ID | Input issue and change | Edition prefix | Native dataset | Group | Derived dataset | M02 |
|---|---|---|---|---|---|---:|
| 8.1a | 10 Nov, original | `ecace19ae3db` | `7a6202f8982d` | `0866125a40c4` | `4e90dd0d6615` | 13,172 |
| 8.1b | 10 Dec, identical bytes | `ecace19ae3db` | `61e940ae683f` | `09c7d3e92bd1` | `daa9d5338e1d` | 13,172 |
| 8.1c | 10 Nov, 13,169 and 2 changed to 13,168 and 3 | `a30e4f3f291f` | `b0b01e08ffee` | `4b16c11e7f3d` | `1f88c828808e` | 13,172 |

Substituting the November bytes into the intact December group verified as December. The bytes are identical and the context is supplied by the descriptor. Substituting just the December descriptor under the old identity failed with `records.group_identity_mismatch`. The corrected November bytes under the old descriptor failed with `records.pin_mismatch`. Verification can establish agreement with a context. It cannot independently establish whether a sender attributed identical undated bytes to the correct month.

Arithmetic provides a separate oracle. Both 13,169 + 2 + 1 and 13,168 + 3 + 1 equal 13,172. A product displaying only M02 might reuse an unchanged rendering after its basis has been requalified. A panel including M04 must reflect the changed operand. A consumer of parent links needs new evidence in both cases. Calling the entire month unchanged because the subtotal matches would miss the correction.

The FNS rules in `domains/fns/calculations/register_subtotals.py` and `tests/integration/space/fns/test_calculated_records.py` also distinguish an available published R5 total from a derived R4 total. Missing and protected tokens cannot silently turn into reconstructed published values. Three real zero operands can yield zero. The same displayed number may require either a reference to a publisher cell or three parent references and a calculation definition.

### 8.2 A reference revision without a value change

Evaluate the original R4 data, then evaluate the qualified result with only the alignment reference identifier changed to `other-edition`. All rows and additions remained equal. Two of eight property receipts changed, `territory` and `comparable`. The dataset identity changed. The experiment perturbs a dependency identifier. It does not simulate a real territorial merger or prove that unchanged mappings are always safe.

The useful stopping point is property-specific. Preserve the native extraction. Recheck territory and all decisions relying on it, including comparability. If the mapping and population are proven equal for the used coordinates, keep the numbers and bind fresh decisions. If a boundary split changes membership, recompute affected aggregates and denominators. A display-only renaming can stop at labels only if it cannot affect matching, deduplication, ordering or inclusion. Keep the prior reference edition for historical selections.

### 8.3 Two paths through the registers

The observations below use two separate fixture families. The first checks the interpretation and regional matrix. The second checks acquisition, reuse and partial failure. Matching one panel's bytes does not establish that the fixtures share the same publication history.

| ID | Control | What is compared | Consequence |
|---|---|---|---|
| 8.3a | `test_regional_parity.py`, direct R2 and R4, then named goals | Legal Y2 is 243 on 1 December, SME M04 is 13,169 on 10 November. The common comparison boundary is 1 December. Direct and named panels agree. | A common coordinate preserves distinct native dates. The bundle can be delivered with no managed O, R or W retained. |
| 8.3b | Same source pair, regional matrix and separate typed restart | Matrix cells display 30 November and preserve native dates and evidence references. The retained R4 table opens without O. | Presentation time and source time remain distinct during replay. |
| 8.3c | `test_goal_matrix.py`, five goals | Two index reads, two assets, two extractions. Two alignments, a panel and a ZIP share the work. Cold default retains one record group. | Shared acquisition saves physical work. It does not merge goal-specific scopes. |
| 8.3d | Also retain the legal group, then reopen offline | Two records opens, zero admitted fetches, original reads or extractions. Same panel bytes. | Cold retention must include the inputs that the warm request actually needs. |
| 8.3e | Replace the legal asset with invalid workbook bytes | The legal result fails or blocks. The dependent panel and package are blocked. SME group and micro dataset remain accepted. | Fail only dependents. Do not construct an apparently complete release from the surviving subset. |
| 8.3f | Three single demands versus one combined demand | Equal facts with counts of index, asset and extraction calls falling from three each to two each. | Share the source work while preserving separate selection and evidence. |

The calendar rule belongs to `domains/fns/common/calendars.py`. Its transferable part is the distinction between source, comparison and display coordinates. Applying the same tenth-day convention to office captures or fiscal flows would misstate their observation bases.


### 8.4 Where equivalence stops

The unmodified test behind 8.3f fails before any data is read. It reuses two goals normalized by a broader request. Their explicit read sets still include records and originals. The new request permits only external input. `actions/preparation/goals.py:203–216` enforces that a goal stay inside the request's policy. The comparison in 8.3f is an independent replay with the same fact checks after resetting each goal's `read_from` to inherit the external-only policy. This is a fixture correction in the experiment. It is not a pass of the original test. The five-goal run, offline replay, asset failure and regional parity tests passed unchanged.

A second control took a narrower regional selection and asked for broader reuse. The named preparation path in `tests/integration/space/fns/test_scope_preparation.py` accepts a matching narrow goal and rejects an unsupported broader one. This matters when an input is “present” but only a few regions or measures were kept. Coverage is a relationship to the new request. An exact identity for a partial table does not prove complete coverage for its parent series.

## 9. How a calculation changes position

### 9.1 A common denominator for two physical paths

The controlled example in `tests/integration/space/test_universe_transitions.py:184–291` uses three office categories with ten units each and a synthetic population of 501 for the Republic of Adygea on 1 January 2024. The year, subject and territorial perimeter must match. These fixture values are deliberately small. They say nothing about actual office density.

One call to `stationary_offices_per_100k` consumed office and population tables. Another used a primary snapshot built with `density_model`. An independent check is 30 × 100,000 / 501 = 5,988.023952095808… offices per 100,000 persons. The two calls agreed on the scope and value. The integrated row carried four parent fact IDs. The dataset identities differed. Changing just the requested perimeter to `other` failed both record builds, each with zero retained references and zero output rows. No missing value became a zero.

| ID | Route exercised | Result | What equality does and does not cover |
|---|---|---|---|
| 9.1a | Two R inputs to derived R | One six-column CSV, parent references frozen through `inputs` | The method and comparison still need the exact two source tables for a fresh calculation. |
| 9.1b | Primary U snapshot to derived R | Identical CSV bytes and visible path, different basis and keys ending in revision 1 and 2, both first builds | `basis_snapshot` replaces the direct parent list. Both saved rows reopened identically after restart. |
| 9.1c | Direct calculation to W, then each retained R to W | The three CSVs shared digest prefix `a9c8525c5beeaf`. Direct and retained content identities differed. | Compare display values and underlying assertions separately. A common file digest cannot select a derivation. |
| 9.1d | Complete derived U child to W | Same economic value, extra `fact_id` and `snapshot_id` columns. Byte identity differed. | A projection to common business columns can agree even when whole-file equality is false. |
| 9.1e | Primary U directly to this W | `space.complete_density_derivation_required` | The product requires a complete derived child. The primary snapshot contains its inputs. |
| 9.1f | Derived R from 9.1b supplied alone to the original integration model | `qualification.authority_required` | This attempted substitution failed. It does not prove that every possible feedback path is closed. |

The primary snapshot and the child serve different purposes. `sdk/space/derivations.py:85–176` requalifies the comparison, checks expected and matched coordinates, gaps, values and parent links, and binds the derivation to the model, dictionaries, mappings and parent. A change to `formula_revision=2` produced a new snapshot with the same value in the experiment. The parameter enters the basis while the implemented calculation still identifies `density/1`. Changing a parameter label tests identity sensitivity. It does not demonstrate a second scientific formula. A deliberately altered result of 999, changed scope and changed parent evidence are separate rejection controls.

A stored U projection also has its own identity requirements. In `test_snapshot_only_export`, a later integration with value 19 leaves an earlier scoped projection at 7. A wrong scope, wrong pin or unsupported column fails. Paging is bound to the query. A CSV containing only entity and value cannot recover unselected facts or the original query from those columns.

### 9.2 Resolve the apparent reverse edge

The matrix forbids UR. The managed entrance in `sdk/space/api.py` and `sdk/space/execution/operations.py` accepts a snapshot for the calculation and allows retained records. `sdk/space/execution/density.py:61–92` writes `kind=derived` and records a snapshot basis when direct inputs are absent. Therefore both descriptions are meaningful under different definitions of “transition”. Under a literal type-to-type ban the specialized writer is an exception. Under a rule against claiming original source authority it is an admissible new derivation. Calling it merely an export would lose the calculation and its conditions.

**Proposed decision.** Keep the prohibition on recovering native R by projection from U. Describe an explicit calculation that consumes qualified facts and originates a new derived R. Keep simple query export under delivery. If the matrix is to describe every physical input-output pair, it needs a conditional UR entry restricted to named derivations. If the matrix describes source progression only, publish a separate derivation rule and require the planner to expose it. The current unqualified wording cannot describe both the demonstrated path and the intended restriction.

The same records directory can serve both kinds when the contract carries the distinction. Require the exact parent snapshot and selected facts, formula identity and effective parameters, requested scope, coverage, loss policy and purpose. A later model may deliberately accept such a derived indicator under its own rule. It must not count it as an additional independent observation of the original operands. Check lineage on immutable instance IDs and reject self-dependence, circular definitions and duplicate provenance where independence is required.

For density, `_basis` on the saved CSV uses record schema, comparison scope, input evidence, table digest and row count. The writer does not explicitly name a separate formula revision in that tuple. A constant-output method change deserves a test that varies only the method and inspects the retained basis. The integrated child and retained record paths should make the same scientific dependency resolvable even when their storage keys differ.

### 9.3 Population and coupled restoration as stress cases

An operational population fixture with an issue in the request but absent from the source material failed at input validation with `source.issue_conflict`. Repeating the invocation with `issue_id=2025` on the material succeeded. The mapping evidence held two entries and retained text code `00000000002`, system `TERSON-MO` and date 1 January 2025. Neither the code nor `row_id` appeared in the compact municipal CSV. The intended split between compact presentation and mapping evidence therefore worked once the input contract was met. A copied compact table alone cannot supply that mapping proof.

For SORS, a linked restoration calculation, the unit of recovery may be larger than one cell. The state and command checks in `tests/domains_target/sors` distinguish scientific state from rebuilding a derived cache, test resumption at the same next action, reject incomplete deterministic state and distinguish a pass limit from a proved fixed point. The external snapshot parity checks were skipped. A defensible invalidation unit is the affected connected set of constraints unless narrower independence has been demonstrated. A series-by-series cache key would miss coupled revisions.

## 10. How a book can lose an indicator

### 10.1 Pin the input once

The economic marts entrance in `sdk/economic_marts.py:23–109` accepts explicitly selected files or qualified space references. The former reads CSV bytes and checks any supplied digest. The latter can additionally check reference evidence, including a recorded `known_at` where present. Both require supplied availability. `actions/products/economic_marts/snapshot.py:66–132` validates the time horizon, paths, permitted schema, member identity, issue and revision consistency. Checking a supplied date against the allowed interval cannot independently prove that date.

A one-table experiment used `records/legal.csv`, `fns.1yur`, `regional-archive.v1`, issue 1 January 2020, availability 2 January, through December 2019, evaluated on 1 February 2020. The whole source consisted of the header and a single national row. It was designed to exercise the smallest national projection. It deliberately omits the material needed for a complete regional release.

| ID | Change from the first input | Snapshot prefix or result | Implication |
|---|---|---|---|
| 10.1a | None, with a reported zero | `e79b851904272e82` | Baseline selection |
| 10.1b | Same bytes at `copy.csv` | `349ec251990f0b2b` | Path participates in this manifest. A new pin alone cannot establish changed economics. |
| 10.1c | Move availability from 2 to 3 January | `3f6b3710e2485dc3` | Temporal evidence is an input. |
| 10.1d | Move evaluation from 1 to 2 February | `35a3fda1cc175da3` | Evaluation scope is an input. |
| 10.1e | Pack and unpack the first selection | `e79b851904272e82` | The selected identity survives this transfer. |
| 10.1f | Replace the zero by a blank at the original path | `5bf83e4c4a1b6616` on a new pin. Supplying the old digest failed. | The address cannot identify the revision. |
| 10.1g | Availability before the issue or after the cutoff, or two competing releases | Refused | The manifest constrains the selection independently of the files present. |

The file was removed before building the two editions. Both sealed sets remained usable. This is a material difference from a pin that refers only to objects left elsewhere.

### 10.2 Compare the cascade with the standalone macro scenario

The source contained 500 for legal entities still active and either zero or a missing value for entities liquidated in bankruptcy. The comparison used `build_marts(pins)` and `build_marts(pins, scenario='macro')` for each set, reopened the XLSX with a separate reader and inspected both audit and layout.

| ID | Input | Month sheet, column E | Country exclusion | Macro complete | Standalone versus cascade |
|---|---|---|---|---|---|
| 10.2a | Reported zero | E8 = 500, E9 = 0 | Neither selected indicator excluded | True | Identical workbook bytes |
| 10.2b | Blank | E8 = 500, second indicator absent from the layout | `no_country_value` | True | Identical workbook bytes |

All three regional workbook digests changed between these two sets. That is a file-level observation. It does not show that every sheet or displayed number changed. The relevant macro assertion was established independently at the cell and indicator-key level.

`actions/products/economic_marts/runtime.py:34–53` consumes matching regional evidence or, in standalone mode, produces country evidence without rendering the regional books. `country.py:148` checks source path, issue, digest and coverage of the selected inputs. It builds the visible union over frequencies. Indicators with no eligible numeric country value on any applicable axis go to exclusions. `runtime._edition` then counts missing cells within the retained coverage, together with rejected and unresolved inputs. This explains how the denominator could shrink while completeness remained true. An isolated blank in a longer series with other values can behave differently.

**Proposed reporting rule.** Present at least three quantities side by side. How many indicators were required independently of what arrived? How many entered the layout, with exclusions by reason? How many of their expected coordinates have qualified values? For this deliberately small example, if the contract requires both indicators, the first two counts are 2 and 2 in the first case, 2 and 1 in the second. An explicitly dynamic catalog is also legitimate. Under that policy report “complete within the visible set” and expose what dropped out since the previous edition.

### 10.3 A complete package has a second boundary

The regional-zero output and the macro-blank output were mixed. `publish_marts` refused mismatched evidence even with `allow_partial=True` and created no destination. Strict publication of the coherent but incomplete regional edition also failed without a destination. Explicit partial publication of that same coherent pair wrote exactly four workbooks to a new directory. This profile requires a new destination under `wiki`, checks the macro layout, evidence ledger, membership and workbook hashes, stages the data and renames the directory.

The four emitted workbooks alone do not include the separate audit and input set. Retain the audit, expectations, ledger identities, manifest and exact outputs under an edition identifier if later verification is promised. A convenient directory of current workbooks may point to a later edition without changing what the earlier edition contained. A strict publication policy and a dynamic indicator policy solve different problems. Passing the former cannot repair the latter's omitted expectations.

A complementary Bank of Russia control in `tests/integration/space/test_regional_worksheet_parity.py` exercised 17 synthetic publications. It retained 73 records, removed the source files, selected 64 references (55 native worksheets and nine derived industry tables), read each selected reference once after restart and compared the values, gaps, period results and coverage with the workbook route. A pending correction removed the ordinary eligible worksheet while an explicit earlier snapshot remained resolvable. These are strong checks of route agreement. The routes share parts of the same interpretation. Real publisher parity was skipped.


### 10.4 What even a packed snapshot leaves outside

A further experiment changed only the registry identity supplied by `snapshot.registry_digest` to 64 hexadecimal f characters. The same packed bodies, header and cutoff yielded snapshot prefix `474b64866ddb0` instead of `e79b851904272`. All four workbook bodies and the regional evidence were identical. The older coherent edition could still be written under the explicit partial policy.

The reason is structural. `pin_records` returns tables, horizon and cutoff. `pack` carries descriptors and payloads. `validate` recomputes an identity that also includes the geography registry, national catalog, country policy and regional sheet rules from the evaluating code. The run can recover every selected byte and still produce a new evaluation identity. Publication checks coherence of the supplied edition. It does not generally assert that today's reference rules would select the same edition.

This intervention changed an identifier only. It demonstrates sensitivity to context and a limit on portability. To promise exact reconstruction, retain the previous evaluated identity, its rule dependencies and a way to resolve them. Compare those dependencies before running with new ones. If they differ, describe the result as a fresh evaluation of frozen inputs. Present-day validity and faithful historical replay can then coexist.

## 11. What to recompute

### 11.1 Start at the first changed dependency

The following map is a **proposed minimum under complete dependency evidence**. Each row describes where work can start if all earlier promises still hold. An unrecorded dependency, missing inverse, uncertain publisher scope or incomplete impact traversal widens the work or prevents a qualified answer. The engine today implements parts of this map across several specialized paths.

| ID | Change | First check and minimum work for the current request | Reuse and previous results |
|---|---|---|---|
| 11.1a | Same address, changed publisher body for the same issue | Record a new observation, verify revision scope, compare carrier and member manifests. Reopen or parse changed members and re-evaluate cross-member controls. Recompute affected facts, selections and dependents. | Reuse independent members only with compatible evidence. Preserve the old revision, prior cut, books and confirmations. Mark affected current uses stale pending decision. |
| 11.1b | New issue, including identical body | Establish another occurrence and issue. Check new periods, corrections to earlier periods, expectation changes and any rolling latest selection. Rebind even identical facts to the new issue. | Reuse physical bytes and proven issue-independent decoding. Fixed old periods and exact old pins remain meaningful. |
| 11.1c | New dictionary, calendar or territorial correspondence | Compare affected mappings by effective date, scope and property. Renew receipts. Recompute only changed joins, aligned rows, controls, aggregates and downstream products. | Native source facts survive if the reference was used only after extraction. Keep old mappings for historical reports. If parsing consulted that dictionary, start there. |
| 11.1d | Reader, extraction or statistical method change | Locate the earliest interpretation that used it. Rerun a changed decoder from an exact carrier, a changed interpreter from adequate physical evidence, or a changed formula from qualified operands. Recheck proof and affected coverage. | Preserve unaffected parents and older method results with their method identity. Equal values alone cannot renew a scientific claim. |
| 11.1e | Style, font, column layout or output format change | If values, included coordinates and precision are unchanged, render affected representations from the qualified view. Rebuild the relevant product manifest and verify the edition. | Keep inputs, qualifications and calculations. Preserve the previously delivered bytes. Publish and deliver under their own instructions. |
| 11.1f | Change of required members, inclusion, rounding logic or suppression | Re-evaluate the independent expectation and projection. If the change affects selection or arithmetic, invalidate those steps before rendering. | Unaffected source data and usable qualified members can survive. An old completeness statement remains tied to its old denominator. |
| 11.1g | Destination only, or an exact named copy disappeared | Check prior effect and destination identity. Materialize the retained body or repair an exact projection. Reconcile an unknown earlier effect before retry. | No recalculation or rendering when byte identity and the required permission are established. Keep earlier receipts. |
| 11.1h | Source withdrawn or a qualification revoked | Record that event, locate affected purposes, stop unsupported reuse and recompute from eligible alternatives only under explicit policy. | An old delivery remains an event. Historical selection cannot convert a revoked authority into a valid current claim. |

HTTP validators help limit unnecessary transfers. They apply to selected representations [S4]. A URL or an entity tag supplies neither a business issue identifier nor a statistical equivalence test. A changed ZIP with unchanged interpreted members still needs a new package observation. Reuse an unchanged member only after checking required set, paths, policy and any archive-wide controls. A new workbook with a changed sheet list may invalidate a table whose cells are identical.

### 11.2 What has actually been exercised

**Source correction.** In `tests/integration/standard_routes/test_lifecycle_change_action.py:136` a controlled HTTP source serves form 102 for the same issue, changing a DBF token from `100.0000` to `150.0000`. The resulting evidence supports a source revision event. The previous material and scientific result are in its impact set. The new candidate is not a dependent of its own change. At the newer cut the old scientific use becomes stale, while its pinned use is historical and its value is still readable. Reversing the relation without evidence is rejected.

**Rendering and delivery.** The workbook style test in `test_product_domains.py` changed the runtime fill from blue to gold. The style provider was requested during the relevant XLSX rendering, once per configuration. An independent conditional delivery correction in `test_product_delivery.py` verified the new destination bytes and preserved the original delivery receipt. The exact-byte repair test in `test_product_work.py` kept the edition and its earlier receipt.

**A failed fixture is relevant evidence.** Three `test_lifecycle_current_work.py` checks stopped during setup. The small FNS input was assessed partial with `fns.sme.geography_alias_differs`. Repeating the three checks separately using `complete_sme()` as the HTTP data body produced a complete source and all three passed. One controlled change selected only `command.product.render`, reused the exact prepared view and produced the new header `metric,subject,period,value`. A destination-only change selected only `command.artifact.materialize` and produced equal bytes at two destinations. HTTP calls stayed at two in each experiment. These are demonstrations on the qualified input. The original fixture still fails its completeness precondition.

**Product changes without a new data dependency.** A product's required membership can change before any new member exists. `test_product_selection_impact.py` uses a controlled independently accepted expectation to exercise that case. Its oracle is scoped to the affected product, excluding its unchanged content, another product and the expectation's own observation. This is why a reverse index consisting only of file reads will miss some real changes.


### 11.3 A corrected input can affect several periods

A controlled call to `command.calculate.flow` used the monthly interval contract for federal budget revenue. January starts a new accumulation window. Within one year the period flow is the difference of adjacent compatible cumulative amounts. The following two input sequences differed only in February 2025.

| Month | Original cumulative | Corrected cumulative | Original period flow | New period flow | Dependency |
|---|---:|---:|---:|---:|---|
| 2025-01 | 10 | 10 | 10 | 10 | Year start |
| 2025-02 | 25 | 28 | 15 | 18 | Corrected current operand |
| 2025-03 | 40 | 40 | 15 | 12 | Corrected previous operand |
| 2025-04 | 52 | 52 | 12 | 12 | Neither operand changed |
| 2026-01 | 12 | 12 | 12 | 12 | New accumulation window |
| 2026-02 | 30 | 30 | 18 | 18 | Neither operand changed |

The returned interval starts and values agreed with hand subtraction. The first quarter sums to 40 both times. A quarter-only product may be numerically stable while a monthly series and its evidence change. The output identities changed. The experiment ran the function twice over the entire input. The two changed cells define the mathematical minimum for this correction. They do not prove that the current scheduler performs an incremental two-cell calculation.

For a monthly year-on-year comparison of a level at time t with t minus twelve months, a correction to the level at t can affect results at t and t plus twelve months. A trailing twelve-month sum can consume the corrected value in twelve windows. A rebased index may affect every downstream level. Conversely a later observation can trigger a restatement of an earlier display period through interpolation or a revised correspondence. Engines need the declared dependency direction, interval and reset rule. Looking only at the filename month will fail for these cases.

### 11.4 A stopping rule for selective work

1. **Fix the question.** Record required coordinates, period window, purpose, freshness policy, provision for partial results and delivery requirements. Resolve a decision cut.
2. **Compare the correct inputs.** Compare witnessed source membership, observed revisions, method dependencies, reference subsets, controls, product requirements and effective settings. Diff before selecting an execution route. Missing or newly expected items can matter without a previous value.
3. **Locate the earliest affected operation.** Walk consumers of changed inputs, including decisions based on absence, reviewed exclusions, dependencies on ordering and potentially affected comparison windows. If the bound on the search is reached, mark the impact incomplete.
4. **Decide separately for payload, meaning, authority and effect.** Equal material may permit a decode cache hit. Equal observations may avoid numerical work. A different accepted occurrence can still require new evidence. An unknown write requires reconciliation.
5. **Stop only at an adequate equivalence check.** For each remaining consumer verify equality on every property it reads, its denominator and policy, with a valid way to bind the new evidence. If only a number matches, stop only work that depends solely on that number.
6. **Keep the old result addressable.** Record the candidate, compare against the expected predecessor, then publish an approved replacement if required. A correction plan does not send files. A confirmed old delivery cannot be undone by changing a current pointer.

This design generalizes existing mechanisms. `core/processing/assessment.py:137–322` considers the observation cutoff, verified output availability, accepted basis, qualifications, currentness, unresolved effects and allowed routes. It can choose observation, reuse, verification, reconciliation, qualification, further work, a conflict or a blocked outcome. Compilation and execution still have to recheck the inputs. The lifecycle controls exercise scope restrictions, competing successors and incomplete proof budgets. There is no basis for assuming an omniscient dependency graph across all manual files and specialized writers.

### 11.5 Decide the fate of previous editions explicitly

| ID | Situation after the change | Current decision | Historical decision |
|---|---|---|---|
| 11.5a | Change outside the pin and outside every applicable selection rule | Continue after checking non-intersection | Existing edition and receipts remain usable within their scope. |
| 11.5b | A newer qualified occurrence supersedes the old one | Reassess the affected current consumers | A prior selection may still answer an exact historical question. |
| 11.5c | New evidence shows that the old result was wrong | Flag the affected use, issue a qualified correction and preserve the explanation | The old edition can document what was sent. It should not be offered as a correct historical fact merely because it was sent. |
| 11.5d | Authority revoked or unresolved | Block reliance where the restriction applies | Preserve the event and restrictions subject to retention policy. Replay requires an independently eligible purpose. |
| 11.5e | Old bytes unavailable but metadata survives | Rebuild if justified and distinguish a new build from retrieval | Report the earlier identity and missing bytes. Equality needs a retained comparison basis. |
| 11.5f | Competing successors or incomplete analysis | Resolve scope and evidence before promoting either result | Keep both proposals and the previous confirmed selection visible as such. |

## 12. A model for new series

### 12.1 A common contract with domain-owned claims

The practical common unit is **a named result together with enough evidence to decide a specified use**. A file can carry it, a group can describe it and a space can remember how it was obtained. Different consumers can use the same physical object under different conditions. This avoids forcing a full integrated store into the path of a simple regional table.

| ID | Responsibility | Common mechanism | Knowledge that stays with the relevant owner |
|---|---|---|---|
| 12.1a | Source | Select, identify, observe and pin material | Native issue grammar, publisher revision scope, permitted entrance, expected files and release evidence |
| 12.1b | Physical reader | Verify exact members, decode, disclose losses and resource bounds | Charset, deletion policy, sheet visibility, member names, physical anchors |
| 12.1c | Statistical interpreter | Produce typed native observations and origin coordinates | Metric definition, grain, status, units, scale, geography, interval and source controls |
| 12.1d | Alignment | Apply separately requested property checks and transformations, retaining receipts | Series-specific calendar, unit conversion, territory correspondence, applicability and effective editions |
| 12.1e | Calculation or model | Bind exact operands, review scope and gaps, preserve immutable derivations | Formula, aggregation, reset, constraints, denominator and model admission |
| 12.1f | Storage and exchange | Verify member identity, qualify the inverse, recover and expose explicit selections | Profile, projection losses, evidence obligations, supported purposes and retention horizon |
| 12.1g | Product | Compare expected membership, prepare views, render and qualify representations | Desired population, display convention, allowed exclusions, rounding and presentation |
| 12.1h | Publication and delivery | Check predecessor, commit a coherent edition, confirm or reconcile effects | Destination, correction policy, delivery scope and visibility requirements |

A source-specific adjustment should not silently become a global transformation. For example, a publisher can state millions of rubles. Read the value and scale first. A shared alignment method can then apply the domain's requirement for billions, retaining the conversion basis. A worksheet may choose a different display scale. A change to the former can affect scientific consumers. A change to the latter normally affects the product only.

### 12.2 What an exchange must declare

A useful exchange has a closed list of logical results and physical members. Each result names the issuer and stream, native issue and revision evidence, role, profile identity, selection, parent references, permitted purposes and known losses. Each member names the corresponding result, path, byte length, digest, representation, companion obligations and how to verify it. For historical use add the observed cut, ordering policy, full required membership, exclusions and the reference and method dependencies needed to resolve it.

A table schema can express column relationships and foreign keys [S3]. A transport manifest can establish package completeness and verify checksums [S5]. Neither establishes that the November population is correct. Keep those layers distinct in both the interface and the importer. On admission verify the expected manifest independently where the origin matters, reject duplicate or missing members, qualify the inverse, check promised coverage, then mint local references. Keep the sender's selected identities as provenance. Do not copy its local write receipts into the receiver's history as new effects.


### 12.3 A decision procedure that fits a direct call and a managed run

Consider a request for the regional SME micro count in one territory. Try the cheapest candidate whose guarantees can meet the entire request. A qualified selected table may be sufficient. A full table may be projected to that territory only if the projection preserves needed controls. If the stored table lacks an essential column, retain the gap or return to an earlier admissible representation. Fetch a fresh file only when the question permits it. A new fetch cannot repair an exact past run by substitution.

| ID | The resolver can prove | Action | Expose to the caller |
|---|---|---|---|
| 12.3a | Exact eligible result, available payload, sufficient scope, current for this policy | Reuse | Selected occurrence, coverage, cut and evidence of the check |
| 12.3b | Matching payload, unknown availability or integrity | Verify or restore an exact copy | Which member is uncertain and what can verify it |
| 12.3c | Matching facts, outdated or absent property decision | Requalify from retained evidence | Changed requirement, renewed controls and any remaining gaps |
| 12.3d | Adequate physical input, changed semantic method | Reinterpret from the earliest sufficient point | Retained parent and changed method |
| 12.3e | Valid view, changed presentation | Render | Reused view, affected representations and new identities |
| 12.3f | Valid bytes, changed destination | Materialize under a new authorized effect | Intended destination and independent confirmation |
| 12.3g | Previous effect uncertain | Reconcile before another attempt | Prior intent and last independently known state |
| 12.3h | Missing required member, chronology or proof of coverage | Return a gap, request an eligible earlier input or stop | Missing condition and the narrowest remaining supported use |
| 12.3i | Multiple incompatible qualified candidates | Apply an explicit scope-specific selection rule or leave disputed | Candidate identities, ordering evidence and reason for refusal |

This can be implemented incrementally. Each operation can describe what it consumes, which properties it establishes, what it keeps, how its outputs can be reopened and which dependencies invalidate those claims. A planner can use the description without learning every territory code or budget rule. Final acceptance must still inspect the actual result.

### 12.4 Spend storage on evidence that cannot be recreated

| ID | Workload | Small durable set to consider | Reason to retain more |
|---|---|---|---|
| 12.4a | One-off exploration with no replay promise | Explicit result and its scope or just a bounded in-session return | A later audit, expensive acquisition or unavailable provider |
| 12.4b | Repeated reports from known calculations | Qualified native groups with controls and required reference editions, selected derived groups when expensive | A need to revisit parsing, inspect suppressed cells or recover members outside the selection |
| 12.4c | Frequent corrections at a rolling URL | Unique source content, each relevant issue and revision association, observed transitions and qualified ordering | Proof of all polling attempts requires a separate attempt history |
| 12.4d | Exact published edition | Frozen membership, material dependencies, audit, final bytes, publication and delivery evidence | A reconstruction promise requires executable methods and every irreducible input |
| 12.4e | Historical forecast | Preserved candidate history or witnessed exact decision, vintages, reference cuts, features and training contract | A different hypothetical forecast may require candidates the original decision never used |
| 12.4f | Coupled or expensive model | Qualified operands, precise state and model scope, restart checks and derivation evidence | Alternate methods or diagnostics may require the earlier physical evidence |

Keep one verified body when several consumers need the same bytes. Retain the distinct issue associations, qualifications and uses. In planning storage, distinguish bytes read, decoded cells, transfer bytes, durable additions, staging peaks and verification cost. A reference is cheaper than an extra copy only when the referred object will remain available for the promised horizon. When closing a portable export, either include its mandatory dependencies or explicitly narrow the reuse claim.

A simple economic rule applies after the hard evidence requirements have been met. Estimate the number of likely future uses times the avoided acquisition and processing cost per use. Compare it with the one-time materialization cost plus expected storage, verification and migration costs over the retention period. Compare the same unit of cost and the same output guarantee. Do not trade away mandatory evidence on the assumption that an old source can always be fetched again.

### 12.5 Acceptance questions for an additional series

1. **Identity.** Can a different issue reuse the same bytes? Can the same issue acquire a new revision? Is the revision atomic across assets, tables or partitions? Which evidence orders competing revisions?
2. **Inputs.** Which entrance can run with only a local delivery, only a technical pair, only a typed table or only a pin? Which exact missing input invalidates each route?
3. **Outputs.** Which logical claims, scope, losses and companions survive return, grouped retention, individual copying, transfer and cold opening? Which later purposes remain forbidden?
4. **Meaning.** Are native date, comparison date, publication, receipt and knowledge time separately represented? Which controls require suppressed, missing or non-selected members?
5. **Changes.** Can a corrected operand, new reference edition, changed method, altered layout and relocated delivery each be tested separately? Does a change with identical numerical output still leave evidence?
6. **Recovery.** Can one pending, altered or missing member block automatic promotion without erasing the prior confirmed edition? Can a recipient distinguish historical reproduction from a fresh run over older inputs?
7. **Independent checks.** Can a second reader or a hand calculation verify at least one value, one genuine zero, one missing coordinate, one exclusion and one refused substitution?

Treat those questions as a proposed acceptance suite. The common contract needs to express what each domain can prove, including truthful limits. A highly capable series should not force every other source to implement its acquisition channel, physical file layout, release calendar or integration model.

### 12.6 Worked design for one more source

Consider a hypothetical monthly publication delivered by file. The same filename is reused. It contains two sheets, a cumulative funding amount in millions and a stock of open accounts. The publisher can revise an earlier month by replacing the workbook. The user wants one workbook today, an offline replay next month and an optional later calculation of funding per account. This example applies the proposed model. It is not a claim of another implemented source.

| ID | Owner and change | What an implementer must determine | First test |
|---|---|---|---|
| 12.6a | Domain source and placement | Define the file entrance, native month token, common publication asset, sheet identifiers and whole-workbook or independent revision rule. Reuse an existing file reader if the physical format fits. | Deliver identical bytes as two months, then change one sheet under the first month. Expect two issues and a competing first-month revision. |
| 12.6b | Reader and interpreter | Decode once when both goals use the same material. Preserve printed cells, units, signs and missing markers. Emit two typed tables with a shared carrier identity and distinct table keys. | Remove one sheet. Preserve the supported result and expose the missing obligation without borrowing an old sheet. |
| 12.6c | Alignment and calculations | Define currency scale, interval boundaries and account perimeter. Deaccumulate only compatible cumulative observations. Specify whether the denominator is a closing stock or an average before allowing a ratio. | Correct February and check both February and March flows. Reject a zero or incompatible denominator under an undefined-ratio policy. |
| 12.6d | Record profile and exchange | Select a compatible inverse or describe the missing fields. Close the requested group with controls, table origins and explicit scope. | Copy only the CSV, then the closed group, then reopen in a different space without O. Document the strongest valid use at each step. |
| 12.6e | Report and selection | Specify independently whether both sheets and the ratio are required. Pin observed availability and actual input membership. Use the existing renderer and delivery mechanism when they fit. | Compare the combined and standalone view. Change only the style. Require the exact prior publication to remain retrievable. |
| 12.6f | Integration, only if requested | Add model mappings and an admission rule for the derived ratio. Record the shared source revision and operand overlap. | Attempt to count that ratio and its components as independent observations. Require an explicit aggregation rule. |

A second display format for this hypothetical source normally touches the renderer, product expectations and transfer selection. A second measure on an already decoded sheet normally touches the interpreter, profile, relevant controls and its consumers. A new archive encoding touches acquisition and physical decoding first. These change boundaries follow the contract that actually changed. They give a developer a way to challenge a proposed extension that would otherwise alter every layer.

## 13. How to check the findings

### 13.1 Scope and environment

The source and test trees of the research checkout `2d8720409ccd1ea9fa28a8afe5ab23b9b89a70d8` had no differences from the common implementation baseline in the introduction. The local run used Linux, CPython 3.12.16 and pytest 9.2.0. Workbook and file readers included openpyxl 3.1.5, XlsxWriter 3.3.5, xlrd 2.0.2, xlwt 1.3.0, pyxlsb 1.0.10, olefile 0.47, rarfile 4.5, dbfread 2.0.7 and dbf 0.99.11. The environment also provided pandas 2.2.3, NumPy 2.3.5, requests 2.34.2, urllib3 2.8.1 and highspy 1.16.1. The observations concern controlled publishers, generated tables, temporary spaces and local destinations. No inference about unobserved releases, live provider behavior or distributed writer guarantees follows.

The selection is intentionally broad around transition declarations, retained data, lifecycle decisions, integration and products. Counts below cover each selected test once. Controlled reruns and exploratory calls are separate. A collection attempt combining two same-named FNS test packages under the default pytest import mode produced six import errors before execution. Running those packages in separate processes resolved collection without editing either package.

### 13.2 Reproduce the position census

Run the following from the repository root with `src` on the Python path. The default query counts definitions. The second query intersects the two role facets on a single bound alternative. `fits`, actual planner admission and consumer acceptance are additional checks.

```python
from collections import Counter
from stratbox.actions.catalog import catalog_snapshot
from stratbox.actions.model import Need, Produces, Transition
from stratbox.shared.data.space.positions import MATRIX, Position

catalog = catalog_snapshot()
index = catalog.transitions
letters = dict(zip(Position, "EOTRUW", strict=True))
outcomes = Counter()
seen = {"defined": set(), "applicable": set()}
for (a, b), relation in MATRIX.items():
    try:
        Transition("probe", (Need("first", "value", a),),
                   (Produces("last", "value", b),))
    except ValueError:
        allowed = False
    else:
        allowed = True
    outcomes[relation.value, allowed] += 1
    args = dict(input_role=a, output_role=b)
    definitions = index.find(**args)
    bindings = index.find(**args, availability="applicable")
    seen["defined"].update(v.digest for v in definitions)
    seen["applicable"].update(v.digest for v in bindings)
    print(letters[a] + letters[b], relation.value, len(definitions),
          len(bindings), len({v.target for v in bindings}),
          [(v.operation, v.case) for v in definitions])
print(outcomes, {k: len(v) for k, v in seen.items()})
```

For the family breakdown, build each domain's series ID set from `catalog.domains.domains.values()` and intersect it with the targets of `index.find(operation=..., case=..., availability='applicable')`. Use the exact operation identifiers for material HTTP acquisition, series extraction, group extraction, alignment, standardisation, row and dataset opening. Count declared profiles from `series.record_profile_ids` separately from `binding.record_profiles`. This avoids counting feeds as series or multiple assets as separate capabilities.


### 13.3 Two short counterexamples

Run these in the same environment. The first deliberately supplies context to a table that lacks an issue column. It tests agreement with a chosen descriptor and the independent arithmetic invariant. The second explicitly asks a dated goal to reopen only from records in a newly created space.

```python
from tests.integration.space.fns.test_record_profiles import fixture
from stratbox.domains.fns.methods.records import read_wide
from stratbox.domains.fns.common.record_profiles import PROFILES
from stratbox.domains.fns.calculations.register_subtotals import subtotal
from stratbox.shared.data.space.statistical_csv import encode_group, verify_group

target, november, raw = fixture("R4")
def read(day, data):
    table = read_wide(target, day, data, "R4")
    group = encode_group(table, PROFILES["R4"], table.coverage.scope)
    return table, group, subtotal(table, "M02")

a, ga, sa = read(november, raw)
b, gb, sb = read("2026-12-10", raw)
c, gc, sc = read(november, raw.replace(b"13169,2", b"13168,3"))
assert ga["data"] == gb["data"] != gc["data"]
assert a.edition == b.edition and a.identity != b.identity
assert len({g["identity"] for g in (ga, gb, gc)}) == 3
assert len({s.identity for s in (sa, sb, sc)}) == 3
assert all(s.rows[0]["value"] == 13172 for s in (sa, sb, sc))
checked = verify_group(dict(gb, data=ga["data"]), PROFILES["R4"], b.coverage.scope)
assert checked["dataset"].issue == "2026-12-10"
```

```python
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from stratbox.sdk import DataSpace, Goal, Request
from tests.integration.space.fns.fixtures import SME, SME_DAY
from tests.integration.space.fns.qualified_fixture import complete_sme

kw = dict(result="records", target=SME, issue=SME_DAY, profile="R3")
with TemporaryDirectory() as td:
    with DataSpace.open(Path(td), mode="offline") as space:
        goal = Goal("r", **kw, inputs={"material": complete_sme()}, retain=("records",))
        with space.run(Request((goal,))) as run:
            ref, = run.goal("r").output("group")
            print([k for k in ref.metadata if k.endswith(("_at", "_on"))])
    with DataSpace.open(Path(td), mode="offline", create=False) as space:
        for day in ("2026-11-09", "2026-11-11"):
            request = Request((Goal("r", **kw),), read_from=("records",),
                              network="offline",
                              known_at=datetime.fromisoformat(day + "T00:00:00+00:00"))
            with space.run(request) as run:
                print(day, run.outcome, run.goal("r").accepted("dataset"))
```

### 13.4 Exact local test selection

The Bash commands below name the selectors, including the split FNS groups. Independent groups can be run in separate processes. The reports go to a temporary directory. Inspect failures as well as totals. The timing of these diagnostic runs is not a benchmark.

```bash
export PYTHONPATH="$PWD/src:$PWD:$PWD/tests"
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
reports=$(mktemp -d)
echo "$reports"
check_group() {
  local group="$1"
  shift
  python -m pytest -q -p no:cacheprovider --tb=short -rs --junitxml="$reports/$group.xml" "$@" >"$reports/$group.log" 2>&1
  tail -n 2 "$reports/$group.log"
}
check_group A tests/actions_target/test_{operation_transitions,statistical_catalog,source_selection,work_identity,data_space_routes,material_reader_applicability,capability_evidence,catalog_census}.py tests/unit/shared/test_{identity_evidence,statistical_contracts,source_asset_identity,harmonisation}.py
check_group B tests/integration/space/test_{anchored_readables,banking_forms_reuse,dbf_*,transition_readers,transfer_*,zip_delivery,archiver_exchange,form_reader_selection}.py tests/integration/standard_routes/test_{selected_cbr_forms,analytical_retained_materials,original_archive_goal}.py
check_group C tests/integration/space/fns tests/integration/space/test_{universe*,population_*,regional_worksheet_parity}.py
check_group C2 tests/domains_target/fns
check_group D tests/integration/space/test_{store,layout_*,managed,managed_run,history_*,index_plan,observations,import,original_naming,record_filenames,economic_originals,flat_originals,publisher_*,shared_evidence,result_bindings}.py
check_group E tests/core_target/lifecycle tests/core_target/test_{lifecycle_membership_selection,temporal_revision_selection,source_state_retention*,physical_reuse_authority,resolved_work_identity,reuse_qualification*,retention_logical_context}.py tests/integration/standard_routes/test_{*lifecycle*,partial_coverage_reuse,result_supersession,selective_restart_state}.py
check_group F tests/integration/standard_routes/test_{economic_marts,country_projection,cbr_worksheet_*,cbr_survey_goals,product_correction,product_selection_impact,product_reliance,product_member_authority}.py tests/core_target/products/test_{integrity_read_reuse,product_reads_and_retention}.py
check_group G tests/integration/space/test_{series,resolution_parity,goal_planning,regional_archive,regional_edition}.py tests/unit/cbr_offices tests/integration/standard_routes/test_{selective_form_exports_example,regional_offices,industry_records_wiki}.py tests/domains_target/frank_rg/test_runtime_routes.py tests/domains_target/minfin/test_static_domain.py tests/unit/base/test_{original_versions,observation_snapshots,dataset_snapshots}.py
check_group H tests/core_target/test_processing_{basis,assessment}.py tests/integration/space/test_fiscal_goals.py tests/domains_target/sors tests/integration/cbr_sors_restoration
check_group I tests/integration/standard_routes/test_product_domains.py::test_form_workbook_reads_only_its_runtime_style_registry tests/integration/standard_routes/test_product_delivery.py::test_conditional_correction_preserves_old_delivery_and_verifies_new_bytes tests/integration/standard_routes/test_product_work.py::test_explicit_exact_byte_repair_preserves_edition_and_original_receipt tests/integration/standard_routes/test_product_composition.py::test_authored_known_partial_can_publish_but_strict_replacement_preserves_current
```

### 13.5 Results and discrepancies

| Group | Scope | Selected | Passed | Failed | Setup errors | Skipped |
|---|---|---:|---:|---:|---:|---:|
| A | Transitions, identity, declarations and catalog | 85 | 83 | 2 | 0 | 0 |
| B | Renditions, DBF, form reuse, readers and exchange | 125 | 121 | 4 | 0 | 0 |
| C | Managed FNS, universe, population and regional worksheets | 140 | 129 | 2 | 0 | 9 |
| C2 | FNS domain | 65 | 65 | 0 | 0 | 0 |
| D | Store, placement, history, import and shared evidence | 222 | 222 | 0 | 0 | 0 |
| E | Lifecycle, revision selection, use and supersession | 282 | 279 | 0 | 3 | 0 |
| F | Economic marts, worksheet routes and product authority | 80 | 72 | 4 | 2 | 2 |
| G | Series, regional routes, offices, supplied files, fiscal interpretation and snapshots | 155 | 155 | 0 | 0 | 0 |
| H | Processing, fiscal replay and SORS | 43 | 39 | 0 | 0 | 4 |
| I | Styling, delivery correction, repair and partial composition | 5 | 5 | 0 | 0 | 0 |
| All | Unique class and parameterized test-name pairs | 1,202 | 1,170 | 12 | 5 | 15 |

The 15 skips comprise eight population corpus cases, one regional workbook corpus, one reviewed Bank of Russia worksheet edition, one survey case requiring reviewed cells and native workbooks, and four real SORS snapshot checks. The group C JUnit writer also warned that its default report format and `record_property` are incompatible. The independent FNS counts came from instrumented calls, outside the report writer.

| ID | Baseline discrepancy | Classification and strongest supported conclusion |
|---|---|---|
| 13.5a | A, two count assertions | Likely stale expectations. There are 14 distinct product placements against 12 expected. The actual command, operation, scenario and cascade counts are 108, 66, 9 and 3 against 106, 64, 7 and 2. A mismatch alone cannot establish that the additional capabilities are correct. |
| 13.5b | B, two anchored tests | Reproduced parameter contract failure. The internal error is more specific than the visible missing group. See section 4.3. |
| 13.5c | B, calculated banking form workbook after restart | Two original-free model references were produced, recalculation agreed, invalid selections and altered bytes were rejected, and rows reopened. Rendering the pair failed. A diagnostic replay showed `qualification.authority_required` before the coherence failures. A reader and a renderer require different evidence. Which accepted use should be rebound at the renderer remains unresolved. |
| 13.5d | B, verified technical inventory | The feed target and series filter differ despite a shared asset. Successful offline reuse and zero reported ready entries coexist. See section 4.2. |
| 13.5e | C, joined versus separate register requests | Normalized read policy was broader than its new parent. Inheriting the narrower policy allowed the independent comparison in section 8.3. |
| 13.5f | C, population mapping evidence | Missing issue identity on the material. The explicit-issue control in section 9.3 produced the expected mapping. |
| 13.5g | E and F, five setup errors | One partial geographic fixture blocked three lifecycle tests and two product-reliance cases before their assertions. With the complete response, all five controls passed, including invalidated and disputed use without rewriting the publication. |
| 13.5h | F, two component qualifications and a combined cold worksheet request | Both extracts succeeded before the named alignment failed. After transfer, two records opened and the share goal succeeded with partial assessment. The sibling alignment failed, giving an overall partial result. All three diagnostics included `source.qualified_use_required`. |
| 13.5i | F, currency reconciliation | With zero examples requested, the test expected an empty sample map and obtained a map with `unevaluated` bound to an empty list. This is a report-shape difference. It supplies no evidence of incorrect currency amounts. |


### 13.6 Why a worksheet can reopen and still fail alignment

The cold worksheet test got past extraction, two retained tables in the same edition, a manual share of 0.1, the unavailable zero-denominator case, direct unit and date alignment, portable ZIP import into another space and equality of the reopened tables. The direct alignment preserved the raw value 1,250.5 and added 1.2505 at the new scale, with a comparison date of 30 June 2026 for a 1 July observation. The failure occurred at the subsequent managed alignment. Two fresh, local, single-table cases for budget balances and benchmark-rate lending failed at the same guard. The common cause cannot be attributed simply to moving the ZIP.

**Diagnostic trace.** In all three cases `SourceRequirement.validate` at `actions/model/contracts.py:135–142` received a `StatisticalTable` for the expected source and rolling issue, but no qualified source uses. `domains/cbr/methods/records/workbooks.py:162–165,215–220` creates and verifies `origin` as the literal prefix `sha256:` followed by the edition digest. `shared/data/datasets/statistical.py:190–199` expects a bare 64-character lowercase hexadecimal origin when constructing `source_uses`. The prefixed native origin is rejected before any source relation can be constructed. The latter property was introduced in `9f5a533` to distinguish an evidenced occurrence from a plain label. Those two conventions disagree even for a properly verified native worksheet.

**Controlled intervention.** In a second isolated source copy, strip the literal `sha256:` prefix for that format check only, preserving the original evidence reference, the derived-kind exclusion and the domain's own verification. Preload the copied package before pytest resolves its configured source directory and check the imported module path. All three previously failing worksheet cases then passed, along with four shared statistical contract tests. This isolates an interoperability problem. It cannot establish that an arbitrary digest-shaped string is authoritative. The durable solution should use one typed origin contract, verify it against the actual admitted material or group and test foreign, malformed, derived and mismatched origins in addition to valid ones.

### 13.7 Reconstruct the other interventions

The commands in section 13.4 provide the original tests. For the interventions below, run a fresh Python process with the same import path and temporary roots. Use local fixtures only. Instrumentation read diagnostics or delegated to the original checks. Deliberate changes to inputs and isolated changes to source are identified separately.

| ID | Starting point | Intervention and comparison |
|---|---|---|
| 13.7a | `test_selective_form_exports_example.dbf_bytes(b'0001.20')` | Wrap as `cbr.reporting_forms.f101` material with asset `form-0409101`, issue `2026-04-01` and member `tables/x.dbf`. Invoke `operation.dbf.convert` with `DBFPreservationPolicy(include_deleted=...)`. Compare default and `placement='buffered'`. Pass the buffered pair to `restore_pair` pinning both digests, `tables/x.csv`, source digest, issue, target, publication ID set to the target in this direct fixture, and asset. |
| 13.7b | `test_dbf_reuse._body()` and `QUERY` | Put the archive at the form's incoming `101-20260401.zip`. Run `dbf_csv` and list `space.offer` members for a CSV reference and for the run, with `exact` and `replay`. Compare the stored target with the series passed to verified inventory. |
| 13.7c | `test_anchored_readables` | Generate a local draft and review its exact digest. Compare the pure inverse, command and wrapping operation with and without a bound target. Inspect the first diagnostic and keys at parameter validation. For the storage-only control pass the independently checked result to the internal publication helper and reopen. For the separate contract experiment copy the source tree, extend just the declared parameters of `command.readables.open` from `('use',)` to `('use', 'source_id')`, preload that copy and run the entire anchored file. |
| 13.7d | R3 example in section 13.3 | While the goal result is live obtain its group selection, read each offered member's chunks, decode the JSON envelope, supply the CSV bytes as `data`, use the profile and original coverage scope and admit into B. Close B, reopen it with creation disabled and compare dataset identities. Check the original local pin independently. |
| 13.7e | R4 example in section 13.3 and `fns/test_goal_matrix.py` | Patch only `domains.fns.methods.alignment._reference` in memory for the second evaluation. Compare property receipts one by one. For the separate and joined comparison use the test publisher and reset normalized read sets to `None` before constructing the external-only requests. Compare series, issue, edition, rows, additions and coverage. All four executions reported zero retained and scratch bytes in their work summaries. |
| 13.7f | `test_qualified_regional_density_both_routes_and_immutable_derivations` | Reuse its exact setup through primary integration. Call `space.build` on `regional.stationary_offices_per_100k` with `output='records'`, once with both inputs and once with `snapshot=primary.snapshot_id`. Change only the requested perimeter in both. Open each valid reference after restart. Compare four product routes and try re-integration under the original model. |
| 13.7g | `sdk.economic_marts.pin_records` | Use the header `region_code,region_name,le_not_ceased__all,le_bankruptcy_proceedings__all,le_ceased_bankruptcy_liquidation__all,le_not_ceased__commercial`. The UTF-8 data row has an empty code, the source-language name of the Russian Federation, 500, blank, 0, 401. Use LF after each line. Clear only the zero, then remove the source after both selections. Repeat the two scenarios and publication controls of section 10. |
| 13.7h | Same packed set as 13.7g | In the evaluating process change only `actions.products.economic_marts.snapshot.registry_digest` to return 64 lowercase f characters. Compare `validate` on the original and unpacked mappings, build again and compare both workbook maps and the evidence. No actual territory was remapped. |
| 13.7i | `test_sdk_deaccumulation_returns_actual_period_intervals_resets_year_and_cannot_repeat` | Use the monthly source rows, definition and evidence fields with the two sets of month-end values in section 11.3. Invoke `command.calculate.flow` for `minfin.budget.period_flows`. Compare the intervals to hand subtraction and a January reset. |
| 13.7j | `test_lifecycle_current_work.acquired_product` and `test_product_reliance` | Substitute only `complete_sme()` for the simulated HTTP data body, leaving the index and assertions intact. Repeat the three setup-dependent lifecycle cases and both parameterized negative-use cases. Keep these results outside the baseline counts. |

**Independence of the evidence.** The pair census tests consistency between declarations, constructor and index. These share code and cannot establish real reachability. Reusing the same fixture in two routes is a parity test. The changed anchors, deleted rows, absent companions, mismatched memberships, missing sources and substituted evidence are negative controls. Hand arithmetic and reading workbook cells with a separate reader supply independent numerical and representation checks. Neither certifies an external publisher's truth. The controlled source changes isolate causes on the specified cases, without proving a general fix.

## 14. What to preserve and what to decide

### 14.1 Preserve these distinctions

1. **The six positions are useful for asking what a result means.** Technical objects, transient operands, evidence and effects need independent descriptions. Directness of computation and the set of saved files are different properties.
2. **The smallest safe reusable unit depends on purpose.** A CSV may be a fully adequate delivery, an incomplete statistical transfer or a valid domain input with an explicit inverse. The decision must state which.
3. **Issue, revision, receipt, interpretation, selection and delivery have independent identities.** An exact replay needs the selected evidence. A claim about historical availability additionally needs time and scope evidence.
4. **Reuse is a positive, scoped decision.** A result can be correct, available and historically meaningful while ineligible for a particular calculation or current product. Preserve that distinction in the caller's result.
5. **Calculation, rendering and delivery have different invalidation boundaries.** The most efficient safe path reuses verified parents, renews only affected qualifications and leaves prior editions interpretable.

### 14.2 Clarify the contracts before promising universal behavior

| ID | Clarification | Verification that would settle it |
|---|---|---|
| 14.2a | Align source binding, origin representation and accepted uses across invocation paths | Run valid and foreign inputs through direct calls, named goals, grouped transport and restart. Expose both the first rejection and the failed promise. |
| 14.2b | Define the ownership of a technical asset shared by a feed and a series | Inspect the same verified cohort through both owners, then attempt a wrong-form or wrong-asset query. |
| 14.2c | Define availability modes for retrospective display, exact run replay and forecasts | Replay an issue before, at and after evidenced receipt with a late revision and a missing timestamp. Unknown availability must remain visible. |
| 14.2d | Declare product membership independently of observed cells | Test first release, a zero, an all-missing indicator, a disappearing sheet, a changed required set and a partial edition. Publish the chosen denominator. |
| 14.2e | Separate a frozen input set from a frozen evaluation | Reopen one pack under two reference and method editions. Recover the old result or explicitly report the missing dependency. |
| 14.2f | Resolve the meaning of UR and the absent TR method | Require a qualified derived result for the former and a real series-specific transcription interpreter for the latter. Verify refusal of native substitution. |

### 14.3 The central open decision

**May an identified calculation over a pinned integrated snapshot become a first-class derived record for another consumer, and under what evidence can that consumer treat it as an input?** The density experiment demonstrates real demand and a working storage path. It also exposes a conflict with the unconditional matrix. The recommended answer is yes for an explicitly named derivation with resolvable parents, method, scope and purpose. A naked projection should remain an export. Acceptance into another model needs an independent rule for lineage and double counting.

A decisive follow-up would run one derived measure into a second model under an explicit derived-input contract, then change a parent, repeat with identical values under a new method, remove a reference edition and attempt a circular dependency. The model should distinguish an admissible historical calculation, a stale current use, a missing basis and an invalid dependency. Until such a contract is demonstrated, the observed density path supports a specific product and does not establish a general reverse transition.

## 15. External sources

| ID | Source | Exact contribution and limit |
|---|---|---|
| S1 | [W3C, Data on the Web Best Practices](https://www.w3.org/TR/dwbp/) | Practices 7 and 8 distinguish an indicator for the version being used from a history explaining changes across versions. They do not define a publisher's correction scope. |
| S2 | [W3C, PROV-DM](https://www.w3.org/TR/prov-dm/) | The treatment of revision as a specialization of derivation supports distinguishing a revised entity from another observation of unchanged material. An order for competing publishers still requires evidence. |
| S3 | [W3C, Metadata Vocabulary for Tabular Data](https://www.w3.org/TR/tabular-metadata/) | Table schema and foreign-key descriptions can identify which columns in one table refer to which columns in another. This supports explicit portable relationships without claiming that the current statistical descriptor conforms to CSVW. |
| S4 | [IETF, RFC 9110, section 8.8.3](https://www.rfc-editor.org/rfc/rfc9110.html#section-8.8.3) | An entity tag validates a selected HTTP representation and may be weak or strong. Its semantics do not supply a statistical release key or evidence of equivalent observations. |
| S5 | [IETF, RFC 8493, The BagIt File Packaging Format](https://www.rfc-editor.org/rfc/rfc8493.html) | The distinction between package completeness and verification of every manifest checksum motivates separate membership and byte checks. This is a comparison principle, with no claim that Stratbox produces BagIt packages. |
