# Statistical data harmonisation after parsing in Stratbox

**22 December 2026 · Architecture research and proposed implementation · Source layouts, statistical definitions, reusable operations and selective processing · FNS, Bank of Russia, Rosstat, Ministry of Finance and Frank RG**

**Alignment starts after a table has been parsed.** The parser finds the territory, period, unit and value and returns an independent table in the publisher's coordinates. The alignment operation takes that table and applies the domain's statistical rules. It never searches for a row, opens a workbook or guesses a heading. Some rules may run immediately after parsing, before records are saved. The rest can run from those records, or on the same in-memory table if nothing is saved. The decisive boundary is a usable parsed table. Saving a file is optional.

I recommend **statistical data harmonisation** for the subject and **alignment** for the callable work on parsed data. Give a source two independent maps, one from layout to native fields and one from native fields to statistical definitions. Moving a column should affect only the parser. Changing the population behind the same heading should trigger a statistical review. For example, if the domain requires billions of roubles, every view receives 12.34567 billion for a published 12,345.67 million. An individual view owns any further conversion. On a reviewed Rosstat extract, keeping only territory and period end reduced 216 numeric observations to 72 keys. Adding the period start still left only 136 keys. Retaining the comparison basis resolved every collision in that sample. The proposed design draws on independent checks of table excerpts, code inspection and test definitions. No Python suite, live download or deployment was performed.

## Contents

1. **The recurring decision** separates the work of the publisher, the domain, shared processing and the report.
2. **Experiments with changing tables** quantifies collisions, shifted addresses, false matches and combined selections.
3. **What the existing contracts actually guarantee** identifies the reusable pieces and the gaps.
4. **How two domain maps fit together** defines the handover from a parser to a separate statistical operation.
5. **The parser side of the boundary** explains how to absorb layout changes without leaking physical addresses into alignment.
6. **What survives in records and what becomes comparable** defines observations, keys, dates and labels. Section 6.5 specifies the domain requirement to convert millions of roubles to billions and tests it.
7. **When a rule may run** gives dependency, replay and partial completion rules across the records boundary.
8. **Commands and operations** maps direct calls, inspection and automatic selection to Stratbox's execution model.
9. **FNS worked example** follows two source families through one reporting date and two independent uses.
10. **Irregular sources** tests the design on lending, KEP2, forms, documents and other table geometries.
11. **One execution for several consumers** connects selection, sharing, incremental work and retention.
12. **Review and maintenance** specifies diagnostics, publication change handling and tests for a new file.
13. **Implementation sequence and decisions** sets limits on the first implementation and when to generalise.
14. **External technical references** identifies the evidence behind specific design choices.

## 1. The recurring decision is which facts can be reused

### 1.1 One standard, any number of views

**The user can choose which facts and which parts of alignment to request. The domain determines the answer for each part.** For the same parsed value, effective rule and reference data, the result must be independent of the requesting sheet, slide, run environment and destination. The source and file type identify the domain requirements. Within that file, the native field, section role and definition may narrow them further. An individual view can transform its own copy after alignment. It cannot change the standard or feed its adaptation back into the common value.

There are three questions a user can ask independently.

| ID | User request | Sufficient answer | Additional work that can wait |
|---|---|---|---|
| Q1 | What did this file publish about my region? | A source observation, its date, definition, unit, status and evidence | Common geography, cross-source calendar, any report |
| Q2 | Which observations can go into this common series? | Reviewed correspondence, compatible dimensions and period, explicit losses and coverage | Persistence in a model or choice of output medium |
| Q3 | How should I see or deliver the result? | A choice of observations, ordering, labels, display policy, representation and delivery | Further extraction when the chosen observations are already qualified |

For example, the SME register can be queried on the tenth as published, projected against the first of the following month, and displayed under the previous month end. All three are legitimate uses. Only one date says when the count was measured. A column named `date` whose meaning silently changes as it travels through the system makes those requests impossible to reconcile.

**The fixed part is the meaning required at a boundary.** A compact regional CSV, an array of observations and a wide native table can satisfy the same boundary if a tested reader can recover the same facts and distinctions. A perfectly rectangular table can fail it if it drops the borrower population or the comparison basis.

### 1.2 Choose words with a precise scope

| ID | Term | Responsibility and stopping point |
|---|---|---|
| T1 | Decoding | Recover typed fields, physical cells, merges, original tokens or document blocks in a known coordinate system. |
| T2 | Parsing | Identify the layout, extract the selected table, interpret publisher tokens, bind their native context, validate and return independently readable rows. |
| T3 | Alignment for records | After parsing, attach approved stable roles, typed source dimensions, classifications or equivalent units while retaining the original distinctions. Optional for an already sufficient native table. |
| T4 | Alignment for comparison | Apply the applicable domain correspondence to the common definition, dimensions, territory or reporting axis. Qualify the exact selection. Keep the native meaning recoverable. |
| T5 | Integration | Decide which contributions enter a shared model, with identity, revisions, conflicts and model constraints. A later consumer of T4. |
| T6 | Calculation | Produce a new value through arithmetic, reconstruction or a model. Give it its own definition and parents. It can produce another set of records. |
| T7 | Projection and rendering | Choose a slice, pivot, label, order, round for display, render and deliver. The same slice may supply a slide, a narrative, a chart or a workbook. |

T3 and T4 are two **uses of the same post-parse rules**. A rule can be useful to both. Neither use is part of T2. Use “normalisation” only with a named object, such as a token or a unit scale. It can otherwise mean text cleaning, numeric rescaling or database design. Keep the existing verb `align` and qualify the requested result. “Integration” promises a stronger decision about a target model. A method that merely renames columns has not made it.

The distinction between coding, integration and derived data has a statistical production precedent [E1]. Explicit dimensions, measures, attributes and code lists make the result independent of its carrier [E2, E3]. The particular boundaries here follow what users need to rerun.

### 1.3 One domain decision should serve many routes

```mermaid
flowchart TD
    E["External material"] --> D["Decode and locate"]
    E --> O["Exact original"]
    O --> D
    T["Qualified readable"] --> D
    D --> R["Parsed and validated table"]
    R --> B["Optional alignment for records"]
    R --> S["Retained records"]
    B --> S
    S --> V["Read and verify"]
    R --> A["Apply remaining alignment rules"]
    B --> A
    V --> A
    R --> N["Native view"]
    A --> W["Comparable Wiki views"]
    A --> U["Future model admission"]
    U --> W
```

Arrows express permitted dependencies. Storage is an independent requested effect. An original can be saved alone. A parser can start on received bytes while that save is in progress if its input is immutable and verified before acceptance. A readable can carry a technical conversion or reviewed machine extraction where useful. For the FNS inputs here it adds no necessary stage. A Wiki product may depend directly on validated native records when its specification explicitly asks for publisher coordinates.

There is no reason to create a permanent `aligned/` directory. The useful reusable result is a qualified value. A caller may retain the source file, source records, a calculated record set, a product, any combination of them, or only receive the requested value.

### 1.4 Keep four decisions apart

| ID | Decision | Authority | Change that should remain local |
|---|---|---|---|
| D1 | Where and under which guards can a field appear? | Domain, publication family and layout | A new header row or split sheet |
| D2 | What does this field mean in this release? | Domain, native definition and period rules | A new reporting population under a familiar heading |
| D3 | Which common concept and coordinates are justified? | Domain correspondence to a shared vocabulary and dated references | A revised territorial match or comparability rule |
| D4 | How should the consumer use it? | Product, calculation or model contract | A different slide, comparison, aggregation or publication policy |

A common engine can enforce “exactly one matching header” and “mapping covers the interval.” Only the responsible domain can declare the valid headers and the meaning of that interval. Centralising the mechanics is valuable precisely because the substantive decisions stay close to the source.

## 2. Four experiments on actual table excerpts

The first experiment tests which statistical distinctions a parsed table must retain. The next two test the parser alone. The fourth tests request planning. Combining these responsibilities inside an alignment rule would make a records-only run impossible.

### 2.1 A period does not identify a comparison

The June 2026 regional industrial production excerpt in `tests/fixtures/rosstat/reviewed_editions/regional-industrial-2026-06.json` contains three sheets. Each has a title or a continuation mark in A1, a basis in A2, a year band in row 3 and a period label in row 4. In all three, A5 identifies the Russian Federation. The issue month identifies the release containing the series. It cannot supply the observation date of C5.

| ID | Location in this edition | Value at C5 | Numerator period | Comparison period |
|---|---|---:|---|---|
| I1 | First sheet, corresponding month | 102 | February 2016 | February 2015 |
| I2 | Second sheet, corresponding cumulative period | 100.5 | January to February 2016 | January to February 2015 |
| I3 | Third sheet, previous month | 100.1 | February 2016 | January 2016 |

A report showing “production index, February 2016, percent” without the comparison gives three plausible answers. The first and third have identical numerator dates. In January even the monthly and cumulative ranges coincide. On both of the first two sheets B5 is 99.1. Equality of numbers provides no authority to discard either series.

**Reproduction.** In an independent JavaScript check, take rows 5, 6, 7 and 94. Verify the three A2 meanings in order. For columns 2 through 133, check the year at the start of each twelve-column band from 2016 to 2026 and the corresponding month or January-through-month string. Use only physically supplied numeric cells of the four rows. Those are B through M for 2016 and DR through DW for the first half of 2026. There are 18 per row, 72 per sheet and 216 in total. The omitted middle years are outside this extract. They are not publisher blanks.

Group by the fields below with the indicator held constant. “Excess” is the sum of group sizes minus one per group. It measures the number of observations a single-value overwrite policy would lose. “With repetition” counts collision groups containing at least two identical stored numeric strings.

| ID | Grouping fields | Unique keys | Groups with collisions | Excess | With repetition |
|---|---|---:|---:|---:|---:|
| K1 | Trimmed territory label, year and end month | 72 | 72 | 144 | 13 |
| K2 | K1 plus start month in that year | 136 | 72 | 80 | 9 |
| K3 | K2 plus the verified comparison category | 216 | 0 | 0 | 0 |

For K2 the two January positions for each of four territories give eight groups of three. The other 64 territory-month positions each give one colliding pair and one separate cumulative observation. One K2 collision group contains only equal strings. The comparison category used here is an independently checked meaning of A2. A sheet ordinal would separate the cells too, while making the definition depend on workbook arrangement. Territory labels suffice for the four distinct test rows only.

The check also reversed the sheet sequence, cleared the third A2, replaced the first sheet's February header with January, and changed its first year to 2017. The respective first failing checks were basis, basis, month and year. The production method in `domains/rosstat/methods/interpretation/regional_industry.py:17–107` has its own title, edition, order and period checks. The experiment used a stricter fixed year sequence for this excerpt. It does not claim that every mutation triggers the same production error.

### 2.2 One small locator can survive a simultaneous row and column move

The second sheet of each `population-2022.json`, `population-2023.json` and `population-2024.json` excerpt in the same fixture directory includes the Republic of Adygea. Test a deliberately small rule for **one** published total.

1. Search rows 1–12, columns 2–6 for a vertical three-cell header meaning “all / population / (persons)”. Require adjacent urban and rural headings on its middle row. Compare trimmed, lower-cased publisher text against exact expected words.
2. Require one header. Search the six rows immediately below it for the exact requested name one column to its left. Require one match.
3. Read the total, urban and rural cells on that row as integers. For this reviewed breakdown require total to equal urban plus rural. Return the total with the positions of both controls.

| ID | Edition | Total address | Total | Urban | Rural | Fixed B9 would return |
|---|---|---|---:|---:|---:|---|
| P1 | 1 January 2022 | B9 | 468,340 | 220,298 | 248,042 | The total |
| P2 | 1 January 2023 | B9 | 497,985 | 243,944 | 254,041 | The total |
| P3 | 1 January 2024 | C8 | 500,591 | 243,610 | 256,981 | The name of the Maykop urban district |

In 2024 a territory code occupies column A and the heading has moved up. A guessed correction that only shifts one column returns C9, a perfectly plausible 161,898 for a different territory. A numeric type check would pass. The local rule found all three answers without embedding the three value addresses.

**Limits.** This is an experiment on cell arrays with the target sheet already given. A production method also verifies the publication, selected sheet, title date, level, section boundaries and applicable administrative hierarchy. The six-row window deliberately tests a local pattern. It cannot discover an arbitrary municipality.

### 2.3 The rule must know when to abstain

The following changes were applied separately to copies of the 2024 excerpt in memory. A shift changes logical row numbers in the probe, without rewriting workbook bytes.

