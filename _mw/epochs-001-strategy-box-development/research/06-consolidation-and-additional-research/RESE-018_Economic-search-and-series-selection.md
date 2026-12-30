# Finding an economic series and keeping the choice

**RESE-018 · 30 December 2026 · Strategy Box**
Economic discovery, Russian and English queries, statistical meaning, coverage, retained selections and client responsibilities

**Recommendation for review.** Let an economist ask for lending to companies in Q2, choose the amount and the borrower group, select a region and see the evidence for the quarter. Give the shortest route to a qualified observation. When the source publishes cumulative amounts of 100 in March and 260 in June, show **160 for April through June** and let the reader open both inputs. Choosing the June cell because its heading says Q2 would give 260. Restricting the input search to April through June returned **zero rows** in a local test with both operands present.

**Finding.** Search can suggest what a person means. The economic definition, the selected source variants and the edition used for a particular claim need independent checks. On 24 reserved positive tasks a local prototype found an acceptable candidate in the first three on 22, compared with 6 for the current Russian search. A simulated shortcut that trusted a single returned concept still made 5 wrong choices in 16 attempts. This study reports implementation checks, local experiments and a proposed design. It establishes neither user performance nor an adopted product contract.

## Contents

1. **The first useful answer.** Follow a quarterly question and see what must remain open.
2. **Where the current routes lead.** Compare metric, source, calculation, action and desktop discovery.
3. **Exploring an unfamiliar topic.** Start from an industry, issuer, chart or available slice.
4. **How a candidate becomes a selection.** Resolve words, near matches, economic alternatives and missing detail.
5. **What the search comparison measured.** Compare six local routes, including their misleading successes.
6. **What a card can promise.** Make coverage, cost, evidence and access visible together.
7. **How a quarter reaches a note.** Reproduce the two releases across direct inputs, records and Universe.
8. **What survives a catalogue change.** Test pairs, favourites, saved questions and issued evidence.
9. **One request across clients.** Identify the owner of each choice and the limits of automation.
10. **A reproducible search trial.** Rebuild the tasks, rankings and error counts from the public core.
11. **A reproducible selection trial.** Rebuild the observations, snapshots and independent checks.
12. **What to adopt first.** Set decision conditions, human checks and the handoff to design.
13. **External evidence.** Locate the specific publisher and interface claims.

## 1. The first useful answer

### 1.1 Ask for the result in economic terms

A researcher opens an existing comparison of regions A and B. The heading supplies the year, the two territories and the unit of display. The researcher types the Russian equivalent of “issuance to companies for the quarter”. The system can carry those visible filters forward and still needs to know what was issued, whom the figures include and how to obtain the quarter. With a saved, compatible comparison, the path can be as short as **open Q2 → inspect the basis → use the result**. On a first visit, make the differences that could change the answer visible before using it.

| ID | Reader's decision | What a useful application would show |
|---|---|---|
| Q1 | Choose the economic quantity | Amount of new loans, number of new loans, number of borrowers and outstanding debt have separate entries. “Billion RUB” rules out a count. |
| Q2 | Confirm the population and currency | Companies alone in the worked example. All currencies on a stated RUB reporting basis. A source covering companies **and** individual entrepreneurs needs separate acceptance. |
| Q3 | Inspect the route to Q2 | Prefer an eligible exact reported interval when the requested source and method allow it. Otherwise show three disjoint months or the two cumulative closes, the conversion and missing requirements. |
| Q4 | Compare A with B | Morning values 160 and 150. Selecting either opens the source positions, actual coverage, method and release. A separate country observation gives 500. |
| Q5 | Keep a claim | Save the result, statement and their supporting selection together. A later update can offer a comparison. Opening the note still shows the historical figures. |

The choice of Q2, a chart inherited from another workbook and the latest available edition are three separate facts. A user who already has the two comparable observations can call the calculation directly. A user with a published quarterly record can quote it directly. A user asking what a colleague saw a month ago needs retained evidence. Requiring all three users to prepare a database would add work without resolving the population question.

### 1.2 Give the question a stopping point

**Supported by the trials.** A title hit cannot establish a unique series. A valid input period can start outside the requested output period. Two independently valid filters can select an unintended combination. A revised result can have the same displayed endpoint. Each failure has a concrete witness below.

**Proposed policy.** Rank descriptions for convenience. Allow an exact, previously confirmed binding to proceed through a fresh eligibility check. Ask about material ambiguities before calculation. Keep a revision-specific selection for a cited result. The owner still needs to decide which definitions are interchangeable for which uses, how long evidence will be retained, when an estimate requires confirmation and which defaults may travel between workspaces.

**Evidence conventions.** “Inspected” refers to current source or declarations. “Ran” means new local execution. “Earlier” marks a prior research result. “Fixture” denotes invented inputs. “Prototype” denotes temporary experimental logic. Screens, follow-up actions and interfaces marked “proposed” are design examples. No participant was observed.

## 2. Where the current routes lead

### 2.1 The implementation offers several distinct populations

**Inspection and local runs, 30 December 2026.** The core at `bfbdbed42082d1916ea52bad9930103cae0e6f59` reported `26.1229.1437`. The Windows application at `4348d8f3e23bd2c2787feda81d4edade282a8b6a` declared application `0.2.1` and required core `26.1221.2053` with HTTP, dataframe and Excel extras. The client probes actually imported `26.1229.1437` from the core checkout. They exercise this mixed source configuration under Linux. They cannot qualify the declared dependency combination or Windows packaging.

| ID | Entry and current owner | Observed population or behaviour | First unsupported inference |
|---|---|---|---|
| C1 | `StrategyBox.metrics.list(language="ru")` and `Metrics.search` in `src/stratbox/sdk/metrics.py` | 711 distinct (series, code) bindings, 382 indicator IDs and 54 series. Only 265 distinct short codes. | A short code identifies one source. |
| C2 | Statistical projection in the same catalogue snapshot | 385 indicators and 713 members. The projection includes concepts outside the enumerated bindings. | Every concept has a searchable source member. |
| C3 | `box.sources.page` and the domain catalogue | 98 sources on an empty query. `new_loans` returned eight sources and zero metric hits. | An identifier match proves an observation exists for the requested period. |
| C4 | `box.discover` | 192 actions on an empty query. Neither the Russian quarterly phrase nor `new_loans` returned an action. | The absence of that text rules out a calculation. |
| C5 | `stratbox.sdk.analytical.cbr_workbooks.catalog` and the domain calculation specifications | Ten books list `issued.total` as an ordinary role. A substring search for that code returns twelve bindings, including district codes. Calculated roles are separate. | A workbook role, search hit and calculated quantity are interchangeable. |
| C6 | Windows operation and scenario registries, Qt atomic panel and operation form | Four selectable atomic scenarios in three groups, including diagnostics. The local execution adapter enumerated eight analytical tasks and 192 actions. | All tasks or all metrics are selectable from these four entries. |

The three indicator IDs in C2 outside C1 were `cbr.project_finance.escrow_balance`, `cbr.project_finance.active_contracts` and `cbr.credit.overdue_share`. The first two have survey field definitions. The third is a calculated share. A system that indexed only the titles returned by C1 could improve language matching indefinitely and still omit all three. This is a **coverage problem in the catalogue itself**.

### 2.2 Four wording changes reproduced in the current core

**Local run.** Each row below uses `box.metrics.search(text, language="ru")` on the same default snapshot. Section 10 supplies a reversible character encoding for the original inputs. The English descriptions here explain what changed. The numbers count bindings, before any grouping or issue lookup.

| ID | First expression | Hits | Second expression | Hits | Interpretation |
|---|---|---:|---|---:|---|
| R1 | Volume of loans issued, ordinary e, L1 | 0 | Same phrase with the two dots, E1 | 41 | A spelling difference hides one monetary concept across 15 series. |
| R2 | Escrow accounts in the nominative, L2 | 0 | Inflected “on escrow accounts”, `sCetah wskrou` | 4 | All four describe household escrow funds in two sources. They say nothing about the number of accounts. |
| R3 | Household deposits, L3 | 0 | Deposits and other funds of individuals, E3 | 9 | The longer title broadens the object. A suggestion must show that distinction. |
| R4 | Issuance for the quarter, M1 | 0 | Loans issued, inflected fragment M2 | 57 | 41 amounts and 16 counts across 18 series. The first three were amount variants of one activity workbook. |

The 16 counts span six series. Some series contribute both an amount and a count, so adding 15 and 6 overstates the 18 distinct series. A search for the Russian equivalent of “loan portfolio” yielded 101 bindings, split into 47 ordinary, 47 overdue and seven including acquired rights. The oil and gas revenue stem returned six oil and gas and six **non-oil and gas** results. Searching the full Russian title of each of the six oil and gas concepts still returned two matches in every case. Text similarity can improve while the selected economic meaning reverses.

**Mechanism, inspected.** Search strips outer whitespace, case-folds and checks service synonyms and substrings in concept IDs, member codes, titles, short titles and aliases. It walks the registered services in catalogue order. The language option affects the searched titles. The English `loans issued` returned zero with Russian titles and 57 with language omitted. Service synonyms can still cross that boundary. `corporate microenterprises` resolved to `M04` even with Russian selected. A replacement index that drops these synonyms loses useful behaviour.

`resolve` requires an exact recognized term, full dimension equality when supplied, uniqueness and allowed use. Resolving `issued.total` alone raised `statistics.ambiguous_binding`. Supplying only `population=corporate` for `cbr.credit.issuance` raised `statistics.unknown_indicator`. Supplying the full dimensions of the regional total succeeded. A missing partial match here does not establish an absent statistic. A user-facing filter needs its own narrowing step.

### 2.3 A regional question can start on the wrong table

The corporate activity family `corp_new_loans_a` has total, rouble and foreign-currency variants. Its history concerns published activity categories. The regional route `corp_new_loans_subj` is a separate rolling series with a territory axis. Its declared population includes individual entrepreneurs. The shorter generic dimension `corporate` alone loses that warning. The regional SME series `sme_new_loans_subj_f` includes entrepreneurs within SMEs. `sme_new_loans_subj_i` isolates that subset. Adding them double-counts the subset. The issuer also distinguishes volumes, debt, counts, regional and activity presentations [S1].

| ID | Tested selection | Current observation | Consequence for design |
|---|---|---|---|
| R5 | Resolve the regional corporate total at 1 July 2026 | The returned field plan listed `issued.total`, a sheet check and no gaps. | That supplied issue date produced a plan. The call read no issue. |
| R6 | Explain the regional corporate total and the SME rouble member at aligned 30 June 2026 | Two targets and exactly the requested members. Both had `issue=None` and `calendar_unavailable`. | Automatic date resolution and an explicit field plan answer different questions. Offer issue inspection. |
| R7 | Describe registered micro legal entities | For 10 November 2026, `M04` uses one value field plus three control fields. The dated register test also checks a change of physical column for `Y2`. | A single measure can require several fields and a date-specific layout. |
| R8 | Search all metrics, then inspect `box._session` | The session remained absent after these discovery probes. | Metadata can support an inexpensive local first step. Separately authorize file reads. |

### 2.4 What was actually selectable in the application

**Local run.** A temporary workspace, the ordinary operation registry, scenario registry, `AtomicScenariosPanel` and `OperationFormPanel` were instantiated with the offscreen Qt platform. Selecting each leaf by scenario identity emitted the corresponding signal in 4/4 cases. The source collector accepted source IDs as text. Escrow history exposed dates, issues, a region text field, format, partial delivery, refresh and offline inputs. The regional workbook form exposed an input root, dates, geography text and partial delivery. Diagnostics had no such parameters. Entering `Region A, Region B` survived form collection as a string. That tests input collection only.

The registry carries an escrow search alias. The inspected scenario tree lists titled scenarios. The alias does not turn it into a metric resolver. The execution client's action and task pages each returned three items with next offset 3 when asked for a limit of three. No metric chooser appeared in the tested controls. The forecast editor and workspace browser perform other jobs. This finding is limited to the inspected entry routes.

Earlier RESE-004's separation of statistical properties is supported by R5–R7. RESE-009's competing entry points persist, with 192 actions here versus its earlier 186. RESE-016's proposal to retain an investigative question needs three distinct kinds of persistence, tested in section 8. RESE-017's distinction between meaning and execution survives the quarter trial, with a new constraint on how to plan the input dates. These are findings for review, with no change to the maintained design.

## 3. Exploring an unfamiliar topic

### 3.1 Five entrances to the same decision

Consider “What regional data do we have on lending to the agro-industrial complex?” The person knows neither the series code nor whether the desired quantity is directly published. Discovery succeeds if the person can identify relevant neighbours and the next meaningful restriction. Requiring a unique series immediately would penalize exploration.

