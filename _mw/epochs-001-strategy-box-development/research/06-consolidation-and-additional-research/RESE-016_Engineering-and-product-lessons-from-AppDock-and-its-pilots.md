# Engineering and product lessons from AppDock and its pilots

**RESE-016 · 29 December 2026 · Strategy Box · Analytical workspaces, statistical evidence, forecast review, application design and execution**

**Recommendation for review.** Give an analyst a place to return to a question. From one changed number, let the analyst open the earlier answer, see what changed in the data and the method, try a different assumption and send a colleague a defensible extract. Analytical Workspace shows how to organize that work around a question, its outputs and a reader who may arrive later. Stratbox already has much of the machinery. Its most useful next addition is a comparison that people can save, explain and cite independently of the calculation window.

**Status and evidence.** The independent Forecast package and its initial placement are given constraints. The product choices below are research proposals. Local trials reproduced changes hidden by rounding, identical workbooks with different evidence, a forecast selection moving to another period and a disagreement between a host and its client. The trials also found several places to keep existing Stratbox behavior. The proposed workplace, shared decision service and integrated deployment have yet to be demonstrated together.

## Contents

1. **The working day** — Follow a correction from the first alert to a colleague's answer and see which decisions deserve a place in the product.
2. **Analytical Workspace adapted to Strategy Box** — Turn four application roles into useful actions, a saved question and a return path.
3. **Compare and explain** — Separate movements, revisions, method changes and evidence changes. Test explanations against arithmetic and scope.
4. **From monitoring to an analytical brief** — Reuse one selection for investigation, charts, workbooks, recurring coverage and selective updates.
5. **Forecast documents and experiments** — Combine ordinary documents, optional structured cells, alternatives and limited factual evidence.
6. **Review and issue** — Keep discussions, delegated tasks, decisions, notifications and deliveries intelligible across participants.
7. **Lessons from all seven pilots** — Transfer mechanisms beyond their original settings and identify where the analogies end.
8. **Responsibility and component reuse** — Allocate decisions, qualify independent components and avoid parallel development.
9. **Storage and movement** — Preserve the right original, its evidence and its availability through transfer, editing and replacement.
10. **Execution and recovery** — Choose the smallest executor that can complete the work and resolve interruptions.
11. **Interfaces and documents** — Design a reliable grid, a portable viewer, usable navigation and faithful exchange.
12. **Automation and assistants** — Offer bounded analytical tools and evaluate proposals separately from accepted outcomes.
13. **Local evidence and limits** — Reproduce the comparisons, negative controls and failure cases. Locate the limits of each claim.
14. **Implications for consolidation** — Resolve conflicts, identify open product decisions and preserve the useful reasoning.
15. **Comparative priorities** — Compare value, effort, dependencies and the next test for each major investment.
16. **External technical evidence** — Locate the independent specifications behind narrow technical claims.

## 1. The working day starts with an economic question

### 1.1 What a person should be able to finish

An analyst prepares a monthly regional review. A new publication arrives. The quarterly trade figure looks the same in Excel. The analyst wants to know whether the text sent yesterday remains accurate. A colleague wants a chart, a second colleague needs the exact table that supported yesterday's conclusion, and a forecaster wants to try the revised starting value. Today these requests can turn into four searches through workbooks and several repeated calculations.

The proposed starting screen shows **November regional review**. It offers the last issued brief, the latest checked answer and a separate candidate update. The new issue changed one stored value by 0.1. The ordinary display rounds both numbers to the same integer. The chart may need no visible change. The sentence quoting a decimal needs review. The previous issue remains readable. The forecaster can take a copy of the revised assumption or decline it. Nobody has to launch a complete refresh to answer which number was sent yesterday.

This is an organizing proposal for recurring work. Someone dividing two supplied observations should still be able to call a function, inspect its qualifications and stop. A saved question earns its cost when the choice, result or explanation will be needed again.

### 1.2 Five investments with a measurable user benefit

| ID | Investment | What becomes possible | Existing starting point | First evidence of success |
|---|---|---|---|---|
| U1 | Save a question and its selected baseline | Reopen the result that justified a sentence after the default data changes | Named goals, runs, output uses, snapshots and product editions | A second reader identifies the original, the newer answer and the copy actually sent |
| U2 | Compare and explain | Move from a changed cell to matched operands, contribution, residual and evidence | Observation comparison, qualification, integrated history and workbook audits | A changed method, an absent member and a rounded revision receive different explanations |
| U3 | Follow what changed | Refresh only affected work and present an exception list | Publisher status, source change evidence, reuse and subscriptions | A reference correction reaches a dependent ratio while an independent table remains reusable |
| U4 | Try from here | Explore assumptions, keep a parent answer and show where two paths first diverge | Forecast rules, patches, periods and revisions | Equal year ends still reveal different interim exposure |
| U5 | Ask about this result | Send a scoped view and a question that survives a correction or a closed client | Exact results, local documents, evidence, effects and notification intents | The recipient can answer from a clean profile and the issuer can tell which response counts |

The first two investments make the others easier. An alert needs a baseline. A scenario needs a starting point. A reviewer needs a precise subject. Building three separate histories for those features would duplicate the hardest part of the work.

### 1.3 How to judge a transfer

An AppDock mechanism is useful here if it removes an analyst step, prevents a wrong conclusion, preserves an outcome through a relevant failure, or removes a second implementation with comparable obligations. Evaluate it against the simplest working Strategy Box route. Count new persistent state, owners, operational duties, dependencies and disclosures as costs. Prefer a narrower result when the stronger guarantee cannot be verified.

| ID | Use of an idea | Evidence required to take the next step |
|---|---|---|
| P | Borrow a principle | A counterexample in Strategy Box and a local rule that rules it out |
| A | Adapt the solution under Strategy Box ownership | A named decision, its inputs, a consumer and a check that should reverse the decision |
| R | Reuse an independent implementation | A supported standalone operation, permissible distribution, verified dependencies and replacement or recovery tests |
| C | Connect through an external contract | An exact request and result, capability negotiation, refusal, status inquiry and tested loss behavior |
| H | Use an AppDock facility in hosted operation | A real compatible handoff and a clear statement of which service remains responsible |
| X | Leave it outside | An adequate local alternative, an incompatible promise or a cost with no demonstrated user return |

Throughout, **observed** describes inspected behavior, **tested** identifies a bounded execution, **design** identifies a reasoned candidate from another project and **proposed** describes the Strategy Box adaptation. A successful component test qualifies only the operation exercised. An application can consume a contract without adopting the provider's internal model.

## 2. Analytical Workspace offers four jobs for the user

### 2.1 Preserve the division of work and simplify the entrance

The implemented Analytical Workspace separates Analyst, Batch, Viewer and Web. Analyst lists inputs and can submit a request prepared for it. Batch alone carries the calculator and performs a checked write. Viewer reads completed reports without calculation or submission. Web can read and submit a request addressed to that channel. An input, a pending destination and an invitation to one caller make the handoff observable. This is a useful small experiment in how little each participant needs.

The richer design starts earlier and ends later. An analyst chooses the question, checks the worker's offer, accepts a continuing job, returns to its original output, compares it with another one and issues a restricted table. Some of these are design goals. In particular, a list of current reports does not establish a durable right to recover every historical original. The pilot calculator has a strict three-column grammar, two integer rules, a 1 MiB input limit, at most 10,000 rows and 1,024 regions. Those bounds make the example inspectable. They say little about the right limits for statistical series.

| ID | Pilot role and reason | Proposed Strategy Box action | What to keep local or postpone |
|---|---|---|---|
| AW1 | Analyst can specify work without acquiring all worker privileges | Choose indicators, geography, vintage, calculation and desired outputs. Review substitutions and gaps. Save the question. | Let Python supply exact operands directly. Keep the product free of mandatory invitations and empty placeholder files |
| AW2 | Batch knows the method it can actually execute and the destination it can commit | Prepare a checked plan, estimate resource use, run once for compatible demands, preserve per-output status and show unresolved writes | Use the existing executor in process. Add a continuing worker only for work that must outlive the session |
| AW3 | Viewer can open a report without power to remake it | Read the exact result, qualifications, permitted evidence and comparisons. Offer a specific route to request more detail | Start with read-only projections and an independent file reader. A separate install is justified only by a real dependency or access benefit |
| AW4 | A narrow Web entry can ask for one operation without holding all input data | Open one review, show before and after, submit a comment or a bounded decision and recover the answer | Reuse the same application operations on a small screen. Postpone a general web analytical environment |

Four responsibilities fit in a single desktop application. The same analyst can move through all four. Splitting the client into four compulsory installations would make local work harder and would still leave the calculation and publication rules to be written. Separating a read-only client becomes attractive if it can open an issued view without the analyst's writable data tree, scientific dependencies or active session. Test precisely those absences.

### 2.2 Save the question above the run

A run answers “what happened during this execution?” A question answers “which result are we following, what would change our conclusion and who needs to know?” The proposed saved question is a small, editable application record. It contains references to business evidence. It does not own another copy of statistical history.

| ID | What to remember | Example | What a later change does |
|---|---|---|---|
| Q1 | Economic question, owner and requested use | Which regions account for the change in the quarterly balance? | Editing the title leaves the selection valid. Changing the population requires a new comparison |
| Q2 | Selection rule and resolved membership | Follow a rolling quarter for a dated group of regions. The checked answer records the exact quarter and members | A new quarter proposes a new selection. The old selection stays available |
| Q3 | Measurement and method | Closing balance, reporting unit, coverage rules, mapping edition and allowed substitutions | A new mapping flags a methodological review, even for equal numbers |
| Q4 | Baseline policy and actual reference | Last issued to this audience, manually pinned, or previous comparable period | Updating a default leaves past comparisons pinned |
| Q5 | Desired outputs and obligations | A table and a chart are required. The workbook is optional. A specific release may require all four books together | Failure of an optional format leaves the checked table available. An indivisible set waits for all members |
| Q6 | Findings, notes and unresolved questions | One material correction, one membership change, one paragraph awaiting review | Supersede a finding with an explanation. Keep the earlier quotation |
| Q7 | Follow-up and availability | Watch the next issue. Retain the published result and its minimum evidence until a specified review | Expiry changes available actions. A visible reference cannot promise continued storage |

Keep the definition separate from each use. On refresh, resolve relative periods, cohorts, source revisions, rules and output requests into a fixed selection. Record the resulting run or reuse decision. A comparison cites two fixed results in order. A brief cites the comparison and an audience. The same result can serve several questions. Deleting a personal question should remove its own pins only after checking other retention obligations.

The closest existing UI object is a scenario case, with steps, events, artifacts and logs. A case is useful for tracking one attempt. Replacing the list of cases with folders would leave the analyst choosing a baseline by filename. Instead, group related cases under an optional question and select outputs by goal, role, position and revision. A first-artifact shortcut is especially misleading when a diagnostic, an intermediate and a deliverable all exist.

### 2.3 The first screen and the return journey

**2.3.1 Start.** Offer four entry points in ordinary language. Open a result, investigate a change, ask a new question, or continue a review. Show recent questions with the last issued date, most recent check and unresolved item count where permitted. Let a person paste a table or choose a workbook before creating a managed data space.

**2.3.2 Inspect.** Show a short sample, the source label, publication issue, observation period, units, scope and how the material was obtained. A sample of twenty rows is useful for recognizing a sheet. Show the number inspected and route a later full-input failure to its first failing row. Preserve the sample when a correction is proposed, so the analyst can see what changed.

**2.3.3 Prepare.** Offer the shortest valid action for the question. “Open checked result”, “Calculate from retained records”, “Obtain two missing issues” and “Review a changed method” have different consequences. Show the proposed worker, data that would leave the device, output destination, expected scope, dependencies and cancel behavior only when relevant. If the executor resolves a different vintage or substitutes a method, return to that decision. A precise hidden identifier cannot compensate for a missing distinction in the human preview.

**2.3.4 Work.** Show progress by useful units such as issues checked, regions accepted and workbooks verified. Separate **Stop watching**, **Request cancellation** and **Check original outcome**. The first requires no permission to alter the job. A finished calculation can be ready to inspect while publication remains uncertain.

**2.3.5 Return.** Offer **Open original**, **Open latest checked**, **Open issued copy**, **Compare**, **Repeat on new inputs** and **Create another format** when their prerequisites hold. Save the selected indicator, period, filter and scroll anchor independently of the document. Reopen an older result under present access. If only its receipt remains, explain which evidence survives and what would be needed to reproduce it. Never silently substitute a fresh calculation.

### 2.4 One question can serve several roles without multiplying data

Suppose a monthly credit review requests a national balance, a regional ranking and a note on revisions. The analyst sees the source controls and unmatched regions. A reader sees the chart and its scope. The person accountable for release sees blocked items and the exact view intended for each audience. The forecaster receives at most the approved baseline and its conditions. These projections can all refer to one checked selection. They have different permissions and may have different retention periods.

A dashboard alone is cheap to learn and adequate for a current number. It loses the history of why an earlier answer was selected. A notebook records exploratory steps and remains the strongest choice for arbitrary analysis. Execution order, mutable cells and working files make a notebook alone a poor durable reference for a recipient. A fixed workbook travels well, but a recipient cannot reliably recover the selection from its visible cells. The saved question links the three. It earns a permanent place only if a returning reader reaches the correct answer faster and with fewer mistaken selections than with the existing case list.

## 3. Compare and explain is the first shared analytical product

### 3.1 Ask which difference matters

Four comparisons often occupy the same spreadsheet. The first is a movement between economic periods. The second is a correction to the same period in a later publication. The third is a recalculation under another definition. The fourth compares an expectation with an outcome. Treating all four as “new minus old” encourages confident but incorrect explanations.