| ID | Perturbation | Observed probe result | Consequence for the design |
|---|---|---|---|
| M1 | Move every cell down one row | C9, 500,591 in the shifted grid | Authorise relative placement only within a declared window. |
| M2 | Copy the three header rows five rows lower | Two candidates, stopped | A second plausible table is a decision, not a tie to break by order. |
| M3 | Change the unit to thousands of persons | Zero candidates, stopped | A changed unit can invalidate the layout or require a distinct interpretation. |
| M4 | Decrease the total by one | Balance failed | A valid address can still yield an inconsistent observation. |
| M5 | Replace the urban count with a null cell | Integer check failed | Record a missing control and withhold the strict result. |
| M6 | Replace the next territory name with the requested name | Two territories, stopped | The lookup key needs more context. |
| M7 | Use zero urban and 500,591 rural | Accepted the arithmetic, retained numeric zero | Arithmetic alone cannot authenticate a publication. |

There is a stronger counterexample in the unmodified 2024 extract. Rows 14978 and 15195 both contain territory code `5264141600` and the same settlement name. The totals are 1,708 and 1,264 respectively. Both have zero urban population and each balances. This evidence establishes two different source occurrences. It does not establish whether the publisher duplicated a code, whether parent context explains the result, or which common entity should receive either value. Preserve both native occurrences, require parent or other authoritative evidence for alignment and report the conflict if it is unavailable. Replacing the first with the last, summing them or minting permanent IDs from row numbers would each assert something unsupported.

### 2.4 Combining selections can change their meaning

A second JavaScript probe filtered the first industrial sheet by physical address after establishing its axes. The two requests are deliberately asymmetric.

| ID | Requested selection | Numeric cells |
|---|---|---:|
| S1 | Russia and Belgorod Oblast, January–June 2016 | 12 |
| S2 | Belgorod Oblast and Primorsky Krai, April–June 2016 and January–March 2026 | 12 |
| S3 | Intersection, Belgorod Oblast in April–June 2016 | 3 |
| S4 | Union of the **two predicates** | 21 |
| S5 | Cartesian product of all selected territories and all selected months | 27 |

The overread in S5 consists of DR5, DS5, DT5, B94, C94 and D94. Filtering S4 back to each original request reproduced both separately selected ordered cell arrays exactly, including their token metadata. The rule is `(territory in A and time in X) or (territory in B and time in Y)`. Preserve correlations between axes. A decoder may read a larger rectangle for efficiency, but only the exact masks determine business results. Ancillary controls are a third set with their own role.

These counts measure logical cells, not time saved, memory use, compressed bytes fetched or general coverage of published workbooks. A third consumer asking for a comparison on a different sheet requires that sheet's evidence even if it uses the same dates.

## 3. What the existing contracts actually guarantee

Implementation findings in this section refer to 22 December 2026. Short code locations are relative to `src/stratbox/`. Test locations start at the repository root. They identify a particular behaviour or counterexample. Statements about the proposed interface below are design decisions to review.

### 3.1 There is already a place for almost every responsibility

| ID | Existing behaviour and location | Design consequence |
|---|---|---|
| C1 | `actions/model/domains.py:71–126,159–185,230–274` provides applicability, frozen command settings, transition bindings, observation semantics and series definitions. | Attach the source contract to the series and existing commands. Keep physical settings on parser commands and statistical correspondences on post-parse commands. |
| C2 | `actions/operations/_builders.py:26–36` composes decode, table extraction, interpretation and validation with intermediate entry points. | Keep one implementation of each step. An original supplied from disk and bytes received online can share the processing body. |
| C3 | `shared/data/physical.py:24–99` and `shared/data/workbook_cells.py:16–78` retain physical evidence, cell coordinates, raw tokens, formula information and sheet selection. | Resolve addresses against this evidence. A plain array of rendered strings is insufficient for formula, unit and omission decisions. |
| C4 | `shared/data/observations.py:9–115` already has subject, metric, optional definition, scale, period, dimensions, perimeter, status and evidence. | Reuse the types and add explicit obligations to row projections. Another universal observation class would introduce another conversion. |
| C5 | `shared/data/observation_identity.py:5–10` includes native period and many semantic qualifiers in its default key. It does not explicitly include aligned date or definition ID. | Define and test separate native, comparable and display grains. Do not silently change every existing identity. |
| C6 | `shared/data/selection.py:470–623` selects observations already built and records membership in the parent history. | Use it for final selection where appropriate. A prior translation from requested concepts to physical source scope is still needed. |
| C7 | `actions/catalog/transitions.py:201–209,227–246` allows one explicit binding per operation and case for a record. Explicit cases affect inferred alternatives for that operation. | Keep layout families and effective dates inside the method. Check the full case list when making one alternative explicit. |
| C8 | `sdk/space/execution/series.py:165–214` can reopen records or interpret material and explicitly invoke alignment before a product. Population has a dedicated branch. | There is a viable explicit call site. Audit the dedicated paths separately. A universal route cannot be inferred from this single function. |

### 3.2 The name of a returned object is weaker than a statistical guarantee

The alignment command accepts a dataset with validation evidence. Its operation returns the dataset and currently exposes no alignment choices. The command also exposes an assessment (`actions/commands/observations/align.py:12–28` and `actions/operations/universe/alignment/observations.py:9–17`). Several very different effects can lead to the same general result type.

| ID | Concrete implementation | Current effect | Missing guarantee for a demanding consumer |
|---|---|---|---|
| A1 | `domains/fns/methods/alignment/sme.py` | Checks reviewed stock counters and aliases the field, retaining its original name | A common reporting date, compatible territory and a full entity-size definition |
| A2 | `domains/fns/methods/alignment/legal_entities.py` | Maps by issue, separates legal kind, drops unmapped rows with findings and returns a partial assessment | Coverage and uniqueness at the new grain, including legal kind, and an explanation of each required absence |
| A3 | `domains/cbr/methods/alignment/observations.py:9–59` | Checks dated subject mappings, preserves source subjects, maps configured metrics and records a reference use | An explicit failure when a required metric lacks a correspondence. `domains/cbr/series/_statistics.py:42–57` starts with an empty mapping declaration. |
| A4 | `domains/minfin/methods/alignment/budget.py` and `domains/frank_rg/methods/alignment/observations.py` | Can retain native rows in an integrated carrier | Proof that any particular common concept or calendar was established |
| A5 | `domains/rosstat/methods/alignment/geography.py:8–22` | Preserves source geography and refuses an unsupported canonical demand | A useful precedent for honest, bounded competence |
| A6 | `shared/data/datasets/operations.py:67–80` | The fallback can wrap a value when no mapping is supplied | Distinguish an authorised identity correspondence from no method for a requested effect. |

For a source already expressed in the domain’s standard units, a checked identity mapping is useful. For an unknown source unit, keeping the field unchanged proves nothing. Attach the outcome to a property, a selection and the references actually used. Do not set one global `aligned=True` flag.

The distinction also matters at acceptance. `domains/lifecycle.py:34–54,167–189` associates extraction with compatible layout, validation with valid observations and alignment with integrated mapping. On that automatic path `core/execution/acceptance/qualifications.py:15–34` expects an integrated result, admissible assessment and consumption of a reference. A field rename by itself supplies no such evidence. A complete assessment for native counters cannot certify a common territory. A partial mapping can support a narrower declared question only after that question's own required members and rules have been checked.

### 3.3 There are two separate planning problems

**First, choosing actions.** The alignment command declares `action_stage='align'` but `data_stages={}`. The stage set in `shared/data/processing/stages.py` includes observations without a separate aligned value. `actions/route/processing.py:41–83` derives routes from declared data stages. `core/processing/assessment.py:112–134,290–321` skips same-stage edges in the search and excludes same-stage ancestors in that path. Describing both ends as `observations` alone cannot make this transformation discoverable there. An explicit command in an existing graph works independently of this limitation.

**Second, choosing what to read inside an action.** A sheet selector is available for supported workbook decoding through `workbook_sheet_scope='method'` (`actions/commands/workbook/decode.py` and `core/formats/spreadsheets/decoding.py:16–75`). Selecting sheets does not promise a random-access range reader, fewer network bytes or equivalent support for every format. The requested scope has to survive from the caller to the interpreter. For example, compare the KEP2 parameters in `domains/rosstat/series/kep2.py:41–42` with the branch in `domains/rosstat/methods/interpretation/tables.py:14–31`. It passes required indicators and duplicate-year policy to KEP2, without forwarding row and year selection there as for other table kinds. Either implement those selectors with evidence of their effects or reject them at the boundary. An accepted but ineffective option is a particularly dangerous form of apparent completeness.

### 3.4 Saving and reopening need a test of their own

`sdk/space/acquisition/writer.py:30–41` constructs a portable shell only when native payload and history membership permit it, with a bounded serialised size. `sdk/space/acquisition/records.py:57–68,154–165` checks complete coverage, requires an exact source dataset shell and verifies reconstructed identity. A filtered dataset with selection history or an integrated subclass is not a drop-in replacement. The observation selector adds history membership. A proposal to “filter, save and just read it later” must account for these conditions.

Prefer a bounded, declared native record set as the first reusable product. Give a genuinely different compact representation its own writer and inverse reader. Test value, status, definition, issue, grain, evidence and coverage after reopening in a fresh process with the original and network unavailable. A file that needs its original workbook to rediscover the date or header has failed this contract.

### 3.5 The exact seam for the first implementation

The word “table” occurs too early in several technical names. The output of `command.table.extract` can still carry physical workbook evidence. For KEP2, `command.table.interpret` still inspects workbook cells. For 1-YUR, `domains/fns/methods/interpretation/legal_entities.py:37–81` derives fields from the projected grid and locates supporting source cells. Both are still **parsing**. The first public input to alignment should be the validated source dataset returned at the end of the extraction operation, or an equivalently verified table reopened from records. `command.table.interpret` already returns a dataset and marks it as observations. The builder then validates it. Use this seam.

A domain may internally parse one independently complete block at a time. Any rule depending on cross-block totals, a later replacement row or an issue-wide header must wait for that dependency. No alignment callback should run on an uncommitted candidate as a parser walks a sheet.

## 4. Two independent maps connected by a parsed table

### 4.1 The contract between the parser and the statistical rules

A new domain author should be able to work on one side at a time. The parser can be tested with no common dictionary installed. The alignment rules can be tested with a small hand-built table and no spreadsheet library installed. Both sides know the agreed native schema. They need no knowledge of each other's algorithms.

| ID | Parser output, logically present as a column or immutable table context | Example for one register row | Why alignment needs it |
|---|---|---|---|
| B1 | Source, asset role, issue, release identity, native schema and field | SME register, regional counters, `cnt_ul_micro` | Select the correct rule without consulting headers. |
| B2 | Native subject namespace, code, label, level and relevant parent | `fns.ssrf`, `71`, Tula Oblast, level 0 | Resolve the identity and distinguish a region from a district or national total. |
| B3 | Native period kind, instant or interval and any separate publication facts | As of 2026-11-10, from `stat_date` | Keep the measured date independent of the comparison policy. |
| B4 | Source qualifiers, section role and definition evidence | Regional register, legal entities, micro category as encoded by this field | The parser may preserve a field code where a reviewed dictionary supplies the later expansion. |
| B5 | Value, value status, source unit, scale and relevant flags | 13,169, reported, count, 1 | Preserve precision, distinguish missing data and forbid an accidental second conversion. |
| B6 | Native row identity, evidence reference and scope | Release plus row occurrence and field, validated selection | Reproduce the decision, diagnose duplicates and check whether the question is covered. |

A table can be wide. B1–B6 are logical requirements on the table plus its reader, not compulsory columns repeated for every cell. For an absolute amount in a header, the parser saves the published unit or its lossless native token. For a fixed unit specified by a source dictionary, the parser may supply a native field and the dictionary supplies the unit after parsing. If neither source of information is sufficient, alignment reports missing context. It has no path back to a sheet.

### 4.2 The simplest implementation needs only a field map after parsing

The following two independent fragments are proposed typed settings. They illustrate the work required for one regional counter. The symbols are not executable Stratbox imports. English identifiers stand for domain-owned labels and publisher literals.

**Parser settings, owned by the source reader**

```python
regions = Rows(
    where={"cnt_level": 0},
    subject=code("ssrf", namespace="fns.ssrf", label="cnt_name"),
    when=as_of("stat_date", parser=register_midnight),
    fields={"cnt_ul_micro": nonnegative_integer},
    check=register_controls_for_selected_fields,
)
```

