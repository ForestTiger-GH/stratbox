# Forecast documents and spreadsheet import

**RESE-013 · 29 December 2026 · Strategy Box · Forecast authoring, spreadsheet evidence, revision comparison and optional observations**

**Research recommendation.** Let an author open an ordinary workbook, add a note and select just the numbers that colleagues need to follow across revisions. Allow submission with or without that selection. Preserve the submitted material, the interpretation the author confirmed and the exact view a reviewer received. A reader can question an unrecognised cell immediately. A reliable claim that a particular forecast changed requires more information. A link to a statistical series is optional for both.

**Scope and status.** The placement of `stratbox_forecast` as an extractable sibling under `src/` is a given design constraint. The document contract and authoring flow below are proposals. The existing reader and a prototype mapper isolated **one change in 12 values across 288 layouts** with confirmed headings. The current workspace blocked an unrelated historical edit when just one series was linked. These findings favour selected ranges and per-series links. End-to-end workbook intake and shared approval remain proposed capabilities. All example forecasts and decisions are synthetic.

## Contents

1. **The decision in one forecast** — Follow a question about 117 through a revision, a second author and a later observation.
2. **How much structure earns its cost** — Choose among a retained workbook, selected ranges and a complete model for the same task.
3. **What the existing software can establish** — Locate reusable capabilities and the points where their guarantees end.
4. **The smallest durable document** — Separate ownership, content, review scope, physical evidence and economic identity.
5. **Four ways to bring numbers in** — Specify the interaction, retained material, preview and write boundary for each entry route.
6. **Reading imperfect spreadsheets** — Handle multi-sheet layouts, formulas, dates, scale, gaps, ambiguous text and disclosure.
7. **Matching and explaining a revision** — Establish correspondence, classify changes and resolve concurrent edits.
8. **Useful arithmetic before statistical integration** — Check local claims, distinguish inputs from consequences and explain disagreements.
9. **One optional link to actuals** — Distinguish context, calculation and subsequent evaluation across revisions of the same observation.
10. **Local evidence and counterexamples** — Reconstruct the experiments, compare outcomes and identify what each control proves.
11. **The editor and package boundary** — Define shared actions, responsibilities and behaviour when a capability is missing.
12. **Implementation order and acceptance** — Deliver a useful first route and set testable conditions for extending it.
13. **External sources** — Identify the independent evidence behind particular design choices.

## 1. The decision in one forecast

### 1.1 What the colleague needs to see

An analyst sends a lending outlook for 2027–2029. In the base scenario the corporate portfolio at the end of 2028 is **117 trillion RUB**. The alternative has **120**. A colleague selects 117 and asks which rate assumption supports it. The analyst moves both rows and columns, revises the assumption and changes 117 to **115**. The most useful first screen is short.

> **Corporate lending · Base · End of 2028 · Trillion RUB**  
> 117 → 115, down 2. Alternative remains 120.  
> The author now expects rates to stay higher. The previous assumption was that rates would decline.  
> One entered amount changed. Two annual growth rates changed as a result.  
> The question was attached to 117. The earlier decision covers the earlier submission.  
> Open both source cells · Read the note change · Review the new submission

This is proposed copy for a mapped and checked example. The qualifier matters. If only two ranges were mapped, report the comparison of those ranges. The rest of the workbook may contain another change. If no ranges were mapped, show the selected original fragment and offer to establish correspondence. Never report “no changes” because a reader extracted no comparable cells.

### 1.2 Four independent histories

| Code | Event | What advances | What remains fixed |
|---|---|---|---|
| H1 | The analyst replaces the workbook and revises the note | A new revision of the same document, linked to its parent | Earlier source, note, anchors and decision |
| H2 | A colleague returns a decision about 117 after 115 appears | The response history of the request for the earlier revision | The new revision still needs its own decision |
| H3 | A second analyst sends a workbook with identical labels, possibly identical bytes | Another document with its own author and lineage | The first analyst's scenarios and revision sequence |
| H4 | A source revises a historical level or the outcome for 2028 | A reference comparison or an explicitly requested recalculation | Both submitted forecasts and the original evaluation basis |

A change to the rates paragraph alone also creates a revision. The committee may have agreed to a conditional path. Keeping every number while changing the condition can change the proposition materially. Treat the note as part of the reviewed content and the conversation as a record about it.

### 1.3 What must be known, and when

To **read and discuss**, retain an identified edition, its author, the authorised view, the accompanying explanation and a stable way to point into that view. To **compare a number**, add a confirmed local definition, scenario, period, unit, value state and correspondence between editions. To **check a calculation**, add operands, a rule and its applicability. To **make a claim about published historical data**, add a qualified observation and evidence of when it was available. Each step should buy a visible capability. None requires universal registration of the analyst's rows.

## 2. How much structure earns its cost

### 2.1 Three answers for the same workbook

| Code | Approach | What happens to 117 and 120 | Cost, risk and best use |
|---|---|---|---|
| W | Retain and view | A reader can cite `Central!D5` in the first edition, inspect a saved fragment and compare two originals side by side. The application cannot assert that `C6` in the next edition means the same thing. | Lowest author effort. Manual comparison grows with the number of questions and submissions. Appropriate for a one-off opinion, an unusual sheet or a narrative-led decision. |
| R | Retain and map selected ranges | Confirm two scenario roles, local row definitions, the year-end header and the scale. Follow 117 → 115 and 120 → 120 even after a reorder. Keep all other material readable within its disclosure scope. | Mapping and exceptions take work once per stable layout, followed by review on each import. Best default for repeated review of a small number of claims in a complex model. |
| M | Structure a declared model completely | Specify the required coordinates, definitions, dependencies, primaries and tolerances. Derive and check growth, completeness and aggregate consistency across the declared model. | Higher setup and maintenance cost. Best for recurring comparable returns, controlled templates or a rule that must hold across the entire submission. |

For M, “complete” refers to the declared scope of the economic return. It does not imply a faithful reconstruction of every worksheet, formula, link, chart or calculation setting. A full model still benefits from retaining the source. W, R and M can coexist in one document. An analyst can map one table, apply a complete rule set to a subset and leave the assumptions sheet visual.

### 2.2 Permission to act follows the evidence available

The table describes evidential prerequisites. Access rights and an authorised request are additional conditions for every review or release.

| Code | Action | W · Original | R · Selected | M · Declared model |
|---|---|---|---|---|
| A1 | Review an edition and its explanation | Yes, for the disclosed material | Yes | Yes |
| A2 | Comment on a cell, block or paragraph | Fixed fragment or quote | Fragment and local key | Fragment, key and related rule |
| A3 | Recognise a moved number in another edition | Manual confirmation | Unique confirmed matches | Unique matches under the model and migration rules |
| A4 | Claim a change of value | Human assertion only | Comparable mapped keys with stated coverage | Comparable declared keys, including absences |
| A5 | Run arithmetic checks | Only explicitly supplied operands after local selection | Where definitions and operands suffice | All applicable rules, with skipped and failed checks visible |
| A6 | Request a decision | Exactly the document or excerpt as disclosed | Exactly the view and any named mapped claims | The declared return with its validation report, if required checks pass |
| A7 | Claim all required inputs are present | No | Only against a predeclared subset | Against the complete expected set |
| A8 | Compare authors or create a summary | Juxtapose originals | Align confirmed intersections | Align compatible definitions and explicit scenarios |
| A9 | Attach an external observation | First identify a row or claim | Optional per mapped series and purpose | Optional per declared series and purpose |

A reviewer can agree with a submitted document in W without the application certifying its arithmetic. A request to attest a complete numerical return requires M or an equivalently complete declared scope. Downgrading a failed M check to W requires an explicitly different request and a visible change of scope. An importer must never perform that downgrade automatically.

### 2.3 Alternatives that remain useful

**Keep the review entirely in Excel.** This is a credible baseline for a small group reviewing one stationary file. Spreadsheet comparison tools can inspect file-level differences [S1]. A coordinator can keep named copies and write a decision next to a filename. With frequent reordering, independent submissions and revised explanations, the coordinator has to reconstruct correspondence and the decision target. The test in §10.2 measures exactly that gap. It compares a simple address join, without benchmarking any commercial comparison tool.

**Make the template mandatory.** This is preferable when the initiator defines every field and the cost of an omitted field is high. A workbook from another analyst would require re-keying, including information irrelevant to the question. Offer a template with stable identifiers as a fast path. Let the analyst carry an atypical range alongside it.

**Infer the whole workbook.** Heuristics can suggest likely tables and save time. A unique match on the text “Total” can still be wrong after a perimeter change. No confidence threshold establishes that two business definitions coincide. Use inference to rank suggestions, measure corrections and abstain on conflict. The release criterion is zero silent substitutions on the acceptance set, with abstentions counted separately.

