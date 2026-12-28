# A common statistical model and the limits of harmonisation in Stratbox

**RESE-004 · 28 December 2026 · Research · Statistical meaning, source coordinates, selective alignment and fitness for use**

**An aligned observation should tell a consumer exactly which questions have been settled about it. A calculation needs a further decision about the relationship between its operands.** The distinction explains a striking result in the Russian banking data. Three individually usable national balances, all expressed in rubles on the same date, leave a difference of RUB 37 million under a plausible subtraction. On 34 of 89 dates the residual exceeds the maximum under rounding each final balance to the nearest million. A second example comes from the tax registers. Two observations each pass the regional check and have the same value of 243 on either side of a layout change. Their continuity still requires evidence.

This study examines the public core at `ba5fe9512f6d78f48f1302aa0f62aec7d4f9cb1c`. Of 98 catalogued series, 97 declare alignment and 42 declare standardisation. The shared property mechanism worked consistently for all 510 selections tried on two fixtures. A controlled geography change exposed different reuse behaviour in the two families. Checks covered archived publications and records, direct calls and selected public routes. Of 748 selected local test cases, 709 passed, 24 failed and 15 were skipped. The proposed model preserves native observations, adds separately verifiable properties and asks each operation to prove the relationships it uses. It is a research recommendation. No runtime guarantee is changed by this study.

## Contents

1. **What an alignment result promises** — Separate the request, the returned object and the decision a consumer needs.
2. **From release to observation** — Locate extraction, interpretation and comparison in the physical paths.
3. **A statistical dictionary** — Specify the questions, evidence and consequences of an unresolved answer.
4. **The guarantees by family** — Read the catalogue and compare the actual capabilities of each route.
5. **How selective alignment works** — Trace property dependencies, exact conversion and the limits of reuse.
6. **Tax registers** — Test dated bindings, repeated identities, calendar rules and methodological continuity.
7. **Bank of Russia worksheets** — Follow published cells through interpretation and test a tempting accounting identity.
8. **Other banking data** — Distinguish mappings, technical representations, native surveys and project finance.
9. **Fiscal data** — Disambiguate codes and accumulation, test controls and measure information lost in storage.
10. **Rosstat and Frank RG** — Determine the rights that remain in source coordinates.
11. **Three consumer tests** — Reconstruct a regional workbook, a country selection and office density.
12. **A model that transfers** — Assign responsibilities, handle exceptions and reject unsafe generalisations.
13. **What needs to be recomputed** — Define the smallest defensible scope of change and its verification.
14. **Evidence and reproducibility** — Identify inputs, commands, independent checks, failed tests and limits.
15. **Decisions for consolidation** — Separate well-supported rules from competing choices and missing evidence.
16. **External evidence** — Identify the precise claims supported by standards and publishers.

## 1. What an alignment result promises

### 1.1 Three different questions at the public boundary

A user asks for monthly regional data. The word “monthly” can describe publication frequency, a reference interval, a stock observed on one day, or a column in a report. A successful call can establish one of these while leaving the others open. A useful answer starts with the intended operation.

| ID | Question | Where to check in this implementation | What remains to prove |
|---|---|---|---|
| Q1 | Can the request run on this material? | Series commands, selected service, issue and source qualifications, requested roles, permitted reads | Whether the method actually established the requested properties |
| Q2 | What was returned? | Dataset class, native coordinates, additions, bindings, semantics, assessment, unresolved items and surviving evidence | Whether those assertions cover the intended rows, period and use |
| Q3 | Can these operands be used together? | Consumer's mapping, calendar, definitions, controls, coverage, vintage and formula | Whether the published result preserves the decision and its limits |

For example, `operation.observations.align` can return a Minfin dataset with checked fiscal bindings, a Frank RG dataset with source semantics or a table with eight calculated columns. A caller that tests only for `IntegratedDataset` accepts the first two for identical purposes and may discard the third. A caller that tests only for `complete` can accept a fully addressed publication containing missing values. Both decisions lose information already visible to the source owner.

### 1.2 A proposed answer a user can act on

For each requested scope, report the observed value and source, the properties established, the uses permitted, the outstanding condition and its consequence. Keep a negative finding attached to its scope. Three examples illustrate the proposed wording.

| ID | Observation | Defensible result | Decision still required |
|---|---|---|---|
| U1 | Tula, 13,169 micro legal entities, 10 November 2026 | Report this count under November. The register comparison boundary is 1 December. | A historical run at 30 November needs evidence of availability by that cutoff. |
| U2 | Federal cumulative revenue through November | Display the published January–November amount in a cumulative series. | A November-only flow needs a compatible January–October observation and a permitted differencing rule. |
| U3 | A municipality identified within an operational release | Reopen the cited row and show its published count. | A join to another classification needs a dated correspondence at the same territorial level. |

The distinction is practical. A source view may remain useful after a cross-source join fails. A derived result may require stronger evidence than any of its individually valid inputs. The user should see which operation remains available.

## 2. From release to observation

### 2.1 Preserve five different identities

A release groups materials. A material may carry several worksheets and many series. A worksheet may contain multiple logical tables, supporting notes, totals and several periods. Conversely a logical table may span materials. An observation can depend on one numeric cell, two header bands, a footnote and a publication-level unit. Recording just the cell address proves too little.

| ID | Identity to retain | Decisive coordinates | What a change means |
|---|---|---|---|
| I1 | Publication occurrence | Publisher, series, issue, release or revision, channel, material role, content digest and knowledge time when evidenced | Two dated releases can carry identical bytes. A correction can retain the issue date. |
| I2 | Physical occurrence | I1, archive member or sheet, block, row, column, source token, evidence for headers, scale, formula or mask | A row move changes the evidence locator even if its subject is unchanged. |
| I3 | Native observation | Scoped source schema, role, period, native subject and qualifiers, native dimensions and any necessary occurrence discriminator | Reordering can preserve the coordinate. A split perimeter or changed role may require a new coordinate. |
| I4 | Interpreted fact | Indicator definition, members, subject and perimeter, reference time, kind and basis, unit, value status, origin and applicable edition | Several source occurrences can claim the same fact. Agreement calls for evidence selection and disagreement calls for explicit resolution. |
| I5 | Use of facts | Selected occurrences, requested purpose, comparison scope, reference identities, formula and policy, output coordinates | Two reports can display identical numbers from different evidence. Their permission to reuse can differ. |

These are distinctions for reasoning. They need no five new storage layers. Keep the payload once, attach narrow keys to it, and make the path back to the supporting material traversable. Across releases, an I3 match is a candidate for comparison. An I4 match by itself says nothing about which revision was known on a historical day.

### 2.2 Draw the boundary by what the operation decides

| ID | Operation | Authoritative question | Example of the last safe action |
|---|---|---|---|
| S1 | Acquire and qualify | Which bytes represent which issue, role and channel? | Bind a material to the admitted issue and preserve its evidence. |
| S2 | Decode and extract | What is present and where? | Read exact numeric text, recursive headers, merged areas, an explicit dash, a blank, date mask and note references. Preserve the raw states. |
| S3 | Interpret in the source language | What does this publisher say the item measures? | Recognise an issuance interval, a cumulative budget line or a published territory including a subordinate territory. Record unresolved interpretations. |
| S4 | Harmonise selected properties | Which reviewed definition, date convention, unit or correspondence applies to this native item? | Map RUB millions exactly to billions for a particular indicator. Keep the source scale and amount. |
| S5 | Check a relationship and calculate | May these occurrences enter this formula, under this policy and coverage? | Form a ratio from eligible operands, identify every parent and record the reason for an omitted result. |
| S6 | Present | How should the selected evidence be displayed here? | Label 1 December as the November closing column, round the display and retain the evidence date. |

S2 and S3 can share a pass over a large workbook. Their evidence has different lifetimes. A new interpretation of an existing token should be applicable to retained native data whenever those data still contain its decisive context. If a reader discarded the distinguishing footnote or collapsed two kinds of absence, the early stage has to run again. A display rule peculiar to one workbook belongs at S6. A reusable change of measurement belongs at S4 or, for a newly calculated quantity, S5.

### 2.3 Actual chains and their first irreversible decisions

| ID | Release to native row | Point where meaning enters | What alignment can still decide |
|---|---|---|---|
| P1 | FNS dated register → physical columns or a dated wide record → row level, code, label and alias → indicator cell | Edition-specific column roles, permitted members and register type determine the field's meaning. A rejected duplicate never reaches the resolver. | Boundary date, subject and perimeter, indicator definition, use and exact count |
| P2 | CBR rolling workbook → selected physical tab → heading bands, unit and date column → source row, role and token | The layout distinguishes debt, issuance, rates, national totals, regions and annotated components. | Which binding is applicable, how to express the value, which geography and use are supported |
| P3 | CBR return → issuing archive and member → decoded table and fields → institution, code and reporting period | The form and field definition give a numeric column its meaning. A decoded member establishes only that member's structure. | Reviewed subject or metric mapping where supplied, subject to period validity |
| P4 | Minfin issue → annex and frequency → printed code, caption and period header → line × period | The owner binds a code within its budget, dates the line and interprets its cumulative basis. | Check the binding against the whole row contract, expose definitions, run scoped identities |
| P5 | Rosstat channel and issue → sheet and table role → hierarchy, local code or source label → total, urban or rural | The role distinguishes stock from mean. The channel and historical geography determine the universe covered. | Regional correspondence where established or explicitly native addressing |
| P6 | Frank RG supplied workbook → recognised scheme or supplied rules → block, headers and dimensions → time × member × metric | The selected matrix declares its subject, scale, time basis, treatment of dashes and local members. | Validate that interpretation and state its native scope |

A parsed CSV can itself be the immediate source of a later run. A digest and row number for that CSV locate a published record in that run. Reaching the original website, archive member or worksheet requires the preceding extraction evidence. The two levels of traceability are reported separately below.

## 3. A statistical dictionary

### 3.1 Questions shared by all families

The following is a proposed common vocabulary. It separates properties often packed into one field in the current data. A property can be inherited from a certified block, table or release when all observations share it and the inheritance is explicit. The distinction between dimensions, measures, attributes and methodological metadata has an independent statistical precedent (E1, E2). The evidence and use rules below are specific to Stratbox.

| ID | Property | Minimum answer and evidence | Failure prevented |
|---|---|---|---|
| D01 | Source and issue | Series, channel, occurrence, material role, revision and verification basis | Selecting two editions as two observations |
| D02 | Native coordinate | Key in its native scope, physical locator, original token and decisive context | Treating a row number as a permanent entity |
| D03 | Source calendar | Publication's actual date or labelled period, precision and applicable calendar rule | Silently moving an exceptional issue to the usual day |
| D04 | Reference time | Instant or inclusive interval, start, end, frequency, basis and any accumulation origin | Summing a sequence of nested year-to-date flows |
| D05 | Comparison and presentation | Comparison point or interval, transform and rule identity, separate display period | Granting same-day status to everything in a November column |
| D06 | Knowledge time | Evidence of publication or availability, observation by the system, revision and cutoff policy | Using a later revision in a historical simulation |
| D07 | Quantity kind | Stock, interval flow, cumulative flow, mean, rate, index, share or source-defined unknown, with aggregation law | Taking a sum of rates or a difference of two unrelated balances |
| D08 | Unit and counted object | Currency, persons, offices, contracts, percentage points or another explicit quantity, including price or currency basis | Treating a count of customers as a count of loans |
| D09 | Scale and precision | Published multiplier, numeric token and encoding, target multiplier, exact conversion, rounding and display precision | Converting an Excel fraction twice or comparing prematurely rounded values |
| D10 | Subject and geography | Source namespace, role and level, code, name, effective date, canonical match where justified and reference edition | Equating a district, region and city sharing a label |
| D11 | Population and perimeter | Included and excluded populations, institutional and territorial scope, consolidation, channel and overlaps | Adding a region including an autonomous district to that district again |
| D12 | Indicator and members | Stable concept and definition, reviewed combination of dimensions, member origin and structural availability | Inventing an unreported currency or sector combination |
| D13 | Method and continuity | Source edition, effective span, footnotes, definition changes, bridges and known breaks | Reading an unchanged number across a break as zero change |
| D14 | Value state | Source state and interpreted state, exact value when present, suppression, absence or inapplicability reason | Turning a dash, blank, unavailable member or omitted input into zero |
| D15 | Construction | Published, deterministically derived, estimated, reconstructed or scenario value, parents and intervention | Replacing a reported series with an estimate without notice |
| D16 | Coverage and controls | Requested universe, expected, observed, absent, withheld or contested coordinates, tests, affected operands and tolerances | Treating all returned rows as all requested rows |
| D17 | Fitness | Use, relation, operands, required properties, evidence, decision, exceptions and reasons | Extending a source display permission to a regional sum or forecast |