| ID | Entry | First useful move for the same question | Preparation and risk | When to lead with it |
|---|---|---|---|---|
| I1 | Issuer catalogue | Open banking statistics → credit → regional industries. Inspect the publisher table and method. | Existing source inventory is cheap. Its names omit analytical groupings. | The reader knows the publisher, needs a citation or wants the original table. |
| I2 | Economic topics | Lending → businesses → industry groups → agro-industrial complex (APK). Compare issuance, balance and overdue debt. | Requires maintained topic membership and effective dates. A popular heading can hide an alternative industry definition. | The question is open. Multiple parents can lead to the same entry. |
| I3 | Search | Enter the phrase and inspect matches, inferred terms and unresolved constraints. | Lowest entry effort for familiar words. A language change or omitted scope can change the ranking. | The reader can name at least one discriminating attribute. |
| I4 | Workbook cell or chart | Open the exact cell definition, country or region, period and evidence. Offer related measures. | Requires a retained correspondence between product position and meaning. An arbitrary file may supply only headings. | The reader asks why an existing number changed or wants the adjacent measure. |
| I5 | Territory and time | Fix a region and quarter, then show observed, calculable, partial and uninspected routes. | Requires a dated coverage index or a deliberate probe. A simple start and end date hide holes. | A fixed comparison window matters more than the publisher. |

**Recommendation.** Keep one catalogue with several entry views. Let a topic link to a source, an economic concept, a named calculation or a released book by an explicit relationship. Cross-links are cheap to change. Rebuilding the series identity every time an editor moves a topic is expensive and unsafe. Make unclassified sources discoverable by issuer while economic review is pending. A small installation can start with one search field, a curated topic list and a link back from a result.

### 3.2 A discovery screen for an unfamiliar subject

**Proposed desktop view, English rendering of the Russian task.** This is a mock-up. No live coverage figures are implied.

| Area | Explore data · Lending › Businesses › Industry groups |
|---|---|
| Question | **What is available for regional APK lending?** · Browse related measures |
| Context | Territory **A** · Q2 **2026** · all eligible publishers · territorial definition still to confirm |
| Term recognized | **APK** · calculated industry grouping · inspect the included activities · also see agriculture alone |
| New lending | **Amount issued** · flow over an interval · see monthly inputs and currency options · check three months |
| Outstanding loans | **Debt at close** · stock · choose an effective date · inspect source dates |
| Credit quality | **Overdue debt** · stock · see parent portfolio · shares require a compatible denominator |
| Other routes | Source tables by published activity · regional summary book · compare another definition |
| Coverage | Definitions loaded · no issue inspected in this workspace · check A only or widen the selection |
| Next actions | Compare definitions · inspect inputs · save question · open an existing eligible result |

The user can choose the stock and ask for the last available close without excluding the flow from related results. Choosing issuance keeps April through June on the screen. A move to overdue share requests a denominator check. Choosing the national row retrieves the published country result only where the route provides it. A partial set of regions cannot provide that total.

**Local run.** Neither Russian APK nor ASCII `apk` returned a metric. The domain exposes `issuance_apk` and `debt_apk`. The workbook catalogue lists three APK issuance roles under `issuance_0104a` and six APK debt and overdue roles under `debt_0105a`. This gives a concrete way to index calculations without manufacturing ordinary source observations. The broad language prototype actually offered general loan amounts and counts for the longer regional APK phrase. Its topic match had dropped the industry. The screen above requires an explicit link to the calculation owner.

### 3.3 A method label that changes what must be read

**Inspection and local run.** The domain's `industry_formulas` groups four published categories for the current APK calculation. In English shorthand they are the combined agriculture, hunting and forestry category, food, beverages and tobacco manufacturing, agricultural and forestry machinery manufacturing, and wood products. They are a particular analytical grouping. A reader looking for the primary agriculture industry alone should be able to reject this definition. The source's classifications and the derived grouping need separate labels.

`fields_for("apk", use="arithmetic")` returned four fields. With `use="regional"` it returned five. The additional agriculture, hunting and services field has coefficient zero in this expression and a control function for the decomposition. Four inputs of 10 yield 40 under the arithmetic rule. The native test verifies that case without the fifth field. The regional read plan still needs its control. Omitting an industry, changing scale or substituting an SME perimeter can defeat qualification even when the visible sum looks plausible. The accepted-input tests also showed that an invocation can finish with an incomplete dataset and an unknown derivation assessment.

Expose both **what contributes to the number** and **what must be checked to use it**. Make the same distinction for a fiscal balance, a share and a register total. An optimizer may reuse a control already verified on the same evidence. Removing it merely because its coefficient is zero changes the promised use.

### 3.4 What should occupy one result

| ID | Object | Identity a reader needs | Open action and separation rule |
|---|---|---|---|
| O1 | Economic concept | Quantity, counted object, population, time law and definition | Browse comparable variants. A count and an amount always occupy separate entries. |
| O2 | Publisher series and member | Issuer, source, table or variant, stable dimension values, definition and applicable period | Inspect native meaning and coverage. Keep the matched variant visible inside its group. |
| O3 | Observation | Occurrence, coordinate, interval or instant, status, unit, value and evidence locator | Quote the value or inspect a gap. A correction produces another assertion. |
| O4 | Derived indicator | Named rule, reference contents, eligible input roles, controls and output definition | Inspect the formula and dependencies before selecting a period. Label derived values. |
| O5 | Workbook or chart | Product edition, representation, sheet or chart context and mapped observation or result | Open the requested view. Move to O2–O4 only through a proven mapping. |

Group variants under an expandable heading when doing so helps the reader compare the same quantity. Keep competing populations, methods, sources and accumulation bases visible as alternatives. A group never inherits automatic permission to substitute its members. Show how many **visible variants** a group contains separately from the number of verified periods. A multi-intent query should diversify headings and offer a way to see the individual bindings. A result list of three variants of the same workbook can otherwise crowd out the entire count concept.

**Fictional collision.** Issuer North and issuer Coast both publish “Business lending”. North measures new contracts by borrower location including sole proprietors. Coast measures outstanding principal by branch location for incorporated borrowers. A shared topic is useful. A common time series or one joined map is indefensible. If Coast also supplies a fully comparable flow, show a second source inside the flow card, expose its evidence, and require a declared source preference or an explicit selection. Even two equal values do not settle which one the note cited.

## 4. How a candidate becomes a selection

### 4.1 Keep explicit requirements distinct from suggestions

**Proposed method.** Preserve the original query. Parse a separate comparison form using Unicode normalization, case folding, controlled spacing, spelling variants and language-aware tokens. Rank an exact scoped ID or reviewed name highly. Keep exact, alias, inflected, translated, approximate and topic matches distinguishable. Use folded e and dotted e to find candidates while retaining the original spelling, publisher code and original title. Do not apply a text transform to a stored identifier.

| ID | Phrase or clue | Useful interpretation | What still requires evidence or a choice |
|---|---|---|---|
| V1 | Russian forms of “account” and “accounts” with escrow | Retrieve both household funding and the project survey, plus a separate count route if offered. | Amount or number, population, open or closed accounts, reporting basis. |
| V2 | Household deposits | Suggest the broader household funds category and explain its extra content. | Deposits alone may be unavailable. Inclusion of escrow is a separate choice. |
| V3 | SME, individual entrepreneur, APK, industry classification code | Expand within a domain, with owner, language, incidence dates and conflicts. | A subset, a whole population and a constructed grouping can share keywords. |
| V4 | “In billions of roubles” | Display scale and currency for an amount. | Reporting a total in RUB and selecting RUB-denominated contracts give different answers. |
| V5 | “Loans issued”, “number”, “borrowers” | Show the amount and count candidates. Count loans and people separately. | One borrower can take several loans. A literal English title match can hide the count. |
| V6 | Renamed industry or series | Link the earlier name to the interval in which it was used. Keep the relationship and its authority. | Continuation, split, merger and redefinition have different migration rules. A shared name cannot prove any one of them. |
| V7 | “World”, “domestic”, “in A” | Separate issuer group and country from measured territory, entity residence, place of registration and region of booking. | A foreign publisher can measure the domestic economy. A national table can describe foreign borrowers. |
| V8 | “Excluding”, “only”, a negative prefix, “including”, “all” | Preserve scope and polarity as binding constraints. Match whole economic terms before substring expansion. | If exclusion is unsupported, show the broader neighbour explicitly and block substitution. |

**A compact decision trace for the earlier question.** Suppose a user types “amount issued to legal entities excluding sole proprietors, in billions of roubles”. Bind amount, flow and display scale as explicit. Retain the exclusion as a separate predicate. A candidate with the population “legal entities and sole proprietors” fails that predicate. If the catalogue has no verified narrower series, the trace should end with “broader source only”. The user may inspect it, deliberately amend the question or leave it unanswered. Removing the exclusion because the issuer uses an inclusive label would answer a different question.

A small dictionary entry needs the phrase, language, applicable domain, target relationship, valid dates, positive and negative examples and review responsibility. “Also known as”, “broader than”, “related calculation” and “formerly called” have different consequences. If two reviewers cannot agree whether the scope is equivalent, keep a related result and ask. Store both the accepted concept and the source description at the time of selection.

### 4.2 Ask the smallest question that can reverse the result

**Proposed dialogue 1, analyst starting in an existing regional comparison.**

> **Analyst** — Issuance to companies for Q2.
>
> **Application** — The comparison is for A and B in 2026. Do you want the amount loaned or the number of loans?
>
> **Analyst** — Amount, billions of roubles. Companies alone.
>
> **Application** — The regional publisher table also includes individual entrepreneurs. The retained example covers companies alone. Keep that example and show all currencies in RUB, or inspect a different population?
>
> **Analyst** — Keep the example and all currencies.
>
> **Application** — A is 160 and B is 150 using the 09:00 release. The June figure for A is 260 since January. Open the two inputs or attach the comparison to the note.

If an eligible direct quarter is already selected, show its native interval and skip the method question. If two admissible methods give different answers, show both and the reason for the difference before choosing. A difference within an agreed rounding tolerance may justify a comparison. It does not erase the selected source.

**Proposed dialogue 2, a new question with no prior basis.**

> **Analyst** — Show the lending rate in my region.
>
> **Application** — Do you want the rate agreed on new operations during the month or the rate on the existing portfolio?
>
> **Analyst** — Existing portfolio, all firms.
>
> **Application** — The local weighted-rate candidates concern mortgage lending. No matching corporate portfolio rate has been established here. You can inspect source coverage, change the scope or save the unanswered question.

For a numerical counterexample, assume 90 of old principal at 8% and 10 of new principal at 14%, with identical terms for averaging and no repayments. The closing weighted rate is 8.6%, the new-business rate is 14%. Both can be described as a lending rate. The example uses its own weights. The distinction between rate populations also occurs in published statistics [S2]. No foreign method is being assigned to a domestic series.

### 4.3 Turn interpretation into a checkable operation

Use the following order when a person asks to **use** a candidate. Browsing may stop after any step.

1. Form a visible candidate population before expanding aliases or computing counts. Keep unmatched terms and their source spans. An unknown qualifier can matter more than the recognized nouns.
2. Identify the object type and desired use. Distinguish a source quotation, a comparable fact, an analysis, a preview and an issued citation.
3. Apply explicit requirements to the joined alternatives. For every material field retain one of explicit, inherited and shown, inferred for review, unresolved or contradicted. A low score can hide a correct alternative. A high score cannot repair a contradiction.
4. Ask about the discriminating axis. Prefer a question that separates live alternatives and changes either the meaning or allowed action. Offer “show both” and “leave unresolved”. If only one incompatible result remains, explain the missing condition.
5. Check the actual reference periods, geography, unit, basis, source occurrence and usable method. Build a preview of the selected inputs, dependent controls, cost and retained evidence. Separate “matches the words” from “ready for this use”.
6. Bind the confirmed selection. If a changed answer would change that preview, invalidate the old confirmation. Preserve the draft or original claim.

A visible year and territory from a chart are reasonable suggestions. A hidden default that changes whether individual entrepreneurs are included, which vintage supplies a figure, or whether the rate covers old contracts is a potential change of conclusion. For exact, compatible, visible choices the application can omit redundant prompts. For free exploration, side-by-side alternatives are often more useful than a blocking question.

## 5. What the search comparison measured

### 5.1 A frozen task set and a deliberately strict shortcut test

**Local run.** Before comparing the variants I fixed 70 authored tasks in seven groups of ten, including acceptable targets, disallowed substitutions and required questions. The first six in each group formed the development set. The last four were held out of scoring until the rules were fixed. These were authored together by one investigator. The reserve is a check on tuning, without independent authorship, random sampling or blinding. The eight specified wording probes were also run separately. No production query log, behavioural data, remote text service or user identifiers entered the trial.

| ID | Task group | Acceptance rule |
|---|---|---|
| E | Published titles | Reach the named indicator. Resolving a title leaves variant selection open. |
| L | Everyday language, inflections and English | Reach the appropriate family, including a visibly broader candidate where a narrow one is unavailable. |
| F | Specified facets | Reach the exact indicated (series, member) pair. A sibling of the same indicator fails. |
| M | Material ambiguity | Offer the specified axis of clarification and expose the required alternatives. A weighted-rate candidate requires a question about the rate basis even if no second source is available. |
| B | Browse | Show the named neighbouring families. One is partial success. An automatic single choice defeats the task. |
| T | Spelling and truncation | Put the intended candidate in reach. A suggested correction has to be confirmed. |
| X | Out of scope | Return no direct match in the evaluated catalogue. A related result must remain clearly separate. |