**Alignment settings, owned by the statistical method**

```python
micro = Correspondence(
    native_schema="sme.regional_counters",
    field="cnt_ul_micro",
    native_role="registered_legal_micro",
    measure=stock(unit="count", scale=1),
    concept="fns.sme.registered",
    dimensions={"entity_class": "legal_entity", "size": "micro"},
    geography=register_territories,
    calendar=tenth_to_next_first,
)
```

Only the first fragment knows how to read the date string or select a row from the publisher response. Only the second knows the reporting calendar. The second takes a typed native date. It must give the same answer when that input comes from a verified records table. The two fragments can be bound independently by schema and field. A parser can already attach the unit when known. A later rule verifies the existing unit and supplies it only where there is authority to do so.

The series binding supplies the publication, admitted format, issue check and release identity. The field table can be a tuple constructed by a domain author. The control function declares additional inputs before extraction. It cannot silently require an unselected file. The statistical settings also include each measure’s target unit requirements as specified in Section 6.5. This restricted regional example deliberately excludes district and national records from its **output**. It needs a declared regional coverage profile to be saved as complete for that purpose. Today the general interpreter also checks the other levels.

A new counter with the same geometry needs one more field declaration and its verification data. No titles, coordinate lists, or general programming language are needed for JSON. For a strict rectangular table with stable column keys the same structure works with a header binding in front of it. One source rule may emit several native facts per row.

### 4.3 Split rules according to what changes together

| ID | Domain-owned declaration | Minimum information | Change without touching |
|---|---|---|---|
| R1 | Publication and asset | Series, issue or capture, container member or file role, accepted representation | Statistical definitions when only the delivery path changes |
| R2 | Layout family | Applicability, guards, regions, axes, end conditions, control locations | Concept vocabulary when cells move |
| R3 | Native fields | Stable role, parser, unit and magnitude, status policy, native date, perimeter, grain, required evidence | Sheet coordinates when a role has several layouts |
| R4 | Correspondences | Native roles plus conditions, common definition, fixed and variable dimensions, equivalence limits | Report titles and output formats |
| R4U | Unit requirements by source, file and measure | Quantity, admissible source units and scales, required output unit and scale, approved conversions, exactness and handling of gaps | A workbook formula or a hand-coded display multiplier |
| R5 | References and calendars | Territorial namespace, effective intervals, source date basis, reporting policy, exceptions and review limits | Input and output media |
| R6 | Profiles and controls | Named supported subsets, required and alternative members, prerequisites, checks and permitted unresolved states | Scenario definitions and external schedules |

These questions can be answered in a single source definition. Keep R1 in the series definition. Start with one source-owned module for the remaining immutable tables and named functions. Split only when two publications share a stable pattern or when one catalogue has an independent review cycle. Use existing `domains/<domain>/series/`, `common/`, `methods/tables/`, `methods/interpretation/`, `methods/validation/` and `methods/alignment/` responsibilities. Let the series point to the rules. Never register the same correspondence by hand in the SDK, a workbook product and a separate global catalogue.

Shared code owns typed selectors, scope and cardinality checks, token and date primitives, exact scaling, matching against dated references, evidence, selection and diagnostics. Domain code selects which of those primitives have authority in each context. A shared territory catalogue can own names and identifiers. The decision that a particular published row represents a particular member and coverage belongs to the source domain. A shared concept may also have an independent definition owner. The domain owns the claim that its field qualifies for that concept.

### 4.4 Use two linked tables when physical layout actually varies

For a workbook author, the most useful editing view is a short table of locations and a short table of meaning. The IDs below are illustrative. The first table ends at the native field or section. The second starts from that field in a verified schema. The verified source and effective release constrain both.

| ID | Series and verified condition | Address or selection under that condition | Native field or section emitted |
|---|---|---|---|
| L1 | FNS 1-YUR, C2 layout, all legal kinds | Part I, indicator 09, legal category 1000 | `c09_1000` |
| L2 | FNS 1-YUR, C3 layout, all legal kinds | Part I, indicator 08, legal category 1000 | `c08_1000` |
| L3 | FNS SME, regional register rows | Key `cnt_ul_micro` with date and subject fields | `cnt_ul_micro` |
| L4 | Rosstat industry, monthly previous-period section | Intersection of matched territory and year/month path, after A2 validation | `industrial_previous_month` |
| L5 | Rosstat KEP2, reviewed investment block | Row selected for the year, intersection with a validated month column | `investment_month` |

| ID | Parsed field or section in its applicable schema | Definition and fixed qualifiers | Variable coordinates and constraints |
|---|---|---|---|
| D11 | C2 `c09_1000` or C3 `c08_1000` → `proceedings_all` | Legal entities in bankruptcy proceedings, all legal kinds, stock in entities | Native as-of date, territory, reporting perimeter |
| D12 | Regional `cnt_ul_micro` → `registered_legal_micro` | Registered SME subjects, legal entity, micro, stock in entities | Native as-of date, register territory and level, fixed register reporting rule when this coordinate is requested |
| D13 | `industrial_previous_month` | Industrial production index, monthly, against the previous month, percent | Territory, month interval, comparison period and applicable methodology |
| D14 | `investment_month` | Investment in fixed capital, selected absolute monthly amount | Issued definition, covered territory, month interval, confirmed currency and scale |

The native field stays available even after a source role is assigned. The form code in L1 or L2 denotes a logical grid field. It is not necessarily an Excel column named C09 or C08. A role can span layouts only after equivalence has been reviewed. If the population counted changes in a future layout, split the native definitions even when the visible label stays the same.

For a complex block the table can point to a named method rather than enumerating every cell. At planning time, translate a requested concept into candidate fields using the statistical declarations. The parser then translates those fields into read locations and necessary controls. Derive these two indexes independently. This is planning. No observation has been aligned at this point. Where the predicate cannot be inverted exactly, return a documented safe superset and retain a final semantic filter. An unsupported request must never become an empty successful extraction.

### 4.5 Match the parser to the complexity of the source

| ID | Smallest adequate technique | Good fit | Escalate when |
|---|---|---|---|
| H1 | Named field map | JSON counters, DBF channels, rectangular CSV | The value depends on a surrounding header or section. |
| H2 | Guarded coordinates or explicit row and column keys | A stable reviewed sheet or document block | Insertion of rows or repeated titles can change the context. |
| H3 | Bounded region with row and column axes | Month bands, a territorial hierarchy, repeated matrices | Section changes require state, look-ahead, irregular continuation or cross-sheet references. |
| H4 | A named domain method with the same result and evidence contract | KEP2 contents and continuations, embedded stock and flow sections, mixed document tables | Repeated independently tested patterns justify moving a small helper to shared code. |

Use frozen Python settings and pure functions first. A large manually maintained correspondence table can later be represented as checked tabular data when editing rows is genuinely easier. Load it through a typed validator with stable keys. Do not execute spreadsheet expressions, arbitrary configuration code or a new rule language. A custom parser must accept the requested scope, declare what it reads, return the same parsed table contract and obey the same refusal conditions. A custom alignment method takes only that result, the applicable domain rules and declared references. That boundary contains the complexity of unusual publications.

## 5. The parser side of the boundary

### 5.1 A small set of address types covers very different tables

The “grid of pointers” belongs entirely to parsing. It is a description of a region and how to bind the native axes around a value. Its output can carry physical addresses as evidence. A subsequent rule may report that evidence reference but must never branch on it.

| ID | Parser component | Typical choices | Required guard |
|---|---|---|---|
| G1 | Asset and container | Direct file, expected member of an archive, JSON collection, document block | Series, issue, representation and unambiguous membership |
| G2 | Sheet or table | Exact reviewed identity, contents entry, bounded candidate names or structural signature | Required and forbidden signals, acceptable cardinality, continuation order where meaningful |
| G3 | Section | Fixed rectangle, title plus offsets, parent heading plus child heading, repeated blocks | Inclusive start and exclusive stop, explicit treatment of intervening notes and next sibling |
| G4 | Row context | Code, label, same-row fields, hierarchy path, year with controlled continuation | Level, parent, subtotal role and reset conditions |
| G5 | Column context | Key, band, merged year and month path, channel, date row relative to section | Expected sequence, period type and collision check within the block |
| G6 | Value | Named field, row and column intersection, bounded offset from an anchor | Allowed type, formula policy, missing-marker policy, capture of native token |
| G7 | Controls | Unit header, publication date, footnote, sibling totals, coverage evidence | Explicit scope and authority of each control |

A pointer may be constant, read from a named field, inherited from a verified enclosing header, relative to a unique anchor, or produced by a named domain method. Use only the few modes justified by the source. Save the **resolved** addresses separately from the rule. A row number in evidence lets a reviewer find the cell again. It does not become an entity identifier.

For a workbook, specify one-based physical coordinates, inclusive spreadsheet ranges and an explicit conversion to internal half-open intervals. Keep original row and column numbering through filtering [E4]. In a document block or DBF, use its own addressing system and tag the adapter's origin. In JSON, retain the record occurrence and field key even if a human-readable path is available. Converting everything into artificial Excel coordinates loses information.

### 5.2 Assign headers locally, with hard stops

1. **Identify.** Match publication, asset role, issue applicability and structural guards together. An issue date narrows candidates. A backfilled or reissued file may have a different layout. Require one admissible interpretation per selected area. Two distinct valid sections can coexist.
2. **Bound.** Determine the parent and sibling stops before looking for values. A repeated title in another section should have no effect. If a necessary end marker is missing, use only a separately reviewed termination rule. The bottom of a worksheet is rarely safe by default.
3. **Bind.** Resolve row and column context independently inside that section. Propagate a merged heading over the limits of its merge. Permit another bounded carry only where the domain validates it. A new heading, subtotal, separator or section end can reset the context. Contiguous blank value cells never inherit the previous numeric value.
4. **Reconcile.** For each required property collect the actual claims from the publication, enclosing region, axis and cell. Agreeing evidence is useful. A more local unit may override a general one only under an explicit exception. Otherwise a contradiction requires review. If a property is constant by definition, cite that field rule.
5. **Commit the parsed table.** Resolve alternatives and replacement rows, perform native controls, establish required coverage and produce typed rows with source context. Mark output, control and excluded regions separately. An absent field, a blank field, a suppressed value and an unread region have different implications.

Direction-based assignment of headers to values and explicit extraction recipes are established approaches [E5, E6]. The additional safeguards here are source-specific scope, guard checks and an explicit stopping rule. A search score can help a reviewer inspect a new layout. It cannot confer permission to publish a match.

### 5.3 A concrete description of a repeated matrix

The following example illustrates **parser** settings for the first industrial sheet. It deliberately encodes the reviewed geometry. A separate profile would be required to allow a moved header.

```python
block = Matrix(
    sheet=reviewed_industry_sheet("month_vs_same_month"),
    require=(industry_title_at("A1"), comparison_at("A2", "same_month_last_year")),
    rows=axis(5, 100, key=label_in("A"), roles=industry_geography_levels),
    columns=month_bands(year_row=3, period_row=4, start="B", width=12),
    values=intersection(parser=published_index_token),
    context=source_fields(unit="percent", frequency="monthly",
                          comparison="same_month_previous_year"),
    controls=(ordered_months, publication_period_limits, relevant_notes),
)
```

A parsed C5 now says “Russian Federation, monthly industrial production index, February 2016, comparison with the same month of the previous year, percent, reported 102.” One can retain a native comparison code instead of an expanded label. All necessary distinctions must be recoverable from that table and its schema. Later alignment may establish a common industrial index ID and territory. It has no need for C5, A2, a month header or the workbook.

An unchanged translated label with a changed period is a substantive change. A shifted title with identical confirmed context is a layout change. Test the two independently.

### 5.4 Budget for irregularity without spreading it

A few named parser methods will remain necessary. For each, require a declaration of supported fields and scope, an inspection result with diagnostics, and one independently testable parsed output. Do not make every simple JSON counter pay for a general expression evaluator. Conversely, do not force a KEP2 continuation rule into a row of nested configuration expressions. Share bounded indexing, header checks and occurrence tracking first. Share a complete matrix reader only when two distinct publications can use the same semantics without source-name branches.

## 6. What survives in records and what becomes comparable

### 6.1 Use a native observation with optional, independently verified additions

**One owner for each requirement.** Resolve the domain's requirements by series, asset role, native schema, semantic field or section, and the applicable interval. A shared family can supply common requirements. File-specific declarations identify the exceptions and their intervals explicitly. Compute one effective set before processing the rows. If two rules still claim different answers for one property of the same field, fail the declaration check. Product, workbook name, worksheet destination, recipient and execution environment are never lookup keys.