D07 and D08 deserve separate storage. An office count has both a count unit and a stock-like as-of basis. Current inputs sometimes use `count` and `stock` in a single field for compatible measurements. The explicit split lets an adapter show why they agree, while keeping interval counts of events distinct. D11 is equally independent of D10. One regional identifier can support several populations.

### 3.2 A value state differs from a decision about a property

| ID | Decision about a property | Example | Safe consequence |
|---|---|---|---|
| A1 | Established with named evidence | A 1 November snapshot maps to an October closing slot under a reviewed rule. | Use within that rule's scope. |
| A2 | Source assertion only | The publisher names a municipal formation under a local hierarchy. | Permit source retrieval and qualified display. |
| A3 | Inapplicable by construction | A non-geographic funding category has no regional subject. | Omit the geographic requirement for an explicitly non-geographic use. |
| A4 | Unresolved | Two valid perimeters match the same code. | Preserve candidates and withhold the dependent join. |
| A5 | Contradicted | Two admitted rows occupy the same exclusive key with different values. | Preserve alternatives, localise affected uses and require adjudication. |
| A6 | Outside the request | A quantity-only evaluation skipped geography. | Evaluate the property on demand. Treat it as unknown in the meantime. |

A cell can be a confirmed zero at A1, a known blank with an established source state, or an exact positive value attached to an A4 subject. These combinations require different actions. A single status spanning value, identity, validation, coverage and publication loses the distinctions. The vocabulary above is a proposal for interpreting results across owners. The current methods expose different subsets of it.

### 3.3 Define compatibility for an operation

For a requested operation `f` with operands `O` and declared scope `S`, the proposed decision has four gates. Keep their results separately so an unavailable aggregate can coexist with usable components.

1. **Occurrence.** Every input has an admitted occurrence, an unambiguous selection and an admissible edition for the requested cutoff.
2. **Properties.** Each operand has the facts required for its role. Exemptions are explicit. A non-geographic item can satisfy a national source view without a fictitious territorial ID.
3. **Relationships.** The operation's predicates hold across the operands. A sum needs disjoint contributions or an explicit consolidation rule. A ratio needs the specified numerator and denominator populations and times. A trend needs continuity over every boundary crossed.
4. **Coverage.** The expected set, observed operands, controls and policy for omissions warrant the claimed scope. If partial output is allowed, describe it as such.

This explains why compatibility is relational. Two stocks may be comparable through time and impossible to add. Two different units may be precisely the pair a density requires. A link from one historical geography to a second and another link to a third can have incompatible effective dates. Compatibility has neither general transitivity nor a single universal list of required equalities.

## 4. The guarantees by family

### 4.1 Method, carrier and effect

The census groups each series exactly once by the declared command and statistical service. Counts describe declarations. Service shortcuts, alternative inputs and public admission can change what runs. Names in the method column are relative to the owning domain's `methods.alignment` unless qualified. `ST` denotes `StatisticalTable` and `ID` denotes `IntegratedDataset`.

| ID | Series | Method or effective route | Result when admitted | Additional right actually established |
|---|---:|---|---|---|
| FNS | 2 | `sme.align_observations`, `legal_entities.align` and the register evaluator | ST or history-specific result | Requested property columns and receipts, row eligibility for the selected use |
| CWS | 40 | `observations.align` on ST dispatches to `sheets.execute` | ST, assessment and supporting outputs | Worksheet-specific bindings and property results, subject to components, eligibility and controls |
| CSVY | 13 | Same command registration, `common.surveys` for named tables | Native records on the supported service path | Named aligned planning is refused with `cbr.survey.native_only` |
| CMAP | 11 | `observations.align` on source rows, including eight forms, two service-network series and the observation table | ID | Supplied subject and metric mappings, with unresolved source identities retained or rejected |
| CPF | 1 | `project_finance.align` | ID with selectively enriched rows | Subject mapping plus two explicitly bound concepts under date and basis guards |
| MFB | 10 | `budget.align`, also the fiscal records service | ID with bindings | Validated fiscal roles across nine budget series and the fund series |
| MFD | 3 | `documents.align` | ID | Validated rows and retained semantics for fund volume, preferred shares and deposits |
| RSG | 2 | `geography.align` for industrial production and short-term indicators | ID | Explicit native geography, conditional rejection of unresolved native namespaces |
| RSB | 1 | Bulletin has `geography.align` and the compact population service | ID by either path | Generic native scope or role-specific population observations, depending on route |
| RSO | 1 | Operational series uses `common.population.compact`, no generic align command | ID from the compact service | Role-specific population observations within the admitted geography |
| FRG | 14 | `observations.align` after matrix interpretation | ID | Validated, explicitly native semantics for the qualified source |

There are 65 Bank of Russia series. Sixty-four select the same alignment method locator, yet the input class and service split them into markedly different paths. The 42 explicit `command.observations.standardise` entries comprise FNS and CWS. A service capable of producing a useful integrated table can lack this command. Conversely a declaration can point to an operation whose input cannot pass a particular public boundary.

### 4.2 Matrix of actual guarantees

Read each cell as the strongest statement supported **for the specified path**. “Native” means retained as published or interpreted locally. “Checked” means a family rule tests the stated relationship. “Conditional” identifies a dependency on bindings, scope or a consumer. The matrix includes facts established earlier and carried by the result. It gives no extra credit for a method name.

| ID | Calendar and reference period | Kind, unit and scale | Geography and population | Indicator and method edition | State and fitness |
|---|---|---|---|---|---|
| FNS | Dated rule selects a comparison boundary where supported. Original date remains. | Stock counts for eligible fields. Unspecified accumulation remains distinct. | Dated match with level and perimeter. Ambiguity blocks affected eligibility. | Member and field depend on dated schema. Continuity across definitions needs separate evidence. | Reported, observed, unique, permitted, control-safe rows can qualify. Alternatives and disputed roles are restricted. |
| CWS | Layout distinguishes snapshot and flow. Conditional date mapping and effective fields. | Bound concepts and exact scale conversion. Source number format matters. | Geographic roles resolve subjects. Non-geographic roles allow narrower uses. | Role, family, headings and members constrain the candidate. A title alone is insufficient. | Conditional row flag, pending controls and use gates. No general cross-workbook identity. |
| CSVY | Source survey dates and edition-specific blocks | Native role interpretation | Source groupings | Survey-specific templates and vintages | Native checks only on named route |
| CMAP | Native period. A dated binding must cover the whole interval. | Source values carried through | Supplied map or local identity, no general population reconciliation | Explicit metric replacement where configured. No general method bridge. | Mapping assessment can obscure earlier qualifications. Inspect inputs too. |
| CPF | Requires consistent as-of fields for the two bindings | One stock conversion and one count binding | Mapped where supplied. Housing project perimeter matters. | Only applicable reviewed roles gain the concept. | Retained rows can have different degrees of interpretation within the same result. |
| MFB | Period and accumulation checked under the relevant annex | Verified unit, multiplier, basis and budget perimeter | Institutional scope, including consolidation. No territorial decomposition from the command. | Source plus printed role, applicability and frequency | Control results scoped by period. Compact replay can lose reasons for empty cells. |
| MFD | As-of periods required | Nonempty unit, ratio for percent and stock otherwise | Native subject and perimeter | Unique metric, subject, period, unit and perimeter key | Validated fund statements. No general budget identity follows |
| RSG | Native | Native | Native addressing, namespace guard | Source interpretation | Source access, no general canonical join |
| RSB, RSO | Start-date stock and period mean distinguished on compact route | Persons at scale one, with role-specific kind | Region or local path with restrictions. Channel remains material. | Role, basis and channel retained where supplied | Missing components can coexist with structural completeness. No automatic equivalence between channels. |
| FRG | Matrix-specific snapshot or interval | Native kinds, units and scale | Native axes and populations | Qualified matrix interpretation. Continuity across issues remains a separate test. | Native display and qualified within-matrix operations. Dashes survive. |

### 4.3 The public route can change the promise

`actions.commands.observations.align` admits source datasets and statistical tables at the general type boundary. The operation layer handles the dataset and assessment, with applications, unresolved items and gaps on the richer path. `actions.operations.records.harmonisation.observations.prepare` varies the ports with the service and standardisation declaration. The standardisation route expects statistical tables, including supported grouped results. An absent auxiliary port therefore cannot be read as an empty list of problems.

In `actions.preparation.selection._properties` the aligned goal includes `comparable`. A standardised goal requests a nonempty selection without that final property. The space execution path can send grouped work directly to the owning service. Parameter support has to be checked there too. In a controlled direct call, a three-line monthly federal table returned the **same dataset identity and complete assessment** with default options and with `properties=("territory",)` and `use="regional"`. The fiscal method verified its own bindings in both calls. No territorial proof appeared. A consumer requesting a specific guarantee needs an explicit answer about whether it was supplied.

## 5. How selective alignment works

### 5.1 What is already common

`shared.data.harmonisation.specs` separates the indicator's meaning from language-dependent display, limits a member to a reviewed combination, binds a physical role under qualifiers and effective dates, and describes extraction guards and property prerequisites. A member can be published, computable or unavailable. A declaration records a decision. Its existence alone cannot verify the publisher's intent.

`shared.data.datasets.statistical.StatisticalTable` checks a unique key, a raw token and typed values. The reported numeric path uses integers or finite decimals. A missing observation carries no invented numeric value. Derived rows require parent evidence. Additions must fit the native rows and their receipts. Coverage records what was expected and observed, gaps and pending checks. Reading every expected coordinate can include reading an explicitly empty cell. In this particular class, `StatisticalCoverage.complete` requires a known expected set equal to the observed set and no pending controls. Accounting for a missing position closes the description of that position while leaving coverage incomplete. `supports` can still recognise an observed subset for a permitted use with its required controls. Other carriers use their own assessments, including the structural population check in Section 10.

The data contract protects shape and identity. The family owns the interpretation of a percent mask, the distinction between borrowers and credits, and the proper treatment of areas with nested populations. A valid digest authenticates consistency with the recorded input under the local contract. It cannot certify that a chosen economic definition is right.

### 5.2 The identical eight-property graph with different meanings

The graphs in `domains.fns.common.rules` and `domains.cbr.common.indicators` compared equal. The fourth column below counts the columns computed for a first request from a fresh native table. It includes the requested column.

| ID | Property | Direct prerequisites | Closure | FNS and CBR differences |
|---|---|---|---:|---|
| G1 | `aligned_date` | None | 1 | FNS register calendar versus CBR end of interval or first-day stock shifted back a day |
| G2 | `role` | None | 1 | Dated register member versus worksheet measure |
| G3 | `territory` | None | 1 | FNS code, level, perimeter context and name versus CBR label, role, notes and date |
| G4 | `dimensions` | Role | 2 | Register members versus currency, portfolio scope, population, construction and conditional axes |
| G5 | `indicator` | Role, dimensions | 3 | Register dictionary versus workbook, table and component binding |
| G6 | `names` | Indicator, dimensions | 4 | Requested language labels drawn from the corresponding definitions |
| G7 | `quantity` | Indicator | 4 | Validated integer counts versus native amount and effective scale |
| G8 | `comparable` | All seven preceding properties | 8 | Family-specific decision under the requested use |

For example, `quantity` evaluates role, dimensions, indicator and quantity. Adding `names` requires one further column. Neither request separately requires a territory. A row selected for a regional comparison does. The graph describes property production. FNS still checks the row against its issue dictionary, and CBR precomputes candidates and territorial roles before producing selected columns. Four columns out of eight cannot be read as a measured 50% reduction in runtime.

The FNS predicate checks the uniqueness of a key containing the boundary, territory, level, perimeter, indicator and dimensions. It requires a stock, an observed reported coordinate, a value, a permitted use and no affected conflict or excluded alternative. SME control dependencies can involve extra rows outside the visible selection. The CBR worksheet predicate checks eligible uses, the absence of pending controls for the coverage, the geographic layout or source use, and the required non-null properties. For a non-geographic source use it exempts territory and handles the corresponding absence specially. These predicates have different scope. Neither compares an arbitrary pair of releases.

### 5.3 Receipts, exact conversion and scope

`shared.data.harmonisation.evaluate.basis` validates a table and recovers its native basis, rejecting a derived table as input to this process. `closure` orders prerequisites deterministically and rejects unknown rules and cycles. `apply` evaluates the union of requested and previously retained properties. Reuse compares the native identity, coverage and scope, rule identity, declared definition and references, quantity options where relevant, and the identities of prerequisite receipts. New columns receive an output fingerprint. The table validates the link to those outputs.