| ID | The question on screen | Hold fixed | Allow to vary | Refuse or qualify when |
|---|---|---|---|---|
| D1 | How did the balance move? | Measure, compatible perimeter, unit, basis and vintage policy | Economic period | A reclassification, missing endpoint or incompatible interval breaks the comparison |
| D2 | What did the publisher revise? | Economic coordinates, comparable method and intended observation | Issue or known-at cut | A different reporting population or changed mapping could explain the movement |
| D3 | What did our rule change? | Exact admissible observations and all other assumptions | Explicit rule or reference treatment | A required old input has disappeared or the alternative rule is inapplicable |
| D4 | Why did the forecast change? | Matched forecast concept, horizon and scenario correspondence | Authored assumptions, inputs, overrides or rule set | A renamed scenario lacks a confirmed match or the two documents support only visual comparison |
| D5 | How far was the forecast from the outcome? | Issued forecast, information cutoff, target definition and verification convention | First release or subsequently revised actual | The forecast used later knowledge, an outcome is unavailable or the vintages are mixed |
| D6 | Does this brief need correction? | Exact quoted statement and the precision promised to that reader | New evidence, value or presentation | The cited evidence has expired, the audience differs or the sentence depends on an untracked assumption |

Offer Base and Alternative explicitly. Swapping the pair reverses signed differences and exchanges arrivals with departures. A self-comparison should yield no substantive difference. A switch between first-release and revised actuals creates a second assessment. It must leave the published forecast and previous assessment intact.

### 3.2 Use the existing comparator and add the missing decisions

Stratbox already compares observations by a detailed key, rejects duplicates, retains added and removed coordinates and assesses the comparability of matched changes. It can withhold a delta when methodology fails and show a number with insufficient qualification when evidence is incomplete. A generic spreadsheet diff would lose this behavior.

The gap is the claim a reader can make about a whole pair of results. An unchanged value can sit on a different issue. An observation comparison can be complete for the rows it received while the expected population is still undetermined. An unchanged figure can depend on a new assumption. The proposed comparison therefore performs the following steps.

1. **Fix both selections.** Record the ordered pair of result references, the use being tested, the applicable time policy and the scope the reader is permitted to combine. Confirm the references again on opening.
2. **Resolve comparable members.** Match stable economic identities with dated correspondence. Retain the native keys. Ambiguous changes of territory, unit or classification go to a separate review list. An identifier shared by different reporting bases is insufficient.
3. **Account for the population.** Start with an independent expectation where the question requires one. Display both sides, the match, entrants, exits, withheld members, unresolved mappings and observations missing on both sides. A union alone cannot reveal an omitted member common to both inputs.
4. **Compare the amounts and the evidence separately.** Use the existing decimal and qualification machinery. Also compare issue, availability, assumptions, reference editions, transformations and the represented precision. Show a zero, an absence, an inapplicable cell and a suppressed value differently.
5. **Choose a valid explanation.** Compute contributions only on a permitted decomposition. Preserve a visible unexplained remainder, the tested hypotheses and the facts that would discriminate between them. Keep human explanations attributable and distinct from calculated statements.
6. **Preserve the comparison as a result.** Record the method and accepted pair, restrictions, membership decision, values at calculation precision, explanatory checks and references needed for permitted drill-down. Let a brief cite one finding. Reopening from the brief selects that exact pair.

For a large, already ordered pair, merge two streams on semantic keys. Collect matched, left-only and right-only counts and a bounded set of high-impact changes. An implementation can do this in linear traversal after ordering. Unsorted inputs need an index, a partitioned join or a sort. Only compute a final top list or residual after verifying complete coverage. Bound memory by retaining pages and drill-down references. For two tiny supplied tables the existing in-memory map is simpler.

### 3.3 A balanced total can still tell the wrong story

**Tested with the actual Analytical Workspace calculation.** Each row has a region, signed quantity and unit price. Gross sums quantity times price. The alternative subtracts five units once for every accepted row, including a return. In the table, a pair denotes the values for regions A and B. All amounts are synthetic.

| ID | Input rows in order, written as region, quantity, price | Gross A and B | After charge A and B | Total after charge |
|---|---|---|---|---|
| A | (A, 3, 150), (B, 2, 90), (A, −1, 150) | 300, 180 | 290, 175 | 465 |
| B | (A, 2, 150), (B, 2, 90) | 300, 180 | 295, 175 | 470 |
| C | (A, 2, 150), (B, 3, 90), (B, −1, 90) | 300, 180 | 295, 170 | 465 |
| D | (A, 4, 150), (B, 2, 90), (A, −2, 150) | 300, 180 | 290, 175 | 465 |

**A versus C.** Both totals fall by 15. Both inputs contain three rows. An explanation based on total row count passes in both cases. Applying C's regional explanation to A misallocates five units to each region in opposite directions. Inspect the distribution of charged rows before identifying a regional contribution.

**A versus D.** Even the two complete regional tables agree under both rules. They cannot establish the quantity returned. Without transaction identifiers an analyst also cannot conclude that a particular sale was corrected. The evidence supports a change in observed composition.

**What a recipient can infer.** On the same extract, the two amounts for a region reveal its row count through their difference divided by five. A reader can recover counts even when neither table displays a count. Two separately valid exports may therefore be unsuitable for the same recipient. If extracts differ, that inference loses its premise. Check the combination and its assumptions before serving it.

For Strategy Box this leads to a useful progression of claims. The two tables show a change. The accounting identity checks a total. Verified underlying rows support contributions. A claim about an economic cause requires additional evidence and a suitable method. The interface should show the strongest supported statement and a way to ask for the next piece of evidence.

### 3.4 Show two orders of recalculation when both inputs and rules change

Let the two input selections be A and B and the methods be gross and charged. The four results above give a practical comparison tool.

| ID | Starting point | First change | Second change | Combined movement |
|---|---|---|---|---|
| BR1 | A gross 480 | Change data to B gross 480, effect 0 | Charge on B to reach 470, effect −10 | −10 |
| BR2 | A gross 480 | Charge on A to reach 465, effect −15 | Change data to B charged 470, effect +5 | −10 |

The interaction is 470 − 480 − 465 + 480 = **+5**. The allocation depends on order. If a method owner prescribes one order, label it. Otherwise display both and let the reader see why the attribution is conditional. Averaging the two orderings would assign +2.5 to data and −12.5 to method. That is a convention, with no unique causal interpretation.

This feature is also useful for revised base levels and new forecast assumptions. It requires a method that can legitimately operate on each selected input. A former definition may require a discontinued field. A changed territorial boundary may prevent reconstruction. A counterfactual combination may have been impossible at the historical information date. In those cases show the observed pair, identify the unavailable combinations and withhold the unsupported allocation. Label experimental recalculations distinctly from historical publications.

### 3.5 Make explanatory checks depend on the kind of statistic

| ID | Statistic | Defensible decomposition | Counterexample to a convenient shortcut |
|---|---|---|---|
| M1 | Additive stock by entity at one date | Sum matched changes and explicitly admitted membership effects for an exhaustive, non-overlapping population. Reconcile against a separately supplied total | A national figure can include unallocated balances. A territory and its inclusive parent can both be present |
| M2 | Flow over an interval | Sum disjoint increments or subtract comparable cumulative endpoints with the same origin and definition | A missing month and a switch to quarterly publication can both appear as a blank cell |
| M3 | Rate or share | Reconstruct numerator and denominator or use eligible weights. Separate weight and within-group changes where defined | Unweighted regional means can move in the opposite direction to the overall rate |
| M4 | Price or volume index | Apply the documented chaining, weights, base and revision rules | Adding component percentages has no general accounting identity |
| M5 | Reconstructed quantity | Compare feasible intervals, constraints and the precision they imply. Report sensitivity to assumptions | Equal rounded estimates can rest on different admissible intervals |
| M6 | Mixed forecast and fact | Use a confirmed mapping, horizon, evidence date and agreed actual vintage | A later correction can make a historical forecast look better or worse without changing what the author knew |

For an additive question with comparable, exhaustive groups, define the residual as the independently observed total change less the sum of supported group contributions. A nonzero residual deserves investigation. A zero residual can conceal two offsetting omissions. Verify membership independently. The pilot can use zero in a reconciliation for an absent region under its closed grammar. A missing statistical publication cannot be given the same meaning. A zero contribution for entry or exit requires a defined population transition.

For example, consider rates of 2% and 8% with weights 90% and 10%. The total is 2.6%. Next period both rates fall to 1% and 7%, while weights become 10% and 90%. The total rises to 6.4%. At old weights the new rates give 1.6%. The rate effect is −1 percentage point and the subsequent mix effect +4.8 points. A useful explanation shows the weights, the order and the net +3.8 points. A list of the largest rate increases would be empty.

### 3.6 A five-build trial gives the update screen its vocabulary

**Tested in the national workbook renderer.** Six supplied observations cover three monthly retail amounts, one independently supplied quarterly retail amount, investment and wages. Each additional issue repeats the six rows. Only the first transition changes a number.

| ID | Change in input or selection | Stored observations and evidence | Workbook result | Suggested message |
|---|---|---|---|---|
| K1 | Begin with the July issue through November | Quarter 15,347.7, no earlier issue in this test | Six populated measure cells | Baseline saved |
| K2 | Add August with quarterly 15,347.8 | One stored number changes by +0.1. Six earlier rows superseded | One package member changes. Both quarter values round to 15,348 under the integer format | Revised below display precision |
| K3 | Add September with the same six amounts as August | Twelve earlier rows superseded. The audit evidence changes | Exact same XLSX bytes as K2 | New supporting issue, unchanged values |
| K4 | Reverse input order for all three issues | Same selected values and audit as K3 | Same XLSX bytes | No change for this use |
| K5 | Extend the reporting window through December | Same six populated values. Coverage changes | Three package members differ from K3 | Scope extended, no new populated value |

The monthly observations sum to 15,347.9. The reported quarterly amount is 15,347.8 after correction. Preserve both, their precision and the basis of comparison. The difference alone cannot diagnose its cause. Replacing the official quarter with a computed sum would erase the question the analyst should investigate.

A file watcher could miss K3 and overstate K5. A formatted-cell comparison could miss K2. A value-only comparison could miss a revised assumption. The proposed update screen therefore separates **input**, **meaning**, **number**, **coverage** and **presentation** changes. Several can apply at once. A recipient interested only in a rounded chart can suppress a cosmetic notice while the person responsible for a decimal quotation still sees the revision.

## 4. Turn a publication into a reusable investigation

### 4.1 Route a signal to the questions it can affect

The existing monitoring interface keeps a compact status per publisher family and separate detail. Some feeds report a latest observed day. A richer route retains a checked document. These are different promises. A newer date is a reason to inspect. A same-day replacement can leave that date unchanged. A failed check can leave the last accepted date available.

**Proposed sequence.** Match a monitoring signal to saved selections. Establish which issue or rolling workbook has been observed. Check the actual material under the required scope. If eligible, use the existing source-change evidence and exact accepted uses to locate downstream results. Compare the selected inputs and affected interpretations before proposing another build. Leave unrelated questions undisturbed.

| ID | Event | Smallest useful next action | What remains available |
|---|---|---|---|
| F1 | New link or date only | Inspect the candidate, show the observation time and scope scanned | Last checked answer, with the time of its last successful check |
| F2 | Different bytes, same selected table | Compare the table, source coordinates and qualifications before reusing calculations | Prior answer plus refreshed evidence if justified |
| F3 | Revised cell or new observation | Resolve dependent periods, ratios, rankings, chart marks, quoted facts and optional forecast references | An impact list and the old issue |
| F4 | Updated correspondence or method | Re-evaluate only uses relying on that rule. Include unchanged numbers with changed justification | Both definitions and their applicable periods |
| F5 | Output style or audience changes | Rebuild the relevant representation from retained qualified data and inspect what it exposes | Unchanged calculation and earlier issued copy |
| F6 | Incomplete dependency evidence | Show possible impact, identify the missing relationship, conservatively widen the rebuild or request review | A qualified uncertainty statement. An empty index cannot prove absence of impact |

A first implementation can index explicit references from saved questions and product manifests. It needs no system-wide graph server. Add reverse references to named observations, formula dependencies and cited fragments where they remove a real repeated search. Keep a fallback scan or an explicit unknown when history predates the index. Validate the index with a complete recomputation of selected cases.

### 4.2 Build a useful analyst's desk from small views

**4.2.1 Coverage first.** A matrix of measures by issue or region should distinguish expected, observed, admitted, missing, suppressed, inapplicable, reconstructed, provisional and conflicted. Show counts with the population that produced them. Clicking a gap should lead to its reason and possible next action. Permit a filter for changes since the last issued review and a separate filter for unresolved gaps. A previously unknown obligation entering the denominator deserves its own change line.

**4.2.2 Show the history of one number.** A cell should open the native observation, the transformation, the comparison calendar, the supplying issue and later revisions when available. Integrated data already exposes pinned slices, conflicting values and contributor evidence. A workbook audit can supply a narrower route directly from records. Choose the available route at the selected edition. Where only the submitted document exists, open the exact fragment and state that a numerical lineage has yet to be established.

**4.2.3 Offer analytical views that answer different questions.** Use a small-multiple trend for regions, a revision triangle with economic periods against publication dates, a sorted contribution chart with a separately labeled remainder, a scenario fan of named paths and a bridge between old and new results. For uncertainty intervals show the construction and assumptions. A set of author scenarios carries no implied probabilities. Link selections across chart and grid by semantic coordinate. For every chart provide an accessible table, the exact population, units and period rule. Show a break in series at a material method change.

**4.2.4 Make selections portable.** Save indicator definitions, a dated cohort and a comparator policy as a reusable selection. “Follow these entities” freezes membership. “Follow the largest ten” resolves membership anew each period. A change in the ranking can then be separated into membership and value effects. Keep issuer group separate from economic geography. A publication issued abroad may describe a domestic economy.