| ID | The domain fixes | Shared Stratbox code provides | The individual view controls |
|---|---|---|---|
| O11 | Which native roles correspond to a concept and which categories qualify | Typed lookup, checks for gaps, overlaps and conflicting assignments | Which qualified indicators to show together |
| O12 | Standard unit, scale and permitted source conversions | Exact arithmetic and checks on units and statuses | Display in another unit if desired, rounding, axis caption |
| O13 | Standard reporting date, exceptions and source period semantics | Date arithmetic, applicability and interval checks | Choice of visible axis, label and order |
| O14 | Meaning, canonical names, dimension terms and coverage | Stable dictionary lookup and identity checks | Short titles, grouping for display and explanatory notes |

A caller may request only O12 today and the remaining properties tomorrow. The answer to O12 must be identical in both calls. A view can request a subset of the aligned data, apply a local transformation and discard that transformed copy. If another view later needs the same helper, the helper can be shared without promoting a local presentation choice into the domain standard.

Treat a harmonised result as the native observation plus the one applicable statistical interpretation assigned by the domain. This is a logical composition. A batch can share one immutable definition dictionary, one list of territory correspondences and compact row references. There is no need to store an English and a Russian paragraph on each row.

| ID | Always preserve or recover from native records | Post-parse addition for a common use | Invariant |
|---|---|---|---|
| F1 | Source, asset role, issue, release, native field, schema, native qualifiers | Stable concept and definition, exact relation to native field | A new label cannot determine conceptual identity. |
| F2 | Subject namespace, code, label, parent and coverage | Common ID, territory type, validity, reference edition and relation | Country, district, region and municipality remain distinct. |
| F3 | Native date or interval, stock or flow, frequency, basis and comparison | Additional reporting date or interval, named alignment policy | Native time survives unchanged. |
| F4 | Source amount, unit, scale, precision, status and value basis | Exact common quantity, unit and scale fixed by the domain | Conversion is reproducible and is applied once. |
| F5 | Source category, channel, perimeter and breakdowns | Controlled dimensions including explicit totals, unknowns and non-applicable dimensions | A total does not become an unclassified subgroup. |
| F6 | Native key, evidence, selection, original definition and occurrence | Rule identities, used references, equivalence, findings and resolved coverage | A reviewer can trace an output to its native inputs. |
| F7 | Publisher caption where provided | Standard Russian name and short label, English counterpart, definition, unit label, allowed uses | Display text and translation can change without rewriting facts. |

In code, reuse `SubjectRef`, `MetricRef`, `PeriodRef`, `Observation` and the existing dataset, assessment and evidence machinery. In a row projection, carry definition identity explicitly. A definition present only inside a typed object that is later flattened without it does not survive reopening. Store the common concept's identity separately from a publisher-specific fingerprint. Do not equate two definitions merely because both have a column named `metric`.

A domain author should be able to supply a **definition card** once. Include the concept, counted object, inclusion and exclusion criteria, kind, time basis, admissible dimensions, canonical unit and magnitude, comparability restrictions, aggregation behaviour, Russian display forms and English forms. Mark translation coverage explicitly. An English-only draft cannot silently substitute for a required Russian product. Use controlled term keys for captions, including dimensions. One card can serve multiple field roles when the proof of equivalence is explicit.

### 6.2 Decide which distinctions belong in which key

| ID | Purpose | Construct the key from | On collision |
|---|---|---|---|
| K11 | Source occurrence | Material identity, logical table, native row occurrence, field or channel, source locator | Investigate duplicate extraction, preserve evidence. |
| K12 | Native observation | Series, source definition, native subject and coverage, native period, frequency, basis, full native dimensions and unit convention within a release | Retain alternatives until a reviewed native selection rule resolves them. |
| K13 | Comparable coordinate | Common definition, common subject and perimeter, appropriate time identity, measure and comparison basis, controlled dimensions, canonical unit convention | Keep separate contributions. Apply a reviewed equivalence, conflict or revision policy before admitting one value. |
| K14 | One displayed cell | Selected row, column, page or panel after applying all filters | Refuse multiple distinct facts unless a stated pivot, priority or validated calculation resolves them. |

For a common fact measured at an instant, keep the actual instant in K13. A product can explicitly select a reporting axis for K14. When a contract defines a reporting series by bucket, include the calendar policy and retain the actual period on each contribution. Equal reporting dates alone do not prove equal measurements. A release or capture identifies a candidate revision. Adding it to every comparison key merely hides competing contributions.

Consider 1-YUR. A native field may encode both a measure and legal kind. After splitting the field, `legal_kind` must enter the target grain whenever it can vary. Keeping only the measure will conflate all entities with their subcategories. The reverse issue occurs when a source sheet name is left in statistical dimensions. Moving a series to another sheet then appears to create a different indicator. Retain the sheet in provenance. Promote its **meaning**, such as overdue status or denomination, to an analytical dimension.

### 6.3 Dates have independent jobs

| ID | Time coordinate | Question answered | Source of authority |
|---|---|---|---|
| T11 | Observed instant or interval | When was the stock measured or the flow accumulated? | Native date field or reviewed source period |
| T12 | Comparison interval | Relative to which period is this index defined? | Source basis and period rules |
| T13 | Release, correction and capture times | Which publication was usable at a selected knowledge cut-off? | Publication evidence and retrieval history, separately recorded |
| T14 | Effective interval of a rule | Which definition and correspondence apply to this occurrence? | Explicit domain applicability with a specified clock |
| T15 | Aligned reporting coordinate | Which common reporting slot may receive this observation? | Named domain calendar rule |
| T16 | Presentation label | What appears over the column or on a slide? | Product configuration |

Do not choose a dated rule using whatever date is most convenient. A layout can depend on publication edition. A classification can depend on the measurement date. A geography must normally cover the **whole native interval**. If it changes midway, use an explicitly reviewed bridge or leave the common territory unresolved. A flow recorded only as a total cannot be split across changed territories by arbitrary proportions. A tenth-day observation must not inherit a change in territory effective on the first of the following month merely because the display uses that slot.

For a period anchored to an issue date, the source may identify an earlier period. Parse that relationship once. Retain both. In rolling publications, a later release can replace a past observation. “Latest available” and “as known on date X” require distinct selection policies. An unknown publication timestamp limits historical claims even if the current value is perfectly coherent.

### 6.4 Quantities, statuses and comparability

Use an exact integer or decimal representation of the published amount and a positive decimal scale. For a compatible unit, `target_amount = native_amount × native_scale / target_scale`. Keep exact arithmetic and declare behaviour for non-terminating conversion. A scale of one million and the currency group of the underlying loan answer different questions. Amounts expressed in millions of roubles can describe loans denominated in foreign currency. Converting between monetary currencies requires a rate, date and calculation policy. Changing a scale alone cannot do it.

Keep the existing statuses `reported`, `blank`, `dash`, `missing`, `not_applicable`, `withheld`, `unparsed`, `derived` and `reconstructed` with their documented value constraints. A reported 0 is numeric. A published dash, a redaction, a failed parse, an unavailable field in a historical layout and a region outside the read scope are distinct. The last two are coverage decisions. Do not generate a missing numeric row for every possible combination. Native token meaning belongs to the source reader. For example, the same cross-shaped text marker has different reviewed meanings in the Rosstat and Bank of Russia tests (`tests/domains_target/rosstat/test_tables.py:312–320`).

Distinguish at least the following relations in the domain correspondence. These describe the relation of definitions, independently of numeric status.

| ID | Relation | Allowed use |
|---|---|---|
| E11 | Exact, or exact after a stated lossless conversion | A common coordinate when the other required axes also qualify |
| E12 | Narrower, broader or overlapping perimeter | Side-by-side labelled comparison or a different qualified concept. No automatic substitution. |
| E13 | One-to-many or many-to-one with additional work | Separate qualified members or a calculation with verified disjointness, completeness and weights where required |
| E14 | Definition break, known incompatibility or unresolved mapping | Preserve the native series with its break or finding. Block claims of continuous comparable coverage. |

Stocks cannot be summed over months to get an annual stock. A cumulative flow and its component month cannot be added. Totals and contained categories overlap. Percent growth, an index with base 100 and a difference in percentage points require separate definitions. A domain can declare an aggregation admissible along particular axes. The actual aggregation and any new value belong to a calculation with named parents, independent of the alignment rules.

### 6.5 One unit requirement per applicable source field

**Converting the unit of measurement is a first-class alignment responsibility.** The domain specifies the required output in advance for each source, file type and measure. In the example below an amount in millions of roubles must become an amount in billions of roubles. This is a real change to the numeric representation delivered by alignment. A spreadsheet number format alone cannot satisfy it. The example illustrates a requirement to adopt for a selected field. It is not a claim that every monetary series should use billions.

Put the requirement alongside the indicator correspondence in the responsible domain. A shared definition can specify the common unit once. A source must bind to that definition and state how its own figures meet the requirement. If two domains claim the same common concept with incompatible standard units, flag the disagreement at registration. Never let whichever table happens to arrive first decide the common convention.

```python
debt_amount = QuantityRequirement(
    source_series="cbr.corporate_lending.corp_debt_subj",
    asset_role="regional_debt_history",
    native_role="overdue_ruble_debt",
    observed=Unit("RUB", scale=1_000_000),
    standard=Unit("RUB", scale=1_000_000_000),
    conversion="exact_scale",
    preserve_native=True,
    on_mismatch="unresolved",
)
```

The series is real. The role names and unit requirement above illustrate the proposed declaration. Bind it under the applicable native schema and definition interval. The parser supplies the verified native amount and unit evidence. The evaluator selects the matching declaration and calculates the exact ratio. It receives no product identity or choice of output magnitude.

| ID | Step | Number | Unit and magnitude | Who decides |
|---|---|---:|---|---|
| Q11 | Parsed input | 12,345.67 | RUB × 1,000,000 | Publisher, recorded by the parser |
| Q12 | Common statistical value | 12.34567 | RUB × 1,000,000,000 | Source domain requires billions. Shared arithmetic divides by 1,000. |
| Q13 | View A as displayed | 12.35 | Billions of RUB, two decimal places | View A formats its own result. |
| Q14 | View B as displayed | 12,345.67 | Millions of RUB, two decimal places | View B converts its own copy of Q12 to millions before rounding. |

Both views receive Q12. View B never reads the rounded 12.35 from View A. That would give 12,350 million and introduce a false difference of 4.33 million. Both the common amount and the native input remain unchanged. The Wiki procedure can call the same pure arithmetic helper. The authority to request this local conversion and label its output stays in that procedure. The shared alignment contract has no per-view unit overrides.

**Testable invariants**

1. One effective requirement identifies one standard quantity. Source units may vary across reviewed editions. Each alternative must have an explicit applicability condition and converge on the same permitted representation for the common definition.
2. Keep the amount, unit, scale and status together. Verify the parsed input before converting. If a reviewed new edition already publishes billions, a separately admitted identity rule accepts it. A sudden change from millions to billions under a millions-only contract is a mismatch. Inferring the scale from the size of the number is unsafe.
3. For an exact scale change, preserve `native_amount × native_scale = standard_amount × standard_scale`. Maintain the native precision and flags. Exact conversion does not improve the measurement precision. Presentation precision belongs to the view.
4. A missing, suppressed or non-applicable value retains its status. A numeric zero converts to zero. A signed amount retains its sign when that measure permits one. The scale helper does not authorise negative values for a nonnegative count.
5. The same mechanism supports compatible unit conversions with a reviewed exact relationship, such as kilograms to tonnes. Require matching physical dimensions. A ratio to percent requires a declared ratio convention. A rate change in percentage points, an index rebasing and a currency conversion with an exchange rate involve other definitions or calculations.
6. Applying the same rule again must either reuse the qualified addition or recompute from the preserved native pair. The already converted value must never enter a millions-only input port as though it were native.

**Independent arithmetic check.** A decimal-string and integer exercise fixed the source exponent at 6 and the standard exponent at 9. It checked the equality in item 3 by integer cross-multiplication. Seven numeric inputs and one withheld observation were reprocessed from their native inputs. All eight results were identical on the second application.

