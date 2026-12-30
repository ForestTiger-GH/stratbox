# Methodology notes for Universe and wiki

**RESE-023 · Strategy Box · Economic interpretation, typed declarations, contextual help, complete workbook notes**

**Recommendation for review.** Write one or two plain sentences beside the declaration that owns the economic rule. Give the author one optional field, `methodology`. The declaration already identifies the subject. A common reader can show the most relevant sentence for a selected Universe value, reveal all related explanations on request and generate one complete **Methodology** sheet per wiki workbook. The note needs no separate name, identifier, version, date, author, tags or life cycle. Moving a function or translating a caption should leave the connection intact.

**Verified in a local study.** A trial using the four economic workbook layouts produced 26 applicable explanations across the books and 213 links to their uses. Filtering on populated rows alone lost 12 explanations. Copying the entire trial vocabulary into every book introduced 30 irrelevant entries. A compact additional sheet preserved the XML of all 280 original worksheets, including their existing navigation. A separate experiment showed that putting explanatory wording into calculation settings changed the recorded methodological identity even when the answer stayed 15. The proposed authoring field, common reader, Universe interaction and revised publication contract remain design proposals. The workbook trials used temporary research code and deliberately sparse inputs.

## Contents

1. **What the reader should learn.** Follow a quarterly figure from a short explanation to every applicable rule.
2. **Where the existing meaning lives.** Identify useful declarations, analytical identities, source annotations and workbook constraints.
3. **One way to write a note.** Decide what the author supplies, where it belongs and how to keep it small.
4. **Which notes apply.** Define the complete set for a value, a selection and a delivered product.
5. **How Universe can explain a value.** Resolve facts, contributions, conflicts, derived values and missing observations.
6. **How wiki can publish every explanation.** Assemble a readable index, show its scope and preserve the original tables.
7. **What the workbook experiments established.** Compare collection policies, read back four books and challenge the verifier.
8. **How to prevent drift.** Keep wording independent of numerical identity, avoid duplicate ownership and handle corrections.
9. **Examples across the economic domains.** Test short sentences against the exact places where they would be true.
10. **A small reference implementation.** Reproduce the collection rule, failure cases and scaling checks.
11. **How to introduce the feature.** Define a narrow first implementation and measurable acceptance criteria.
12. **External evidence.** Link the relevant statistical, interaction and spreadsheet guidance to specific decisions.

## 1. What the reader should learn

### 1.1 One number can support several interpretations

An analyst opens the quarterly retail turnover row. The three monthly values in a controlled example are 4,912.1, 4,844.4 and 5,591.4. They sum to 15,347.9. The publisher-supplied quarter in the example is **15,347.8**. An analyst who cannot see the method may spend time looking for a broken formula or may replace a legitimate published figure with a local sum.

A useful note on the native quarterly route is short.

> This quarter uses the amount reported for the whole quarter. Adding the displayed monthly values can give a different result.

A different route can produce a quarterly amount from three monthly lending flows.

> The quarter is the sum of its three monthly amounts. A missing month leaves the quarterly total unavailable.

Both results can have the same frequency, currency and display scale. The deciding fact is **how this particular result was obtained**. A note attached solely to the word “quarterly” would misdescribe at least one route. The difference of 0.1 in the example does not by itself establish the cause. The note describes the procedure the system can establish.

### 1.2 What happens at three levels

| Code | Where the reader is | First answer | Where the rest belongs |
|---|---|---|---|
| U01 | Pointing to the published quarterly cell | The two sentences about the reported quarter | A visible Methodology action opens the definition, period basis and applicable display rules. |
| U02 | Inspecting the indicator across time | The definition and any rules shared by the selection | Group differences by the actual treatment. Let the reader select a case. |
| U03 | Reading a standalone wiki workbook | A single Methodology tab with a compact list of the applicable explanations | Links show which rows, sheets or parts of the book each explanation covers. |

An analyst who receives the workbook by itself should be able to answer the same methodological question as a user of the application. This implies that the workbook must contain the actual sentences. A link to a code location, website, private service or current catalogue would leave the reader dependent on something outside the delivered book.

### 1.3 One explanation, several distinct kinds of information

| Code | Reader's question | Example | Responsible mechanism |
|---|---|---|---|
| Q01 | What does the series measure? | “The amount covers lending during the period.” | A short note on the measure |
| Q02 | How was this value obtained? | “The share divides the two quarterly amounts.” | A note on the applied method |
| Q03 | Why does this row have gaps? | “The publisher supplies this measure only for quarters and years.” | A scope note if the rule actually establishes that coverage |
| Q04 | Which month is missing here? | “August is missing.” | The observed coverage result |
| Q05 | Which source supplied this figure? | A source, table, row and retained observation | Existing evidence and navigation |
| Q06 | Can I compare these two values? | A change of measurement perimeter blocks the comparison. | Existing comparability checks and their findings |
| Q07 | Where else is the figure used? | Numerator of an arrears share | Existing relationships and calculation inputs |
| Q08 | What changed since the earlier release? | A corrected source amount changed a previous quarter. | Release and revision analysis |

The feature proposed here supplies Q01–Q03. It can sit alongside Q04–Q08 without duplicating them. This is the most important simplification. Methodological text describes a rule that helps a person read a result. The application already has better ways to supply a changing number, an event, a warning or a source location.

### 1.4 The distinction that keeps the system small

Statistical practice distinguishes the structure used to identify data from explanatory metadata used to interpret it [E01]. Attaching explanatory information to the object it describes is also a familiar pattern in SDMX [E02]. The useful idea for Strategy Box is **attachment to a known subject**. A complete international metadata exchange model would introduce many fields that a two-sentence explanation never needs.

There are only two authoring decisions.

1. Which existing definition owns the statement?
2. What should the reader understand about it?

Selection, inheritance, deduplication, navigation, presentation and integrity checks belong to shared software. These costs should be paid once across the product.

## 2. Where the existing meaning lives

### 2.1 What can already be reused

The implementation observations below refer to the statistical package examined on 30 December 2026. They distinguish actual mechanisms from the proposed reader-facing layer.

| Code | Existing point of attachment or evidence | What it already supplies | What the short note should add |
|---|---|---|---|
| I01 | `actions/model/domains.py`, including `SeriesSpec`, `CalculationSpec`, `ProductSpec` and `DataLifecycleSpec` | Owned declarations, measurement, scope, limitations, rules and applicability | An optional explanation selected for a human reader, in the vocabulary of the economic task |
| I02 | `shared/data/harmonisation/specs.py` and domain-owned indicator definitions | Concepts, members, quantity kinds, aggregation rules, titles and permitted uses | A sentence about inclusion, exclusion or a subtle distinction between neighbouring measures |
| I03 | `shared/data/indicator.py` and the economic workbook catalogues | Metric keys, target bindings, time treatment, native and output scales, captions and source destinations | An explanation of a treatment where the title and unit are insufficient |
| I04 | `shared/data/datasets/calculations.py` and the qualification mechanisms | The actual operation, operands, settings identity and the computed meaning of a result | The interpretation of the applied operation, such as a net movement versus an amount issued |
| I05 | `core/storage/universe/model.py`, `queries.py` and the Universe SDK | Approved measure and subject mappings, fact and contribution projections, evidence and derived parents | A lookup from the selected economic object and its actual contributing rules to readable statements |
| I06 | `actions/products/economic_marts` and `actions/products/regional_mart/periods` | Ordered national rows and regional sheet plans, coverage, selected sources, temporal rules and evidence | A product-specific list of explanations and the places to which they apply |
| I07 | `actions/products/excel_layout.py` and `excel_checks.py` | Shared worksheet layout, literal values, return navigation, internal destinations and independent readback | A recognised additional sheet with its own declared contents and verification |

The most promising implementation points are where Strategy Box already decides **which series, which method and which output**. A general text search across Python would find scientific qualifications, diagnostic strings, comments and test material at the same time. It could not establish which of them the reader of a particular cell should see.

### 2.2 The existing catalogue contains useful material and substantial repetition

Loading the domain catalogue and examining the declared life-cycle fields gave the following counts. “Distinct” uses exact equality of the existing strings within each row. The counts describe the declarations loaded within individual domains. The number of useful explanations is a separate question.

| Code | Declaration family | Objects | Limitation occurrences | Distinct limitation texts | Distinct scientific scope texts |
|---|---|---:|---:|---:|---:|
| CT1 | Series | 98 | 397 | 49 | 30 |
| CT2 | Calculations | 21 | 44 | 29 | 19 |
| CT3 | Products in the loaded domain declarations | 12 | 23 | 5 | 7 |
| CT4 | Total occurrences | 131 | 464 | Per family above | Per family above |

All 131 objects in this count had limitations. The loaded domain catalogue contained nine domains. The 21 calculation declarations included 15 with scientific applicability, four with native proof and two marked unsupported. A declaration's presence alone cannot show that the calculation supplied a particular result.

Several limitations describe exactly the question a user might ask. A stock change does not directly measure purchases or cash flow. An index has an explicit comparison base. A missing cumulative observation can prevent isolation of the next month's amount. Other limitations concern available proofs, implementation coverage or data acquisition. They are valuable for engineering and inappropriate as universal tooltips.

**2.2.1** Use existing scopes and limitations as material for writing and checking concise notes. Automatic publication of every limitation would repeat text, expose irrelevant implementation concerns and sometimes describe a method outside the selected route. Counting all 464 occurrences as 464 required notes would create an artificial backlog.

### 2.3 Source footnotes, methodological explanations and identifiers

There are already three different things that might be mistaken for the requested note.

| Code | Item | Why it must retain its own job |
|---|---|---|
| S01 | A source footnote or marker | It can qualify a particular release, region or cell. Preserve the marker, its source scope and the supporting text when available. A bare marker is insufficient to create a permanent statement. |
| S02 | An interpreted methodological rule | It controls meaning, comparability or calculation. It needs structured evidence and executable checks if it affects numerical use. |
| S03 | A reader-facing explanation | It tells a person what a known rule means for the current result. It can be edited for clarity without changing the rule. |