**Choosing at the margin.** Record onboarding time, correction time per cycle, time to answer a disputed number and the number of false or unresolved matches. For a stable table, mapping pays back when the setup cost plus recurring review and exception costs falls below the cost of repeated manual reconciliation. If structure drifts every month, W with a few explicit anchors can remain preferable. If many analysts must supply the same complete matrix, M can remove repeated mapping. No user-time estimates were measured in this study.

## 3. What the existing software can establish

### 3.1 Physical evidence is available before a forecast exists

The following observations apply to the code examined on 29 December 2026. A workbook can be opened locally without a statistical database. That useful result belongs to the spreadsheet readers. A separate forecast intake step must still retain the original and its confirmed interpretation together.

| Code | Current operation | Reuse | Gap at the forecast boundary |
|---|---|---|---|
| C1 | `preview_workbook` | Bounded rectangle, sheet list, input identity, truncation and the value basis | The OOXML route presents saved values. A stale formula can look exactly like a literal. |
| C2 | `probe_workbook` | Sheet inventory, visibility, extents, merged ranges, formula counts and bounded anchors | A small anchor window can miss a whole table. The structural scan can still be expensive. |
| C3 | `command.workbook.decode` and `read_workbook_cells_stream` | Physical position, numeric token, decoded value and type, number format, formula and attributes, sheet visibility, merges and source identity for supported XLSX | Physical completeness says nothing about forecast meaning, cache freshness or intended audience. Sheet selection needs an actual selector. |
| C4 | `ForecastDocument`, `CellKey`, `NoteBlock` | Typed local indicators, scenarios, periods, exact decimal entries, rules and identified note blocks | A document requires indicators and scenarios. Its cell key omits source sheet, range and local table namespace. W needs a document outside this numerical model. |
| C5 | `preview_rectangle`, `preview_headings`, `preview_patch` | Explicit locale, additions, replacements, clearances, skip counts, validation and draft conflict detection | Header matching assumes a rectangular text convention. A patch carries an expected counter but has no binding to the target document or captured source. |
| C6 | `ForecastWorkspace`, `SqliteForecastRepository`, `make_revision` | Draft history, conditional save, undo, content-based seals and re-evaluation | An authored content identity can recur. It cannot identify a particular request, recipient view or decision. Original workbook bytes and the import interpretation are outside this seal. |
| C7 | `lending_forecast`, `evaluate`, `select_authority` | Calendar-aware rules, optional detail, required cells, findings, alternate values and explicit authority | The preset imposes its own required levels and units. It is a useful profile, too restrictive for a partly recognised return. |
| C8 | `load_facts` and `resolve_revisions` | Exact accepted dataset, selection checks, scaling and separate history policies | The consumer checks the observation period. The consumer still needs evidence linking the selected issue and its eligibility to the requested cutoff. |
| C9 | `render_xlsx` and `ForecastWorkspace.export` | A generated workbook with draft or revision information, trace, checks and an optional note | Filtering the main table can leave other material visible. Rounding can discard precision. Its bytes cannot stand in for the submitted workbook. |

The most promising reuse is to carry physical cell evidence into a **small local interpretation**. Requiring every upload to complete a statistical ingestion pipeline would add a second, unrelated meaning to “accepted”. Admitting bytes to a reader, accepting a mapping, freezing a forecast and approving it are four different actions.

### 3.2 What an author can already do on Windows

The examined Windows panel opens a local draft by identifier and creates a three-year lending example with base and alternative scenarios. It supports a selected horizon, numeric locale, rectangular or header-based clipboard input, clearance, undo, authority selection, note editing, sealing and export. The paste dialog shows a count, indicator, period, old and new values and findings. The selected scenario is implicit in the parent window. The revision selector supplies an export target.

The inspected controls lack a general workbook intake, a comparison of sealed revisions and a second person's decision. The table also uses the document-wide historical cutoff. A new import flow should keep the familiar operations and add a persistent source pane, explicit destination and scope, and a way to reopen a particular revision for reading. A file picker feeding the current paste routine would discard precisely the source information needed in a dispute.

### 3.3 Necessary changes in emphasis

The structured editor works well once people have already agreed on the indicators. For an incoming workbook, the earlier question is whether they mean the same thing by a row. Make that agreement small and visible. A named factor can remain an identified paragraph until a link to a claim becomes useful. The ability to enter a path manually should survive the loss of a facts provider, a calculation rule or an optional template. An error in an optional feature should constrain the claim that relies on it.

## 4. The smallest durable document

### 4.1 Objects created on demand

The proposed model has a small mandatory part. Opening a workbook for local inspection can be transient. Saving a first reviewable edition needs D1–D4 and, for an actual request, D9. D5–D8 add meaning only where the author needs it. Several of these responsibilities can share one record.

| Code | Object and identity | Minimum retained information |
|---|---|---|
| D1 | Document | Stable document ID, kind, title, responsible author, origin and optional relation to another document. The current draft and preferred edition are pointers. |
| D2 | Capture | Capture ID, source kind, exact material or durable authorised reference, media type, length, digest, supplied label, contributor and acquisition time. Reuse identical bytes without merging owners. |
| D3 | Revision | Document ID, immutable revision occurrence ID, parent, author and time, content identity, ordered capture references, note, scope, interpretation, overrides, adopted calculation inputs and frozen reviewed results when present. |
| D4 | Presentation | Identified view of one revision, included ranges and text, display rules, omissions, dependency disclosures, exact retained rendition or equivalent frozen view data and digest. |
| D5 | Scenario and series definitions | Document-local IDs, labels, table or dimension scope, definition, stock or flow basis, unit, scale and permitted periods. Bind each definition to its revision. |
| D6 | Mapping and cell evidence | Mapping identity, selected areas, header roles, aliases, transformations, confirmation, expected set, local keys, value states and the exact source anchors used. |
| D7 | Rule and result | Rule identity, primary and alternate values, operands, precision, tolerances, coverage, deviations and disposition. |
| D8 | Reference use | External observation identity and vintage, purpose, transformation, admissibility evidence and frozen operand when used. |
| D9 | Review target | Request identity, exact document, revision, presentation and declared decision scope. Questions and decisions refer to it separately. |

The raw workbook belongs to the author's retained evidence unless it was explicitly included in the disclosure. For a restricted view, the recipient needs the actual reviewed fragment and note, its scope and a stable reference. The full source may remain inaccessible. Loss of the source later then limits independent verification, which should be visible. A path on the sender's machine is never sufficient for reopening.

### 4.2 Three identities for one number

| Code | Question | Example |
|---|---|---|
| I1 | Where did this value occur? | Capture A, visible sheet `Central`, cell `D5`, heading `Year end`, column `2028`, row `Business loans`, unit `tn RUB`, token `117`. Retain the sheet reference within A and the surrounding fragment. |
| I2 | What claim does the author mean? | Document A, loan balances, corporate segment, base scenario, calendar year 2028, closing stock, agreed perimeter, RUB. Local definitions supply the dimensions. |
| I3 | What did a recipient see and decide? | Request Q, revision R1, presentation P1, selected claim or quoted fragment, display 117 trillion RUB, accompanying assumption and scope. |

The local key for comparison is `(document, table or dimension scope, series, scenario, period)`. The period records start, end, frequency, calendar and observation basis. A definition check must also confirm instrument, perimeter, unit family, price or currency basis and any economically relevant dimensions. A pure scale change can be normalised. A change from end balance to average balance cannot. Preserve both the source coordinate and the interpreted value [S2].

An adapter may assign a unique composite local series ID before invoking the existing three-field `CellKey`. Keep the correspondence explicit and reversible. A sheet that denotes a region, currency, scenario or perimeter contributes that dimension. A sheet that merely paginates a table contributes location only. Shifting every sheet name into a key would turn harmless renames into economic changes. Dropping every sheet name would merge meanings.

### 4.3 Preserve the question even when matching fails

For an unmapped cell or selection, retain the capture, sheet locator, range, clipped view, nearby headers, selected text or value, formatting context and the exact revision. For a mapped number, add I2 and its confirmation. For a paragraph, store a stable block ID, the quoted text and enough preceding and following text to distinguish repetitions [S3]. Keep the original anchor immutable. A link to a later counterpart is a separate assertion, with a reason and a state such as confirmed, suggested, ambiguous or absent.

A colleague opening R2 may see “Previously asked at R1, 117. Related value here, 115.” If the two candidate rows overlap in meaning, show the old excerpt and ask the author to select a counterpart, narrow the dimension or leave it unresolved. A repeated quote, split paragraph, missing row or merged segment is a reason to preserve the old target. Similarity cannot relocate an old decision.

### 4.4 Independent authors, summaries and repeat submissions