| ID | Native millions | Standard billions | Property tested |
|---|---:|---:|---|
| N1 | 12,345.67 | 12.34567 | No premature rounding |
| N2 | 1,000 | 1 | Whole billion |
| N3 | 1 | 0.001 | Small value remains visible |
| N4 | 0 | 0 | Numeric zero |
| N5 | −25.50 | −0.02550 | Signed arithmetic, independently of measure admission |
| N6 | 0.001 | 0.000001 | Fractional million |
| N7 | 9,007,199,254,740,993.01 | 9,007,199,254,740.99301 | Exact decimal digits beyond ordinary binary floating-point integer precision |
| N8 | Withheld | Withheld | No numeric substitution |

Changing the input currency, deleting the scale, replacing the source scale with billions under the millions-only rule, or supplying a reported value without a number all caused rejection in this small check. A separate local projection restored 12,345.67 million from the standard 12.34567 billion while leaving the common value intact. These are synthetic arithmetic tests, independent of the source reader and production runtime.

## 7. A post-parse rule can run early or late under the same contract

### 7.1 Ask for properties of the result

An early call means **after the parser has returned its table, before optional records persistence**. A late call means applying the same rule to a verified records table. A user requesting only native records need not run any alignment. The right unit of variation is the requested result, for example “identify the indicator and expand the size category” or “also resolve territory and assign the reporting date.”

| ID | Requested result | Needs | Can be attached to records? |
|---|---|---|---|
| J1 | Stable native role and definition | Verified series, native schema, field, qualifiers and applicable issue | Yes, keep native field and any unresolved distinctions. |
| J2 | Explicit dimensions from a coded field | Reviewed role and field map | Yes, recheck uniqueness at the expanded grain. |
| J3 | Common concept and definition | Native meaning, coverage and correspondence | Yes as an additional qualified reference where the storage profile supports it. A primary native key remains. |
| J4 | Common territory | Source key, level, parent or perimeter, native time and dated references | Yes as a separate qualified ID. Refresh on relevant reference changes. |
| J5 | Unit and scale required for this source field | Definition, template for approved conversion, verified native unit, magnitude and numeric status | Yes as an additional exact representation if useful. Keep the original amount. |
| J6 | Aligned reporting coordinate | Native period, series-specific calendar and exceptions | Possible as an addition. For the FNS pilot keep the source date in records and request J6 downstream. |
| J7 | Readable names and dimension terms | Concept, definitions, dimensions and requested languages | Resolve through a dictionary on demand. Retain the identity required for reproducing a past edition. |
| J8 | Qualified set of comparable facts | Required subset of J1–J7, acceptance conditions, required members and conflict policy | Usually an in-memory result for consumers. Its mere existence says nothing about model admission. |

These are separately requestable effects, not eight mandatory public operations or a fixed ladder of maturity. Some geography decisions can proceed independently of names. A reporting rule that depends on a definition must declare it. There is a single standard unit and scale for a given statistical definition. A requested property determines what work runs. Its value follows the domain rule alone. A view-specific rescaling is downstream work owned by that view. A product needing only native territory labels must not trigger a mandatory global match. A request for unit conversion without enough unit information must fail for that property.

### 7.2 A rule has a small, testable interface

A domain rule names its input properties, output properties, applicable native definition and corresponding standard definition, effective clock and interval, required references, supported scope and failure behaviour. Its body is either a reviewed mapping or a named pure function. It reports an outcome for the selected members and the actual references used. It cannot reach the filesystem, query a publisher, discover arbitrary references or read parser internals. Resolve any external reference through the surrounding action first.

Check the declarations when the series is registered. Reject a missing prerequisite, overlapping effective intervals for the same condition, cycles, incompatible units and two writers of the same property without an explicit resolution rule. Two alternative mappings may both be declared if their conditions are disjoint. After the input is known check that exactly one applicable meaning was selected for each required member. The effective clock is part of the rule key.

```python
def align(parsed, request, references):
    require_validated_native_table(parsed)
    rules = domain.rules_for(parsed.series, parsed.schema)
    plan = rules.required_for(request.properties, request.scope)
    work = start_from_native_columns(parsed)
    for rule in plan.dependency_order():
        covered = reusable_results(parsed, rule, request, references)
        work.attach_verified(covered)
        pending = applicable_members(work, rule, request) - covered.members
        if pending:
            work.attach_checked(rule.apply(work, pending, references))
    check_required_members(work, request)
    check_coordinate_collisions(work, rules.grain_for(request.properties))
    return qualify_selected_result(work, request)
```

This is illustrative evaluation inside a domain-bound action. It is not a second general execution service. A small fixed mapping table and an ordered tuple of functions suffice at first. The same proof obligations apply whether those functions run in one loop or separately. Only parallelise independent work on immutable inputs. A method that reads a property must declare it.

### 7.3 Reuse requires evidence about a particular result

Record the input table identity and native selection, effective rule and policy, exact reference identities, target definition and grain, properties produced, resolved and unresolved members, and the identity of the result. Store shared evidence once per coherent batch and compact row links to it. Keep the input entity, the activity and the resulting entity distinguishable [E7]. A single status on the whole release is too coarse. An independent execution certificate per cell is too expensive.

For one property and scope distinguish **already valid**, **computed**, **not applicable**, **unresolved**, **ambiguous** and **invalid**. Only the first two discharge a positive requirement. An explicitly optional member can be absent, with a reason. The side effects of writing a file, publishing a report or delivering an archive have their own completion conditions.

| ID | Change or repetition | Correct treatment |
|---|---|---|
| U1 | Same date coordinate requested twice | Reuse the qualified result or recompute from the native date. Never shift the already shifted date. |
| U2 | Same scale requested after records reopen | Reuse the recorded conversion or start from the preserved native number and magnitude. |
| U3 | New territory reference with the same parser and source table | Re-evaluate the affected matches and all dependent results. Reuse parsing when its output is sufficient. |
| U4 | New selection extends beyond previous coverage | Reuse proved members only. Request another parse outside alignment if a necessary native field is missing. |
| U5 | Revised publisher bytes for the same issue | Retain separate occurrences, recheck affected native facts, apply an explicit revision choice. |
| U6 | New display title or orientation | Refresh the affected presentation. Native facts and date correspondences are unchanged. |
| U7 | Native evidence needed by a new rule was discarded | Return an explicit missing-input result. The enclosing request may obtain other records or reparse if authorised. |

A previously validated value can be the parent of a new value. The parent's validation certificate cannot be copied to the child. Keep authoritative native columns intact. A change to a derived addition can often be repaired from those columns. A destructive early change that erases the original period, value or classification would remove that option.

### 7.4 Three equivalence tests decide whether early execution is safe

Let `P` be the independently validated parsed table, `E` a compatible subset of post-parse rules, `A` a full request and `R` a writer and verified reader for the chosen records profile. Fix the release, scope, definitions, reference editions and calendar policy.

1. **Placement.** `A(P) ≡ A(E(P)) ≡ A(R(E(P)))` and, for a sufficient native profile, `A(P) ≡ A(R(P))`.
2. **Repetition.** Applying the same request again to a result carrying its native base and valid additions leaves every statistical coordinate, value, status and coverage decision unchanged. A carrier lacking the required base must be rejected.
3. **Composition.** A restricted projection of a compatible combined request equals the independent request on the same base, including missing members and qualifications. A check that needs a whole group must see that group in both runs.

Compare semantic rows, relationships to source occurrences, definition and reference identities, and reasons for absence. Different execution IDs and additional verified storage events are expected. Exact byte equality is a separate requirement for original files. The tests do not assert that every pair of transformations commutes. For example, resolving a territory using an already shifted date, rounding before scaling or filtering out a parent before validating its total changes the question.

### 7.5 An independent replay check after removing all cell addresses

To test the handover itself, a separate in-memory JavaScript exercise first verified the industrial excerpt as in Section 2.1, then built a 216-row native table. The second function received **only** these eight fields per row.

| ID | Input to the second function | Scope of the test |
|---|---|---|
| B11 | Native subject label and a short native comparison role | Four unambiguous labels in the excerpt. No official territorial correspondence is claimed. |
| B12 | Start and end months in year-month form | The already parsed source periods |
| B13 | Unit, native number as an exact decimal string and status | Reported numeric entries only |
| B14 | An opaque occurrence ID | A stable link within the exercise, independent of the order in which the second function receives rows |

The second function had no workbook, sheet names, header text, row or column numbers. A three-entry table expanded `M_Y`, `Y_Y` and `M_M` into monthly against the same month of the previous year, cumulative against the comparable interval of the previous year and monthly against the previous month. It checked the unit, assigned one common index concept and formed keys from concept, native subject, interval, frequency, basis and unit. The comparison used ordered tuples of key, value, status and evidence link after sorting by key.

| ID | Input variant or fault | Observed result |
|---|---|---|
| V1 | Direct native rows | 216 unique results, used as the baseline |
| V2 | Early expansion of frequency and basis, followed by alignment | Identical |
| V3 | JSON serialisation and restoration of native rows | Identical |
| V4 | JSON serialisation and restoration after early expansion | Identical |
| V5 | Repeat expansion after restoring the early result | Identical |
| V6 | Reverse the incoming native row order while retaining occurrence IDs | Identical |
| V7 | Delete the first native role | Rejected for missing basis |
| V8 | Change the first unit to count | Rejected for incompatible unit |
| V9 | Append a duplicate of the second observation | Rejected for a key collision |

The exercise deliberately recomputed the two additions from the native role. It tests idempotent meaning, not cache reuse. It establishes a useful minimum for this table. It does not certify the managed records codec, an official geographic mapping, qualifications, or a full publication. Those require implementation tests with the real reader and runtime.

## 8. Commands and operations for an independent statistical step

### 8.1 Preserve the difference between doing work and promising a result

A **command** applies one bounded action to named inputs. An **operation** promises a useful result under a contract and can combine several commands. A scenario combines operations and a cascade combines scenarios. The user should be able to request a single useful transformation without constructing either of the latter. The domain provides method settings and competence. The common action supplies validation, invocation, evidence and output handling.

There is one tension in reusing the present alignment command. It promises `IntegratedDataset` and is tied to integrated mapping. A small source-preserving addition may require no external reference and must still yield independently reopenable source records. Returning a different dataset type from the same existing port depending on a flag would make downstream planning unreliable.

**Recommendation.** Keep one rule implementation with two typed result contracts. Retain the current comparable-result operation and add a narrow records-preserving operation only for the independently requested early result. Use the same rule evaluator in both. The following identifiers marked “proposed” are design names.

| ID | Callable contract | Required input → output | Authority and limit |
|---|---|---|---|
| O1 | Existing `operation.series.extract_*` alternatives, including workbook and structured input | Received material or supported intermediate → validated native table | Parser, including native validation. No target calendar or common territory lookup. |
| O2 | Existing `operation.observations.validate` | Native table → validated value and assessment | Reuse valid exact evidence. Revalidate changed source-preserving results. |
| O3 | Proposed `command.observations.standardise` inside `operation.observations.standardise` | Validated native table plus bounded properties → native table with permitted additions and an assessment | Invoke the shared post-parse evaluator in records-preserving mode. The operation includes validation of the new grain and output. |
| O4 | Existing `command.observations.align` and `operation.observations.align`, extended selection | Validated native or standardised records plus requested properties → qualified comparable result and assessment | Invoke the same evaluator. Require explicit mapping competence and effective references. No insertion into a database. |
| O5 | Existing `operation.records.open` with the appropriate reader and validation | Verified retained representation → independent native table or an explicit reason why it cannot be restored | The managed acquisition reader and direct operation need the same statistical replay guarantees. Verify each supported representation independently. |
| O6 | Existing product preparation and build operations | Qualified selection → view and requested representation | A native profile may accept O1 or O3. A comparable profile requires O4 or an equivalent accepted model slice. |
| O7 | Existing `operation.delivery.files` and `operation.delivery.zip` | Frozen selected artefacts → requested transfer | No statistical rules, publisher assumptions or additional parsing. |

Do not add a separate public identifier for each source, column, calendar, geography or combination of them. The executable distinction is the combination of action, source series, schema, requested properties, scope and output contract. O3 and O4 may each select a single supported rule such as expanding a coded classification. The classification logic exists once. If a single source-preserving effect is required, use O3. A strict assertion of comparability belongs to O4. A caller requesting an aligned date alone has not requested a fully comparable dataset.

Source inspection and alignment inspection are different questions. A parser preview can show the matched asset, layout, regions, headers, native fields and expected coverage. An alignment preview can show the supplied schema, target definition, rule applicability, required references, conflicts and unsupported properties from a small verified table. Prefer exposing these as structured assessments from the corresponding methods first. Add another public operation only if its result is independently useful and has an acceptance contract.