Three consequences matter.

1. An aligned table is one containing the `comparable` column. All values in that column may be false. The flag's presence proves a decision was attempted.
2. A narrow request on a full result retains earlier properties. It can revisit those properties if context changed. A caller seeking a minimal independent projection must start from a validated native basis or ask for an explicit projection.
3. The current unit of reuse is a property column over the covered native subset. A rule fingerprint depends on the declared rule. Changes in executable behaviour, external references or context must be represented in that declaration or its inputs to affect reuse.

`convert` permits exact same-unit rescaling with positive scales. It reduces the rational result and accepts a finite decimal, subject to the 4,096 factor-removal bound. It rejects incompatible units and non-terminating results. Thus 1,250.5 million RUB becomes exactly 1.2505 billion RUB. A ratio such as one office per three residents needs a separate precision policy. Currency conversion needs a rate, date, method and parents. Percentage formatting belongs to source interpretation. None of those decisions follows from dividing two scale factors.

### 5.4 Exhaustive selection on two small fixtures

For a one-row SME fixture (R3, M04 and supporting Q1 operands) and a two-row CBR debt projection, enumerate all nonempty subsets of the eight property names. Evaluate each from native with `full=False`, compare **all emitted columns** with the corresponding columns of a fresh full evaluation, then request full evaluation on the partial result. The public goal layer was deliberately outside this experiment.

| ID | Intervention | FNS | CBR worksheet |
|---|---|---|---|
| T1 | All selections | 255 of 255 agreed, 255 full identities restored | 255 of 255 agreed, 255 full identities restored |
| T2 | Change bilingual labels to English only | New `names` and `comparable` receipts, verdict unchanged | Same |
| T3 | Change regional use to source, then separately to model candidate | Only `comparable` receipt changed, verdict unchanged on the fixture | Same |
| T4 | Request only the date on an unchanged full result | Same full object returned | Same |
| T5 | Request only the date on native data | One column, equal to the full result's date | Same |

This checks internal consistency under selection and extension. The oracle shares the evaluation code. It gives no independent validation of a calendar or economic meaning. T2 exposes an efficiency choice. If display completeness matters to publication, it belongs in that decision. Requiring a new statistical comparison when a short title changes would be excessive for a purely numeric use.

### 5.5 Change the geography while leaving native evidence fixed

After computing the two full results, replace the resolver in a local test process with one that returns the original match with `row_id=None` and `status="perimeter_required"`. Change the FNS geography digest as a new edition would. Clear the CBR territory function cache before the comparison. Re-evaluate the retained result, then evaluate the same native data afresh under the changed resolver.

| ID | Observed behaviour | FNS | CBR worksheet |
|---|---|---|---|
| G9 | Resolver calls on reuse and from native | 1 and 1 | 0 and 2 |
| G10 | Changed receipts on reuse | Territory and comparability | None |
| G11 | Reused verdict versus fresh verdict | False versus false, same identity | Two true versus two false, different identities |
| G12 | Retained evidence | Geography reference on the territory receipt and a separate calendar fingerprint | Old country and Moscow matches retained. No geography reference on the property receipts. |

The FNS evaluator supplies a registry digest. The CBR `sheets.evaluate.describe` context includes concept identities, display identities or use as appropriate. It omits the geography edition. The cached `_territory` lookup also keys on series, name, notes, date and role without an edition. Clearing that cache removes one alternative explanation. The reused column bypassed the lookup entirely. A change to this lookup alone would leave the receipt problem intact.

This is a demonstrated difference **under a simulated change of resolver**, with an in-memory prior result. It proves neither an actual change in official geography nor stale persisted results in every production route. A production test should install two controlled editions through the supported owner, reopen retained data in a new process and compare them with a clean build for the same edition. Both levels of reuse need the reference identity. Where a reference is deliberately frozen, an old result remains valid for the frozen view.

## 6. Tax registers

### 6.1 Dates, dictionaries and distinct questions about a field

`domains.fns.common.calendars` provides the comparison boundary. The ordinary SME tenth-day observation maps to the first of the following month. A legal-entity first-day observation can use that day directly. The workbook later places a closing value under the preceding month end. The FNS publication cadence (E5) supports the source-day distinction. The comparison and workbook conventions are Stratbox decisions.

For legal entities `common.bindings.columns` selects dated layouts A (January 2012 through April 2013), B (May 2013 through February 2019), C1 (March 2019 through January 2021), C2 (February 2021 through January 2023) and C3 (February 2023 through December 2026). Profiles further restrict roles. The June 2019 exception restricts detailed columns. Keeping this issue-specific restriction with the owner avoids marking every other issue incomplete.

The January and February 2023 Tula bankruptcy-proceedings values are both 243. The field moved from `c09_1000` to `c08_1000`. Both rows passed their individual regional stock check. The history evaluator flags `bankruptcy_status_continuity_unproved` whenever Y2 occurs in more than one release, even within a single layout. The flag deliberately leaves the actual breakpoint open. A renumbering could be purely structural or accompany a revised definition. A dated bridge with reviewed definitions or an overlap test is needed before granting continuity. The values alone discriminate poorly between these explanations.

The Y3 liquidation field presents a different problem. The source publishes a number whose accumulation is unspecified for this purpose. It can appear under its published interpretation. Treating it as a balance or deriving a monthly event count would add an assertion the row cannot support. Tula's December 2026 value of 2,131 reaches a report under this narrower right.

### 6.2 Check all 304 archived register tables

The inputs here are archived wide **records**. The test starts at those records, without claiming to have re-extracted the publisher's original format. For SME, select M04, the number of microenterprises that are legal entities. For the legal register, select the available Y1, Y2 and Y3 roles under the issue dictionary. Compare the output locator, source alias, code, name, raw token and quantity against an independent CSV read.

| ID | Population of the experiment | Admission and status | Cell-level result |
|---|---|---|---|
| R1 | 125 regional SME issues, 1 August 2016 through 10 December 2026 | 125 read, 125 partial | 10,814 selected cells checked, 10,482 eligible for regional use |
| R2 | 179 legal-entity issues, January 2012 through December 2026, July 2015 absent, 17,096 source rows | 136 read, all partial. 43 rejected at row identity. | 32,719 selected cells checked on admitted issues, 19,257 eligible |
| R3 | Independent SME total check on the same 10,814 rows | Read the six legal-form × size operands directly from CSV | Zero differences between their sum and the published total |

There were no mismatches in the selected locator and quantity comparisons on admitted tables. This validates the selected record-to-cell path. It leaves unsupported fields and original publication accuracy open. Likewise the 83 legal files with a header set differing from the full dated dictionary need a profile comparison before calling any omission an error.

Two geography matches, codes 29 and 72, remained unresolved in every SME release. That accounts for 250 of 332 negative decisions. The initial 1 August issue has 84 rows and no regular tenth-day boundary. Its other 82 rows explain the balance. A correct total on every row did nothing to resolve those geographic and temporal questions. On 10 December 2026 Tula's 13,127 maps to 1 January 2027, beyond the legal dictionary tested here. A valid SME boundary cannot promise a matching legal issue.

### 6.3 The repeated code 29 is a loss before alignment

The 43 rejected issues span January 2012 through August 2015, excluding the missing July 2015. Each contains two rows with code 29. One label includes the Nenets territory and the other names the Arkhangelsk region without that qualification. Code 83 also appears separately. In January 2012 the Y1 counts satisfy `24,864 = 23,962 + 902`. The same relation held on all 43 issues.

The reader checks uniqueness by level and code, admitting label distinctions in special cases such as a missing code or legal code 50. The native coordinate builder makes a related distinction. In reduced Y1 copies with both rows present, the original and reversed orders both failed on all 43 issues. With either code-29 occurrence removed, **86 of 86** copies passed reading. This isolates an identity collision. It provides no authority to delete either row. The arithmetic supports a nested-population hypothesis, and a reviewed territorial definition is still required.

| ID | Candidate response | Consequence | Discriminating test |
|---|---|---|---|
| R4 | Retain only the first or the last code | Order selects a population and destroys the other occurrence. | Reverse the two rows. A valid interpretation must survive the reversal. |
| R5 | Make every label a permanent entity | Punctuation and label corrections can create spurious historical series. | Change typography while holding the reviewed scope fixed. |
| R6 | Preserve both native occurrences, distinguish published coverage, resolve canonical correspondence separately | Both amounts remain auditable. Aggregation waits for an overlap decision. | Admit both orders, reconstruct the three amounts, permit qualified views and refuse a double-counted sum. |

R6 is the recommended design. Change native uniqueness and coordinate construction together. Audit control grouping and downstream keys for the same assumption. A fix confined to the geography dictionary cannot recover a row already rejected. The narrow evidence concerns these archived records. A wider rule for all repeated codes would need other examples.

### 6.4 Stable subject position and changing occurrence evidence

A controlled two-row legal R2 input for 1 December 2026 contained Tula code 71 and Moscow Region code 50. Swapping the rows moved Tula from physical row 2 to 3. Separately correcting 243 to 247 kept the row in place. In both runs the native coordinate beginning `c08_1000/2e8955e75f70` stayed fixed. The evidence digest changed in each case and all eight property receipt identities changed.

The coordinate is useful for following a correction. The current receipt remains conservative at table scope. Reusing the old number by coordinate would be wrong. Reusing a subject decision after independently rechecking the native subject, context, perimeter and applicable date could be safe. That narrower reuse is a proposal, with collision and group controls as constraints.

## 7. Bank of Russia worksheets

### 7.1 One mechanism, several kinds of local proof

The 40 workbooks declare 162 native table roles across layouts R (91), X (9), M (14), F (6) and A (42). The field catalogue contains 224 candidate series × table × concept bindings across 18 concepts. A role can have several candidates. The 54 calculated choices, consisting of 36 overdue-share choices and nine each for the agriculture and forestry groupings, are a different population. Selecting them creates a calculation obligation.

`common.service.alignment_scope` declares 29 ordinary and 11 conditional workbooks. A declaration gives the level at which further evidence is required. The actual row still passes through `methods.records.workbooks.verify` and `methods.alignment.sheets`.

| ID | Owner-specific condition | Mistake a generic field match would make |
|---|---|---|
| B1 | C16 needs an issuance heading, flow kind and interval. A debt heading fails the guard. | Taking an activity table of outstanding debt for monthly issuance |
| B2 | C17 and C18 require the district context, date and activity band, with roster checks at full scope. | Projecting a district or incomplete roster as a set of regions |
| B3 | C19 separates loans issued, borrowers with outstanding amounts and borrowers receiving loans. H09–H11 distinguish amount, count, rate and duration. F08 requires a recognised balance component. | Applying the first concept matching a unit such as count or RUB |
| B4 | C20 needs a reviewed benchmark structure. F09 requires budget level and account scope. | Treating an unfamiliar subtotal as the nearest familiar population |
| B5 | F06 has a lower effective date of 1 July 2019. | Extending an exclusion convention to earlier observations without a binding |

`block` uses the series, table and component evidence. `_resolve` checks the applicable date, native unit, multiplier and snapshot versus interval basis. The date used here is the end of the source period. That is weaker than proving that a changed definition covers a whole interval. `_scale` honours an Excel percentage mask on a numeric fraction after excluding quoted or escaped literals. The original amount and number format remain necessary evidence.

For a hierarchy row, `_coordinate` uses the normalised hierarchy key, source activity, period and perimeter within the table. The other branch uses namespace, subject, metric, period, perimeter and dimensions. Value and address sit outside those keys. This supports correction tracking, subject to stability of the hierarchy and normalisation. A new indentation level or a renamed parent can change identity even when a leaf caption is identical. A reorder test for hierarchical data must move the parent and its descendants together and separately test an actual reparenting.

A flat debt worksheet was tested separately. The country and Moscow coordinates beginning `260dbc8d5285` and `d53bb94a460b` survived swapping B3 and B4 together with their labels. The country coordinate also survived an isolated correction from 1,250.5 to 1,249.5 million. Moscow remained a reported zero. As in FNS, both interventions changed all eight receipt identities. This establishes coordinate stability for these edits, with no evidence of per-row reuse.

### 7.2 Five archived workbooks and 483 reported cells

Offline requests selected one RUB table and one period in each workbook. Each native request succeeded. The next step was a direct call to `sheets.evaluate`. For every reported row the referenced row on the original RUB tab and its latest column were read independently with a spreadsheet reader. The national cells were also read as exact OOXML tokens. Raw values and the conversion by 1,000 agreed in all 483 reported cases. Native rows were unchanged.