A new author sending the same file starts a separate document by default. Editing on behalf of the original author needs an explicit target and permission. A fork records the parent revision for comparison. An alternative scenario is an assumption set inside the author's document. Revising a rate assumption can preserve the scenario ID. Replacing a central forecast with a stress case requires explicit reclassification. Neither a shared filename nor a common period makes a second author's path a scenario of the first.

A side-by-side summary can be a saved selection of exact revisions with an explicit crosswalk. A published summary has its own author, revision, included and excluded members, matching decisions, treatment of gaps and method. For example, 115 and 109 give 112 under an explicitly chosen equal-weight arithmetic mean for two compatible central forecasts. Averaging one author's base 115 with that author's alternative 120 would answer a different question. Duplicating that author's weight by including both is unjustified. Incompatible perimeters, scenario definitions or cutoff policies should remain visible in separate columns. A changed input triggers a proposed refresh. No input author thereby endorses the aggregate.

## 5. Four ways to bring numbers in

### 5.1 The entry choice sets the meaning of absence

| Code | Entry route | Author confirms before applying | Evidence to keep |
|---|---|---|---|
| U1 | Open XLSX as a new document | Workbook inventory, readable scope, note and optional areas to recognise. Default to the original view. | Exact uploaded bytes, capture details, visibility and diagnostics, chosen fragment, later mappings and overrides |
| U2 | Paste a range | Destination document, draft, table, scenario, locale, starting cell or header mode, shape, units and clear policy. Default to a sparse patch. | Submitted text with tabs, quotes and line endings, relative grid, parse choices, preview and accepted operations. A paste alone has no verified source workbook or Excel address. |
| U3 | Create from a template | Template content, scenario names, horizon, local indicators, primary inputs, required set and rules. Default to empty inputs. | Frozen template definition, stable field IDs, overrides, values, note and results. Any sample data remain examples until deliberately adopted. |
| U4 | Receive a changed workbook | New independent document, fork or update of a named parent. For an update, confirm mapped scopes, prior correspondence, omitted keys, local overrides and note changes. | New immutable capture, exact parent, current draft basis, old and new maps, conflicts, exclusions and the approved change set. Keep the prior material. |

For a workbook returned from a template, embedded identifiers are useful hints. Verify scope, uniqueness and definition against the issuing template. Copied sheets can duplicate identifiers. Removed hidden metadata can make an apparently familiar return ambiguous. Treat a generated export edited in Excel as fresh source material, even if its Basis sheet names an old seal.

### 5.2 The author sees a preview before any replacement

1. **Identify the destination.** Show the document, author, base revision, draft state and whether this is an independent return. Put the scenario and unit in the preview itself. A wrong destination should be obvious even when the editor behind it is hidden.
2. **Inspect the source.** Show sheet names, visibility, candidate tables, formula and error counts, merged headings, detected date system, clipped areas and unexamined content. Offer a range picker and a way to continue with the original only.
3. **Confirm meaning.** Offer a side-by-side source and interpretation. Let the author choose row labels, multi-level column headers, units, scenario role, period basis and included cells. Use remembered mappings as suggestions. Show normalised examples before applying the same choice to a block.
4. **Review the candidate.** Separate authored changes, derived consequences, notes, moves, representation changes, skipped cells, outstanding conflicts and omitted areas. Include the old and new addresses, token, unit, interpreted value and reason on demand. A short list of disputed changes should fit above the details.
5. **Apply once or cancel.** Confirm the exact change set against the same basis. An import can produce a draft with findings. A blocked interpretation cannot be included as an accepted numeric change. Saving an original alone remains a separate action.

A preview for the worked case, with both mapped blocks selected, could read as follows.

| Code | Display line | Action |
|---|---|---|
| P1 | Update the author's lending outlook from R1. Two visible tables, 12 expected values, 12 matched. Cover outside comparison. One hidden sheet excluded from the recipient view. | Check destination and scope |
| P2 | Base · Corporate · End 2028 · trillion RUB · `Central!D5` 117 → `Central!C6` 115 | Inspect the old and new fragments |
| P3 | Alternative · Corporate · End 2028 · trillion RUB · `'Other path'!D5` 120 → `'Other path'!C6` 120 | Show under moves, exclude from numerical changes |
| P4 | One entered amount changed, 11 equal, 12 moved, zero unresolved. The movement count overlaps the value counts. | Expand a separate layout comparison |
| P5 | Two calculated values affected. The rate assumption changed in the note. | Inspect both growth calculations and paragraph changes |
| P6 | Apply one replacement, the revised note and new source links together. Keep R1 available. | Apply to draft, revise mapping or cancel |

If only the note changes, offer **Save revised explanation** even with zero cell changes. If a replacement has the same mapped values but different source material, offer **Retain as a new source edition** with the reported scope. A byte-identical repeat of the same intake can reuse its receipt. Intentional resubmission to another recipient is a new request.

### 5.3 The preview is a commitment to a specific operation

The proposed application accepts a prepared import ID and confirmation. It resolves the target from that plan. A caller cannot supply a different document at apply time. Bind the plan to the workspace identity, document, parent, draft counter and content, input digest, selected ranges, mapping and policy, locale, unit conversions, rule set, note, reviewed before-values and proposed after-values. A durable request ID distinguishes a retry from an intentional later import. Recheck authority at apply time.

```text
prepare
  capture immutable input and read the named draft
  resolve the expected keys before reading candidate values
  build a proposed change set, its consequences and its exceptions
  retain the exact plan that produced the preview

confirm
  check authority for this request and the intended result
  if this request already committed, check the plan identity and return its receipt
  verify the selected target, parent, draft content, source and confirmed interpretation
  reject a changed basis or unresolved operation and offer a fresh comparison
  record the new draft, evidence links, note, undo information and receipt atomically
  expose the new head only after its retained material is readable
```

If bytes and metadata use separate stores, stage immutable bytes first, verify them, then conditionally publish a pointer and a receipt in one authoritative write. Unreferenced staging material can expire under a retention policy. A failure after a possible commit requires receipt lookup. Cancellation before commit leaves the old head intact. Undo restores the previous interpretation, note and values as a new draft state. It preserves any already submitted edition.

## 6. Reading imperfect spreadsheets

### 6.1 Treat layout as evidence for a proposed interpretation

A workbook can start with an empty cover, an instruction page or assumptions. Present an inventory before selecting a table. Retain the original sheet order, names, visibility, physical coordinates and capture-relative sheet references. Tab order is a poor scenario identifier. If the file contains filters, hidden rows or columns, outline groups or unsupported visual material, distinguish known visibility from unknown visibility. The examined cell model carries sheet visibility. Inspect row and column visibility separately before promising a visible-only extraction.

Use one or more rectangular areas with explicit roles for the first implementation. A header can span several rows. For example, a merged `C3:E3` supplies “Year end” to the three years directly beneath it. Combine the two header levels only within the confirmed span. A blank inside a merged title is different from a missing data cell. Avoid propagating a label through gaps between sections. Treat repeated totals, subtotals, units in side columns, footnotes and parallel blocks as separate mapping questions. A merged body cell crossing periods remains a fragment until clarified.

A useful fallback for a difficult workbook is to select a single number, label its row locally, confirm the period and unit, and leave the rest visual. This gives the reviewer a durable answer without demanding a full parser. A complex repeated layout can justify an optional saved mapping or a controlled template later.

### 6.2 What counts as a number

| Code | Source observation | Proposed default and explanation |
|---|---|---|
| V1 | Literal numeric cell | Preserve the stored numeric token, decoded value and format. Compute in decimal under an explicit precision policy. The token describes file contents, which can differ from the user's original keystrokes. |
| V2 | Numeric text | Keep text and parsed candidate separately. Require a declared locale. `1,234` can mean 1.234 or 1234. Keep identifiers such as `0012` as text. |
| V3 | Explicit zero | Import zero as a value. A zero denominator makes the corresponding ratio undefined. |
| V4 | No physical cell, styled blank, empty string, omitted column or outside selection | Preserve the reason. In a sparse paste, blank means skip. In a replacement scope, previously populated cells now missing require an explicit choice. An omitted trailing field differs from a supplied blank. |
| V5 | Dash, suppressed item, unavailable value, boolean or spreadsheet error | Retain the original state and token. Map a missing-value code only by a declared convention. Exclude from arithmetic until admissible. |
| V6 | Formula with a saved value | Retain formula, attributes, saved type, value and location. Show “Saved result, calculation unverified”. Require explicit adoption or replacement for a numeric claim. |
| V7 | Formula with no saved result, empty result or error | Show a distinct unresolved result. Never interpret as an instruction to erase an earlier level. A formula object can exist even when its expression text is empty. |
| V8 | Explicit clearance | A separate operation names the exact previous claim and consequence. Record the resulting missing state with a reason. |