**4.2.5 Let a brief cite a calculation.** An analyst selects a row, adds a chart and writes a paragraph. Store each citation with its exact edition, displayed precision, author-confirmed wording and conditions. When a value changes, mark dependent statements as requiring review. Provide **Keep earlier quotation**, **Adopt revised number** and **Show both vintages**. A calculated value can update a draft placeholder. It cannot silently rewrite an issued sentence or validate the reason given in prose.

### 4.3 A recurring review with several products

Use a regional and national release as the first demanding example. Resolve the common regional evidence once. Supply the national product with the admitted national observations and the other required sources. Keep a separately reported country figure distinct from a sum of regions. The current cascade already passes regional evidence to the national calculation. The national-only route can resolve that evidence without opening rendered regional workbooks.

| ID | User request | Safe shared work | Decision that remains separate |
|---|---|---|---|
| RQ1 | Show one country's table now | Select applicable records and evidence | Whether the national definition and scope are met |
| RQ2 | Prepare three regional frequencies and a national book | Reuse the qualified regional calculation and evidence | Whether every required book and every expected measure is present |
| RQ3 | Explain one figure in an issued book | Read the retained observation or contributor evidence | Whether the reader can see the source, only the transform or only the result |
| RQ4 | Send a two-row brief | Reuse selected values and approved wording | Disclosure of the two rows together, their context and the exact recipients |
| RQ5 | Rebuild after a correction | Reuse unaffected verified work, including earlier periods when eligibility holds | Whether the changed scope requires a new comparison, review or issue |

The most valuable convenience is **Create another view**. An analyst should be able to change a chart, write a note or regenerate one authorized extract from an accepted result without collecting the data again. A new interpretation, audience or delivery still has its own checks. If the necessary evidence has expired, the action should explain which layer must be reconstructed.

### 4.4 Give exploratory work a path into recurring work

A notebook user can begin with a table and an expression. When a second analyst needs the result, let the author promote the selected operands, method, parameters, output and one counterexample into a repeatable specification. Capture the execution context and any untracked manual steps. A notebook containing an arbitrary sequence of cells remains useful supporting material. It becomes a repeatable operation only when the dependencies and checks can be stated independently.

Start with three reusable patterns. A **revision review** fixes an observation and compares issues. A **cross-section** fixes a date and compares a defined cohort. An **assumption test** fixes the historical cut and varies selected choices. These templates assemble the same operations. A separate template language would be justified only if actual saved questions cannot express the required differences concisely.

### 4.5 Five questions worth shipping as examples

**4.5.1 Did our peer group actually grow?** Suppose the first list contains A with 60 and B with 40. The second contains A with 65 and C with 55. The published selection grows from 100 to 120. The common member contributes +5, the entrant +55 and the exit −40 under an explicit changing-membership convention. A matched panel shows 60 to 65, growth of 8.33%, alongside headline growth of 20%. If B merely failed to report, the exit explanation is unresolved. The interface should offer **Keep original cohort**, **Compare common members** and **Use each period's membership**, with the denominator and omitted amounts visible. A consolidation change requires a dated correspondence before combining legal entities.

**4.5.2 Did the latest issue change the historical picture?** Open a revision triangle for one series. Down the rows put economic periods, across the columns the publication issues. Mark cells genuinely unavailable at each cut. Highlight the first reported value, the last value known on a named decision date and the current value. Choose two columns to open the comparison in §3. Choose one row to see the revision history. Reusing the same controls for forecast origin and horizon is useful only if the axes state which time each represents.

**4.5.3 Why did a quarterly amount change after a correction to an earlier quarter?** For comparable year-to-date observations 100 at March and 260 at June, the second-quarter increment is 160. Correcting March to 105 with June unchanged gives 155. A dependency index keyed only by the June date would miss the change. The user should see both endpoints, the applicable cumulative basis and the issue pair. Refuse subtraction when the fiscal origin, unit or population has changed without an approved adjustment.

**4.5.4 Was a regional ratio revised by the numerator or by the denominator?** Ten qualifying offices per 100,000 residents yield 10 per 100,000. With the same offices and a revised estimate of 105,000 residents, the density becomes approximately 9.52. The first useful explanation is that the denominator changed. Before attributing the difference, inspect the date of the estimate, the population boundary, the included office categories and whether either quantity was reconstructed. Stratbox already has a specialized preparation route for matching these operands. Use its proof and gaps instead of matching regional names in the client.

**4.5.5 What must change in the weekly brief?** Start with the statements issued last week. Show the sentences affected by a later correction, the charts whose underlying values changed and the unchanged claims whose supporting issue was replaced. Group by topic and recipient. Offer **Prepare a correction for these recipients** after the author confirms the text. Leave unrelated recipients and earlier wording intact. Distinguish an expected issue that has yet to appear from an observed publication whose numeric contents have yet to be processed.

These are proposed user routes. The numerical examples here are constructed controls. They can test a desktop, a notebook and a machine client against the same questions without requiring all three to use the same presentation.

### 4.6 A small contract between the desk and the library

A practical first implementation needs only a few references beyond the existing public operations. Keep the saved-question record in the application. Resolve a request through discovery, preparation and preflight for the chosen resource. For a managed run retain its task and run identities and the named goals, then resolve each output by its role. Existing result operations such as `output_uses`, `primary`, `coverage` and `evidence` describe different aspects. Reopening with `open_result` can recover evidence without guaranteeing that a session-only value remains available. When later comparison is promised, ask for a retained member or an independently recoverable value up front.

For integrated data use `slice` for a bounded table, `conflicts` for competing observations and `evidence` for the contributors to one fact. For a rendered workbook use its snapshot, layout and returned evidence. Route the user's selection to the appropriate owner using the exact result. A new comparison should return an ordered pair, matched and unmatched members, numerical and evidence changes, available explanations, restrictions, a completeness statement and references for further inspection. An output role tells the client which answer to open. It cannot certify that this answer is admissible for the next operation.

The proposed client action **Explain this number** therefore has several honest outcomes. It can show the contributors and rule, show an original fragment without a verified mapping, display only the approved quotation, or explain that the material needed to verify it is unavailable. Each answer is more useful than silently re-running a current calculation.

### 4.7 A correction to the same issue deserves its own action

A final implementation trial found a useful shortcut for development. The ordinary goal requesting retained records successfully saved a monthly register. A different valid table for the same issue then produced an unknown outcome on that route. Both tables worked separately, and the old result remained readable. The lower-level retention operation already supports an explicit expected generation. Supplying the reviewed prior key allowed the correction to be saved. A fresh reader opened **both** values by their exact keys under the same visible path. See X18.

Turn this into **Review a replacement**. Show the prior issue, selected scope, relevant changes, coverage and current generation next to the proposed correction. If the reader can retain the replacement, bind acceptance to that generation. Recheck at commit. A later intervening change invalidates the preview. Keep the prior result available for citation and offer a comparison with the accepted successor. If an earlier attempt is still uncertain, inquire about it before authorizing a replacement.

This design uses a check already available in the storage layer. It requires the caller to distinguish creating a new selection, repeating the same work, intentionally superseding an existing selection and resolving an uncertain previous action. Automatically retrying with whatever generation happens to be current would discard the review the analyst just performed.

### 4.8 Keep this source with my analysis

A useful addition from the AppWeb design is a research desk with two independently addressable panes. On the left, open the exact publication, annotation or methodology passage used at the time. On the right, show the selected extract, resulting series or draft paragraph. A third choice opens the material available today without replacing either side. When the source is revised, the analyst can compare the saved statement and the correction, see the dependent figures and choose whether to revise a draft.

Distinguish a live link, a dated observation, an exact file, a visual capture, a quotation and an extracted range. A captured page can establish the wording a reader saw without proving the contents of a separately downloaded workbook. An issue without publisher-confirmed revision information should be labeled as an observed copy. A retained passage should include enough surrounding context to interpret the number and its unit. Ask separately whether the recipient may receive that context.

Start with an ordinary browser, an explicit attachment or import and an application-owned source reference. Bind the evidence to the selected question at the moment the user chooses **Keep this source**. A specialized embedded view is worth considering only if it preserves a selection, context or approved capture that ordinary handoff repeatedly loses. Requiring a new browser would add a large maintenance burden to a small and valuable research action.

## 5. Forecast documents come first, scenario calculations when useful

### 5.1 Give a workbook a short route to review

An author should be able to open a workbook, include a paragraph, select the material to share and ask a colleague a question. A manually authored document, a pasted table and a formal model are all legitimate starting points. Requiring a statistical match for every row would delay the most common useful action. Requiring a full spreadsheet engine would tie the product to workbook repair and formula compatibility before the first discussion.

The current implementation has typed periods, indicator and scenario keys, decimal input, patch previews, dependency evaluation, validation findings, local draft history, sealed revisions and spreadsheet export. Its fact reader can use an accepted statistical dataset. The desktop has a lending workflow. Those are considerable assets for authored numerical documents. A general workbook intake, approved audience views and multiple independent participants each require further work.

| ID | Author's choice | Preserve | Available actions and limits |
|---|---|---|---|
| FD1 | Submit a document as seen | Original bytes, a frozen view, source location within that original and a note | Cite, comment, return and issue the appropriate view. A visual change is observable without numerical comparability |
| FD2 | Recognize selected ranges | FD1 plus confirmed labels, period roles, unit, scale, scenario, locale, missing tokens and source cells | Preview changes and compare mapped cells. Unmapped content remains discussable |
| FD3 | Enter a structured table directly | Typed entries, authorship, rule applicability and validation | Calculate, check, compare and export. Avoid fabricating a source workbook |
| FD4 | Add selected observations | Exact supplied facts or qualified statistical references with cutoff, basis and permitted use | Show a pinned comparison or drive a declared rule. A later source update creates an offer to revise |
| FD5 | Contribute an issued forecast to analysis | Explicit approved coordinates, scenario, vintage, scope, status, unit, mapping and withdrawal relationship | Compare with an outcome or another approved forecast. Keep the forecast category visible to every consumer |

Use a separate forecast workspace. Its optional `originals` collection preserves received material. Its `records` collection holds confirmed values, coordinates and interpretations, including direct submissions. A transcription can remain temporary unless somebody needs to review or reproduce it. Drafts, review requests, messages, decisions and issued materials have their own lifetimes. Folder placement alone cannot convey any of those statuses. A statistical workspace may accept a selected contribution into `universe` through an explicit operation. Keep private notes, proposals and review history outside the statistical fact population.

### 5.2 Try from here

Economic Simulator asks what a person must keep to resume a decision at a particular day. A useful translation is **Try from here** on a forecast revision or a dated statistical selection. The author sees which history will be held fixed, which assumptions are carried forward and which future exceptions remain active.

1. Choose a parent revision, first editable period and horizon. Freeze inherited facts and rules with their availability dates. Where full reproduction is infeasible, distinguish a retained starting state from a replayable history.
2. Keep the ordinary path separate from dated exceptions. A growth assumption of 8% from January and an explicit April override of 2% are different decisions. Editing the default should preview the periods it leaves untouched.
3. Distinguish an edit to selected entries, replacement of an interval, clearing a value and removing an override to expose the inherited value. Preview additions, changes, deletions, expired overrides and unaffected cells. Preserve an explicit zero.
4. Calculate affected descendants, identify the first changed assumption, first affected result, largest gap and first reconvergence. On a rule change verify the affected set against a full evaluation before relying on incremental work.
5. Offer **Use selected changes in the current draft**. Compare the parent at the time of the experiment with the current draft. Reconcile overlapping edits, recompute affected rules and review the actual changes. Keep the experimental revision available.

A scenario is a meaningful alternative, while a revision records a change in what was stated. “Alternative” in yesterday's report may correspond to “Base” in today's. Let the author confirm that relationship. A case-sensitive name match or physical column position provides weak evidence.

A simple example shows the benefit. Both paths begin with a stock of 100. One adds ten in January and subtracts ten in February. The other remains flat. Both close at 100. The first path has a peak of 110, a gap of ten in January and a reversal in February. The user can distinguish an interim funding need from a change to the terminal balance. For flows, sum the proper interval. For a closing stock, keep the relevant boundary. A fork must not count inherited periods twice.

### 5.3 A working four-cell forecast comparison

**Tested with the current forecast evaluator.** One authored prior-year stock, a growth assumption and a required level rule suffice. No external dataset is necessary. A previous stock of 100 or 120 and growth of 10% or 15% produce the following decisions at full precision.

| ID | Prior stock | Growth | Next stock | Interpretation |
|---|---:|---:|---:|---|
| B00 | 100 | 10% | 110 | Earlier answer |
| B10 | 120 | 10% | 132 | Revised base only |
| B01 | 100 | 15% | 115 | Revised growth only |
| B11 | 120 | 15% | 138 | Revised answer |

The observed difference is +28. Changing the base first gives +22 and then +6. Changing growth first gives +5 and then +23. The interaction equals the base change times the growth change, 20 × 0.05 = 1. A clear brief can say **“The higher starting stock adds 22 at the old rate. The higher rate adds 5 on the old stock. Together they add a further 1.”** This is an arithmetic explanation under a specific rule. It leaves the economic reason for revising the assumption open.

All four evaluations were eligible for sealing in the synthetic example. Full evaluation and evaluation supplied with a previous result agreed on the cells. This makes the comparison a strong first demonstration for the workplace. The display, evidence selection and joint authorization remain proposed. A free-form workbook can still be compared visually when the four calculations cannot be justified.

### 5.4 Keep the connection to facts small and precise

