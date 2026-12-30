# Recurring forecast rounds and team review

**RESE-021 · 30 December 2026 · Strategy Box**\
Forecast authoring, contact selection, review assignments, decision authority, distribution and evaluation

**Recommendation for review.** In June, open May's issued table and note, choose **Start June**, drop in the author's new workbook and send the differences to a named contact. Keep one question about Q3 open even if the row moved. Give the contact a way to ask two specialists for conclusions, wait for their replies and decide personally. Offer **Distribute this issue** once the approved copy is fixed. A colleague opening the May link in July should still see 150 and the reason it was issued. Copying the workbook, the green approval mark and last month's mailing list together would give that colleague three unreliable answers.

**Finding and status.** The anchor for continuing work is the earlier issue, with a separate record of unfinished obligations. The authority to issue and the permission to send each representation have their own lifetimes. In local trials, matching cells by address made at least one error in every one of 192 three-round layouts. Looking only at direct replies would have let a manager finish too soon in five of 24 event orders. A simulated bulk mailing had three uncertain outcomes, two of which had already taken effect. This is research. Existing implementation, synthetic prototypes, calculations and proposed behavior are distinguished below. There were no human trials, live mailings or production deployments.

## Contents

1. **The next round** gives two people the shortest useful route and identifies decisions left to the owner.
2. **Existing behavior** identifies where drafting, review, launch and delivery currently stop.
3. **May through July** follows three unlinked books, their notes and the colleague who takes over.
4. **Opening and carrying work forward** compares four starting points and records the fate of each object.
5. **Recognizing selected numbers** measures matching effort and errors under layout changes.
6. **Preserving the author's intent** tests recalculation, explanations and the effective result.
7. **Building one position** separates section assembly, competing paths, panel changes and editorial adjustments.
8. **Working through contacts** follows an assignment down two levels and back to the person responsible.
9. **Deciding on a particular copy** tests replacements, disagreement, delegation, retries and deadlines.
10. **Reading and resuming** shows the inbox, outgoing work, comparison and offline recovery.
11. **Distributing the issue** tests separate mailings, recipient scope, partial outcomes and corrections.
12. **Adding actuals** reconstructs the morning note and evaluates forecasts against two releases.
13. **Records and Universe** compares three numerical routes and isolates a failed contribution.
14. **Placement and portability** tests what travels with the material and what needs a decision history.
15. **First useful delivery and consolidation** sets qualification tests and assigns the proposed responsibilities.
16. **External evidence** identifies the specific public examples and protocol limits used here.

## 1. What should happen when June starts

### 1.1 The route for two people

Alex works in a spreadsheet. Kit needs to decide whether to use its base and alternative scenarios for planning. Alex selects the relevant area, includes the headings and one paragraph, chooses Kit from contacts and previews exactly what Kit will see. Kit opens that copy, asks whether 150 covers April through June, reads the answer and records a decision. An authorized issuer fixes the approved material for that purpose. In a two-person team Kit can hold both responsibilities under an explicit rule.

Next month Alex can replace the source workbook and review the differences against the issue Kit authorized. Keep the last published position, the current working branch and the request awaiting an answer independently accessible. A single “latest” shortcut loses at least one of these when all three differ.

The first useful action needs **zero economic mappings**. The first automated statement that the same forecast moved from 150 to 152 needs an identified measure, scenario, target, unit, comparable coverage and two confirmed occurrences. The first forecast error also needs an eligible outcome. There is no reason to make the earlier actions wait for the latter.

### 1.2 What the team can rely on

| ID | Conclusion supported by the exercises | Choice still belonging to the owner |
|---|---|---|
| A1 | A fixed table and note support discussion, including an unclassified cell. A row number fails as a durable economic identity. | Which selections require formal interpretation before issue? |
| A2 | Closing an assignment to prepare advice and casting the responsible person's vote have different effects. | Who can require advice, waive it, delegate authority, settle a material objection and release the result? |
| A3 | The same forecast content can recur. Distinct requests can ask different questions about it. | When may an unchanged, independently approved component be reused? |
| A4 | A distribution may partly succeed. A recipient list can change while the number stays fixed. | Which audiences, senders, representations, group rules and correction procedures are permitted? |
| A5 | The score can change sign without a forecast edit. | Which cutoff, horizon, outcome vintage and loss rule answer the team's question? |

**Proposed default for the trials.** Require a fresh answer for each formal request. One designated coordinator issues after all required positions agree, required consultations finish and blocking concerns are disposed of. Each circulation needs a covered audience and presentation. A previously authorized distribution rule may satisfy that requirement if its conditions still hold. These choices make the examples decidable. They do not establish a universal voting or communication policy.

## 2. What the current implementation can establish

### 2.1 Reproduction boundary

**Inspection and new runs.** Stratbox main at `6f295b84e247739e44fecb9c604bd538d5999608` reports `26.1229.1437`. Relative to `bfbdbed42082d1916ea52bad9930103cae0e6f59` only the three neighboring studies changed. Strategy Box Windows `0.2.1` at `4348d8f3e23bd2c2787feda81d4edade282a8b6a` declares core `26.1221.2053` in both its dependency and AppDock package declarations. A second isolated source tree at `0a0a2221beb101f61cd0d88dd2c71c8e427d636d` supplied exactly that core. The Forecast implementation, SDK module and Forecast tests had no file differences between these two core selections.

Runs used Linux, CPython 3.12.16, SQLite 3.55.0, openpyxl 3.1.5, pytest 9.2.0 and, for the editor, PySide6 Essentials 6.12.1 with the offscreen platform. Each interpreter loaded the selected core from its own source root. The shortest client run created a three-year lending draft, entered 150 into annual 2027 and recovered it at draft counter 1 in a new application object in both configurations. This annual stock was a client check. The quarterly flow in section 3 uses a separate definition.

| ID | Behavior owner and test | Result and boundary |
|---|---|---|
| B1 | `src/stratbox/sdk/forecasting.py`, local repository, rules and evaluation. Run `tests/forecasting/` and the Windows `test_windows_forecast_edits_reopen_and_recalculate` together. | **9/9 per core** including heading paste, conflict on stale draft, calendar rules, concurrent drafts, accepted history, undo, reopening and exact export. Local entry and sealing work. |
| B2 | Windows `ForecastApplication`, `ForecastPanel` and `ForecastTableModel` | Local editing, paste, notes, discrepancy decisions, revision list and export. The panel rebuild can change the selected period. See section 10. |
| B3 | Windows entry and activation context contract tests using the pinned source selection | **10/10** with synthetic launch contexts. A delegation test substitutes the downstream main function. This checks the consumer contract only. |
| B4 | `src/stratbox/core/notifications/dispatch.py` and standard notification commands | **84/84** in five selected test modules on main. Preparation, effect identity, provider scope, recovery and committed product notifications provide useful primitives. A Forecast contact list, subordinate review and an authorized mail run require additional behavior. |
| B5 | `src/stratbox/sdk/space/universe.py` and storage projection | **24/24** in the two Universe integration modules on an isolated rerun. The first invocation with the default temporary area ended with 8 passes, 5 failures and 11 errors including lock setup errors. A fresh test root removed the observed failures. The cause of the initial failures remains undetermined. |

For B4 run `test_product_notifications.py` under `tests/integration/standard_routes/` plus `test_notification_actions.py`, `test_notification_consumption.py`, `test_notification_member_reads.py` and `test_recovery_notification_review.py` under `tests/core_target/`. For B5 run `test_universe.py` and `test_universe_transitions.py` under `tests/integration/space/`. Choose a new private `--basetemp` for each group, disable third-party pytest plugin autoload and the cache provider, and keep the selected core first among the product source roots. The mixed configuration demonstrates source interoperability for the tested calls. A Windows install, distribution build and actual AppDock launch remain separate checks.

### 2.2 What changes across three rounds

[Workbook interpretation](RESE-013_Forecast-documents-and-spreadsheet-import.md) established the usefulness of optional selection. [Exchange and review](RESE-014_Forecast-exchange-discussion-and-approval.md) separated the revision, presentation and request. [Portability](RESE-015_Portable-forecast-workspace-and-collaboration.md) showed why a reader and an accepting authority need different resources. The current runs confirm those distinctions. [Client integration](RESE-016_Engineering-and-product-lessons-from-AppDock-and-its-pilots.md) identified a period substitution. Section 10 measures the entire switch matrix in two source configurations.

The additional result here is the **division of work at rollover**. An open question needs a route into the new round even if its cell cannot be located yet. A recommendation needs a parent assignment and a reviewed basis. An earlier approval remains evidence about a closed request. A correction needs the people potentially reached by the earlier issue. These four sets can differ even when the displayed total stays at 120.

## 3. May, June and July with the statistics connection off

### 3.1 Three issues and one continuing question

**File prototype, executed before linking any outcomes.** These invented forecasts concern quarterly loan originations to firms in region A, in billions of roubles. The three dates are in 2026. The parent issue provides the reference for explaining the next position. The letters M, J and L identify the May, June and July occurrences respectively. No outcome was loaded during any of these decisions.

| ID | Material in sheet order, with quarter headings | Decision, cause and next action |
|---|---|---|
| M · 21 May | Q2, Q3. Base 150, 158. High 170, 176. Alex writes “Stable terms. Expect normal demand.” | Kit asks about D6. Alex confirms “April through June.” Kit issues the two paths and note for planning. A separate question at E6 asks for confirmation of Q3 timing next round. It is advisory for May. |
| J · 22 June, parent M | Q2, Q3, Q4. Upside 170, 176, blank. Base 152, 158, 164. Bea writes “Stable terms. Two extra units in Q2.” | Bea takes over. The author confirms High is now called Upside. Chris proposes Q2 of 155 on a separate branch. The editor rejects that increment as double counting demand. Kit issues J with 152. A late reply on M stays there. The timing question continues at E7. |
| L · 14 July, parent J | Q3, Q4. Base 161, 164. Upside 176, 185. Bea writes “Stable terms. Three units brought forward from next year.” | Kit checks the reply at D6 and closes the timing question. The Q3 assumption changed while terms stayed stable. Kit issues L independently and asks for an August check on the Q4 extension. Q2 has left the working window. |

Here the June horizon extends Base alone. The author declares the unfilled Upside Q4 outside June coverage. It would be a missing input under a mandate requiring both scenarios through Q4. July removes Q2 from active entry, adds the Upside Q4 and retains the issued May and June Q2 values. The control for the offset described in July lies beyond the shown window. The note records an explanation. The two displayed quarters cannot verify the offset.

The same address D6 means **150 for Base Q2**, **170 for Upside Q2** and **161 for Base Q3**. The first question remains a question about 150 even as that address changes twice. A reader needs two actions, **Open original question** and **Compare with current subject**. They have different evidence requirements.

### 3.2 Smallest repeatable exchange

1. Create each XLSX in an empty Forecast `originals/` directory. Merge B2:F2 for the title containing region, measure, unit, interval type and year. Put Scenario in C5, quarter labels from D5 and the two rows at 6 and 7. Add unrelated text in A14 and a distinct test string in a hidden Support sheet. Keep each note as a separate text original.
2. Select C6:E7, C6:F7 and C6:E7 respectively. Include row 5 and the title explicitly. In the prototype the issued object is a bounded table and note. The author retains the original bytes. A full-book review would require preserving and authorizing the actual full book as well.
3. For each round create a ZIP with two UTF-8 members. `view.json` contains title, range, heading origin, the three rows including labels, and note. `request.json` contains request, round, source and view digests, range, author, reader, purpose, use and parent. Compute the view digest over the stored bytes. Supply the trusted request through the issuing route. A self-contained digest alone cannot authenticate its author.
4. Save the original cell question and reply, the timing thread, follow-up links, change of owner, later proposal, late response, closure and issue decisions in a separate event list. The minimal issue entry names the round, day, use, exact view, issuer and dated next task. This fixture uses Kit's authorized issue entry to represent the completed decision. Section 9 separates the production actions.
5. Give a clean reader only the three copies and the permitted event history. Withhold the author's workspace. Then repeat with just the copies.