Report two balances. For every intended target, classify one outcome such as equal, changed, added, cleared, missing or unresolved. Separately account for source candidates, including extra keys, skipped blanks, exclusions and duplicate candidates. A single “skipped” count hides too many cases. An incomplete required scope stays incomplete even if all surviving values parse.

### 6.3 Formula evidence and the stale-cache problem

A formula and its last calculated value occupy distinct parts of a spreadsheet cell [S4]. Reading saved values is useful for opening a workbook quickly [S5]. In the local control, a submitted expression `110+5` had a saved value of 117. The deliberately simple independent calculation gives 115. A reader returning 117 did its job correctly. An importer declaring that 117 had been recalculated would be making an unsupported claim.

| Code | Strategy | Judgment |
|---|---|---|
| F1 | Import the saved result silently | Fast, but loses the distinction above. Unsuitable for an adopted forecast. |
| F2 | Refuse every workbook containing a formula | Easy to specify. Blocks unrelated literal ranges and prevents useful discussion of the original. |
| F3 | Keep expression and cache as evidence, require a decision only for affected claims | Recommended. Permit an explicit author assertion of a value, a values-only replacement or a refreshed submission. Label the assertion and retain the original. |
| F4 | Recalculate in a controlled compatible engine | Possible later for a declared subset. Requires a separate capability, dependency and external-link policy, engine identity, error handling and comparison against reference outputs. |

For an expression with an unverified cache, offer “Show original”, “Use 117 as my stated amount” or “Supply a replacement”. An author assertion establishes responsibility for the number. It does not validate the formula. When an independent local rule contradicts it, preserve both and show the discrepancy. A refreshed file is a new capture even when the saved amount agrees. A text change in the expression can reflect a moved operand. Compare the referenced claims and the operation before declaring a method change. Unchanged text can bind to a different input after a reorder. Flag any unresolved dependency and show changes in the saved result separately. Shared formulas, arrays, spills, volatile functions and external dependencies can exceed the available evidence. Keep those claims qualified.

### 6.4 Dates, period meanings and units

A date-formatted serial depends on its workbook date system [S6]. A column displaying 2028 may contain a number, a date, a fiscal label or a text range. Confirm the calendar, interval, frequency and whether the row describes a close, flow, average or change. A December close can support a year-end stock comparison under a declared rule. A December flow cannot stand for annual volume. Monthly, quarterly and annual inputs can coexist without forcing detailed entries below an annual forecast.

Record the source unit, multiplier, target unit and transformation. For monetary levels the example uses `base amount = stored amount × source multiplier` and a separate display divisor. Thus 117 trillion RUB and 117,000 billion RUB compare equal. Retaining 117 while changing only the unit to billions gives 0.117 trillion RUB. A thousandfold change across a block should trigger scale review before acceptance. A different currency needs an explicit conversion basis, quote direction and date. A percent-formatted numeric 0.0625 and pasted text `6.25%` can both represent 6.25%. Applying the percent conversion twice is an error. Distinguish percentage points, percentages and dimensionless fractions.

### 6.5 Read and disclose deliberately

**Admission.** Start with supported XLSX and plain tabular text. Check actual container and supported parts, compressed and expanded sizes, member and cell counts, text lengths, time and memory limits. Apply a bounded reader and an isolated worker where the receiving environment requires one [S7]. Keep formulas and links inert. Avoid automatic refresh, program execution or external retrieval. Encrypted, malformed, unsupported or over-budget inputs get a specific explanation and a route to provide a supported excerpt. Preserve an opaque attachment only when allowed. Passing a structural test is insufficient to declare arbitrary content safe.

**Preservation.** Keep the received bytes. Saving through an editor can lose unsupported objects [S5]. A grid preview should state its limitations for charts, conditional formatting, precision, filters and layout. If exact appearance is consequential, the author can attach a fixed rendition and identify it in the request.

**Disclosure.** Choosing a rectangle for comparison leaves the rest of the source intact. Sending the source can expose hidden sheets, comments, names, metadata and dependencies [S8]. Default to a preview of the intended disclosure. Offer a deliberately generated excerpt containing only permitted values, note sections and evidence. Enumerate every output tab, trace, check, attachment and dependency. Reopen the generated material and compare its contents with that scope. Export literal text as text. If a full workbook is explicitly included, make its wider contents evident. A clipped view that retains the workbook as an embedded attachment still discloses the workbook.

## 7. Matching and explaining a revision

### 7.1 Match meanings before values

The proposed comparison starts with the requested relation. A successor in the same document, a cross-author comparison and an external observation are different operations. All three can have identical row labels. Only the first may update the existing draft.

1. **Fix the comparison scope.** Identify both revisions, selected tables and scenarios, expected keys from the prior agreement or template, presence rules and the role of each sheet. Do this before dropping invalid cells. Preserve both the original and the new inventory.
2. **Build candidates.** Prefer validated stable template IDs, then confirmed local mappings with consistent header context and dimensions. For a new layout, propose candidates from headers, units, adjacency and prior anchors. A coordinate or value can help a person investigate. Neither establishes identity.
3. **Prove uniqueness on both sides.** Index keys to lists of source occurrences. Reject duplicate targets, competing source rows, unresolved headers and unconfirmed definition changes. Two equal numbers still collide. Report a split or merge as a structural change unless a new explicit aggregation is approved.
4. **Compare states and definitions.** Confirm compatible period bases, units and transformation before comparing amounts. Classify formula status and provenance independently. Keep the prior value visible if the candidate is unavailable.
5. **Compare authored content first.** Compute exact deltas on compatible typed values. Compare corresponding notes, scope and rule definitions. Recompute affected outputs separately with the declared precision and basis.
6. **Emit links and exceptions.** Retain both source anchors and the reason for each match. Surface unmapped areas and changes outside the numerical scope as unknown or unexamined. Ask for explicit confirmation when the old map no longer fits.

Use a sparse index built in a single traversal of each selected sheet. For two uniquely keyed collections of sizes n and m, a hash join takes expected linear work in n + m plus the cost of the reported changes. Candidate generation over ambiguous labels can grow quadratically. Bound it to the relevant table and compatible dimensions. The current `SheetCells.cell` searches a tuple on each call. Calling it for every coordinate in a large rectangle would undo the benefit of the index. The test mapper builds a position index once.

### 7.2 Report change types independently

| Code | Comparison | What the reviewer should see |
|---|---|---|
| DLT1 | Same key, different address, same value | Moved. Keep the link and suppress noise in the default numeric view. |
| DLT2 | Same key, different normalised amount | Before, after, unit, signed change, and both source fragments |
| DLT3 | Same amount, changed precision, label, unit scale or formatting | Representation changed. Report material precision changes even where the numerical difference is zero. |
| DLT4 | Two different values both display as 117.00 | Show the precise change. A separate rule can classify it within tolerance. |
| DLT5 | Known to missing, error, formula uncertainty or omitted scope | Show what prevented comparison. Offer keep, clear with reason, remap or exclude with explicit coverage. |
| DLT6 | Different definition, perimeter, currency or time basis | Show a break in comparability. Do not calculate a misleading delta. |
| DLT7 | Note, assumption, formula, rule, primary choice or reference changed | Show the changed basis even if the amount stayed equal. |
| DLT8 | A dependency changed and a computed result followed | Label as a consequence, with the input that caused it. |
| DLT9 | Source bytes differ outside recognised content | State that recognised values agree and the remaining content was outside the comparison. |
| DLT10 | New, deleted or ambiguous key | Distinguish intentional scope change from failed extraction. Require a disposition for every previously required key. |

An import can have zero numeric changes and still require renewed review. Conversely a layout-only change can leave all confirmed economic claims equal. The previous request still points to the exact previous material. A workflow may allow a shorter review of a verified equivalent view under an explicit policy. The default here carries no decision forward.

### 7.3 When the spreadsheet and the local draft both changed

Use a three-way comparison with the last common source projection B before any local overrides, current local draft L and incoming workbook N. A user's local correction must survive the next spreadsheet refresh. Apply this table only after confirming identical meaning and comparable states.

| Code | B | L | N | Proposed outcome |
|---|---:|---:|---:|---|
| J1 | 117 | 117 | 115 | Propose 115 from the workbook |
| J2 | 117 | 116 | 117 | Retain the local override 116 and show the source still says 117 |
| J3 | 117 | 115 | 115 | One value, two agreeing origins. Preserve both origins. |
| J4 | 117 | 116 | 115 | Conflict. Show all three amounts, select one or enter a reasoned alternative. |
| J5 | 117 | 116 | blank | Unresolved absence. Preserve 116 until the author decides. |
| J6 | unknown | 116 | 115 | Require an identified parent or compare as separate submissions. |

After resolution, keep the incoming source value and any local override separately. In J2 the new common source remains 117 even though the draft shows 116. Using 116 as the next source baseline could silently erase the override on the next identical import.