| ID | Published role and time | National cell | Published RUB million | Aligned RUB billion | Eligible / selected rows |
|---|---|---|---:|---:|---:|
| C01 | Corporate debt, 1 November 2026 | CQ3 | 83,980,297 | 83,980.297 | 96 / 96 |
| C02 | Corporate issuance, 1–31 October 2026 | CQ3 | 7,566,268 | 7,566.268 | 96 / 96 |
| F05 | Household funds including escrow, 1 November | FX3 | 71,897,074 | 71,897.074 | 97 / 98 |
| F06 | Household funds excluding escrow, 1 November | CL3 | 64,213,502 | 64,213.502 | 97 / 97 |
| F07 | Household escrow, 1 November | CL3 | 7,683,535 | 7,683.535 | 97 / 97 |

The one remaining F05 row was an empty historical federal-district entry. Its quantity was absent and its eligibility false. F05 remained partial. The national row was usable under the individual predicate. All five national observations received 31 October as their aligned date. C01 and C02 even share a physical address in different materials. The first is a stock and the second an interval flow (E3). A balance change cannot be equated to issuance without the other movements and compatible perimeters.

### 7.3 A relationship that fails after every individual operand passes

F05 and F06 both map to `cbr.funding.household_funds`. Their population and escrow axes differ. F07 maps to `cbr.funding.household_escrow`. The lists and methodology make subtraction a reasonable hypothesis to investigate (E3, E4). Test the proposed identity using the **published national cells** instead of making it a cleaning rule.

At 1 November 2026, in millions of RUB,

`71,897,074 − 64,213,502 − 7,683,535 = +37`.

On the same date Tula row 20 gives `547,413 − 491,624 − 55,789 = 0`. A spot check on that region would have supported an overbroad generalisation. To test the national series independently, read the three RUB tabs, require unique date headers and the national label at row 3, intersect exact row-2 dates and perform integer subtraction. This bypasses the Stratbox date shift, concept lookup and scale conversion.

| ID | Evidence on the 89 shared dates, 1 July 2019 to 1 November 2026 | Count |
|---|---|---:|
| EQA | Exact zero | 43 |
| EQB | Absolute residual of one million | 12 |
| EQC | Absolute residual greater than 1.5 million | 34 |
| EQD | Maximum positive residual of 38 million, 1 September and 1 October 2026 | 2 of the 34 |

All 34 shared observations from 1 February 2024 onwards exceeded 1.5 million. If an exact identity holds before rounding and each published number is independently rounded to the nearest whole million, the largest possible absolute discrepancy is the sum of three half-steps, 1.5 million. This bound concerns that particular rounding model. It excludes simple final-cell rounding as a sufficient explanation for those 34 cases. It says little about rounding before aggregation, differences in component scope or restatement schedules.

The archive does not establish a common extraction vintage for all three historical series. Differences in coverage, revisions and compilation remain competing explanations. Compare dated release bundles, methodological footnotes and disaggregated components before selecting one. Preserve all three reported values. A diagnostic residual can be calculated with the tested identity, tolerance, time and parents. Replacing F07 by F05 minus F06 would manufacture a published figure.

### 7.4 Conditional rows and public admission are separate problems

On controlled C20 and F09 sheets with one recognised component and one unknown component, the source evaluation returned `(true, false)`, the numeric pair `(1.5, absent)` and no territories. Regional evaluation returned `(false, false)`. The recognised component retained its meaning. This is a useful restriction. The corresponding named aligned goals failed earlier with `source.qualified_use_required`, leaving no result port to inspect.

A second controlled test isolates a boundary conflict. `methods.records.workbooks.verify` requires `origin` to equal the string `sha256:` followed by the edition. `StatisticalTable.source_uses` requires a bare 64-character lowercase hexadecimal origin to expose an identified native occurrence. All five archived projections exposed zero source uses. On the synthetic debt table the prefixed form passed worksheet verification and both public preparations for alignment and quantity standardisation failed the source requirement. Changing only that field to bare hex made both preparations succeed and worksheet verification fail with `cbr.sheet.identity_mismatch`.

This is evidence of incompatible contracts on this route. Preparation success alone says nothing about execution. The recommended correction is a single verified source reference with a typed digest, issue, series and scope. Derive displays from it. Keep the tests for wrong edition, altered sheet, alien source, malformed digest and unsupported qualification. Simply loosening admission would bypass an existing protection.

## 8. Other banking data

### 8.1 Source mappings and technical transformations

For `SourceDataset`, `methods.alignment.observations.align` builds explicit subject and metric maps. A dated subject binding must cover both ends of a period. Multiple applicable candidates or a simultaneous static and dated match raise an ambiguity. A match retains the source subject and namespace. A dated match supplies the reference identity and can register a scoped reference use with the execution context. Unresolved subjects remain visible under partial assessment or cause `cbr.mapping_incomplete` if all are required.

This is a valuable precedent for effective intervals. It is also narrower than the worksheet graph. A source metric can remain unchanged. The method constructs an assessment of the mapping. A complete mapping assessment by itself cannot preserve every earlier finding about extraction, coverage or value semantics. Keep the original assessment accessible and combine conclusions by subject and use.

| ID | Case | What the route can establish | Additional condition for a stronger claim |
|---|---|---|---|
| A01 | Forms 101, 102, 123, 134, 135, 802, 803 and 805 | Selected archive member, interpreted native fields and configured maps | Archive composition, field definition, institution identity, consolidation and reporting span for the operation |
| A02 | Technical reading of a DBF member | The bytes decoded into typed columns under a specified encoding and schema | Field codes, blank semantics, period, presence of required sibling members and line controls |
| A03 | Service network | Source territory, office categories, reporting date and any supplied correspondence | Category inclusion, territorial basis, date tolerance and matching population for a density |
| A04 | Thirteen survey services | Selected native blocks and applicable survey checks | An explicit concept and member contract for the proposed comparison |
| A05 | Other observation-table mapping | Supplied subject or metric correspondence | Quantity and perimeter proof relevant to each intended use |

The forms and survey generalisations here are bounded by catalogue and implementation inspection and selected tests. Independent complete publication sets for each form and all thirteen survey families were outside the run. A successful native survey is useful even when an aligned goal is deliberately unavailable.

### 8.2 Project finance is a useful counterexample within one publisher

`project_finance.align` requires original escrow semantics, calls the subject mapper and then considers exactly two reviewed bindings. Funds on open project escrow accounts convert from million to billion RUB. Active housing credit contracts are nonnegative integral counts. The method checks the issue, reporting date, as-of basis, measure and applicability. It retains the original metric, number, unit and scale when enriching a row. Other roles can remain unchanged in the same object.

The calendar owner recognises 3 February and 2 March 2020 as exceptional issue dates for their monthly slots. Such recognition answers where to find the issue. It does not grant every contained indicator a closing-date comparison. The balance binding starts in December 2020 and the contract-count binding in November 2020.

The source rules also distinguish the account-count measure through July 2026 and accounts with a balance from February 2026. Both can occur during six overlapping months. Replacing one by the other at a single date would erase the distinction precisely where it can be examined. For revealed accounts and amounts, earlier cumulative observations with unspecified start must retain that limitation. The preceding-calendar-month interpretation is applicable from August 2026 under the dated rules.

Transfer the pattern of effective periods, preserved native values and per-role applicability. Keep the two exceptional dates, the project perimeter and the set of eligible indicators local. An escrow balance in this survey cannot stand in for household escrow in the funding workbooks merely because the same word and currency appear.

### 8.3 Linked reconstruction can invalidate a larger scope than a column

The regional credit reconstruction for economic activities (SORS) binds ten required source roles across regional totals, national and district activity, and nested portfolio scopes. Its inputs require a coherent reporting date and publication step. Its six output tables retain information about published and exact values, bounds, attainment, feasibility and evidence. These claims are materially richer than a nullable amount.

The controlled records test reopened six tables under a shared edition and also reopened a superseded edition by its retained reference. The fixture distinguished an exact zero, zero at published precision with an unattained upper bound of 0.5, and an unavailable value with an unbounded upper limit. It rejected a partial publication and invalid numerical claims even when the row digest was made consistent. A region can share a constraint with other regions. If a parent changes, the affected calculation may include a connected set of observations or the full certified model.

A separate small solver case failed at retention with `sors.content_identity_mismatch`. The fixture contains one region and one activity class, and relaxes the full-publisher shape check. A diagnostic before and after the calculation found the original input still valid. The bundle attached to the result had the same evidence, unchanged grid metadata and a changed `observation_bindings_grid`, from 0 × 0 to 10 × 4. Substituting the old grid in an isolated comparison restored the old identity. No altered result was retained. `strict.quantities.attach_observation_bindings` replaces that grid, and the retained fingerprint covers it.

The change explains the mismatch on this fixture. It leaves a design choice. Keep bindings as a separate proven output referencing the immutable source bundle, or certify an enriched bundle with its own identity and a link to the original. Dropping the bindings to force acceptance would discard the evidence the reconstruction needs. A full-size publisher run and verification of the assembly path remain necessary before extending the failure to other routes.

## 9. Fiscal data

### 9.1 The printed code is a local coordinate

The fiscal catalogue builds 355 bindings, 335 across nine budget matrices and 20 for fund flows. `methods.validation.budget.check_line` rechecks code, metric, normalised caption, scale, unit, frequency, perimeter, national subject, basis, header-derived interval, applicability, value state and finite numeric type. `methods.alignment.budget.align` then builds one binding per encountered metric using the pair of series and source code. The earlier per-line validation is what makes that reuse defensible.

Three latest populated monthly cells in the archived annexes show why the pair matters. The period is included because the three latest columns do not all cover the same month.

| ID | Local code | Budget and role | Source interval in 2026 | Cell | Exact cached RUB billion |
|---|---|---|---|---|---:|
| M1 | 1.2.1 | Federal, domestic production, `budget.domestic` | January–November | GK8 | 18248.331436824468 |
| M2 | 1.2.1 | Russian consolidated, `budget.vat` | January–October | GJ8 | 14704.33011636367 |
| M3 | 1.2.1 | Regional budgets, `budget.profit_tax` | January–November | GK9 | 5367.2454070495978 |

The values are workbook cache tokens verified in the worksheet XML. A cached formula value documents what was stored. It does not establish that the workbook was freshly recalculated. Using the printed code as a global indicator would merge three different roles. Adding federal and regional values to recover a consolidated budget would also require elimination and scope rules.

### 9.2 Frequency and accumulation are independent

The federal monthly annex explicitly states accumulation since the beginning of the year. In the archived workbook, the October and November revenue cells GJ5 and GK5 contain `33202.663682300103` and `37000.252981622594` billion RUB. The latter is the amount through November. The arithmetic difference is `3797.589299322491` billion RUB. It is a derived November increment under a common cumulative convention. It can include prior-period adjustments incorporated between columns. It is unsafe to call it an independently reported monthly flow.

A permitted differencing operation must establish common fiscal year, start, perimeter, definition, currency basis, revision convention and consecutive bounds. A missing October would make a September-to-November difference a two-month result. January requires a known reset. For quarterly or annual columns compare like intervals or derive increments under the same conditions. Never sum nested cumulative columns. A fund opening balance should be checked against the preceding close only for adjacent periods with both amounts present. The fiscal catalogue also distinguishes stocks, ratios and flows within a single source family.

### 9.3 Exact values, display checks and rival editions

The test used all three frequencies for each of the three budget perimeters under issue 23 December 2026. All nine aligned results retained the extracted rows. The independent physical checks sampled the headline and code examples above. The full matrix comparison used the project's own encoders and controls.

| ID | Perimeter | Annual / quarterly / monthly rows | Missing states lost on replay in the same order | Different co-terminal headlines at 0.1 billion, M–Q / M–A / Q–A |
|---|---|---|---|---|
| M4 | Federal | 1,020 / 2,961 / 8,977 | 93 / 314 / 990 | 5 / 2 / 1 |
| M5 | Russian consolidated | 620 / 1,764 / 5,320 | 100 / 342 / 1,040 | 0 / 1 / 1 |
| M6 | Regional budgets | 740 / 2,079 / 6,303 | 71 / 266 / 842 | 0 / 0 / 0 |

`statistics.controls.compare_frequencies` intersects reported revenue, expenditure and balance by indicator, perimeter, start and end. The numbers in the last column count differences still visible after rounding each side to one decimal. At native precision the counts in those three rows were 6 / 2 / 1, 0 / 1 / 1 and 0 / 1 / 1 respectively. The same economic disagreement may enter more than one pair. This is a diagnostic of differences among published representations. A harmoniser needs an explicit revision or source preference before choosing a single one.