**Observed.** The current core's `preview_workbook` returned all three expected arrays with `sheet="Outlook"`, start row 5, column 3, height 3 and widths 3, 4 and 3. All three reported the cached-value reading mode and truncation. The preview also named the Support sheet. Rendering a new table from approved fields excluded both test strings from all three recipient packages. This check covers the chosen fields and markers. It gives no general assurance about arbitrary spreadsheets or full rendering fidelity.

The file prototype used **3 originals plus 3 notes, 3 ranges, 0 series definitions, 0 recognized economic rows and 0 facts**. The basic questions needed no period mapping. A human-specified link carried the timing question at each transition. The complete reader recovered 3/3 exact views and notes, 3/3 issue dates and next tasks, the original question and answer, the rejected 155 and both continuations. **Zero of two** transitions lost the unresolved question. Withholding the history left 3/3 copies readable and **0/3 issue decisions independently established**. The history contained 13 entries. Dates and next tasks in this fixture follow the three rows above, with Kit asking in May and June to check Q3 timing the following month, and in July to check the Q4 extension in August. Its next tasks describe what was due at each issue. Consult later events before treating a task as still open.

This is a deterministic second-reader check. The program compared recovered fields with a separately stated expected sequence. It establishes recoverability under the fixture's trust assumptions. Asking a colleague to explain the issue unaided remains an essential human test.

## 4. How to open the next round and carry the right material

### 4.1 Four starting points on the same June task

The task is to explain five populated June cells, the change in responsibility and the open May question to a replacement analyst. Counts below describe the constructed table. They exclude the work of deciding the forecast itself.

| ID | Starting point | Preparation, error and next reader | When to choose it |
|---|---|---|---|
| S1 | Last eligible issued copy | Four overlapping values. With a confirmed structured base, update 150 and add 164. Review the rename and the retained inputs. A note or permission can expire even if the value survives. | Default comparison baseline when this issue remains eligible. |
| S2 | Personal draft | Keep its own base. If it says 153 while the issue says 150 and the new book says 152, expose all three. A colleague needs the selected changes and reasons, with private material withheld. | A known outstanding proposal exists or the round intentionally branches from private work. |
| S3 | Fresh book from the responsible author | One selection plus a note. No retyping of the five supplied numbers. Confirm which submission it continues, the moved rows and the rename. | Preferred input when authors maintain their own books. Pair it with S1 as the reference if available. |
| S4 | Empty template or direct entries | Enter five values or paste the block after defining the expected headings. Reconstruct the question links separately. Avoid inherited definitions after a break in coverage. | First submission, structural break, inaccessible baseline or an intentional redesign. |

The current local editor handles structured entries, paste and sealed exports. Simple file exchange adds a frozen copy and a named question with little setup. It makes later correspondence and settlement manual. A durable issue plus an outstanding-work list earns its cost when the next month or another analyst needs both. A permanent host earns its cost when several clients must see and act on the same current assignments promptly. The two-person case can omit it.

### 4.2 A calendar rule for opening work

| ID | Event | Preserve | Create or request |
|---|---|---|---|
| T1 | Error in an issued May table | May as issued, use history, people possibly reached, original basis | Corrective issue with reason and effective time. Identify whether the intended forecast or only its rendering was wrong. Preserve the original score and declare any corrected score separately. |
| T2 | Fresh June view of Q2 | May's target and earlier information boundary | New forecast origin, evidence and decision for the same target. A later origin changes the horizon. |
| T3 | Extension through Q4 | Prior overlap and expected coverage of each path | New cells with explicit missing, outside-scope or provisional status. No invented carry of the final level. |
| T4 | Month, quarter or year change | Stable economic targets still in scope | Advance the schedule in calendar units. December 2026 leads to January 2027, Q4 to Q1 2027 and 2026 to 2027. |
| T5 | June skipped | May issue and all undischarged duties | July names May as last actual parent, records the skipped opportunity and asks which deadlines and assumptions still apply. A later backfill has its own origin. |

**Calendar check.** The current `parse_period` and `shift` returned the three boundaries above, March after February 2028 and July from May with step two. A schedule remains distinct from the period a formula consumes. Preserve a Q2 question if a July view hides Q2. Choose a comparable year for year-on-year growth, a complete interval for a flow and the end date for a stock.

**Public counterexample.** Two consecutive published surveys both show 2.0% for longer-term inflation. One refers to 2029, the other to 2030 [E1]. Matching on the rolling label supports a zero change in the reported horizon statistic. Intersecting the two singleton target-year sets returned zero matches. “The forecast for 2029 stayed at 2.0%” does not follow. Offer **Same target** and **Same horizon convention** as separate comparisons.

### 4.3 Carry table for a new occurrence

A copy is editable and retains its origin. A link reopens earlier evidence within the reader's rights. Confirmation is a new act. Expiry ends the earlier mandate while preserving its historical record.

| ID | Object | Default transition | What the next owner checks |
|---|---|---|---|
| C01 | Numeric inputs | Copy eligible overlap as proposed values | Full economic coordinates, original author, as-of basis, expiry and changed precision. Zero, clear, omitted and withheld differ. |
| C02 | Formulas | Copy the rule and exact input bindings into a candidate | Method identity, direction, units, absolute versus rolling dates, coverage and unresolved external operands. Recalculate into the candidate only. |
| C03 | Manual adjustments | Link history. Reconfirm any continuing override. | Show unadjusted value, adjustment type, reason, author, scope and expiration. Apply once. |
| C04 | Scenarios | Copy definitions and map titles after confirmation | A rename can keep meaning. A changed condition or stress event can require a new path. |
| C05 | Assumptions | Carry explicitly continuing assumptions with their dates | Reconfirm at expiry or when an input changes. Record the retained “stable terms” independently of revised demand. |
| C06 | Explanation and note | Copy stable paragraphs as draft text, link their sources | Review affected claims, dates and qualifications even where rounded figures agree. |
| C07 | Comments and replies | Link to the exact earlier view and excerpt | Preserve audience and author. Show a proposed successor beside the original. Never silently relocate a quotation. |
| C08 | Attachments | Link immutable earlier content | Reconfirm inclusion and permissions. Freeze the exact bytes for each new distribution. |
| C09 | Open questions | Continue the obligation with a named owner and status | Keep unresolved links visible. Only an authorized disposition closes, waives or retires a concern. |
| C10 | Assignments and subordinate work | Retain history. Open fresh tasks for the new request. | Reconfirm holder, grant, dependencies, section and waiting rule. Account for unfinished work separately. |
| C11 | Deadlines | Expire old timers and propose dates from the schedule | Confirm time zone, holidays, hard cutoff versus reminder and escalation. Preserve overdue history. |
| C12 | Recipients and contact groups | Copy selection intent as a suggestion | Resolve the intended people and endpoints again. Compare membership, audiences and representation rights before release. |
| C13 | Decisions, delegations and issue authority | Historical link only by default | A new request starts unfilled. An explicitly reusable component needs a verified scope, unchanged dependencies and a valid mandate. |
| C14 | Mailing attempts and delivery results | Historical link to the original distribution | Reconcile uncertainty on the original channel. Create a distinct distribution for a new issue or correction. |
| C15 | Actuals and scores | Keep existing references and score results fixed | Choose context, pinned calculation input or evaluation vintage deliberately. A new measurement creates a new assessment. |

An unresolved concern can be carried into the next work list even when the new recipient lacks access to its text. Route it to the authorized coordinator, expose only the permitted consequence and keep the affected decision on hold if the concern blocks it. A narrower view must never turn missing evidence into a positive vote.

## 5. How much of a workbook needs a mapping

### 5.1 Cost and benefit of a second pass

**Executed after the file exchange.** Confirm one definition for A, quarterly business lending, 2026 calendar quarters, RUB billions, one population and two scenario identities. Select the same three rectangles. Map Base to b, High to h and confirm Upside as h. Confirm June's blank as outside scope. Record the six source row occurrences and inspect the four row continuations across the two transitions. With exact labels proposed automatically, **one of four** requires a manual alias decision. In a separate duplicate-Base variant **one further row identity** needs human disambiguation. These counts describe semantic choices. Interaction time remains unmeasured.

For each selected nonblank cell retain the source occurrence, sheet and location, original text or value, interpretation, period, scenario and unit. Write the selection to Forecast `records/`. Independently enter the same values directly as a `ForecastDocument` with one flow indicator, two scenarios, no calculated rules and the populated keys as required cells. Seal and reopen with `ForecastWorkspace`. The three document evaluations returned **13/13** keyed values. The direct structured route needs no workbook. Specifying required cells from observed keys tests readback only. Production completeness needs an independently agreed scope such as the two path schedules in section 3.

| ID | Transition | Shared | Same | Changed | Entering | Leaving |
|---|---|---:|---:|---|---|---|
| D1 | M to J | 4 | 3 | Base Q2 +2 | Base Q4 164 | None |
| D2 | J to L | 3 | 2 | Base Q3 +3 | Upside Q4 185 | Both Q2 values |
| D3 | Combined | 7 | 5 | 2 | 2 | 2 |

Check by hand. June has `4 + 1 = 5` entries. July has `5 − 2 + 1 = 4`. All seven continuing values move address in the shown layout. Rebuilding the two later tables by hand from blank takes nine populated entries. A confirmed carry requires **four of nine** new or changed numeric inputs and a decision about two retirements. Using the supplied books requires **zero of nine** values retyped into Forecast. The same zero applies to the simple document route, where a colleague must discover the economic changes by inspection. Authoring the new numbers in the source application is outside this count.

### 5.2 Layout experiment and a falsifier

Generate every independent ordering of two rows in each book and each book's selected quarter columns. Move headings and values together. The respective counts are 4, 12 and 4, hence 192 histories. For each adjacent pair compare populated cells by three rules. Score against the known scenario and quarter independent of address. Units, country, scope and method are constant here.

| ID | Key used | Right matches out of 1,344 expected | Wrong links out of links made | Consequence |
|---|---|---:|---:|---|
| K1 | Row and column | 224 | 1,056 / 1,280 | All 192 histories have a wrong link. All eight address joins are wrong in the displayed order. |
| K2 | Literal scenario title and quarter | 960 | 0 / 960 | Misses both renamed High entries in all 192 histories. The false exits and entries obscure continuity. |
| K3 | Confirmed scenario identity and quarter | 1,344 | 0 / 1,344 | 384 changes and 960 same-value pairs. No inferred consent. |

The different denominators matter. A strategy that makes no matches avoids wrong links while explaining none of the seven continuing values. An independent expectation of `7 × 192` prevents that strategy from appearing successful.

**Executable reproduction.** Use Python 3.12. This compact variant operates on the confirmed rectangles. The physical read and the independent SDK check above were separate.