For example, the statistical-source token handling retains footnotes, and domain table variants can carry qualifications about the distinction between transactions and balances. A source may even have a separate methodology worksheet. This calls for selective interpretation. Importing the complete source worksheet into every derivative workbook would make the material harder to use and could apply it outside its scope.

If a footnote changes the inclusion of a population, the domain must establish the new meaning before comparison. A short note can then explain the distinction. An edited sentence cannot by itself authorise the comparison. Preserve a decisive release-specific qualification through the existing evidence and warning route even when there is no general note.

### 2.4 A measured reason to keep wording outside numerical settings

A local probe took the existing fiscal period-flow profile and two coherent cumulative observations, 10 and 25. Three evaluations used the same arithmetic. The first used the original settings. The second added a string under a test key named `methodology`. The third changed only that string. The probe called the lower-level calculation function with controlled settings. It did not extend the public command schema.

| Code | Compared field | Original versus added wording | First wording versus edited wording |
|---|---|---|---|
| ID1 | Second period flow | 15 in both | 15 in both |
| ID2 | Settings identity | Changed | Changed |
| ID3 | Derived definition identity | Changed | Changed |
| ID4 | Derived methodology identity | Changed | Changed |
| ID5 | Result dataset identity | Changed | Changed |

The calculation code fingerprints the settings and incorporates that identity in derived definitions. A further control changing only the scientific scope of an existing life-cycle object changed that object's fingerprint. The canonical dataclass traversal inspects fields. A field excluded from ordinary Python equality can still participate in a separate serializer.

**Design consequence.** Keep the note close to the definition in the authoring code and separate it before building the numerical contract. Use an existing declaration's identity to find text. A text correction can then change a rendered workbook while preserving the identities of the observations and calculation. Section 8 specifies the positive and negative tests for this separation.

### 2.5 Why the two workbook routes need the same reader

A regional edition has one sheet per selected indicator and a separate book for each frequency. The national edition has one shared row layout on three frequency tabs and admits selected country measures beside native national indicators. The country projection can consume the regional evidence without producing the regional files first. Consequently, the national book cannot depend on opening a neighbouring workbook to discover its methodology.

A second example is the office-density product. Its wiki representation is a CSV table. The calculation can use qualified records or a Universe derivation. A direct records route cannot depend on a Universe database being present, and a CSV cannot hold a second sheet. Section 6 gives a delivery rule for this case.

In the desktop code examined, an existing table tooltip can show a file path. That is evidence of a familiar interaction mechanism. An economic methodology lookup for a Universe value remains a separate proposed capability. The rule for selecting explanatory content belongs in the shared statistical layer so that a desktop, a local application and a notebook can request the same explanation.

## 3. One way to write a note

### 3.1 The entire author experience

The preferred authoring surface is one optional keyword on a declaration. The following is proposed Python syntax. The names stand for existing economic objects or named treatments. The examples would each live beside their own definition.

```python
declare(
    PERIOD_FLOWS,
    methodology="Subtract the preceding cumulative amount within the same year. "
                "The first month starts a new total.",
)

declare(
    OVERDUE_SHARE,
    methodology="The denominator includes the overdue balance.",
)

declare(
    QUARTERLY_SUM,
    methodology="The quarter requires all three monthly amounts.",
)
```

Where the existing builder already declares the owner, it can accept the keyword directly. `declare` above illustrates the boundary between the owner and its presentation information. It should replace an existing declaration site or be implemented inside that builder. It must not require a second registration call, a second copy of the economic key or a second authoring location.

Omit the keyword when the title, unit, period label and ordinary meaning are sufficient. An empty field carries no useful distinction from an absent field. Reject an explicitly supplied blank string to catch unfinished declarations.

The desired code review is small. A reviewer can see the method and the sentence together, verify that the wording follows the rule, and identify the outputs for which it can be true.

### 3.2 What is typed

| Code | Part | Supplied by | Rule |
|---|---|---|---|
| A01 | Economic owner | The existing declaration | Use its typed, fully qualified reference. Resolve a local name through its domain or existing namespace. |
| A02 | `methodology` | The author | Optional plain string, one or two short sentences, one coherent point. |
| A03 | Binding | The declaration builder | Pair the owner reference and text in a read-only presentation entry. |
| A04 | Applicability | The existing selection, plan, product and result | Determine which owners actually describe this placement or result. |
| A05 | Reader label and location | The selected measure and the client layout | Generate names, scope and links at presentation time. |

A minimal compiled value can be expressed as `MethodNote(owner, text)`. The author supplies **only the text**. The first field is the existing subject of the declaration. There is no authored note key and no reason for a second identity system. Section 10 uses a small stand-in for the typed references to demonstrate the collector independently of the production catalogue.

A text value cannot be evaluated as an expression, select additional series, declare a dependency, override a unit, insert a formula or change a calculation. This permits one shared reader and makes the behaviour understandable by inspecting the economic definition.

### 3.3 Where a sentence belongs

Choose the broadest existing owner for which the statement is both true and useful at every intended use. Narrow it to a specific treatment when a sibling would need a different sentence.

| Code | Owner | Appropriate explanation | Boundary that keeps it accurate |
|---|---|---|---|
| A11 | Domain or source family | A common territorial or reporting convention | Apply only to explicitly covered members. The publisher's name alone is insufficient. |
| A12 | Sector, group or selected population | Which institutions or borrowers a named group includes | Use an existing semantic group with defined membership. A visual heading such as “Finance” is only a layout device. |
| A13 | Indicator or series | Whether an amount is issued, overdue, outstanding or cumulative | Preserve the complete key and relevant member. A translated title can be ambiguous. |
| A14 | Member or component | Which part of a total the component covers | Use the actual member selection. A component-specific explanation cannot silently become the total's definition. |
| A15 | Calculation or derivation | Denominator, comparator, reset rule, direction or contribution convention | Attach the text to the calculation that establishes the interpretation. |
| A16 | Shared treatment | A full-window sum, closing observation, scale conversion or comparison rule | Apply only when that treatment is part of the actual definition or selected route. |
| A17 | Named mapping or harmonisation rule | How a reporting date maps to the displayed period | Use the selected mapping. A source may have more than one date convention. |
| A18 | Product or presentation policy | Why a small amount can be displayed as zero | Keep the explanation with the affected product or scale treatment. A full-precision Universe value does not inherit Excel rounding. |

**3.3.1** A “place in the code” means the point where a durable economic decision is made. If a Python function has three branches for reported, summed and estimated values, the function name is too coarse. Bind the sentences to the three selected treatments. Where there is already a rule object, use it. If the branch has no name, expose a small local treatment reference only when a consumer needs to distinguish it. Do not assign a persistent identifier to each line, helper or exception.

**3.3.2** A sector note can be correct even if its members appear across many folders. Conversely, an entire directory can contain unrelated methodologies. Derive membership from the same semantic selection used to construct the result. If no such membership exists, attach the note to the narrower confirmed family and leave sector-wide inference out.

**3.3.3** Start with one optional sentence pair per owner. When three unrelated statements appear necessary, check whether one belongs to the population, one to a formula and one to a display rule. A legitimate shared rule should be expressed once and reached from each use. Resist splitting a single coherent explanation just to create more objects.

### 3.4 How the declarations remain discoverable

1. **Place the text next to the owning declaration.** A domain rule lives with its domain. A reusable calculation lives with the shared calculation. A worksheet convention lives with its product policy.
2. **Use the ordinary declaration route.** The same explicit catalogue construction that selects a declaration emits its optional presentation entry. Building the analytical catalogue must also make its notes discoverable. Avoid import-time side effects and runtime directory scans.
3. **Build one read-only lookup in memory.** Its input is the set of loaded, eligible declarations. It maps an existing typed reference to a sentence pair. It is generated and disposable. The repository has no parallel hand-maintained list of all notes.
4. **Read through one common function.** Universe, workbook assembly and notebook inspection supply their resolved selections to the same reader. The reader can expose all applicable notes and their subjects. A client chooses the layout.
5. **Validate the complete catalogue in development.** Detect duplicate claims on a single owner, unbound references, invalid text and missed registration. A runtime using a subset loads only the relevant declarations.

A maintainer can ask for a generated listing by domain or method to review accumulated text. This listing is an inspection view. Saving it as another source of truth would require synchronising exactly the information the declarations already own.

### 3.5 The writing standard

| Code | Prefer | Avoid | Reason |
|---|---|---|---|
| W01 | “The denominator includes overdue balances.” | “Calculated under the applicable methodology.” | Name the distinction the reader is likely to miss. |
| W02 | “The first month starts a new cumulative total.” | “This year's total is reset in January” on a generic fiscal rule | Tie wording to the actual calendar scope. |
| W03 | “Both rates are compared in percentage points.” | “The figures differ by 0.3 points this month.” | Changing values come from the result. |
| W04 | “The original reporting date remains available in the source details.” | A file path, cell address or an instruction to open a developer document | The note must travel with the analysis. |
| W05 | “A missing month leaves the quarterly sum unavailable.” | A raw diagnostic code or an implementation exception | Explain what the rule means. Leave diagnostics available through their own channel. |
| W06 | “The total includes businesses in bankruptcy proceedings.” | “Includes these items” | The sentence must survive filtering, copying and a changed layout. Prefer naming the subgroup explicitly where possible. |

Use ordinary language and complete sentences. Keep the two sentences together when the second gives an indispensable exception. A rough length warning can help spot paragraphs. Counting full stops mechanically is unreliable for decimals, abbreviations and initials. Check the actual rendering, and return long wording to the author for revision instead of truncating the qualification.