The current fact selection checks a dataset reference and identity, unique matching row, period boundary, unit and scale. The displayed historical cutoff also needs evidence of **when that observation became available**. A December balance corrected in February is still a December balance. It cannot silently become the basis of an assessment of what an author knew in January.

Offer two independent actions. **Insert frozen evidence** brings in the values, their documented meaning, issue, availability evidence and the qualification required for the chosen use. **Check for revisions** evaluates a newer source separately. A user can adopt a new fact into a new revision or retain the older statement. A copied assumption with no substantiated publication time remains an authored input. It can be discussed even when it cannot support a historical information claim.

For evaluation after issue, keep a row per forecast origin, horizon, target and actual-vintage policy. Show signed error with a stated direction, absolute error, coverage and excluded cases. Block percentage error at a zero denominator. Compare models on the same eligible cases and report the excluded population separately. An improved average after dropping difficult targets should be visible. These functions are optional consumers of issued numbers. They do not govern ordinary document review.

## 6. Review, discussion and distribution have different owners

### 6.1 A small review that survives a correction

An author sends a table and note asking Pat to review the 2028 baseline of 117. Pat questions the growth assumption. The author replies, changes the value to 115 and asks again. A late response approving 117 arrives. A useful inbox shows the earlier answer against 117, the new request against 115 and the unresolved question. An entry marked “approved” on the document alone would conflate those facts.

| ID | Record | Who decides it | What the next person needs |
|---|---|---|---|
| V1 | Submitted view | Author and audience policy | Exact revision, view, statement, attachments, recipients and permitted actions |
| V2 | Request for a decision | Review initiator under an applicable rule | Separate request even when the material is identical, named assignee, scope, deadline and replacement relationship |
| V3 | Comment or finding | Attributed author, with its designated resolver | Anchor, original quotation, context, response and open, addressed or closed state |
| V4 | Recommendation | Person asked for advice | Opinion and evidence returned to the original reviewer, who keeps the decision |
| V5 | Delegated decision | Authorized successor within recorded terms | Valid assignment at acceptance, its scope and whether the former reviewer may still act |
| V6 | Release | Issuer responsible for the complete package | Required responses, open blockers, applicable policy, audience, exact contents and supersession |
| V7 | Delivery and follow-up | Channel for submission, recipient for receipt, application for remaining work | Per-recipient evidence, limits of confirmation, outstanding action and any correction notice |

**Default to asking for an opinion.** The initiator retains responsibility. Delegate a binding decision only when a route explicitly permits it. Show the difference in the verb and in the confirmation. A reassignment creates a new interval of authority. Returning to the team later cannot make an earlier delayed response current again. Keep the rejected or superseded response as history when policy permits.

**Anchor the question.** A mapped cell uses revision, indicator, period, scenario and the submitted value. A free-form cell uses original sheet and region plus a frozen fragment. A paragraph uses block identity, quotation and context. Keep the original visible next to a proposed new anchor. A moved row or a rescan can put a plausible different number at the same address. If correspondence is ambiguous, ask for a new anchor while preserving the original discussion.

### 6.2 A task inbox with fewer interruptions

Start with **Needs my decision**, **Waiting for someone**, **Changed since I reviewed**, **Ready to issue** and **Needs investigation**. A person should see the exact remaining action, its owner and the last confirmed state. Group ten changes to a single review into a digest without collapsing ten obligations. Show an overdue assignment separately from a delayed source release.

World Messenger supplies an important distinction. A message can exist after its reference becomes unreadable. Keep one provider conversation where available. Resolve its live report card with the document owner whenever shown. Allow a narrow built-in discussion of an exact revision for standalone use. Bind decisive findings and their resolution to Forecast independently of the presence, retention or ordering of chat messages. A general chat product would add synchronization, moderation, search and account work that a review does not need.

A notification offers a route back. On opening, check the active workspace, intended participant, live request, current subject and permissible action again. A stale message in another workspace must neither switch context silently nor apply a decision. A reminder can disappear without resolving the task. After a device change preserve the task, filter and selected row when still visible. Keep private details out of the system notification unless that channel is approved for them.

### 6.3 Three credible ways to work together

| ID | Arrangement | What can be promised | Cost and stopping condition |
|---|---|---|---|
| CO1 | Detached workbook, note and fixed view | An exact copy and an attributed proposed reply, with the original subject visible | Cheap and useful offline. Independent copies cannot establish one binding order of decisions |
| CO2 | Directory as transport to one designated accepting writer | One sequence of accepted requests and responses with separate receipts, if intake, durability and exclusive acceptance are verified | Requires supervised recovery, partial-transfer handling, duplicate recognition and exclusion of former writers |
| CO3 | Small accepting service with independent clients | Common inquiry, controlled concurrency, live review state and defined offline submission | Operate identity, retention, backup, access changes, monitoring and service continuity. Adopt when simultaneous decisions or unattended use justify the duty |

Use the same decision terms in each arrangement. Make unavailable guarantees visible before submission. A local application can prepare a proposal offline. After reconnection the accepting owner compares the current request, revision, participant and rights. A stale decision becomes historical evidence or an explicit conflict. A merge of two local histories cannot create an authorized approval retrospectively.

### 6.4 Distribute the smallest useful result

Build the recipient view from allowed material. Verify its values, sources where allowed, attached note and links. Review any hidden data, workbook validation sheets, names, charts, caches, comments, embedded sources, document properties and thumbnails that travel with it. Generate a separate representation for a recipient who needs only values. A masked screen is an insufficient test of the delivered file.

A direct local trial selected only Base 100 from two sealed forecast workbooks. A check on the excluded Stress scenario still showed −5 in one book and −40 in the other. The full working export is useful to its author. Treating its selection controls as an audience policy would fail. For a recipient authorized only for Base, vary the excluded values and compare every observable field of the output. Require equality except for documented permitted differences. Review several releases together when they can reveal a hidden component by subtraction.

A live reference, a served edition and a detached copy have different withdrawal limits. An issuer can stop future authorized reads at a controlled service. It cannot assume that copies already delivered have vanished. Tell the issuer which recipients need a correction, what was actually sent and where the outcome remains unknown.

## 7. Seven pilots suggest seven different improvements

### 7.1 The portfolio and its evidence

Analytical Workspace has a working, bounded source implementation. The other six pilots supply detailed design problems and examples. Some have extensive experimental models. The following transfers do not depend on their availability as installed applications. Common pilot organization favors independent products, narrow integration points and extraction tests. That is a useful discipline for Forecast. Replicating an entire pilot directory structure for every small statistical method would add maintenance with little gain.

| ID | Pilot and original difficulty | Transfer to Strategy Box | Simpler alternative and limit |
|---|---|---|---|
| T1 | Analytical Workspace must recover the particular report produced and explain two similar totals | Saved questions, an independent reader, ordered comparisons, separate original and circulated views | A result list suffices for one retained job. Add correspondence between different writers only where they truly decide independently |
| T2 | Economic Simulator can reach the same ending state with different actions and future commitments | Dated forks, ordinary assumptions, exceptions, first divergence, a replayable next step and a visible path back | Copy a document for a one-off alternative. A simulation clock and full event history belong only to models that require them |
| T3 | World Messenger must reconnect while membership and history visibility change | Separate a preview from synchronized history, use revision anchors, retain corrections and reassess access when reopening | One ordered review thread can fit in the accepting store. A distributed messenger is unnecessary for that case |
| T4 | CBPS can observe final settlement, local accounting and notification at different times | Give each delivery a separate disposition, reconcile exact effects and record corrections as new linked acts | A local export can stop at verified bytes. Do not impose a settlement protocol on a personal file |
| T5 | Rover Commons must decide who may act after loss of contact and what actually happened | Separate advice, delegation, admission and observation. Hand over a release task only after excluding stale commands | Use an expected revision for a single local editor. Stronger transfer is needed when two executors could still act |
| T6 | Network Arena serves spectators while protecting timely control and authoritative outcomes | Coalesce progress and chart previews per observer. Preserve decisions, cancellations and final evidence independently | A static report needs no stream. A slow viewer must never hold a producer's decision queue |
| T7 | VPN Client separates control from active use of a shared connection | Let a viewer close without abandoning an accepted calculation. Retire shared readers, caches or connections only after the last valid use | A context manager suffices in one process. Introduce renewable claims only across an actual independent lifetime |

### 7.2 Four less obvious product features

**7.2.1 Return to the first unread finding.** A room showing the newest fifty comments has not established that the previous two hundred were processed. Freeze a high-water mark for a review, advance the read cursor through verified contiguous changes and show new arrivals separately. A user can mark a particular finding read without implying that all preceding ones were handled. On a retention gap request a new snapshot and preserve unresolved local responses. This is most valuable for annual review rounds with many contributors.

**7.2.2 Show the issuing desk what's still owed.** Borrow the separate viewpoints of a payment system. A release accepted by the issuer, queued at a channel and absent from a recipient's view can have three truthful statuses. The desk should offer **Check dispatch**, **Open the issued copy** or **Prepare correction** according to the missing fact. If two identical sends occurred, a reconciled total or a matching attachment cannot establish that the promised single send was respected.

**7.2.3 Offer a live read-only review.** Network Arena gives each observer a bounded stream of replaceable pictures. Apply that to a group reviewing a long regional refresh. Show the current phase and provisional chart, coalesce intermediate updates and label their age. Reopen the exact completed edition independently. Keep the current selection on the receiver's device unless the participant explicitly follows the presenter. A presenter changing the displayed region cannot change a reviewer's outstanding decision.

**7.2.4 Let a handover stop one action without stopping the whole desk.** In Rover Commons a command may be under inquiry while other activity remains safe. Hold the disputed publication position. Let the analyst inspect earlier issues, calculate unrelated regions and prepare a correction privately. For shared resources, combine this with the VPN observation that the number of readers can return to zero after an intervening use. Compare a generation as well as a count before acting on an old idle timer. Test a new read after closing a controller with the cache disabled.

### 7.3 Avoid transferring the pilots' artificial constraints

The studies deliberately provoke difficult interactions. A single authorized worker, a manually prepared destination and a short-lived activation code make one experiment easy to observe. They would be poor defaults for a local analyst. A real-time game can drop a rendered frame. It cannot justify losing a forecast decision. A simulator can replay a deterministic transition. It cannot recreate the evidence of a past delivery. A payment-like reversal can explain an appended correction. It cannot cause an earlier recipient to forget a report. Retain the distinguishing tests and remove the structures that served only the demonstration.

## 8. Give each decision one owner and reuse specific operations

### 8.1 A boundary that survives replacing the desktop

Keep the existing distinction between standard actions, domain methods, execution and caller interfaces. It has survived substantial changes in package organization. Keep the logical application runtime independent of the window toolkit. These are complementary principles. An application can organize several user requests without becoming the author of the numbers.

| ID | Owner | Decisions and evidence to retain | Dependency to avoid |
|---|---|---|---|
| O1 | Stratbox | Publication interpretation, grain, temporal and geographic compatibility, transformations, statistical qualification, comparison and product obligations. Its executor still owns physical analytical work and evidence | Mandatory desktop, AppDock or review-service startup for a statistical calculation |
| O2 | Forecast | User material, confirmed cells, scenarios, rules, notes, revision semantics, review requirements, decisions and issue content | Mandatory statistical catalog, live reference service or full office application to open a submitted document |
| O3 | Engine, the target Strategy Box application runtime | Saved questions, participant context, activity across clients, handoff, durable application requests where needed, scheduling policy, authorized projections and links to the deciding owner | A second analytical graph, duplicated statistical qualification, another record of which forecast decision counts |
| O4 | Desktop | Selection, navigation, editing, local draft interaction, access to files and visible status | A UI callback acting as the only evidence of publication or agreement |
| O5 | Mobile or browser client | Narrow reading, comparison, comment, task return, pending offline work and accessibility for that device | An assumed writable data tree or dependence on a desktop process surviving |
| O6 | Public extension contracts | Access to specifically offered storage, transfer, environments, notification or other facilities under stated limits | A generic extension that silently grants all capabilities of a location |
| O7 | AppDock or another host | Optional launch, package servicing, managed resources, hosted connectivity and execution within its verified offer | Statistical meaning, editorial approval or an implied right to choose a different source |

The Engine is a responsibility. It can start as ordinary application code invoked locally. A service boundary becomes useful when two clients need a common decision or work must survive the initiating application. The Engine may operate the transaction that accepts an approval. Forecast defines what qualifies, and one durable record supplies the outcome. A local Python calculation retains no obligation to create an application session.

### 8.2 Extraction of Forecast is a practical test of component independence

The required initial location is `stratbox/src/stratbox_forecast/`. Preserve the import `stratbox_forecast` after extraction. The existing nested `stratbox.forecasting` implementation and the SDK workspace show the starting point. The separation is incomplete. Direct imports of the existing package still reach shared types and core utilities. The root SDK also exposes the forecast workspace. A change of directory by itself cannot produce independent operation.

**Proposed dependency cut.** Keep document values, period semantics needed for authoring, validation, editing, rules, revisions, serialization and local repository interfaces together. Make internal imports package-relative. Give Forecast its own public entrance. Bind spreadsheet rendering, received-file preservation, local persistence and the optional facts reader at explicit boundaries. A bridge consuming both public packages can translate approved statistical evidence. Do not copy the full statistical calendar, geographic registry or storage engine just to validate one dated assumption.

A period necessary to interpret an authored forecast must travel with the document or have an independently available definition. Conversion from a publication issue to that period belongs with the statistical source. If a truly common calendar remains after testing both consumers, consider an independent small value component. Until then use explicit mappings and shared test vectors. A circular dependency through a convenience re-export would defeat extraction.