```python
from collections import Counter
from itertools import permutations, product, pairwise

labels = {"Base": "b", "High": "h", "Upside": "h"}
data = [
    ([2, 3], [("Base", 150, 158), ("High", 170, 176)]),
    ([2, 3, 4], [("Upside", 170, 176, None), ("Base", 152, 158, 164)]),
    ([3, 4], [("Base", 161, 164), ("Upside", 176, 185)])]

def layouts(periods, rows):
    for rr in permutations(rows):
        for cc in permutations(range(len(periods))):
            yield [((i, j), (row[0], periods[k]),
                    (labels[row[0]], periods[k]), row[k+1])
                   for i, row in enumerate(rr) for j, k in enumerate(cc)
                   if row[k+1] is not None]

def compare(history, key):
    counts = Counter()
    for before, after in pairwise(history):
        a, b = [{x[key]: x for x in table} for table in (before, after)]
        assert len(a) == len(before) and len(b) == len(after)
        for k in a.keys() & b.keys():
            left, right = a[k], b[k]
            counts["wrong" if left[2] != right[2] else
                   "same" if left[3] == right[3] else "changed"] += 1
    return counts

cases = list(product(*(layouts(*d) for d in data)))
assert len(cases) == 192
for key in range(3):
    runs = [compare(h, key) for h in cases]
    print(sum(runs, Counter()), sum(r["wrong"] > 0 for r in runs))
```

Two controls change the interpretation.

1. Duplicate the June Base row at row 8. The assertion catches a non-unique key. In the full prototype group each side into lists and admit a link only when both sides contain exactly one occurrence. **Four of seven** joins are unresolved, two on each boundary. Three Upside links remain usable. The Q3 question still exists at M E6. Its June successor and the path through June to July need resolution. Equal duplicates cannot settle authorship. If the two paragraphs both say “Stable terms”, keep the old quotation and require the section or a unique block before attaching it.
2. An initial extraction used the sheet's full width. The merged title extended May and July to F. Permuting that unused column inflated the count to 1,728 histories, 1,716 with a wrong positional link. Restricting permutations to selected data columns gives the 192 above. Workbook dimensions alone change the apparent experiment.

**Limit.** K3 assumes a confirmed rename. If Upside describes a different demand shock, remove the alias. K2's separation is then appropriate. An independent scenario or a new specialist's competing table needs an explicit branch relation before joining it as a successor.

## 6. What the author intended to preserve

### 6.1 A balance of 110 can encode two different intentions

**New SDK run.** In a separate stock example create `stock` in RUB billions and `rate` in units of one. Use the Base scenario. Let y be stock at end-2027, x stock at end-2028, g the 2028 growth fraction. Start with y = 100, x = 110 and g = 0.10. For each row below create a separate document, seal counter zero and edit y to 105 in a candidate. Use exact decimals, required rules and the default comparison with zero tolerance.

| ID | Authored inputs and rule | Expected at 105 and observed | Consequence |
|---|---|---|---|
| F1 | Enter all three, no relation declared | 110 and 10% survive. Sealing remains possible. | Neither field declares the intended invariant. Show the inconsistency when a suitable check is available. Ask the author to select a relationship. |
| F2 | Enter y and x. `growth(g, inputs=(y,x))` | 110 and 4.76190476…% | Recompute only the dependent growth. The level is the author's position. |
| F3 | Enter y and g. `level(x, inputs=(y,g))` | 115.5 and 10% | Recompute the dependent level. The rate is the assumption. |
| F4 | Enter all three plus F3 in compare mode | Entered 110, alternative 115.5, difference −5.5 | A discrepancy blocked sealing. Choose the effective quantity and explain the choice. |

Independently, `110 / 105 − 1 = 1/21` and `105 × 1.10 = 115.5`. With y changed again to 120 the growth implied by 110 is −8.333…%, the rate-driven level is 132 and the comparison difference is −22. All four original seals reopened at 110 after both changes, **8/8 checks**. A historical reproduction uses the earlier seal, input selection and explanation. Recomputing with a later base is a restatement. Adopting that result in a new forecast needs an author and a new decision.

### 6.2 An adjustment needs direction, duration and a parent

Suppose a method gives 115.5, the editor chooses 114, and next month the method gives 117. The same saved “114” can mean a fixed level of 114, an additive adjustment of −1.5 giving 115.5, or a one-round exception that expires and leaves 117. Ask **Keep 114, keep the adjustment, or let it expire?** Store the choice and its parent calculation. An author may instead retain the older assumption set on a separate branch.

Compare original input, current local draft and incoming value before applying a change. With parent 150, local 153 and incoming 152, surface competing changes. If local stayed at 150, propose 152. If both independently chose 152, retain both origins and check the assumptions. A blank can mean “unchanged” in a patch, “missing” in a complete replacement, “outside horizon” by scope, or an explicit clearance only with that instruction.

Show formula text, last available result, controlled recalculation, selected authority and arithmetic precision separately where available. A carried spreadsheet formula can continue pointing at D6 after the intended input moved to D7. Accept the new binding only after checking the economic operand. Keep a visual review available if formula execution or input rights are missing. A formula requiring an inaccessible operand cannot support a claim of independent calculation.

### 6.3 Show both sides of the forecast error

An author can revise the prediction while a publisher revises the outcome. For signed error `e = forecast − actual`, the exact change is `Δforecast − Δactual`. The transition from May 150 against 160 to June 152 against 130 is `+2 − (−30) = +32`. Only two units come from the forecast change. The two origins also have different horizons. This arithmetic explains a difference in scores. It cannot establish that the revised forecast was more skillful.

For absolute error the order of attribution matters. Revising the forecast first changes loss by −2 against 160. Revising it second changes loss by +2 against 130. The four losses are 10, 8, 20 and 22. Show the two-by-two comparison before attributing an improvement. An average over the two orders would assign zero to the forecast and +12 to the outcome under that convention. It would hide the opposite signs relevant to the two users.

## 7. How a team builds one position

### 7.1 Four ways of working

| ID | Task | Input and composition rule | Who can change the result |
|---|---|---|---|
| P1 | Personal forecast with a reviewer | Preserve the author's path and the reviewer's suggestions separately. | Author edits, reviewer answers the stated question, issuer authorizes use. |
| P2 | Specialists own disjoint sections | Pin one contribution per required position. Sum only exhaustive, non-overlapping amounts on the same basis. | The section owner corrects a contribution. The coordinator can replace it only under an explicit substitution mandate. |
| P3 | Competing forecasts for the same measure | Keep paths side by side. Combine only under a declared pooling method and eligible panel. | The person responsible for the comparison chooses eligible inputs under the rule. A dissenting path stays recoverable. |
| P4 | Editor's common position | Show the mechanical result, adjustment, affected totals, missing voices and minority reasoning. | An authorized editor owns the adjustment. The designated issuer accepts the integrated package after the required review. |

**Assembly order.** Fix coverage, origin, assumptions, unit, scenarios, expected positions, deadlines and authority before selecting submissions. Verify the common base of each change. Select one eligible occurrence per position. Check missing and overlapping contributions and calculate dependencies. Reconcile cross-section totals. Resolve objections and editorial changes. Freeze a common table, explanatory note and record of how each contributor entered the result. Obtain decisions about that combination. Then issue the authorized representation.

A simple worked constraint explains why the intermediate check matters. Two independent sections are 60 and 60, with a combined ceiling of 125. Each owner can add four alone. Both additions produce 128. Neither approval of a single section establishes feasibility of the merged proposal.

### 7.2 A total of 120 conceals three different events

**Constructed checks.** Start with two mandatory sections of 60. Removing one leaves one present section out of two. Its subtotal is 60. The intended total is incomplete. Replacing the missing contribution with a different author's 60 restores the arithmetic. In the trial, only one of four cases could proceed under a mandate requiring complete sections, authorized substitution and completed review. The failures were a missing section, an unauthorized equal replacement and an authorized replacement awaiting review.

An approved substitute can supply a section when the rule names the position, eligible substitutes, period and dependent checks. If a prior component decision expressly covers any qualified holder with identical inputs and unchanged terms, the designated authority can record that equivalence. A statement that a named author personally endorsed the section still requires that person's evidence. Even the authorized substitution needs a valid decision on the combined issue under the default rule.

**A second test uses three successive panels for one target.** Treat these as alternative forecasts, with equal weights within each round. The published number stays at 120 throughout.

| ID | Eligible inputs | Mechanical mean | Editor | Issued |
|---|---|---:|---:|---:|
| W1 | A 100, B 140 | 120 | 0 | 120 |
| W2 | B 150, C 90 | 120 | 0 | 120 |
| W3 | B 152, C 94 | 123 | −3 | 120 |

To explain a change, restrict each side temporarily to the people present in both rounds. Let `m0, m1` be full means, `c0, c1` the corresponding common-panel means, and `a0, a1` the editor adjustments. Exact rational calculation gave

```text
issued change = (c0 − m0) + (c1 − c0) + (m1 − c1) + (a1 − a0)
W1 to W2      =      +20  +      +10  +      −30  +       0   = 0
W2 to W3      =        0  +       +3  +        0  +      −3   = 0
```

The first step removes exiting contributors, the second measures movement among continuing contributors, the third admits entrants and the fourth records editorial action. This order gives an exact accounting identity. It makes no causal attribution. With no common contributor, report two panel means and a change of composition. The within-person term is unavailable. With changing weights, hold a stated reference weighting fixed for the within-person comparison and show the remaining reweighting separately.

### 7.3 When weights preserve the accounting identity

For contributors i reporting `Tᵢ = Xᵢ + Yᵢ`, the weighted total less the sum of weighted components is

`Σ(tᵢ − xᵢ)Xᵢ + Σ(tᵢ − yᵢ)Yᵢ`,

where lower-case letters are normalized weights, including zero for an excluded person. With independent component variation, zero for every possible submission requires matching weights contributor by contributor. Vary one component alone to see why. A common weighted panel suffices. Another valid design computes a team total directly from its chosen components and labels it accordingly.

**Independent check of the Science example.** With pairs (60,40), (30,90), (90,30), enumerate the seven nonempty author subsets independently for X, Y and T. Take the equal-weight means using exact fractions. Of `7³ = 343` choices, 25 balance, seven by identical panels and 18 coincidentally. The gap ranges from −80 to +60. This reproduces the mathematical control. It supplies no reason to average a stress case with a central forecast or to count missing participants as zeros.

## 8. Contacts, assignments and the manager who waits

### 8.1 How a contact becomes an assignee

**Proposed interaction.** Alex opens **Send for review**, selects a known contact, checks the person's role and allowed section, sees which account will receive the task and chooses a purpose. Kit opens it from another installation launched through AppDock. Both clients must resolve the same review authority, workspace and task, with independently verified sessions. Two installations by themselves establish none of those relationships.

| ID | Choice in the picker | Resolve and display | Stop or narrow the request when |
|---|---|---|---|
| H1 | Named person | Stable authority-scoped person reference, permitted distinguishing information, current account and eligible role | Two similar names remain indistinguishable, the account changed hands or the recipient cannot see the necessary basis. |
| H2 | Current holder of a role | Role, scope, holder at assignment, assignment generation and effective interval | An earlier role shortcut resolves to a new person. Ask whether the named person or whoever holds the role was intended. |
| H3 | Saved group of reviewers | Expand to named required positions, independence rule and explicitly optional advisers. Show additions, removals and overlap. | Expansion is incomplete, a required role is vacant or one person would fill two independent votes. |
| H4 | Address, shared mailbox or distribution list | Channel destination, visibility and supported delivery evidence | A shared destination cannot identify which human decided. Use it for permitted delivery or a prompt to open the authenticated task. |