The primary text should follow the language of the economic product. A Russian interface can show Russian notes. If the existing presentation infrastructure already resolves translated labels, the same mechanism can later select translated wording from the same owner. Translation must preserve its scope. The first implementation needs no independent language catalogue, automatic translation, version chain or editorial workflow. The English examples in this study illustrate meaning.

### 3.6 Alternatives considered

| Code | Alternative | Real advantage | Why it is a poor primary home for these notes |
|---|---|---|---|
| ALT1 | Ordinary comments and docstrings | Minimal friction for the developer | Most prose serves maintainers. It may discuss several branches, and a client cannot reliably identify the selected one. |
| ALT2 | One large central dictionary keyed by metric strings | Easy to browse initially | Repeats identity and ownership, grows distant from changes, omits shared methods and creates stale entries after refactoring. |
| ALT3 | A note file alongside each module or sector | Local editing and space for long material | Adds discovery, packaging and naming conventions. It scatters the very short content into independent files. |
| ALT4 | Free text on every observation or fact | Immediate access from a row | Repeats a sentence millions of times, mixes numbers with presentation changes and leaves direct product routes to solve the problem again. |
| ALT5 | Per-client templates, worksheet comments or tooltip dictionaries | Good control over individual layouts | The same meaning is maintained separately in each interface. Standalone exports can lose coverage. |
| ALT6 | A full metadata management service | Suitable for large external editorial and exchange programmes | Adds ownership, persistence and operational work beyond the requested authoring model. |
| ALT7 | One optional field beside a typed declaration, projected through the selected uses | Minimal author input with shared interpretation | Requires a small amount of integration wherever the actual decision is currently discarded. This is the preferred design. |

These choices can coexist at the edges. Developer comments remain useful for engineering. A client can format an additional hint. A generated review list can help a maintainer. Only the owning declaration supplies the reusable methodological wording.

## 4. Which notes apply

### 4.1 Define “all” by what the result actually represents

For a visible place `p`, let `owners(p)` be the ordered set of economic declarations that apply to it. A place can be one cell, a whole indicator row, a worksheet, an output component or a product-wide reading convention. Let `text(o)` be the optional explanation for owner `o`.

**The complete answer is the set of all applicable pairs of place and owner with a declared explanation.** Present the sentences once where possible while preserving every one of those relationships. For a workbook take the union across its meaningful placements. For a Universe cell use the owners of the selected value and the applicable context of its row and view.

This definition has two important consequences. An empty row can have a meaningful definition. A registered procedure can have a perfectly good explanation and still be irrelevant to the book.

### 4.2 Three ways an owner can apply

| Code | Reason for inclusion | Example | If the value is absent |
|---|---|---|---|
| AP1 | The visible design promises this meaning | The row is an outstanding balance or a year-earlier index. | Keep the definition when the row or meaningful placeholder is displayed. |
| AP2 | A rule governs the requested result, including a refusal | A quarterly flow requires every monthly amount. | Keep the coverage rule when it explains the absence. An unattempted alternative remains outside the selection. |
| AP3 | An actual contribution, transformation or presentation choice affected the result | A published national quarter was selected, a valid substitute was used or an output was scaled to billions. | Include an execution claim only when established. A general display rule can still apply to the book as a whole. |

The distinction is supplied by the existing product plan and execution evidence. The note author does not enter AP1, AP2 or AP3. These are reasoning aids for the implementer. When a sentence says “this value was estimated”, require evidence of that route. When it says “the calculation requires a complete quarter”, a planned but incomplete quarter is precisely where it helps.

### 4.3 A deterministic collection procedure

1. **Resolve the displayed object.** Determine the selected measure, member, population, frequency, basis, role, output and permission boundary. For a workbook start from the final admitted plan of that book.
2. **Collect the definitions in scope.** Include the specific indicator, explicitly applicable group or population, and any direct measurement convention. Include only ancestors whose rule genuinely governs the selection.
3. **Add the governing treatment.** Take the actual aggregation, comparison, mapping and calculation roles. Retain the applicable rule for an unavailable result. Preserve the difference between a rule in the plan and an operation that really produced a number.
4. **Follow relevant operands.** Carry numerator, denominator, component and counterpart roles where they change the interpretation. Continue through applied intermediate calculations. Group repeated applications of the same rule.
5. **Include the product convention.** Add only explanations specific to the current view, such as a displayed scale or reporting basis. A worksheet-specific convention has no default authority in other products.
6. **Resolve the text.** Use typed owner references. Keep the full set of applicable attachments before any ranking or shortening.
7. **Group for reading.** Order by the current display and a stable semantic order within a place. A shared statement can be printed once with several scope entries. A preview chooses the most relevant entry after the full set exists.

The existing calculation and publication routes already have dependencies. The reader should consume those relationships as a small projection. It needs no separate database of links, no traversal of Python imports and no persisted copy of the execution graph.

### 4.4 Where traversal stops

| Code | Relationship | Default | Explanation |
|---|---|---|---|
| TR1 | Direct metric and actual member | Follow | They establish the meaning of the selected value. |
| TR2 | Applied comparison, scale, aggregation or mapping | Follow | These rules can change the interpretation. |
| TR3 | Numerator, denominator, weights or concrete contributors | Follow the meaningful roles | Show which side each explanation qualifies. |
| TR4 | Shared ancestor reached through several operands | Follow once per distinct scope | Preserve both roles without printing the same prose repeatedly. |
| TR5 | A neighbouring series, statistical correlate, sibling component or similar title | Stop | Relatedness is a navigation aid. A neighbour has its own methodology. |
| TR6 | An available fallback or inactive branch | Stop | The user should never read that the result used a method which was only available. |
| TR7 | Parsing helper, temporary buffer, execution wrapper or internal check | Stop by default | Include only a named economic decision made there and explicitly associated with the result. |
| TR8 | A source outside the authorised output | Exclude before lookup and counting | Hidden names, methods, destinations and counts must stay outside the result. |

An input can be technically required and economically irrelevant to the explanation. For example, a workbook reader may need an archive decoder. The decoder does not explain the amount. A parser that assigns a date to a different economic month makes a decision the reader may need to know. Bind its date rule.

### 4.5 Repetition, differences and contradictions

**4.5.1 Repeated use.** Three months feeding one quarterly sum can reach the same issuance definition three times. Retain a single definition for the same scope. The three operands remain available as numerical evidence.

**4.5.2 Identical sentences.** Perform duplicate checks by owner first. For display, identical text after Unicode canonical normalisation and removal of outer whitespace can share a line if every scope is still shown. Preserve punctuation, case, signs, numbers and negation. Avoid approximate similarity matching. “Includes escrow” and “excludes escrow” must remain distinct.

**4.5.3 Different roles.** If the same sentence applies to the numerator and denominator, display both roles. If one side has an additional restriction, keep the restriction next to that side. The reader must be able to trace every phrase to the correct part of the calculation.

**4.5.4 Conflicting text.** Two declarations for the same owner are an authoring error, even if a global dictionary would silently retain the last. Different owners can legitimately carry different descriptions when their scopes differ. If they make incompatible claims about one scope, a more specific label cannot silently override the broader rule. Correct the broad binding or split the affected scope. Mechanical checks can detect a duplicate owner and incompatible structured rules. They cannot reliably prove that natural-language sentences agree.

**4.5.5 Unknown scope.** Missing optional text is ordinary. Losing a known owner or a required link during rendering is a delivery defect. When a historical result cannot be connected safely to its method, display only the confirmed general explanation and expose the existing evidence. Do not infer the missing method from the number.

### 4.6 Complete without becoming enormous

The natural unit of collection is a placement with a common treatment. A worksheet with 90 territories and 84 dates can share one definition. A whole row can share one calculation. If only some cells use an alternative source, split the scope at the actual difference. Compute the common set once and store the exceptions at the smallest meaningful range.

A useful invariant is reversible grouping. Expand the printed list and its affected locations back into pairs of place and owner. It must cover the original eligible set without any addition. When the client prints identical wording once, retain the distinct semantic subjects in its generated layout or verification data. No author has to maintain those reverse links.

## 5. How Universe can explain a value

### 5.1 The preview should answer one question well

Consider a quarterly amount, an arrears share and a seasonally adjusted growth rate. A preview should explain the most consequential distinction for the selected item without asking the reader to interpret an internal identifier.

| Code | Selection | Suggested preview | Additional material on deliberate inspection |
|---|---|---|---|
| P01 | Quarterly amount built from monthly flows | “The quarter adds the three monthly amounts. A missing month prevents a complete total.” | Definition, population, actual months and source evidence |
| P02 | Arrears share | “The denominator includes the overdue balance.” | Numerator and denominator definitions, common perimeter and observation basis |
| P03 | Growth of adjusted lending | “Both months use the same seasonal adjustment run. Additional observations can revise earlier estimates.” | Applied profile, retained run, calendar treatment, actual diagnostics and raw comparison |
| P04 | A blank cell outside the publication frequency | “This indicator is supplied for quarters and years.” | Expected observation scope and the available frequencies |
| P05 | A chart point drawn from several sources | “Two sources support this value.” | The count comes from the evidence. Show each applicable source note separately under the common measure. |

P05 illustrates a dynamic evidence line produced by the view. The distinction matters for cached views. A source can disappear without changing the general measure definition.

A good default for a value is the applied calculation or its most important exception, followed by the indicator definition when the user expands. For a row label, show the definition first. For a missing value, prefer the coverage reason and the rule that explains it. For a change of basis or unresolved conflict, display the qualification prominently in the main view. A sentence hidden behind a pointer should never be the sole warning about an unsafe comparison.

### 5.2 The read path

**5.2.1** Resolve the same selection that produced the visible value. Retain the selected measure, coordinates, period, input basis and result context while the table is displayed. The view can prepare shared explanations for a page of rows and attach small differences to the affected values.