### 8.2 Example calls showing the logical boundary

These examples describe operation inputs. They are **not existing SDK syntax**. No example installs a scenario or opens an implicit network path.

```python
parsed = extract(source=sme_register, material=received, fields=regional_counters)
native = standardise(parsed, properties=("source_role", "dimensions"))
retain_records(native)                       # optional independent effect

dated = standardise(native, properties=("reporting_date",))
facts = align(native,
              properties=("concept", "territory", "reporting_date", "unit"),
              references=approved_references)
```

`dated` is a request to add a coordinate while keeping native records intact. In this example the pilot saves `native`, not `dated`. The register’s calendar is fixed in its domain. The graph can share the date evaluation. If only `facts` is required, call O4 directly on `parsed`. It resolves its own prerequisites. Requiring every user to call O3 first would defeat late application.

For a scale change alone, `standardise(parsed_debt, properties=("quantity",))` promises the amount in the standard unit specified for this field. A full `align` request calls the identical conversion rule. There is deliberately no argument for a view identifier, multiplier, output unit, alternative mapping or date shift.

An independent product can start with `open_records` and call O4 without an original or network. If only exact originals were requested, do no parsing or alignment. If the user asks for originals and an aligned preview, acquisition feeds two independent branches. Failure to save an original must remain visible even if the preview succeeds.

### 8.3 Adapt the existing runtime in bounded steps

1. **Declare the request.** Extend the parameter profiles in `actions/model/parameter_profiles.py` and the domain settings with allowed property IDs, selected members and required coverage. Bind parameters explicitly through command, operation and managed call. Reject unknown or unsupported properties before optional acquisition where possible. Neither free-form expressions nor UI labels are executable policy.
2. **Make applicability real.** `actions/operations/_transitions.py:159–168,231–236` treats alignment specially for placement and has a broad source selector for observation operations. Require actual method competence, accepted input schema and supported purpose. Avoid claiming all sources support a new correspondence. Keep the release choice inside the domain.
3. **Run an explicit graph first.** Call the existing builder, the requested typed post-parse action and the existing downstream consumers. Use one graph and its input references. The recipe in `actions/operations/processing/recipe.py:11–110` already has explicit binding and bounded planning, including 100 decisions and paths up to 12 steps. Batch observations by compatible scope. A planning decision per cell would exceed this design.
4. **Preserve acceptance.** Submit actual consumed evidence through `context.use` and scoped evaluations through `context.qualify`. `core/execution/context.py:147–163` bounds qualifications to 128 per context. Use an applicable source-preserving validation rule for O3. Never invent a reference use to qualify O3 as integrated mapping. For O4 account for the dictionary and references actually consulted and check member coverage in addition to the general mapping assessment.
5. **Expose the actual result.** Return the assessment alongside O4's dataset, propagate unresolved members, record the new grain and bind validation to the actual output. `shared/data/datasets/models.py:15–49` makes integrated and derived datasets subclasses of the source carrier. A broad type test is insufficient permission to feed them back into the native reader or apply a second mapping.
6. **Enable automatic planning later.** If the generic planner must discover O4, declare an internal processing stage such as `aligned_observations` with explicit data ports, qualifiers and consumer constraints. Keep records-preserving work explicit until same-stage property gains are representable without cycles. A processing stage is independent of disk positions. Do not teach the planner to prefer an unqualified source value because it is one hop cheaper.

A source-level claim with exact scope cannot serve as proof of every possible subset. Use required, optional and alternative member expectations, preserve open or unknown coverage and check a requested subset explicitly. The relevant existing contracts are `shared/data/expectations/models.py`, `shared/data/qualifications/models.py` and `domains/lifecycle.py:167–189`. Proven usability for one question must remain visible even when another question about the same release is unresolved.

## 9. FNS as a complete example of post-parse alignment

### 9.1 Two independent inputs and one reusable question

Use the Tula Oblast archive case as an acceptance example. The source values below come from the monthly FNS archive comparison. They were not newly fetched from the publisher for this experiment. A file containing a projected regional table can have a different schema from the response or original form. Its reader must identify the schema before assigning field roles.

| ID | Property | Form 1-YUR | SME register |
|---|---|---|---|
| F11 | Source field for this case | Part I, `c08_1000` in C3 | `cnt_ul_micro`, region level 0 |
| F12 | Possible recognised projected field | `le_bankruptcy_proceedings__all` | `ul_micro` under the corresponding reviewed projection |
| F13 | Native meaning | Legal entities in bankruptcy proceedings, all legal kinds | Microenterprises registered as legal entities |
| F14 | Native date, subject and count | 2026-12-01, Tula Oblast, 243 | 2026-11-10, Tula Oblast, 13,169 |
| F15 | Proposed common concept | `fns.1yur.bankruptcy_proceedings` | `fns.sme.registered` |
| F16 | Required dimensions | `legal_kind=all` | `entity_class=legal_entity` and `size=micro` |
| F17 | Quantity | Stock, unit count, scale 1 | Stock, unit count, scale 1 |
| F18 | Common reporting slot | 2026-12-01, directly from the first-of-month snapshot | 2026-12-01, under the tenth-day rule |
| F19 | Optional display label | 30 November 2026 under a month-end presentation | 30 November 2026 under the same presentation |

The same subject and reporting slot support placing these series side by side. They do not authorise an addition, a ratio with an assumed common population or a claim that both were measured on the same day. The first count concerns proceedings underway. The number of entities that ceased after bankruptcy liquidation is a different indicator. The register covers an explicitly defined subset of business entities.

### 9.2 Form 1-YUR needs historical field applicability

`domains/fns/common/mappings.py:114–171` makes the following temporal distinction. Keep physical evidence checks in the parser. Once it has returned the table, the correspondence consumes the verified schema and field. A date alone cannot turn an unfamiliar file into an accepted layout.

| ID | Applicable monthly observations | Native mapping for proceedings, all legal kinds | Treatment |
|---|---|---|---|
| Y1 | Earlier A, B and C1 through January 2021 | No reviewed proceedings field | Known lack of this series in the mapping. Never emit zero. |
| Y2 | C2, February 2021 through January 2023 | `c09_1000` | Bind the proceedings role, retain the native key. |
| Y3 | C3, from February 2023 within confirmed coverage | `c08_1000` | Bind the same role after checking definition and release. |
| Y4 | Unknown or contradictory edition | None assumed | Preserve the material or native evidence that actually qualified. Block the unsupported comparison. |

The native form interpreter can recognise a field and verify its geographic row without deciding every possible future concept. A separately reopened wide record may already carry the standard role. Validate that profile once and prevent a second reinterpretation as raw form columns. Earlier legal groupings can also have different boundaries. When a historical category excludes entities contained in the modern category, only a reviewed calculation from adequate constituents can reproduce that broader total.

### 9.3 The register calendar is a domain rule on an already parsed date

`domains/fns/methods/interpretation/sme.py:43–102` parses `stat_date`, checks typed counters, distinguishes levels, enforces subject uniqueness and reconciles controls. The alignment rule receives the resulting date and native subject. The target coordinate follows the rule below, conditional on the verified register series, supported issue and monthly snapshot basis.

```python
def sme_reporting_date(observed):
    if observed.day != 10:
        return unresolved("outside_reviewed_tenth_day_policy")
    year = observed.year + (observed.month == 12)
    return date(year, observed.month % 12 + 1, 1)
```

| ID | Native value retained | Requested reporting coordinate | Optional display month end |
|---|---|---|---|
| M11 | 2026-11-10 | 2026-12-01 | 2026-11-30 |
| M12 | 2026-12-10 | 2027-01-01 | 2026-12-31 |
| M13 | 2024-02-10 | 2024-03-01 | 2024-02-29 |
| M14 | 2016-08-01 exceptional register release | Unassigned until a separate exception is approved | Native presentation remains available. |
| M15 | 2026-12-01 form 1-YUR | 2026-12-01 under its own rule | 2026-11-30 |

The existing `shared/time/reporting_dates.py:16–25` maps a first-of-next-month input back to the previous month end and a tenth-day input to the same month end. Both are useful for display. Neither directly implements the requested tenth-to-next-first assignment. Reusing the name `next_month_start` by intuition would reverse the intended direction.

For a request for the reporting slot 1 December, the domain can narrow discovery to the 1 December form and the 10 November register issue, subject to declared exceptions. This planning hint never overwrites `stat_date`. Validate each actual observation against the requested slot after parsing.

### 9.4 Resolve names, totals and eligibility once

For `fns.sme.registered` maintain the concept definition, unit term, source population and allowed dimensions together. Attach reviewed primary Russian labels and English equivalents to the concept, legal-entity member, size member and combined short caption. Expose a stable selection such as `concept=fns.sme.registered, entity_class=legal_entity, size=micro`. A screen can present searchable names and an exact definition. A report designer can use a short caption without embedding register counter codes.

The three legal-entity size classes in this Tula example contribute 13,169, 1,598 and 163. A projected table missing the published legal-entity total can support a **derived** total of 14,930 if the classes are present, mutually exclusive and exhaustive. A separately reported total keeps its own reported status. Their agreement is a control. The all-subject register total of 55,964 has a wider perimeter. A calculation should emit separate records with inputs and definition. It should never manufacture a publisher field in the parser or the alignment dictionary.

A concrete test for decoupling is to remove every FNS-specific field code from a product definition. A workbook can place proceedings by region on one sheet and corporate microenterprises on another. A slide can compare the current counts and show both actual dates. A time-series view can use a single region, a release note can list revisions and a national summary can select a published aggregate. None needs to know which historical column corresponds to proceedings. A request for only one measure should touch only that source and its controls.

## 10. Irregular sources test the separation of responsibilities

### 10.1 Bank of Russia lending tables require more than a sheet number

Two declarations demonstrate the risk of a global worksheet dictionary. `domains/cbr/series/corporate_lending/corp_debt_subj.py` binds `01_05_D_Debt_subj.xlsx` to six debt variants. `domains/cbr/series/household_lending/mortgage_debt.py` binds `02_14_Debt_mortgage.xlsx` to twelve mortgage variants. Their respective `_common.py` declarations use overlapping local IDs. The IDs are keys in the software's variant tables, not universal publisher codes.

| ID | Local variant | Corporate debt by region | Mortgage debt |
|---|---|---|---|
| C11 | `total` | Total debt | Total mortgage debt |
| C12 | `table_4` | Overdue component in roubles | Total including acquired rights |
| C13 | `table_6` | Overdue component in foreign currency | Overdue component in roubles |
| C14 | `table_8` | Absent from this six-variant declaration | Rouble amount including acquired rights |

A static enumeration of the six variant tuples in these two common modules found 26 literal declarations, 13 distinct local IDs and five IDs linked to multiple distinct title patterns across the tuples. Count the first two string arguments of each `TableVariant` constructor and group distinct second arguments by the first. This measures reuse of labels. Different patterns alone do not prove different statistical definitions. C12 and C13 show concrete differences.

The parser must verify source, workbook family, variant and section, then return a native role such as “overdue corporate exposure, rouble denomination”. Only after parsing can a correspondence decide whether it belongs in a particular lending series. The common definition should preserve at least borrower population, lending product, stock or flow, overdue status, acquired-rights coverage, denomination group, reporting currency and magnitude, activity, territory and period where relevant. These dimensions are a constrained set of **observed combinations**. Generating every combination would invent unsupported facts.

The specialised `domains/cbr/methods/tables/corporate_lending/debt/schema.py:11–100` for a separate debt layout explicitly distinguishes foreign currency **and precious metals**. Do not copy that broader perimeter to every field abbreviated `fx`. Use each source definition. A consumer requesting only overdue rouble debt should trigger the corresponding native variant and its necessary controls, not twelve measures throughout the workbook.

### 10.2 A section can change both time and indicator inside the same column

`tests/unit/cbr_statistics/test_alignment_semantics.py:197–217` defines a synthetic worksheet with two sections. B4 is 10 micro borrowers with debt as of 1 February 2019. B8 is 2 micro borrowers receiving credit during January 2019. Both belong to column B, use the same subgroup text and have unit count. A single column-wide period binding is rejected as ambiguous in the test.

The parser key must therefore include the section. `domains/cbr/common/semantics.py:6–24` already offers row and period bindings by series, sheet and number. Add section context where it is necessary. A declared row override in `domains/cbr/methods/interpretation/statistics.py:382–413,506–549,570–588` does not by itself mean “read only these rows”. Other rows can still acquire path-derived identifiers. Such identifiers help trace native evidence. They are unsuitable as stable common measures across insertions or repeated labels. Use an explicit output allowlist when the scope is closed.