A private address book, an optional directory provider and a small set of explicitly confirmed in-system contacts can all supply choices. The first release needs a way to resolve and verify the intended person. A global directory, automatic hierarchy discovery and presence tracking are optional. A new device can resume the same person's work after fresh authorization. A reused address cannot inherit a predecessor's decision rights.

### 8.2 Four reasons to send

| ID | Sender's instruction | Recipient's useful action | Effect |
|---|---|---|---|
| H5 | For information | Open the exact issued copy, optionally acknowledge | Delivery or acknowledgment only. No vote due. |
| H6 | Please comment | Ask about a cell or quote a paragraph, return an opinion | Discussion with an audience, due time and closure owner. |
| H7 | Please propose a change | Return an alternate cell, path or wording against a named base | The responsible author accepts, edits or declines with a reason. The source remains available. |
| H8 | Please decide | Approve, disagree, return for revision or exercise a permitted delegation | One position on the identified question. Validate authority and status at acceptance. |

### 8.3 Assign for examination and wait

Kit holds the required decision K. Kit selects Ari and Bo, assigns X and Y in parallel and chooses **Wait for both conclusions**. Ari may see only Base. Bo may examine the complete permitted view and, if allowed, asks Cy to examine the alternative in Z. Bo must consider Cy's conclusion before returning Y. Kit keeps the final decision. Cy's response goes to Bo. Kit sees Bo's considered summary and only the underlying evidence Kit may open.

| ID | Event | What the participants see | What counts |
|---|---|---|---|
| R1 | K creates X and Y | Kit sees two required conclusions with holders, sections and deadlines. Alex sees the parent review pending. | Zero final decisions. |
| R2 | Y creates Z | Bo sees a waiting task. Kit sees that Y depends on further examination within the allowed disclosure. | A saved draft by Bo is possible. Final Y is pending. |
| R3 | X answers twice, Y tries early | One conclusion is present. Bo can save preparatory text. | One X. No completed Y. |
| R4 | An earlier-round Z arrives, then current Z objects | The first reply belongs to history. Bo reads the objection and returns a conclusion that addresses it. | Y can complete. Kit sees two conclusions and an unresolved material concern. |
| R5 | Kit considers the conflict | Resolve with a recorded reason where authorized, request changes, escalate or disagree. | Completion opens the decision for Kit. A blocking objection still prevents issue. |
| R6 | The author replaces the reviewed note | Show existing conclusions on the previous copy. Ask which specialist checks must be repeated under the new request. | No automatic approval on the replacement. |

**What closes this particular review?** In one possible continuation of R4, Bo confirms that the objection concerns a condition omitted from the note. Kit returns the draft to Bea. The revised condition creates a fresh question. Ari and Bo examine the replacement within their permitted sections, Bo obtains a fresh opinion from Cy and both required conclusions reach Kit. Kit records approval for the new question, then separately issues the verified July presentation. If another required approver is outstanding, the interface must still show “Waiting for approval”. The subsequent mailing requires its own covered audience. This is a proposed continuation of the team variant.

**Wait policy.** Required advisers must finish. An optional opinion stays visible without holding the decision. “Both have reported” can include disagreement. A rule requiring positive concurrence gives those roles a stronger right and must say so before assignment. For a missed deadline, remind, escalate, replace or explicitly waive under authority. Preserve the reason, actor and unresolved risk. Never convert elapsed time into consent.

Keep the tasks as a small tree for the first implementation. Each task records parent, requesting actor, assigned person, action, scoped view, original request, due time, waiting rule and generation. A parent can consume only conclusions for its live children. Check a single consistent set of required children when finalizing. Prevent a concurrent new child from slipping past that check. Reject a return to an ancestor or a scope expansion. Limit depth by policy, with a responsible fallback. If two parents need one specialist's work, give each an explicit permitted reference and a separate acceptance of relevance.

### 8.4 The order of consideration is observable

**Prototype.** Try each of the 24 orders of one completion attempt by X, Y, Z and K. All support the issue. All start assigned. A premature attempt remains a draft. The control is `Z before Y before K` and `X before K`. X can occupy three positions before K. Thus exactly three first attempts by Kit qualify.

```python
from itertools import permutations, product
from collections import Counter

needs = {"X": set(), "Z": set(), "Y": {"Z"}, "K": {"X", "Y"}}
count = Counter()
for order in permutations("XYZK"):
    done = set()
    for task in order:
        if needs[task] <= done:
            done.add(task)
    prior = set(order[:order.index("K")])
    count["direct raw replies"] += {"X", "Y"} <= prior
    count["all raw replies"] += {"X", "Y", "Z"} <= prior
    count["considered"] += "K" in done
    for task in "ZXYK":
        if needs[task] <= done:
            done.add(task)
    assert "K" in done
print(count)
```

Direct arrival counting accepted **8/24**, all three messages in any order accepted **6/24**, and dependency-aware completion accepted **3/24**. The first two admit five and three premature decisions respectively. For example X, Y, Z, K includes all replies. Bo's Y preceded Cy's Z. Offering Bo the earlier draft with Cy's new conclusion and asking for confirmation repairs that case. Fresh attempts in dependency order could finish **24/24**. If the task merely collects three independent opinions, the flat rule answers the right question. The manager must choose the intended obligation.

A second enumeration assigned each of X, Y, Z one of support, objection, missing or stale, examining Z before Y. Of 64 combinations **56 waited, seven required resolution and one was clear for Kit's consideration**. None created Kit's approval. A separate scripted route rejected a cycle back to Kit, a wider child view, an old-round response and a second attempt to count X. Kit remained blocked after the material objection. These tests assume supplied identities and accurate permissions.

### 8.5 Delegating the decision is a different instruction

**Ask someone to prepare my conclusion** preserves the original holder. **Delegate my decision** replaces that holder for a named position if the mandate permits it. Show the difference in the confirmation text. Record grantor, recipient, time interval, scope, existing contributions, whether further delegation is allowed and the authority to revoke. Transfer one obligation atomically. Recheck separation from authorship and other votes.

Suppose Kit delegates to Ren and the task returns to Kit. In the six distinct orders of two identical deliveries of Kit's original answer and two ordered transfers, the first answer arrived before transfer in three cases, during Ren's tenure in two and after the return in one. Matching only the person's name admits the last stale answer. Match the grant generation as well. A valid earlier answer stays in history. Whether an already settled position can be reopened requires a separate authorized act.

## 9. Which decision is still effective

### 9.1 A note can change the decision while the table stands still

**New run and proposed interpretation.** In a separate annual balance document with two scenarios set Base to 117, Alternative to 120 and use one factor block. Keep the title, units, economic targets and document ID fixed. Seal it, change Base, change only the factor and then undo only the wording change by a new patch. The four saved counters yielded three distinct seals. The fourth seal returned the previously stored revision at counter 1 while the live draft counter was 3. `make_revision` identifies authored content and `SqliteForecastRepository` retains the earlier entry under that identity.

| ID | Counter, seal, exact view and purpose | Decision evidence in the exercise | Consequence |
|---|---|---|---|
| RQ1 | 0, A, both paths 117/120, “Tight through June”, planning | P approves on time. The identical response arrives again after RQ2. | One accepted P answer on RQ1. If S was required too, the issue never had full approval. |
| RQ2 | 1, B, 115/120, same note, planning | P approves and S disagrees before replacement in the conflict example. | Unresolved conflict on RQ2. The coordinator can return for revision. |
| RQ3 | 2, C, 115/120, “Tight through December”, planning | No fresh decision at opening. | A material condition changed. Both required answers are due. Any subsequent decisions cover this view alone. |
| RQ4 | 3, B again, same view and use as RQ2, newly submitted | Earlier answers are retrievable on RQ2. | New request, zero occupied positions at opening even though the content recurs. |
| RQ5 | Same B, Base alone or a summary for a mailing | The proposed audience or representation differs. | Check separate disclosure and distribution authority. No inference from planning consent alone. |

A private edit leaves an active request intact until explicit replacement. An accepted answer returned after replacement can reappear as its earlier receipt. A first submission that reaches the authority after replacement is historical or rejected under the stated rule. Record the distinction. The unchanged alternative 120 can be compared across all these views. Its presence does not establish approval of the integrated note.

A further control used two fresh documents a and b at counter zero. Preview a headed paste of corporate 117 for 2027 on a. Pass the preview to `ForecastApplication.apply_preview` with b as the target. Both core selections wrote 117 into b and left a empty. This deliberately exercised the application boundary. The ordinary panel captures a document ID before showing its dialog. The test establishes what another caller can do with a mismatched preview. For review, bind the workspace, document occurrence, parent content, scenario, view generation, expected counter and operation together.

### 9.2 Retried responses and changed requests

**Order test.** Begin at RQ1. Event a is P's RQ1 approval delivered twice under one operation ID. Event r replaces RQ1 with RQ2. Events b and c are P's approval and S's objection on RQ2. Event n replaces RQ2 with RQ3 through the changed note. Require r before b, c and n. A reply is effective on its live request only. No one answers RQ3 in this test.

```python
from itertools import permutations
from collections import Counter

orders = Counter()
for events in set(permutations("aarbcn")):
    pos = events.index
    if pos("r") > min(pos(x) for x in "bcn"):
        continue
    live, seen, accepted = 1, set(), {}
    for x in events:
        if x in "rn":
            live = 2 if x == "r" else 3
        elif x not in seen:
            seen.add(x)
            aimed = 1 if x == "a" else 2
            if aimed == live:
                accepted[x] = aimed
    assert ("a" in accepted) == (pos("a") < pos("r"))
    assert all((x in accepted) == (pos(x) < pos("n")) for x in "bc")
    assert 3 not in accepted.values()
    orders["old on time"] += "a" in accepted
    orders["RQ2 " + "".join(sorted(set(accepted) - {"a"}))] += 1
print(orders)
```

There are `6! / 2 / 4 = 90` admissible orders. RQ1 received an on-time first answer in 30. The later duplicate created **0/90** extra votes. RQ2 received both positions in 30, neither in 30 and one side alone in 15 each. No RQ2 case was unanimous. Reusing an accepted positive answer by equal numbers would credit RQ3 with P's old answer in **45/90**. Exact request checking credited **0/90**. A positive answer here is one position, never a claim that the entire issue passed.

### 9.3 One place records the outcome

| ID | Arrangement | What can be promised when both people close the client | Cost and reason to switch |
|---|---|---|---|
| J1 | Detached fixed copy and reply | Each person can reopen retained evidence. Their copies can disagree about present status. Call the answer a proposed response until an accepted authority records it. | Lowest setup. Useful for advice or a rare exchange. Inadequate for a single current binding result. |
| J2 | Shared register with one authorized writer | Clients submit requests, the writer validates and records them, and a later client can inquire by original operation. Work waits while that writer is absent. | Good for scheduled reviews with acceptable delay and an identified deputy. A folder with competing writers supplies no ordering guarantee. |
| J3 | Reachable host using the same acceptance rules | After durable acceptance the host can continue, serve authorized current work lists and reconcile lost replies after restart. | Choose for concurrent review, prompt reassignment, large distributions or mobile continuity when identity, storage and operations are supportable. |

**Proposed transaction.** Resolve the caller and permission to learn the result. Check the original operation and exact body against its issuing authority. Return a permitted earlier receipt on an exact retry. Reject a changed body under that identifier. For a new operation validate the live request, exact view, use, position, grant, cutoff, parent dependencies and expected state. Record disposition, updated position and any follow-up intent together. Only an authorized issuer can commit the final package after checking a complete nonempty roster, independence, votes and remaining blockers. Keep delivery outside this transaction.