The present core package selection covers `stratbox` and its subpackages. A sibling package beside it is a separate supply decision. Source discovery, the active interpreter and a distributed selection can disagree about what exists. Exercise co-located and extracted source layouts, an absent optional package, duplicate discovery and a restarted interpreter. A successful test must open, edit, seal, reopen and explain the same document without statistical imports. With the optional bridge present, repeat at a pinned evidence date and reject a substitution.

### 8.3 Three independent component candidates

**AppLab.** An application can need the exact materials of a prior computation after the original source disappears. A shared store with acquisition receipts, verified edges and explicit retention can save repeated preparation. Selected standalone operations worked in isolation. The collection experiment in §13 shows why a receipt alone cannot guarantee a later load. Trial AppLab outside the statistical core for managing a reusable execution environment or an offline set of material dependencies. Retain Stratbox's accepted observations, applicability and result lineage. Reject a second authoritative catalog of statistical facts. Compare cold preparation, actual retained bytes, failed late loads and recovery after collector activity against a simple pinned directory.

**AppSetup.** Packaging and servicing have a different lifecycle from scientific publication. The checked archive writer detected content replacement under an unchanged file length. It is a candidate for application delivery when the recipient needs its specific checks. The existing source and notebook routes remain independently useful. A packaged application needs installation, interruption and repair qualification before promising managed service. A statistical release should continue to use its own product membership and delivery evidence. Installing a product says nothing about whether a particular report was issued.

**AppRay.** Stable item keys, bounded presentation buffers and delayed-answer handling solve real client problems. The code can be exercised narrowly without a full host. A wholesale UI replacement would introduce toolkit, accessibility and maintenance costs and leave selection identity unsolved unless the application supplies it. Keep a Strategy Box interaction boundary for the subject, command, focus, pending answer and disposition. Trial an isolated buffer or control only where the cost is lower than a native alternative. A later renderer such as Meray should be replaceable without changing a forecast's meaning.

These are peer source components with tested subsets. Independent imports are weaker evidence than supported independent distribution. For each offered operation require a maintained entry, dependency bounds, distribution rights, explicit error behavior, a removal test and an owner for outstanding work. Do not install two suppliers into the same import paths.

### 8.4 The component map for future development

The capabilities below include research designs. A named design is not evidence that a compatible service can be deployed. Each row gives the operation worth obtaining, the Strategy Box decision that survives replacement and a reason to postpone broader integration.

| ID | Component and mode | Useful operation and why | Retained responsibility and adoption test |
|---|---|---|---|
| C1 | AppLink · C/H | Locate an agreed service, deliver a bounded result, reconnect and inquire about the original call | Engine retains the request and original owner. Change route mid-read and lose the first reply. Keep local calls for one process |
| C2 | AppInformation, also called AppInfo · P/C | Explain which environment is executing and which checks were skipped | Record the implementation actually used, scope and observation time. Refuse to infer use from installation. Prefer a small local report before adding a service |
| C3 | AppFiles · C/H | Choose a named resource, read a pinned object, stage an edit and return it conditionally | The selected output and expected prior revision belong to the application. Test a renamed destination and a lost acknowledgment. Keep independent file export for weaker resources |
| C4 | AppTables · C/R candidate | Read a bounded range, show cell evidence, provide edit and recalculation where independently qualified | Domain and Forecast own meaning, periods and adoption. Prove formula, cache, formatting and edit fidelity on the intended workbook class before delegation |
| C5 | AppDocs and AppText · C/P | Write notes, anchor passages across edits, inspect fixed pages and preserve accessible selections | Forecast owns factors and review history. Test Unicode, moved paragraphs and a rescan with a plausible wrong cell. Start with paragraphs and quotations |
| C6 | AppArchives · P/C | Inspect a directory of entries, select an occurrence and plan a recoverable extraction | Keep strict source admission and per-member evidence. Pay for a new reader only for a needed format or measured throughput improvement |
| C7 | AppImages, AppSlides and AppPrint · C | Display source crops, turn an approved comparison into audience pages and recover dispatch to a print queue | Strategy Box owns numbers and disclosure. Compare visible output and embedded content. A queue receipt cannot confirm physical receipt |
| C8 | AppChat and AppCalls · C/H | Reuse a conversation, meeting or live review | Keep requests and formal decisions with Forecast. A participant who can hear the discussion may lack access to the supporting file |
| C9 | AppMail and AppContacts · C | Resolve a person to a reviewed endpoint, draft the exact letter and inquire about submission | Freeze recipients, attachment and wording for dispatch. A changed address or edition needs review. Keep manual handoff where inquiry is unavailable |
| C10 | AppCalendar · P/C | Display expected publications, recurrence, review deadlines and appointments | Publisher expectation, observed release, assignment deadline and calculation order are distinct. A date without a time stays a date. Moving a meeting leaves the order intact |
| C11 | AppNotify · C/H | Deliver a notice and return to the exact task | Stratbox already has durable intents and cursors. The application owns the pending task. Test duplicated alerts and a different active workspace |
| C12 | AppSearch · P/C | Find a measure, issue, discussion or evidence fragment across authorized views | Start with owner queries and bounded indexes. Check counts, ordering, snippets and reopening after withdrawal. The index cannot attest complete history by itself |
| C13 | AppCodes · P/C | Edit an analytical definition and review the combined change without applying it | Method owner validates economic and structural meaning. Saving a configuration cannot authorize execution |
| C14 | AppGraphics, AppStreams, AppSounds and AppPlay · P/X | Retain selected chart objects across redraws, bound live updates and provide optional multimodal cues | Borrow timing and identity principles. Leave media services and spatial engines outside absent a demonstrated need |
| C15 | AppGuard and AppPayments · P/X | Report the scope of an inspection. Inquire about an uncertain operation before acting again | A checked subset has limited scope. Reuse that discipline and the inquiry pattern. Device protection and payment processing belong elsewhere |

A supplier may provide inspection while lacking conditional save, or read-only discussion while lacking historical inquiry. Represent those differences explicitly. Do not treat component selection as a single switch. For example, disabling a grid can remove its visual dependencies while range comparison still needs a reader and decimal arithmetic. Keep a reason for every included capability and test that removing one view leaves the other usable. Also verify the actual delivered contents. A clean dependency diagram cannot establish what was packaged.

### 8.5 Where duplication should end

| ID | Likely parallel development | Keep once | Let each client do independently |
|---|---|---|---|
| N1 | Calendar conversion, grain and eligibility in notebook, desktop and assistant | Statistical method and comparison policy in Stratbox, with accepted evidence | Choose a display date, sorting and localized phrasing |
| N2 | Workbook interpretation in an office component and every publisher | A physical reader can be shared. One source method interprets each business table | Choose a preview, edit affordance and review layout |
| N3 | Generic job manager in every application | Existing execution service for analytical work. One Engine record only for additional continuing application obligations | Display progress and attach or detach |
| N4 | Desktop history, external messages and approval database all decide status | One accepting authority for each review decision and one authoritative publication record | Render inbox, chat link, timeline and correction notice |
| N5 | Report renderer as the only reusable output | One qualified table, comparison or issued view with explicit precision | Render chart, workbook, note or accessible page for a specified audience |
| N6 | Independent AI endpoints that import arbitrary analytical code | Curated operations with checked inputs, bounded evidence and the same effect rules | Choose discovery, dialogue, confirmation and transport |

Reuse can run in the other direction. Strategy Box can offer **compare two approved editions**, **explain one reported cell**, **list expected releases** and **show eligible contributions** to other applications. A caller that wants an explanation should receive its basis and limits without having to reconstruct statistical rules or open the source tree. This is a more useful shared capability than a generic table subtraction function.

## 9. Storage must preserve the evidence the reader needs

### 9.1 Use existing data positions and add references

Keep the external boundary, exact originals, optional readable representations, source records, integrated universe and published views. Keep reference editions distinguishable from ordinary observations. The physical arrangement explains where materials can be found. A source issue, an accepted use, a managed revision, an integrated fact and a report edition each answer a different question.

The existing transition model permits direct source-to-records work and a report from records. It also permits transformations within a position. A calculation can require several logical operations while retaining only the result the user asked for. Making every question traverse every folder would increase storage and delay one-off work. Turning every workbook into an integrated database would add mapping duties for material that might only need review.

| ID | Promise | Minimum reference or evidence | What it does not establish |
|---|---|---|---|
| S1 | Open these exact bytes | Pinned content, length, measurement and a readable retained occurrence | Who selected them and whether they were fit for the question |
| S2 | Show the native statement | S1 or an admitted equivalent, issue and row or fragment evidence | Harmonized meaning or use at a historical cutoff |
| S3 | Reproduce an observation or calculation | Required inputs, interpretation, method, reference editions, assumptions, execution constraints and verifiable output | That this calculation discharged a particular order |
| S4 | Recover the original result | Accepted request, named output position, producing operation, writer decision and exact revision | That the user can still view the body or issue it |
| S5 | Establish which copy was issued | Publication decision, exact member set, audience and rendered representation | Channel acceptance or recipient verification |
| S6 | Confirm receipt | Exact destination, occurrence and recipient-side evidence for the agreed meaning of receipt | That a person understood or agreed with it |

For one local transaction, store related decisions together when possible. A separate store earns its place for independent authority, scale, access or retention. W3C provenance relations are a useful optional interchange vocabulary for derivation, revision and quotation [E1]. Economic grain, applicability and original delivery remain additional decisions.

### 9.2 Fix the output before work can escape

The Analytical Workspace handoff is most valuable under failure. An accepted calculation owes one report. Writer X converts a pending revision 17 to report 18 and loses its reply. The document later becomes 19. The default destination now points to Y. Reading the newest document, reading Y or reproducing identical bytes each answers the wrong question.

For a separate writer, record the accepted request, required output position, chosen writer, operation identity, expected prior state and exact candidate before handing off. The writer must bind its decision back to that operation and position. When reconciling, verify both directions. The original owner must identify the writer's occurrence, and the writer's occurrence must designate the same obligation. A result becomes recoverable by association even when its bytes are currently inaccessible.

Avoid a distributed protocol when a single writer can commit the decision and the result reference together. For a remote conditional update, a strong validator with an appropriate precondition can prevent an overwrite [E2]. It does not by itself identify who made an earlier write after a lost response. If the destination cannot resolve the operation, keep a private candidate, offer creation of a separately named copy where safe and state the remaining uncertainty.

A blank answer at X is insufficient while an earlier message could still arrive. Before authorizing Y, exclude new and delayed registrations at X, obtain a complete account through the cutoff and choose one successor under the current authority. Excluding only known pending operations misses the registration still in transit. If exclusion cannot be established, leave the original position under inquiry. A new exploratory run can have its own position.

### 9.3 Transfer according to the purpose

A recipient may need a number, a reproducible calculation or a workspace with continuing write rights. Offer a **readable extract**, a **reproduction set** and a **controlled transfer** as different choices. Give each a visible contents preview, a check of missing dependencies and a description of what will remain available after the sender closes the session.

For a reproduction set retain the transitive inputs actually required for replay, including definitions and reference editions. Protect them against collection until the receiver has verified its own retention. Separate the ability to check arithmetic from the ability to recover all original sources. A limited packet can be perfectly adequate for review while knowingly incomplete for reconstruction. The AppLab trial in §13 demonstrates why this distinction should be visible.

For transfer of an active workspace, distinguish a new path, a replacement collection and a successor writer. Verify the required old decisions, unresolved effects and retained history in addition to the current files. Check that the old writer cannot accept later work. A restored copy without that exclusion is suitable for inspection until authority is resolved. A fresh reader must recover the same original from the chosen record, even if a new revision has become current.

### 9.4 Keep catalog operations cheap and synchronization honest

Offer bounded listing of summaries independently from opening one exact object. A reader authorized for a particular report may have no reason to list neighboring files. Bind pages to a selection, snapshot, ordering and authorized view. Resume from a verified last key or restart after a change. A preview of the last rows cannot establish contiguous synchronization.

Use a cache for replaceable projections and an authoritative store for decisions. Cache keys should include the relevant scope, source identity, rules, rights context and transformation where these affect the answer. Reject an unverified partial download. On withdrawal, expire affected views and indexes and check access on reopen. A refreshed permission filter can hide unauthorized records but cannot recover records absent from a stale index.

Keep local transactional state under a supported custodian. Copying a live database into a shared folder is insufficient evidence of coherent multi-client operation. SQLite explicitly requires same-host participants for its write-ahead logging arrangement [E3]. That is a constraint on a proposed deployment. Other local database modes require their own assessment. A directory can instead carry completed immutable packets to one accepting process.

## 10. Run as little infrastructure as the promise permits

### 10.1 Choose a lifetime before choosing a location

| ID | Environment | First useful operation | State that must survive | Fallback or boundary |
|---|---|---|---|---|
| L1 | Python | Compare supplied rows or evaluate one document | Only what the caller explicitly retains | No mandatory profile, host or network for pure work |
| L2 | Jupyter | Prepare a fixed selection, run and inspect each goal | Verified inputs, result references and any pending effects outside the kernel | A fresh kernel checks bound sources, dependencies and result availability |
| L3 | Colab or another temporary session | Run a bounded task and inspect a compact summary | Exported selection, outputs and the required evidence before session loss | Disclose temporary storage. A saved notebook cannot promise that its working files survived |
| L4 | Independent desktop | Resume a question, work on a private forecast, open a checked edition | Local settings, durable user material and any supported continuing requests | Allow authoring without the statistical root whenever the requested action permits it |
| L5 | AppDock-hosted desktop | Accept the offered workspace and requested role, then perform one useful application action | Explicitly admitted resource bindings and links to retained outcomes | Reject an incompatible handoff. Offer separate independent startup without replaying a hosted request |
| L6 | Supervised shared operation | Accept one review response or issue a complete set | Ordered decisions, receipts and a tested replacement procedure | Detached proposals when no common writer is available |
| L7 | Continuing or remote worker | Finish a job after the requester leaves | Durable acceptance, inputs, budget, outcome inquiry, cancellation and retention | Keep work local if the worker lacks permission, capability, continuity or an acceptable transfer cost |