**5.2.2** Read the relevant typed references from the existing result and its contributing evidence. The fact projection is sufficient for a common measure definition in many cases. It can be insufficient for a particular source qualification. Retrieve additional evidence in a bounded request when needed. A result with no confirmed source link may still carry a valid general definition.

**5.2.3** Resolve all eligible notes through the common reader. Use a short preview plus an ordinary, reachable Methodology action leading to the full list and its affected roles. Define a useful empty state. A measure with no note still has a title, unit, period and perhaps a source. Avoid generic filler text.

**5.2.4** Keep ordinary preview work local and read-only. Pointing at a value must never launch a new calculation, acquire a publication, fit a seasonal model, parse a workbook or rescan the repository. When an inspection needs a slower evidence lookup, bind the response to the selection that requested it. Discard a late response if the user has moved to another value.

### 5.3 A local Universe experiment

A controlled integration used the real `SpaceStore`, `Universe.register`, `Universe.integrate`, `Universe.slice` and `Universe.evidence` paths. Two source targets supplied the same subject and period. Both mapped to a common enterprise-count measure. The numerical input was deliberately small so that every supporting contribution could be checked.

| Code | Input or query | Observed behaviour | Consequence for explanations |
|---|---|---|---|
| F01 | Two sources both report 7 | One fact row and two contribution rows | Display the common definition once. Preserve eligible qualifications from both contributors. |
| F02 | Inspect the fact projection | It contained measure, dimensions, period, perimeter, unit, value, status and identity fields. Individual source names were absent. | A renderer cannot recover every source note from the fact row alone. |
| F03 | Read the default contribution projection with page size one | The first page held one of two contributions. | A complete list cannot assume that one page contains all evidence. |
| F04 | Add a record reporting 8 for the same coordinates | Two conflicting fact values shared one fact identifier. Three contributions supported the competing values. | Bind an explanation to the selected value and its supporting contributions. Keep the conflict visible. |
| F05 | Request evidence by that shared fact identifier | All three evidence rows were returned, including the competing value. | A lookup keyed solely by fact identifier can attach the other value's method. |
| F06 | Require an additional absent period | A missing row held the expected measure, subject, period and a reason. | Explain the expected measure and gap. A claim about a contributing source requires evidence. |
| F07 | Give the input an unmapped subject | The contribution was marked unmapped. | Show eligible source context only. A common-measure interpretation requires a valid mapping. |

For a value-specific explanation, resolve the selected snapshot, fact and **actual value variant** according to the existing evidence contract. Use typed value equality and the source contribution references. Formatted strings can hide small differences. Filter the authorised contributions before grouping. In the example, the variant 7 has two supporting rows and the variant 8 has one. A fact-level warning belongs to both. The source explanation for the additional observation belongs only to its own variant.

A derived measure can require a different path. In the tested office-density workflow, a derived result retained four parents. Its own fact projection supplied the result and parent links. The derivative contained no native observation rows of its own. Asking only for raw observations in that output would have lost all four parents. Describe the approved ratio first and follow the actual numerator and denominator roles for further detail.

### 5.4 Proposed calls shared by application and notebook

```python
notes = methodology.for_selection(selected_value)
notes.preview()
notes.all()

book_notes = methodology.for_product(resolved_book)
book_notes.entries()
```

These are illustrative calls. The arguments are already resolved selections and products. A consumer should never have to assemble string keys from a domain name, sector, metric title and date. The result can remain a small set of text and described subjects. The preview is one choice from that set. A notebook can simply print the statements or display a table of explanation and scope. No desktop process is required.

A page-level request can reuse the same statement for several hundred observations. Keep the projection near the query result or in a transient application cache. A wording change invalidates that presentation cache. An access-scope change requires a fresh authorised selection before presenting even the number of available explanations.

### 5.5 Several visible treatments, one selection

A line chart can join an early portion calculated from one basis and a later portion supplied directly. A row can contain a published value in one column and a reconstruction in another. Showing the first cell's explanation across the entire row would mislead the reader.

Compute the statements shared by the selected places, then list the differences by actual treatment. The point preview shows its own applicable explanation. The row inspector can say that more than one treatment occurs and show which observations use each. The displayed period labels come from the selection. The author writes no start date, end date or amendment history on the note.

If a former method is unknown, avoid extending the current method backwards by assumption. A confirmed series-level statement can remain available. Where a retained workbook already contains the wording used at delivery, the reader can inspect it directly.

### 5.6 Interaction across devices

| Code | Surface | Recommended behaviour |
|---|---|---|
| UI1 | Desktop table or chart | Show a brief, dismissible preview on pointer hover or keyboard focus. Keep it visible long enough to read. |
| UI2 | Keyboard or assistive technology | Provide a named control or an accessible description for the same explanation. Support dismissal without moving the selection. |
| UI3 | Touch interface | Use a visible information action or tap target opening the same content. |
| UI4 | Pinned inspector | Permit scrolling, copying, role navigation and movement to the underlying figures. Preserve the selected economic context. |
| UI5 | Notebook or text interface | Return the ordered notes and relevant subjects directly, with an ordinary text or table rendering. |

The W3C guidance on content shown on hover or focus discusses dismissal, moving over the content and persistence [E03]. Its tooltip pattern distinguishes a descriptive popup from content requiring focusable controls [E04]. Apply those principles to the desktop interaction. Put actionable links and navigation in the inspector or adjacent controls. A cursor-only feature would exclude several important ways of using the same data.

## 6. How wiki can publish every explanation

### 6.1 One visible sheet, two reading distances

Append **Methodology** as a visible final sheet. Use an ordinary localised caption in the delivered product. Preserve the order, positions, units and period axes of the analytical sheets. The first section lists the statements in a compact block. The second section lists the corresponding places in the book. A reader can scan the first section without stepping through a long sequence of repeated applications.

An illustrative upper section might look like this.

| Code | Explanation | Applies to |
|---|---|---|
| 1 | Amounts displayed in billions can round to zero even when the underlying amount is positive. | Book display |
| 2 | This amount is lending during the period. | Business lending |
| 3 | The interval total requires every monthly flow. | 17 uses |
| 4 | The balance is taken at the close of the period. | 73 uses |

Each count or scope label can lead to the corresponding part of the lower section. The reference number is local to the printed list and can be generated anew on each build. It has no standing as a note identifier.

| Code | Where it applies | What opens |
|---|---|---|
| 3a | Business lending · issued during the quarter | The applicable lending sheet |
| 3b | Household lending · issued during the quarter | The corresponding household sheet |
| 4a | Outstanding business debt · end of quarter | The closing balance sheet |

The illustration abbreviates the lower section. A delivered workbook must enumerate all actual destinations or group them under exact, reversible ranges. Include return links to the upper list and the contents page. Show readable titles and roles in the product. Technical keys are useful for verification and rarely suitable as the primary text.

### 6.2 Generate the appendix from the final plan

| Code | Stage | Required input and decision |
|---|---|---|
| XL1 | Fix the product and selection | Obtain the same admitted input, output roles, calendar and scope used for the numerical product. |
| XL2 | Build the physical layout | Resolve actual sheet names and row positions after grouping, role filtering and selection of native and country indicators. Reserve a unique Methodology tab name. |
| XL3 | Establish effective uses | Read the structural definitions, governing rules, qualified results and relevant source contributions. Preserve legitimate empty positions and exceptions. |
| XL4 | Resolve and group | Assemble every eligible use, group repeated statements for display, freeze the order and calculate all internal destinations. |
| XL5 | Write | Write the original sheets and the additional sheet in the same controlled build. Write sentences as literal text. Generate links from the layout. |
| XL6 | Verify | Read back tabs, text, scope, destinations, visibility, navigation, numerical cells and their formats. Compare expected membership independently of the printed list. |
| XL7 | Publish | Include the verified final bytes in the existing product integrity and delivery mechanism. Keep the output set coherent if a member fails. |

The existing writer uses a streaming mode. Its row order matters because previous rows are flushed as writing proceeds [E05]. It is convenient to know the summary and scope offsets before writing the appendix. Where treatment differences become known only during projection, collect a small set of placement references as the rows are emitted and write the appendix last. Avoid keeping a second copy of the complete numeric matrix.

### 6.3 Regional books need separate lists

The default regional plan produced the following numbers of indicator sheets. The contents sheet is excluded here.

| Code | Frequency | Closing rule | Flow sum rule | Native comparison rule | Full-year cumulative comparison rule | Indicator sheets |
|---|---|---:|---:|---:|---:|---:|
| RG1 | Monthly | 73 | 17 | 2 | 0 | 92 |
| RG2 | Quarterly | 73 | 17 | 0 | 0 | 90 |
| RG3 | Annual | 73 | 17 | 0 | 1 | 91 |

There are 93 distinct indicator keys across the default plans. The two native monthly industrial production comparisons do not appear in the quarterly or annual plans. The full-year comparison appears in the annual plan. The exact monthly, quarterly and annual catalogues are therefore different, even before inspecting the data.

A second distinction matters. The 17 monthly entries classified for additive treatment indicate how those flows can be aggregated. An individual reported month does not imply that Strategy Box summed three months. The experimental sheet assigned the complete-window explanation only to quarterly and annual placements. Use the actual treatment for the current frequency. A stored capability is insufficient evidence of an execution.

The smaller regional profiles gave 80 and 90 indicator sheets respectively for each frequency. A note attached to an optional family has to disappear when the family is excluded. No new note configuration should be needed to accomplish that.

### 6.4 The national book needs row and frequency scope

The national book uses a common row map across monthly, quarterly and annual sheets. A common row position is a presentation choice. It does not assert that every frequency supplies a value.

**6.4.1** Resolve the selected indicator by its stable key and the final row plan. Derive the destinations only after the actual group headings, order and admitted national additions are known. Where a rule applies on all three tabs, one statement can link to all three. Where it applies only on the quarterly row, generate only that link.