**Scoring.** H3 counts tasks with at least one acceptable binding among the first three distinct pairs. H3-all requires all listed alternatives there. There are 36 positive tasks in development and 24 in reserve. The X tasks have their own denominator. Correct clarification requires the right axis and all required alternatives somewhere in the returned pool. No credit for a long undifferentiated list. The indicator-level cases deliberately give no assurance of exact borrower, method or geographical match.

**False confidence is simulated.** Suppose a client used the first binding whenever the full list had just one indicator ID and no question or spelling prompt. Count a wrong choice if it misses the target or if the task requires clarification, browsing or no match. The denominator is all such simulated decisions. This is a stress test of a possible client rule. The current SDK returns candidates and has a separate exact resolver. It did not issue those confident decisions. Neither this test nor H3 estimates how often people make mistakes.

### 5.2 Compare the same 711 bindings

| ID | Route | What it costs and what it can miss |
|---|---|---|
| A | Current `metrics.search` with Russian selected | No new index. Retains aliases and service synonyms. Catalogue order can spend all three positions on one family. |
| L | Simple bilingual title and code scan with case, whitespace and dotted-e folding | Build a local projection once. Omits service synonyms and short titles. A deliberately simple alternative, so its difference from A includes a field change. |
| B | L fields, whole-field preference and a small alias and stem dictionary | Turn common terms into candidate families. No economic constraints or questions. Broad stems create false positives. |
| C | B plus economic rules, selected source and member filters, clarification and interleaving by indicator | Maintain domain mappings and review negative examples. The experiment uses fixed local rules, including a few explicit exclusions. It has no general understanding of Russian. |
| D | C with an early spelling suggestion | A unique one-edit neighbour in a 12-word list, including adjacent transposition. A prompt can mask a necessary economic question. |
| G | C with that suggestion only after an empty, question-free result | Limits interruptions. An irrelevant nonempty result can prevent a useful repair. |

The dictionary represents 18 named families plus revenue handling. It does not cover the whole catalogue. The change from B to C combines filtering, grouping and questions. The experiment therefore measures the combined interface strategy. It cannot isolate the effect of a particular ranking algorithm. All methods search the same 711 entries. No extra APK, project finance or policy rate entries were injected into the benchmark.

### 5.3 Retrieval improved before automatic choice became safe

| ID | Set | H3 | H3-all | Wrong / simulated decisions | Correct / required questions | Extra questions / other tasks | Justified / empty | Empty / X | Spelling prompts / all |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | Development | 10/36 | 9/36 | 1/7 | 0/6 | 0/36 | 6/32 | 6/6 | 0/42 |
| L1 | Development | 11/36 | 10/36 | 1/8 | 0/6 | 0/36 | 6/31 | 6/6 | 0/42 |
| B1 | Development | 24/36 | 16/36 | 6/19 | 0/6 | 0/36 | 4/7 | 4/6 | 0/42 |
| C1 | Development | 33/36 | 33/36 | 0/19 | 6/6 | 2/36 | 6/9 | 6/6 | 0/42 |
| D1 | Development | 36/36 | 36/36 | 0/14 | 4/6 | 1/36 | 6/6 | 6/6 | 13/42 |
| G1 | Development | 36/36 | 36/36 | 0/19 | 6/6 | 2/36 | 6/6 | 6/6 | 3/42 |
| A2 | Reserve | 6/24 | 6/24 | 0/4 | 0/4 | 0/24 | 4/22 | 4/4 | 0/28 |
| L2 | Reserve | 6/24 | 5/24 | 0/3 | 0/4 | 0/24 | 4/22 | 4/4 | 0/28 |
| B2 | Reserve | 15/24 | 9/24 | 8/16 | 0/4 | 0/24 | 1/5 | 1/4 | 0/28 |
| C2 | Reserve | 19/24 | 17/24 | 5/16 | 3/4 | 0/24 | 1/5 | 1/4 | 0/28 |
| D2 | Reserve | 23/24 | 21/24 | 4/14 | 2/4 | 0/24 | 1/2 | 1/4 | 8/28 |
| G2 | Reserve | 22/24 | 20/24 | 5/16 | 3/4 | 0/24 | 1/2 | 1/4 | 3/28 |

**Why G is the more useful starting experiment.** On the reserve, moving spelling before interpretation gained one further H3 hit but raised prompts from three to eight and lost one correct question. D proposed corrections on four tasks outside the spelling group. G recovered three of four reserved misspellings without any such prompts. C alone had missed all four. The raw route correctly refused all four negatives but also returned empty on 18 of 24 positive tasks. G's two empty results contained only one justified absence. Report both kinds of error when changing the ranking.

For M and B together, A, B, C, D and G displayed all required targets in the first three on respectively **0, 1, 6, 6 and 6 of 8** reserved tasks. For the six development M cases C and G asked all six intended questions. Each asked two extra questions elsewhere, one on a broad exploration task and one after a misspelling. Section 10 gives the full group counts and executable scoring.

### 5.4 Learn from the mistakes that survived tuning

| ID | Reserved input or diagnostic | What happened | Design implication |
|---|---|---|---|
| F1 | `corporate microenterprises` | A retrieved `M04`. The experimental projections lost the service synonym. | Keep authoritative local resolution available alongside the new index. Test every existing exact alias before replacing a route. |
| F2 | `loans issued` | G's whole-field preference returned only the amount. Under the agreed task rule the reader had to distinguish amount and count. | A perfect lexical match can still be an ambiguous economic question. |
| F3 | Mortgage rates and loan count | G offered the rate, dropping the count. H3 succeeded. H3-all failed. | Track each requested quantity or ask to split the task. |
| F4 | Lunar loan portfolio, revenue from escrow services, driving licences issued | G offered a portfolio, household escrow and loan counts. Three wrong single-concept decisions. | Preserve unsupported subject, geography and object. A small negative word list failed on new nouns. |
| F5 | Misspelt weighted rate | G had already found broad credit candidates, so the spelling fallback never ran. | Offer a secondary repair for unexplained terms without displacing an existing clarification. |
| F6 | Exact oil and gas versus non-oil and gas titles | The SDK found both substrings. The experimental whole-field check distinguished all six full positive titles, yet a shorter fiscal query still collapsed the distinction. | Negation needs a semantic check independent of lexical precedence. |

**Follow-up, outside the 70 tasks.** Three controlled pairs produced indistinguishable single-binding results under G. Quarterly federal non-oil and gas revenue and oil and gas revenue both produced member `1.1`. Corporate regional amounts with and without individual entrepreneurs both produced the inclusive total. SME lending in foreign currency and all-currency SME lending both produced the total. The three pairs are minimal counterexamples to automatic selection, including cases with a highly specific title. The prototype also treated 31 June as an innocuous addition to a deposit query. Run these as regression cases, separate from held-out performance.

A practical check is to perturb one economically significant phrase at a time. If “including” becomes “excluding”, either the eligible target or the reason for stopping must change. If only case or dotted e changes, the eligible set should remain stable unless the domain identifies a genuine collision. An approximate match, a high text score or a fluent explanation cannot discharge those tests.

### 5.5 What the timings support

**Ran on a shared Linux host, CPython 3.12.16, AMD EPYC 9V74.** With an already constructed default box, building the experimental projection took about 97 ms in one run. After one warm batch for each method, median wall times for five successive batches of the same 70 tasks were 1,084 ms for A, 531 for L, 84 for B, 274 for C, 72 for D and 64 for G. The A batches ranged from 586 to 1,585 ms and C from 55 to 481 ms. The execution order was fixed, the host was shared and the subroutines did different work. In particular L normalizes the query repeatedly and A constructs SDK objects. These measurements establish that an offline trial was feasible. They cannot establish a dependable speed ordering or an interactive latency target. No load or remote service was involved in the searches.

Use a separate trial before choosing an index technology. Measure cold start, dictionary maintenance, rights changes, cross-language failures, a second reader's completion time and the cost of inspecting an unwanted workbook. A local scan remains credible for this scale. Learned ranking would become interesting if a blind set of new phrases continues to fail after vocabulary repair, and if it improves completed, correctly scoped tasks under the same exposure and cost limits.

## 6. What a card can promise

### 6.1 A card that can explain a missing result

**Proposed card with fictional observations.** The source is a fictional corporate lending bulletin. The times are on 18 July 2026 in one declared local clock, UTC+03:00. The interface below describes the morning selection as viewed at 11:00. It is deliberately different from the public regional series that also includes individual entrepreneurs.

| ID | Amount of new loans to companies · Region A | Details available on expansion |
|---|---|---|
| K1 | **Q2 2026 · 160 billion RUB · calculated** | 1 April–30 June inclusive. Additive monetary issuance. Excludes sole proprietors. Borrower territory, boundary set G. |
| K2 | All denominations, already reported in RUB | Display divisor one billion for values stored in roubles. This fixture stores values in billions. No additional conversion. |
| K3 | Source P · corporate bulletin · 09:00 edition | March and June closes, January reset, common definition and method. Both occurrences are retained. The country has its own row. |
| K4 | Quarterly closes shown since March 2026 | March **100**, June **260** since January. Q1 **100**, Q2 **160**. April and May monthly flows are unsupported by these two closes. September is outside the checked window. |
| K5 | A, B, C and country in the morning issue | 8/8 required input positions and 4/4 Q2 results in this declared comparison. Those three regions do not exhaust the country. No regional denominator is inferred from national coverage. |
| K6 | Verified at 10:45 for the 11:00 note | 09:00 publisher occurrence, retained copy, checked scope and information cutoff. This verification time is illustrative. A new search can show a later edition separately. |
| K7 | **Open inputs · compare regions · keep this selection** | View the difference rule, primary cells, units, edition and restrictions. Refresh and export need their own capabilities. A published variant for counts is outside this example. |

A second reader inspecting the 15:00 full replacement sees three eligible Q2 results in the original four-position comparison. Present 6/8 expected input positions and 3/4 outputs. If the publication officially changed the territory population, show a changed denominator subject to review. Shrinking it to the rows found in the file would make the missing territory invisible.

### 6.2 Record coverage at the requested intersection

A declared source range and a list of possible dimensions give upper bounds. They need no claim about a particular combination. A series key can be known without returning observations, and a listed time position can be empty in a narrower slice [S3]. Keep the basis of every count, the checked edition, the time of the check and the actor's entitled scope. Support sparse intervals with explicit gaps. A narrow query can be complete even if the remaining history has never been examined.

| ID | State | Reader-facing consequence | Evidence needed to change it |
|---|---|---|---|
| G0 | Description only | Browse definitions. Coverage has not been checked. | A named inventory or bounded inspection. |
| G1 | Reported zero | Include zero in the numerator of covered positions. Keep its original token. | A different assertion or issue. A value rounded to zero remains distinct. |
| G2 | No verified issue | Show “pending”, “no issue confirmed in the checked set” or “schedule unknown”, as supported. | A known schedule and closed publication check for an absence claim. A failed connection proves no absence. |
| G3 | Issue found, required position missing | Mark the cell and affected derived intervals. Allow compatible unaffected results. | A complete replacement, an authorized patch or documented coverage change. |
| G4 | Source exists, method missing | Allow inspection or a qualified quotation. Suppress unsupported comparison or conversion. | A reviewed method and suitable inputs. |
| G5 | Incompatible or conflicting evidence | Preserve alternatives. Block any result that needs the conflict settled. | Explicit resolution, different scope or separate views. |
| G6 | Access restricted | If existence may be disclosed, state which action needs access. Otherwise use the same result as an unknown item. | A current decision by the resource owner. |
| G7 | Partial or stale inspection | Show the verified part and as-of time. A page boundary or old cache cannot close the population. | Finish the authorised check under the same edition or restart. |
| G8 | Withheld or outside scope | Keep the distinction where visible. Do not recover suppressed values by residual arithmetic. | A valid change of status or a different approved use. |

**Independent example, local run.** The regional-to-national fixture retained a December zero, a quarterly total of 0.024 and an annual total of 0.132 in the displayed monetary scale. Eleven months of 12 million and December zero give 132 million, with 24 million in Q4. The regional-only debt item did not become a national value. The workbook readback also kept the year-to-date index out of the monthly cell. This is why a card should expose the reason for a blank and the unit behind a printed zero.

### 6.3 Keep the first view small and authorized

Before loading a file, an already authorized catalogue can return names, definitions, allowed facets, methods, last verified coverage and its age, limitations, possible next actions and an estimate with its basis. If the source has never been observed, quote its declared possibilities and leave the checked count unknown. A choice of the latest edition becomes concrete only when resolution identifies that edition.