Differentiate computation next to large data from sending a whole workspace. Transfer a small checked query to an eligible worker and return a bounded result when supported. A remote route has to cover preparation, queueing, transfer, calculation, verification and the cost of retaining or removing the material. A fast worker on the wrong side of a data boundary is ineligible. A small repeated query on local records may be cheaper even when a remote computation is faster in isolation.

### 10.2 Share the physical work and preserve every logical answer

Stratbox already separates commands, operations, scenarios and cascades from the physical execution graph. Keep named goals and role-specific output uses. Group compatible acquisitions, workbook reads and parses by verified inputs, method, relevant options, guards and use restrictions. An analyst who requests both a table and an archive copy can receive the table even when the archive writer fails, unless the original promise requires both together.

A measured offline case used eight equivalent goals. One request admitted one extraction. Eight separate requests admitted eight. The resulting datasets agreed. This supports assembling a single explicit multi-goal request for related desk views before investing in a persistent shared cache. It does not justify sharing acceptance, delivery, cancellation or authority. Keep independent failures localized and release a transient value only after its last valid consumer.

Use memory directly for small values, bounded streaming for bulk data, a temporary material reference for a large intermediate and durable retention only where the user needs later recovery. Test memory, staged bytes, file handles and idle cost alongside elapsed time. A fast first preview followed by a stalled exact answer is a poor improvement.

### 10.3 Put a limit where contention actually occurs

A local service can enforce its own parallelism while the workstation is overcommitted. The simultaneous test in §13 held six actions in two services with limits of three each. Budget the shared bottleneck. Give independent, low-volume sessions a conservative explicit split. Where utilization matters, a common local executor or resource owner can issue bounded permits. The second option improves utilization at the cost of dependence on the allocator and cleanup after interruption.

Use distinct constraints for remote requests, CPU work, memory-heavy workbook expansion, staging and exclusive destinations. A general worker count cannot express the memory cost of decompressing several wide books. Reserve capacity for cancellation, status and reconciliation while intake is full. Prevent a long background refresh from occupying all slots needed for a small interactive request. Test under the same mix with one, many and disconnected observers. Measure time to first useful answer, complete verified outputs per unit time, worst waits, peak memory and resources still held after close.

### 10.4 Treat the reply, the job and the delivery as separate outcomes

A request can be proposed, accepted, executing, complete for some positions and still uncertain for one write. Do not encode every combination in a single status. Retain the requested unit of completion, each required position, the active attempt, accepted result, external effect and reply delivery where promised. An optional image can fail while a required table is complete. A worker trying to write two positions can remain active after both positions appear complete. Exclude late effects before declaring recovery finished.

| ID | Observation | Next safe action | Why |
|---|---|---|---|
| J1 | Request prepared with no handoff | Edit or submit the reviewed proposal | No external duty has yet been accepted |
| J2 | First answer lost | Query the original owner using a reference chosen before submission | A server-assigned identifier contained only in the missing answer is unusable |
| J3 | Accepted worker outlives window | Reattach and inspect accepted inputs, progress and remaining outputs | Client loss alone says nothing about job cancellation |
| J4 | Calculation finished, save uncertain | Preserve the candidate and reconcile the exact write | Recalculating cannot settle an earlier external effect |
| J5 | Save confirmed, notification failed | Retry or investigate just the outstanding notification | The verified report remains authoritative |
| J6 | User cancels after issue | Show the committed result and handle a separate correction or withdrawal if authorized | A canceled wait cannot undo a prior issue |
| J7 | Evidence expired | State which fact cannot be determined. Escalate that action for review | Neither absence of a log nor current equality proves a historical decision |

For recurring work, identify the occurrence by the schedule, intended period, governing calendar and applicable inputs. Two waking schedulers can submit one due event. A later month is a different obligation. Define whether missed occurrences are skipped, aggregated or processed separately. Keep the scheduler outside the numerical library. The accepting owner decides whether the particular order exists.

## 11. Make the selected subject survive the interface

### 11.1 The grid must follow the economic coordinate

A user selects the second annual cell in a 2027–2029 lending forecast. Switching to years and quarters moves 2028 to the sixth column. In the tested desktop view, the selection stayed in the second column, now the first quarter of 2027. Editing at that point stored 12.5 in the quarter. The annual input remained absent. The view change alone made no edit.

This is a strong reason to adapt AppRay's distinction between the identity of an item and the control displaying it. The application already knows a forecast cell's indicator, scenario and period. Preserve that key with the document revision and view generation when navigation, paste, validation or a dialog begins. After sorting, filtering, expanding periods or receiving a newer revision, find the same key. If absent or ambiguous, clear the edit target, keep uncommitted text recoverable and announce the change. A late callback must satisfy its original preconditions before it can apply.

| ID | Interaction | Required user-visible behavior | Test that distinguishes it |
|---|---|---|---|
| I1 | Expand periods or switch scenario | Keep the exact cell if present, otherwise require a new target | A still-valid column index now names a different period |
| I2 | Paste a rectangular range | Preview recognized headers, units, decimal convention, overwritten entries, cleared cells and blocked targets | Swap two headers, include an ambiguous date and put a protected fact inside the rectangle |
| I3 | Edit a value with a competing formula | Show entered and derived values, who controls the output, discrepancy and consequence | Change authority without changing the displayed number |
| I4 | Return from a chart or a finding | Restore the selected entity, economic time, baseline and comparison. Keep a fallback when a row has disappeared | Reorder a ranking between opening and returning |
| I5 | Confirm publication | Present the exact audience, reviewed subject and consequences. Retire a stale dialog without losing the draft | Change recipients or replace a sheet while confirmation is open |
| I6 | Work through keyboard or speech | Give accessible names, current row and column, unit, status, edit mode, error location and a deliberate exit | Move focus while a delayed answer or announcement from another document arrives |

Keep navigation distinct from editing, as illustrated in the W3C grid guidance [E4]. Provide a clear indication of keyboard focus and a separate indication of the active economic selection. Both must survive virtualization. Give row and column headers to assistive clients even when a cell is rendered alone. Test short and long localized labels, narrow screens and magnification. A warning conveyed only by color or sound is insufficient. Verify the visible, spoken and committed subject separately on the intended platforms.

### 11.2 What belongs in shared client logic

The current desktop composes case, event, artifact, background, assignment, preference and execution services. Its execution adapter already provides useful discovery, preparation, analytical reopening and bounded artifact access. Keep those operations and move toolkit-independent interpretation of the results behind a client contract. A portable client can ask for a page of questions, an exact result, a comparison, a review subject or the disposition of a request. Native controls, focus management, file selection and background restrictions remain platform-specific.

A mobile reader can start on one finding. Show old and new values vertically with units, periods, source dates and the reason a delta is unavailable. Offer **Ask**, **Recommend**, **Review** or **Open evidence** according to the active task. Keep filters and position when returning to the list. Save an offline reply against the original request. After process eviction recover the draft and reconcile any submitted operation before enabling another send. A phone need not run the full statistical executor.

### 11.3 Document engines should prove the property the analyst needs

A table reader can retain a formula and its stored result even when the result is stale. An editor can preserve formula text and discard its cached value. A chart can have its own data. Keep separate claims for original bytes, cell text, stored number, independently evaluated result, visual representation and approved meaning. The openpyxl documentation explicitly limits formula evaluation [E5]. The numerical example in §13 shows the practical consequence.

Offer **Inspect original**, **Extract confirmed selection**, **Create an analytical workbook** and **Return an editable original** as separate operations. The last carries the highest fidelity cost. Test formulas, named ranges, external dependencies, charts, styles, dates, merged cells, hidden content and recalculation for the specific document class. If preservation is uncertain, provide a new workbook and retain the original. A reusable physical reader should return a bounded cell record with source coordinate, displayed form where established, raw token, stored type, formula, stored result, number format and warnings. Let source-specific methods and the user choose the interpretation.

For archives keep the strict ordinary admission route. A future inspection-only tool can select one duplicate member by archive identity and occurrence where the format permits it [E6]. Require an independent destination plan before extraction. Preserve member lineage and limits on expanded size. A convenient filename is an unsafe substitute for the selected occurrence in a multi-member publication.

For notes, slides and reports, keep text blocks and cited facts separate from rendered pages. A source rectangle on an earlier scan supports a quotation of that edition. A new scan must reestablish the target. For a live presentation freeze the audience sequence independently from presenter notes, private corrections and the desk behind the window. An export that hides a series visually but retains its data is a working document until qualified for distribution.

### 11.4 Make search useful without duplicating the catalog

Start with owner-provided searches for measures and aliases, publications, saved questions, issued results and review tasks. Return the type of hit, applicable dates, status and a safe route to the exact item. Group a measure's evidence, judgments and outputs without presenting all of them as equivalent search results. Distinguish no matching item, a partial search and an unavailable source where disclosure permits the distinction.

An external search provider earns its cost when cross-document retrieval or latency improves measurably. Test an edited title, a withdrawn issue and a conversation that outlives its document. A hit can remain meaningful while the linked source is inaccessible. Revalidate counts, ranking, snippets and cached thumbnails as well as the final open. For a small workspace an owner query and a recent-items list are usually easier to verify.

## 12. Give assistants useful analytical operations with bounded authority

### 12.1 Offer the same work a person can inspect

The existing SDK has discovery, preparation, invocation and bounded machine projections. The desktop has a history projection. These are useful starting points. The Model Context Protocol (MCP) defines tools and structured results [E7]. It does not choose economic definitions, decide which comparisons are meaningful or authorize an issue. Place an optional MCP adapter at the application edge. Use the same typed operations for a notebook, a human client and an authorized assistant.

| ID | Proposed operation | Result useful to a person or agent | First refusal or qualification |
|---|---|---|---|
| AI1 | Find candidate measures | Bounded choices with definition, unit, grain, periods and coverage | Ask for a distinction between stock and flow or two compatible-looking series |
| AI2 | Inspect a saved answer | Exact selection, baseline, missing obligations, evidence availability and next page | Return a bounded summary when the underlying material is unavailable |
| AI3 | Compare two authorized results | Ordered pair, differences, denominator, explanatory checks, residual and links | Decline a joint view that reveals an excluded component or relies on incompatible scope |
| AI4 | Trace one cell | Native observation, transformation, permitted contributors and knowledge date | Mark missing steps. Avoid claiming reconstruction from a value alone |
| AI5 | Propose an alternative or a paragraph | Draft change, affected periods, references and unsupported statements | Leave acceptance, approval and dispatch with their explicit owners |
| AI6 | Check an outstanding action | Original request, current known disposition, observation time and permissible next step | A missing reply leads to inquiry, with no automatic resubmission |

Return a stable selection identifier, result role, precision, coverage denominator, completeness of the page, continuation and unresolved limitations in machine-readable form. Reserve enough space for the critical disposition even when detail is truncated. If essential evidence cannot fit, return an explicit limited answer with a continuation. A preview is unsuitable as an equality key, a complete event history or an authorization record.

### 12.2 Independent review without a second source of truth

A person or another agent can review a comparison under a narrow assignment. Provide the exact subject, permitted observations, allowed proposals, budget, deadline and return route. Treat an agent-to-agent task as a means of obtaining a proposal. Forecast or the statistical owner still checks whether the proposal satisfies the assigned question. An unavailable reviewer leaves the original material useful to a human.

Record the proposed action before deterministic checks and the admitted action afterward. Use paired examples differing in one fact. In one pair a revised baseline arrived before the forecast cutoff, in another just after. In a third the total balances but one territory is missing. In a fourth the subject is identical but the review authority expired. Measure supported recommendations, incorrect proposals, successful interventions, erroneous admissions, missed useful work, abstention and the cost of obtaining evidence. An assistant that always abstains can have zero unsafe actions and zero analytical usefulness. A guard that catches every bad proposal can leave the quality of the proposer unknown.

### 12.3 Allow recovery without exposing a complete workspace

Provide an optional diagnostic summary with selected context, active implementation, time of observation, resource class, operation, failed obligation and recovery choices. Distinguish prepared, installed, loaded and actually used code. Distinguish untested, skipped, unavailable and failed checks. Keep private values, paths and free text out of a routine report. Let the user inspect a support bundle before release. A suggestion returned by a helper requires ordinary validation before it can change a setting or retry work.

The visible log is a convenience. The decision journal, the notification queue and historical result evidence need different retention and recovery rules. A failed support export should not reverse a successful publication. A successful support export cannot supply a missing economic qualification.

## 13. Local evidence, reproduction and limits

### 13.1 Scope of the checks

Local implementation trials used Linux and CPython 3.12.16 with temporary data. The Stratbox implementation tested at `d3eed4092de9501077d9d34f57994a5a07298420` was unchanged in `e7ce5b7171359d9e91e4bf9d280035308e475854`. The latter adds research relevant to independent Forecast operation. Desktop and AppDock findings concern the corresponding implementations examined on 29 December 2026. Other project names describe the capability assessed. The synthetic rows below can be recreated without private material.

The focus was on decisions that could change the recommended product. A controlled calculation establishes what the exercised implementation returned. A structural check establishes a dependency or a mismatch. A finite state model tests a proposed rule against selected event orders. None alone demonstrates deployment, user adoption or service reliability.