For the displayed budget identity, the tested residual is reported signed balance less revenue plus expenditure. Of 821 tested periods, 604 were exact, 215 compatible with rounding and two outside the bound. The two displayed residuals were −0.4 billion for the federal and +0.2 billion for the consolidated annual publication in 2022. Three steps of 0.1 billion give a bound of 0.15 billion under nearest rounding. Both annual results were partial. A disagreement warrants retaining the signed published amount and a separate control outcome. The calculation does not identify which field, revision or method explains the difference.

### 9.4 Byte equality can hide a lost distinction

The 29,784 extracted rows comprised 25,520 reported amounts, 205 inapplicable entries, 4,058 missing and one blank. All nine encodings matched the corresponding archived compact records. Decoding and re-encoding reproduced the same bytes in every case. Comparing the original and reopened rows in order gave exact agreement on metric, printed code, period, value, unit, scale, basis and perimeter. **All 4,058 missing statuses became blank.**

`domains.minfin.records._token` emits an empty token for missing, blank and inapplicable. Applicability rules recover the structurally excluded positions. They cannot generally recover the other two states from one token. A consumer seeking only amounts at populated positions can still use the projection. A consumer investigating why a figure was absent cannot infer that answer from these bytes.

Two defensible choices remain. Define this representation as a numeric projection and require richer evidence for source-state queries, or keep a compact, coordinate-bound state map for exceptions and validate it on reopen. Prefer the latter where the record must support standalone investigation. Test both a true blank and an absent value under the same schema and effective date. Numeric checksum equality is a necessary but insufficient test for that promise.

## 10. Rosstat and Frank RG

### 10.1 Native addressing has a useful positive meaning

`domains.rosstat.methods.alignment.geography.align` checks the source, retains the rows, adds `source_native_addressing` and declares `geography_mode=source_native`. With `require_canonical_geography` it rejects subjects in namespaces beginning with `rosstat.`. This is a namespace guard. Its successful execution alone does not demonstrate a reviewed mapping for every other namespace.

A synthetic short-term indicators workbook produced 1,054 rows in `iso3166-1`. Both strict and ordinary calls succeeded. Both retained the native mode and the source-native qualifications. The result can address those country rows. A request to join Russian municipalities would have no evidence in that success. A stronger canonical request should identify the target namespace, required level, perimeter, date and allowed cardinality.

The population compact service takes a different path. It reads a role and channel, projects selected metrics, assigns persons at scale one, distinguishes mean from stock, retains the publication channel as a dimension and signals projection restrictions. A source row identifier follows a local occurrence. A municipal mapping may additionally include parent path, role, kind, source code as text, code system and issue. A TERSON-MO code with leading zeros cannot become an OKTMO identifier by numeric parsing or label equality.

In a controlled operational material, requesting mapping evidence with an issue in the operation but absent from the material stopped at `source.issue_conflict`. Supplying the matching 2025 issue on the material as well returned the mapping, including the eleven-character code `00000000002`, hierarchy, row and code system. This isolates an issue-declaration boundary. It provides no evidence of an approved crosswalk to another system.

### 10.2 Agreement of totals can conceal disagreement of components

The archived test aligned 13 bulletin regional tables and six operational regional tables, seven tables of means and one bulletin municipal table for 2024. The 4,938 regional stock cells included two missing values in structurally complete outputs. All 1,827 means were reported. Of 54,054 municipal cells, 54,045 were reported and nine were missing. All 54,054 carried `unqualified_municipal_role`. A readable municipality and a municipality approved for a particular projection are different properties.

As a check on the earlier boundary, extraction from two archived 2024 workbooks reproduced the bulletin region and mean records and the operational region records byte for byte. For the common 2020–2024 issues, the two aligned channels were matched on subject, perimeter and metric. An independent CSV comparison grouped published regional labels by year and checked both channel values. Each of the 435 region-year pairs had two rows. All 435 totals matched. Six of 1,305 component and total comparisons differed.

| ID | Region and issue | Bulletin | Operational | Consequence |
|---|---|---|---|---|
| P7 | Kaliningrad, 2020 | 786,313 urban and 226,199 rural | 786,325 urban and 226,187 rural | Total 1,012,512 in both. Twelve persons shift between components. |
| P8 | North Ossetia–Alania, 2023 | 430,138 urban and 250,610 rural | 430,141 urban and 250,607 rural | Total 680,748 in both. Three persons shift. |
| P9 | Saint Petersburg, 2022 and 2023 | Rural value 0 in each issue | Rural field empty in each issue | Equal totals and urban values do not settle whether the publisher asserted a rural zero. |

Keep both channel occurrences even for equal totals. A coverage or channel change can affect just a component. The consumer must name its preference, fallback and time policy. The executed `test_population_consumers` cases distinguish the observed receipt time from a known publication date, preserve an earlier pinned operational selection when a bulletin arrives, expose conflicting revisions, and refuse a silent estimate substitution. This is a useful pattern for revised fiscal and banking releases.

### 10.3 Frank RG tests the lower bound of harmonisation

A supplied matrix can establish useful meaning from visible structure. On fourteen synthetic captioned workbooks, direct physical reading, table extraction, interpretation and alignment yielded fourteen results with `explicit_native_semantics`. Each retained its rows, original source uses, a dash in the second observation and a complete assessment. Validation checks the source and duplicate semantic keys over metric, subject namespace and subject, period, frequency, perimeter and dimensions. Preserving that scope is already useful.

Two examples both contained 25.125 at a scale of one million. The portfolio matrix attached it to 30 April 2026. The regional issuance matrix attached it to 1–30 April. A common amount, scale and end date provide no authority to pool the two. A native matrix supports reproduction, inspection, ordering compatible values within the same declared population and, with a specific aggregation rule, comparison of matching members. Summing parent and child rows, joining supplier bank labels to a regulatory register, or treating a repeated title in another issue as proof of continuity all require extra evidence.

The SDK route has a separate admission problem. In the two cases tested directly, automatic recognition produced `self_describing_matrix`. The identified-source predicate in `actions.model.contracts.SourceRequirement._matches` does not include that qualification. The public extraction failed and submitting the native result for alignment also failed. Passing the generated exact-material rules explicitly produced `caller_supplied_exact_material_rules` and the same interpreted and aligned rows through the public route. That experiment isolates the qualification difference. Passing generated rules back to a caller does not amount to independent review.

Two legitimate product choices remain. Offer explicitly limited native inspection with the recognised qualification and prevent promotion until review, or require reviewed rules before returning any analytic dataset. The first preserves more legitimate use of supplied files. In either case distinguish inferred structure, supplied rules, reviewed layout and independent source verification. No actual proprietary report was needed or tested here.

## 11. Three consumer tests

### 11.1 Registers to a regional period

Two archived files were admitted as records in a temporary directory, the 10 November 2026 SME regional extract and the 1 December legal register. The experiment pinned a common archive profile through November, assigned availability on 27 December and evaluated as of 28 December. The assigned date was a controlled input. It cannot establish when either file was genuinely available.

| ID | Tula evidence | Source date | Comparison boundary | Workbook period | What a user sees |
|---|---|---|---|---|---|
| W1 | Legal record, row 19, `le_bankruptcy_proceedings__all` | 1 December | 1 December | 30 November | 243, reported |
| W2 | Legal record, row 19, `le_ceased_bankruptcy_liquidation__all` | 1 December | December issue, restricted basis | 30 November | 2,131, published with unspecified accumulation |
| W3 | SME record, row 72, `ul_micro` | 10 November | 1 December | 30 November | 13,169, reported |
| W4 | Same row, `ul_micro`, `ul_small` and `ul_medium` | 10 November | 1 December | 30 November | 14,930, calculated as 13,169 + 1,598 + 163 |

The trace runs through `domains.fns.methods.products.regional.contributions` and the regional mart's `periods.inputs.real_economy._register` into the period matrix and its observation evidence. W4 has three parent coordinates. The method for W2 is `published_unspecified_accumulation`. The observation evidence is the place to recover these distinctions when the sheet displays only the number. The period host has a source-specific contribution route. Display in that route and a general stock-eligibility flag answer different questions.

In the passing controlled `test_regional_parity` examples, direct alignment and rendering, managed goals and the archive period matrix preserve the two selected facts and their source coordinates. A typed group can be reopened without the original. In `test_goal_matrix` a rejected legal asset blocked the dependent panel and package while the register group and micro dataset survived. The five-goal and warm-replay cases passed. The separate-versus-joined efficiency case failed before a valid comparison could be made. Sharing the result merits investigation. The saving remains unmeasured in that case.

### 11.2 The national workbook needs a national observation

On the same pinned inputs, `sdk.economic_marts.build_marts` produced three regional workbooks and one macroeconomic workbook in the combined run. The regional audit listed four unresolved entries and no rejected input. Both product results were incomplete. The macro-only run gave the same entire monthly worksheet value grid and equal values for all thirteen compared audit fields as the combined run. No claim is made about binary equivalence of all workbook parts.

The country path in `actions.products.economic_marts.country.project` selected the legal register's national observations. The November closing column in rows 8–10 held 3,032,391, 34,476 and 280,441. The selected SME regional extract supplied no corresponding national row. It did not furnish a national total by adding its regions. Such a sum would need an explicit exhaustive and disjoint population proof, which is particularly material for codes 29 and 72.

The separate controlled `test_country_projection` checks distinguish a valid zero from a missing observation and a regional-only series. They preserve zero in the monthly workbook while quarter and year flows can be nonzero. A duplicate, wrong method, missing operand, inconsistent interval start, altered origin, dropped evidence or mismatched snapshot is refused. This guards integrity of selected evidence. Detecting a wholly absent expected indicator still needs a product-defined expected set. Two invocations can agree on the same incomplete population.

### 11.3 Office density needs more than a successful territory lookup

A real-data comparison used the 1 January 2024 Tula service network and bulletin population records. The office CSV was adapted explicitly to the comparison input schema for this experiment. Population came from `common.population.records.rows` and `observations`. `sdk.space.comparison._regional_links` supplied the correspondence and `shared.data.datasets.comparison.prepare_comparison` qualified the operands. The final division below is independent arithmetic on those operands.

| ID | Operand | Evidence admitted |
|---|---|---|
| O1 | Stationary offices | Zero headquarters, five branches and 202 additional offices. Two representative offices are outside this definition. |
| O2 | Population | Bulletin stock of 1,471,140 persons on the same day for the subject perimeter |
| O3 | Derived density | `207 × 100,000 / 1,471,140 = 14.0707206656…` stationary offices per 100,000 residents |

The current office categories differ from the historical set. The comparison owner records a reclassification boundary on 1 April 2022. A generic sum across every numeric column would count excluded categories, totals or overlapping classifications. A reported zero headquarters is required evidence. Missing headquarters would leave a different input set.

| ID | One change to the same comparison | Actual result |
|---|---|---|
| O4 | Change only population perimeter | Failed, `perimeter_or_frequency` |
| O5 | Replace the denominator with zero | Failed, `zero_population` |
| O6 | Omit branches | Failed, required branches missing |
| O7 | Add a second applicable entity correspondence | Failed, `ambiguous_mapping` on all three office roles |
| O8 | Change only correspondence edition | Same operands and number, different comparison scope identity |
| O9 | Substitute the population compact aligned row | `ratio.incompatible_inputs` |

O9 illustrates the cost of conflating carrier and statistical meaning. The compact path supplies a channel dimension and `measure_kind=stock`. The comparison lookup admits only the optional section dimension, then requires `count` and the appropriate unit. The channel alone violates the first guard. A proposed adapter should retain channel evidence, confirm an as-of population count, validate its subject, census basis and perimeter, and express both kind and counted object explicitly. Silently dropping all unknown dimensions would hide genuinely different denominators.

The real-data run establishes comparison preparation under the stated adapter. A separate executed fixture, `test_qualified_regional_density_both_routes_and_immutable_derivations`, covers the longer route. Direct records and a pinned integrated slice agreed on the value and comparison scope. Four parent facts were verified. Derived records reopened, direct and replayed table bytes agreed, and a derived snapshot could support publication. Altering the formula revision changed the derivation identity. Altering a parent, proof or result was rejected. This shows how the same statistical decision can work with file-based records and with an optional integrated store.

## 12. A model that transfers

### 12.1 Choose a common contract by the failures it prevents

Three designs can explain why so many families have an alignment method. They make different predictions about the cost of the next source.