Apply the same logic to each identified note block. Reordering paragraphs is separate from changing words. If both sides changed the same paragraph, show both. Do not silently combine sentences that express different assumptions. A mere draft-counter check prevents some stale writes but cannot recover the common base or establish that a returned file descends from it.

## 8. Useful arithmetic before statistical integration

### 8.1 A local rule needs local meaning

A row can be defined for one document. Require a quantity type, period convention, unit, scale and operands only when a calculation needs them. Use a short vocabulary of named checks with known inputs and output. A reviewer should be able to see the arithmetic behind every warning.

| Code | Local calculation | Preconditions and example |
|---|---|---|
| L1 | Level change and year-on-year growth | Absolute change requires comparable levels. From 0 to 105 it is +105. Relative growth also needs a nonzero corresponding prior level. At 105 → 115, growth is `100 × (115 / 105 − 1) = 9.5238%`. |
| L2 | Closing stock | The component ends at the target close. December 105 against annual 100 is a discrepancy of −5 using entered minus derived. Summing monthly balances is invalid. |
| L3 | Period flow | The contributing intervals tile the period exactly once. Annual 12 against quarterly sum 11.5 gives +0.5. A missing quarter is incomplete coverage. |
| L4 | Compounded changes | Consecutive non-overlapping growth rates on the same basis. Four increases of 10% yield 46.41%, using the product of growth factors. |
| L5 | Weighted mean or ratio | Matching periods and compatible units, valid weights, nonzero total weight or denominator. Recompute a share from its components where appropriate. |
| L6 | Level from growth | An explicitly supplied or pinned base times one plus the growth fraction. Mark the level derived and expose the base. |
| L7 | Cross-row reconciliation | Declare a partition before summing components. For currency conversion specify local amount, foreign amount and local currency per foreign unit for a common date. A row already converted requires a different rule. |

L1–L6 overlap existing methods. The current sum method validates temporal components of one indicator. A generic component sum across independent rows needs a separate declared rule. The current foreign-currency total is a particular three-input calculation. A free-form spreadsheet formula language would substantially widen the scope.

### 8.2 Preserve the analyst's choice when calculations disagree

For every test, retain expected inputs, present inputs, declared primary, independently computed alternative, precision, signed difference, threshold and disposition. For a rule with absolute tolerance a and relative tolerance r, the examined evaluator uses the larger of a and `abs(derived) × r`. Display rounding is separate. A missing operand, a rule that was never requested, a skipped check and a successful comparison should have distinct states.

An analyst can save a draft with a discrepancy. For a required assertion, block certification until resolved or explicitly qualified according to the agreed rule. When the analyst chooses a primary, keep the competing amount and the reason. A derived output that was explicitly chosen must retain its dependencies. If a necessary period is missing, report that dependency. Avoid converting missing inputs to zero or filling new months simply because the grid expanded.

### 8.3 One input change explains two further changes

With base levels 105, 117 and 130 the derived annual growth rates for 2028 and 2029 are approximately **11.43%** and **11.11%**. Replacing only the middle level by 115 gives **9.52%** and **13.04%**. The first denominator is still 105. The second denominator has fallen to 115. A display of three unrelated edits would misrepresent the author's action. Show the one replacement first, then the two consequences, then the note. For 2027, a missing 2026 base leaves that growth rate unknown while the entered level stays readable.

## 9. One optional link to actuals

### 9.1 Three uses with different consequences

| Code | Use | Frozen information | Effect of a new source issue |
|---|---|---|---|
| O1 | Show context next to a forecast | A labelled side value and its provenance in the current view. Freeze the displayed snapshot if included in a submission. | Offer a newer side value with date and difference. The old submitted view remains reproducible. |
| O2 | Use a selected observation as an operand | Exact accepted observation, transformation, availability proof, dependency, rule and adopted result inside the revision | Offer a restatement with a new basis and explain its consequences. Replaying the old edition uses the old operand. |
| O3 | Evaluate a past forecast | Forecast revision, scenario and horizon, outcome definition, first-release or later vintage policy, observation and error convention | Create another evaluation. Preserve the earlier comparison and both forecasts. |

An unlinked row supports ordinary reading, editing, import, review and local arithmetic. An absent provider disables discovery or refresh. A retained operand can still support replay if available and authorised. If the evidence is missing, preserve the displayed edition and mark the calculation unreproducible to that extent. An unlinked value is neither a zero nor a failed forecast.

### 9.2 The minimal reference contract

| Code | Required when applicable | Reason |
|---|---|---|
| B1 | Target local series, relevant dimensions and scenario scope, purpose and selected source series | A filter selecting exactly one row can still select the wrong economic quantity. |
| B2 | Source and target periods, endpoints, calendar, frequency, close or flow basis, alignment and coverage | Prevent accidental comparison of a monthly observation with a full-year flow. |
| B3 | Native token, value state, unit, multiplier, transformation and resulting value | Make rescaling, aggregation and conversion checkable. Preserve reported, estimated, reconstructed and derived status. |
| B4 | Source issue and revision, observation identity, exact dataset or retained value reference and row evidence | A revised publication can have the same number. |
| B5 | Availability date or instant with precision and zone, information cutoff and selection policy, local receipt or knowledge evidence when claimed | An observation period ending before a cutoff does not prove publication by that cutoff [S9]. |
| B6 | Selected candidates, exclusions or tie decisions, scope completeness and proof of the requested criterion | A permissible pin is weaker than the latest eligible observation. An incomplete history cannot establish the latter. |
| B7 | Role of the link in the submitted view, adopted operand, dependency and optional evaluation record | A changed external reference should have only the effect requested. |

For a strict “published by” selection, require trustworthy source availability no later than the declared boundary. For “known here by”, use the relevant local knowledge history and its ordering. A receipt today cannot prove local knowledge last month. For an intraday decision, a day-only publication date can be inadequate. Reject unknown chronology for the stronger claim, explain why and allow a clearly labelled manual assumption if the task permits it. Explicitly pinned inputs and deliberately restated inputs should remain distinguishable.

A link applies to a **specific use**. A historical operand is read-only in its own role. The author can enter a separate estimate for the same period and compare it with the observation. Locking every row through a common date makes a single verified series dictate what the analyst can say about another one. That is the most consequential mismatch with the present workspace observed in §10.5.

### 9.3 Exercise the link on just corporate lending

Use an annual corporate close of 100,000 billion RUB for 2026, available on 8 January 2027. Convert it to 100 trillion RUB. For a forecast issued on 15 January, the 2027 level 105 implies growth of **5.00%**. A correction to 102,000 billion on 20 February permits a restated growth rate of **2.94%**. Keep the level 105 when the level is primary. If 5% growth is primary, the corrected base instead implies a new candidate level of **107.1**. Report which assumption was held fixed. Neither choice changes the historical edition.

For O3, suppose the first observed 2028 close is 116 and a later revision says 114. Define error as forecast minus outcome, in trillion RUB. The forecast of 115 has errors **−1** and **+1**. The forecast of 117 has **+1** and **+3**. Both pairs are valid for their named outcomes. Selecting the more favourable issue after seeing the results would change the evaluation question. A conditional alternative remains conditional. Do not silently score it as the author's central prediction.

## 10. Local evidence and counterexamples

### 10.1 What ran

**Current** denotes an operation executed on the examined implementation. **Prototype** denotes additional local logic written to test a proposed contract. **Interpretation** states the inference. The distinction is important because joining two working primitives with a test mapper does not turn them into an import feature.

The local environment was Linux with CPython 3.12.16, openpyxl 3.1.5 and XlsxWriter 3.3.5. The exercised forecast modules, SDK entry, spreadsheet readers and selected supporting definitions were checked against main. Eight existing forecast tests passed, covering calendar and rule behaviour, edits, concurrent draft writes, accepted data, revisions and export. The Windows application probes used its headless application layer with the examined core on the source path. The launch probe used isolated workspace decoders. These are bounded source-level tests.

### 10.2 A workbook without a forecast template or a fact store

**Construction.** Generate a four-sheet XLSX in memory. Put an instruction at `Cover!C8` and no data in its first four rows. On each scenario sheet merge `A2:B2` for the table title and `C3:E3` for “Year end”. Put segment, unit and annual headers in row 4. Use the two labels below with `tn RUB` in column B. Add a hidden `Working` sheet with zero, a styled blank, two formulas with different cache states, an error and a formatted fraction. Use literal numbers in the two selected blocks for the main test.

| Code | Sheet and row in R1 | 2027 | 2028 | 2029 |
|---|---|---:|---:|---:|
| T1 | Central · Business loans | 105 | 117 | 130 |
| T2 | Central · Households | 40 | 43 | 47 |
| T3 | Other path · Business loans | 106 | 120 | 134 |
| T4 | Other path · Households | 41 | 45 | 48 |