**Illustrative cost preview.** Asking for 80 territories, 12 months and 3 currency variants produces at most 2,880 requested positions per measure on a full grid. One region, three months and one variant produce three. Both might still require the same workbook download. Show the difference between positions, files, bytes and permission to read. A known 40 MiB file and a 10 MiB read allowance require a local eligible copy, an alternative transport with equivalent evidence, or explicit authority for a larger read. A three-cell output is no proof of a small transfer. Display unknown cost as unknown. Do not silently truncate or broaden.

**Prototype disclosure test.** Sort the visible (source, variant) tuples, filter the visible names, then return the first page, total, source and variant facets, continuation flag and suggested visible names. For both catalogues in section 8, add a hidden entry that sorts first and matches a new unique word. Compare the entire serialized response with and without it for four probes (empty text, shared word, hidden-only word and absent word) and limits 1, 2 and 3. The 24/24 pairs were equal. Searching first and counting before authorization would alter at least the shared-word and hidden-only totals. This small test covers the displayed projection only.

Apply authorization before deriving suggestions, spelling dictionaries, ranking statistics, preview counts, facet values and related results. Scope caches and continuations to the principal's permitted view, catalogue and policy generation. A hidden-only change should not become observable through a public revision counter. Recheck access on use and reopen. A late reply for another workspace or a revoked view must be discarded. The prototype did not test timing leakage, production authorization, distributed caches, log handling or offline revocation.

## 7. How a quarter reaches a note

### 7.1 The period of the answer and the periods of the evidence

Let C(t) be the cumulative amount since an established reset. The target interval is 1 April through 30 June. For an additive quantity, the identity `C(June) = C(March) + Q2` holds when the first quarter included in June is the **same first quarter** measured in March. A revision to March can change Q2 without changing June. A difference of loan stocks, an incomplete final day, an undocumented change of population, a different accumulation origin or a mixture of incompatible publications defeats that inference.

| ID | Admissible route | Minimum input scope | Independent check |
|---|---|---|---|
| P1 | Direct quarterly observation | One qualifying 1 April–30 June flow with the requested meaning | Verify both endpoints, unit and coverage. |
| P2 | Monthly flow | April, May and June with no gap or overlap | 40 + 50 + 70 = 160. The direct conversion ran and returned 160. |
| P3 | Calendar-year cumulative flow | January–March and January–June on one compatible basis | 260 − 100 = 160. The SDK conversion consumed the two closes without April or May values. |
| P4 | Missing or ineligible comparator | Keep the June cumulative quotation if admissible | A missing March returned no Q2. A stock supplied to the difference rule raised `timeseries.semantics_required`. |

**New local result.** A pinned `Universe.slice` over the morning fixture with `period_from="2026-04-01"` and `period_to="2026-06-30"` returned **0/8 inputs**. Both intervals for every entity begin on 1 January. The current `SliceQuery` uses whole-interval containment. With the lower boundary changed to 1 January it returned 8/8, or 2/2 for A alone. The narrow query is correct for fully contained intervals. The user's desired Q2 flow is a different question.

The proposed planner should establish admissible methods, expand the required input coordinates for each method and then ask a provider for them. A broad scan from January is one implementation. Exact retrieval of the two qualified intervals is sufficient. Requesting six months of observations for every cumulative difference would impose a false completeness condition. Conversely, fetching two closes for a monthly sum would miss a required month. Filter to the desired **answer** after the method has been checked.

### 7.2 One statement under three possible publication rules

**Fixture.** Both releases are dated 18 July 2026 on the clock used in section 6. The forecast for A, issued before either release, is 150 billion RUB. At 11:00 the author writes “A exceeded B by 10 billion RUB in Q2.” The publisher replaces the object at the same address at 15:00.

| ID | Member | Morning March / June | Morning Q2 | Full replacement March / June | Later Q2 |
|---|---|---:|---:|---:|---:|
| A | Region A | 100 / 260 | 160 | 130 / 260 | 130 |
| B | Region B | 90 / 240 | 150 | 90 / 240 | 150 |
| C | Region C | 40 / 100 | 60 | Absent | Missing |
| N | Published country | 500 / 1,000 | 500 | 500 / 1,000 | 500 |

The correct morning regional subtotal is 370, which already differs from the national 500. The new comparison is `130 − 150 = −20`. The entire change in the difference is `(260 − 260) − (130 − 100) = −30` for A, with zero contribution from B. Under “forecast minus actual”, A's errors are `150 − 160 = −10` and `150 − 130 = +20`. The issued forecast remains 150. The country value agrees in the two releases. Its evidence now refers to a different occurrence.

| ID | What the 15:00 delivery establishes | Valid current statement | What to keep open |
|---|---|---|---|
| U1 | Complete replacement of the earlier comparison scope | A 130, B 150, A minus B −20. C has no row. Use the new country evidence for 500. | A missing C is neither a zero nor permission to reuse the old C as current. |
| U2 | Explicit A-only amendment to the retained morning issue, with unchanged rows carried under the publisher's rule | A 130, B 150, C 60, country 500. A minus B −20. | Preserve base identity, patch order, changed coordinates and inherited evidence. Refuse an absent or wrong base. |
| U3 | Only A is supplied and replacement semantics are unknown | If A includes both internally comparable closes, A alone supports 130. The old note still supports its historical +10. | Current B, C, country and ranking remain unresolved. Ask for the coverage rule, predecessor, omissions and any deletion markers. If only a March edit is present, even A needs the accepted June basis. |

**Local run.** The direct calculation produced the two full results, the base-plus-patch result and the A-only result. A separate small replay retained the morning operands and claim in JSON. Reopening gave +10 and a fresh evaluation gave −20. The merge rule in U2 is an explicit assumption of this fixture. A later receipt time alone cannot establish that rule.

### 7.3 Three execution paths, one logical question

**Local run.** A new temporary space held a morning CSV with eight source rows and an afternoon CSV with six. Each carried start, end, unit, scale, perimeter, status, evidence locator and method. The tested mapping used named entities and a source-to-common measure, including a required method. The calculation used the same typed conversion on the selected numeric operands for all paths. The independent integer calculations above supply the oracle.

| ID | Path | Morning, afternoon and evidence | Median per morning request |
|---|---|---|---:|
| D1 | Supplied values → `TimeSeries` and `convert_series` | 4/4 morning and 3/3 later values. Arithmetic and declared semantics only. The caller must retain the inputs and their authority. | 0.441 ms |
| D2 | Explicit records reference → read CSV → same conversion | Same seven values. Reopening the store recovered both references and their own rows. The caller still owns interpretation and eligibility. | 1.243 ms |
| D3 | Reviewed mapping → strict integration → pinned facts → same conversion | Same seven values after reopening. The snapshot pins the model and inputs. A sampled fact had one evidence entry. | 3.755 ms |

One warm-up and 21 timed calls per route used `perf_counter_ns` on the same host. The original CSV was 1,084 bytes. First strict integration took about 23.7 ms, excluding space creation, mapping registration and publication of records. After both integrations the economy database occupied 77,824 bytes and the catalogue database 139,264 bytes, excluding other files. D1 starts in memory. D2 includes a store read and CSV parsing. D3 includes the local verified slice. These are costs for a tiny fixture with distinct guarantees. The timing cannot rank database engines or predict throughput.

Strict integration with all eight expected positions rejected the six-row replacement. With the same eight expected positions it also rejected an eight-row copy carrying another method. Both reported `universe.unresolved_inputs`. Integrating the later six rows without the original expectation list produced six facts. **A strict integration over supplied rows can still leave the reader's intended population incomplete.** Carry expected membership into the comparison and its coverage result. The later six-row snapshot is evidence for its own narrower contents.

A second execution from the embedded listing reproduced all seven answers and both refusals. Its medians were 0.528, 2.357 and 5.547 ms respectively. Timing variation is substantial even here. The invariant is equality of the economic answers under the stated input conditions.

The current Universe path can retain unresolved material for inspection under other policies. For the proposed common analytical layer, admit only assertions fully harmonised for the claimed use, including geography, measurement, scope, period, units, origin, revision, status and restrictions. Keep a searchable native issue available outside that admission boundary. Qualified records may feed a product directly. A request can travel between implementations when they can prove the same selection and evidence. Otherwise show a narrower capability or decline that use. The trial exercised current local storage and direct readers. It did not qualify another database backend.

### 7.4 A separate macroeconomic check using the fiscal parser

**Ran with a generated workbook.** For the federal budget quarterly series, feed the existing fiscal matrix helper the published row shapes for revenue, expenditure and signed balance. Use `2026-Q1` and `2026-Q2` as headers, with invented pairs (120, 310), (100, 285) and (20, 25). Extract the matrix, encode the records, decode them and inspect `national_display.headlines`.

| ID | Measure in billion RUB | March YTD | June YTD | Independent Q2 result |
|---|---|---:|---:|---:|
| M1 | Revenue | 120 | 310 | 190 |
| M2 | Expenditure | 100 | 285 | 185 |
| M3 | Signed balance | 20 | 25 | 5 |

The decoded revenue rows both began on 1 January. The national projection retained **120 and 310**. The quarter-only calculation is separate. A second check gives `190 − 185 = 5`, consistent with the difference of the two reported balances in this example. Preserve the reported signed balance when comparing the checks. The fiscal period function with `period_flow` instead gave 1 April–30 June for the same Q2 label. The source binding declares `flow` together with `ytd`. A bridge to the general conversion needs both fields. Dispatching on `flow` alone would permit the wrong sum.

The regional industry and fiscal trials use public code with artificial values. Another useful boundary is the key rate. Its issuer publishes an annual percentage and specifies that it applies on calendar days including weekends [S4]. The phrase returned zero metrics in this snapshot. Offer an issuer route where available. Neither a weighted lending rate nor a quarterly sum would satisfy the question.

## 8. What survives a catalogue change

### 8.1 Preserve each chosen combination of source and variant

Suppose a user selects **(corporate regional issuance, all currencies)** and **(SME regional issuance, rouble contracts)**. Both are real combinations. The individual metric codes are `issued.total` and `issued.rub`. Storing two source names and two variant names in independent lists and intersecting their product with today's valid catalogue also selects corporate rouble contracts and SME all-currency issuance. Even perfect validation that each returned binding exists would accept both mistakes.

**Exhaustive local check of the pinned catalogue.** For every unordered pair of distinct bindings with different series and different codes, count how many of the two crossed pairs also exist in the same relation. The test treats codes as strings in their series namespaces. It measures structurally possible widening, without assuming semantic equivalence or estimating user frequency.

| ID | Relation | Eligible pairs | Neither cross exists | One exists | Both exist |
|---|---|---:|---:|---:|---:|
| J1 | All 711 bindings | 236,932 | 183,247 | 20,513 | 33,172 |
| J2 | The 41 monetary issuance bindings alone | 636 | 348 | 0 | 288 |

For J2, **288/636** eligible two-item selections would grow from two to four if stored as independent filters. For J1 the analogous risk of at least one extra binding is **53,685/236,932**. These are experiments on a hypothetical storage shortcut. The actual `metrics.explain` probe preserved the submitted pairs. A workbook request can already bind one source to explicit tables. The current Universe slice has independent entity and measure predicates. Use separate bounded selections or validate exact allowed tuples before exposing results if the intended relation is sparse. Do not recover forbidden rows into a client to filter them there.

`R ⊆ Sources × Variants` is sufficient to state the invariant. Reconstructing from projected sets is lossless at catalogue K only if `R = (sources(R) × variants(R)) ∩ K`. Even if equality holds today, a larger catalogue can invalidate it. Store R or an equivalent explicit disjunction of conjunctions. The same applies to (entity, measure, period, method) and to source-specific predicates within a comparison.

### 8.2 A query, a favourite and a citation age differently

| ID | What was saved | What reopening does | What a new source can change |
|---|---|---|---|
| S1 | Saved discovery question | Replay original words, interpreted clauses, reviewed filters and desired search scope. Show old and new interpretations, additions and removals. | Add suggestions, including a new issuer. A moving set can expand only under an explicit dynamic policy. |
| S2 | Favourite series or comparison | Retain complete source-member tuples, effective meaning, accepted constraints and the policy for following releases. Recheck compatibility and coverage. | Show an alternative. Keep the existing binding until replacement is accepted. A rename may be a display-only change. |
| S3 | Issued selection | Open the retained result, exact inputs and supporting view at the original cutoff. Refresh creates a separate comparison. | No automatic alteration. An unavailable original is reported as unavailable. |
| S4 | Subscription | Follow the chosen series, publisher family or explicitly dynamic discovery rule, each with its named purpose. | A new similar series can trigger discovery review. It cannot redirect a series-specific notification. |

**Prototype replay.** Initially P offers only all currencies and Q only rouble contracts. After the update both offer both, and R offers all currencies. The explicit two-pair favourite returned 2 → 2. Independent filters returned 2 → 4. A question covering the whole topic returned 2 → 5. The correct result depends on the promise the user chose. “Save” needs to state that promise in the language of the task.