**6.4.2** Keep an explanation for a deliberately empty monthly investment row if the scope explains the absence. An empty monthly row can be precisely where a reader needs the note most. A current populated-cell filter would discard it.

**6.4.3** A country figure selected from regional evidence can carry its applicable country scope and calculation note. It should not inherit the entire regional appendix. The national book must also work when no regional file is written. Resolve the common meaning from the selected input and its ledger, independently of physical workbook order.

**6.4.4** Where a national quarter is directly supplied by the publisher, a monthly figure on another tab does not prove that the workbook summed it. The native quarter in section 1 is an acceptance case. A separate local aggregation can display the other explanation if that route was actually chosen.

### 6.5 Integrity constraints on the additional sheet

The checked workbook layouts specify an exact package, sheet order, internal navigation, report destinations, pane geometry and a single-line presentation. The regional assembly also reports the expected number of sheets. A production change must teach the layout plan, totals, verifier and tests about the additional role. Preserve checks on the existing data sheets.

| Code | Failure | Recommended handling |
|---|---|---|
| XL8 | A sentence exceeds the available visible width | Prefer concise wording. If necessary, separate it into visible continuation rows at word boundaries while preserving the original sentence for exact verification. |
| XL9 | A caption contains punctuation or has been renamed | Generate the internal target from the final sheet name using the workbook escaping rules. Verify the destination after writing. |
| XL10 | An explanation looks like a formula, URL or markup | Write it through the literal string path. Generate internal links only in designated navigation cells [E06]. |
| XL11 | Many thousands of locations share one rule | Link to verified groups or ranges and keep the affected members enumerable. Recheck worksheet limits, including hyperlink count [E07]. |
| XL12 | No eligible notes exist | Use the product's explicit empty policy. For a fixed four-book family a visible sheet saying that no additional notes apply keeps navigation predictable. |
| XL13 | A required attachment was lost or a link points to a different role | Refuse that product's publication as complete until repaired. Preserve the previous delivered product. |

The present check rejects wrapped or automatically shrunk cells. Setting a wrap flag on an added sheet will change that contract. A compact, sufficiently wide first column with short plain text is the simplest starting point. Verify real text width with the intended fonts and localised labels. The XML checks performed in this study establish structure and content. They cannot establish that every spreadsheet application displays every glyph without clipping.

### 6.6 Other formats and optional conveniences

An Excel cell note can be useful for a local exception. Threaded comments can support conversation. Their interaction and purpose differ [E08]. Neither supplies an independently readable complete list. Automatically writing the same note into every data cell would multiply content and navigation work for little gain.

For an existing wiki product with a single CSV as its data member, keep the rectangular contract. When the delivery format supports several members, include a small companion table or readable text section in the same product delivery, using the same collector and verification. When the consumer can receive only one file and requires embedded explanations, choose a presentation format with room for a proper appendix. Silently adding untyped footer rows to a numerical CSV would break readers.

A printable report can use a final section and named table or page references. A notebook can return a pair of display tables. The meaning, membership and wording remain common. The physical locations change with the format.

## 7. What the workbook experiments established

### 7.1 Setup and limits

A local experiment built the standard three regional books and one national book from a small pinned set of test records. It used the real catalogue, national row plan, regional matrix, current table writers and readers. A separate experimental renderer wrote a fifth sheet in the national book and one extra sheet in each regional book. No public workbook was replaced.

The fixture combined six national observations, a small register extract for one territory and an opening country observation set with a reported zero. The normal cascade admitted two country indicators beside the 31 native national indicators in this case. It flagged both the regional and national outputs as incomplete because coverage was intentionally sparse. This makes the fixture useful for studying methodology when planned outputs have empty values. It cannot certify the economic coverage of a published edition.

The experiment used a **controlled vocabulary of fourteen statements**, with twelve used at least once. The bindings were specified explicitly in the research harness to establish a test oracle. They were not extracted from unstructured strings and were not claimed to be an existing production catalogue. Scope, grouping and readback are the subjects of the experiment.

### 7.2 The exact inclusion controls

| Code | Test statement or idea | Intended scope in this exercise |
|---|---|---|
| B01 | Rounding can display a small positive amount as zero. | Once for each book, linked to the contents page |
| B02 | Issuance is a period flow. | Total business issuance sheet in each regional book |
| B03 | Outstanding debt is a balance. | Total business debt sheet in each regional book |
| B04 | A complete interval requires all monthly flows. | Each of the 17 additive sheets in the quarterly and annual books |
| B05 | The interval uses the closing observation. | Each of the 73 closing-rule sheets in the quarterly and annual books |
| B06 | The industrial index compares neighbouring months. | Its monthly sheet only |
| B07 | The industrial index compares the same month a year earlier. | Its monthly sheet only |
| B08 | The industrial index compares full calendar years. | The corresponding annual sheet only |
| B09 | Counts use the specified legal-entity register scope. | Three regional legal-entity sheets per book and the two selected country rows on three national tabs |
| B10 | The register's reported date and its display period have different roles. | The total registered small-business count sheet in each regional book |
| B11 | A published quarter can supply the value directly. | The populated native quarterly retail row only |
| B12 | This investment series has no monthly observations in the product. | The deliberately empty monthly investment row |
| B13 | A fiscal cumulative amount starts at the reset. | Unselected negative control |
| B14 | A fitted seasonal adjustment was used. | Unselected negative control |

This fixture deliberately assigns B02, B03 and B10 to individual examples. The count of applications is a property of the fixture. The real deployment should generalise an explanation to a verified family when it is correct for all of that family.

### 7.3 Three approaches to collecting the notes

Compare an indiscriminate copy of all fourteen statements, a filter that retains an explanation when any applicable row has a latest populated period, and the explicit scope established by B01–B14. The populated-only policy always retains the book-wide display note. It can still lose individual locations even when another occurrence keeps the wording in the list.

| Code | Book | Expected statements | Expected uses | Extra statements if all 14 are copied | Missing statements under populated-only policy | Missing uses under populated-only policy |
|---|---|---:|---:|---:|---:|---:|
| SC1 | National | 4 | 9 | 10 | 1 | 1 |
| SC2 | Regional monthly | 7 | 9 | 7 | 4 | 5 |
| SC3 | Regional quarterly | 7 | 97 | 7 | 3 | 81 |
| SC4 | Regional annual | 8 | 98 | 6 | 4 | 82 |
| SC5 | Across the four books | **26** | **213** | **30** | **12** | **169** |

“26” counts statements once within each book. It represents **12 distinct statements across the collection**. “213” counts all applicable links from those statements to their scope, including the four book-level links. A sheet serving several rules can appear more than once. A repeated rule is printed once within its book.

The annual example gives an independent arithmetic check. It requires one display rule, one issuance definition, one balance definition, 17 sum uses, 73 closing uses, one annual index, three legal-entity uses and one register use. That is eight statements and 98 applications. In the quarterly book the annual index disappears. In the monthly book the quarterly and annual treatments disappear and two native monthly comparisons enter.

The national example also demonstrates why a **count of notes alone is insufficient**. A reader needs the register statement linked to both applicable rows on all three tabs. A summary containing the right four sentences but only one link to the register would remain incomplete.

### 7.4 Two layouts using the same scope

The first trial placed each statement immediately before its list of affected locations. In the quarterly book a single rule covered 73 sheets. A reader had to move past a long sequence of locations to discover later statements.

The second trial grouped **all statements at the top**, each with its use count. The count linked to the first application below. Each application linked to its destination and back to the statement. A return control led to the workbook contents. This preserved the same rows of information and made the complete list visible first.

| Code | Book | Original sheets | With appendix | Compact summary rows | Application rows | Final sheet rows including six header rows |
|---|---|---:|---:|---:|---:|---:|
| BK1 | National | 4 | 5 | 4 | 9 | 19 |
| BK2 | Regional monthly | 93 | 94 | 7 | 9 | 22 |
| BK3 | Regional quarterly | 91 | 92 | 7 | 97 | 110 |
| BK4 | Regional annual | 92 | 93 | 8 | 98 | 112 |

The trial used controlled labels including technical keys for unambiguous verification. A delivered workbook should show localised economic names. The research layout relied on the visible final tab for discovery and preserved the original contents sheet. A prominent link from the contents page is an additional usability option. Adding it deliberately changes that page and requires a separately approved layout expectation.

### 7.5 Round-trip results

The new sheet used the shared row writer with a wide text column, explicit links, six header rows, a frozen pane and the normal return control. The original workbook check correctly rejected the extra package members under the old plan. A trial plan including the new tab allowed the same low-level package and sheet checks to verify the additional role.

| Code | Book | Original bytes | Interleaved trial bytes | Compact trial bytes | Compact increase |
|---|---|---:|---:|---:|---:|
| SZ1 | National | 24,227 | 27,172 | 27,368 | 3,141 |
| SZ2 | Regional monthly | 492,770 | 495,922 | 496,164 | 3,394 |
| SZ3 | Regional quarterly | 452,145 | 457,475 | 458,387 | 6,242 |
| SZ4 | Regional annual | 443,254 | 448,676 | 449,614 | 6,360 |
| SZ5 | Total | **1,412,396** | **1,429,245** | **1,431,533** | **19,137** |

The compact design added approximately 1.36% to the combined compressed size in this sparse fixture. File size depends on titles, selected scope, compression and writer behaviour. The meaningful result is that hundreds of placements could be explained without changing the existing data sheets.

Both trials compared every previously present worksheet and drawing part in the original package with its counterpart after rendering, including their relationship files. All original parts in those groups matched byte for byte. The style part matched in each book. The overall workbook packages necessarily changed. Independent reading with openpyxl checked sheet order, exact wording, statement-to-application links, destination cells and, in the compact trial, the reverse links.