**Current.** The top-left four-by-four preview was entirely blank. The workbook probe nevertheless identified all four sheets and the hidden state. An exact-source invocation of `command.workbook.decode` on a variant with a deliberately stale formula returned complete physical evidence. The method-only scope without a selector failed with `workbook.read_profile_unsatisfied`. A ten-cell limit failed with `workbook.cell_limit`. Python audit hooks recorded zero `socket.connect` and `socket.getaddrinfo` events in these three command invocations. This is a bounded observation of those hooks.

**Prototype.** Confirm the sheet-to-scenario mapping and the local aliases for the two segments. Read physical cells into a sparse position index. Use the merged heading and the three annual labels to form period keys. Convert the source multiplier to trillion RUB for comparison. Reject duplicate keys before inserting a second value. Compare the resulting key set against 12 independently specified expectations. For R2 reverse scenario sheet order, reverse both row pairs, reorder columns to 2028, 2029, 2027 and change only T1 for 2028 to 115.

| Code | Comparison | Result |
|---|---|---|
| X1 | Join by sheet name and physical address within the two numeric rectangles | All 12 positions differ. At the old `Central!D5` the new value is a different segment and year. |
| X2 | Join by confirmed scenario, local series and period in the same document | 12 matches, one numerical replacement, 11 equal. `Central!D5` 117 → `Central!C6` 115. `'Other path'!D5` 120 → `'Other path'!C6` 120. |
| X3 | Enumerate both sheet orders, both row orders and all six year orders independently per scenario sheet | `2 × (2 × 6)² = 288` generated workbooks. All 288 returned the single expected change and preserved 120. The two target cells occupied 36 different pairs of positions. |
| X4 | Rename Central, duplicate the corporate label within it, supply a foreign unit or remove the target value in separate variants | The original map reported missing coverage, collision, incompatible unit or unresolved blank. An explicitly updated sheet mapping recovered the rename. |
| X5 | Set the amount to zero, rescale all three T1 levels to billions, or change only the unit label | One replacement to zero, zero economic changes, or three changes by a factor of 1,000 respectively. |

**Limit.** The mapper knew the roles of the headers, two local aliases, allowed scales and expected key set. The test establishes invariance to these permutations under confirmed semantics. It gives no accuracy estimate for discovering arbitrary tables. Independent structural checks on ordinary multi-sheet workbooks also found sparse opening pages, merged headings, formula-heavy tabs, hidden content and cached errors. Those checks informed the controls. The numerical claims in this study use the synthetic fixture.

### 10.3 Dangerous equivalences in a preview

| Code | Current reader or workspace test | Observed distinction |
|---|---|---|
| X6 | Write `110+5` as a formula with an intentionally stale numeric cache of 117 in the selected cell. Compare value preview and physical evidence. | Preview returned 117. The physical reader retained `110+5` and token `117`. The prototype stopped automatic adoption. The independent expected 115 was known from fixture construction. |
| X7 | Read the hidden control row in both modes | Cached preview returned zero, empty, 117, empty, an error and 0.0625. Physical evidence distinguished a styled blank from a formula with no usable result. |
| X8 | Write 31 December 2028 with a year-only format using the two date systems | Physical tokens 47118 and 45656 decoded to the same date. An adjacent numeric 2028 remained an integer. A text identifier `0012` and a boolean retained distinct types. |
| X9 | Read 117.004 and 117.003 with a two-decimal format | Both exact numeric tokens survived. The same displayed precision would conceal their difference. |
| X10 | Parse `1,234` in the two supported clipboard locales, then parse `6,25 %` and `6.25%` in their matching locales | The first text became 1.234 or 1234. Each percentage became 0.0625. A dash failed number parsing. |
| X11 | Paste reordered headings using local IDs, use the unregistered alias “Business loans”, then repeat a year | The six reordered entries matched. The alias produced `forecast.heading_unknown`. A duplicated year produced `forecast.heading_duplicate` even though a valid candidate change was present. Check applicability before displaying an enabled Apply action. |
| X12 | Paste a ragged two-row range, a blank, zero, a formula string or a percent in a money row | The short row was accepted. An explicit trailing blank counted as skipped. Zero was a replacement. Formula text failed numeric validation and the percent failed the unit check. |
| X13 | Replace a whole monetary amount with the same decimal ending in `.00` | The current patch classified a replacement because decimal representations differed. The economic comparison should report equality and a representation change. |

**Additional formula control.** Write `D5*2` at G7 for an operand of 117 and a supplied cache of 234. Move the operand to C6 and put 47 at D5. Changing the formula to `C6*2` preserves 234. Leaving `D5*2` in place yields 94. The physical reader returned the three expressions and supplied caches. Independent multiplication of the referenced literal verified each result. This illustrates both directions of the formula-matching problem without relying on a calculation engine.

These cases explain why a rectangular array of displayed strings cannot serve every purpose. Even two visually blank cells can require different decisions. The richer evidence can be loaded on demand, but it must be available before committing a numerical interpretation.

### 10.4 Structured projection, reopening and repeated content

**Current with prototype input.** Convert the 12 mapped amounts to base RUB before constructing `CellEdit` objects. Create the lending profile for 2027–2029 with two scenarios and no facts. Apply both scenarios and the initial rate paragraph in one patch. Seal, apply the second mapped block and changed paragraph, seal again, then change only the paragraph and seal a third time. Reopen through another `ForecastWorkspace` on the same local database. Export each revision with the three annual periods and read back the workbook separately.

| Code | Observation | Result |
|---|---|---|
| X14 | First patch and second full set of entries | 12 initial additions. The second preview had one replacement and 11 skips. The evaluator changed the entered base level and precisely the two growth rates in §8.3. |
| X15 | Note-only patch and reopening | Zero numeric edits, distinct third seal. The three reopened base/alternative pairs in trillions were 117/120, 115/120 and 115/120. The three notes remained distinct. Exported revision IDs and the two selected levels agreed with the respective seals. |
| X16 | Restore the exact first values and note in draft 4 and seal again | The result had the first seal ID and the original draft number 1. Three distinct sealed contents remained. This is content reuse. An occurrence or request counter cannot be inferred from that list. |

The full lending profile supplied both corporate and retail levels in each scenario. The two selected corporate cells alone would leave other required inputs missing. A partial mapping should be reviewable under its own scope without manufacturing the missing levels. Also, entering bare 117 into a row declared in RUB would express 117 RUB. The example's trillion-unit interpretation came from the mapper.

### 10.5 The one-link test exposes two independent problems

**Current.** Put a single synthetic row at a time into an in-memory evidence store as an accepted `SourceDataset`. Give each row period `2026`, unit RUB and scale one billion. Use an exact accepted reference, a corporate target and a 15 January 2027 cutoff. Construct separate trials for the following inputs. The filter selects the supplied metric. This path deliberately tests the consumer after acceptance, bypassing upstream historical selection.

| Code | Selected row | Result projected under the corporate target | Judgment for a reported corporate observation as published by 15 January |
|---|---|---:|---|
| X17 | Corporate, 8 January, reported | 100 trillion | Eligible under the synthetic dates |
| X18 | Corporate, 20 February, changed amount | 102 trillion | Too late |
| X19 | Corporate, 20 February, original amount | 100 trillion | Still too late |
| X20 | Corporate, availability absent | 100 trillion | Date unproven |
| X21 | Retail, 8 January, explicitly selected by the caller | 50 trillion | Wrong mapping despite uniqueness |
| X22 | Corporate, 8 January, reconstructed | 100 trillion | Different qualification |

All six loads succeeded. The observation identities differed. Evaluation projected a common `fact` origin into both scenarios. The trial does not show that an upstream revision selector would make the same choices. It establishes that an exact reference, a caller-supplied filter and this cutoff are insufficient to establish the stronger claim at the consumer.

**Current.** Use two local stock definitions with unrestricted periods and only X17 in `ForecastFacts`. A 2026 retail edit failed with `forecast.facts_read_only`, as did a 2026 corporate edit. Constructing the document with a 2026 retail entry already present also failed. Both 2027 edits were accepted. The cause is the document-wide cutoff. Simply adding a fact button to this model would fail the independence requirement.

**Prototype.** Keep all 12 entries from R2 and a separately authored retail 2026 value in a local document. Project one corporate reference beside it. Require the exact fixture metric, unit, period, qualification and availability by the requested date. The 2026 retail edit from 35 to 36 trillion was applicable. All 13 entries remained available. A late value, an equal-valued late revision, unknown date, incompatible metric, unit, period or qualification failed the corresponding strict check. Changing the comparison date admitted the February correction, with the growth effect in §9.3. The submitted content identity remained stable. This one-row filter tests eligibility. Proving latest eligible across a complete history remains separate.