For each of two selected pairs, change one attribute at a time. In the prototype, name and topic moves produced 4/4 display changes, definition, population, method, geography and unit produced 10/10 reviews, loss of a required close produced 2/2 coverage changes and loss of visibility or removal produced 4/4 unavailable results. These are rule checks against synthetic labels. A curator still has to establish whether a real name change also changes scope. A split into several successors requires a new selection. A stable series ID cannot suppress that review.

### 8.3 Reopen the 11:00 statement one month later

The following is a minimum **logical** record. References may replace duplicated content when the referenced items remain retained, verifiable and accessible. A digest by itself cannot restore the lost content.

| ID | Keep with the claim or behind a resolvable reference | What fails without it |
|---|---|---|
| H1 | Exact issued note, statement identity, rendered view or equivalent retained representation, display scale, precision, visible filters and time of issue | The exact wording, rounding and view presented to the author become uncertain. |
| H2 | Accepted definition, populations, currency scope, geography role and boundary, output quarter, tuple membership and choice of reported or calculated value | A fresh question may silently refer to another quantity. |
| H3 | Publisher occurrence and acquisition evidence, known-at cutoff with time zone, retained input selection or edition pin and membership, applicable source and reference identities | The later release may be mistaken for information available in the morning. |
| H4 | A and B's four numeric input positions, exact periods and tokens, scale, status, locators, applicable controls, calendar and rule identity | A reader can see +10 but cannot verify the two calculations. |
| H5 | Per-result provenance, gaps, computed 160 and 150, subtraction order, qualification and explicit link to the sentence | A notification can identify a changed workbook yet miss the statement that needs review. |
| H6 | Retention and permitted replay scope, plus the reference to the original forecast only if the note used it | A colleague may be able to read a view but lack authority or evidence to recompute it. |

Four operands suffice for the A-versus-B arithmetic under the declared assumptions. A claim about all regions needs the expected population and coverage evidence as well. If the question is what was visible, preserve the displayed copy and presentation context. If it is what the analyst actually opened, an authorized view or opening record is needed. A timestamp on a final file proves neither inspection nor comprehension. Replace the rolling workbook and close the original session during acceptance testing.

A second reader should be able to choose **Open as issued**, **Compare with the correction** or **Find alternatives**. The first opens the retained basis. The second names the changed March input and its consequences. The third may change every ranking on the screen. Only a separate, deliberate action issues a revised note.

## 9. One request across clients

### 9.1 What works in Python and through the machine adapter

**Current public calls.** The following Python or Jupyter example starts with the same quarterly phrase as the screen, then uses a broader description after the failed lookup. The reader explicitly selects the regional all-currency member **including individual entrepreneurs** for this public example. This is a separate choice from the fictional companies-only note. The client can select the same binding through an existing workbook request after it has obtained the source and table identity.

```python
from stratbox.sdk import StrategyBox
from stratbox.sdk.machine import invoke

q = "\u0432\u044b\u0434\u0430\u0447\u0438 \u0437\u0430 \u043a\u0432\u0430\u0440\u0442\u0430\u043b"
source = "cbr.corporate_lending.corp_new_loans_subj"
with StrategyBox() as box:
    assert not box.metrics.search(q, language="ru")
    assert invoke(box, {"action_id": "metrics.search",
                        "parameters": {"text": q, "language": "ru"}}) == []
    pool = box.metrics.search("loans issued")
    item, = (x for x in pool if x.series == source and x.code == "issued.total")
    choice = box.metrics.resolve(item.id, dimensions=dict(item.dimensions),
                                 at="2026-07-01", use="source")
    print(choice.series, choice.code, choice.scope["fields"])
    print(box.metrics.explain([item], "2026-06-30")[0]["gaps"])
```

The expected printed fields are `('issued.total',)` and the automatic issue finding is `('calendar_unavailable',)`. An explicit date here is an input to a field plan. It cannot certify the date of an actual release. The user still needs to select the reference interval, geographical row, compatible issue and evidence. The declared core machine operation uses the same metric methods. A separate bounded operation for economic interpretation is proposed below.

**Local run.** The adapter projected all 57 results for the inflected loans fragment. Their compact ASCII-escaped JSON occupied 128,336 bytes. The empty query produced a list of length 137 with truncation in two elements, including the final item marker. Its compact representation occupied 321,013 bytes. The full in-process result had 711 bindings. This follows the machine projection's recursive 10,000-item and 1 MiB budgets for metric calls. An element can be partial before the final marker. A truncated list cannot prove that there are 137 candidates, that an unseen variant is unavailable or that only one meaning exists. Reproduce the sizes with `len(json.dumps(result, ensure_ascii=True, separators=(",", ":")).encode())`.

### 9.2 A proposed response for a bounded discovery operation

A desktop search, a notebook function and an allowed machine request should share the same interpretation. For example, submit `economic.search` with the phrase in section 9.1, `language=ru`, explicit Q2 2026 and regions A and B from the open comparison, a limit of three and metadata-only access. The following proposed response is a self-contained fictional SDK projection, translated for readability. It deliberately keeps the output unresolved.

```json
{
  "view": "visible-catalogue-7",
  "status": "clarification_required",
  "intent": "compare",
  "requested_interval": ["2026-04-01", "2026-06-30"],
  "inherited": {"territories": ["A", "B"], "year": 2026},
  "choices": [
    {"key": "amount", "kind": "flow", "unit": "RUB", "basis": "interval"},
    {"key": "loans", "kind": "flow", "unit": "loan", "basis": "interval"}
  ],
  "question": {"axis": "quantity", "allowed": ["amount", "loans", "show_both"]},
  "unresolved": ["population", "currency_scope", "edition"],
  "coverage": {"state": "unchecked", "last_verified": null},
  "effects": {"source_reads": 0, "downloads": 0, "calculations": 0},
  "page": {"returned": 2, "complete_for_visible_choices": true, "next": null},
  "allowed_next": ["refine", "inspect_definition", "save_question"]
}
```

A minimal execution check after a choice can be expressed in pseudocode. Here “accepted” is the user's explicit scope or a compatible saved choice. The retrieved candidates supply no authority for a change.

```text
if visible_context_changed: return discard_reply()
if unresolved_material_clause or material_contradiction: return ask_or_explain()
if required_scope != accepted_scope: return show_difference()
if no_qualified_input_route: return first_missing_requirement()
if costs_exceed_grant or preview_basis_changed: return request_new_preview()
return run_bound_selection_with_agreed_retention()
```

A reply selecting the amount can refine the set without reading files. A separate preview, after confirmation of the other axes, can identify the required closes, estimated file reads and active constraints. Selecting a source does not automatically grant a download. The current four scenario entries could use a prefilled form or open the linked result. A new search interface and these economic operations would require implementation.

| ID | Proposed operation | Minimum result | Refusal or continuation |
|---|---|---|---|
| A1 | Search descriptions | Entitled headings, matched terms, unresolved clauses, visible facets and next cursor | Bound text and page size. Preserve partiality. No publisher lookup as a side effect. |
| A2 | Inspect availability | Exact tuples, visible expected positions, evidence kind, issue status, last check and scope | Distinguish reading a cached inventory from opening data. Request authority before an external read. |
| A3 | Preview use | Target meaning, eligible methods, required input tuples, costs, gaps, substitutions and effect limits | Reject contradictions or ask a small question. No implicit calculation or publication. |
| A4 | Run selected calculation | Bound inputs and method, execution result, qualifications and evidence links | Revalidate selection and access. A changed material scope requires a new preview. |
| A5 | Reopen and compare | Prior view, verified historical basis where available, separate change report | Respect current access. Report a lost basis without substituting a current one. |

For a machine client constrain operations to declared schemas, cap response bytes and candidates, and bind continuation to the visible catalogue, query, sort and grant. Limit work per request as well as payload size. A short page cannot authorize an arbitrary scan. Reject unknown execution parameters, broad file access, client-supplied executable expressions and an invented continuation. A changed workspace or entitlement invalidates the response. A client seeing an incomplete list must continue or report uncertainty before claiming uniqueness.

### 9.3 Who can make which promise

| ID | Owner | Responsibility in the proposed model | Behaviour with fewer capabilities |
|---|---|---|---|
| O1 | Stratbox and statistical domains | Own definition, bilingual terms, variants, comparability, temporal expansion, admissible conversion, evidence and qualification. Supply one local catalogue protocol. | Direct input and suitable records work without a hosted service. A source may be visible only for inspection. |
| O2 | Engine when used | Bind workspace, visible catalogue, grants, cost limits, provider, plan and accepted work. Preserve inquiry and outcome where a continuing job is promised. | A synchronous local call can finish in process. Closing a window carries no implied promise of continuation. |
| O3 | Desktop, mobile and browser | Show inherited choices, distinctions, coverage, unanswered questions and exact evidence. Preserve selection by identity across reordering. | A viewer may read a retained authorized copy. On reconnect discard stale responses, recheck access and keep unsent questions separately. |
| O4 | Resource provider | Supply only advertised enumeration, bounded reads, version retention, integrity and access guarantees. Return limitations explicitly. | A mutable path can support a current view. An earlier issue requires retained bytes or equivalent evidence. |
| O5 | Forecast | Own authored values, document revision, decision cutoff, linkage policy and scoring rule. Request an exact factual reference only when needed. | Open and exchange a document without statistics, detach a suggested link and preserve the issued forecast. |

The useful AppDock alternative is the Analytical Workspace division between preparation, computation, read-only review and a bounded web entry. Its declared roles were checked, without launching the pilot. For this task they can be different capabilities within one application. A person looking up a definition needs neither a publishing role nor a separate worker installation. A permanently available worker earns its cost when accepted work must outlive the session and the host can settle its outcome.

**Forecast boundary, proposed.** The extractable `stratbox_forecast` package can start in `src/stratbox_forecast/` and retain the same import after extraction. Its originals and records occupy a separate workspace. A structured input can go directly to its records. A factual side reference, an operand and a benchmark have different obligations. Keep the document independent, freeze a formula input when used, and score against an expressly chosen vintage. A separately admitted forecast assertion must retain its forecast origin if published into Universe. Failure of that publication leaves the authored document intact. No package extraction was attempted in this study.

### 9.4 Agreements needed by the neighbouring functions

| ID | Consumer | Give it | If essential evidence is missing |
|---|---|---|---|
| N19 | Release monitoring | Named relation and scope, expected occurrences, exact previous basis, release semantics and dependencies of the note | Report an unclassified change. Ask whether omissions delete or inherit. A new similar series never silently takes over. |
| N20 | Personal formula | Ordered operand roles, exact references, scale, admissible method, period requirements and evidence | Show which input or comparability proof is missing. Do not rerun free-text search to repair a formula. |
| N21 | Forecast review | Optional reference, purpose, issue and knowledge times, frozen value or permitted reference, scoring convention | Preserve the document. Disable unavailable refresh or evaluation and show the reason. |
| NR | Second reader | Issued representation, authorized evidence and the comparison or correction link | Read the view within its grant. Report the precise limit on verification. |

Open questions for the corresponding work are the authority for replacement semantics and notifications, the durable link between a method change and a sentence, and the decision about which actual vintage governs an evaluation. These do not prevent an explicit initial selection.

## 10. A reproducible search trial

### 10.1 Read the counts by task

Within each group, the cell order is **H3 / positives · wrong / simulated decisions · correct questions / required · justified empty / all empty**. A dash means no denominator. The header identifies the search method. The left column identifies the task group from section 5.1. In particular group L is language and method L is the simple bilingual scan.

**Development counts for each group**

| ID | A | L | B | C | D | G |
|---|---|---|---|---|---|---|
| E | 6/6 · 0/5 · — · — | 6/6 · 0/5 · — · — | 6/6 · 0/6 · — · — | 6/6 · 0/6 · — · — | 6/6 · 0/6 · — · — | 6/6 · 0/6 · — · — |
| L | 0/6 · — · — · 0/6 | 1/6 · 0/1 · — · 0/5 | 6/6 · 0/6 · — · — | 6/6 · 0/6 · — · — | 6/6 · 0/5 · — · — | 6/6 · 0/6 · — · — |
| F | 0/6 · — · — · 0/6 | 0/6 · — · — · 0/6 | 0/6 · 3/3 · — · — | 6/6 · 0/6 · — · — | 6/6 · 0/3 · — · — | 6/6 · 0/6 · — · — |
| M | 2/6 · 1/1 · 0/6 · 0/4 | 2/6 · 1/1 · 0/6 · 0/4 | 4/6 · 1/1 · 0/6 · — | 6/6 · — · 6/6 · — | 6/6 · — · 4/6 · — | 6/6 · — · 6/6 · — |
| B | 0/6 · — · — · 0/6 | 0/6 · — · — · 0/6 | 6/6 · — · — · — | 6/6 · — · — · — | 6/6 · — · — · — | 6/6 · — · — · — |
| T | 2/6 · 0/1 · — · 0/4 | 2/6 · 0/1 · — · 0/4 | 2/6 · 0/1 · — · 0/3 | 3/6 · 0/1 · — · 0/3 | 6/6 · — · — · — | 6/6 · 0/1 · — · — |
| X | — · — · — · 6/6 | — · — · — · 6/6 | — · 2/2 · — · 4/4 | — · — · — · 6/6 | — · — · — · 6/6 | — · — · — · 6/6 |