The national readback returned 15,347.8 for the reported retail quarter and 15,347.9 as the sum of the three monthly amounts using decimal text. An opening country row contained a numeric zero. The test thereby exercised a real distinction between a directly supplied period and an alternative arithmetic route, as well as a reported zero beside empty rows.

### 7.6 Seven ways a result can look complete while being wrong

Six modifications were made individually to the interleaved national appendix after it had been written. Each was checked against the unchanged expected projection.

| Code | Modification | Observed result |
|---|---|---|
| BAD1 | Replace “rounded zero” with “reported zero” | Rejected for unexpected cell text |
| BAD2 | Change the quarterly destination from row 20 to row 21 | Rejected for an incorrect internal link |
| BAD3 | Remove the ninth row | Rejected for an unexpected row sequence |
| BAD4 | Insert a formula into the note cell | Rejected by the formula check |
| BAD5 | Remove an application hyperlink | Rejected for incomplete navigation |
| BAD6 | Hide a note row | Rejected for unexpected row visibility |
| BAD7 | Omit the investment note from both the generation plan and the expected list | The self-consistent reduced plan passed. The full independent expectation rejected the resulting sheet. |

BAD7 used the compact layout. It exposes the central weakness of checking only the final file. A renderer and verifier built from the same incomplete note list can agree perfectly. A separate check must start from the final indicator plan, selected rules and actual contributions. Reconcile those expected attachments with the generated list before trusting the workbook readback.

A further control replaced the national book bytes in an otherwise unchanged experimental delivery. Even with partial data permitted, the ordinary publication call rejected the altered workbook against its recorded digest. This confirms that the appendix belongs inside the verified product build. Patching the file after acceptance breaks the integrity relationship.

Literal-writing tests also round-tripped seven strings, including formula-like prefixes, a URL-shaped string, XML-sensitive punctuation and non-Latin text. The resulting cells were plain strings without a formula or hyperlink. Navigation destinations were generated separately.

### 7.7 What these tests establish

The trials establish that the current product plans carry useful attachment points, the workbook projection can preserve existing sheets, the compact list is structurally feasible and several corruption cases can be detected. They also show that information about a deliberately empty placement is lost by a populated-only policy.

They do not prove that every domain has been given a complete set of approved notes, that every relevant operation currently exposes its binding, or that end users prefer the proposed layout. No production software was modified. Excel and other desktop clients were not used for visual acceptance. The screen design, localised width and actual reading tasks still need a user trial.

## 8. How to prevent drift

### 8.1 Define the ownership boundary once

The simplest implementation keeps two outputs from the declaration step. One is the existing executable definition. The other is an optional presentation entry tied to that definition. Use the existing domain and shared catalogue assembly to collect both. The numerical machinery receives its normal specification. The presentation reader receives the resulting typed attachments.

The catalogue contains declarations outside the individual domains as well. In the examined configuration the neutral calculation collection included the office-density method. The neutral products included the regional mart and office-density table. They are outside the 131 domain objects counted in section 2. A collector restricted to domain series would miss shared methods and these product-level conventions.

| Code | Responsibility | Belongs here | Keep elsewhere |
|---|---|---|---|
| OW1 | Domain author | Definition, population, publication convention and approved interpretation | Generic window arithmetic and application layout |
| OW2 | Shared method author | Stable explanation of the operation and its necessary conditions | Source-specific exceptions that change the rule |
| OW3 | Product author | Intended display scope, units, rounding and output placement | Independent copies of the underlying definitions |
| OW4 | Shared catalogue and reader | Typed resolution, scope, grouping, ordering and complete enumeration | New economic claims inferred from text |
| OW5 | Application or renderer | Preview length, visible grouping, localised control labels and generated links | Replacement wording or an alternative list of applicable methods |

The existing source, calculation and product authoring helpers in `domains/lifecycle.py` are natural integration points. They currently build semantic declarations used by the numerical system. Keep the optional text outside their identity-bearing inputs. Where a domain constructs sheets or harmonisation concepts directly, use the same presentation binding when the definition enters the catalogue. It should be possible to delete the presentation projection and still obtain identical numerical results from the same inputs.

### 8.2 A positive separation experiment

A temporary wrapper paired the real `minfin.budget.period_flows` calculation specification with an optional typed note. It left the original specification object intact. The same test ran without text, with a short explanation and with an edited explanation.

| Code | Check | Result |
|---|---|---|
| SE1 | Original executable specification | The same object was used in all three cases. |
| SE2 | Period amount | 15 in all cases |
| SE3 | Derived definition, methodology, settings and dataset identities | Equal to the no-note control in all cases |
| SE4 | Declaration identity computed through the existing life-cycle helper | Equal in all cases |
| SE5 | Control editing the scientific scope instead | The life-cycle declaration identity changed. |

The probe demonstrates a practical separation for one existing calculation. It does not imply that changing a scientific rule should preserve identity. The purpose is to keep reader wording out of that decision. An author changing a calculation's actual interpretation must still update its owning semantics and checks.

### 8.3 What changes when wording changes

| Code | Change | Expected effect |
|---|---|---|
| CH1 | Clarify a sentence | Refresh the presentation lookup and future affected outputs. Keep numerical data, calculation identities and existing evidence intact. |
| CH2 | Correct an actual denominator or period treatment | Change the owning numerical definition and its tests. Re-evaluate the affected outputs under the normal analytical rules. Update the sentence alongside it. |
| CH3 | Move a declaration between files | Keep the same typed economic reference. No author should repair a list of file paths. |
| CH4 | Rename a row or translate a caption | Use the same economic binding and regenerate the destination and label. |
| CH5 | Remove a metric or stop using a method | Drop the unreachable application. Keep any shared rule still used elsewhere. Flag stale explicit references. |
| CH6 | Change the allowed input or audience | Recompute authorised scope and destinations before rendering or reusing cached text. |
| CH7 | Reopen a previously delivered workbook | Its embedded sentences travel with it. An old workbook should not be silently rewritten when current wording improves. |

There is no need for a note history table, manual release counter, approval status, validity period, owner e-mail or timestamp. The repository already records ordinary code edits. A delivered workbook already preserves what was written into it. A live application reads the wording available for the resolved owner. These choices do not promise verbatim reconstruction of an earlier tooltip from the current source alone.

Where a later economic definition genuinely differs, use the existing identification of the method that supplied the result. If it cannot be resolved, state the limitation. Adding manual dates to prose would duplicate part of the economic model and still leave a risk of choosing the wrong treatment.

### 8.4 Small checks with high leverage

1. **One entry point.** Only the typed authoring field supplies reusable methodology text. Existing code comments, UI labels and diagnostic messages remain separate.
2. **One subject per declaration.** Reject duplicate owner bindings, including collisions between a local declaration and a shared import. A qualified reference must identify the actual subject.
3. **No implicit lifetime.** Build a lookup from the selected catalogue and discard it with that catalogue. Avoid a global dictionary populated as a side effect of whichever modules happened to be imported.
4. **No competing text copies.** Generate any review list and workbook index from the loaded declarations. Review repeated sentences across owners as possible shared rules, without automatically merging distinct semantics.
5. **No required boilerplate.** An absent optional note is acceptable. Track missing explanations for specific known ambiguities. A percentage of source files with notes would reward filler text.
6. **Independent coverage checks.** Maintain a small set of representative expected relationships in tests. Use the selected catalogue and actual product evidence for delivery checks. A hand-maintained inventory of all prose would reintroduce duplication.
7. **Separate presentation defects from numerical defects.** A malformed attachment can block a build claiming complete methodological coverage. An ordinary calculation can still be valid. A genuine qualification failure continues to govern use of the number.

### 8.5 When a source note changes the science

Suppose a source adds a footnote stating that a previously excluded subgroup now enters the total. The amount, caption and number of columns may remain unchanged. The domain first preserves the source qualification, identifies the affected observations and evaluates whether continuity is justified. The numerical model determines whether to split, bridge or block the comparison. A short statement can explain the resulting treatment.

The direction of authority matters. An explanation can describe that a common perimeter was established. It cannot establish the perimeter by being present. This distinction keeps a tiny text feature compatible with a rigorous system of statistical evidence.

## 9. Examples across the economic domains

### 9.1 An initial set worth writing

These are proposed example sentences for review, written in English for the study. They demonstrate the level of detail intended for the product. Each statement is valid only where the corresponding definition establishes it. Use the examples as test cases. Keep any accepted wording with the owning declarations.