**SQLite prototype.** Reproduce with tables `state(request, grant, deadline)`, `votes(request PRIMARY KEY, answer)` for a single required position P, and `receipts(operation PRIMARY KEY, body, status)`. Use one connection per call, `BEGIN IMMEDIATE`, the checks above limited to request, P, grant, inclusive clock and vacancy, then commit. Provide time and caller as test data. The several-position case needs a composite key and request-wide checks.

1. Accept A on RQ1. Change the live request to RQ2 and replay A after dropping the first reply. It returned the original result. Changing A's answer conflicted. A new late operation on RQ1 was historical.
2. Start eight threads at a barrier with identical operation B on RQ2. Eight calls returned the same recorded outcome. One RQ2 position and one B receipt existed. A distinct second operation for that position was refused as occupied.
3. Move to RQ3, grant 3, hard cutoff tick 5. Grant 1 was stale. Tick 6 expired. In a separate call supplying tick 5 the active holder was accepted. These synthetic clock inputs probe the boundary independently. A real authority must own the clock.

This test isolates duplicate effects on a single local database. A writer recovering an old backup must first establish the latest authoritative history and prevent a former writer from resuming. If that cannot be established, serve a dated historical view and hold new decisions. A freely copied database can fork. Neither content equality nor a mail receipt repairs missing decisions.

## 10. What people see when they return

### 10.1 Proposed Desktop, browser and phone views

These **mock-ups** show what the manager, author and restricted reviewer can see before the July decision in the team variant.

> **Inbox · Kit · Planning**\
> **July · Bea · Review the two paths and the note**\
> Compared with June, Q3 Base rose from 158 to 161. Open the timing reply.\
> **Waiting for conclusions · 1 of 2 returned**\
> Ari has replied. Bo is waiting for further examination. Due 14 July at 14:00 UTC.\
> **Open reviewed copy** · **See assignments** · **Return for revision**\
> **Earlier · June** · Closed. One delayed answer belongs to May. Open original.

> **What changed since June · July candidate**\
> **Same target** · Base Q3 158 → 161 (+3). Upside Q3 176 and Base Q4 164 are unchanged.\
> **Horizon** · Two Q2 entries left the window. Upside Q4 185 was added.\
> **Reason** · Stable terms retained. The author moved demand from next year. The offset is outside this view.\
> **Question** · May E6 → June E7 → July D6. Read Bea's reply before closing.\
> **Compare notes** · **Open June as issued** · **Inspect July** · **Ask about this cell**

> **Outgoing · Bea**\
> July planning · Kit reviewing · One assigned conclusion outstanding.\
> June · Issued 22 June · Open the copy supplied to Kit · Compare with Chris's proposed 155.\
> Distribution · Draft only · Waiting for issue and audience authorization.

> **Phone · Ari · Base only**\
> Q3 2026 · Business lending · RUB billion. June 158. July 161.\
> “Three units brought forward from next year.” Is the change temporary?\
> **Ask about this sentence** · **Return my conclusion to Kit** · **Save offline**

Ari can receive only the statement authorized for that view. Remove even the comparison if Ari lacks access to June. Opening the sentence retains its block, quote and surrounding text. Changing a number proposes an edit against the previous value. The responsible author sees the suggestion alongside the existing choice. A return for rework names the affected items and the requested change. Reopening the exact copy needs no access to the author's local file.

### 10.2 A period can change without an edit

**Offscreen Qt experiment.** Use a new lending forecast for 2027–2029. On the first row of Base (corporate), for each ordered pair of different horizon modes select every source column in turn, set the other horizon, and inspect `currentIndex()` and `cell_key` after the model reset. Reset the selection before each trial. The three modes show years (Y), years plus quarters (Q), and years plus quarters and months (M). Their counts are 3, 15 and 51.

| ID | Switch | Same period | Different, original visible | Different, original hidden | Cleared, original visible | Cleared, original hidden |
|---|---|---:|---:|---:|---:|---:|
| G1 | Y to Q | 1 | 2 | 0 | 0 | 0 |
| G2 | Y to M | 1 | 2 | 0 | 0 | 0 |
| G3 | Q to Y | 1 | 0 | 2 | 2 | 10 |
| G4 | Q to M | 2 | 13 | 0 | 0 | 0 |
| G5 | M to Y | 1 | 0 | 2 | 2 | 46 |
| G6 | M to Q | 2 | 3 | 10 | 10 | 26 |
| G7 | Per core selection | 8 | 20 | 14 | 14 | 82 |

Both runs agreed. **34/138** switches left a different active period. Among 42 cases where the original remained available, only eight kept it. There were 96 where the original disappeared. Clearing was appropriate in 82 of those. In a separate write after changing Y to Q, selecting annual 2028 and entering 12.5 after the switch wrote Q1 2027. The switch itself made no numeric edit.

A key-based rule could preserve the 42 surviving targets and clear the 96 hidden ones in this fixture. This is a calculated expectation for a proposed change. Retain the document, occurrence, scenario, indicator, period and selection generation. Rebind only on a unique match. For a changed scenario or a hidden period require a new selection. Display the target above paste, discussion and decision controls. A focus rectangle still in bounds is weak evidence.

### 10.3 Three ways into the same work

1. **Desktop through AppDock.** Resolve the chosen installation, workspace, person and accepting authority. Open the previous issue and the new book side by side. Keep typing, checks and draft saving available independently of a review host. If launch or contact resolution fails, show the unavailable action and preserve local material. AppDock's Analytical Workspace pilot illustrates separate reader and computation roles. The application-specific forecast decision stays with Forecast.
2. **Restricted local session.** Open a retained package or enter structured values directly. Create a review copy or a mail draft within the granted resources. Without a trusted decision route, export a response for settlement. A local foreground job can stop on exit. Only durable accepted work can be described as continuing elsewhere.
3. **Browser or phone.** Open a permitted task through a session-bound link, inspect a compact difference, answer a cell or paragraph and save an offline draft against that precise view. On reconnect verify current person, workspace, permission and request before redisplay. If rights changed, conceal cached details and apply the retention policy. If the task changed, offer the old draft beside the authorized new view. Ask for a fresh answer. Suppress stale callbacks from previous workspaces.

**Restart check.** A SQLite fixture retained Kit's offline draft on J. While detached, J closed and L opened. A fresh interpreter joined the draft to its own request and returned “closed” for J and “asked” for L. It did not apply the draft to L. For an operation already sent, query its original receipt first. The smallest remaining platform test is to interrupt a real phone after send, replace the note and revoke access before reconnecting. Verify that neither the cached note nor a second decision appears.

## 11. Distribution of an approved forecast, including bulk email

### 11.1 What exactly may be sent

**Recommendation.** Put **Distribute this issue** on the issue card. Keep a reusable distribution template beside it. Each use resolves the newly issued material, actual sending identity, eligible contacts, individual views and current channel capabilities. The sender sees what changed since last time. A recurring schedule can prepare a draft. Unattended submission needs an explicit standing mandate covering the issue criteria, audience changes, allowed content and exception handling.

| ID | Choice | Appropriate when | Promise to the sender |
|---|---|---|---|
| M1 | In-system inbox and a minimal alert | Readers have access to the shared issue. | They can reopen the fixed view and see current withdrawal or replacement status when connected. A notice carries no decision rights. |
| M2 | Individual message with an authenticated link | The material must remain under access control. | Check access again at opening. Supply the intended issue directly. A current issue shortcut must be labeled separately. |
| M3 | Individual plain text and HTML summary | A short approved conclusion and table are sufficient for readers without the application. | Both variants express the same authorized claim, target, unit, condition and issue. No wider attachment implied. |
| M4 | Message with a prepared XLSX and optional note | Recipients need an offline copy and redistribution terms allow it. | Capture the exact attached bytes. Already downloaded copies may remain with the reader. |
| M5 | Provider-managed group or bulk operation | The group's authority, expansion time and evidence are compatible with the intended audience. | Report the level the provider can substantiate. One list acknowledgment may establish only a handoff to the list. |

An approval of economic content can already include circulation to a defined audience in specified forms. Record such coverage once. Otherwise the release owner must authorize the added disclosure. Keep **who approves the forecast**, **who may authorize circulation**, **who actually submits mail** and **whose mailbox appears as sender** separately expressible. The same person can perform several roles. A collaborator or subordinate is never added automatically to a recipient list merely for having reviewed a draft.

**Observed export boundary.** Set an annual Base stock of 117 and Alternative of 120. Add an Alternative December value of 125 and a closing rule with entered authority, plus an alternative-only note. Seal. Export with `scenario_ids=("b",)` using Base ID b and alternative ID h. Inspect all sheets, first with `include_note=True` and then `False`. The visible forecast contained Base only. **Both exports** carried a Checks entry for h, the December input reference and discrepancy −5. The first also carried the entire note. The exporter provides a selection for presentation. It cannot alone certify a restricted recipient copy.

For a partial view create a fresh representation from an allowlist. Check the header, summary, units, notes, metadata, comments, links, hidden content, formula dependencies, cached values, diagnostics and totals from which a withheld part could be inferred. Give the sender the reader's view. Inspect the final bytes after conversion. If even the title or fact of a review is restricted, use a permitted generic alert or hold delivery.

### 11.2 What the sender sees before committing a mailing

> **July planning · Issue L · Distribute**\
> Sending as Forecast desk · Template “Quarter update” · New run\
> 130 group entries · 120 distinct contacts · 116 eligible · 4 held\
> 80 individual messages with a Base workbook and summary · 36 summary only\
> **Inspect changes since last issue** · **Preview both messages** · **Review exceptions**\
> **Authorize these 116** · **Save draft**

> **Example recipient message**\
> **July planning issue L · Region A**\
> Base forecast for Q3 2026 is 161 billion roubles of new business lending. The June issue showed 158. The forecast assumes stable terms.\
> This copy covers the Base scenario. For a correction, quote issue L and the target quarter.

The sample letter includes a comparison only for a recipient allowed both issues. The test in section 11.4 uses a shorter summary without that comparison. Where the product sends both a letter and an attachment, retain the approved subject, text, HTML, template, exact report, audience, language and envelope choices. A change to a condition in the subject can matter even if the workbook digest stays fixed.

**Recipient rules.** Resolve contacts for this particular use. Expand permitted groups and retain their as-of membership or a verifiable provider commitment. Review changes in endpoint ownership. A person in two lists with the same authorized view and route can get one copy. Two people sharing a mailbox do not automatically become one entitled reader. Conflicting grants, roles or different views need resolution before deduplication. Never combine permissions to create a wider attachment. A restricted list may be usable only through its owner. If named coverage is required and expansion cannot be established, hold it.

Prefer an individual envelope and recipient-specific message when the membership itself is sensitive. Explicit visible group correspondence may be suitable for an authorized discussion. Blind copies have defined handling variants [E5]. They do not solve differing content rights, forwarding or per-person outcome tracking. Replies to a mailing can start an authorized discussion. A reply containing “approved” cannot be applied to an open position based on a matching email address alone.

### 11.3 A neutral delivery boundary with unknown capabilities

Contact resolution, message preparation, address validation, sending and result inquiry can be supplied independently. A site may connect them through an optional provider. Determine the available functions, scope and limits at runtime. Start with **no assumption of a directory, mail server, shared identity system, attachment facility or delivery lookup**. Discovery itself must have no sending effect.