| ID | Design | What it handles well | What the experiments expose |
|---|---|---|---|
| D-A | Convert every source into a universal fully populated observation row | Predictable scalar queries and a narrow reporting schema | A single territory, number and Boolean lose repeated perimeters, qualified bounds and channel restrictions. Mandatory full evaluation spends work on irrelevant properties. |
| D-B | Leave all statistical decisions with independent sources and their consumers | Rich native detail and rapid support for an isolated publication | Date, attribution, missingness and proof rules diverge. Every new consumer rediscovers the distinctions in W2, O9 and the worksheet origin conflict. |
| D-C | Share the property definitions, dependency evaluation and use decisions. Let families supply evidence and rules. | Comparable answers to the same question, with native depth and demand-driven work | Requires explicit adapters, capability declarations, dependency audits and tests across storage boundaries. |

D-C is the preferred model. It is already partly present in the two property graphs, the fiscal line and period checks, the source-native modes and the density comparison. The common contract should be judged by **what a reader can verify** after a result is produced, saved or recomputed. It can span typed tables, compact records and richer scientific results. It requires no mandatory database transition before a workbook can be generated.

### 12.2 Minimum common information

The following are proposed responsibilities. Existing fields can satisfy them. A data structure should grow only where a current field cannot answer the question.

| ID | Responsibility | Required information | Natural owner |
|---|---|---|---|
| K1 | Locate an occurrence | Release, issue, source qualification, material and local observation evidence, any unverified boundary | Acquisition and extraction owner |
| K2 | Describe a native observation | Source key, original token and state, labelled axes, period, unit, scale, qualifiers and contextual evidence | Family interpreter |
| K3 | Declare applicability | Series, channel, role, schema, layout, dated span, required context, allowed members and exclusions | Family or indicator owner |
| K4 | Establish a property | Subject of the assertion, requested scope, outcome, value or reason, rule, input and reference identities, parents and coverage | Common evaluator with an owner-supplied rule |
| K5 | Check a relationship | Operation and operand roles, predicates, compatible bases, expected set, controls, policy and actual decision | Calculation or comparison owner |
| K6 | Produce a new value | New identity, type of construction, parents, formula, precision, bound or uncertainty, qualifications | Calculation owner |
| K7 | Render or export | Display date, scale, units, labels, required coverage, omissions and link to selected facts | Product owner |
| K8 | Retain and reopen | Evidence that survives, deliberate losses, content and dependency identities, closure and readback check | Storage owner and producer together |

For a shared numerical API the smallest useful result exposes (1) native evidence, (2) requested and established properties, (3) scope and unresolved reasons, and (4) the intended use and its decision. Keep source values accessible even when a standard value was calculated. Bind metadata at the highest level where it is invariant. For a table with one currency and one reporting date that can be a two-field declaration. A mixed sheet needs row or block overrides with explicit coverage. Absence of an override must mean inheritance only where the declared scope warrants it.

An adapter may derive the common answers from a family-specific structure. In the fiscal case a checked binding, a line and its dated header can satisfy much of K2–K4 without adding eight identical columns to every record. In SORS an output claim needs a source vector and feasible bounds. Reducing either to the other would erase information.

### 12.3 Request only what the decision needs

| ID | Requested use | Minimum proof beyond an admitted native occurrence | Safe response to a gap |
|---|---|---|---|
| U4 | Reproduce a published cell | Native context, token, state and locator | Show the unresolved meaning if the source is readable. |
| U5 | Express RUB million in RUB billion | Identified amount, unit, multiplier, numeric encoding, state and exact conversion | Keep the original amount when the multiplier is unproved. |
| U6 | Display a regional stock | Identified measure, stock basis, permitted closing rule, date, geography, population, eligible state and selected scope | Leave the affected cell open and state the reason. |
| U7 | Calculate an annual change | Two admissible endpoints, same definition or a valid bridge, compatible territorial perimeter, calendar, measurement basis and denominator policy | Show the two levels and withhold the change across a break. |
| U8 | Sum regions or components | Additive measure, same period and basis, explicit membership, disjointness or elimination, completeness and rounding policy | Mark incomplete coverage. Use a published aggregate as a separately identified observation where available. |
| U9 | Form an office density | Reviewed office roles, as-of population, correspondence, compatible date and population, nonzero denominator and formula | List the missing operand or incompatible property. |
| U10 | Reproduce a historical model input | The model's properties plus known-at dates, selected revisions, availability policy and frozen rule editions | Exclude later or undated inputs under a strict policy and show the effect on coverage. |
| U11 | Publish a bilingual workbook | Statistical decision for each cell, selected language labels, presentation, expected layout and completeness policy | Keep the numeric decision distinct from the inability to render a required label. |

For a first release of a new source, U4 may be the only defensible capability. Adding U5 is valuable even if D10 is unresolved. The current `quantity` graph uses an indicator contract for reviewed conversions. A purely technical rescaling without an identified concept should remain visibly technical. A generic regional goal must ask for U6 explicitly and cannot quietly substitute U4.

### 12.4 What is common and what remains local

| ID | Common mechanism | Family decision | One-layout or one-issue exception | Counterexample to overextension |
|---|---|---|---|---|
| X1 | Store source time, comparison time, display time and evidence of knowledge | SME tenth-day boundary | Initial August 2016 release | CBR monthly issuance has an interval and needs no tenth-day rule. |
| X2 | Verify units, multipliers and exact conversions | CBR percentage masks and fiscal billion-RUB basis | A quoted percent symbol is literal text in a mask. | Currency conversion requires an additional observation. |
| X3 | Preserve qualified subjects and dated correspondence | FNS territorial coverage or Rosstat hierarchy | Two Arkhangelsk occurrences in early legal records | A label change for an unchanged subject should not create a new territory. |
| X4 | Validate effective definitions and member sets | Fiscal code within an annex, CBR portfolio axes | June 2019 legal-register detail or a C20 component heading | A repeated code or unchanged caption does not establish a common series. |
| X5 | Separate value state and coverage | Supplier dash, withheld register count, structural fiscal inapplicability | A discontinued district row in an otherwise usable sheet | Complete extraction can contain missing facts. |
| X6 | Keep provenance and arithmetic separate | Source-specific controls and tolerance | A publication supplies rounded figures or an unexplained residual | The same tolerance cannot be used for person counts and billion-RUB amounts. |
| X7 | Track context and dependency scope | Linked restoration, group controls or an independent column | One corrected input changes a feasible region of a model | Recomputing only the edited cell can preserve incorrect related facts. |

A local exception should state the matching source, role, issue or interval, structural guard, affected properties, evidence and exit condition. Check the immediately preceding and following valid cases and a look-alike from another source. If an exception recurs under an observable structural condition, generalise that condition within its family. Promote it into shared logic only when a second family uses the same predicate, evidence requirements and failure semantics.

The implementation history supports several of these distinctions. Changes `c06f407` and `f4c2ea3` introduced conditional banking components and shared selectors while preserving source rules. `de375bd` established native survey processing. `c5c609a` and `daee6b0` associated fiscal matrices with dated lines and header interpretation. `b3e6992` and `1899420` distinguished population channels and qualified homonyms. `cb136bb` covered fourteen captioned matrix identities. These are concrete changes in behaviour or declared scope. Whether all the resulting public admission differences were intended remains open.

### 12.5 Test transfer on a hypothetical new publication

Assume a new supplier publishes quarterly regional investment in thousands of rubles. The April release labels a column “Q1”, the July release labels another “H1”, and a footnote changes the inclusion of small enterprises during the second quarter. The same geographic name occurs once for the region and once for the region including a subordinate territory. This example is a design test, with no claim that such a release exists.

1. **Declare the source.** Add a series and native role, an accepted material and layout, issue rules and a group of required headings. Give the two territorial occurrences distinct native coordinates. Preserve the inclusion footnote and exact tokens.
2. **Admit the narrow use first.** A source display can work immediately. The scale conversion also works if the amount and multiplier are supported. An unknown population affects aggregation and comparison independently.
3. **Apply the fiscal experiment.** H1 is cumulative. A July observation cannot be read as a Q2 flow. H1 less Q1 would normally be a candidate, but here the definition change breaks the relation. Require a bridge, an explicitly restated Q1 or a separately published Q2.
4. **Apply the register experiment.** A common name and overlapping geography cannot certify a sum. A source change that reorders the two rows should preserve both native observations and change their evidence locators.
5. **Apply the banking experiment.** When a reviewed crosswalk becomes available, invalidate territorial claims and their dependent uses. A previously blocked Q2 calculation still requires the separate definition bridge.
6. **Expose the route.** Declare support for source display, exact scale conversion, and conditional geographical alignment in the series service. Ensure direct invocation, named goals, retained records and the intended product agree on both successful and refused uses.

Expected engineering scope is the new family definition, physical reader if needed, native interpretation, approved property bindings and registration, plus consumer tests for the requested uses. The general evaluator should need no knowledge of the supplier. A new cumulative-to-increment operation would belong with calculations if the existing operation could not express the revised-coverage rule. A display-only requirement belongs with the requesting workbook.

## 13. What needs to be recomputed

### 13.1 Track changes in evidence separately from changes in values

The proposed reuse rule is conservative. Reuse an assertion only if its subjects and scope still match, its inputs and relevant context are demonstrably unchanged, its parent assertions are current and the retained output still verifies. Otherwise recompute the affected dependency closure or the smallest enclosing scope whose independence can be proved. Old pinned results continue to describe their own editions.

| ID | Change | Minimum potentially affected work | What can survive if independently identified |
|---|---|---|---|
| V1 | Translate a short label | Label assertions, rendered outputs and explicit language requirements | Statistical quantities and arithmetic. Today G8 also depends on labels. |
| V2 | Change requested use | Eligibility, relationships and controls specific to the new use | Already verified native cells, unit and date properties |
| V3 | New territory dictionary | Re-resolve affected keys, ambiguous and formerly unmatched candidates, overlapping groups, dependent joins and outputs | Independent period, value and unit decisions |
| V4 | Change calendar or closing convention | Affected comparison dates, competing period occupants, selections, lagged calculations and displays | Native source times and values |
| V5 | Correct a single numeric cell | Occurrence proof, quantity, affected totals, control operands, formulas and their dependants | A stable native key and separately verified structural properties |
| V6 | Insert or move a row | Re-establish physical evidence, hierarchy, uniqueness and group membership | A stable native position where the qualified subject and context still match |
| V7 | Amend an issue's unit heading or percentage mask | All governed numeric interpretations, scale decisions, controls and descendants | Unaffected sheets if their shared headings and edition dependencies are proved independent |
| V8 | Change a methodology or effective span | Every intersecting period, boundary crossing, bridge and dependent trend | Earlier intervals wholly outside the change if the definition is otherwise unchanged |
| V9 | New release, withdrawal or priority rule | Edition selection and coverage, including positions previously missing, under the relevant cutoff | Prior pinned revisions and verified evidence for unchanged occurrences |
| V10 | Change only the formula or tolerance | Relationship decision, derived facts, diagnostics and affected products | Native properties and unrelated formulas |
| V11 | Change a constraint in a coupled model | Connected constraints, bounds, feasibility, certification and all dependent outputs | Independent components only with a proof of separation |
| V12 | Discover a compact projection has erased states | Reopen richer evidence or re-extract for the affected claims | Numeric uses whose retained values and applicability remain verified |

V3 has a subtle failure mode. If an old lookup returned no match, there is no matched row identity to watch. A newly inserted candidate or a new ambiguity can therefore escape narrow invalidation. A negative decision needs evidence of the search key, lookup rules, effective date and searched reference extent. A whole-registry digest is a reasonable conservative first implementation. Narrow it only when the owner can prove what set of candidates a change could affect.

### 13.2 Make reference changes as precise as the evidence permits

| ID | Family | Available basis | Practical next step and blocking dependency |
|---|---|---|---|
| J1 | FNS | Registry digest and dated calendar identity already participate in property receipts. | Preserve the working territory-to-eligibility invalidation. Refine by subject only after resolving code collisions and group controls. |
| J2 | CBR worksheets | Component, headings, concepts, sheet scope and dated resolver arguments exist. | Include registry and local territory rules in both the receipt and cache. Retain roster and workbook controls where relevant. |
| J3 | Other CBR mappings | Dated reference use and original identities exist for explicit bindings. | Track unmatched searches, static map editions and periods straddling a change. Merge incoming qualifications. |
| J4 | Minfin | Codes, dated line contracts, common header and fiscal perimeter are explicit. | Cache bindings by source role and effective span. Keep expiry, per-line validation and headline controls. Never infer blank reasons after loss. |
| J5 | Rosstat | Channel, role, issue, source hierarchy and optional mapping evidence are available. | Re-evaluate crosswalk and release preference separately. Include changed ancestor paths and competing releases. |
| J6 | Frank RG | Exact material and applicable table rules can bind the matrix. | Separate structural recognition from approval. A changed band or note can govern an entire block. |
| J7 | SORS | Source vector, constraint and output evidence are available. | Keep input proof distinct from added bindings. Use full recertification until a smaller dependency boundary is demonstrated. |