| Code | Attachment point | Candidate user-facing text | Exclude from |
|---|---|---|---|
| EX01 | Business borrower population including individual entrepreneurs | “The borrower group includes legal entities and individual entrepreneurs.” | A series limited to incorporated businesses |
| EX02 | New lending flow | “The value is the amount lent during the period. Repayments are excluded from this amount.” | A change in the outstanding portfolio |
| EX03 | Change in a reported stock | “This is the difference between two balances. It can include revaluation and other changes besides new transactions.” | A source-supplied transactions series |
| EX04 | Published growth excluding currency revaluation | “The published growth rate excludes exchange-rate revaluation. Dividing the two ruble balances can give a different result.” | Ordinary percentage change calculated on nominal amounts |
| EX05 | Outstanding balance including a subgroup | “Overdue debt is included in total outstanding debt. Adding it again would count it twice.” | A portfolio definition that excludes overdue debt |
| EX06 | Deposits excluding escrow | “Escrow balances are excluded from this series.” | The corresponding inclusive series |
| EX07 | Share of quarterly amounts | “The share is calculated from the two quarterly totals. Months with larger totals therefore carry more weight.” | An arithmetic mean of monthly shares |
| EX08 | Quarterly flow from cumulative endpoints | “Subtract the cumulative amount at the end of the previous quarter from the current cumulative amount. The first quarter uses its own cumulative total.” | A reported quarterly value or an unsupported fiscal calendar |
| EX09 | Comparable cumulative growth | “The comparison uses the same elapsed part of each year.” | Successive monthly flow comparisons |
| EX10 | Change of an interest rate | “The difference is expressed in percentage points.” | Relative percentage growth |
| EX11 | Published index with reference base 100 | “An index of 105 means a 5% increase against the stated reference period.” | A ratio stored as 1.05 or a different index convention |
| EX12 | Industrial production, previous-month comparison | “The reference period is the preceding month.” | The year-earlier comparison with an otherwise similar title |
| EX13 | Industrial production, full-year comparison | “The index compares January through December with the same twelve months of the preceding year.” | A January-to-current-month cumulative comparison |
| EX14 | Register-to-month mapping | “The register observation is displayed under its assigned month end. The source date remains available in the details.” | A genuine month-end observation without a date shift |
| EX15 | Non-ceased legal entities, including proceedings | “Entities in bankruptcy proceedings can still be counted among those that have not ceased activity.” | A sum which treats the two populations as disjoint |
| EX16 | Annual point-in-time population | “The year label refers to the population at the beginning of the following year.” | A monthly estimate or annual average population |
| EX17 | Office density | “The selected office count is divided by the population for the same territory and expressed per 100,000 residents.” | A count of offices, an average of local densities or another denominator |
| EX18 | Non-additive density across territories | “For a combined territory, divide the combined office count by the combined population. Adding local rates gives a misleading result.” | A directly reported additive flow |
| EX19 | X-13 with X-11 | “Seasonal effects were estimated with the X-11 procedure in X-13. Recent estimates can change as observations arrive.” | SEATS, a publisher-supplied adjustment of unknown method or an unadjusted series |
| EX20 | X-13 with SEATS | “The adjustment uses model-based SEATS decomposition. The latest values can be revised.” | X-11 or a raw series |
| EX21 | Statistical association of changes | “The coefficient compares monthly changes over the shared observation window. It does not establish cause and effect.” | A comparison of levels, a component link or a predictive claim |
| EX22 | Rounded monetary workbook display | “A small positive amount can display as zero after rounding. Check the underlying amount before treating it as zero.” | The raw full-precision data or an actual missing observation |

Choose the examples that prevent a material reading error first. The most useful pairs are outstanding versus issued amounts, a direct quarter versus a calculated quarter, a raw rate versus an adjusted rate, inclusive versus exclusive coverage, and a missing value versus a displayed zero.

### 9.2 A complete example with shared operands

Suppose a user selects the share of ruble-denominated loans in total lending for a quarter. Both amounts are obtained from monthly flows. The denominator includes the ruble component. A workbook displays the money amounts in billions alongside the share.

| Code | Statement | Applicable place | Treatment in the preview and appendix |
|---|---|---|---|
| SH1 | The share divides the two quarterly amounts. | Ratio result | Lead sentence for the share |
| SH2 | The total includes lending in rubles. | Denominator | Show under “Total lending” in detail. |
| SH3 | The three months must be present. | Both aggregated operands | One statement with two operand roles. |
| SH4 | The borrower definition includes individual entrepreneurs. | Both amounts under the same borrower scope | One population statement applying to both. |
| SH5 | The display in billions can round a small amount to zero. | The two displayed monetary rows | Include in the book. Omit from the full-precision share preview. |
| SH6 | The latest adjusted value can be revised. | No selected adjustment | Exclude from the result and the book unless a different selected output actually uses the treatment. |

If one input is missing, SH3 becomes especially important. A coverage finding identifies the month. A sentence asserting that a complete share was calculated must be replaced by the governing definition or withheld until the result exists. No operator needs to edit the note each month.

### 9.3 Three questions to ask before accepting a sentence

1. **Would the sentence remain true for the nearest sibling?** If the answer differs, attach it to the narrower definition. Test at least the closest misleading sibling.
2. **Would the sentence still make sense printed on its own?** Replace “above”, “here”, “this button” and local file references with a short economic statement or generate the location separately.
3. **Could the sentence become false without an economic rule changing?** If it quotes today's value, a release date or the current number of contributors, generate that detail from the result instead.

A useful note usually changes a decision about reading, comparing, summing or quoting a number. The title “Total new lending” does not need the explanation “This series is total new lending.” Silence is preferable to a repetitive tooltip.

## 10. A small reference implementation

### 10.1 What the example tests

The following Python example is executable independently of the statistical package. It demonstrates the compiled owner-to-text mapping and the collection step on **already resolved uses**. The production integration would compile the author's optional keyword to the same pair. The explicit test entries below represent that compiled output.

`Ref` is a local stand-in for an existing typed reference. The illustrative kinds are deliberately few. The example stores no note identifier or timestamp. It relies on the plan for applicability, order and authorisation. It cannot infer those properties from text.

```python
from dataclasses import dataclass
from enum import Enum
from unicodedata import normalize

class Kind(Enum):
    GROUP = "group"
    METRIC = "metric"
    METHOD = "method"
    PRODUCT = "product"

@dataclass(frozen=True)
class Ref:
    kind: Kind
    key: str

@dataclass(frozen=True)
class MethodNote:
    owner: Ref
    text: str

def compile_notes(known, notes):
    result = {}
    for item in notes:
        if item.owner not in known or item.owner in result:
            raise ValueError("unbound or repeated owner")
        if type(item.text) is not str or not item.text.strip():
            raise ValueError("empty explanation")
        result[item.owner] = normalize("NFC", item.text.strip())
    return result

def collect(placements, lookup):
    # Input already contains only authorised, applicable uses in display order.
    entries = {}
    for place, owners in placements:
        for owner in owners:
            if owner in lookup:
                text = lookup[owner]
                entries.setdefault(text, {}).setdefault((place, owner), None)
    return [(text, tuple(uses)) for text, uses in entries.items()]

sector = Ref(Kind.GROUP, "loans")
amount = Ref(Kind.METRIC, "loans.issued")
total = Ref(Kind.METHOD, "period.sum")
share = Ref(Kind.METHOD, "share.pct")
rounding = Ref(Kind.PRODUCT, "amounts.billions")
other = Ref(Kind.METHOD, "seasonal.adjust")
known = {sector, amount, total, share, rounding, other}
notes = [
    MethodNote(sector, "Amounts include all currencies in the selected perimeter."),
    MethodNote(amount, "This is new lending during the period."),
    MethodNote(total, "The total requires every constituent monthly flow."),
    MethodNote(share, "The share divides the two quarterly amounts."),
    MethodNote(rounding, "Small positive amounts can display as zero."),
    MethodNote(other, "The selected adjustment removes seasonal effects."),
]
lookup = compile_notes(known, notes)
q = [amount, total, sector, rounding]
s = [share, total, amount, sector, total, sector]
book = [("quarter amount", q), ("quarter share", s)]
full = collect(book, lookup)
assert len(full) == 5 and sum(len(u) for _, u in full) == 8
assert len(collect(book[:1], lookup)) == 4
assert collect(book, compile_notes(known, reversed(notes))) == full
assert all("seasonal" not in text for text, _ in full)
assert collect([], lookup) == []
```

The result contains five distinct explanations and eight distinct uses. Two repeated references inside the second placement create no new uses. The unused adjustment contributes no sentence. Reversing the declaration order leaves the rendered order unchanged because the effective placements establish it.

A production reader can retain role names as part of the place where necessary. For example, “share numerator” and “share denominator” can be separate placements under a single result. Where several values share a placement, resolve it once for that scope. The small example deliberately omits dependency discovery, input access and workbook coordinates. Those responsibilities belong to the existing selection and projection layers.

### 10.2 Executable challenges

The following controls continue the example. They exercise duplication, normalisation, data type checks, visibility, repeated operands and an independently enumerated set of uses.

```python
from random import Random

for batch in (
    notes + notes[:1],
    notes + [MethodNote(total, "A competing explanation.")],
    [MethodNote(Ref(Kind.METHOD, "unbound"), "Unknown method.")],
    [MethodNote(share, "   ")],
    [MethodNote(share, 23)],
):
    try:
        compile_notes(known, batch)
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid declaration accepted")

equal = compile_notes(known, [
    MethodNote(amount, "Café."),
    MethodNote(total, "Cafe\u0301."),
])
entry, = collect([("one place", [amount, total, amount])], equal)
assert len(entry[1]) == 2

rng = Random(23)
order = [amount, total, share, sector, rounding, other]
for _ in range(500):
    places = [(p, [rng.choice(order) for _ in range(rng.randrange(10))])
              for p in range(rng.randrange(1, 12))]
    visible = {p for p, _ in places if rng.randrange(2)}
    allowed = {k for k in order if rng.randrange(2)}
    selected = [(p, [k for k in ks if k in allowed])
                for p, ks in places if p in visible]
    shuffled = notes.copy()
    rng.shuffle(shuffled)
    result = collect(selected, compile_notes(known, shuffled))
    expected = {(lookup[k], p, k) for k in lookup for p, ks in places
                if p in visible and k in allowed and k in ks}
    observed = {(text, p, k) for text, uses in result for p, k in uses}
    assert observed == expected
    assert sum(len(items) for _, items in result) == len(expected)
    assert len(result) == len({text for text, _ in result})
    assert result == collect(selected, lookup)
    assert result == collect(selected * 2, lookup)
```

All 500 generated cases agreed with the independently enumerated expected set. The five invalid declarations were rejected. Two canonically equivalent spellings shared one printed statement and retained their two owner links. These controls demonstrate collection properties under supplied visibility and applicability. They do not prove the correctness of a production permission system or the semantic completeness of its input graph.

The same collection step was applied to the four controlled product mappings in section 7. It returned the expected 4, 7, 7 and 8 statements. The respective 9, 9, 91 and 92 distinct placement labels expanded to 9, 9, 97 and 98 uses. This establishes that the compact representation can preserve multiple notes on one indicator.

### 10.3 Size and cost