| ID | Capability confirmed for this sender and route | Action enabled | If absent or weaker |
|---|---|---|---|
| V1 | Resolve a person, role or group and report membership freshness | Offer scoped contact selection or a group diff | Use verified explicit contacts, a mediated role choice or hold ambiguous assignments. |
| V2 | Render locally or prepare a provider draft | Preview permitted text, HTML, attachment or protected link | Keep a private prepared package. Handing off a draft earns no “sent” status. |
| V3 | Authorized submission, supported formats, size, audience, rate and batch limits | Offer only compatible delivery modes. Record sender and destination scope. | Ask for a narrower approved form. A blocked attachment must never silently become a public link. |
| V4 | Stable submission reference, retry contract and status lookup | Reconcile an uncertain handoff on its original route. | Show “outcome unknown”. Seek operator evidence or explicit duplicate-risk acceptance. A generic absence from search is insufficient proof of failure. |
| V5 | Per-destination results, delivery events or later failures | Distinguish accepted, delayed, bounced, delivered or unresolved for each destination. | Retain only the confirmed batch or list status. Expose unverified coverage. |
| V6 | Scheduled execution with durable acceptance, stop and inquiry | Continue after the sender exits. Stop pending work after withdrawal. | Keep an explicit foreground task or export for supervised dispatch. |

In a deployment that provides them, AppContacts can assist selection and AppMail can support preparation or submission. These are optional design alternatives. Forecast supplies the authorized issue and disclosure terms. Engine coordinates work, durable intent and reconciliation. The channel determines what it actually accepted. Keep credentials and provider-specific addressing within the authorized adapter. A replacement provider can handle new work after qualification. Its empty log cannot settle an unresolved operation at the original provider.

**Current core check.** Supply a neutral in-memory channel with a scope, `deliver` that counts calls then raises an acknowledgment-loss error, and a file-backed effect ledger. Invoke `command.notification.deliver` twice on one manual intent. Both outcomes were unknown with **one** delivery call. Reopen using the original receipt. Without lookup the reconcile command succeeded technically with an **indeterminate** assessment. A provider with another scope was refused. A same-scope test double returning confirmation for the original ID settled the effect with zero additional sends. This tests effect handling under a stipulated provider contract. It cannot establish mailbox delivery or the truth of a provider's claim.

### 11.4 Local bulk-mail experiment

**No external communication.** The fixture uses reserved example addresses, in-memory MIME messages, a stub transport and scripted outcomes. No address book, network connection or mail account was used. The issue received separate simulated authorization for the two mail views. The prototype explicitly allows a reviewed subset. A mandate requiring every recipient would instead stop on the four exceptions.

1. Select contacts 1–80 and 71–120. Deduplicate by the supplied person ID with compatible grants. Hold 117 for an endpoint change, 118 for revoked access, 119 for ambiguity and 120 for a missing confirmed destination. That leaves 116 approved contacts from 130 entries.
2. Build one `EmailMessage` per eligible person with a single To field, no Cc or Bcc, a unique message identifier, a plain text part and a short HTML table. Use `u001@example.invalid` through `u116@example.invalid`. Give 1–80 a freshly created workbook containing only Q3 161 and Q4 164 in Base. Give 81–116 the Q3 summary. Serialize once and parse again.
3. Verify that each message contains only its target recipient among the generated addresses, both bodies show 161 and neither contains the alternative 176 or 185. Check attachment count and bytes. **116/116** round trips passed, 80 had one attachment and 36 had none. The test checks these particular fields. Actual mail-client rendering, rewriting and downstream forwarding remain unknown.
4. Separately override the protocol methods of a local Python SMTP object. Use recipient replies 250, 450, 550 and 250, then data reply 250. The standard `sendmail` call completed normally and returned two refused recipients with their distinct codes [E6]. A single success flag would hide both.
5. Freeze a plan before submission. For each intended delivery, retain the issue, use, authority, sender, intended recipient, resolved route, approved representation, message bytes or authorized reference, and original operation ID. Physical batching may combine requests only when the adapter preserves the necessary per-destination distinctions. Save attempt evidence separately.

**Loss experiment.** Of 116, the sender knows 110 accepted, two refused temporarily (111–112), one permanently (113) and three uncertain (114–116). The independent simulator knows that 114 and 115 took effect and 116 did not. A subsequent eligible retry succeeds except for 113. An address already accepted receives an additional copy on each retry. These assumptions deliberately give the transport no deduplication.

| ID | Strategy on the same initial state | Further attempts | Additional copies | Distinct acceptances known to sender | Still uncertain |
|---|---|---:|---:|---:|---:|
| MR1 | Repeat every address | 116 | 112 | 115 | 0 |
| MR2 | Repeat temporary and unknown | 5 | 2 | 115 | 0 |
| MR3 | No inquiry capability, retry only definite temporary refusals | 2 | 0 | 112 | 3 |
| MR4 | Original provider confirms 114–115 and conclusively rules out 116, retry 111–112 and 116 | 3 | 0 | 115 | 0 |

For MR3 the simulator knows 114 distinct acceptances. The sender can substantiate 112. MR4 requires definitive evidence or an equivalent provider guarantee. Protocol acceptance and a lost final response can coexist [E4]. The first two policies are counterexamples, including the inappropriate automatic retry of a permanent refusal in the first. Treat retries after definite failure according to the channel's time and rate limits.

```python
approved = set(range(1, 117))
known = set(range(1, 111))
temporary, permanent, unknown = {111, 112}, {113}, {114, 115, 116}
truth = known | {114, 115}     # simulator only
for retry, evidence in [(approved, set()), (temporary | unknown, set()),
                        (temporary, set()), (temporary | {116}, {114, 115})]:
    accepted = known | evidence | (retry - permanent)
    print(len(retry), len(truth & retry), len(accepted), len(unknown - accepted))
```

At a later stage a delivery report can describe a list, relay, expansion, delay or failure [E7]. A display indication is insufficient evidence of reading or agreement [E8]. Store observations additively. A later bounce qualifies a submission that really occurred. It need not erase the earlier acceptance. Report **115 accepted for submission, one refused, inbox delivery unverified** in MR4.

### 11.5 Withdrawal and correction after people have left the list

**Linked local check.** Bind the L view to its issue entry and compute an authorization over issue, view, purpose, sender and ordered recipient/message digests. A small SQLite example for a single mailing rejected preparation before issue, without a grant and after one authorized recipient was silently removed. Preparing the exact plan twice inserted 116 then zero additional intents. With 40 marked accepted, one unknown and 75 pending, withdrawal left **zero eligible pending submissions** after reopening. All 116 retained messages matched their expected bytes. The local example serializes updates. An in-flight provider operation still needs separate reconciliation. In a multi-run store use distribution plus delivery identity, never the recipient alone, as the uniqueness boundary.

**A different interruption point.** Immediately after the first pass of section 11.4, before retries, 113 contacts may have received L. Replace contacts 5 and 6 on the eligible list with 121 and 122. Mailing a correction to today's 116 reaches only 111 of the 113 possible earlier recipients, misses two and adds five outside that exposure set. The five are the three known refusals plus the two newcomers. The old exposure set is a starting point for investigation. It confers no present right to receive the new figures.

1. Stop pending submissions and query uncertain attempts. Record which issue is held or withdrawn and why.
2. Resolve recipients against historical exposure and current rights. Where allowed, send only a stop-use instruction to a former reader. Escalate unresolved exposure privately.
3. Authorize the corrected issue, explanatory difference and its own distribution. Link each correction to the original run. If the recipient can use a protected link, show both the historical status and the authorized successor.
4. Report original handoffs, correction progress and outstanding exceptions separately. Preserve the earlier agreement. A failed correction delivery leaves a follow-up obligation.

## 12. The July comparison without reopening May's decision

### 12.1 One optional link, three different uses

**Second pass with statistics.** Start from the already issued May forecast. Confirm just one link from M, Base, A, firms, quarterly originations, 1 April through 30 June 2026, billion RUB, to the equivalent actual. Choose the publisher, definition, population, currency scale, reference interval, permitted use, vintage policy and error sign. Record the calculation that derives one quarter from two year-to-date observations. That single selection yields two assessments. No change to the other twelve forecast occurrences is needed.

| ID | Use | Additional act | Consequence of correction or loss |
|---|---|---|---|
| U1 | Reference beside the draft | Select an eligible display series, or decline the match | Offer a fresher value with its date. No formula changes. Keep the forecast usable without the reference. |
| U2 | Calculation input | Freeze admissible release, observation, method and inputs against an origin. | Reopen the exact old calculation. Offer a candidate using the corrected base. Block only a dependent calculation if evidence is missing. |
| U3 | Evaluation | Bind the issued forecast occurrence to the selected outcome vintage and loss convention. | Append a score or a missing-outcome status. Never inject the outcome into the issued forecast. |

At each use distinguish target period, forecast origin, information cutoff, public release time, local availability, actual selection and score time. Also retain which release the author actually saw. A collection can receive data later than publication. A date-only vintage can be useful for prior-day history and insufficient for intraday changes [E2]. Evaluating against several realizations has a public methodological precedent [E3].

### 12.2 Reconstruct the claim made at 11:00

All times here are UTC on 18 July 2026. A synthetic publisher replaces material at the same address. Assume identical definitions and coverage rules within each eligible March–June pair. The earlier team issues precede both releases.

| ID | March and June at 09:00 | Q2 at 09:00 | March and June at 15:00, complete replacement | Q2 at 15:00 |
|---|---|---:|---|---:|
| A | 100, 260 | 160 | 130, 260 | 130 |
| B | 90, 240 | 150 | 90, 240 | 150 |
| C | 40, 100 | 60 | Absent | Missing |
| Country | 500, 1,000 | 500 | 500, 1,000 | 500 |

Use `June cumulative − March cumulative` within one coherent edition. At 11:00 the recorded note “A led B by 10 billion roubles in Q2” follows from 160 − 150. After replacement the gap is 130 − 150 = −20. All −30 comes from the increased March base for A. The country value is separately published. The first three regions sum to 370, already short of 500. The disappearance of C supplies no zero and no new national estimate.

| ID | Treatment of the 15:00 material | What follows about A and May | What follows elsewhere |
|---|---|---|---|
| O1 | Full replacement within declared scope | A 130, signed error +20 | B 150, gap −20, C missing. The country has new evidence for the same 500. |
| O2 | Explicit A-only patch to the morning release | Apply the authorized changes on the identified parent. A 130, error +20. | Carry B 150, C 60 and country 500 by the stated patch rule. Gap −20. Preserve parent and patch. |
| O3 | Unknown scope, both A operands explicitly supplied and coherent | The supplied pair supports A 130 and a conditional score +20 against that pair. | Current B, C, country and the gap remain unestablished by silence. Ask for the replacement scope and parent. |
| O4 | Unknown scope, only March A appears | The new March value alone cannot establish the revised quarter. | Retain the morning comparison as historical. Seek the authorized June operand or inheritance rule. |

**Executed calculation.** Subtracting the supplied pairs gave May's signed errors **150 − 160 = −10** and **150 − 130 = +20**. Absolute errors were 10 and 20. With no actual the result is pending. With a first delivery that may already include corrections, label it “first observed here” until the first publication can be established. Comparing June's 152 separately gives −8 and +22. July's issued table has no Q2 entry.