### 10.6 Two documents with the same counter and an export with a narrower table

**Current, deliberate caller error.** Create two independent lending documents through `ForecastApplication`. Fill each with two heading pastes and seal each at draft counter 2. A has 117/120, B has 109/132 in the two 2028 corporate cells, using raw test amounts. Prepare the replacement 117 → 115 against A. Deliberately pass B to `apply_preview` with A's preview. The call succeeded. B's draft became 115/132, A stayed 117/120 and B's old seal retained 109. Retrying against B failed on the counter. Changing only A's note also invalidated the old preview against A.

The normal dialog passes its selected document through the operation. This is an application-contract counterexample, with no evidence of a spontaneous GUI misdirection. A race check and a destination check are independently necessary. The first can pass on the wrong document.

**Current, independent export trial.** Enter 117.004 in base 2028, include a note about the alternative, fill the remaining required levels and seal. Request only corporate, base and 2028 with other export defaults. The single Forecast data value read back as 117.0. Checks still had 34 entries, 17 referring to the alternative. The alternative paragraph remained in Note. This is consistent with selecting the main table. It fails a hypothetical promise that only the selected scenario is being disclosed. Test the final representation as a whole.

### 10.7 A minimal handoff and a late decision

**Prototype only.** A disposable SQLite model held pointers, immutable captures, parent-linked revision records and decisions. A prepared candidate included document, parent, workbook identity, mapping label, rate paragraph, typed values and source positions. Compare the recomputed candidate with the confirmed one, then update the head conditionally in the same transaction as the retained evidence. Separate tests exercised the six scalar merge cases in §7.3.

| Code | Disturbance | Observed result |
|---|---|---|
| X23 | Start A and B from identical bytes and identical explanations | One shared capture, two document-specific revisions |
| X24 | Change destination and parent, workbook, note or mapping label after preview, one case at a time | All four attempts required another preview. Neither head moved. |
| X25 | Raise cancellation after inserting the new capture, then apply successfully and repeat the stale operation | Cancellation rolled back both pointer and capture. The successful update advanced A. The stale repeat failed the parent check. |
| X26 | Record a positive answer for A's first revision after its successor exists, then change only the note | Two captures, four revisions across both authors, one decision. Only A's first revision had that decision. |
| X27 | Put A's three revision records and the two synthetic source workbooks into a temporary archive. Read it in a fresh isolated Python process with standard-library imports only. | The reader verified each record and workbook digest, recovered all three note states, 117/120 at D5 on the two sheets and 115/120 at C6 for the later pair of editions. |

This experiment tested record separation and portability of retained evidence. The reader used the recorded values and verified the source bytes. It did not independently rederive the mapping or establish the author's authority. The model had one decision per revision, no real users, no service, no recipient-specific authorisation and no retry receipt. It is insufficient as a collaboration protocol. The full-workbook transfer in X27 was intentional for synthetic data. A restricted excerpt requires its own disclosure check.

### 10.8 Cost of opening a small part of a larger book

Generate five sheets of 400 rows by 20 literal numbers, with value `10000 × sheet index + 20 × row index + column index`, using zero-based indices. Hold the 119,412-byte workbook in memory. Time four local calls per route with a monotonic clock, discard the first and take the median of the next three. Garbage collection occurred before each timed section. Verify the cell counts or starting value independently of the timing.

| Code | Operation | Returned scope | Median wall time |
|---|---|---|---:|
| T5 | `preview_workbook` on the third sheet | 10 by 8 cached values | 230 ms |
| T6 | `probe_workbook` with 10 by 8 anchors | Five summaries covering 40,000 occupied cells | 658 ms |
| T7 | `read_workbook_cells_stream` with a selector | 8,000 physical cells from one sheet and the sheet inventory | 503 ms |
| T8 | `read_workbook_cells` | 40,000 physical cells from all sheets | 1,008 ms |

These operations return different information. The small preview was cheaper here. The inventory probe scanned more structure than the selected-sheet read. An eager sequence of preview, full probe and full decode can repeat substantial work. Reuse an admitted capture and its verified metadata, show the first useful view promptly, and materialise further evidence on demand. A selected sheet is still a whole sheet. No general latency ratio, memory bound or advantage on a formula-heavy single-sheet model follows from three timed samples.

## 11. The editor and package boundary

### 11.1 Keep Excel as the primary modelling tool

The smallest useful built-in editor is a **review and correction workspace**. A viewer alone forces a trip back to the workbook for every disputed unit, mapping or explanation. A spreadsheet clone introduces recalculation, rendering and compatibility obligations before the first question has been answered.

| Code | Author or reviewer task | First implementation | Deliberate limit |
|---|---|---|---|
| UI1 | Open and orient | Workbook inventory, navigation to a saved fragment, pinned headings, source and normalised value, visible scope and limitations | No promise of pixel-identical rendering |
| UI2 | Select and repair a table | Range picker, scenario and unit assignment, period basis, header mapping, local aliases and side-by-side preview | Reuse a confirmed layout with drift checks. Avoid automatic reshaping of the whole book. |
| UI3 | Make small corrections | Direct entry, copy, paste, clear with confirmation, undo and a reasoned override on the selected grid | Preserve source bytes. Show “Source 117 · Author override 115” until a fresh source reconciles them. |
| UI4 | Explain a path | Short identified paragraphs, optional factor links, revision-level text comparison and an author comment on the revision | Full word processing and a factor taxonomy can wait. |
| UI5 | Review changes | Changes first, then affected calculations, exceptions, old and new fragments, questions and an exact decision target | A read-only reviewer needs neither a statistical profile nor a model-building interface. |
| UI6 | Send a known view | Confirm included tables, note, checks and attachments. Freeze and reopen the same view. Provide a separate generated XLSX where useful. | A saved draft, a seal, successful file delivery and agreement remain separate. |

For a material modelling change, let the analyst return to Excel and re-import. Keep a clear distinction between editing an interpretation and changing an original. Requiring dual maintenance of a cell in two live models would defeat the purpose of the workflow.

### 11.2 What belongs in the extractable package

The required initial location is `stratbox/src/stratbox_forecast/`. A subsequent checkout can place the same package at `stratbox-forecast/src/stratbox_forecast/`. The consumer import remains `stratbox_forecast`. The target dependency direction below is proposed. The current implementation is still under `stratbox.forecasting` with an SDK facade.

| Code | Owner | Owns | Dependency boundary |
|---|---|---|---|
| PK1 | Forecast | Document identity, revision and review target, typed local definitions, interpretation, preview validation, change attribution, rules and conditions for a valid decision | Use portable records and supplied capabilities. Persist stable data identities without Python class paths or a local directory as identity. |
| PK2 | Workbook adapter | Capture admission, inventory, physical cells, bounded views, formula evidence and separate presentation output | Reuse the current physical reader through an explicit adapter where installed. It maps evidence into the Forecast contract. |
| PK3 | Optional statistics adapter | Resolve a selected series and prove observation identity, transformation, availability and coverage for the requested use | Translate the core acceptance reference at this boundary. A previously captured forecast can open without this adapter. |
| PK4 | Engine or a local application host | Bind workspace and capabilities, authenticate, enforce access, store prepared requests, order writes, route responses and recover receipts | Forecast specifies what a decision means. The runtime can deliver and record it. |
| PK5 | Desktop and other clients | File choice, clipboard, visual layout, focus, keyboard operations, navigation and confirmation | Invoke the same application operations. Keep matching and calculation policy out of widgets. |
| PK6 | AppDock | Provide the applicable launch and workspace context for a hosted client | Launch success establishes neither access to a particular forecast nor agreement with its contents. |

The most economical first implementation can use the existing core reader locally without opening a facts database. Keep **absence of facts**, **absence of the statistical library** and **absence of a decoder** distinct. An extracted client should be able to read a frozen review view with only the forecast reader and authorised material. Opening a new XLSX still requires a compatible decoder. If independent XLSX intake becomes mandatory, qualify a separately installable adapter against the same physical-evidence tests before promising parity.

Current coupling is concrete. The SDK imports `ForecastWorkspace` directly. The numerical model reaches shared period and error types and an accepted-data reference. The export path uses spreadsheet, dependency and storage helpers. The current package discovery includes `stratbox` and `stratbox.*`. It will not package an adjacent `stratbox_forecast` automatically. A source-level placement decision cannot establish installability. Preserve the economic rules and typed edit behaviour where the tests hold. Replace the mandatory evidence dependency on ordinary authored documents. Expose a target-bound preview instead of passing a free destination beside a patch.

### 11.3 One flow under two launch conditions

Both a locally opened application and a hosted Windows client should offer the same operations in this order. Resolve a document or supplied file, read an authorised view, prepare a mapping or update, inspect a comparison, confirm against its exact basis, freeze a view and open it by revision. A reviewer can enter at the comparison and response step. Only the acquisition of resources and the surrounding UI need to vary.