**Reserve counts for each group**

| ID | A | L | B | C | D | G |
|---|---|---|---|---|---|---|
| E | 4/4 · 0/2 · — · — | 4/4 · 0/2 · — · — | 4/4 · 0/4 · — · — | 4/4 · 0/4 · — · — | 4/4 · 0/4 · — · — | 4/4 · 0/4 · — · — |
| L | 1/4 · 0/1 · — · 0/3 | 1/4 · 0/1 · — · 0/3 | 4/4 · 0/4 · — · — | 4/4 · 0/4 · — · — | 4/4 · 0/4 · — · — | 4/4 · 0/4 · — · — |
| F | 1/4 · 0/1 · — · 0/3 | 0/4 · — · — · 0/4 | 0/4 · 2/2 · — · 0/1 | 3/4 · 0/3 · — · 0/1 | 3/4 · 0/2 · — · 0/1 | 3/4 · 0/3 · — · 0/1 |
| M | 0/4 · — · 0/4 · 0/4 | 1/4 · — · 0/4 · 0/3 | 3/4 · 2/2 · 0/4 · — | 4/4 · 1/1 · 3/4 · — | 4/4 · 1/1 · 2/4 · — | 4/4 · 1/1 · 3/4 · — |
| B | 0/4 · — · — · 0/4 | 0/4 · — · — · 0/4 | 4/4 · 1/1 · — · — | 4/4 · 1/1 · — · — | 4/4 · — · — · — | 4/4 · 1/1 · — · — |
| T | 0/4 · — · — · 0/4 | 0/4 · — · — · 0/4 | 0/4 · — · — · 0/3 | 0/4 · — · — · 0/3 | 4/4 · — · — · — | 3/4 · — · — · — |
| X | — · — · — · 4/4 | — · — · — · 4/4 | — · 3/3 · — · 1/1 | — · 3/3 · — · 1/1 | — · 3/3 · — · 1/1 | — · 3/3 · — · 1/1 |

### 10.2 Rebuild the Russian stimuli and scoring without a separate file

Run the following standalone Python block with the pinned core's `src` on the import path. A row is group, accepted target and query. Each group's first six rows are development and last four are reserve. The one-character encoding preserves Russian letters including dotted e. The function `ru` maps the ASCII key to the Russian alphabet in order. An initial `@` means literal English. Case is normalized because all compared routes case-fold the query. These are experimental input data. Display applications should retain the original spelling.

A tag denotes an indicator family in the code below. A decimal number is a zero-based locator in the pinned enumeration used only for the test oracle. For example 64 and 65 are the regional corporate total and rouble members, 118 and 119 the corresponding SME members, 121 the SME entrepreneur total, 227 the corporate microenterprise count, and 608, 609 and 655 the quarterly revenue, quarterly oil and gas revenue and monthly revenue bindings for the federal budget. Positions 9 and 12 are household totals including and excluding escrow. A plus joins required alternatives. A suffix after the colon identifies the required question. Any unlisted substitution fails the relevant test.

The printed counters after each method, split and group are positives, H3, H3-all, wrong, simulated decisions, required questions, correct questions, extra questions, justified empty, empty, X, spell prompts and complete M/B top threes. The asterisk denotes the full split. This is intentionally a small falsifiable prototype. The vocabulary and exclusions encode development choices and the documented mistakes are preserved.

```python
import re
from stratbox.sdk import StrategyBox

alphabet = "abvgdeEjziJklmnoprstufhcCSQXYxwUq"
letters = "".join(map(chr, range(1072, 1104)))
letters = letters[:6] + chr(1105) + letters[6:]


def ru(s):
    return s.translate(str.maketrans(alphabet, letters))


queries = """E I obXEm vYdannYh kreditov
E N koliCestvo vYdannYh kreditov
E H vkladY i drugie sredstva fiziCeskih lic
E E sredstva fiziCeskih lic na sCetah wskrou
E P kreditnYJ portfelx
E F depozitY UridiCeskih lic
E U gorodskoe naselenie
E R srednevzveSennaq stavka po kreditam
E J selxskoe naselenie
E W zaEmQiki s zadoljennostxU
L I obXem vYdannYh kreditov
L E sCeta wskrou
L H vkladY naseleniq
L N Cislo vYdannYh kreditov
L I vYdaCi v mlrd rub
L P zadoljennostx po kreditam
L F depozitY kompaniJ
L R @weighted lending rate
L G reestr msp
L S Cislennostx jiteleJ
F 64 summa vYdaC Urlicam i ip po regionam vse valUtY
F 65 obXEm rublevYh vYdaC Urlicam i ip po regionam
F 118 vYdaCi msp v regionah summa vse valUtY
F 12 sredstva naseleniq bez wskrou itogo
F 608 dohodY federalxnogo bUdjeta kvartal
F 655 dohodY federalxnogo bUdjeta mesqc
F 119 obXEm kreditov vYdannYh msp po regionam v rublEvYh kreditah
F 609 neftegazovYe dohodY federalxnYJ bUdjet kvartal
F 121 summa vYdaC ip iz msp po regionam itogo
F 227 @corporate microenterprises
M I+N:quantity vYdaCi za kvartal
M I+N:quantity vYdannYh kreditov
M I+P:time kreditY kompaniqm
M 64+65:currency summa vYdaC Urlicam i ip po regionam v rublqh
M 9+12:escrow vkladY naseleniq s wskrou ili bez
M R:rate stavka po kreditam
M 118+121:population vYdaCi msp ili tolxko ip summa itogo po regionam
M I+N:quantity @loans issued
M Y+Z:status bankrotstvo UridiCeskih lic
M I+N:quantity skolxko kreditov vYdali
B I+P Cto estx po kreditam
B H+E sredstva naseleniq i wskrou
B U+J naselenie po tipu poseleniq
B I+N vYdaCi v Stukah i denxgah
B O+K dohodY bUdjeta po vidam
B G+I msp reestr i kreditovanie
B P+D portfelx i prosroCka
B R+N ipoteka stavki i Cislo kreditov
B Y+Z svedeniq o bankrotstvah
B A+I skolxko zaemQikov i kakoJ obXem vYdaC
T E wskro
T I vYdCi v mlrd
T H vkldY naseleniq
T N koliCesvo vYdannYh kreditov
T P kreditnYJ portfel
T F depoztY kompaniJ
T E sCeta wskoru
T U gordskoe naselenie
T S Cislenostx naseleniq
T R srednevzveSennaq staka po kreditam
X - klUCevaq stavka
X - sCeta za wlektriCestvo
X - vkladY naseleniq marsa
X - obXem vYpuska obligaciJ marsa
X - osadki po regionam
X - ipc
X - kreditnYJ portfelx na lune
X - vYruCka ot prodaji wskrou servisov
X - Cislo vYdannYh voditelxskih udostovereniJ
X - ipoteka na sputnikah Upitera""".splitlines()


def norm(x):
    return " ".join(x.casefold().replace(ru("E"), ru("e")).split())


# Derive tags from the pinned SDK.
ids = dict(
    I="issuance",
    N="issued_count",
    P="portfolio",
    D="overdue_portfolio",
    R="weighted_rate",
    W="borrowers_outstanding",
    A="borrowers_issued",
    F="corporate_deposits",
    H="household_funds",
    E="household_escrow",
    G="registered",
    Y="bankruptcy_proceedings",
    Z="ceased_bankruptcy_liquidation",
    O="oil_gas",
    K="non_oil",
    U="population.urban",
    J="population.rural",
    S="population.total",
)


def tag(x):
    return next((k for k, s in ids.items() if x.id == s or x.id.endswith("." + s)), ".")


def index(m):
    global a, tags, fields, keys
    a = m.list(language="ru")
    keys = {(x.series, x.code): i for i, x in enumerate(a)}
    tags = [tag(x) for x in a]
    fields = [
        tuple(map(norm, [x.id, x.code, *x.member.titles.values(), *x.indicator.titles.values()]))
        for x in a
    ]


def raw(q):
    return [keys[x.series, x.code] for x in m.search(q, language="ru")], ""


# Candidate generators.
def folded(q):
    return [i for i, f in enumerate(fields) if any(norm(q) in v for v in f)], ""


def candidates(q, guard=False):
    q = norm(q)

    def has(pattern):
        return bool(re.search(pattern, q))

    exact = [i for i, f in enumerate(fields) if q in f]
    if exact:
        return exact, ""
    codes = ""
    if has(ru("vYda|kreditovan")) or has("loans issued"):
        codes += "I" if has(ru("obXem|summ|mlrd")) else "N" if has(ru("Cislo|koliCestv")) else "IN"
    if has(ru("portfel|zadoljen")):
        codes += "P"
    if has(ru("kreditY kompan|po kreditam$")) and not codes:
        codes += "IP"
    if has(ru("prosroC")):
        codes += "D"
    if has(ru("wskrou")):
        codes += "E"
    if has(ru("vklad|sredstva naselen")):
        codes += "H"
    if has(ru("depozit")):
        codes += "F"
    if has(ru("stavk")) or has("weighted lending rate"):
        codes += "R"
    if has(ru("reestr")):
        codes += "G"
    if has(ru("bankrot")):
        codes += "YZ"
    if has(ru("federalxn.*bUdjet|dohodY bUdjet")):
        codes += "OK" if has(ru("vidam")) else "V"
    if has(ru("tipu posel")):
        codes += "UJ"
    if has(ru("gorodsk")):
        codes += "U"
    if has(ru("selxsk")):
        codes += "J"
    if has(ru("Cislennost")):
        codes += "S"
    if has(ru("zaemQik")):
        codes += "A"
    if has(ru("Stuk.*denxg")):
        codes += "IN"
    ii = [
        i
        for i, x in enumerate(a)
        if tags[i] in codes
        or ("V" in codes and x.id.endswith(".revenue"))
        or any(q in f for f in fields[i])
    ]
    if not guard:
        return ii, ""
    if has(ru("klUCev|ipc|wlektriC|mars|obligac")):
        return [], ""
    ask = ""
    if "I" in codes and "N" in codes and not has(ru("Stuk.*denxg|Cto estx")):
        ask = "quantity"
    if has(ru("kreditY kompan")):
        ask = "time"
    if has(ru("stavk")) and not has(ru("srednevzveS| i ")):
        ask = "rate"

    def pick(source, code):
        return next(
            i for i, x in enumerate(a) if x.series.endswith("." + source) and x.code == code
        )

    if "H" in codes and "E" in codes and has(ru("bez")):
        ii = [pick("dep_ind_no_escrow", "balance.total")]
        if has(ru("ili")):
            ii.insert(0, pick("dep_ind", "balance.total"))
        if len(ii) > 1:
            ask = "escrow"
    if has(ru("federalxn.*bUdjet")) and has(ru("kvart|mesqc|god")):
        suffix = "oil_gas" if has(ru("neftegaz")) else "revenue"
        freq = "quarterly" if has(ru("kvart")) else "monthly" if has(ru("mesqc")) else "annual"
        ii = [i for i, x in enumerate(a) if x.id == "minfin.fedbud.annex3." + freq + "." + suffix]
    if has(ru("region")) and "I" in codes and has(ru("Urlic|msp")) and has(ru("itogo|valUt|rub")):
        source = "sme_new_loans_subj_f" if has(ru("msp")) else "corp_new_loans_subj"
        if has(ru("msp")) and has(r"\b" + ru("ip") + r"\b"):
            source = "sme_new_loans_subj_i"
            if has(ru("ili")):
                ask = "population"
        if has(ru("v rublqh")):
            ask = "currency"
        ii = [pick(source, "issued.rub" if has(ru("rublev")) else "issued.total")]
        if ask == "currency":
            ii.append(pick(source, "issued.rub"))
        if ask == "population":
            ii.insert(0, pick("sme_new_loans_subj_f", "issued.total"))
    if has(ru("bankrot")) and has(ru("lic")):
        ask = "status"
    if has(ru("stavk")) and not has(ru(" i ")):
        ii = [i for i in ii if tags[i] == "R"]
    # Interleave concepts without losing order inside each.
    return sorted(ii, key=lambda i: sum(a[j].id == a[i].id for j in ii if j < i)), ask


vocab = ru(
    "vYdaCi vkladY wskrou depozitY kreditnYJ portfelx naselenie gorodskoe koliCestvo stavka srednevzveSennaq Cislennostx"
).split()


def near(u, v):
    if abs(len(u) - len(v)) > 1:
        return False
    if len(u) > len(v):
        return near(v, u)
    if len(u) < len(v):
        return any(v[:j] + v[j + 1 :] == u for j in range(len(v)))
    d = [j for j in range(len(u)) if u[j] != v[j]]
    return len(d) == 1 or (
        len(d) == 2 and d[1] == d[0] + 1 and u[d[0] : d[1] + 1] == v[d[0] : d[1] + 1][::-1]
    )


def suggest(q):
    words = norm(q).split()
    for i, w in enumerate(words):
        if len(w) < 5 or w in vocab:
            continue
        matches = [v for v in vocab if near(w, v)]
        if len(matches) == 1:
            words[i] = matches[0]
            r, _ = candidates(" ".join(words), True)
            if r:
                return r, "spell"
    return candidates(q, True)


def score(g, gold, ii, ask):
    tok, _, reason = gold.partition(":")
    atoms = tok.split("+")

    def ok(i, t):
        return t in [tags[i], str(i)]

    def allin(h):
        return all(any(ok(i, t) for i in h) for t in atoms)

    auto = len(set(a[i].id for i in ii)) == 1 and not ask
    wrong = auto and (g in "MBX" or not any(ok(ii[0], t) for t in atoms))
    return list(
        map(
            int,
            [
                g != "X",
                any(ok(i, t) for i in ii[:3] for t in atoms),
                allin(ii[:3]),
                wrong,
                auto,
                g == "M",
                g == "M" and ask == reason and allin(ii),
                g != "M" and ask not in ("", "spell"),
                g == "X" and not ii,
                not ii,
                g == "X",
                ask == "spell",
                g in "BM" and allin(ii[:3]),
            ],
        )
    )


def gated(q):
    hits, ask = candidates(q, True)
    return (hits, ask) if hits or ask else suggest(q)


with StrategyBox() as box:
    m = box.metrics
    index(m)
    assert len(keys) == len(a) == 711
    for label, fun in [
        ("A", raw),
        ("L", folded),
        ("B", candidates),
        ("C", lambda q: candidates(q, True)),
        ("D", suggest),
        ("G", gated),
    ]:
        stats = {}
        for j, line in enumerate(queries):
            g, gold, q = line.split(" ", 2)
            query = q[1:] if q.startswith("@") else ru(q)
            ii, ask = fun(query)
            row = score(g, gold, ii, ask)
            split = "dev" if j % 10 < 6 else "reserve"
            for group in (g, "*"):
                stats.setdefault((split, group), []).append(row)
        for (split, group), rows in stats.items():
            print(label, split, group, *map(sum, zip(*rows)))
```