### 13.3 Efficiency without weaker guarantees

For a table with `n` rows and a requested set of properties `P`, let `C(P)` include all prerequisites. A straightforward column implementation materialises up to `n × |C(P)|` property values plus structural metadata. Reusing an unchanged column saves its production. It still costs validation, dependency description and any eager family checks. Section 5 measures result equality and resolver calls. Wall-clock savings remain unmeasured.

The first useful savings come from reading a selected sheet once for compatible requests, computing shared bindings once per invariant block, and retaining the native context needed by the next independent use. If the combined request expands the permitted read set, changes a validation scope, mixes editions or changes how missing controls are handled, sharing needs further justification. The failing goal-matrix case is a concrete reason to test legality before claiming a benefit.

A sensible order is to fix missing dependencies first, separate display work from analytical fitness, then measure whether finer granularity pays. Per-cell receipts can cost more than recomputing a simple date. Prefer table, block or property scope by default. Keep per-cell evidence for exceptions, corrections, estimates and disputed values. Measure reads and decoded bytes, distinct parsed blocks, property evaluations, reference calls, retained evidence bytes, peak memory and elapsed time on the same fixtures.

### 13.4 Acceptance conditions for an implementation

1. **Selection invariance.** For every supported property subset, each emitted property agrees with a full evaluation on the same native scope. Extend it to full evaluation and compare decisions and evidence.
2. **Reference invariance.** For the same target edition, warm evaluation, clean evaluation and offline reopen agree on properties, negative outcomes and explanations. The old pinned view still reproduces its earlier decision.
3. **Scope invariance.** Reordering independent occurrences preserves qualified native positions. Duplicating one, introducing an overlapping population or splitting a hierarchy must change the affected decision.
4. **Persistence invariance.** Every guarantee that a representation claims to preserve survives an independent readback. A deliberately narrower representation advertises the lost states and refuses unsupported use.
5. **Consumer invariance.** Direct, managed and product routes agree on the facts they claim in common. A narrower route explicitly states its limits. A skipped or rejected route supplies no positive evidence.
6. **Negative controls.** Retest a real zero, unknown value, suppressed value, absent member, ambiguous territory, method break, late revision, unauthorised input, changed parent and failed reconciliation.
7. **Independent checks.** Include publisher coordinates or hand-calculated operands outside the implementation under test. Two routes sharing a mapper can agree on the same wrong answer.

## 14. Evidence and reproducibility

### 14.1 Evaluation boundary

The implementation and tests are identical at the common revision in the introduction and at `51cacefc7a2f3b06e72cfaaeacd375ba6163fb1c`, the checkout used for the runs. All executions were local. No production service, external publishing job or live data refresh was exercised. The public copies used for the data checks were held in Tabularium. An archived original permits physical worksheet checks. A retained CSV alone supports claims starting at that CSV. Neither establishes the actual publication timestamp of a past revision.

| ID | Evidence level | Where it is used | Limit |
|---|---|---|---|
| L1 | Catalogue and code inspection | All 98 declarations, dispatch, prerequisite and admission rules, dated exceptions | Establishes the code path and its guards. Does not demonstrate a successful call. |
| L2 | Executed repository tests | Selected commands, refusals, retention, cold reads, controls and workbook behaviour | A fixture tests its assumptions. An intended assertion after a failure was never reached. |
| L3 | Controlled interventions | Selections, resolver replacement, order, correction, missing operands, source qualifications and derived evidence | Isolates behaviour in a controlled input. Frequency in production remains unknown. |
| L4 | Archived observations | Registers, banking and budget workbooks, population and the office comparison | Bounded by dates, profiles, channels, editions, selections and adaptations below |
| L5 | Cross-check outside the tested transformation | CSV parsing, exact OOXML tokens, raw header matching, arithmetic and publisher definitions | Checks extraction or a proposed relation. Economic interpretation still needs the applicable methodology. |

The broadest executed paths by family were record-to-product for both registers, selected worksheet-to-property checks for five CBR publications, workbook-to-compact-replay for nine budgets, selected workbook and record population checks, and synthetic interpretation for all fourteen Frank RG identities. The named survey, other banking, non-population Rosstat and fund paths have narrower checks. No full-real-corpus equivalence for all 98 series is asserted.

### 14.2 Test selection and observed failures

Use the repository root and an isolated environment with the core's required dependencies. The run used Python 3.12.16, pytest 9.2.0, openpyxl 3.1.5, XlsxWriter 3.3.5, pandas 2.2.3 and, for the final solver selection, highspy 1.16.1. The commands below use Bash expansion. Run the register integration group in a separate process because the test trees contain overlapping import names. The counts use the completed selections once each. The preliminary collection attempt and initial run without the solver are excluded.

```bash
export PYTHONPATH="src:.:$PYTHONPATH"
export PYTHONDONTWRITEBYTECODE=1
python -m pytest -q -p no:cacheprovider --tb=short -rsf \
  tests/unit/shared/test_{harmonisation,statistical_contracts}.py \
  tests/actions_target/test_{statistical_catalog,catalog_census}.py \
  tests/domains_target/fns tests/unit/fns
python -m pytest -q -p no:cacheprovider --tb=short -rsf tests/integration/space/fns
python -m pytest -q -p no:cacheprovider --tb=short -rsf \
  tests/domains_target/cbr tests/unit/cbr_statistics \
  tests/integration/standard_routes/test_cbr_{worksheet_*,survey_goals}.py \
  tests/integration/space/test_regional_worksheet_parity.py
python -m pytest -q -p no:cacheprovider --tb=short -rsf \
  tests/domains_target/{minfin,rosstat,frank_rg} tests/unit/minfin \
  tests/integration/space/test_{fiscal_goals,population_consumers,population_corpus,population_records}.py
python -m pytest -q -p no:cacheprovider --tb=short -rsf \
  tests/integration/standard_routes/test_{economic_marts,country_projection,regional_*,period_conversion,statistical_products}.py \
  tests/integration/space/test_{universe,universe_transitions}.py
python -m pytest -q -p no:cacheprovider --tb=short -rsf \
  tests/domains_target/sors \
  tests/cbr_sors_restoration/test_{derived_records,identity_provenance,mapping,mapping_diagnostics,sors_source_bindings}.py \
  tests/integration/cbr_sors_restoration/test_worksheet_parity.py
```

| ID | Selection in command order | Passed | Failed | Skipped |
|---|---|---:|---:|---:|
| TA | Shared contracts, catalogue and FNS unit and domain tests | 82 | 0 | 0 |
| TB | FNS space integration | 68 | 1 | 0 |
| TC | CBR data, worksheet routes, surveys and regional parity | 131 | 6 | 3 |
| TD | Fiscal, population, other Rosstat and Frank RG paths | 221 | 16 | 10 |
| TE | Products, period conversion, country selection and integration | 160 | 0 | 0 |
| TF | SORS states, derived records, mappings, identity and worksheet parity | 47 | 1 | 2 |
| Total | 748 selected cases | 709 | 24 | 15 |

The 15 skips require controlled corpora or opt-in snapshots. They comprise three CBR corpus checks, the fiscal histories and fund releases check, one Frank RG manifest, eight population checks and two SORS snapshot checks. The archived experiments do not substitute for those reviewed fixtures. One executed CBR parity test did compare 64 regional positions from 17 controlled publications in memory and after reopening without the original workbooks.

| ID | Failing case or group | Count | Narrowest supported interpretation |
|---|---|---:|---|
| F1 | `test_goal_matrix.test_separate_and_joined_execution_have_identical_facts_and_less_work` | 1 | The request hit `goals.read_outside_policy` before the benchmark could establish parity or savings. |
| F2 | `test_alignment_semantics`, interval and raw-token snapshot | 1 | Month bounds, exact numeric token, scale and dash assertions passed. The fixture inverse omitted the measurement heading from dimensions. It was present in decoded annotations for both rows. Recombining those attributes recovered both original dimension mappings. |
| F3 | `test_workbook_replay`, exact numeric lexeme and formula | 1 | Exact token, merge, formula and replay checks passed before transcription expected a missing `material` input. This failure does not establish a numeric precision loss. |
| F4 | `test_cbr_worksheet_boundaries.test_local_component_qualification` | 2 | Dataset output absent for F09 and C20. Controlled probes isolated the admission failure in Section 7. |
| F5 | `test_currency_reconciliation_preserves_reported_figures` | 1 | An empty `unevaluated` list was returned where an empty mapping was asserted. This is a result-shape disagreement. |
| F6 | `test_combined_and_cold_worksheet_routes` | 1 | The combined run was partial where success was expected. Subsequent cold-route assertions in that case cannot establish equivalence. |
| F7 | `test_captioned_matrices`, fourteen economic-period cases | 14 | Missing coherent outputs. All fourteen direct fixture interpretations worked. Two public probes isolated a qualification mismatch. The same precise cause for every case remains to be verified. |
| F8 | `test_local_week_reopens_managed_records_only` | 1 | The requested dataset was absent. Weekly reopening remains unproved on that route. |
| F9 | `test_mapping_evidence_is_separate_and_preserves_terson_text` | 1 | `source.issue_conflict` preceded the mapping check. Matching material metadata enabled the controlled case in Section 10. |
| F10 | `test_solver_output_becomes_derived_records_with_complete_source_vector` | 1 | The small model reached retention and failed the content proof. The binding-grid intervention is described in Section 8. |

These failures include differences in fixture reconstruction, unsupported request shapes, source admission and retained identity. Counting all 24 as independent errors in statistical formulas would misrepresent the evidence.

### 14.3 Reproduce the property and catalogue checks

This executable example covers the declaration count and the two selection experiments. It depends only on the checkout, its tests and the local environment described above. Run it from the same directory and environment as the test commands.

```python
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

from stratbox.actions.catalog import catalog_snapshot
from stratbox.domains.cbr.methods.alignment import sheets
from stratbox.domains.fns.methods import alignment as registers
from stratbox.sdk import DataSpace
from tests.domains_target.fns.test_harmonisation import _sme
from tests.integration.standard_routes.test_cbr_worksheet_goals import (
    DEBT, _run, workbook,
)

series = [s for d in catalog_snapshot().domains.domains.values()
          for s in d.series.values()]
assert len(series) == 98
for command, count in (("align", 97), ("standardise", 42)):
    assert sum("command.observations." + command in s.commands
               for s in series) == count
print(Counter((s.statistical_service,
               getattr(getattr(s.commands.get("command.observations.align"),
                               "method", None), "locator", None))
              for s in series))

def selection_check(native, evaluate):
    full = evaluate(native)["dataset"]
    assert len(full.properties) == 8
    count = 0
    for size in range(1, 9):
        for selected in combinations(full.properties, size):
            part = evaluate(native, selected, full=False)["dataset"]
            assert set(selected).issubset(part.additions)
            assert all(v == full.additions[k] for k, v in part.additions.items())
            assert evaluate(part)["dataset"].identity == full.identity
            count += 1
    assert count == 255
    return full

register = _sme()
register_full = selection_check(register, registers.evaluate)
with TemporaryDirectory() as tmp, DataSpace.open(Path(tmp), mode="offline") as space:
    (debt,), _ = _run(space, workbook(), tables=(DEBT,), retain=())
    debt_full = selection_check(debt, sheets.evaluate)
```

For the resolver test, continue in the same interpreter. This intervention is local to the test process and the changed reference is synthetic. The printed fields include whether the retained and newly evaluated identities agree. The observed outputs were `True` for FNS and `False` for CBR.

```python
from dataclasses import replace
from unittest.mock import patch
from stratbox.shared.reference.geography import _regional_match

original = _regional_match.resolve_region

def unresolved(*args, **kwargs):
    return replace(original(*args, **kwargs), row_id=None,
                   status="perimeter_required")

for owner, evaluator, raw, prior in (
    (_regional_match, registers.evaluate, register, register_full),
    (sheets, sheets.evaluate, debt, debt_full),
):
    sheets._territory.cache_clear()
    try:
        with patch.object(owner, "resolve_region", side_effect=unresolved) as spy, \
             patch.object(registers, "_reference", return_value="b" * 64):
            warm = evaluator(prior)["dataset"]
            warm_calls = spy.call_count
            clean = evaluator(raw)["dataset"]
            old = {r.property_id: r.identity for r in prior.receipts}
            changed = [r.property_id for r in warm.receipts
                       if old[r.property_id] != r.identity]
            print(warm_calls, spy.call_count - warm_calls, changed,
                  warm.additions["comparable"], clean.additions["comparable"],
                  warm.identity == clean.identity)
    finally:
        sheets._territory.cache_clear()
```