| ID | Executed scope | Result | Boundary |
|---|---|---|---|
| X0a | Forecasting, parallelism, physical reuse, effect claims, concurrent observations, notification consumption and member reads, recovery, shared managed execution, cancellation, product failure, notification and persistent profile tests | 154 passed on the complete repeat with source imports available to child interpreters | Selected tests only. In the initial environment two crash probes stopped before exercising the code because their child could not import Stratbox |
| X0b | Desktop test suite with both source trees, PySide6 Essentials 6.12.1 and offscreen Qt | 42 passed. A standalone main window could be opened and closed with an explicit development root | No installed host required for the suite. This configuration does not establish a supported standalone installation |
| X0c | Adversarial comparisons outside those suites | The following trials distinguish states the ordinary successful examples can conflate | Both suites emitted a dependency deprecation warning. Neither passing suite proves cross-project compatibility |

### 13.2 Analytical behavior

**X1. Regional explanation.** Encode the four extracts in §3.3 as UTF-8 CSV with the header `region,quantity,unit_price` and lowercase region tokens. Run both actual pilot rules. The three-row A and C extracts give equal gross pairs and equal charged totals with different charged pairs. A and D give equal pairs under both rules despite different quantities returned. The isolated report encoder retained the visible equality for A and D. No installed application or live transport was needed. This tests the precision of an explanation, independently of whether storage succeeds.

**X2. Observation comparison.** Supply two fully assessed synthetic stock rows for subjects A and B on the same first-of-month date, values 100 and 0, the same currency, scale, perimeter, definition, method and reference. Invoke the existing `observations_compare` mechanism with ordinary settings. Change one aspect, repeat in reverse and inspect changes, qualifications and output assessment.

| ID | Perturbation | Observed result | Required interpretation |
|---|---|---|---|
| X2a | Compare with self, then change only dataset issue | No changes in either case. The latter has a different dataset identity | A no-change answer about rows leaves a question about origin open |
| X2b | A becomes 110, B leaves and C arrives at zero | +10 for A, opposite sign on swap. Two one-sided entries with no delta. Assessment complete | Report the membership change independently of the net movement |
| X2c | Replace method identity only | Two failed comparisons with no delta and partial assessment | Preserve the break despite equal visible values |
| X2d | A becomes 110 and reference identity is removed on both rows | +10 and 0 marked unqualified, assessment unknown | Keep a diagnostic calculation separate from an admissible explanation |
| X2e | Replace perimeter | Two removals and two additions with no delta, assessment complete | A completed difference listing leaves the joint population unresolved |
| X2f | Add an estimation assumption to both otherwise identical rows | Different dataset identity, no listed changes and complete assessment | Compare use conditions independently. The equality shortcut precedes the matched-operand test |
| X2g | Change only the raw token of both rows | Two changed rows with comparable zero deltas | Separate source representation changes from numerical movement |
| X2h | Repeat an identical key | Duplicate grain refused | Keep the refusal until a domain rule disambiguates the rows |

These observations support a new comparative result above the existing function. Expanding one global equality key to include everything would produce unhelpful numerical alerts after a purely documentary change.

**X3. Workbook update.** For §3.6 use the national renderer with three monthly retail amounts 4,912.1, 4,844.4 and 5,591.4 for January through March, the first-quarter retail value specified there, quarterly investment 6,634.6 and wages 106,979. Compare a July input, July plus August, all three issues, reversed issue order and the extended end date. Read each workbook independently with openpyxl 3.1.5. Compare economic coordinates and stored numbers, format strings, uncompressed member contents, whole bytes and returned audit. Cell AD20 on the quarterly sheet carried the revised value in this layout. The integer display conclusion follows from its format. Native spreadsheet rendering was not tested. No external publication was requested.

**X4. Forecast interaction.** Construct one Base scenario with 2027 stock, 2028 growth and a required 2028 level rule, use decimal inputs and verify against multiplication by one plus growth. Check all four combinations in §5.3 with full evaluation and with a previous evaluation. Agreement on these inputs supports the desk demonstration. It cannot certify arbitrary dependency invalidation.

**X5. Revision identity and action identity.** Create two independent local databases with the same document, one stock cell at 100 and draft version zero. In one history apply the submitting caller's patch to 110 and disregard the response. In the other let a different submission apply identical content before the caller. Reopen each database. Retrying the first draft's patch conflicts in both. The stored versions, values and sealed revision identities agree. Undo produces version two at 100 in each. The model protects the expected draft version. It has no separate actor history in this test. Equal final content cannot identify whose request took effect. Preserve local optimistic editing and add an operation receipt only when that distinction is promised.

### 13.3 Computation, memory and lifetime

**X6. Shared extraction.** Use the synthetic complete monthly register fixture, 2,919 bytes and eleven rows, in a fresh offline managed space for each trial. Supply the same material for named records goals with the same issue and profile, window one and persistence of originals, records and reports forbidden. Compare one multi-goal request with a loop of single-goal requests in one space. Verify every returned dataset identity and count admitted extractions. Two runs of each configuration gave the following observation.

| ID | Goals | Extractions together / separate | Together, seconds | Separate, seconds |
|---|---:|---:|---|---|
| X6a | 1 | 1 / 1 | 1.30, 0.74 | 0.86, 0.69 |
| X6b | 4 | 1 / 4 | 1.06, 1.36 | 5.06, 4.02 |
| X6c | 8 | 1 / 8 | 0.75, 0.98 | 6.96, 9.34 |

The times include request processing and result access after opening the space. The configuration order was fixed, the machine was shared and the sample is small. The extraction counts and equal identities establish reuse. The timings are descriptive. They cannot isolate parser cost or predict throughput for distinct goals or large releases.

**X7. Resource scope.** Submit twelve individually sealed, non-shareable commands. Each holds one worker, one network unit and one storage-write unit behind controlled release events. Distribute them round-robin across the specified services, wait for the intended number to start, inspect simultaneous holds and release them. A single service at three held three. Two services at three held six. Two at two and one held three in total. Every command returned its own value. The commands consumed declared accounting units without performing network writes. The test measures the scope of a budget. Physical network capacity and cross-machine enforcement remain untested.

**X8. Tail of a log.** Generate 100,000 numbered 128-byte ASCII lines. Return the final 300 using the desktop whole-file reader, an AppRay buffer limited to 300 lines and 512 KiB fed as a stream, and the same buffer fed a final 512 KiB suffix. Three trials per method produced identical text. Median peak traced Python allocations were 30,402,454, 113,511 and 1,842,286 bytes respectively. Streaming cost more time in this trial. At 5,000 lines the whole-file route used 1,523,350 bytes compared with 1,842,342 for the fixed suffix. Prefer adaptive reverse blocks for initial display and a bounded live queue thereafter. Handle split encodings, oversized lines, rotation and omissions explicitly. Traced Python memory excludes other memory and the experiment did not measure perceived UI latency.

### 13.4 Components and interoperability

**X9. AppLab custody.** Use three fresh local stores. Admit a four-byte raw table and a four-byte derived table with the raw table as parent. The repeated identical operation was reused. The same key with changed contents was refused. Exporting and importing both passed content and required-edge checks. Transferring only the derived table passed a byte check, failed a claim of full ancestry and remained partial after another transfer. Retaining only the derived object still left one object eligible for collection in the source preview. In a separate two-object trial, collection between acquisition and retention removed both. Lookup of the original receipt still succeeded while the late hold failed. Protect the required set through handoff, either with combined retention or by excluding collection over that interval.

**X10. AppSetup and AppRay.** Prepare an archive inventory containing an empty directory and an entry with bytes ABC. A timestamp-only change reproduced identical ZIP bytes. Replacing ABC with XYZ under the old inventory was refused without leaving the destination. A headless view validator accepted identical cell labels with distinct row keys and a valid selection. It rejected duplicate keys and a missing selection. Selected AppLab, AppSetup and AppRay operations imported without starting the host or toolkit. These tests establish narrow reuse potential. Qualification of a package, native installer, accessible desktop and cross-platform byte identity remains open.

**X11. Managed launch.** Check the desktop declaration against the host schema and typed admission, then inspect the declared activation target. The declaration passed, but the inspected Python module required an import binding where the desktop used a distribution binding. Substituting a source import binding for that target in memory made static inspection succeed. This is diagnostic evidence. The two forms can have different installation requirements.

A separate runtime test compared the desktop activation fixture with the host's schema and typed reader. The local client accepted the fixture. The host required an identity for the available data root and a payload digest policy for each of two runtime packages. Supplying the three missing fields with conforming synthetic values made the host accept the input and caused the desktop to reject the newly supplied identity. Disabling the root and removing its path and identity exposed the remaining client disagreement on the package policy. Matching contract labels hid the mismatch. A separate cross-project validator stopped on an unavailable imported helper. The desktop's declared core dependency also selects an earlier core than the one used for these tests.

The next test should produce the actual offer and pass the same bytes through schema validation, typed producer and consumer, semantic binding, application entry and one useful operation. Include an absent statistical root, a read-only resource, incompatible fields and the released package combination. Do not ignore unknown fields to manufacture compatibility. Keep the compatibility check at the host edge.

**X12. Workspace movement and lost reply.** Moving an unchanged temporary tree changed the local execution client's path-derived workspace identity. Creating a different tree at the former path restored the earlier identity. This describes path binding only. It does not show that independent artifact checks were bypassed. In an isolated host SDK pipe trial with the response writer closed, the first save had an unknown outcome. Repeating on the lost channel reported channel loss. Only one save frame was observed. No real writer received it in this trial. Recovery needs an independent query to the responsible owner.

### 13.5 Review, file fidelity and machine views

**X13. Grid and disclosure.** The Qt test used the first editable row in the lending panel with annual columns 2027–2029. At zero-based column one, switch to years plus quarters. The model expanded from three to fifteen columns. The original key was at column five. Input `12,5` at the surviving index went to 2027 Q1. Separately, create two sealed documents with Base 100, Stress entered annual 100 and a derived closing rule based on December 105 or 140. Export only Base and the annual period with note, facts and derived values disabled. Read every worksheet. The main grids agreed. The check sheets disclosed Stress, December and different discrepancies. This exercises the semantics of the working export. It does not demonstrate a deployed permission failure.

**X14. Workbook and archive controls.** Use XlsxWriter 3.3.5 to supply two numeric cells and a sum formula with an explicit cache. The triples (760, 420, 1180), (770, 420, 1180) and (770, 420, 1190) yielded residuals 0, −10 and 0 when the two inputs were subtracted from the stored sum. The Stratbox cell reader retained formula and cache. Re-saving in ordinary formula mode through openpyxl preserved all three expressions and left all three cached results absent. The independent arithmetic is valid for this formula only.

Create a ZIP with two same-named entries containing different rows. Ordinary Python name lookup returned the second in this experiment. Occurrence reads recovered both. The selected-only Stratbox path accepted distinct names and rejected identical names, case collisions and canonically equivalent spellings of an accented name. Retain the stronger ordinary gate. The experiment covers selected cases and no broader archive compatibility claim.

**X15. Machine projection.** Hold amount 153 and row count 17 constant. Vary edition, unit, population and information date independently between two choices. Feed ordered mappings with amount and rows first into the Stratbox machine projection. At item budgets two through six the sixteen inputs produced 1, 2, 4, 8 and 16 distinct outputs. The limited replies explicitly indicated truncation. An independent bounded report projection likewise produced a single snapshot over seventeen rows valued 1 through 17 while additional top-level context varied. A valid 16 plus 1 page transfer reassembled. Eight changes involving revision, offset, repeated key, amount, snapshot, total, count or premature ending were refused. Transport verification can be excellent within its contract and leave statistical identity untested.

**X16. Desktop history.** Give one visible case ten notices followed by a failure. Ask the desktop history projection for one case. It returned ten events, omitted the failure, excluded free text and supplied no further case offset or continuation for the omitted event. In another trial read the newer of cases A and B, add newer C and use offset one. B appeared again. Bind pages to a stable cut or restart on change. State child completeness independently and keep the decisive outcome outside a truncated excerpt.

### 13.6 A finite handover model

**X17. Which participant was allowed to issue?** Enumerate all 720 permutations of six distinct events. X and Y are deliveries of the same original command to writer A. F closes A to that command. C checks the complete history only if F already occurred. G grants authority to B only after a valid C. N is B's attempt. The protected position begins empty. Early events have no implicit retry. A can fill an empty position before F. B can fill it once after the valid grant.

An independent expectation selects A if the earlier of X and Y precedes F. Otherwise B wins only if F, C, G and N occur in that order. All other histories leave the position empty. The full model gave 480 A, 20 B and 220 empty outcomes. Dropping B's empty-position check produced ten double issues. Ignoring the cutoff for A produced **zero double issues yet 238 wrong histories**. Merely counting duplicates would have missed the second failure entirely.

This exhausts the chosen six-event model. It provides no estimate of incident probabilities. It assumes one common position and complete inquiry after cutoff. It does not establish network behavior, authenticated identity, persistent fencing after restore or the correctness of a deployed service. A real trial should add delayed registration, an independently restored writer, two potential successors and a lost acknowledgment.

### 13.7 A same-issue replacement through two existing routes

**X18. Compare, accept and reopen.** Use the same eleven-row synthetic register fixture as X6. Call the original material A. For B double all numeric counters in the total, legal-entity and individual subgroups while retaining the same date, headings and geographic rows. Select profile `R3`, issue 10 November 2026 and the result `records`. Use fresh offline spaces between cases, reopening the same space between successive requests within a case. One selected aggregate changes from 14,930 to 29,860.

| ID | Control | Observed outcome |
|---|---|---|
| X18a | A or B alone in a fresh space | Both succeeded with one retained member each |
| X18b | A followed by A with retention requested twice | Both succeeded and returned the same content measurement |
| X18c | A then B, B then A, or A then B with a renamed goal | Second request returned `unknown`, no retained member in its result and `acceptance.coherent_outputs_missing`. The original reopened with its earlier value |
| X18d | A retained, B requested as a transient table | B succeeded without a retained member. The original remained readable |
| X18e | In a separate space, retain A and prepare B transiently. Call `retain_records` with the table's own scope and profile, first with an empty expected generation and then the original member key | The first call raised the same missing-output diagnostic. The explicit generation succeeded with a distinct key and the same visible path |
| X18f | Close the space and reopen the first managed run, then read both pinned members | The original still returned 14,930 and the replacement returned 29,860 |