The row conversion in the same file at lines 25–40 projects metric ID, unit, scale and kind without explicitly projecting `MetricRef.definition_id`. Preserve the definition or its recoverable dictionary key. Keep evidence-only source positions out of the comparable grain. The current regional finance product in `actions/products/regional_mart/periods/inputs/finance.py:31–84,173–243,284–366` still resolves meaning through source titles and sheet information. Replace each such dependency only when a corresponding native role, tested mapping and output comparison exist. A product should select “overdue rouble debt”, never use a substring of a sheet title as the final evidence of that meaning.

### 10.3 A concrete consistency check can run before any data is read

`domains/cbr/series/corporate_lending/sme_by_activity.py:8–30` declares an issuance workbook and a corporate meaning of flow. Its quantity tuple includes flow, while the semantics and source measurement refer to `credit_debt_stock`. The corresponding `corp_new_loans_c.py:13–30` uses the same activity issuance variants with `credit_issuance_flow`. This is a contradiction in declarations. It does not establish that any particular published value is wrong.

A registration check should compare the declared measurement, allowed quantity kinds, period model and native section roles. Reject a single-purpose series that simultaneously claims incompatible kinds. Permit a mixed workbook when each section has a separately declared kind and time basis. Review the real source and its tests before deciding which label to correct.

`domains/cbr/methods/interpretation/industries.py:58–78` illustrates a useful partially structured result. It already includes a native industry code as metric, Russian industry label, region and parent, date, period, amount in millions of roubles, measure and currency scope. On a common lending grain the industry can become a dimension of a debt or issuance concept. Preserve the original industry code, its classification and the original measure. Putting industry alone in the final metric key would conflate a flow with a stock.

### 10.4 Rosstat KEP2 needs a bounded parser and a small statistical dictionary

The KEP2 list in `domains/rosstat/common/kep2.py:16–37` selects eleven indicators and includes retail subgroups. The parser in `domains/rosstat/methods/interpretation/kep2.py:102–144,187–260,303–363` already uses several necessary techniques. Keep them on the parser side.

| ID | Parser obligation | What the resulting table must carry |
|---|---|---|
| R11 | Resolve the contents in A:B and E:F to reviewed sheets. Preserve parent context for subsections. | Native indicator and section role, including subgroup and measure |
| R12 | Check the year column, quarter band C2:F2 and month band G1:R1. | Explicit annual, quarterly or monthly interval and frequency |
| R13 | Verify reviewed title, units, relevant markers and the next section boundary. | Amount or comparison role, native unit, magnitude, value status and notes |
| R14 | Apply the explicit continuation and duplicate-year policy to source rows. | Selected occurrence and references to other candidates, without filling blank numeric cells from rejected rows |

In the synthetic investment case (`tests/domains_target/rosstat/fixtures.py:11–65` and `test_tables.py:68–153` in that directory), sheet 1.6 has year 2024 in A5, 1,000 in B5, 200 in C5 and 100.1 in G5. The continuation G6 gives a decimal-comma value 110.2 with footnote 1. Under `last_source_row` the selected occurrence is the later **row**. B5 and C5 remain evidence. Copying their values into the later row would create a combination the selection rule never approved. The selected January observation covers 1–31 January 2024 and the fixture tests a 1 February display date. A missing section must not steal the next section's values.

After this parse the domain correspondence for the absolute monthly investment value can map a known native role to its definition and unit. If the confirmed scale is one billion roubles, 110.2 in the native scale is 110,200,000,000 roubles in units of one. Keep the 110.2 and magnitude. A comparison block with percent units is a different role regardless of proximity. The same alignment rule must work if the whole block moves to another sheet and the parser still returns the same native facts.

The test for selected-sheet decoding compares retained cells and interpreted results with full decoding. Extend that technique to member selection, controls and reordered source content. A test fixture proves behaviour for that constructed pattern. A changed publisher layout still needs review.

### 10.5 The same handover works outside spreadsheets

| ID | Source and implementation | Parsing responsibility | Alignment responsibility |
|---|---|---|---|
| X1 | Bank of Russia forms, `domains/cbr/methods/tables/reporting_forms/geometry.py:7–40` | For 101 preserve `REGN`, `NUM_SC`, `IITG`, `PLAN` and `A_P` as applicable. For 803 preserve group identity, section, row and separate adjustment channels. | Map the correct account or line under the effective form and population. A banking group is distinct from a bank with the same numeric code. |
| X2 | Form 102 in the same geometry table | Alternatives `SIM_ITOGO`, `SIM_ITOG` and `SIM_R` use a first-present choice. Detect conflicting simultaneous candidates under a strict reader. | Establish line definition, reporting basis and time interval. No downstream field-name guessing. |
| X3 | Bank offices, `domains/cbr/methods/tables/service_network/bank_offices/parser.py:270–378` | Resolve the HTML table, header depth, spans and section context. | Resolve the bank, office type, territory and observation basis. A carry to a later date is a separate, bounded policy. |
| X4 | Ministry of Finance, `domains/minfin/methods/tables/budget.py:8–54` and `methods/interpretation/budget.py:18–109` | Find the bounded period row, validate ordering, identify row code and label, preserve the native stock, YTD, annual or other flow. A tie by count currently favours the earlier row. | Require an unambiguous basis for combination. A stricter parser should reject unexplained competing header rows. |
| X5 | Ministry of Finance documents, `domains/minfin/methods/interpretation/documents.py:18–63` | Verify text anchors and block coordinates, row label and native value. | Map the verified role and native instant. The alignment operation never reopens a document. |
| X6 | Frank RG, `domains/frank_rg/common/layouts.py`, `methods/tables/extraction.py` and `methods/interpretation/cells.py` | Use reviewed material or layout evidence, typed anchors, explicit cell rules and duplicate checks. | Distinguish a known publisher measure from a proven common equivalent. A missing formula cache is not zero. |

The reusable interface is narrow. Each reader delivers enough typed source context for the next operation to make a statistical decision. It need not expose the mechanics of XML, HTML spans, DBF fields, document blocks or a workbook contents page.

## 11. One execution for several consumers

### 11.1 Plan from the requested facts, execute from the verified input

A product selects concepts, filters, an available time coordinate, membership, quality requirements, cut-off, language and output. It does not specify a worksheet search. Planning can inspect declarations in reverse order without applying alignment to raw material.

1. For each requested statistical selection, find the source roles that can supply it. Preserve qualifiers such as bank versus group or stock versus flow. Exclude incompatible calendars, perimeters and unsupported historical periods.
2. Check retained records first when their release, completeness, certification and policy satisfy the question. If a valid model slice is explicitly allowed, compare it under the same conditions. A local-only request must never fall back to an external fetch.
3. Translate missing native roles to parser scope. Include all controls, necessary parent fields, header evidence, revision candidates and boundaries. Coalesce only compatible reads. Preserve masks for each output and for controls.
4. Acquire or open each required occurrence once under the chosen source and access policy. Parse one compatible scope, validate it and only then pass the resulting table to the shared post-parse evaluator.
5. Apply compatible common work once. Resolve the one applicable mapping per field. Apply any view-specific procedures only on each product branch after the shared result. Assess the exact members required by each consumer. Keep each requested save, render and delivery visible as a separate outcome.

A query for all legal entities in bankruptcy proceedings by region and a slide for one region can share the same 1-YUR native table and common interpretation. A register query for that region can run concurrently. A later source failure may block the combined product while leaving an independently successful 1-YUR export available. Publish a multi-member edition only after its own completeness policy is satisfied.

### 11.2 What may and may not be shared

| ID | Reusable result | Conditions for sharing | Invalid shortcut |
|---|---|---|---|
| J11 | Material | Same verified bytes, acceptable provenance, occurrence and access conditions | Same URL with a mutable body |
| J12 | Decoded evidence | Same material, decoder and evidence quality, sufficient scope | Treating an omitted area as a blank cell |
| J13 | Parsed table | Compatible release, parser rules, native schema, closure over controls and coverage | Assuming the union of each axis is the union of predicates |
| J14 | Statistical addition | Same native input, role, rule, applied references, effective clock, policy and proved subset | Grouping by display label or by the presence of a populated field |
| J14U | Standard quantity | Same native magnitude and applicable domain unit requirement, independent of the chosen view | Reusing an amount in millions as if it were billions |
| J15 | Comparable selection | Same target definition, cut-off, conflicts, components and qualified coverage | Treating all successful child calls as proof of combined completeness |
| J16 | Product and transfer | Same input selection and rendering parameters for rendering. Same destination and effect requirements for delivery. | Treating a previous render as evidence that the file arrived |

Sharing a superset is safe only when projecting it preserves the result of an independent request. For example, a comparison requiring an entire hierarchy cannot use a subset stripped of its parents, and two different duplicate-year policies cannot share the already selected winning row. They may share the same candidate evidence. For an overlapping pair of requests preserve S1 and S2 from Section 2 as distinct predicates with a shared S4 read. A consumer's assessment must refer to its own scope.

Choose the least costly **admissible** entrance. Include original verification, decoding, memory, transport and the requested write effects in the cost. Fetching a small additional sheet can be cheaper than decoding an entire file again. A method unable to read a region selectively can decode the full carrier, extract the narrow set and state where selection was applied. Report the difference between sheets opened, cells inspected, values selected, controls consumed, rows aligned, rows blocked and outputs delivered.

Separate bounded network concurrency from workbook decoding and memory limits. Build one sparse index per inspected sheet or region. `shared/data/workbook_cells.py:33–54` provides a linear cell lookup and a dense values representation. Repeated scans inside a value loop and dense expansion of largely empty dimensions are avoidable. Indexing the selected cells once takes space proportional to those cells. Work can then follow the selected values and controls. This is a complexity argument. Benchmark actual files before choosing worker counts or promising timings.

### 11.3 The same semantics have to survive storage and scheduling

| ID | Request | Required work | Durable outputs if requested as shown |
|---|---|---|---|
| P11 | Archive the publisher files only | Discover, acquire, verify, retain | Exact originals, optional file or ZIP delivery |
| P12 | Build records directly from external material | Receive bytes, parse, validate, optionally apply a named records profile | Records only, optional file or ZIP delivery |
| P13 | Rebuild from originals offline | Open the selected release and parse without network access | Selected records and/or products |
| P14 | Produce a comparable view from fresh material without retaining either intermediate | Parse in memory, validate, align and prepare the requested representation | Only the chosen Wiki output, or just a returned value |
| P15 | Refresh a calendar or dictionary on known records | Open, check sufficiency, apply affected rules and rebuild dependent views | Changed outputs. No re-download or mandatory original. |
| P16 | Build native and common views together | Share the native dataset and branch after validation | Separate views with explicit native or aligned time labels |
| P17 | Use a future model slice | Verify equivalent meaning, scope, revision and references | Independent product or query result. No second application of the same shift. |

In a scheduled repository run, the same callable operations can check for new or revised releases, compare evidence, acquire changes, refresh the selected records and rebuild affected Wiki products. A mutable issue must be checked for corrections according to the source policy. A transient failure is not proof of no update. Retain the last accepted edition until its replacement satisfies publication conditions. Repeating an unchanged run should produce no statistical changes and no redundant publication. Changing only a label should not trigger downloading the history.

An isolated notebook should be able to run the same logic with verified local originals or records, supplied dictionaries and no external connection. Keep placement, paths, output formats, scheduling and notifications outside domain rules. A run requiring a missing reference should identify that reference and the blocked scope. It must not discover an alternative public authority without an explicit request. These are execution requirements, not a workflow deployment.

### 11.4 A model and a Wiki can require different strengths of proof

A Wiki can display a publisher-only observation with a qualified caution, a timeline with a marked break or a comparison with complete coordinates. Its profile decides which is allowed. A shared analytical model has separate admission constraints. `core/storage/universe/model.py:71–154` checks target and metric, unit, quantity, magnitude, status and effective mappings. A derived total can be useful to a report even if the current contribution route admits only reported values. Do not relabel the total to obtain admission.

The general interface should carry the facts and their qualifications to either consumer. A transformation to a particular model’s measure key and its conflict handling stay at the model boundary. The first implementation needs no SQL schema or database service.

## 12. How to add or repair one source without changing every product

### 12.1 A practical authoring procedure