| Code | Capability missing | Usable behaviour | Explicit limit |
|---|---|---|---|
| G1 | Facts provider or network | Open retained evidence, compare mapped editions, inspect notes, run local checks | Show the last captured basis. Defer live refresh and remote delivery. |
| G2 | Writable workspace | If supplied bytes and policy permit, show a transient read-only view | No claim of saved edits or recorded agreement. Explain how to select storage. |
| G3 | Spreadsheet decoder | Open a saved rendition or mapped edition that has its own reader | No new workbook interpretation or claim of rechecking the source |
| G4 | Access to the original | Read only the released excerpt and disclosed evidence | Clearly identify uninspectable parts. Never request a copy of the sender's working directory. |
| G5 | Shared review authority | Prepare a local draft or view an existing request | A locally queued answer remains pending until its recording authority confirms it. |

**Current boundary test.** The inspected Windows application builds its forecast workspace from available local storage. In an isolated test of the two launch-contract readers, an available data path with a data-root identity passed the AppDock reader and failed the Windows reader. Omitting that identity reversed the outcome. Both accepted pending and unavailable examples without a path. The Windows dependency declaration also targeted a different core build from the one examined. Resolve these compatibility issues at the launch and delivery boundary before claiming a supported hosted route. Dropping identity to force acceptance would lose the property the host is trying to convey. The test did not launch either application.

### 11.4 Assumptions left to adjacent work

This study assumes a review request can identify an immutable revision, an exact view and a declared scope. It assumes a recording authority can return a response against that request even after a later edition appears. It assumes a client can reopen authorised material by durable identity. The companion work on exchange and portable deployment is assumed to be pending. The precise rights, routing, delegation, signature or attestation policy, multi-user store, retry protocol and distribution tests remain open. No particular server architecture follows from the document model. The same record can support a portable handoff or a service-backed view provided those properties hold.

## 12. Implementation order and acceptance

### 12.1 Build the smallest complete review path first

| Code | Priority and useful increment | Exit condition |
|---|---|---|
| P0a | Preserve an original, a note, a revision and a reviewable view. Offer a clipped cell or paragraph anchor and an explicit disclosure preview. | A recipient can reopen the exact submitted material, identify the question at 117 and record a response against that edition with no facts connection. |
| P0b | Add confirmed ranges, local scenario and period roles, unit-aware interpretation and target-bound preview. Support re-import, paste and a minimal template through the same change contract. | Reorder both axes and sheets, obtain precisely 117 → 115, keep 120, explain missing or ambiguous correspondences and preserve the prior source. |
| P0c | Connect the change view to one author and one reviewer. Keep separate revisions for note changes, author variants and response history. Verify authorised output by reopening it. | A late answer, an independent forecast, an equal-valued fresh capture and a text-only edit each have the right target. No hidden or excluded material is delivered by accident. |
| P1 | Offer named arithmetic and optional links one use at a time. Start with side-by-side context, then explicit operands, then outcome evaluation. | A link cannot lock a neighbouring series. A revised observation cannot silently restate a submitted result. A missing provider affects only dependent claims. |
| P2 | Add richer templates, comparative collections, controlled model calculations and qualified recalculation support where repeated demand warrants them. | A measured improvement in review effort or coverage without new silent mismatches, lost evidence or dependence on a particular launch route |

P0a–P0c form one usable first release. Existing local checks can remain available in mapped profiles during that release. A new arbitrary rule editor, an automatic forecaster, automatic recognition of every workbook and a full model catalogue are outside its critical path.

### 12.2 Acceptance should be harder than a successful file open

| Code | Independent test for release | Pass condition |
|---|---|---|
| Q1 | Prepare a new book with an empty cover, unrelated label, irregular heading, hidden support and no provider | Inspect the permitted content and save an anchored review without creating a fictitious indicator. |
| Q2 | Move, rename, copy, duplicate, delete and split rows or sheets. Include two identical totals with different perimeters. | Correct unique matches, explicit abstention on ambiguity and no silent loss from the expected set. Measure both false links and unresolved links. |
| Q3 | Vary formula text, cached type, dependency, locale, date system, multiplier, raw precision, blank, error and zero independently | The preview exposes each distinction. No unsupported automatic adoption or clearance. |
| Q4 | Change document, draft, source bytes, scenario, unit map or note after preview. Interrupt immediately before and after the authoritative write. | Wrong basis refused. Recover either the prior state or one complete committed effect. An identical retry resolves the same receipt. |
| Q5 | Retain a local override and re-import an unchanged workbook twice, then change the source to a third value | Both identical imports preserve the override. The divergent third value produces a conflict with all three values visible. |
| Q6 | Open a released view from a clean client without the original author's workspace, network or facts store | Recover the precise edition, note, displayed values, scope and permitted fragments. Identify unavailable evidence as such. |
| Q7 | Request one scenario only. Inspect every generated part, archived member, note, check, trace and attachment | Every disclosed item belongs to the confirmed audience scope. Reopening the exact earlier output remains possible. |
| Q8 | Link one past series and vary source date, local knowledge, unit, qualification, scope and actuals revision independently | Only the intended use changes. Unlinked contemporaneous values remain editable. Old forecasts and evaluations retain their original basis. |
| Q9 | Return an answer after a changed number, after a changed assumption and after a restoration of old content | The decision stays with its original request. A reused content seal grants no new consent. |

### 12.3 What would change the recommendation

If users only need to read, comment on and approve occasional complete workbooks, W with saved fragments can be sufficient. If the team repeatedly reconstructs the same definitions or must certify a closed matrix, make M the default for that collection. If reviewers repeatedly need to explain changes in a few rows of complex workbooks, R remains the best initial investment. Measure time to first useful view, time to identify the relevant change, corrections per mapped block, unresolved and wrongly linked claims, and success reopening a month-old edition from a clean client. Report results separately for new and recurring templates.

No participant study, production adoption rate, real-time collaboration trial, long-term retention test, cross-engine recalculation, full application launch, packaging qualification or complete regression suite was performed. The deterministic controls establish particular successes and failure modes. Operational performance, real-world recognition accuracy and the authority behind a recorded agreement still need separate demonstrations.

The central acceptance question is simple. A month later, can both people open what was sent, point to the 117 they discussed, see why it became 115 and tell whether anyone actually agreed to the replacement? Preserve enough information to answer that question before asking the analyst to model anything else.

## 13. External sources

| Code | Source | Specific claim and limit |
|---|---|---|
| S1 | [Detailed changes between workbooks](https://support.microsoft.com/en-us/excel/see-detailed-changes-between-workbooks-by-using-spreadsheet-compare) | Spreadsheet comparison can present differences between files and detailed changed content. This supports a file-comparison baseline in §2.3. No inference about matching forecast identities is drawn from it. |
| S2 | [Model for Tabular Data and Metadata on the Web](https://www.w3.org/TR/tabular-data-model/) | Source positions and primary keys have different roles. Original strings, typed values, nulls and validation errors can be represented separately. Sections 4 and 6 adapt those distinctions to selected spreadsheet claims. |
| S3 | [Web Annotation Data Model, selectors](https://www.w3.org/TR/annotation-model/#text-quote-selector) | An exact quotation can carry prefix and suffix context. This informs the fallback for note anchors in §4.3. It cannot establish cross-revision identity by itself. |
| S4 | [Working with formulas in SpreadsheetML](https://learn.microsoft.com/office/open-xml/spreadsheet/working-with-formulas) | The formula and the result cached from prior calculation are represented separately. This explains the two observations in X6. |
| S5 | [Workbook loading and saving](https://openpyxl.readthedocs.io/en/stable/tutorial.html#loading-from-a-file) | The reader can expose stored results instead of expressions, and opening and saving can lose unsupported objects. Sections 6.3 and 6.5 therefore preserve the original bytes. |
| S6 | [Dates and times in XLSX](https://openpyxl.readthedocs.io/en/stable/datetime.html) | Date serials use one of two date systems. This accounts for X8 and does not determine the intended economic period. |
| S7 | [File upload controls](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html#upload-and-download-limits) | Resource limits need to account for expanded files. Section 6.5 applies this to workbook admission. It is design guidance, without a certification of the reader. |
| S8 | [Inspecting workbooks for hidden content](https://support.microsoft.com/en-us/office/collab-files/remove-hidden-data-and-personal-information-by-inspecting-documents-presentations-or-workbooks) | Hidden information and metadata can travel with a workbook. Inspecting a copy protects the original. Section 6.5 separately requires review of generated content. |
| S9 | [Real-time periods for historical observations](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html) | A historical information window can be specified independently of the period an observation describes. This illustrates the vintage distinction in §9, without establishing local knowledge or completeness. |