For this supplied-material route the ordinary save invokes retention without a prior generation. The empty generation is defined for creation. The user-facing unknown result did not explain how to review a correction. The trial supports a separate replacement action and more precise diagnostics. It does not establish that an unknown result is always a conflict, that every provider can replace safely or that other statistical profiles follow this exact route.

### 13.8 Claims that remain open

The work did not qualify native Windows delivery, a running AppDock installation, a mobile client, a live MCP or agent-to-agent service, network storage, enterprise-scale concurrency, an external messaging channel, a native office recalculation engine or recovery after loss of a machine. Selected modules were exercised directly in temporary environments. Several proposals originate in design analysis and reduced examples. Costs and priorities below are judgments tied to the named uses. No user study or production benchmark was conducted.

## 14. Decisions to carry into knowledge consolidation

### 14.1 Resolve the tensions explicitly

| ID | Tension | Recommended resolution | Evidence that could change the choice |
|---|---|---|---|
| K01 | A universal interface versus a small Python library | Share economic decisions and result semantics. Require only the state needed for the promised use. Add saved questions at the application level | A repeated calculation needs continuing authority even for a supplied, side-effect-free pair |
| K02 | One organized data hierarchy versus a separate document product | Give statistics and forecasts separate workspaces and a common vocabulary for declared transfers. Allow original-only forecasts and direct statistical records | A demonstrated joint transaction cannot be satisfied by an explicit approved contribution |
| K03 | Standard operations versus specialist calculations | Keep a common lifecycle and ports. Assign each source interpretation and applicability rule to its domain. Give cross-source formulas their own stated assumptions | Two independent consumers require identical treatment, yet their decisions drift despite common tests |
| K04 | Complete provenance versus practical reading | Offer explicit levels of access and reproduction. A frozen issued view can remain useful after detailed evidence expires | A use requires complete replay. Increase retention before promising that use |
| K05 | A central analytical database versus independent products | Use integration for recurring joins, contributor evidence and conflicts. Keep a direct qualified records-to-report path | Repeated joins, inconsistent mappings or evidence costs justify materialization |
| K06 | One generic execution model versus operator autonomy | Use one analytical executor for the work it already understands. Add application ownership only for obligations extending across people or sessions | A shared decision, restart or sustained workload cannot be handled by the current placement |
| K07 | AppDock standardization versus independent operation | Select roles and capabilities explicitly. Bind optional host services at the edge. Maintain an independent test route | A specific hosted feature has a qualified cost or usability advantage. Keep its promise scoped to that environment |
| K08 | One attractive screen versus a correct action | Preserve the economic subject through every presentation, including speech, notifications and delayed replies | Native toolkit behavior proves sufficient under all subject-switch controls for a given view |

AppDock's most useful discipline is to test where two well-designed parts must agree. Its rich vocabulary of duties, allocations, receipts and independent owners can become expensive when applied to a direct calculation. The inverse risk in Strategy Box is that a working action, a successful run or an attractive book gets treated as evidence for a broader claim. Give each handoff a question that a downstream consumer must answer. Remove machinery that never changes that answer.

### 14.2 Preserve concrete knowledge by the question it answers

| ID | Knowledge role | Material worth preserving after review | Failure case that must remain intelligible |
|---|---|---|---|
| KA | About | One working day through a revision, a scenario and a colleague's response | “Yesterday's report” can mean the original, the latest or a circulated copy |
| KW | What | Open, compare, explain, try, ask, issue and recover, with the exact promised result | A completed calculation can leave a required delivery unresolved |
| KH | How | Current callable routes and proposed choices, with explicit differences in availability | A source status check discovers an issue but supplies no accepted observation |
| KR | Architecture | Statistical, forecast, application, client, extension and host decisions, each with a responsible owner | A client can display a decision it lacks power to make |
| KL | Low-level design | Only after review, specify exact subject matching, effect lookup, cursor continuity, retention and acceptance conditions | Two permitted local choices combine into an impermissible disclosure or double issue |
| KS | Science | Derivation, alternatives, assumptions, experimental controls, counterexamples and uncertainty | A reconciled total can have the wrong contributors. Equal endpoints can conceal a different path |

Begin with the scientific argument and a disconfirming example. Convert a recommendation into a product commitment only after deciding its scope. Keep a tested current route separately recognizable from the target. An earlier package diagram can preserve a useful dependency rule after its package names disappear. An older hosted design can still be useful while its activation contract fails. Neither should define current behavior without the responsible implementation and an exercising consumer.

### 14.3 The first product trial

Give two analysts and an independent reader a six-observation release like §3.6. First let them work with a folder, the current case list and Excel. Repeat with the proposed saved question, change list, evidence drawer and brief. Alternate the order across participants. Use separate but equivalent fixtures to avoid testing memory. Include a correction below display precision, an unchanged reissue, a changed population with a zero residual and an inaccessible source.

Ask each participant to identify the original figure, explain the strongest supported claim, prepare one changed paragraph and retrieve the exact issued copy after the default advances. Interrupt one response and replace a forecast revision during review. Measure time to the first defensible answer, wrong-baseline choices, repeated acquisitions, unsupported explanations, accidental target changes, incomplete recoveries and actions requiring help. Record accessibility and offline failures separately. A mistaken issue, wrong-subject edit or out-of-scope disclosure blocks the corresponding promise irrespective of speed.

If a saved question merely adds setup, default to the exact-result viewer and offer saving only on return. If the majority of time is spent locating the correct issue, prioritize discovery and baseline selection over a richer calculation engine. If a reader cannot identify the statement being approved, improve the submitted view before adding more workflow options.

## 15. Comparative priorities and sequence of verification

### 15.1 How to read the priorities

**P0** protects the integrity of a near-term promise or delivers the first recurring analytical workflow. A gate applies only to the route making that promise. **P1** expands useful work after that foundation. **P2** depends on a demonstrated external demand, operating capacity or measurable saving. **Outside** identifies an intentional boundary. Effort is relative. Small means one bounded decision or client change, medium spans a producer and a consumer, and large requires several owners, persistent change or continuing service operation.

| ID | Proposal and mode | Applicability and expected effect | Cost or tradeoff | Condition and next test | Priority |
|---|---|---|---|---|---|
| P01 | Save a question and reopen an exact answer · A | Recurring analysis. Fewer searches and wrong baselines | Medium. Reference lifetime and selection revisions | Recover original, current and issued results after changing defaults | P0 |
| P02 | Compare and explain · A | Statistical and forecast reviews. Separate numeric, membership, method and origin changes | Medium. Independent population and eligibility rules | Pass X1–X4 and X18, swap, self-comparison and omitted-member controls | P0 |
| P03 | Review the recipient view independently · A | Any distribution. Prevent hidden working material from traveling with a selected table | Medium. Separate renderer and inspection | Change an excluded scenario and compare the complete recipient output | P0 before restricted sharing |
| P04 | Preserve semantic focus and delayed-action targets · P/A | Desktop, later mobile. Prevent an edit to the wrong period | Small to medium. View generations and explicit fallback | Repeat X13 with sorting, paste, speech and a stale dialog | P0 |
| P05 | Independent Forecast authoring and optional factual input · A | Python and applications. Open and review without a statistical workspace | Medium. Dependency cut, document interpretation and launch tests | Reopen the same revisions in both layouts with statistical imports absent | P0 |
| P06 | Freeze a submission, ask and recover one answer · A | Two-person review. Preserve decision scope through revision | Medium locally, large with a service | Two clients, changed question, lost reply and an expired delegation | P0 for review |
| P07 | Exercise actual producer and consumer at launch · C/H | AppDock-hosted desktop. Detect incompatible delivery before release | Medium. Cross-project qualification | Pass declaration, target, activation, real launch and one analytical result as one set | P0 for managed launch |
| P08 | Group related goals and budget shared resources · A | Workbooks and parallel notebooks. Less duplicate work and more predictable contention | Small for batching, larger for shared enforcement | Repeat X6 and X7 on representative large files with cancellation and slow readers | P0 for grouping, P1 for shared limits |
| P09 | Link monitored changes to saved questions · A | Regular reviews. Investigate affected measures without rebuilding everything | Medium. Dependency completeness and fallback | Detect a same-day replacement, a changed mapping and a genuinely unaffected table | P1 |
| P10 | Revision triangle, contribution chart and cited brief · A | Research and management reporting. Reuse an answer across media | Medium. Precision, accessible tables and citation checks | Reconstruct the cited statement from a clean authorized reader | P1 |
| P11 | Try from here, dated exceptions and paired recalculation · A | Scenario planning. Make assumptions and interim risk inspectable | Medium. Rules, invalid branches and conflicts | Verify the +28 example and two equal endpoints with different paths | P1 |
| P12 | Verified issue, delivery and notification inquiry · P/A/C | Repeated distribution. Resume only outstanding obligations | Medium to large. Provider-specific evidence and expiry | Interrupt before and after each commit and transfer the unresolved duty | P1, required before unattended issue |
| P13 | Shared read-only viewer and bounded inbox · A/C | Independent readers, mobile and browser. Reduce workspace and data requirements | Medium. Independent access and outage behavior | Open exact views with no calculation packages, survive eviction and reject stale actions | P1 |
| P14 | Machine evidence and curated read tools · A/C | Automation and analytical assistance. Reuse verified comparisons with fewer unsupported answers | Medium. Paging, disclosure and evaluation | Repeat X15–X16 with an explicit continuation and preserved terminal fact | P1 |
| P15 | Environment explanation and bounded diagnostics · P/R | Notebook and desktop support. Distinguish a missing prerequisite from skipped checks | Small to medium. Scope and redaction | Change the loaded implementation and interrupt log collection | P1 |
| P16 | Independent AppLab or AppSetup operations · R | Repeated offline preparation or managed application delivery. Potentially lower duplication | Medium to large. Supply and retention duties | Show lower total cost than simple independent supply and pass X9–X10 after restart | P2 |
| P17 | External table, document and communication providers · C/R | Specialized editing, collaboration or exchange. Avoid implementing an office suite | Large for fidelity and unavailable-provider recovery | One fully qualified operation at a time with a working independent alternative | P2 |
| P18 | Continuing executor and AppLink route · C/H | Work that must survive logout, multiple simultaneous users or expensive data movement | Large. Availability, authority, transfer and handover | Prove fresh-reader recovery, bounded resource use and exclusion of the old writer | P2 unless continuity is required now |
| P19 | Full messenger, universal installer, game engine, network controller or mandatory host · X | No demonstrated improvement for the core analytical workflow | Large and continuing | Reconsider only a named operation with a missing user benefit | Outside |

### 15.2 What to build and challenge first

1. **One analyst, two issues, one answer.** Use existing records and workbook evidence. Open a prior result, compare it with a correction, inspect one contribution and write a cited paragraph. Prove a second reader can distinguish the three changes in §3.6. This is the first useful product trial.
2. **One author, one reviewer, one replacement.** Open a document with no statistical workspace, select a table and note, revise a value during review and recover the original reply. Qualify the receiving view and semantic edit target before adding workflow routes.
3. **One recurring task and one interruption.** Link a monitored publication to the analyst's selection, batch compatible work, verify its scope and interrupt one delivery. Reopen from a fresh session. Measure duplication, progress under contention and recovery cost.
4. **One external capability with a removal test.** Choose the most expensive remaining duplicate operation. Verify both the actual handoff and what the user can still do when the provider is removed. Qualify the managed launch separately whenever it is offered.
5. **One independent remote participant.** Add a continuing authority only for the obligation that cannot be met locally. Require a live trial of cutoff, inquiry, client loss and handover before relying on that obligation.

The strongest product result is a short return journey. A reader can point to a sentence, open the exact comparison that justified it, inspect what changed, test an alternative and ask the responsible person about a specific revision. The underlying data, execution host, application and communication channel can then evolve independently without changing the question the reader is able to answer.

## 16. External technical evidence

| ID | Specific claim supported | Primary reference and limit |
|---|---|---|
| E1 | Derivation, revision and quotation can be distinguished in a provenance model | [W3C PROV-DM, component 2](https://www.w3.org/TR/prov-dm/#component2). These relations do not define statistical comparability or issuance |
| E2 | A state-changing HTTP request can require a matching representation validator to avoid overwriting a concurrent change | [RFC 9110, section 13.1.1](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1). Historical operation inquiry requires a further contract |
| E3 | SQLite write-ahead logging depends on processes sharing the same host | [SQLite, Write-Ahead Logging, overview](https://www.sqlite.org/wal.html#overview). The statement concerns this mode and supplies no deployment qualification |
| E4 | Grid navigation and interaction inside a cell require distinct keyboard behavior | [W3C WAI, Grid Pattern](https://www.w3.org/WAI/ARIA/apg/patterns/grid/). The web guidance informs the interaction tests. Native behavior still needs direct verification |
| E5 | Reading or writing an Excel expression through openpyxl does not calculate the expression | [openpyxl, Using formulae](https://openpyxl.readthedocs.io/en/stable/simple_formulae.html). Cache observations in X14 are local experiments |
| E6 | A ZIP entry can be opened by its member object to distinguish duplicate names | [Python, ZipFile.open](https://docs.python.org/3/library/zipfile.html#zipfile.ZipFile.open). Admitting those entries for economic use remains a separate decision |
| E7 | Protocol tools can describe their inputs and return structured content | [Model Context Protocol, Tools, 25 November 2025 specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools). Tool structure supplies neither economic validation nor delegated authority |