### 10.3 Independently test the relation and the loss of negation

Run this block after section 10.2 in the same interpreter. It only uses the retained in-memory catalogue objects and the prototype functions. Replacing the result order with a sort by title would invalidate the positional fixture. The relation counts and the selection identities are order-independent.

```python
from collections import Counter
from itertools import combinations

for entries in [a, [x for x in a if x.id == "cbr.credit.issuance"]]:
    pairs = {(x.series, x.code) for x in entries}
    print(Counter(
        int((u, j) in pairs) + int((v, i) in pairs)
        for (u, i), (v, j) in combinations(pairs, 2)
        if u != v and i != j
    ))

for stem in ["neftegazovYe", "neneftegazovYe"]:
    hits, prompt = gated(ru(stem + " dohodY federalxnYJ bUdjet kvartal"))
    print([a[i].id for i in hits], prompt)
```

The last two lines of output should be identical under G. The second should have pointed to `non_oil` under the economic interpretation. That discrepancy is a reason to block automatic use.

## 11. A reproducible selection trial

### 11.1 Execute the three paths on a fresh temporary store

Run independently with the same core. The synthetic CSV profile is an external input with a defined mapping. The small reader uses integers because the fixture consists of exact integer billions. Its period selection assumes the declared start and basis of these particular rows. A production reader would have to verify them. The program intentionally uses the original expected set for the two refusal probes and a different obligation for the later six facts. A printed `unexpected` is a failed control.

```python
from tempfile import TemporaryDirectory
from pathlib import Path
import csv, io, statistics, time
from stratbox.core.storage.space import SpaceStore
from stratbox.sdk.space.universe import Universe
from stratbox.shared.data.period_conversion import PeriodConversion, convert_series
from stratbox.shared.data.timeseries import TimeSeries

am = {"a": (100, 260), "b": (90, 240), "c": (40, 100), "country": (500, 1000)}
pm = {"a": (130, 260), "b": (90, 240), "country": (500, 1000)}
patch = {"a": (130, 260)}


def data(obj, method="same"):
    rows = [
        "subject_namespace,subject,period_kind,period_start,period_end,perimeter,metric,unit,measure_kind,scale,value_status,value,raw_token,evidence_ref,methodology_identity"
    ]
    for k, p in obj.items():
        for v, d in zip(p, ["03-31", "06-30"]):
            rows.append(
                f"region,{k},interval,2026-01-01,2026-{d},companies,lending,RUB,flow_ytd,1000000000,reported,{v},{v},{k}-{d},{method}"
            )
    return ("\n".join(rows) + "\n").encode()


def flow(k, p, kind="flow_ytd", rule="difference", periods=("2026-03", "2026-06")):
    s = TimeSeries({"entity": k}, periods, p, "RUB_bn", "monthly", kind)
    return convert_series(s, PeriodConversion("quarterly", rule))[0].values[-1]


def direct(obj):
    return {k: flow(k, p) for k, p in obj.items()}


def collect(rows, who):
    z = {}
    for r in rows:
        k, d = r[who], r["period_end"]
        assert d not in z.setdefault(k, {})
        z[k][d] = int(r["value"])
    return {k: (p.get("2026-03-31"), p.get("2026-06-30")) for k, p in z.items()}


def avg(f, n=21):
    f()
    xs = []
    for i in range(n):
        t = time.perf_counter_ns()
        f()
        xs.append((time.perf_counter_ns() - t) / 1e6)
    return round(statistics.median(xs), 4)


query = dict(
    measures=["issued"],
    entities=list(am),
    projection="facts",
    conflicts="reject",
    period_from="2026-01-01",
    period_to="2026-06-30",
)
print("direct", direct(am), direct(pm), direct(am | patch), direct(patch))
print(
    "missing",
    flow("a", (None, 260)),
    "monthly",
    flow("a", (40, 50, 70), "flow", "sum", ("2026-04", "2026-05", "2026-06")),
)
try:
    flow("a", (100, 260), "stock")
except Exception as exc:
    print(type(exc).__name__, str(exc)[:96])
with TemporaryDirectory() as td:
    path = Path(td)
    with SpaceStore(path, create=True) as st:
        u = Universe(path, st)

        def put(obj, issue, method="same"):
            (ref,) = st.publish(
                "records",
                "world/surveys/test/release",
                {"loans.csv": data(obj, method)},
                metadata={"target": "test", "issue": issue},
                basis="observation-v1",
            )
            return ref

        geo = u.register(
            "mappings",
            "places",
            {"entities": [dict(namespace="region", subject=k, entity=k) for k in am]},
        )
        model = u.register(
            "models",
            "flows",
            {
                "measures": [
                    dict(
                        target="test",
                        metric="lending",
                        measure="issued",
                        unit="RUB",
                        scale="1000000000",
                        measure_kind="flow_ytd",
                        methodology_identity="same",
                    )
                ]
            },
        )

        def build(ref, **kw):
            return u.integrate([ref], model=model, mappings=[geo], strict=True, **kw)

        def lookup(pin, q=query):
            return direct(collect(u.slice(pin, q).rows, "entity"))

        def read(ref):
            return direct(collect(csv.DictReader(io.StringIO(st.read(ref).decode())), "subject"))

        expectations = [
            dict(entity=k, measure="issued", period_start="2026-01-01", period_end=f"2026-{end}")
            for k in am
            for end in ("03-31", "06-30")
        ]
        old = put(am, "morning")
        t = time.perf_counter()
        first = build(old, expected=expectations)
        print("build", time.perf_counter() - t)
        print("snap", first.facts, lookup(first.pin), read(old), old.size)
        narrow = query | dict(period_from="2026-04-01")
        print("Q2 only", len(u.slice(first.pin, narrow).rows))
        print("one", len(u.slice(first.pin, query | dict(entities=["a"])).rows))
        new = put(pm, "afternoon")
        for ref in [new, put(am, "change", "other")]:
            try:
                print("unexpected", build(ref, expected=expectations))
            except Exception as exc:
                print("refused", str(exc))
        second = build(new)
        print(
            "after",
            second.facts,
            lookup(second.pin),
            read(new),
            old.relative_path == new.relative_path,
            old.key == new.key,
        )
        print("db", [(p.name, p.stat().st_size) for p in path.rglob("*.sqlite3")])
        print(
            "cost", avg(lambda: direct(am)), avg(lambda: read(old)), avg(lambda: lookup(first.pin))
        )
        assert lookup(first.pin) == read(old) == direct(am)
        assert lookup(second.pin) == read(new) == direct(pm)
    with SpaceStore(path) as st:
        u = Universe(path, st)
        print("reopen", lookup(first.pin), lookup(second.pin), read(old), read(new))
        print(
            "provenance",
            len(list(u.evidence(first.snapshot_id, next(u.facts(first.snapshot_id))["fact_id"]))),
        )
```

The fixture reuses a logical publication prefix. Its two records references have distinct paths and keys. The same-address issuer replacement in section 7 is an economic assumption. The store test exercises successive retained revisions. It did not contact a live publisher. The times in the example are external to the CSV. A production snapshot would also need the occurrence and receipt timeline described in section 8.

### 11.2 Repeat the fiscal, access and eligibility controls

**Fiscal replay.** From the core root with both root and `src` importable, run the following using the repository's public fixture, pytest and openpyxl.

```python
from datetime import date
from tests.domains_target.minfin.test_matrix import HEADLINES, matrix
from stratbox.domains.russia.minfin import records
from stratbox.domains.russia.minfin.common.national_display import headlines

target = "minfin.fedbud.annex3.quarterly"
values = [(120, 310), (100, 285), (20, 25)]
rows = tuple((*row[:2], str(x), str(y)) for row, (x, y) in zip(HEADLINES, values))
body = records.encode(matrix(rows, target, ("2026-Q1", "2026-Q2")))
rev = [r for r in records.decode(target, body).rows if r["metric"] == "budget.revenue"]
assert [(r["value_basis"], r["period_start"]) for r in rev] == [("ytd", "2026-01-01")] * 2
assert [r["value"] for r in rev] == [120, 310]
print([(k, v[0]) for k, v in headlines(target, body, date(2026, 7, 18))])
```

**Eligibility prototype.** Vary six Boolean checks for comparable perimeter, complete close, compatible scale, common measurement basis, knowledge eligibility and visible input. Cross these with stock versus cumulative flow and March absent, zero or 100. June is 260. Admit subtraction only for cumulative flow when all six checks pass and March is present. The independent count is `64 × 2 × 3 = 384`. The loop returned 382 refusals and exactly two results, 260 with the reported zero and 160 with 100. The checks are supplied to this model. It tests decision logic, without proving that the system can infer the six facts.

**Selection prototype.** The following additional checks specify the saved comparison, visibility projection and acceptance controls independently of any database.

```python
from itertools import product
from collections import Counter
import json

choices = [("P", "all"), ("Q", "rub")]
old = {
    k: dict(
        name="Corporate issuance",
        definition="flow",
        scope="companies",
        method="diff",
        geo="A",
        unit="RUB",
        taxonomy="loans",
        dates=("03", "06"),
        visible=True,
    )
    for k in choices
}
semantic = "definition scope method geo unit".split()


def state(key, cat):
    r = cat.get(key)
    if not r or not r["visible"]:
        return "unavailable"
    if any(r[k] != old[key][k] for k in semantic):
        return "review"
    if r["dates"] != old[key]["dates"]:
        return "coverage"
    if r != old[key]:
        return "display"
    return "same"


def compare(rows, q, n=1):
    allowed = [k for k in sorted(rows) if rows[k]["visible"]]
    hits = [k for k in allowed if q in rows[k]["name"].casefold()]
    return json.dumps(
        [
            hits[:n],
            len(hits),
            sorted({k[0] for k in hits}),
            sorted({k[1] for k in hits}),
            len(hits) > n,
            [rows[k]["name"] for k in hits[:n]],
        ]
    )


new = old.copy()
new["P", "rub"] = dict(old[choices[0]])
new["Q", "all"] = dict(old[choices[1]])
new["R", "all"] = dict(old[choices[0]])
for cat in [old, new]:
    print(
        "explicit",
        sum(k in cat for k in choices),
        "flat",
        len(set(product(*map(set, zip(*choices)))) & cat.keys()),
        "topic",
        len(cat),
    )
changes = [("name", "New"), ("taxonomy", "Other"), ("dates", ("06",)), ("visible", False)] + [
    (s, "other") for s in semantic
]
print(
    "drift",
    Counter(state(k, old | {k: old[k] | {col: val}}) for k in choices for col, val in changes),
)
print("deletes", [state(k, {}) for k in choices])
for cat in [old, new]:
    hidden = cat | {
        ("A", "zz"): dict(old[choices[0]], visible=False, name="Corporate issuance synthetic")
    }
    for q, n in product(("", "issuance", "synthetic", "no-match"), (1, 2, 3)):
        assert compare(cat, q, n) == compare(hidden, q, n)
print("projections 24 equal")
flags = product([True, False], repeat=6)
print(
    Counter(
        260 - x if all(f) and kind == "ytd" and x is not None else None
        for f, kind, x in product(flags, ("stock", "ytd"), (None, 0, 100))
    )
)
```