A local Python 3.12 trial alternated the two placement patterns in section 10.1. Each placement had four distinct uses. Input construction was outside the timed interval. The table reports median elapsed time over seven collection runs on one host. The fixture used the same five active texts throughout.

| Code | Placements | Distinct uses | Printed statements | Median collection time |
|---|---:|---:|---:|---:|
| PERF1 | 100 | 400 | 5 | 0.507 ms |
| PERF2 | 1,000 | 4,000 | 5 | 5.244 ms |
| PERF3 | 10,000 | 40,000 | 5 | 79.339 ms |
| PERF4 | 50,000 | 200,000 | 5 | 689.490 ms |

A separate tracing run at 50,000 placements observed about 23.2 million bytes of peak Python allocations inside the measured collection step. This excludes the already allocated input, spreadsheet generation, source access, user-interface work and other process memory. Host conditions can change these times considerably.

The experiment illustrates the cost of retaining all reverse links even when only a few sentences exist. A book with a common policy for a whole sheet should use one placement for that policy. A preview should read just its selected scope. Compute full coverage once during a product build. Reserve per-cell differences for real exceptions.

### 10.4 Repeating the product and identity checks

| Code | Reproduction step | Control result |
|---|---|---|
| REP1 | Load the domain catalogue. Count `series`, `calculations` and `products` within each domain. Inspect distinct limitation and scientific scope strings by family. Inspect the neutral collections separately. | Section 2.2 and the neutral entries in section 8.1 |
| REP2 | Resolve `sheets_for` for each regional profile and each of the three roles. Group the default sheets by `rule.value` and compare their metric IDs. | 92, 90 and 91 sheets, with a union of 93 keys |
| REP3 | Use the small offline economic-mart fixture with a directly supplied national quarter, three monthly retail amounts, investment and wages for the quarter, one regional register input and two eligible country legal-entity rows. | National row 8 for investment, row 20 for retail and two selected legal-entity rows on the tested layout. Physical rows are observations about this fixture only. |
| REP4 | Build the regular four outputs. Preserve the final macro layout, regional plans, coverage and existing evidence. Bind B01–B14 by metric, role and selected treatment and independently enumerate the expected locations. | 26 statements across the books and 213 uses |
| REP5 | For each book, reuse the selected rows, worksheet writer and current styles. Append the summary and scope section before closing the writer. Use a visible final tab, six header rows, a wide text column, internal links and the existing return control. | Section 7.4. The compact summary begins at row 7. Its application section begins at row `7 + number of statements`. |
| REP6 | Verify the declared package, then read the new sheet against its expected rows and links. Compare the original worksheet, drawing and style parts. Reopen with an independent reader and check each target. Repeat BAD1–BAD7. | Section 7.5 and 7.6. A reduced expectation fails to detect its own omission. |
| REP7 | Run the standard fiscal period-flow operation at the calculation layer on two comparable calendar-year cumulative observations. Add or edit prose in a copy of the settings. Repeat with the original definition and an external in-memory pair supplied by the research wrapper. | Both produce 15. Only the settings mutation changes the derived identities. |
| REP8 | Create two agreeing Universe contributions, introduce one conflicting contribution and compare fact, contribution and evidence views. Add an expected missing period and an unknown subject. | Section 5.3. The conflict requires identifying a value variant. |

The local workbook trials used XlsxWriter 3.3.5 and openpyxl 3.1.5. The product test set covered economic marts, the regional route, Universe integration, Universe transitions and scientific calculation profiles. **All 46 selected existing tests passed** with the corresponding fixtures present. The additional experiments are separate from that count. The tests establish the current behaviour on which the proposal relies. They do not turn the proposed API into a supported feature.

## 11. How to introduce the feature

### 11.1 The smallest useful implementation

Start with the three cases most likely to expose mistakes under a single mechanism.

1. **A published quarter beside monthly amounts.** A user must see whether the quarter is reported or locally summed. This tests selection of the real treatment.
2. **A share with two operands.** A user must see the denominator and common scope without reading repeated explanations. This tests role handling and shared rules.
3. **A row with an intentionally absent frequency.** A user must see why the row is empty, both in the application and in the book. This tests completeness beyond populated data.

Give the owning declarations one optional text field, compile the bindings and support one reader for a selected value and a product. Demonstrate the result in a notebook and a four-book development build. Introduce a compact desktop preview and pinned details using the same read path. The first useful capability needs no separate service, migration of the numerical database, bulk annotation campaign, new publishing directory or note-management application.

### 11.2 What to verify before accepting the design

| Code | Acceptance case | Required result |
|---|---|---|
| AC01 | Add one sentence to an existing owner | The relevant application and product projections can find it through the ordinary declaration route. The author changes one declaration. |
| AC02 | Edit wording only | The numerical definition, settings, calculation result and source evidence are unchanged. The next affected presentation contains the edit. |
| AC03 | Move the declaration or rename an Excel caption | The typed binding still works. Internal links point to the newly resolved locations. |
| AC04 | View an indicator title and then a calculated cell | The title gives the definition. The cell can add its actual calculation and relevant exceptions. |
| AC05 | Use two source variants with the same fact identifier | The selected variant shows its own supporting evidence. The conflict remains visible. |
| AC06 | Use direct records and an equivalent Universe result | Core economic explanations agree where meaning and treatment agree. Legitimate source and product differences remain scoped. |
| AC07 | Reach one method through multiple operands | The wording appears once and every distinct affected role survives grouping. |
| AC08 | Exclude a domain, frequency, treatment or unauthorised source | Its exclusive notes and links disappear from the visible output, including counts. |
| AC09 | Open an intentionally empty monthly row | Its scope explanation remains available. A method never applied does not appear as a completed operation. |
| AC10 | Build the national book by itself or alongside the regional books | The same final national selection and treatment give the same national note membership. |
| AC11 | Read a standalone workbook offline | The full set of applicable sentences, their scopes and internal navigation are present locally. |
| AC12 | Deliver a non-workbook table | Numerical structure remains intact and the delivery has a defined way to carry its complete explanations. |
| AC13 | Lose a known note before generating the sheet | A coverage check independent of the renderer detects the missing attachment. |
| AC14 | Alter a note, hide a row, point a link at the wrong indicator or alter a completed workbook | The corresponding readback or integrity check refuses the inconsistent publication. |
| AC15 | Navigate by mouse, keyboard, touch and notebook | The same explanation is available without requiring a mouse. The user can reach all related notes without triggering a calculation. |
| AC16 | Inspect the repository after several domains adopt the feature | Text is still beside semantic owners, shared rules have one home, and there is no parallel handwritten note inventory. |

### 11.3 Decisions to carry into the target model

| Code | Recommendation | Practical consequence |
|---|---|---|
| DEC1 | **One optional text field per owning declaration** | Adding an explanation should remain a one-line or two-line edit. |
| DEC2 | **One generated lookup and common reader** | A desktop application, notebook and product build resolve meaning consistently. |
| DEC3 | **A complete set of effective uses before presentation** | A short preview can be selective while a workbook remains complete. |
| DEC4 | **A compact visible index in each workbook** | Readers can scan all wording first, then inspect exactly where it applies. |
| DEC5 | **Separate numerical and presentation identities** | A correction to prose does not create a new statistical observation or invalidate the calculation. |
| DEC6 | **No independent note life cycle** | No note versions, dates, manual identifiers, parallel registries or dedicated storage are needed. |

The outstanding choices are primarily about the experience of reading. Test whether the first tooltip should lead with the measure or the operation for each surface. Check the actual width of the longest localised sentences. Decide how prominently the contents page should link to the new sheet. These can be explored without changing the authoring contract.

The most useful test of the design is simple. An economist should be able to point at a number, learn the one distinction needed to read it correctly, and find the same explanation when the workbook is forwarded on its own. A developer should be able to correct that wording in exactly one place.

## 12. External evidence

| Code | Reference | Specific relevance |
|---|---|---|
| E01 | [Eurostat, overview of statistical metadata](https://ec.europa.eu/eurostat/web/metadata) | Structural metadata describe the organisation and identification of statistical data. Reference metadata help interpret concepts, methodology and quality. This supports separating an economic key from its human explanation. |
| E02 | [SDMX, guidelines on the use of annotations](https://sdmx.org/wp-content/uploads/Guidelines-on-the-use-of-SDMX-Annotations.pdf) | Annotations can provide supplementary information about a statistical construct. The proposed local design adopts attachment to a subject and deliberately limits the authoring surface. |
| E03 | [W3C, understanding content on hover or focus](https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html) | The guidance covers dismissal, pointer movement and persistence of additional content. These are useful acceptance criteria for a reading preview. |
| E04 | [W3C, tooltip pattern](https://www.w3.org/WAI/ARIA/apg/patterns/tooltip/) | The guidance distinguishes descriptive tooltips from interactive content requiring focusable elements. It informs the separation between a preview and an inspector. |
| E05 | [XlsxWriter, working with memory and performance](https://xlsxwriter.readthedocs.io/working_with_memory.html) | Constant-memory writing flushes earlier rows and requires sequential output. This supports preparing destinations before writing the appendix. |
| E06 | [XlsxWriter, worksheet methods](https://xlsxwriter.readthedocs.io/worksheet.html) | The generic write method can interpret formulas and URLs. The explicit string and link methods allow separate treatment of human wording and generated navigation. |
| E07 | [Microsoft, Excel specifications and limits](https://support.microsoft.com/en-us/excel/excel-specifications-and-limits) | The documented worksheet limit of 65,530 hyperlinks and the separate cell text limit constrain very large indexes. The trial books were far below these limits. |
| E08 | [Microsoft, threaded comments and notes in Excel](https://support.microsoft.com/en-us/excel/the-difference-between-threaded-comments-and-notes) | Threaded comments support discussion while notes annotate individual cells. A complete workbook-wide reading list is a separate presentation requirement. |