To reopen the 11:00 claim a month later retain the exact sentence and issue context, the morning source or verifiable authorized extract, the four observations for A and B including March, release and receipt evidence, definitions, method, selected outputs and comparison, plus the association from that sentence to that calculation. Link the subsequent impact notice separately. A surviving current workbook, stable address or digest without retrievable inputs cannot reproduce what was seen. To explain the forecast error add the forecast issue, target, authorization to use it and the exact score definition.

### 12.3 A period-end cutoff is too weak for a historical claim

**New core probe.** Adapt `test_accepted_dataset_to_two_scenarios_and_reproducible_revision` in `tests/forecasting/test_patch_and_revisions.py`. In separate in-memory evidence stores accept two single-row `SourceDataset` values using the test's acceptance sequence. Each has `metric=a`, `period=2026-Q2`, `unit=RUB bn`, a decimal value 160 or 130, and `available_at` set to the corresponding July timestamp. Supply the actual accepted reference and `FactSelection("A", parse_period("2026-Q2"), "RUB bn", {"metric": "a"})` to `ForecastWorkspace.load_facts`.

| ID | Cutoff supplied | Result on two selections | Interpretation |
|---|---|---|---|
| K4 | 29 June | Both refused | The selected period had yet to end. |
| K5 | 30 June | Both loaded | Both rows passed before either declared release time. |
| K6 | 18 July | Both loaded | No distinction between 09:00 and 15:00 at the 11:00 decision. |

The loader checks the accepted dataset identity, period and row predicates, multiplicity, unit, numeric status and scale. The period-end check in `forecasting/facts.py` does not attest to publication availability. If an upstream selector enforces the historical boundary it should provide that evidence. The test supplied accepted datasets deliberately, bypassing any such selection. This is a limit of the inference available from this call.

### 12.4 Comparing authors on common opportunities

**Independent five-case calculation.** Assume five scheduled, equally weighted cases of the same horizon and information rule for two authors. Cases 2–5 are independent invented targets. The first is A with a hypothetical peer forecast of 158 at the same May cutoff. Use absolute error per eligible case. A dash means no eligible forecast or outcome in the indicated column.

| ID | Author | Peer | First outcome | Later outcome |
|---|---:|---:|---:|---:|
| SC1 | 150 | 158 | 160 | 130 |
| SC2 | 162 | 164 | 160 | 160 |
| SC3 | 200 | — | 100 | 100 |
| SC4 | 155 | 155 | — | — |
| SC5 | — | 100 | 110 | 110 |

Both authors provided 4/5 forecasts. Each has 3/5 scorable cases, only **2/5** shared. On SC1 and SC2 first-release mean absolute errors are 6 and 3. On the later version they are 11 and 16. The ordering reverses. Using separate available samples gives 112/3 versus 16/3 first and 122/3 versus 14 later. Even equal sample sizes hide unequal difficulty. Reproduce by intersecting the two nonmissing forecast sets with the outcome set, then repeat separately for each author.

Report the joint cases, denominators, missing reasons and chosen vintage. Separate abstention, missing submission evidence, incompatible conditions and unavailable outcome. Where a stress condition never occurred, label that conditional path unevaluated under the condition. Keep a live leaderboard out of the first release. To compare delivered forecasts at changing horizons, stratify by origin and target convention, preserve the predeclared selection rule and show coverage before any ranking.

### 12.5 What neighboring capabilities supply

| ID | Input to Forecast | On insufficient evidence |
|---|---|---|
| [018](RESE-018_Economic-search-and-series-selection.md) | Confirmed selection, meaning, population, unit, time basis and variant. A may be found as a cumulative amount or a flow. | Decline or disambiguate. A search reorder cannot rebind the document. |
| [019](RESE-019_Release-calendars-and-revision-impact.md) | Identified release, change type, parent, coverage, affected dependencies and known times. | Open a comparison task. A notice without comparable observations leaves the score pending. The issue stays readable. |
| [020](RESE-020_User-defined-indicators-and-change-analysis.md) | Named method, exact input occurrences, method identity, execution selection, units and result supporting the sentence. | Keep an entered override separate. Refuse an unsupported recalculation and show the retained value with its limitation. |
| [017](RESE-017_Harmonised-Universe-editions-and-portable-analytical-execution.md) | Complete harmonization and an identified eligible edition for the chosen analytical use. | Direct observations and qualified records still support narrower claims. An inadmissible contribution stays in Forecast. |

## 13. When a numerical contribution belongs in Universe

### 13.1 The same question through three routes

**Executed on main.** Given the two already derived Q2 outcomes for A, calculate both errors for the issued 150. The following comparison isolates reading and scoring. The March–June derivation and business review precede this work. All routes returned [−10, +20] in every measured iteration.

| ID | Input to one call covering both scores | Median milliseconds | Observed range | Evidence on this path |
|---|---|---:|---|---|
| B6 | Two resident dictionaries | 0.0031 | 0.0025–0.0039 | Arithmetic on supplied values only. |
| B7 | Two 254-byte CSV records, reopen, check each digest against the retained reference, decode one row per file | 0.114 | 0.090–0.213 | Exact small files and their supplied meanings. Keep the upstream derivation for replay. |
| B8 | Reopened local Universe, read the single fact in each pinned snapshot | 4.42 | 3.60–11.71 | Reviewed identity and selected snapshot. |
| B9 | Same plus read one supporting observation per fact and check its raw token | 8.61 | 7.50–17.90 | Fact and its supporting record. The raw quarter here was prepared before ingestion. |

Use `perf_counter_ns`, one process, one local temporary filesystem in memory, three warm-up rounds, 32 measured rounds, rotating the first route by one place each round. Each call subtracts both integer values from 150. Keep the workspace open for the two Universe reads. No network, dashboard, spreadsheet rendering, event history lookup or cross-machine cost is included. In one setup, publishing the two records took about 14 ms and integrating both individually took about 37 ms after registration. Those are single setup observations. Treat the timings as a small example of different work, unsuitable for selecting a general database engine.

**Reproduction.** Follow the setup in `tests/integration/space/test_universe.py` with a fresh `SpaceStore` and `Universe`. Use the same target `demo` for both inputs in separate record locations. Register the mapping `region/A → alpha` effective 1 January 2026, an entity dictionary and measure `qflow → quarter-originated` with `unit=bnRUB`, `measure_kind=flow`, scale 1. Publish one CSV per input with target metadata, LF line endings and the fields below. Replace both instances of 160 with 130 in the other file.

```csv
subject_namespace,subject,period_kind,period_start,period_end,perimeter,metric,unit,measure_kind,scale,value_status,value,raw_token,evidence_ref,role,dimensions
region,A,interval,2026-04-01,2026-06-30,firms,qflow,bnRUB,flow,1,reported,160,160,r1,actual,
```

Integrate each with `strict=True` and the registered definitions. Save the two snapshot IDs, close, reopen and query `facts(snapshot_id)` and `evidence(snapshot_id, fact_id)`. The same fact ID appeared with different values in different snapshots. Retain the snapshot as well as that ID. Availability, transformation evidence and the permission to score remain separate admission checks.

### 13.2 Why an extra column can be insufficient

**Deliberately invalid controls on disposable data.** Pair the morning actual 160 with a second row under the same registered measure and period. Inspect both strict integration and diagnostic results. The current reviewed projection takes selected identity fields and dimensions. It does not generally interpret an arbitrary extra column as a role.

| ID | Second row | Observed result | Failure or opportunity |
|---|---|---|---|
| B10 | 160, `role=forecast`, status reported | Two rows became one fact under strict integration. | A column ignored by projection cannot separate equal predictions and observations. |
| B11 | 150, same extra column, status reported | Strict refusal. Diagnostic view had one conflict and zero facts. | A legitimate forecast difference looks like a dispute between actuals. |
| B12 | 150, status forecast | Strict refusal. One unmapped row in the paired diagnostic view. | A new status string alone supplies no supported forecast semantics. |
| B13 | 150, reported, explicit dimensions for role forecast, issue M and scenario b | Two distinct projected facts under strict integration. | Dimensions separate these keys mechanically. A generic fact query can still return both. |

For B13 encode `{"role":"forecast","issue":"M","scenario":"b"}` with a CSV writer in `dimensions`. B10–B13 test what happens if a caller attempts to reuse a factual model. None qualifies the invented forecast as a reported observation. A separate attempt at strict admission of B12 alone failed. The Forecast records still returned 150 for M and the decision history still ended at L. In this experiment isolation came from separate stores. It is not proof of an implemented cross-system transaction.

### 13.3 Target handoff

Keep Forecast originals, confirmed records, discussions, views, decisions and distributions in their own space. Direct entry starts at records. An ordinary book can remain at originals with an issued view. No mandatory `readables` conversion or statistical store is needed. A selected subset can leave Forecast only when its supplying decision and rights cover the analytical use.

Publish to a **distinct forecast relation** within the common analytical model. Require a prediction role, exact issue and origin, authorship or panel basis, scenario and conditions, target interval and horizon convention, harmonized measure, population, unit, scale, value and status, methods and inputs, cutoff and availability evidence, restrictions and correction lineage. Retain scope and the expected members before filtering. Require explicit selection to combine forecast and actual. An actual-only query must exclude predictions even when both are 150.

Prepare a contribution identity and content manifest. Let the receiving adapter validate the whole authorized set, commit or refuse, and return a receipt tied to the original contribution and analytical edition. A missing reply means inquire, an unavailable receiver means pending, and a mismatch means review. Do not reopen forecast approval or start a mailing to repair an analytical handoff. A withdrawal must travel to consumers with ordered status and a reference to the affected use. A delayed older status cannot reactivate it.

## 14. What survives extraction and interruption

### 14.1 A small independent reader

**Isolated reader prototype.** The target starts at `stratbox/src/stratbox_forecast/` and keeps the import `stratbox_forecast` after extraction. The existing `stratbox.forecasting` depends on core facilities. The experiment built a separate standard-library reader in disposable trees. It tests the minimum material and history contract. It does not establish that the current evaluation, export or full authoring code already runs independently.

| ID | Fresh interpreter configuration | Exact material and authorized history | History withheld |
|---|---|---|---|
| P5 | Sibling of current core in one `src/` tree | 3/3 views, issued days, next tasks and thread checks passed | 3/3 views, 0/3 issues established |
| P6 | Move the identical package to neighboring `stratbox-forecast/src/`. Use current source discovery. | Same | Same |
| P7 | Only the extracted package on the import path. No imported core. | Same | Same |
| P8 | Extracted package plus a neutral read-only provider selected through source activation | Same | Same |
| P9 | Keep both package copies in discovery at once | Duplicate discovery raised before reading | No ambiguous selection attempted |

All four positive configurations used the same three packages and filtered history with no factual database, author profile or original workbooks. A history-bearing reader can verify a historical choice within the trust model. Neither access mode grants permission to issue, reassign, redistribute, infer current status or continue a shared decision independently.

**Reproduction outline.** Use a fresh `python -I -B -S` process for each configuration. Insert only the selected source root explicitly. When core is present include its project metadata and call `stratbox.extensions.activate_sources()` before importing the reader. For the neutral fixture provide a conventional marked source package with an activation function and a factory returning a function limited to the four allowed filenames. The experiment invoked the factory directly after discovery. That is a read adapter exercise, outside a complete production runtime.

```text
for each expected occurrence M, J, L
    obtain request.json and view.json from that occurrence's ZIP
    require the expected round and the SHA-256 of the retained view bytes
    keep the exact row labels, cells, note and view identifier
if authorized history is available
    match issue records by occurrence, view identifier and use
    require exactly one applicable record for each claimed issue
    look up the original question, reply, successor links and disposition
    compare issue dates, assigned owner, rejected proposal and next action
else
    show historical material with decision status unverified
```