### 11.3 Distinguish test results from client qualification

**New local runs.** Python 3.12.16, pytest 9.2.0, openpyxl 3.1.5, XlsxWriter 3.3.5 and Qt for Python Essentials 6.12.1 were used where relevant. Set `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`. Run `python -m pytest -q -p no:cacheprovider` from the core root with each group below. These are targeted checks. The complete repository suite was outside this research.

| ID | Selected tests under `tests/` | Result |
|---|---|---|
| T1 | `sdk_target/test_typed_discovery_and_intents.py`, `domains_target/fns/test_indicators.py`, `integration/standard_routes/test_period_conversion.py`, `integration/standard_routes/test_country_projection.py`, `unit/macrobanks/test_apk_native_qualification.py` | 47/47 passed |
| T2 | `domains_target/minfin/test_matrix.py`, `unit/cbr_catalog/test_workbook_roles.py` and three functions of `integration/space/test_universe_transitions.py`, namely `test_agreement_and_conflict_evidence`, `test_expected_gap_is_not_an_unmapped_observation` and `test_paging_replay_is_pinned_to_the_query` | 28/28 passed |

**Client reproduction.** Put both source roots on the import path. Verify the imported core's version and module origin before gathering results. Pass a temporary directory as the workspace root to the ordinary operation registry, build atomic scenarios, run the Qt application offscreen and select each by its stable ID. For each corresponding operation, set the form and inspect visible controls. Use the local execution client on an empty workspace with `discover("analytical_task", limit=3)` and `discover("action", limit=3)`. Close it before reopening.

The offline escrow delivery and recovery test in the Windows execution client exercises complete, unknown and partial cases. Two unmodified invocations passed **2/3 and 1/3**. The first hit the 30-second polling deadline on the complete case. The second hit it on complete and unknown. A separate temporary copy changing only that polling bound to 180 seconds passed **3/3**, with whole test call times of 41.99, 16.28 and 18.90 seconds for complete, unknown and partial. A larger wait demonstrates eventual completion in that run. It cannot certify the original latency limit or attribute the delay to the dependency mismatch. Treat a client timeout as unresolved while the authoritative result is checked.

**Untested boundaries.** Repeat the forms and same three requests in a clean Windows installation using the declared core, then the candidate core, with the original deadline, cold and warm runs and measured time to first result. Test an actual correction on an authorized retained public issue, revocation during playback and a fresh reader on another host. The experiments here used no deployed machine service, hosted Engine, mobile client, application packaging, production rights system, live feed or real forecast decision.

## 12. What to adopt first

### 12.1 Keep the initial product small

**Recommendation.** Keep exact resolution for known identifiers and existing service synonyms. Add one authorized catalogue view covering published bindings, reviewed derived roles, directly inspectable sources and released products, with explicit relationships between them. Start with regional credit, funding and a fiscal example. Offer an offline bilingual search, a small topic tree, economic distinctions on the first screen and an input preview for one selected period. Retain the three kinds of selection in section 8. Support a caller who wants a single calculation without saving anything. The statistical component can perform all of this locally.

| ID | Choice under the same evidence requirement | Setup, mistakes and repeat cost | What would reverse the preference |
|---|---|---|---|
| A | Known source or a fixed workbook list | Lowest preparation. Works well for repeated, closed tasks. Fragile for a substitute analyst when labels move. | Prefer this alone for a stable, known, already qualified series with one reader. |
| B | Folded titles and a curated dictionary | Low software cost, ongoing language review. Improves everyday retrieval. Unchecked scope produced 8 wrong simulated decisions out of 16 on reserve. | Sufficient for a reader who only wants to inspect source descriptions or explicitly pick a known code. |
| C | Topic and search views, typed filters, constrained questions and retained evidence | Higher initial semantic work. Gives a second reader a way to challenge or reproduce the choice. Preserves meaning over new releases. | Prefer this when a decision crosses readers, editions, sources or applications. Simplify the screen if an already confirmed choice is still valid. |
| D | Additional text similarity or learned ranking | Requires evaluation on unseen language, operating costs and protections for text and vocabulary. The spelling trial shows how premature intervention can obscure a real question. | Admit as an optional ranking aid once it improves the correct completed tasks that C still misses at an acceptable cost. Retain the local route. |

A shared vector service, a universal query language, an always-on server, automatic source substitution, one physical database for all users and a separate application for each role can all be omitted from the first design. An issuer folder, a curated dictionary and an explicit result card can be enough for a small group. Omission becomes costly when a user cannot identify a relevant method, understand a gap or reopen the basis for a colleague's claim.

### 12.2 Conditions for accepting a more complex search

**Proposed evaluation, no participant results.** Ask independent analysts to write new requests before seeing suggested terms. Include newcomers, regular authors and a second reader. Use a balanced order of current, dictionary and constrained interfaces on equivalent tasks. Do not repeat the same answer to the same person in the next condition. Have two domain readers adjudicate the intended scope and valid alternatives first. Record disagreement as ambiguity. Keep both new wording for known concepts and unfamiliar subject families. Keep negative controls realistic, including a different type of contract, a neighbouring territory, an excluded population and a policy rate.

| ID | What to measure | Denominator and failure criterion |
|---|---|---|
| V1 | Correct first usable result, elapsed time and interventions | All started tasks, including abandonment. Check source, variant, period, substance and qualification. A matching title alone fails. |
| V2 | Clarifications | Correct necessary questions / ambiguous tasks and unnecessary interruptions / unambiguous tasks. Also measure completion after the reply. |
| V3 | False certainty and absence | Wrong applied choices / applied choices, justified empty responses / all empty responses and rejected unsupported requests / all unsupported requests. Report zero denominators. |
| V4 | Hand-off | Independent readers recovering the exact historical statement, inputs and acceptable next step / assigned hand-offs. Include a moving file, a changed taxonomy and a revoked grant. |
| V5 | Cost and confidentiality | Preparation hours, dictionary repairs, elapsed time, bytes inspected and transferred per completed task, plus paired responses with hidden entries varied. Examine failures separately. |

Compare the same authorized catalogue, task distribution, stop rules and access budget. Accept additional complexity when the estimated benefit from additional correct completions and time saved exceeds maintenance, compute and review cost. For illustration, saving two minutes on 300 monthly tasks returns ten hours. Six hours of curation leave four hours for all other incremental costs at the same labour rate. At 120 tasks the same improvement saves only four hours. A lower task volume can reverse the economic choice. An unauthorized disclosure or silent change of a cited selection is a release blocker for that capability regardless of time saved. The owner chooses operational thresholds. The synthetic sample cannot supply them.

### 12.3 Recommendations for the target model

The Science statements below are conditional arguments. WHAT describes what the analyst should observe. HOW and Architecture identify a possible mechanism and its responsibility. LLD names a discriminating check for later design. No row constitutes an implementation authorization.

| ID | Science and rationale | WHAT | HOW | Architecture and owner | LLD acceptance example |
|---|---|---|---|---|---|
| K1 | A described source, a measured quantity and an available value answer different questions. | Explore a subject before supplying a code. | Connect concepts, variants, calculations, products and issuer material by typed links. | Domain owners supply the definitions. Stratbox projects the catalogue. | Search APK with zero ordinary hits. Find both derived paths and no invented observations. |
| K2 | Similar words can reverse scope or change the counted object. | See why a result matched and what remains uncertain. | Preserve explicit constraints, language, exclusions, validity dates and unmatched spans. Ask on material ambiguity. | Stratbox interprets terms. Clients present and collect choices. | Change oil and gas to non-oil and gas or add “excluding entrepreneurs”. The selected meaning or refusal must change. |
| K3 | Frequency cannot identify an accumulation basis. | See the quarter and exactly the necessary inputs. | Expand periods and controls by admissible method before reading. | Statistical method owner plans. Engine enforces scope when used. | A strict Q2 input filter returns zero. The corrected plan reads two eligible closes for A and yields 160. |
| K4 | Marginal availability cannot prove a joint observation. | Distinguish zero, missing, pending, unchecked and incompatible. | Fix expected tuples, preserve missingness and date each coverage claim. | Domains own eligibility. Providers attest what was checked. | Dropping C gives 3/4 outputs. Restoring a numeric zero gives 4/4. Unobserved regions cannot create a country total. |
| K5 | Projection onto independent axes can enlarge a relation. | A favourite survives newly offered combinations. | Persist explicit tuples, interval, effective definition and policy. Compare the next catalogue before reuse. | Stratbox validates the relation. The saving client or Engine retains it. | Two chosen pairs stay two when the authorized topic grows to five. |
| K6 | The historical information set differs from a fresh estimate. | Reopen the morning note and compare the correction separately. | Bind statement, evidence, display and release basis. Classify full delivery, patch and unknown. | Product owner retains the issue. Providers supply retention guarantees. | Reopen +10, display −20 separately and withdraw the current ranking if only A is known. |
| K7 | Discoverability and authority are independent. | A reader can inspect an allowed summary without seeing hidden names or counts. | Filter before text expansion and paging, recheck access on use and invalidate stale views. | Provider and Engine enforce the grant. Clients reject late responses. | Add a hidden first hit, revoke between pages and switch workspaces before a preview arrives. |
| K8 | A question can be portable across representations when the evidence is equivalent. | Use supplied values or qualified records immediately and ask for an edition when necessary. | Retain a common economic request and explicit evidence limits per execution. | Stratbox owns meaning. Engine binds the executor. | Reopen both editions under their pins. Refuse a changed method and show missing coverage on the narrower edition. |
| K9 | Scoring depends on information time and the chosen actual. | Keep an issued forecast while changing its evaluation or declining the link. | Separate context, formula input and scoring reference. | Forecast owns the issued document and scoring policy. | Preserve 150 with no factual link. Report −10 and +20 against the respective facts. |
| K10 | A view may show only a prefix of a larger result. | See pending inspection or an unresolved execution after a timeout. | Bound continuations and bind each to the same authorized selection and request. | Engine and client share the response contract. | A truncated 137-element projection cannot establish absence from 711 bindings. |

**What changes the recommendation.** If the only intended product is a viewer for a single stable workbook, the source selector and a retained cell explanation are sufficient. If the first independent reader cannot distinguish an old note from a refreshed calculation, give retention priority over more synonyms. If the largest errors remain unsupported modifiers, prioritize negative and exclusion tests over ranking. If a substantial majority of unresolved cases have no indexed method, expand reviewed coverage before changing the search algorithm.

**Keep in research.** The positional fixture, one-character encoding, hand-built patterns, deliberately unsafe shortcut, exact timings, sample sizes, selected test results and failed probes illustrate trade-offs. Keep those separate from maintained product guarantees. Retain the reasoning about admissible scope, evidence, changed inputs and second-reader recovery when consolidating the design. Reassess ambiguous terms, source precedence, evidence retention and automation with domain owners and users.

## 13. External evidence

The following sources were checked on 30 December 2026. Publisher pages can change. Their roles below are limited to the specific distinctions stated. The numerical lending and fiscal fixtures in this study are invented.

| ID | Primary source and the claim it supports |
|---|---|
| S1 | The [Bank of Russia catalogue of placed and attracted funds](https://www.cbr.ru/statistics/bank_sector/sors/) separately describes loan volumes, debt, borrower and loan counts, activity breakdowns and regional reporting for corporate and individual entrepreneur populations. This supports distinct discovery entries. It does not certify any particular downloaded worksheet or the analytical APK formula. |
| S2 | The [ECB description of MFI interest rates](https://www.ecb.europa.eu/stats/financial_markets_and_interest_rates/bank_interest_rates/mfi_interest_rates/html/index.en.html) distinguishes new business and outstanding amounts. It supports the clarification axis in section 4.2. The illustrative weights and domestic coverage are outside that source's role. |
| S3 | [Eurostat's SDMX data query guide](https://ec.europa.eu/eurostat/en/web/user-guides/data-browser/api-data-access/api-detailed-guidelines/sdmx2-1/data-query) describes returning series keys alone and explains why individually listed dimension positions can lack data after filtering. This supports the separation of declared positions and observed intersections in section 6. |
| S4 | The [Bank of Russia key rate series](https://www.cbr.ru/hd_base/keyrate/) identifies an annual percentage and states its calendar-day applicability. This supports the source-discovery example in section 7.4. The empty local result was measured separately. |