1. **Write the intended answer first.** Pick the measures, useful breakdowns and exclusions. Write one expected native row and one expected standard observation independently. Identify the source, file, release, territory, date, unit, value and origin for both.
2. **Collect the smallest discriminating examples.** Include a normal issue, a neighbouring layout or date boundary, one subtotal, a missing or special value and a plausible wrong match. Select a multi-section counterexample when columns repeat. For an existing reader, inspect its actual output before designing new extraction.
3. **Choose the cheapest adequate parser.** Use a field map, a guarded coordinate, a bounded matrix or a custom parser. Identify controls and declare their role. Restrain the supported area explicitly. Verify that every value carries enough context when detached from the file.
4. **Freeze the native handover.** Define the schema, native grain, required context, storage representation and inverse reader. Confirm that a verified reopened table can be used without the publisher or workbook.
5. **Author the alignment requirements in the domain.** For each native field or section role specify definition, naming terms, dimensions, subject correspondence, native time basis, standard reporting rule, source unit and magnitude, required common unit and magnitude, status treatment, applicability, exceptions and exclusions. Declare exactly which properties must be available to claim full alignment.
6. **Test alignment with the parser absent.** Hand the same native rows to each requested rule separately and together. Reorder rows, repeat evaluation, replace references, remove an essential field and challenge the grain. Confirm the standard result is independent of every product.
7. **Connect consumers last.** Choose native or comparable inputs, select dimensions, then apply local procedures and render. Compare the observed facts with the independent expectations. Reuse shared arithmetic without placing individual presentation requirements in the source domain.

A good editing surface is a generated table with one row per supported role. Show the applicable input schema, contributing field, source definition, standard concept, generated dimensions, required units, calendar, validity, coverage, controls, status and named method where applicable. Generate a separate parser preview of matched positions. Clicking a field can connect these views for review. Each source declaration still has one authoritative owner.

### 12.2 Two explanations, joined by native identity

**Parser explanation.** The selected release matched one layout. One section supplied the relevant period and territory. The header, unit and boundaries matched. The chosen value and control occurrences have evidence links. An alternative was excluded by a stated row policy. The native table covers a declared set.

**Alignment explanation.** The parsed field and native scope selected a specific rule. The input field represented a microenterprise registered as a legal entity. The measured date was 10 November 2026. The register rule assigned 1 December 2026. The unit remained a count, and the subject match used the dated register correspondence. Any unresolved member has a reason and a statement of which uses it blocks. This explanation can be produced with no access to the workbook.

A third, shorter **view explanation** can say that the December reporting slot appears under the November month end and which unit is displayed. The view can trace back to the common result. It cannot certify its own statistical mapping.

| ID | Detected condition | Local response | What can continue |
|---|---|---|---|
| Z1 | Unrecognised layout, two matching sections or changed basis | Stop the affected parse, retain candidate locations for review | Original retention and independent inputs |
| Z2 | Valid table, missing native input for one rule | Identify the absent field or evidence and affected members | Other qualified properties, native uses and an explicit acquisition decision |
| Z3 | Overlapping mappings, ambiguous subject, incompatible unit or unknown effective interval | Withhold the disputed coordinate and show the candidates | Other members if the requested acceptance permits them |
| Z4 | Unresolved group control | Report the missing or conflicting operands and coverage | Diagnostic inspection or a qualified narrower result with independent evidence |
| Z5 | Two contributions to one standard key | Preserve both releases or definitions, apply a reviewed choice or report a conflict | Unaffected keys |
| Z6 | Several facts in one displayed cell | Identify the dimension omitted by the view, require a filter or authorised calculation | Existing standard facts and other products |
| Z7 | New label or local display unit | Invalidate the affected view only | Parsing, stored records, common facts and other views |

Never select the first candidate solely for convenience. Never force a missing observation to zero. A critical failed guard can block a source area without suppressing a successful independent file. The overall request still reports exactly which requested effects remain incomplete.

### 12.3 Change impact should follow meaning

| ID | Publisher or user change | First responsible component | Verification |
|---|---|---|---|
| D21 | Layout moved, fields unchanged | Parser layout declaration | Equal native facts, new physical evidence, unchanged standard meanings |
| D22 | Same position now measures a different population | Native definition and dated correspondence | A visible break or a reviewed bridge |
| D23 | Source changes millions to billions | Parser unit evidence and dated unit requirement | Unchanged standard magnitude for equivalent values and no double division |
| D24 | A newly approved geographic reference resolves an ambiguity | Subject correspondence | Only affected subjects and dependants change when sufficient native context survives. |
| D25 | A source adds a sheet irrelevant to the selected indicators | Layout guard and scope review | No new measure by accident. A guarded closed sheet sequence may intentionally refuse the change. |
| D26 | A new Wiki table needs a different rounding convention or local unit | Product procedure | Identical comparable records before and after the edit |
| D27 | A new Wiki table needs a genuinely new indicator | Domain if a new source meaning is required, calculation if a new value must be derived | Reusable statistical result before layout work |

This separation contains the maintenance cost. With five layouts, ten measures and twenty views there is no reason to implement a thousand combinations. Reuse a layout rule when native roles are unchanged, a statistical definition when its meaning is unchanged and a view when the selected common contract is unchanged. The actual work depends on the number of genuine differences. Rare irregular publications remain legitimate exceptions.

## 13. Implementation sequence and decisions to make first

### 13.1 Prefer the smallest design that survives the counterexamples

| ID | Candidate | Strength | Failure that determines the decision |
|---|---|---|---|
| A11 | Perform all alignment inside each parser | Convenient first export | A changed calendar or reference requires the workbook again. Independent invocation and records replay disappear. |
| A12 | Let every Wiki product interpret source records | Fast to build one sheet | Products drift on dates and units. A new consumer must discover source semantics again. |
| A13 | Construct one large spreadsheet rule language | Common editing surface | Fixed patterns are easy, irregular sections require a growing interpreter and the same tests as domain code. |
| A14 | Force a model load before any comparable view | Strong central persistence | Unnecessary dependency for single-use, offline and file-based work. |
| A15 | Independent parsers, a verified native table and common post-parse operations with domain requirements | Direct invocation, reusable records, one statistical answer and local views | Requires clear native schemas and tests of the handover. Recommended. |

A useful measure of success is how many existing owners must change when a publication moves a column or a user asks for an individual display. The first should normally touch a parser and its fixtures. The second should normally touch one product and its tests. A substantive measurement change deserves an explicit domain decision even if the workbook looks identical.

### 13.2 Sequence the work around evidence

| ID | Work package | Exit condition |
|---|---|---|
| I1 | Fix the native handover for the two FNS series. Document regional and full-source scope separately. Preserve the verified source context in the inverse reader. | For each supported representation, original, in-memory and restored paths agree on native observations and known gaps. |
| I2 | Author one FNS correspondence table per file family. Include definition cards, applicable fields, territory requirements, units, calendar and exceptions. | Unit tests from hand-built native tables require no parser, network or product. Only supported combinations qualify. |
| I3 | Implement the shared rule evaluation, exact scale helper, standardisation result and comparable result contracts. Bind them explicitly to existing actions. | Individual property requests, combined requests and repeat calls give the same facts. Scope and validation evidence survive. |
| I4 | Add one monetary counterexample from a verified lending table. Resolve the contradictory issuance metadata before trusting it. | An approved millions-to-billions requirement runs exactly once and an individual product transformation leaves the standard value unchanged. |
| I5 | Connect one existing product entrance and one independent non-workbook use. Compare against hand-reviewed facts. | Both consume the same qualified results with no source lookup logic in the product. Native-only use still works. |
| I6 | Exercise an irregular Rosstat block and multi-section credit table. Compare selective and full reads and bound the read scope. | Moved positions preserve native facts where authorised. Conflicting context stops the affected interpretation. |
| I7 | Add automatic route discovery and incremental reuse only once explicit calls pass. Measure cold execution, repeated execution and one changed reference. | No unrequested access, no duplicated compatible work, visible partial failures and independent delivery outcomes. |

I1–I3 are the first useful implementation. I4 prevents a count-only example from dictating monetary arithmetic. I5–I7 establish portability and efficiency. These packages are changes to existing capabilities and tests. They do not require new user scenarios, a scheduling framework, a visual rule editor or a universal database.

### 13.3 Minimum acceptance matrix

| ID | Challenge | Required outcome |
|---|---|---|
| T21 | Run only the parser with no common reference data | Obtain a validated native table when native inputs are sufficient. |
| T22 | Run only alignment with no original, network, workbook decoder or report | A sufficient parsed table plus approved references yields the same standard facts. |
| T23 | Parse once, request two properties early, reopen, then request all | Same output as full late alignment. Original date, amount and dimensions remain recoverable. |
| T24 | Request the same property twice or in two overlapping products | No double shift, double conversion or leaked members. Independent assessments agree with the combined run. |
| T25 | Ask one product to display millions and another billions | Identical common data and alignment evidence. Only the local projection differs. No product ID in the alignment cache key. |
| T26 | Change a header position, a comparison basis and a unit in separate tests | Verify moved position or refuse under the declared layout. Reject unsupported statistical changes independently. |
| T27 | Present a known historical absence, a blank, a withheld value, an unread field and a zero | Distinct outcomes and coverage. No synthetic observations. |
| T28 | Resolve the same local sheet key under the two credit series | Preserve different meanings. Validate stock and flow separately within repeated columns. |
| T29 | Apply a revised reference, then an unchanged rerun | Recompute affected properties from native values. Reuse admissible work on the unchanged rerun. |
| T30 | Make one file fail during a combined acquisition and make a delivery fail after rendering | Report both requested outcomes accurately. Preserve completed independent work and the last accepted edition. |
| T31 | Run the three industrial comparisons and the two overlapping selections | Preserve 216 keys in the tested sample, 21 distinct requested cells for the paired case and exact per-consumer projections. |
| T32 | Attempt to pass a new unit, multiplier, calendar or dictionary in a view request to alignment | Reject the override. An individual presentation procedure can transform its own input after the shared result. |

**The design is ready for an implementation decision when the two FNS examples can be explained entirely from parsed tables.** For any new publication ask three concrete questions. Can the reader produce the required native distinctions? Can the domain assign the one standard meaning using only that table and its references? Can a new view be built without editing either? These questions put the variation where it belongs and reveal whether a proposed abstraction is useful.

## 14. External technical references

The following sources support specific distinctions used in this design. None prescribes Stratbox's file hierarchy, a particular library dependency, the FNS reporting calendar or a universal scale for monetary values.

| ID | Technical reference | Supported proposition and use here |
|---|---|---|
| E1 | [UNECE, Generic Statistical Business Process Model, Process phase](https://statswiki.unece.org/spaces/GSBPM/pages/522420489/GSBPM%2Bv5.2%2BV.%2BDescriptions%2Bof%2BPhases%2Band%2BSub-processes) | Integration, classification and derivation are distinguishable statistical activities. Integration can occur at different points in processing. Section 1 uses this distinction to separate source coding, common correspondence and producing a new value. |
| E2 | [SDMX Information Model, structural metadata and series keys](https://docs.sdmx.org/latest/framework/framework/3_framework-the-sdmx-information-model/) | Series identity depends on dimensions. Time, values, attributes and code lists have separate roles. Sections 1 and 6 use these distinctions to keep statistical meaning portable across carriers. |
| E3 | [W3C, The RDF Data Cube Vocabulary, sections 5.2–5.3](https://www.w3.org/TR/2014/REC-vocab-data-cube-20140116/) | Dimensions identify observations, measures carry observed quantities and attributes qualify them. A slice fixes dimensions. Sections 2 and 6 apply this to comparison bases and product selections without requiring RDF storage. |
| E4 | [W3C, Model for Tabular Data and Metadata on the Web, table, column and row models](https://www.w3.org/TR/2015/REC-tabular-data-model-20151217/) | Logical ordering and positions in the original file can differ. Section 5 keeps physical source locators distinct from filtered table positions. |
| E5 | [unpivotr, assigning a level of headers with behead](https://nacnudus.github.io/unpivotr/reference/behead.html) | A directional relationship between cells and headers can turn multi-level headers into explicit data fields. Section 5 constrains the relationship to reviewed blocks. |
| E6 | [DataBaker, spreadsheet extraction recipes](https://databaker.sensiblecode.io/) | A recipe can describe a complex spreadsheet structure and produce flat data. Sections 4–5 retain that explicit structural knowledge inside the parser. |
| E7 | [W3C, PROV-DM, entities, activities and derivations](https://www.w3.org/TR/prov-dm/) | An output, the process that produced it and its input relationships can be represented separately. Sections 6–7 use this distinction to keep native evidence separate from derived additions and execution events. |