### 14.4 Reproduce the data checks without assuming that the archive is static

For a set of input files, compute the lowercase SHA-256 hex of each file, sort those strings, concatenate with no separator and hash the ASCII result with SHA-256. The set digests below identify the bytes tested. The case definitions supply the roles and dates separately. A sorted digest alone cannot detect two files exchanged between roles. Record and validate their individual coordinates too.

| ID | Selection and procedure | Input check |
|---|---|---|
| H1 | All 125 SME regional CSV issues in Section 6, profile R4. Run `read_wide` for M04, then `evaluate`. Read CSV independently and sum the six size and legal-form components. | `27454f7b6511540467c0341762da0fd848ad4381e6d7c8d74dffb4794f3372f6` |
| H2 | All 179 legal-entity CSV issues, profile R2. Select the intersection of Y1–Y3 with `common.bindings.columns`, then read and evaluate. Compare rejected dates to rows with repeated code 29. | `817ac428d655795c0f1cfec0d5c194ae931ae5ee41c179b55569410a097cf6b4` |
| H3 | Five CBR originals in Section 7. Select `debt.rub`, `issued.rub` and three `balance.rub` roles. Use `books.request` with material bytes and empty retention, end 31 October for C02 and 1 November 2026 for the stocks. | `bc0484bff897b083b1b25ca59f0b065db8fa5fcaeb0057654a15b3e6135d1135` |
| H4 | Nine budget originals, annexes 3, 8 and 6, annual, quarterly and monthly. Run `workbook_decode` and the Minfin records service with issue `2026-12-23`. Align, encode, decode and compare the nine fields in Section 9. | `3c8e7b1fd61ed6623f4b9ae6d4d6e37ee7c2d294235bc1570edd961fb0e869a0` |
| H5 | 27 population CSV tables. Bulletin regional stocks 2012–2024, operational 2020–2025, means 2017–2023 and the 2024 bulletin municipal table. Run `compact.identify` and `compact.align` by role. | `c6d73abc60f727fdf5aea8c36b1db9d4c8c3f3ec85b2c07e08b45e047dc3eb0e` |

For H3 the individual workbook digest prefixes in order C01, C02, F05, F06, F07 are `8890596dc1aa`, `3e02e731d79f`, `f4cb9f62c645`, `9485e1696606` and `39e506ae4c4b`. For H5 the two original 2024 workbook prefixes used for the additional extraction check are `25f020e9a466` and `6af1b4c3687e`. These prefixes are locators for the sample. Use complete digests for verification in a retained system.

The following independent test accepts three paths to the F05, F06 and F07 originals in that order. Run `python - F05 F06 F07` with the respective local paths substituted and this code on standard input. It selects the RUB tab by its exact printed title. The tab title and national row label are encoded as Unicode escapes. It verifies the national row and the uniqueness of the time axis before testing the proposed equality.

```python
import sys
from collections import Counter
from datetime import datetime
from openpyxl import load_workbook

def national(path):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        title = "\u0432 \u0440\u0443\u0431\u043b\u044f\u0445"
        _, dates, row = list(book[title].iter_rows(max_row=3, values_only=True))
        country = ("\u0420\u041e\u0421\u0421\u0418\u0419\u0421\u041a\u0410\u042f "
                   "\u0424\u0415\u0414\u0415\u0420\u0410\u0426\u0418\u042f")
        assert row[0] == country and len(set(dates[1:])) == len(dates) - 1
        return dict(zip(dates[1:], row[1:], strict=True))
    finally:
        book.close()

a, b, c = map(national, sys.argv[1:])
dates = sorted(a.keys() & b.keys() & c.keys(),
               key=lambda d: datetime.strptime(d, "%d.%m.%Y"))
diff = {d: a[d] - b[d] - c[d] for d in dates}
print(len(dates), dates[0], dates[-1], Counter(diff.values()))
assert sum(abs(x) > 1.5 for x in diff.values()) == 34
assert diff["01.11.2026"] == 37
```

For the workbook experiment, pass the two dated CSV records from H1 and H2 with digests starting `e4577b98d109` and `29ef507fc2da` to `sdk.economic_marts.pin_records` under `regional-archive.v1`. Assign the dates specified in Section 11. Invoke `build_marts` with `scenario="both"` and `scenario="macro"` on the same pin. Compare the entire monthly sheet in value mode, the audit keys and the regional observation evidence. Inspect both source row numbers with a plain CSV reader. No external publication is involved.

For the density experiment, the service network input begins `c4ce3625e6ad` and the regional bulletin record begins `350e3e3a4a39`. For the Tula row only, map each populated office category to its exact source heading, preserve the count, token and row/column evidence, use the published territory namespace, territorial perimeter, as-of day and unit multiplier one. Pair with the total observation from the bulletin region reader, the source digests and ordinals. Apply the single changes in O4–O9 separately. This explicit adapter is the limit on the public-route claim.

For the matrix and mapping experiments use `test_captioned_matrices.report` for each recognised identity, `synthetic_kep2_bytes` and the operational `test_population_records.january` case. The controlled direct Frank RG sequence is physical evidence, `_tables_extract`, `_tables_interpret` and `_tables_align` from the domain fixtures. For the paired public calls use the two cases in Section 10 with and without explicit `table_rules` from `statistics.resolve`. For the SORS diagnosis use `small_complete_bundle` and `execute_model_methods` as in F10. Run `validate_content` on the original bundle before and after the calculation and on the result's bundle. Compare each grid and `grid_metadata` separately.

## 15. Decisions for consolidation

### 15.1 Preserve these findings

| ID | Conclusion ready to preserve with its scope | Evidence and destination |
|---|---|---|
| C1 | Keep occurrence, native identity, interpretation and use distinct. A changed source locator can accompany a stable native key. | Two register and worksheet edits, repeated-code counterexample. Science and Current HOW. |
| C2 | A comparison date, a source date, an interval, a knowledge time and a display label answer different questions. | Registers, C01 versus C02, fiscal headings and channel chronology. Science and Current HOW. |
| C3 | Reuse a common mechanism for requested properties, exact transformations, dependency evidence and negative decisions. Keep method-specific meaning with the family. | Equal eight-property graphs and different predicates. Architecture and Target HOW subject to acceptance. |
| C4 | Scope-specific qualification can support a native view while a numerical inference remains blocked. | W2, municipal restrictions, native surveys and conditional components. Candidate Target WHAT. |
| C5 | Compatibility is a decision about named operands, operation, period and coverage. Individual row flags are only possible inputs to that decision. | F05–F07, fiscal accumulation, density and continuity. Science and candidate Target WHAT. |
| C6 | Require evidence for each guarantee that survives storage. Exact amount, blank reason, source membership and bound attainment are independently testable. | Fiscal replay, heading annotations, SORS and retained groups. Current HOW and selected low-level contracts. |
| C7 | The same decision should be explainable through direct records and an optional integrated slice. | Controlled density fixture and actual direct comparison limits. Architecture and route acceptance examples. |

### 15.2 Priority corrections and their acceptance tests

These are proposed changes in order of evidential risk. They have not been implemented by this research.

| ID | Proposal | Concrete acceptance test |
|---|---|---|
| P01 | Make geography and local mapping editions explicit in CBR receipts and lookup caches. | Change a matched and a previously unmatched subject. Reuse, fresh evaluation and restart agree for each edition. Earlier pinned views remain reproducible. |
| P02 | Reconcile source qualification with verified worksheet origin and generated matrix rules. | A verified worksheet reaches the requested public operation. A false digest fails. Recognised, supplied and reviewed matrices expose their exact rights. |
| P03 | Retain both FNS code-29 occurrences with qualified native perimeters. | Read the 43 affected issues in both orders, inspect 29 and 83 explicitly, preserve selected field values and block an overlapping total. |
| P04 | Specify the fiscal projection's loss policy and preserve state when promised. | Read an originally missing and an originally blank cell after standalone transfer. Distinguish both or refuse that claim explicitly. |
| P05 | Separate the admitted source bundle from added reconstruction bindings. | Validate both original and derived evidence on the small solver case, then repeat against the reviewed publisher shape. Reject a changed binding. |
| P06 | Let consumers request properties and receive a decision on unsupported requirements. | A fiscal territory request returns a scoped answer. A native-geography guard cannot silently meet an unrelated target namespace. |
| P07 | Provide a qualified population adapter for office density. | Both representations give the same number and retain channel, perimeter and parent evidence. Means, mixed vintages and an incompatible perimeter still fail. |
| P08 | Distinguish numeric eligibility, presentation completeness and published coverage. | Changing language leaves numerical claims stable. Removing an expected national indicator changes coverage even if every returned row is valid. |

### 15.3 Open questions with decision consequences

| ID | Unresolved choice | Why it matters | Next discriminating evidence |
|---|---|---|---|
| O10 | Does the national escrow difference reflect coverage, compilation or revision timing? | A strict identity could reject valid published data. A substitution would change reported history. | Matched vintages and dated component definitions around February 2024, national and component reconciliation |
| O11 | Which legal-register definitions and territorial perimeters support bridges across the early layouts? | A native series can be retained immediately. A continuous national or regional trend requires more. | Original captions, dated guidance and parallel totals around each suspected change |
| O12 | Should a recognised user matrix permit native analysis before review? | Determines what can be done without a manual table declaration and which outputs require review | One independently checked example per layout, ambiguous look-alikes and a declared use policy |
| O13 | Which compact profiles must support independent investigation of missingness? | Dictates whether to retain a state map, a richer native representation or a restricted amount-only view | Named consumer requirements and blind readback of all supported status pairs |
| O14 | How narrowly can a change be isolated without losing a group or coupled constraint? | Determines the real benefit of subset caching and the danger of stale decisions | Warm versus clean comparison under mutations, including new competitors, missing members and a changed model constraint |

The strongest common rule is now testable. **Ask what can be established about a particular occurrence, then ask what the requested operation may conclude from the selected occurrences together.** Scientific explanations should keep the counterexamples. Current behaviour should keep its exact route and edition boundaries. A future requirement should state the user-visible permission, refusal or limitation. Detailed design is useful where it fixes a genuine ambiguity, especially the dependency receipt, comparison predicate, native coordinate or loss contract.

For the next analysis of calculations, the input boundary is clear. A derived result needs its parents, operation, applicability, evidence of relationships, precision and construction status. For the later analysis of products, the boundary is the declared expected set, visible gaps and the surviving route back to the chosen occurrences. Either investigation can proceed while the historical crosswalk and escrow reconciliation remain open.

## 16. External evidence

| ID | Source and specific contribution | Limit of the inference |
|---|---|---|
| E1 | [Eurostat, SDMX explained](https://ec.europa.eu/eurostat/en/web/sdmx-infospace/sdmx-explained) distinguishes identifying dimensions, measures, attributes and reference metadata including quality and methodology. It describes definitions and code lists that give these concepts structure. | Supports the distinctions in Section 3. It prescribes no particular Stratbox storage format. |
| E2 | [SDMX guidelines for data structure definitions, page 41](https://sdmx.org/wp-content/uploads/SDMX_Guidelines_for_DSDs_1.0.pdf#page=41) explain why a multiplier can be essential to interpretation even when it adds nothing to a key, and why attributes can be attached at different levels. | Supports explicit scale and scoped inheritance. Whether a field participates in identity depends on the population of observations. |
| E3 | [Bank of Russia, methodological comments on the tables](https://www.cbr.ru/statistics/pdko/sors/summary_methodology/) distinguish monthly issuance, outstanding debt, counts of borrowers and counts of loans or tranches. The notes date the exclusion of household escrow balances to 1 July 2019 for the specified series and describe the separate escrow population. | Supports distinctions between stocks, flows and populations. It does not explain the measured national residual or warrant correction of any cell. |
| E4 | [Bank of Russia, funds placed and raised](https://www.cbr.ru/statistics/bank_sector/sors/) lists separate household series including and excluding escrow and a distinct escrow publication. | Establishes the distinct publisher roles used in the subtraction experiment. The observed amounts came from the archived workbooks. |
| E5 | [Federal Tax Service, SME register questions and answers](https://rmsp.nalog.ru/search.html/qa.html) states the monthly tenth-day publication schedule. [The register statistics](https://rmsp.nalog.ru/statistics.html?level=2) separate legal entities and individual entrepreneurs and display size categories. | Supports the source cadence and category distinctions. The following-first comparison rule and the report label are local conventions. |