Compare M D6, J D7 and L D6 against 150, 152 and 161 respectively. Find the May timing question at E6, June link E7 and July link D6, with Kit's closure on L. Remove the history resource and repeat. For a live system also verify source authority, allowed audience and completeness through a stated sequence. Matching local references alone does not detect a consistent history restored from before a withdrawal.

### 14.2 Responsibilities at a failure boundary

| ID | Owner | Owns | When a neighbor is absent |
|---|---|---|---|
| O5 | Statistical library | Meaning of reported observations, statistical transformations, qualified selections and evidence of eligible editions | No factual binding is required to author, review or distribute a forecast. |
| O6 | Forecast | Rounds, semantic correspondence, calculations and overrides, authored issues, contact intent, assignments, decision rules, authorized views, scoring and correction scope | Retain unresolved questions and permit narrower uses. Expose a draft or proposed response when settlement is unavailable. |
| O7 | Engine | Accepted operations, work queues, durable execution, provider binding, status inquiry, retries and recovery | Foreground work ends with its owner unless another executor has accepted it. Engine cannot cast a human vote. |
| O8 | Clients | Selection, local editing, comparison, accessibility, offline draft and receipt display | Preserve the intended target. Explain stale or inaccessible work and show the next safe action. |
| O9 | Resource providers | Capabilities and evidence for identity, directory, persistence, rendering, submission and status within a stated scope | Withhold unsupported claims. A readable file establishes neither authority nor message acceptance. |
| O10 | Authorized team roles | Required positions, exceptions, editorial mandate, issue, release audience and withdrawal decisions | Keep unfilled duties visible and escalate under the adopted policy. |

Engine can host the writer or call an accepted service. Forecast defines what that writer must check. The same operations should work with a local application and a supervised register. An optional integration may contribute providers without gaining ownership of the forecast rule or requiring distribution capabilities on every workstation.

**Minimal proposed adapter conversation.** Ask what is available for this actor, purpose, scope and requested form. Receive either no supported operation or a time-limited statement of capabilities. Resolve permitted destinations. Prepare and inspect the distribution locally where possible. At submission recheck the grant and the plan identity. Return a scoped operation reference and a disposition for each independently verifiable unit. A status query must address the same provider, account and operation. A provider capable only of placing a draft in a mailbox can complete exactly that step. Keep the next step visible to its human owner. A deployment with no provider still supports the entire file exchange in section 3.

## 15. What belongs in the first useful delivery

### 15.1 Product recommendation and acceptance

**For Alex and Kit**, ship the ability to start from a retained issue or drop in a workbook, include a note and highlighted range, choose a verified contact, ask for a decision, discuss a cell or paragraph, return for correction, freeze the exact issue and reopen it next month with the still-open questions. Provide an inbox and outgoing history. When formal decisions are promised, include one recognized writer and a way to recover its response. For detached use keep the smaller advisory exchange available.

**For the first team route**, add named parallel assignments, an explicit “wait for conclusions” rule, a visible chain back to the responsible contact, scoped authorizations and controlled substitution. Include a distribution preview, audience snapshot, separate approved representations and an outcome per intended delivery or an explicitly weaker group receipt. Start with a supervised sender where the provider allows it. A prepared mail draft is useful independently. It cannot satisfy a promise of mass submission and reconciliation. The tests in sections 8 and 11 are acceptance conditions for those stronger capabilities.

A general workflow designer, automatic model selection, mandatory directory synchronization, unrestricted formula execution, a full mail application, continuous hosting, a global forecast ranking and compulsory Universe publication can be left out. Recurring assignments and mail templates should first support the concrete previous-round comparison and the requested level of review.

| ID | Smallest remaining trial | Pass condition and reason to reconsider |
|---|---|---|
| AT1 | Two people who did not prepare the fixture. Counterbalance simple file exchange and the proposed issue view on equivalent books. Withhold the original author. | Each must locate the actual copy, explain one change and name the next person and action. Count correct answers out of six, wrong periods per selection, retyped values per eligible cell, unresolved links per required join and missing open questions per transition. If file exchange is equally reliable and faster for one-off work, retain it as the short route. |
| AT2 | Two independent installations, manager and advisers, then a browser session on another device. Interrupt after a child reply and replace a note. | Every child answer stays on its subject. The manager sees the outstanding work on reconnect. Zero unauthorized decisions, disclosures or retroactive transfers. Measure waiting time separately from active time. |
| AT3 | Approved test mailboxes on a qualified route, using only synthetic content and a fixed test group | Confirm the delivered rendering, visible addresses, channel limits, withheld section, status lookup, delayed failure and correction. Any wrong audience, altered condition or duplicate on a supposedly safe retry disqualifies that claim. |
| AT4 | Stop a writer after commit, restore an older copy and reconnect the earlier writer | Require inquiry on the original operation, a single effective writer and no reactivation after withdrawal. If ordering cannot be established, preserve history and suspend binding work. |
| AT5 | Publish a permitted forecast subset through an actual receiving adapter, lose the receipt and withdraw the issue | Exact subset and forecast role remain queryable only under permitted use. No prediction enters an actual-only result. A failed transfer leaves the issued Forecast package available. |

The local trials measure controlled cases, recurrence and disclosed fields. They provide no estimates of human error rates, preferences, network reliability or sustainable mailing throughput. The simple timing measurements cannot set a deployment limit. Measure those outcomes for the intended environment before choosing the stronger operating model.

### 15.2 Consolidation proposals

Each row names a reason, an observable user promise, a mechanism, a responsible boundary and a counterexample for low-level design. The proposals have no adoption status.

| ID | Science | WHAT | HOW | Architecture | LLD rejection or recovery test |
|---|---|---|---|---|---|
| Z1 | Origin, target and horizon are independent. | Reopen May and explain June. | Name the predecessor, cutoff and expected scenario coverage. | Forecast and client | A horizon labeled identically advances a year. No false same-year match. |
| Z2 | Physical equality cannot prove economic identity. | Ask now, map only what needs comparison. | Preserve source, view, excerpt and bidirectional unique mapping. | Forecast with optional reader | Duplicate Base holds four joins open and retains the original question. |
| Z3 | A rate and a level imply different invariants. | See what would change before accepting a revised base. | Store authority, explicit inputs, rule, override and expiry. | Forecast | A 105 base exposes 110 versus 115.5. Reopen 110 after restatement. |
| Z4 | Equal means can hide panel replacement. | Explain the unchanged 120 and see the editor's intervention. | Keep contributions, weights, overlap and adjustment. | Forecast and editor | Remove an author, change approval scope or eliminate common contributors. |
| Z5 | Advice, delegation and consent answer different questions. | Assign to contacts, wait and decide personally. | Bind scoped child tasks to a parent and generation. | Forecast, identity provider and client | Reject a cycle and a premature parent reply. A returned holder cannot reuse an old grant. |
| Z6 | Identical content can recur in a fresh request. | Discover whose answer counts and recover the original receipt. | Serialize acceptance and enforce one effective outcome per position. | Forecast rules and Engine writer | Replay an old answer after changing only the note. No RQ3 credit. |
| Z7 | The reviewed audience and actual exposure can differ. | Preview exactly what each recipient gets and correct prior distributions. | Freeze membership, sender and representations. Keep exposure and present grants separately. | Forecast and authorized release owner | A hidden finding leaks another scenario or a revised list misses former readers. |
| Z8 | Submission, delivery, display and understanding require different evidence. | See partial outcomes and retry only settled failures. | Bind each intent to its adapter and original attempt. Query before uncertain resubmission. | Engine and mail provider | A normal client return has two refusals. An unknown handoff survives provider change. |
| Z9 | Eligibility at origin differs from the outcome chosen later. | Keep 150 and compare −10 with +20. | Preserve actual edition, clocks, loss, coverage and joint cohort. | Statistical selection and Forecast | Both July releases pass a June period-end test. Reject an unsupported historical inference. |
| Z10 | Same value and factual identity can coexist across distinct claims. | Choose a numerical route without mixing forecasts into actuals. | Require typed role, harmonized scope and separate contribution outcome. | Forecast, statistical model and receiving adapter | A free role column merges equal values. Fail closed on an unqualified relation. |
| Z11 | A portable view and current authority require different evidence. | Open material after a move and know which actions remain possible. | Use a separate package, scoped resources and a current register when required. | Forecast, Engine and clients | Remove the history or install duplicate sources. Preserve only supportable claims. |
| Z12 | Screen position is unstable under calendar expansion. | Keep the exact period or explain why selection cleared. | Rebind the economic key and view generation before editing. | Clients with Forecast preconditions | Annual 2028 must never become Q1 2027 on edit. |

Retain the precise source selections, layouts, failure counts, timing distributions, artificial votes, simulated mail losses and experimental alternatives in research. Carry the mathematical arguments, counterexamples and admitted user promises into maintained knowledge only after review. Owner decisions remain open on waivers, materiality, reusable components, substitution, recipient governance, historical retention, scoring rules and unattended delivery.

## 16. External evidence and limits

Public sources checked on 30 December 2026. They support the stated distinctions. The synthetic schedules, contacts, figures and acceptance rules are local research choices.

| ID | Specific claim used above | Primary source |
|---|---|---|
| E1 | The 2025 third-quarter survey reports the same 2.0% longer-term inflation expectation for a different calendar target from the preceding survey. See Table 1, note 1 and section 2. | [Survey of Professional Forecasters, third quarter of 2025](https://www.ecb.europa.eu/stats/ecb_surveys/survey_of_professional_forecasters/html/ecb.spf2025q3.en.html) |
| E2 | Real-time periods can retrieve historical information by dates. Day-level start and end parameters alone cannot order two releases on one day. | [FRED real-time periods](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html) |
| E3 | Forecast evaluation can compare alternative historical realizations and information available in real time. The choice of loss and comparison cohort here is separate. | [Realistic Evaluation of Real-Time Forecasts in the Survey of Professional Forecasters](https://www.philadelphiafed.org/the-economy/macroeconomics/realistic-evaluation-of-real-time-forecasts-in-the-survey-of-professional-forecasters) |
| E4 | Positive completion after message data transfers responsibility. Losing that response creates duplicate risk. See sections 4.2.5 and 4.5.3.2.6. | [RFC 5321, Simple Mail Transfer Protocol](https://www.rfc-editor.org/rfc/rfc5321.html) |
| E5 | Destination fields and blind-copy handling have distinct semantics, including more than one permitted treatment of blind recipients. See section 3.6.3. | [RFC 5322, Internet Message Format](https://www.rfc-editor.org/rfc/rfc5322.html) |
| E6 | A normal Python SMTP submission result can contain refused recipients if at least one recipient was accepted. This explains the local stub result. | [Python 3.12 SMTP client, sendmail](https://docs.python.org/3.12/library/smtplib.html) |
| E7 | Delivery status actions distinguish failure, delay, delivery, relay and expansion. Delivery to a list address can be weaker than person-level evidence. See section 2.3.3. | [RFC 3464, Delivery Status Notifications](https://www.rfc-editor.org/rfc/rfc3464.html) |
| E8 | A displayed disposition provides no proof of comprehension. See section 3.2.6.2. | [RFC 8098, Message Disposition Notification](https://www.rfc-editor.org/rfc/rfc8098.html) |
