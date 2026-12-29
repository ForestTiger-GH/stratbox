# Forecast exchange, discussion and approval

**RESE-014 · 29 December 2026 · Strategy Box · Forecast review, decision rights, revision history, issue and analytical reuse**

**Recommendation for the first release.** Send a named person a specific table and note with one question about what they should do. Keep a fixed copy of what they can inspect. Give each request for a decision its own identity, even when the author sends exactly the same material twice. Carry the conversation forward with the old and new values side by side. Keep each decision with the request that elicited it. The person responsible for issuing the result should see exactly whose answer is missing and which question still blocks issue.

**Evidence and scope.** The product supports local drafting, calculations, saved content and workbook export. A local experiment produced twelve different workbooks bearing the same revision identifier. A separate prototype recovered a late approval of 117 after 115 had replaced it, and recorded one response from eight simultaneous attempts. The shared process, separate forecast data root and analytical handoff below are design proposals. Placement in the independently extractable `stratbox_forecast` package is a given constraint. All amounts, actors, routes and decisions in the exercises are synthetic.

## Contents

1. **The decision at the end of the day** — Follow 117 through a question, a changed assumption, a late answer and an issue.
2. **Three reasons to send a forecast** — Decide what a recipient owes and when a team space or a collection earns its cost.
3. **What the existing tools prove** — Identify usable local behavior and the places where an apparent approval would mislead.
4. **How a request identifies its subject** — Separate document, occurrence, view, scope, round, task and decision.
5. **How authors can work in a separate forecast root** — Bring originals and direct records to the same review without requiring a statistical workspace.
6. **Where the conversation belongs** — Follow cell, series, paragraph and original-fragment questions, including failed matches.
7. **What it means to act on a suggestion** — Distinguish an author's response, the effective result and a reviewer's confirmation.
8. **Who can act and what changes** — Specify state transitions, permissions, consultation, preparation of opinions and delegation.
9. **How competing answers become one outcome** — Compare review policies, handle dissent and define the issue test.
10. **How to handle overlapping work and lost replies** — Order replacement, late decisions, retries, revocation and concurrent edits.
11. **What deserves the recipient's attention** — Design the inbox, change review, messages and escalation rules.
12. **What leaves the review and enters the shared universe** — Issue the exact packet, reconcile delivery and preserve the distinction between forecasts and observations.
13. **Where the behavior should run** — Place the package, clients and shared decision authority and compare deployment choices.
14. **What the experiments established** — Reproduce the local checks, policy comparisons, failure injections and counterexamples.
15. **First implementation and acceptance** — Prioritize one route, test its limits and identify choices still requiring product judgment.
16. **External evidence** — Locate the standards and technical guidance behind specific design choices.

## 1. The decision at the end of the day

Three objects answer three different questions. The **revision** captures what the author submitted. The **request** says who owes which answer on exactly what material. The **issue** identifies what others may use. At a given moment the author can be editing a successor, the reviewer considering an earlier submission and readers using a previously issued result. Keep originals and records in a separate forecast root. Release selected numbers to a distinct forecast relation in the common analytical universe. In a direct trial, treating a synthetic forecast as a reported observation merged it with an observation of the same value.

### 1.1 The three answers that belong on the first screen

> **Lending outlook · 2027–2029 · Review 2**\
> **You are reviewing** the second submission, both scenarios and the rates note. It replaces Review 1.\
> **What changed** Corporate lending at the end of 2028 fell from 117 to 115 trillion RUB in the base case. The alternative stays at 120. The author expects higher rates for longer.\
> **What remains** Jo has answered the question about rates. Pat must confirm the response and decide. The author can then issue the reviewed file.\
> Compare assumptions · Inspect both cells · Open the request

Here Jo is the author, Pat the decision maker. A third colleague, Sam, can supply an opinion. “Review 2” is a human label within this document. The application opens the actual request behind the label. An old link always opens its own historical request, with a prominent link to any replacement the viewer can access.

A recipient asked only to read needs the same identifying header, a shorter account of what changed and a clear statement that no decision is due. Showing a disabled green approval button would give a misleading impression of unfinished business.

### 1.2 A working day with three participants

| Step | Author Jo | Colleague Sam | Approver Pat | Durable result |
|---|---|---|---|---|
| D01 · Prepare | Opens a workbook, confirms two ranges, adds the rates note and previews the selected material | — | — | A private draft with locally meaningful series. No actuals required |
| D02 · Ask | Sends Sam the question “Does this assumption explain the path?” | Opens the disclosed table and note, gives an opinion | — | Advice returned to Jo. Zero approvals requested |
| D03 · Submit | Freezes R1 and its presentation P1. Asks Pat to approve the two paths and the note | Can see the earlier exchange within its audience | Opens Q1, sees 117 and 120, asks which rate path supports 117 and marks the question as blocking | One required decision, one open issue, a reference to the original cell |
| D04 · Investigate | Replies that rates will stay higher, moves rows and columns, prepares 115 in a private draft | May supply further context if asked | Still has a valid task for 117 while the draft is private | The draft changes. Q1 still means R1 |
| D05 · Replace | Checks the new values and note, explicitly replaces Q1 with Q2 for R2 and P2 | Receives a new view only if authorized | Has submitted “Confirm explanation and approve Q1” on the old view. The reply is delayed in transit | Q1 is retired. Q2 records the outstanding question and a fresh task |
| D06 · Receive | Sees “Pat approved the earlier submission” | — | Receives a receipt for Q1 and a request to compare R2 | A positive historical answer for R1. Zero decisions for R2 |
| D07 · Resolve | Shows the corrected value, rates paragraph and implications for growth | — | Confirms that this addresses the question, then explicitly approves Q2 | Confirmation and approval are distinguishable even if submitted together |
| D08 · Issue | Verifies the packet, intended audience and final state. Selects Issue | Receives a copy only if included | Sees the issued result and its decision history | Exact issue, recipients and separately tracked delivery outcomes |

**The key boundary is replacement.** Editing or saving 115 privately should never silently invalidate an active review of 117. The author may be testing an alternative. When the author intends to stop review immediately, offer Withdraw now. When the replacement is ready, one operation can retire the previous request and activate the next. A stale sender cannot retire a different round by mistake.

The sequence below follows receipt order. Pat was willing to accept the original explanation and 117. The approval and its accompanying confirmation arrive after Q2 opens. Both concern Q1. Pat still has to examine 115 and the new paragraph.

```mermaid
sequenceDiagram
    participant J as Jo, author
    participant R as Review authority
    participant P as Pat, approver
    participant S as Sam, adviser
    J->>R: Ask for an opinion on 117
    R->>S: Send the question
    S->>R: Return advice
    R->>J: Deliver advice
    J->>R: Submit Q1 for approval
    R->>P: Show 117 and the note
    P->>R: Ask about rates at 117
    R->>J: Request an explanation
    J->>R: Answer and replace Q1 with Q2 for 115
    P->>R: Delayed confirmation and approval of Q1
    R->>P: Record on Q1 and show Q2
    P->>R: Confirm the explanation and approve Q2
    R->>J: Q2 is eligible for issue
    J->>R: Issue the reviewed packet
```

### 1.3 Reopening the case a month later

The reader starts with “What was issued for this meeting?” The answer opens the exact file and note, the question asked of Pat, the two scenarios, the decision and the time of issue. A separate action opens the working forecast today. Comparing those views can show a later revision, a newer factual reference or another author's submission.

For Q1 the historical panel should say “Pat approved R1 after it had been replaced. This response did not authorize an issue.” If Pat's response had committed before replacement, the panel would instead say “Pat approved R1 while it was active. It was later replaced.” Both lead to zero inherited approvals for R2. They describe different histories and can matter when a recipient asks why an earlier report was circulated.

### 1.4 Four changes with superficially similar numbers

| Code | Event | What to compare | Whose action is due |
|---|---|---|---|
| C1 | Jo changes 117 to 115 and revises the note | One series, scenario, period and definition across parent and child. Show the explanation and derived effects | Jo chooses whether to replace. Pat decides on the replacement |
| C2 | Jo keeps 115 but changes “until June” to “through December” | The old and new passages. Say which numeric scope was compared | For a table-and-note mandate Pat decides again on a replacement |
| C3 | Another author submits 109 using the same labels | Two separate documents with confirmed comparable definitions | The collector may include both in a comparison. Neither author approves a summary by contributing |
| C4 | An external observation is corrected | Two identified vintages of the observation, optionally compared with the same issued 115 | No action on an earlier decision. Adopting a different operand in a new forecast requires an explicit edit |

## 2. Three reasons to send a forecast

### 2.1 Make the verb set the obligation

| Code | Composer choice and required information | What the recipient can do | What counts as complete |
|---|---|---|---|
| V · Share for information | Choose the view, audience and optional context | Read, obtain an allowed copy, ask a question if granted | The sender can track availability or delivery. Nothing enters a decision queue |
| O · Request an opinion | Add a specific question, named respondent, return address and optional due time | Answer, suggest a change, ask for clarification or decline with a reason | The answer or decline returns to the requester. The requester decides what to do with it |
| A · Request approval | Specify the proposition, exact packet, decision maker, scope, deadline policy and blocking conditions | Ask, approve, object or return for revision under the assigned mandate | A qualifying decision fills that person's obligation. Issue remains a separate action |

Use a short composer with a preview of the recipient's actual view. Show “Pat will be asked to decide on both scenarios and the rates note. Sam will receive a copy.” Let the sender edit that sentence through the structured controls. A free-text message saying “please approve” attached to V creates no approval authority. Converting O to A requires a fresh explicit request. Preserve the earlier answer as context, subject to its audience.

A read acknowledgement can be requested for a consequential correction. Its question is “Have you seen this notice?” Acknowledgement cannot satisfy A. A positive opinion, a smile, a closed issue, download, meeting attendance and silence have the same decision weight as an unopened message, namely zero.

### 2.2 Addressing a person, a team or a collection

| Code | Model applied to 117 | Benefit | Cost and failure case | Recommendation |
|---|---|---|---|---|
| EX1 | Jo sends a pinned submission directly to Pat | Clear owner, private scope, one accountable answer | A personal inbox alone hides dependencies. Absence can stall work | First route. Add a sender's outstanding list and a recovery owner |
| EX2 | A team follows the lending outlook | Shared discovery, visible progress and continuity after a handover | Membership drifts. A group name cannot answer whether one person or everyone must decide | Add a filtered team view over the same requests. Assign actual decision tasks explicitly |
| EX3 | A coordinator collects independent paths by a cutoff | Independent authorship, comparable submissions, one denominator for missing returns | Requires invitations, comparability rules, late policy, visibility windows, selection and a summary owner | Add a separate collection when independent submissions recur |

A direct request can appear in the team view without creating a second task. The first release needs a list of sent requests, an inbox, a small participant selector and a history view. Team chat, public folders, a general workflow designer and a centralized economic catalog provide little leverage on the immediate problem of approving 115.

### 2.3 The collection is a different product action

A coordinator declares the question, expected contributors, common target period, definition, scenario role, units, cutoff with time zone, correction policy and who may see the other submissions. For independent opinions, hide peer forecasts until the contributor submits or the collection closes. A new member of the workspace acquires no retrospective right to see sealed contributions.

Suppose two contributors return 115 and 109. If both are compatible base forecasts, a declared equal-weight summary gives 112. Including the first author's alternative 120 as a third contributor gives 114.67 rounded to two decimals and changes the weight of the first author. That is a different estimand. Show the roster and exclusions before computing anything. A missing third return means two of three, with a stated quorum or a held result. Zero is a submitted value.

Freeze the exact eligible contribution from each person at the collection cutoff, with the recorded receipt time, revision and any exception. A later correction can be accepted into a new selection. Keep the earlier selection for reconstruction. The summary acquires its own author, method, scope, note, review and issue. Accepting a contribution into the set grants no decision over that summary.

### 2.4 Alternatives for small groups

A person can coordinate one static workbook by keeping a named file and collecting replies manually. This works when everyone identifies the same material, replies arrive once and the coordinator can resolve every ambiguity. The product earns its place when a second edition, a partial view, a missing reviewer or an uncertain delivery makes that reconstruction costly.

A shared live grid is good for joint preparation. Freezing the whole grid for every casual opinion would interrupt the author. Conversely, a link that always resolves to the current grid cannot reconstruct Pat's earlier decision. Retain the collaboration-friendly draft and create a fixed review copy only when someone actually sends it. Simultaneous cell coauthoring can wait until conditional draft saves demonstrably impede use.

## 3. What the existing tools prove

### 3.1 Where local authoring ends

The following observations concern the source behavior assessed on 29 December 2026. A control that succeeded in a local workspace establishes only the property exercised. Names in the table identify callable behavior or product concepts.

| Code | Observed capability | Limit on using it for review | Treatment |
|---|---|---|---|
| LOC1 | `ForecastWorkspace` previews and applies patches, evaluates rules, supports undo and seals eligible drafts | A draft version is a write precondition. A patch can change an alternate input without changing the displayed forecast | Retain preview and conditional save. Compare the effective result with the proposal |
| LOC2 | `SqliteForecastRepository` keeps drafts, earlier draft states and sealed content. It checks the current payload when sealing | Sealing recurring content can return an earlier stored revision. The persistence contract has no participant, task, issue or decision receipt | Reuse for local authoring while adding explicit submission occurrences and a separate review contract |
| LOC3 | `CellKey` distinguishes an indicator, scenario and period. `NoteBlock` carries an ID, kind and text | A key can recur in another document. A paragraph can be rewritten or split. The saved economic model lacks the original workbook fragment | Retain both local meaning and fixed source evidence |
| LOC4 | `select_authority` chooses how to handle entered and calculated amounts | Its authority is mathematical. Selecting a primary value confers no right to decide on a colleague's behalf | Show “Value used in calculation” separately from “Who can decide” |
| LOC5 | Revision evaluation applies the installed evaluator to retained inputs. Export can render a draft or a sealed revision | Recalculation with a changed evaluator is a fresh computation. The content seal alone cannot recover the exact view | Save the reviewed display, effective values and bytes of the packet |
| LOC6 | A fact selection uses an accepted dataset, checks period and unit, scales a selected row and retains evidence | A period ending before the cutoff does not prove that the selected correction was available then | Require availability evidence only for claims about a historical information set |
| LOC7 | Product publication can resolve a prior transition before testing a conditional publication token. Delivery and notification have separate evidence | Technical acceptance and confirmation of an effect cannot supply human assent | Reuse the ordering and receipt patterns. Define a distinct decision vocabulary and guards |

A content seal includes authored information such as the document ID, rules, scenarios, inputs and note. The draft counter is outside the identity computation. Storing only the first matching sealed payload is useful for reuse. A second request after undo or a repeated review of the same view still needs another place in the history. A new review can legitimately reuse the content.

### 3.2 A Windows author can look at one value and export another

The desktop application opens a workspace-local forecast store and creates a three-year lending example. The grid supports scenarios, periods, editing and paste. The editor can display findings and modify the note. On opening a document, its current evaluation drives the grid. A separate selector lists saved revisions. Export of a revision uses the selected identifier. Rebuilding the grid does not load that selection as the reviewed object.

In a headless application check a second opener saw a draft at 115 and the saved list in the order 117, 115. The panel populates the selector in list order when opening a different document. This establishes that display and export can refer to different states. It does not establish a particular rendered selection on a running desktop.

**Design consequence.** Open a dedicated read-only review surface. The header, values, note, changes, questions, response controls and download must resolve the same request. Offer “Open my draft” in a separate context. If a reader has only the packet and no local author workspace, loading the review should still be possible. An inability to edit is a normal condition for a reviewer.

### 3.3 A local task list cannot arbitrate decisions

The Windows assignment record has a participant, optional case and artifact references, and active, completed and cancelled states. Completion supplies neither a forecast proposition nor a vote. The history service saves lists as local snapshots. In a controlled stale-save exercise completing a second assignment undid the visible completion of the first. A malformed local list reopened empty. Treat this store as a presentation aid at most.

An inbox can truthfully show “No tasks for you” after a successful scoped read. A failed read should produce “Cannot verify outstanding work.” An issuer requires a complete authoritative roster independent of both displays. Inferring unanimity from a filtered list is especially dangerous because a reviewer normally sees only a subset.

### 3.4 Where apparently similar concepts disagree

| Code | Useful distinction | Concrete consequence |
|---|---|---|
| B1 | Reproducible calculation versus historically eligible input | A January cutoff displayed over a February correction can reproduce the wrong information set perfectly |
| B2 | Permitted action versus intended action | Permission to export a file does not establish that the sender asked to share it |
| B3 | Saved content versus occurrence versus delivered representation | One seal can return with draft number 1 after draft 4 and label twelve different exports |
| B4 | Accepted technical operation versus decision by a named person | A successful write can carry an objection. A failing client may already have recorded an approval |
| B5 | Local durability versus shared authority | Copying a closed store can preserve history up to the copy and allow independent, inconsistent futures |
| B6 | Projection versus source | A shared analytical row can be rebuilt from an issue. A row alone cannot reconstruct what a reviewer saw |

These distinctions favor a small independent forecast domain. Keep statistical selection with its statistical owner, editable calculations with the forecast, and the decision about an exact view with the review process. One library for every application concern would make the simple act of answering a question depend on capabilities the reviewer may never use.

## 4. How a request identifies its subject

### 4.1 The minimum evidence for an accountable answer

A decision answers a sentence such as “Do you approve both lending paths for 2027–2029 and the attached rates explanation for the December planning review?” The displayed sentence and structured scope must agree. Changing the meeting purpose, target audience restriction or included note can change what a yes means.

| Code | Entity and stable reference | Evidence needed later |
|---|---|---|
| D | Document | Independent lineage, responsible author, title, optional fork or collection relation |
| C | Capture | Original workbook, pasted material or direct table snapshot, exact bytes or protected durable reference, kind, acquisition actor and time |
| M | Interpretation | Which portions were mapped, row and period definitions, units, mapping confirmation, overrides and exclusions. Optional for an original-only review |
| R | Revision occurrence | Document, parent or declared origin, author, recorded time, captures, optional records and interpretation, note, adopted operands, effective results and content identity |
| P | Presentation | One R, exact reviewed material, layout or display rules, scope of visible facts and checks, omissions, files and verified byte identities |
| Q | Request or round | Purpose, proposition, R, P, decision scope, initiator, roster, rule, deadline policy, predecessor and replacement state |
| S | Required position in Q | Durable obligation, role and scope, e.g. one decision on the full packet. Fixed independently of who currently holds it |
| T | Assignment | Position or advisory task, current person, grant generation, allowed action, validity, upstream task and return recipient |
| H | Discussion | Original anchor, audience, messages, proposal, responsible resolver and blocking status for each affected request |
| J | Response | Q, T, acting person, represented authority where applicable, exact subject, outcome, reason, acceptance order, receipt and effect at that moment |
| I | Issue | Exact packet, mandate and decisions relied on, cleared blockers, intended use and audience, issuer, recorded time and successor relation |
| Y | Delivery attempt | I or request, recipient, exact member set, channel, attempt identity, observed result and reconciliation evidence |

These are distinctions in meaning. A single record can carry several of them. The first implementation can store the one required position inside Q, bind P to a single file containing its note and use one transaction for Q, T and the pending notice. Keep their identifiers distinguishable as the process grows.

### 4.2 Four invariants a consumer can check

1. **Target invariant.** A response refers to an immutable request and assignment. Resolving it requires no lookup of the newest revision. The request names the exact revision occurrence, presentation and decision scope.
2. **Counting invariant.** One required position contributes at most one effective outcome. The actor has the specific live assignment for this position. Receipt lookup and uniqueness of the position solve different duplicate problems.
3. **History invariant.** Replacement adds a relationship. It leaves the original material, answers and their original effects intact. A new round starts with its own obligations even when it reuses an existing P.
4. **Issue invariant.** At the moment of issue an authorized actor can demonstrate that this packet satisfies this active mandate. Later changes are subsequent events. A reader can inspect which conditions held at issue and whether the issue is eligible for use now.

### 4.3 The packet should survive the author's absence

Retain the disclosed source or clipped presentation, exact displayed numbers, note, the question, identifiers, display precision, relevant assumptions, comparison coverage and the text of the decision. Include the interpretation and calculation evidence needed to substantiate only the claims in scope. Protect the original workbook separately if it contains other material. A historical delegate who could see only an excerpt cannot attest the undisclosed remainder.

Use an immutable manifest listing each component, its role, media type, length, identity and expected reader. Verify components before exposing a complete packet. A fingerprint helps detect a different body. It cannot establish authorship, authority, permission or that someone read the material. The responsible service must bind the participant and the operation independently.

For a first issue, approve one fixed, complete disclosed packet. Mark narrower copies as excerpts. A different locale, rounding rule, suppressed note, export option or changed template can alter meaning. The conservative default requires a new presentation and review for a changed issued packet. A later policy could permit verified equivalent renditions based on a declared comparison covering every approved claim, note and omission. A visually plausible export provides insufficient evidence.

### 4.4 Avoid identity shortcuts

- **Filename.** Two people send `Outlook.xlsx`. Starting a new document is safe until someone explicitly selects an authorized parent.
- **Number or coordinates.** A 117 in another scenario or a new value at D5 can be a different claim. Match by qualified meaning and retain source coordinates as evidence.
- **Content identity.** A withdrawn request and its replacement can use the same material. A vote on the withdrawn request remains historical.
- **Participant name.** One named person can hold a task, delegate it and later regain it. The intervening change invalidates the first assignment.
- **Time.** A laptop time can precede a replacement even when the response arrives later. Use authoritative acceptance order for effects and preserve asserted composition time separately.

## 5. How authors can work in a separate forecast root

### 5.1 Reuse the hierarchy while keeping the work independent

**Proposal.** Give forecast work its own logical root, illustrated by `forecasts/` beside `data/`. The name is configurable. Keep forecast originals, authored records, note revisions and review material outside the statistical tree. Use the same concepts of retained evidence, explicit transformations and named outputs. The shared analytical universe can consume a deliberately released projection. No forecast draft should appear in a statistical scan.

| Code | Logical location or owner | Content and write rule | What a reader may infer |
|---|---|---|---|
| F1 | `forecasts/originals/<document>/<capture>/` | Exact accepted source, with the supplied filename as metadata. Add a capture on replacement. Copy from an editable working file | What arrived, including the original if access permits |
| F2 | `forecasts/records/<document>/<set>/` | A confirmed table set, for example CSV with a descriptor, supplied directly or derived from F1. Retain the origin, interpretation and scope | What the author meant numerically, within the recorded scope |
| F3 | Forecast document and review store | Revision composition, note, source links, presentations, tasks, discussion, receipts and issue decisions. Local drafts can be private. Shared events have one authority | What was asked, seen, decided and issued |
| F4 | Retained packet storage | Exact disclosed views and issued files referenced by F3. Deduplicate identical bytes only within compatible retention and access boundaries | Which representation is recoverable |
| F5 | Common `universe`, forecast relation | A selected, typed numerical projection tied to an issue and source set, optionally linked to statistical definitions | What can be compared under the stated permissions and method |

Only F1 and F2 need to be familiar file collections for authors. F3 and F4 are responsibilities, with placement chosen by the host. A team implementation can store them behind one service. Avoid introducing compulsory author-facing folders for chat, pending approvals, accepted items, rejected items or copies of every revision. Each creates another way to mistake a file operation for a decision.

No permanent `readables/` layer is required. A parse preview can be transient. The exact crop of an unmapped workbook that was actually disclosed has lasting evidential value and belongs to P. A cache of extracted text may be discarded. Losing the only retained fragment about which Pat asked a question would be a different event.

### 5.2 Two inputs, one confirmation and a fallback

| Code | Author's action | System action | What becomes reviewable |
|---|---|---|---|
| F6 | Edit an ordinary workbook, then select “Update from original” | Copy the exact input, parse known ranges, propose changed keys and interpretation, show unmatched areas, await confirmation | A new records set for confirmed ranges, alongside the retained original and note |
| F7 | Supply a ready table or paste a structured range | Capture the submitted rows, validate keys and units, preview additions, replacements, deletions and gaps | A direct set with table and row references. No fictitious source workbook or empty originals directory required |
| F8 | Share an unusual workbook without mapping it | Preserve the disclosed rendering and any selected fragment. State that coverage is visual | A document or excerpt can be discussed and approved for a stated purpose. Automatic numerical integration remains unavailable |
| F9 | Change only the explanation | Reuse captures and records. Freeze the revised note and presentation | A new reviewable occurrence without reparsing or duplicating the table |

An author can work in place on an ordinary file. A watched directory may suggest a new candidate after a stable read. The editable file is separate from the retained capture. A write in progress, an incomplete upload, a changed source after preview or a parser update cannot advance the submitted review. Recheck the selected source, parser and mapping identity, destination document, parent and expected draft before applying. Show the difference again if any changed.

A direct records file is first-class input. Retain the submitted bytes or a faithful input snapshot and its receipt even if no conversion is needed. A ready table can serve as both received evidence and confirmed records without a second physical copy. This covers analysts who prefer small tables and those who maintain complex spreadsheets. The user should never have to reproduce all workbook logic in a second table just to get a colleague's opinion.

### 5.3 The smallest useful table contract

A descriptor shared by the table can supply its document, set, source kind, definition references, horizon, missing-value policy and whether this is a full replacement or a patch. A numerical row needs a locally unique key, typed value or explicit value state, unit and scale, economic meaning, input or derived role, and its origin. Preserve source precision separately from presentation rounding.

| Code | Document and set | Series, scenario, period and basis | Value and unit | Evidence |
|---|---|---|---|---|
| F10 | A · Set 1 | Corporate · Base · 2028 year-end stock | 117 × 10¹² RUB | Capture 1, Central D5 |
| F11 | A · Set 2 | Corporate · Base · 2028 year-end stock | 115 × 10¹² RUB | Capture 2, Central C6 |
| F12 | A · Set 2 | Corporate · Alternative · 2028 year-end stock | 120 × 10¹² RUB | Capture 2, Other path C6 |
| F13 | B · Direct set 1 | Corporate · Base · 2028 year-end stock | 109 × 10¹² RUB | Submitted table and row key |

These four rows illustrate part of the selection. Include table or dimensional scope, perimeter, calendar, interval and measure definition wherever they distinguish claims. Check duplicates before building a dictionary. Distinguish a reported zero, a blank, an explicit removal, an unavailable value and a value outside the submitted range. Omission in a patch leaves the prior value. A replacement must show the expected coverage and every missing key.

### 5.4 When both the workbook and the table change

If a user edits a derived record while another updates the source, retain the shared base. For a base of 117, a workbook proposal of 115 and a manual override of 116, present all three with origin and reason. Let the author choose the workbook, retain an explicit override or enter a reconciled value. Record the choice. Never silently write that choice back into the original.

When the workbook alone changes, the default proposal follows its confirmed mapping. When both sides converge to 115, show agreement on the value while preserving both origins. A changed definition, formula authority or unit interpretation can still require review. Updating the parser on an unchanged capture creates a new interpretation candidate. A discrepancy against the accepted records is a finding about extraction, independent of any change in the analyst's view.

### 5.5 Why folder states fail as a review protocol

Moving a workbook into `approved/` cannot represent one approval and one objection, two audiences, a withdrawn request followed by a fresh request on the same bytes, or a late answer after replacement. Writing one JSON file per reviewer can represent separate answers. It still needs an authority for membership, assignment changes, mutual exclusion, issue order, late replies and recovery. Once these are implemented the folder carries messages for a protocol. The protocol is the part that decides.

Keep immutable inputs and table sets enumerable for inspection. Keep mutable selections conditional on an exact prior state. If retained material is missing, mark the affected view unavailable and recover that specific item. Never reconstruct approval from directory names, modification times, the latest parsed records or a freshly calculated workbook.

## 6. Where the conversation belongs

### 6.1 Preserve the original and relate it to later material

Each discussion has a stable identity, creator, audience, opening question, baseline and one or more immutable anchors. Replies point to a message and may add evidence from another revision. Assign responsibility for the next answer separately from responsibility for confirming closure. A query about rates can start at a cell, cite a paragraph and affect several figures. It needs one thread with multiple links.

| Code | Target | What to keep at creation | How to show it in a later revision |
|---|---|---|---|
| H1 | Document | Document, topic and context at opening. Example “Should we include an adverse path every year?” | Keep in the document discussion. Do not mark every revision disputed |
| H2 | Submission | R, P, section or whole view, Q if the question is procedural | Retain in the old review. Surface unresolved obligations and relevant links to the successor |
| H3 | Series or group | Local definition, dimensional perimeter, scenario and period range, expanded membership at that time | Show which members matched, disappeared or changed definition. New group members do not silently inherit the question |
| H4 | Mapped cell | R, P, series, scenario, period, basis, scale, raw and displayed values, effective result, source fragment | Show the original and the unique confirmed counterpart. Explain movements and changes separately |
| H5 | Note or quotation | R, block ID, exact wording, surrounding context and positions within the retained text | Display quotation beside its successor or report an unresolved link. Treat repeated or split passages cautiously |
| H6 | Unrecognized range | Capture and sheet reference, range, clipped original view, headings, row context, selected token and visible unit | Offer the stored fragment and a manual side-by-side match. No inferred numerical delta |

Storing a quote with surrounding text helps a reader distinguish repeated passages [S1]. A paragraph ID is a useful candidate generator. Reusing the ID after a complete rewrite does not prove that the argument survived. Preserve the wording seen by the reviewer.

### 6.2 A matching decision with an explicit failure path

1. **Check eligibility.** Confirm current access to the relevant history, thread and target. Require the correct document and an explicit parent or cross-document comparison. A forwarded reference confers no additional access.
2. **Find candidates.** For a cell, compare confirmed series definitions, scenario role, period and dimensional scope. For a passage, try the block and its quote in context. For an original-only crop, begin with a human link.
3. **Classify.** Use confirmed unchanged, confirmed changed, suggested, ambiguous, missing or incomparable. Distinguish loss of access from deletion. Avoid disclosing that hidden material exists when the viewer lacks that right.
4. **Record the relationship.** Save the source anchor, candidate, evidence, establishing actor or rule, time and replacement of any earlier mapping. A correction adds a new assertion. The original anchor remains fixed.
5. **Determine the consequence separately.** A match can justify a comparison. Only a scoped human action can satisfy a required response. An identical value can still have an open question about its method.

For a confirmed change from 117 at `Central!D5` to 115 at `Central!C6`, the reader sees both values and the original question. The unchanged alternative at 120 moves in the same way. It appears under movements unless a question or change of meaning warrants attention. If the retained material contains twelve comparable cells, say “1 of 12 compared values changed.” This statement covers only those twelve cells.

### 6.3 Which discussions follow the reviewer

| Code | Condition | Default rendering in Q2 | Effect on issue |
|---|---|---|---|
| D1 | Open blocker in Q1 with confirmed successor | Show Q1 question, reply, old amount, new amount, note delta and named resolver | Create a Q2 obligation referencing the same thread, initially pending confirmation |
| D2 | Mandatory question cannot be mapped, including a deleted row | Show under “Needs review” with old evidence where allowed. Require an explicit conclusion on omission or replacement | Block until the authorized resolver accepts a disposition |
| D3 | Open advisory question on comparable material | Show a linked discussion with origin label. Offer to continue or conclude | No veto unless formally made a blocker under the rule |
| D4 | Closed question on unchanged material | Collapse in linked history. Show on request | No automatic reopening |
| D5 | Closed question whose supporting value or rationale changed again | Highlight “Previously resolved on R1. Basis changed.” Offer a new scoped follow-up | Reopen explicitly, or require confirmation when the original rule calls for it |
| D6 | Different author, different purpose or incompatible comparison | Keep discussions separate. Permit an intentional, authorized citation | No transfer of resolution or approval |
| D7 | Recipient can see R2 only | Show just the permitted new view and any separately authorized rephrasing | A required resolver lacking necessary evidence must be replaced or supplied an authorized view before issue |

The replacement transaction fixes the set of outstanding obligations it examined. A newly committed blocker must either be included or cause that transaction to refresh. A message on a retired review can add context. It cannot retroactively impose a binding obligation on the current one. Provide “Raise on current review” to authorized participants.

**History after editing a message.** Preserve the wording relied on at decision time alongside any later correction. Link a correction to its predecessor and show the author and acceptance time. If an access or retention rule requires removal, restrict the affected material and retain only the permitted indication of its unavailability. A missing explanation can limit later verification. Never substitute newly written text for what was reviewed.

A question, reply and quote can reveal more than a cropped workbook. Recheck permissions on the discussion, the two views, attachments, search results, counts, previews, notification bodies and exports. When a different audience needs an explanation, ask the author to supply a separately authorized summary. Preserve attribution to its writer. Never present the summary as the original words of a restricted user.

### 6.4 A conversation the reader can reconstruct

> **Pat · Q1 · Corporate, Base, end 2028 · 117**\
> Which rate path supports this? I would use 115 if easing starts later.
>
> **Jo · Reply to Pat**\
> I have moved the first reduction to the second half. That lowers the closing level. I will update the assumptions paragraph.
>
> **Change shown on Q2**\
> 117 → 115 trillion RUB. Other path 120 → 120. “Rates fall early” changed to “Rates stay high through June.”
>
> **Pat · Resolve for Q2**\
> The revised paragraph and the level now agree.
>
> **Pat · Decision on Q2**\
> I approve both paths and the revised note.

The earlier late approval appears with Q1 in this view. The proposal and reply can be useful on Q2 even when that earlier decision has no effect on Q2. Closing the discussion and deciding can be presented as two explicit choices in one confirmation. Record both effects separately and reject the combined operation together if either precondition has changed.

## 7. What it means to act on a suggestion

### 7.1 An alternative number is an offer to change a specific claim

Store the proposed value, unit, scale, scenario, period, reason, intended target and expected current value. Distinguish “enter 115 as an assumption” from “show 115 as the resulting annual balance.” The latter may require a change to an operand, an authority choice or an explanation that the apparent target is derived. A suggestion on a visual crop can be textual until an author confirms its mapping.

| Step | Participant and action | Guard | Visible consequence |
|---|---|---|---|
| PR1 | Pat proposes 115 in place of effective 117 | Can discuss this view | A pending suggestion. Neither the workbook nor the draft changes |
| PR2 | Jo chooses Preview | Same claim and expected state, or an explicit reconciliation | Show entered and effective values, calculation basis, dependent changes and note edits |
| PR3 | Jo accepts for drafting | Confirmed target and current draft token | Apply one patch, link the draft edit to the suggestion and recompute. Preserve prior source evidence |
| PR4 | Jo declines | Can respond as responsible author | Record the rationale, e.g. “The closing stock follows December.” The reviewer can maintain the objection |
| PR5 | Jo submits evidence | The successor contains the claimed outcome or an explicit explanation | Mark answered or addressed on this successor. Pat receives the exact comparison |
| PR6 | Pat confirms or reopens | Current resolver, correct evidence and issue generation | Close this obligation or reopen with a reason and a named next actor |

On a second proposal of 116 against the same 117, accepting 115 first makes the second proposal stale. Offer Compare with 115, Revise proposal or Decline. The author cannot accept a batch of competing suggestions into the same key without choosing an outcome. Preserve replies even if the proposal is withdrawn before application.

### 7.2 When an accepted 115 still produces 117

Consider a yearly balance whose December input is 117. The closing quarter and the annual balance follow that input. The annual entered value also starts at 117. With calculated authority selected, a valid manual edit can record 115 as the annual input and still yield 117 as the effective annual balance. In the local exercise the new revision could be sealed and the exported main table still showed 117.

> **115 was saved as an alternative. The annual balance is still 117.**\
> December supplies the closing level. Inspect the source month, review the calculation choice or explain why you retained 117.\
> Inspect December · Compare calculation choices · Reply

Avoid an automatic change of calculation authority to make the suggestion look successful. If Jo legitimately changes the basis, show the old and new basis, discrepancy and effect on dependent values. A proposal targeting a result reaches “reflected in R2” only after comparing the **effective** output under the confirmed definition with the expected value. Inspect exact values and displayed rounding. “115.00” can hide a difference relevant to a rule.

With simple annual inputs 105, 117, 130, changing just 117 to 115 lowers 2028 growth from 11.43% to 9.52% and raises 2029 growth from 11.11% to 13.04%. A reviewer needs to know that the 2029 **level** did not change. The change to its denominator explains the higher growth. These checks use the author's numbers alone.

### 7.3 Who can close or reopen a question

Use **open → answered → closed**, with a return to open from either later state. A reply is a message. The responsible author may explicitly mark an answer ready for checking and attach its evidence. A resolution can say corrected, explained and accepted, concern withdrawn, or omission accepted. Show which one occurred.

For an advisory question, the asker can close it or withdraw the suggestion. For a blocker, the person who raised it or the named successor with resolution authority must inspect the cited evidence and confirm. Record the authorization for substitution and the reason. The author may resolve an issue they own as an author. Self-certifying an objection raised by a different required reviewer is excluded from the first route. An obsolete mandate can be withdrawn and replaced transparently if the reviewer is unavailable. Quiet deletion and automatic expiry cannot clear the blocker.

A reopened blocker supersedes its earlier clearance for the active round. If decisions were already recorded, hold issue and require fresh explicit decisions on a successor round after resolution. Preserve original votes. This conservative policy avoids implying that an approval covered an argument raised later. After issue, open a correction case and assess whether to withdraw use. Never edit the original issue record.

## 8. Who can act and what changes

### 8.1 State belongs to several independent objects

| Code | Object | Representative states or facts | Owner of change |
|---|---|---|---|
| Z1 | Document | Open or archived, with draft, submitted and issued pointers that can differ | Author or document custodian |
| Z2 | Revision and presentation | Frozen once admitted. Availability and supersession are separate facts | Author prepares, authority records an occurrence |
| Z3 | Round | Prepared, active, withdrawn, superseded or issued. Active outcome can be waiting, blocked or eligible | Initiator or issuer under the route policy |
| Z4 | Task | Waiting for stage, assigned, awaiting input, answered, transferred, cancelled or superseded | Assignment authority and designated participant |
| Z5 | Discussion obligation | Open, answered, closed, reopened, with scope and evidence | Named resolver and authorized participants |
| Z6 | Decision | Immutable answer and original disposition. Later withdrawal or retirement changes its use | Authorized holder of the specific position |
| Z7 | Delivery and analytical publication | Pending, confirmed, failed, uncertain, superseded or withdrawn as applicable | Separate responsible operators or adapters |

A screen may truthfully show “Draft 4 · Review 2 waiting on Pat · Issue 1 available · 1 open question.” Replacing those facts with a single “In progress” destroys the information a colleague needs. The product should derive a concise summary from the underlying records and expose the reasons.

### 8.2 Action and permission matrix

A role is scoped to the document, action, packet and time. One person may author and initiate. For the first route require an independent decision maker. The issuer may be the author if explicitly authorized to issue. A technical administrator has no implicit vote.

| Code | Action and actor | Preconditions checked at acceptance | Transition and history |
|---|---|---|---|
| A01 | Author saves or imports | Edit right, current draft basis, confirmed changes | Advance draft only. Prior requests stay fixed |
| A02 | Authorized sender shares, asks or submits | Can disclose each component to every selected recipient. Frozen view and explicit purpose. Decision route has a nonempty roster | Create Q with named tasks as required. Record pending notices |
| A03 | Recipient opens or acknowledges | Current right to the selected packet and action | Record a permitted read or acknowledgement if needed. No decision |
| A04 | Participant asks, replies or proposes | Discuss right on anchor and thread audience | Append message. A blocking obligation requires the additional right to raise one |
| A05 | Author applies or declines a suggestion | Target and basis still match, or user approved reconciliation | Link the edit or rationale. Preserve open objections |
| A06 | Resolver confirms or reopens | Exact obligation, current state, evidence and authority to resolve | Append disposition and update eligibility. Reopening after a vote requires renewed consideration |
| A07 | Participant requests advice | May disclose the selected context to the adviser | Create an advisory child with a return recipient. Parent position stays with its holder |
| A08 | Holder commissions a prepared opinion | Preparation permitted, named preparer and due time, defined deliverable | Add a child for a draft conclusion. Track the parent's dependency |
| A09 | Preparer returns or declines | Current child task, recipient and purpose | Complete the child with opinion or reason, route to its initiator. Reopen the parent's next action |
| A10 | Authorized holder or route owner delegates | Delegation expressly allowed, open position, eligible substitute, bounded scope and no conflicting assignment | Retire old grant, assign the same position under a fresh grant, record both actors |
| A11 | Route owner revokes an open delegation | Authority and expected grant still current. No accepted decision for the position | Retire substitute. Restore through another fresh grant or show unassigned and blocked |
| A12 | Assigned holder approves | Active mandate, matching view, current grant, satisfied prerequisites, no unresolved blocker in the holder's scope | Record one positive decision. Recompute remaining obligations |
| A13 | Assigned holder objects | Same target and mandate, reason provided | Record a negative decision, block issue and present the substantive disagreement |
| A14 | Assigned holder returns for revision | Same target and mandate, requested change and responsible recipient | Record a return, require rework or an explicit new request. Preserve the original task outcome |
| A15 | Initiator withdraws the request | Still unissued and correct current round | Close outstanding tasks, preserve recorded answers, notify participants and invalidate pending calls to act |
| A16 | Initiator replaces or resubmits | Verified successor packet, new roster and blocker disposition, expected predecessor | Atomically retire the active predecessor if any and open fresh Q and T identities. Carry zero votes |
| A17 | Decider retracts a decision before issue | Own decision, permitted retraction and still pre-issue | Append retraction, hold issue and require a fresh round. No mutation of the earlier response |
| A18 | Issuer releases | All predicates in §9.3 pass in one authoritative decision | Commit I, evidence and pending delivery intents. Freeze the reviewed packet |
| A19 | Authorized custodian withdraws an issued result | Exact issue, authority over its use, recorded reason and disposition | Mark subsequent use withdrawn, warn recipients and update projections. Keep the historical issue |
| A20 | System receives an in-flight reply to retired Q | Exact old grant and view established, historical receipt permitted, access still valid, no earlier answer for this position | Store against old Q with historical-only effect. No completion or notification of approval on the successor |

An unassigned reviewer can still comment under a discussion grant. Declining to take an assignment leaves an unsatisfied position until it is filled under a valid mandate or the route is withdrawn. Requesting clarification leaves the task open. Returning for revision is a terminal response to that task. These are different actions even when the recipient types the same words.

### 8.3 Consultation, commissioned preparation and delegated decision

| Code | Pat's intent | Sam's deliverable | Where the result goes | Can Pat still decide? |
|---|---|---|---|---|
| O1 | “What do you think about the rates?” | Optional advice, no veto | Back to Pat, with permission to share further checked separately | Yes. A pending consultation is informational unless explicitly required |
| O2 | “Prepare my conclusion and the supporting analysis” | A draft conclusion or a documented inability to prepare it | Back to Pat for review, revision or adoption | Yes. If required, first obtain or explicitly discharge the preparation dependency |
| O3 | “Decide for me on these two paths and the note” | A binding response under an expressly transferred mandate | To the same approval position, visible to Pat and the initiator within scope | Only after a valid return of an unfilled position under a fresh grant |

For O1 and O2 retain the identity of the person who asked the child question. It may be Pat, even when Jo initiated the overall approval. Sam's positive answer must land in Pat's inbox. Jo sees that Pat's decision is outstanding. The substance of Sam's private answer reaches Jo only through an authorized action. A required preparer who declines has answered the child task but has not supplied the required work. Pat must arrange another opinion or seek an explicitly allowed waiver.

Keep the first product narrow. Offer Ask for input with return to requester. A role called Forward is too ambiguous. Defer transfer of decision rights until mandate checks, revocation and substitute recovery are implemented. Until then an absent reviewer requires an explicit replacement request with an eligible reviewer and visible history.

### 8.4 Delegation cannot create another vote

A delegation is an assignment change within one required position. Limit the first supported form to one hop. Reject cycles, self-delegation, widening the view or duration and any attempt to assign two independent required positions to the same decision maker when independence is required. A delegate needs independent access to the full proposition. An appointment without that access leaves the position blocked.

Use explicit grant generations. If Pat holds grant 0, Sam takes grant 1 and Pat returns under grant 2, a delayed grant-0 action is stale even though Pat's name matches. If Sam decides while grant 1 is active, a later revocation cannot erase that decision. A revocation accepted first prevents Sam from filling the position. The local order experiment in §14.6 tests both directions.

## 9. How competing answers become one outcome

### 9.1 Select a policy before asking for decisions

| Code | Route | What makes it ready | When it pays for itself | Failure to prevent |
|---|---|---|---|---|
| RT1 | Direct, one required decision | One named holder approves the exact packet and other gates clear | Most bilateral reviews and first release | A positive comment masquerading as a decision |
| RT2 | Parallel, all named decisions required | Each distinct required position approves the same subject. One objection or return prevents issue | Independent assessments with no upstream dependency | Counting messages, accepting the last response or losing one person's answer |
| RT3 | Sequential, all stages required | Each prior stage passes before the next task activates. Required stages share the frozen subject | A later judgment depends on earlier clearance | Premature downstream decisions or preserving a stage after its basis changed |
| RT4 | Any eligible person may cover one position | One successful, exclusive claim to a single position and its qualifying response | Genuine interchangeable duty coverage | Treating independent review positions as substitutes |
| RT5 | Quorum with exceptions | Explicit population, threshold, independence and veto rules fixed at submission | A standing body with an established decision rule | Inferring a majority from those who happened to reply |

Use RT1 first. Expand to RT2 with a fixed set of required reviewers and separately identified advisers. Keep the operating controls for RT1 and RT2 the same. RT3 should require a named dependency such as confirmation of the basis before approval of the combined result. A hierarchy of job titles alone offers no technical reason to serialize independent work.

Under ideal availability, if two independent reviews take 30 and 45 minutes, the earliest parallel completion is 45 minutes versus 75 minutes in sequence. If the first reviewer routinely returns the document and the second cannot proceed usefully, the sequential route avoids that second review. These are illustrative scheduling bounds. Actual waiting, rework and availability need observation.

### 9.2 Two reviewers with different decisions

| Code | Pat | Sam | What the author sees and can do |
|---|---|---|---|
| V1 | Approve | Pending | “1 of 2 approvals. Waiting for Sam.” Pat's task is complete |
| V2 | Approve | Object | “Disagreement. Sam objects to the rates assumption.” Ask for evidence, discuss, withdraw or open a fresh review |
| V3 | Return | Approve | “Revision requested by Pat. Sam approved this submission.” Keep both responses and the requested change |
| V4 | Object | Return | Show both reasons, one substantive objection and one rework request. No inferred precedence that loses either |
| V5 | Approve | Approve | Show votes complete. Verify issues, coverage, authority and packet before permitting issue |
| V6 | Approve | Positive advice | If Sam is an adviser only, show one decision and one opinion. If Sam also owes a decision, that position remains open |

For parallel review, continue collecting the other assigned conclusions while blocked unless the initiator explicitly closes or replaces the round. This preserves a complete set of comments for the next draft. A fast-stop design that cancels remaining tasks after the first objection can be appropriate for expensive dependent work. It should make the cancellation explicit and preserve anything already received. The recommended parallel design produces the same set of substantive answers in either arrival order.

For a sequential route activate later stages only after the earlier conditions hold. Preparation may occur early. A prewritten conclusion becomes binding only through a valid action on an activated assignment. When the packet changes, restart the route. Reusing an earlier stage on a separately scoped unchanged component requires a dependency and equivalence policy beyond the first implementation.

### 9.3 The issue test, stated so that it can fail

Let S be the frozen set of required approval positions for Q. Let A be the set of positions with eligible positive decisions for that exact request and presentation, after checking the authorized assignment history. A and S contain position identifiers, never message identifiers. The first implementation expects one position. The extended parallel rule can use the same test for a larger S.

| Code | Required evidence at issue | Deny or hold when |
|---|---|---|
| G1 | Issuer has current authority for this purpose, audience and issue destination | Authority unavailable or the audience is wider than allowed |
| G2 | Q is the current active approval round for its document and purpose. The issuer supplied the expected generation | Supersession, withdrawal, retraction, unresolved hold or a different active round |
| G3 | Original complete roster is available, S is nonempty, every obligation and required stage is accounted for and independence holds | An assignment disappeared, duplicate coverage is forbidden or the reader only has a filtered view |
| G4 | A equals S, with exactly one effective decision per position and complete supporting grant history | A missing, disputed, negative, returned, unauthorized, historical-only or conflicting result |
| G5 | All blocking obligations are resolved for the cited evidence and required dependencies are satisfied | An unresolved link, reopened finding, stale confirmation or missing preparation |
| G6 | P and its components can be independently retrieved and verified, with the expected note, numeric scope, calculation disclosure and required checks | Missing material, silent downgrade, altered rendition or a failed mandatory check |
| G7 | The proposed issue matches the examined packet. Its intent and predecessor satisfy the current issue policy | Another issuance won, content drifted, eligibility expired or settlement of an earlier attempt remains unknown |

Evaluate G1–G7 against one ordered decision state. Capture the evidence references and commit the issue conditionally. If remote bytes have to be staged, finish and verify staging before the final decision. Bind the verified immutable identities at commit and verify them on retrieval. A client-side green badge is a preview of eligibility. The authoritative operation must check again.

An objection arriving after an approval can never be erased by the earlier green status. A deleted reviewer cannot reduce the denominator. The empty set fails even if the implementation language evaluates an “all” expression over no rows as true. A missing evidence record is a reason to suspend issue and reconstruct it from an authorized source.

### 9.4 Deadlines, escalation and dissent

Display the deadline and business time zone in the request. Distinguish an advisory due time from a hard cutoff. By default mark a task overdue and prompt its owner and initiator. Continue to accept a qualified answer while the request is live. A hard cutoff is a declared eligibility rule checked by the authority. A late submission can be retained as history without filling the position.

For a persistent disagreement the owner can seek advice, change the forecast or retain the disagreement and decline to issue. If a separate policy permits a higher authority to decide, open a distinct escalation mandate that discloses the dissent. Label its result as an exception under that authority. It is inaccurate to report unanimous agreement. No implicit override, automatic approval at expiry or retroactive change to the roster belongs in the first release.

## 10. How to handle overlapping work and lost replies

### 10.1 Select the right conflict boundary

| Code | Concurrent actions | Safe outcome |
|---|---|---|
| X1 | Two authors save from the same draft | One conditional save succeeds. Preserve the other's pending edits and show a three-way comparison |
| X2 | Two users add independent replies | Append both under their message identities. Do not overwrite a thread snapshot |
| X3 | Pat and Sam decide on separate required tasks | Both can succeed on the same live round. A vote by Pat need not invalidate Sam's unchanged task |
| X4 | Two devices send different answers for Pat's task | First eligible terminal answer occupies the position. The second sees the recorded outcome and a retraction route |
| X5 | A resolver confirms while the cited evidence changes | Require the expected obligation generation, anchor link and evidence. Refresh on mismatch |
| X6 | A blocker arrives during replacement or issue | Serialize the eligibility change with the decision. Include it or require refresh. After issue, route as a correction |
| X7 | Initiator replaces while a reviewer answers | Use the ordered boundary in §10.2. Retain the old answer at its proper target |
| X8 | Issuer releases while the initiator withdraws | Withdrawal first blocks issue. Issue first requires the distinct withdrawal-of-use path |
| X9 | A delegate acts while a grant changes | Compare the exact active assignment and position. Never substitute a current name for the old grant |

A single document-wide counter for all discussion, presence, reads and decisions would make legitimate work continually stale. Give each edit the smallest adequate condition, then use a shared ordering boundary for changes that affect the outcome. A thread reply can append with its parent and audience checks. A decision needs current route, position, grant and subject checks. An issue must account for the entire route. Conditional HTTP updates can express a stale representation test [S2]. They leave the domain checks and retry semantics to the application.

When two parties edited disjoint cells, prepare a merge candidate from the common draft, current draft and pending edits. Re-evaluate calculations and dependent explanations before accepting. A different cell can supply the denominator of the disputed ratio. Never infer that disjoint coordinates imply independent meaning. A note-only edit deserves its own comparison even if every displayed number is equal.

### 10.2 How the order of acceptance changes the effect of a reply

Use an authoritative sequence within the review history. Record composition time when supplied, reception time and acceptance sequence. An offline action has no confirmed effect before the authority commits it. The product can detect and preserve a reply arriving from a previously issued assignment without keeping retired tasks actionable on the normal screen.

| Code | Order at the authority | Original request Q1 | Successor Q2 |
|---|---|---|---|
| L1 | Private draft 115, Q1 answer, no replacement | Valid answer to 117, subject to all Q1 checks | No Q2 yet |
| L2 | Q1 answer, replace, retry Q1 answer | Original effect retained, retry retrieves the original receipt plus current status | New decision due |
| L3 | Replace, first arrival of Q1 approval, retry | One historical approval on Q1, explicitly late, one receipt | New decision due. Show old question, reply, 117 and 115 if permitted |
| L4 | Withdrawal, new Q on the same R and P, old action arrives | Historical-only where permitted. Never fill a withdrawn position | Different mandate even on identical bytes |
| L5 | Membership revoked or assignment never valid | Reject the attempted decision. Record a bounded diagnostic if permitted | No decision and no disclosure of a restricted successor |

To preserve L3, keep the old assignment history. Check that the actor held that assignment for that request and was entitled to respond when it was retired, and that policy still permits accepting that historical response. Retirement through supersession differs from loss of authority or substitution before retirement. A known old request should open read-only. Offer “Open replacement,” never a hidden automatic retargeting of the old approval.

### 10.3 The write contract

Each consequential command carries a caller-generated stable operation ID, action kind, exact subject, expected state, structured payload and, where needed, reason. Obtain the actual principal from the trusted execution context. Scope the operation ID to that principal and the authority. Persist it before sending so a restarted client can settle an uncertain outcome. Bind the command body to every meaning-bearing field, including the selected task, grant, decision, attachments and reason. Transport attempt counters are separate.

A proposed acceptance algorithm follows. The details of storage and transport can vary.

1. Establish the caller and authority. Check permission for the operation or for a limited lookup of an earlier receipt. Avoid exposing another participant's result.
2. Within the ordered write boundary, look up the caller's operation ID. On a matching body return the original result, subject to current disclosure rights. A different body under the same ID is a conflict. Show current status separately.
3. For a new operation load the exact request, task and grant. Validate purpose, audience, required evidence and preconditions. If the sole change is retirement, classify any permitted old reply as historical-only. Never resolve a supplied target by looking up the current document head.
4. Enforce uniqueness at the business position as well as at the command. A new operation ID cannot manufacture a second answer. Reject conflicting terminal actions and direct the actor to the recorded outcome or the retraction procedure.
5. Commit the answer or other transition, authoritative history entry, receipt and durable pending notifications together. Recompute the affected obligations or mark derived views for refresh at the new sequence. The write must either retain all required parts or retain none.
6. Deliver notifications independently. A fresh reader must recover the same business outcome before any notification arrives. Associate retries with the original event, recipient and channel.

The same lookup-before-freshness principle applies to submission, closing an issue, delegation, issuance and analytical handoff. A retry of an approval that succeeded before replacement must report that original success. Re-evaluating the retry solely against today's round could incorrectly label an on-time answer late. Receipt lookup never grants fresh power to change the old state.

### 10.4 Failure, cancellation and recovery

| Code | Failure | What the client should show | Recovery owner and action |
|---|---|---|---|
| K1 | Failure before any confirmed write | “No confirmed response.” | Client checks by operation ID before repeating |
| K2 | Connection lost after a possible commit | “Checking whether your decision was recorded.” Disable an independent second submission | Authority returns the receipt or an authoritative absence. Retry the identical command only when safe |
| K3 | Notice lost after commit | Inbox still shows the recorded task or decision | Dispatcher resumes from the retained pending event |
| K4 | Client closes before delivery settles | Packet and decision remain available. Delivery status stays pending or uncertain | A permitted successor checks that attempt, destination and member set before resending |
| K5 | Local cache is empty, corrupt or behind | “Status unavailable” or “Last confirmed at …” | Rebuild projections from the authority. Never infer an empty roster |
| K6 | Recovery restores an older copy | Suspend binding operations whose later effects are unknown | Reconcile the accepted tail, pending operations, external receipts and writer ownership before reopening |
| K7 | User cancels after pressing Send | “Cancellation requested. Checking the result.” | Resolve the original operation. A committed request requires an explicit withdrawal |

An unavailable authority still permits drafting and, where allowed, examining previously retained material. A pending reply can be stored locally as unsent. First release should require a fresh connection for binding decisions. Replies already in flight can nevertheless arrive after replacement. Automatic creation of a new request on reconnection would change the user's intent.

## 11. What deserves the recipient's attention

### 11.1 Four surfaces for a short working day

**Inbox.** Start with “My decisions,” “Questions for me,” “Opinions requested” and “Sent by me.” Each row identifies the author, purpose, short document title, revision and round, due time, change summary and next action. Give replaced tasks a history route and remove them from the active count. A stale local row must refresh before accepting a consequential action.

**Review.** Lead with the exact proposition, the parts the recipient may see and a concise change summary. Keep the table, note and selected discussion together. Provide “Jump to next unresolved question,” “Compare with what I last reviewed” and “View full submitted material.” A reviewer opening the case for the first time needs the full basis. A returning reviewer needs a change summary relative to the edition they actually saw, which may precede the immediate parent.

**Sent and waiting.** List each required position, holder, task state, reason for any hold, last confirmed time and next permitted action. Show “Sam is preparing advice for Pat. Pat still decides.” The author should be able to see that distinction without access to the advice itself. Offer Remind, Withdraw or Prepare replacement with the effect explained before confirmation.

**Issued history.** Show the use for which the result was issued, exact files, note and scope, responsible issuer, decisions at issue, current eligibility, replacement and delivery status. Give reviewers a stable link to the historical view and users looking for a working reference a separate link to the currently eligible issue. A corrected issue may supersede an earlier one without erasing its past use.

### 11.2 Wording for difficult moments

| Code | Display text | Primary action |
|---|---|---|
| U1 | “You are reviewing 117. The author has submitted 115. Your earlier reply will stay with 117.” | Compare and open the new request |
| U2 | “Your approval of Review 1 was recorded after replacement. Review 2 still needs your decision.” | Review changes |
| U3 | “The twelve compared amounts are unchanged. The rates assumption now extends through December.” | Compare paragraphs |
| U4 | “Two possible matches for the earlier question. The original shows 117 at D5.” | View original and choose a counterpart, or leave unresolved |
| U5 | “Pat approved. Sam objects to the assumption. This packet cannot be issued.” | Read both responses |
| U6 | “You are preparing an opinion for Pat. Pat retains the decision.” | Return opinion to Pat |
| U7 | “This answer was already recorded. Receipt 24. The request has since been replaced.” | View receipt and current request |
| U8 | “Another editor saved a change. Your edits are still available.” | Compare both edits |
| U9 | “The reviewed note is missing from this copy. Approval is unavailable.” | Retrieve the complete packet |
| U10 | “The decision is recorded. Delivery to one recipient is still uncertain.” | Check that delivery |
| U11 | “This view covers an excerpt. The remaining workbook was outside the request.” | Inspect scope |
| U12 | “The statistical comparison is unavailable. The submitted figures and note are ready to review.” | Continue review |
| U13 | “An updated observation is available. The issued forecast still uses the earlier basis.” | Compare vintages |
| U14 | “You are viewing a withdrawn issue. Check its replacement before using these figures.” | Open use history |

The detailed messages above assume the viewer may see the cited material. On a restricted screen use a generic “The earlier request is no longer active” and an authorized next action. Use text labels and keyboard navigation for status and change indicators. Announce a newly available response without moving focus out of an unfinished reply. The accessibility principle for status messages supports this design goal [S3]. A desktop implementation requires separate keyboard and assistive-technology tests.

### 11.3 Attention is a separate choice from delivery

| Code | Event | Immediate recipient and reason | Required response or lower-priority treatment |
|---|---|---|---|
| N1 | New decision or commissioned opinion | Assigned person, because work is now due | Explicit decision, return of opinion or decline. Keep in inbox until settled |
| N2 | Direct question, blocking objection or requested change | Responsible author or selected respondent | Reply, revise or explain. Group related messages on one thread |
| N3 | Response ready for confirmation | Named resolver | Confirm or reopen when blocking. Other followers may receive a digest |
| N4 | Replacement, withdrawal or grant transfer | People with an invalidated task and those newly responsible | Disable stale action immediately. Only the new holder has a new task |
| N5 | Lost decision acknowledgement or issue failure | Actor whose attempted effect is uncertain | Resolve the receipt. Avoid sending the uncertainty as a new decision request |
| N6 | Deadline at risk or missed | Holder and, on escalation, initiator | Remind or arrange a substitute. Deduplicate by deadline milestone |
| N7 | Issued packet withdrawn or materially corrected after circulation | Affected recipients and issuer | Give immediate use warning. Require acknowledgement only when explicitly necessary |
| N8 | Advice returned, overall review complete or final issue available | Requester or waiting issuer when an action becomes possible | Act on advice or issue. Other permitted observers can receive a summary |
| N9 | Ordinary share, optional replies and newly available reference data | Interested permitted recipients | Noninterrupting inbox or digest. No vote |
| N10 | Draft saves, unchanged moves, repeat receipts, cache rebuilds and routine delivery retries | History or diagnostic view | No participant interruption unless recovery is required |

Use a stable event identity for retry suppression and a separate grouping key for an evolving thread. Collapsing five replies into one notification is useful. Combining an objection and a later replacement into a single “Activity” item can hide the change in responsibility. When an old notice is delivered late, its link still resolves the old request and checks the current state. Suppress stale reminders before dispatch.

The sender's “sent” indication should derive from confirmed acceptance by the review authority. Distinguish queued, accepted by a channel, available to the recipient, opened and explicitly acknowledged. Report only stages supported by evidence. Failure of an optional channel should leave authoritative tasks in place. Avoid embedding sensitive values in a channel with a wider audience than the view itself.

## 12. What leaves the review and enters the shared universe

### 12.1 Issue the reviewed result

Prepare the precise XLSX and its accompanying note before asking for a binding judgment. The note can be an identified worksheet or a separately retained member of the same packet. The decision screen should identify both. Check all sheets, auxiliary traces, hidden content, references, metadata and attached material against what this audience may receive. A filtered primary sheet is insufficient. A requested subset with no authorized members must stop before entering an exporter whose empty selection means everything.

If the author changes the visible file to add an approval stamp, the bytes differ. Prefer a separate issue record identifying the reviewed file, scope and approval evidence. A display can show “Issued” around that unchanged file. The file's technical “sealed” status describes the frozen content. Calling that status “approved” before a decision would be false. An official composite with a cover or converted format requires a declared derivation policy or another review.

The issuing actor chooses the eligible packet and recipients. Stage and verify the components, record the ordered issue decision and retain a delivery intent for each destination. A technical send failure leaves the issue intact with delivery outstanding. Treat a matching pre-existing file as evidence of presence only. Proving who wrote it, whether the intended person could open it and whether the person agreed are three different questions.

### 12.2 Preserve a historical issue and a current recommendation

For each document and declared purpose, retain an explicit selection of the currently usable issue. A new review can be underway while the old issue remains usable. A withdrawal of the current issue should display a gap unless a competent actor explicitly selects a fallback under the applicable policy. Falling back to an older forecast by file date can reinstate a withdrawn assumption.

When a material error is found after circulation, record the issue, affected claims, reason, decision about continued use, recipients who may have received copies, actions taken and successor. Notify affected users permitted to receive the notice. Withdrawing availability cannot recall independent copies. A recipient who opens an older link must be able to discover the change in use status.

### 12.3 The common universe needs a forecast relation

The proposed hierarchy has two legitimate entry routes. A workbook can become confirmed forecast records through a parser and confirmation. A user can also contribute records directly. Either route can supply a typed numerical projection to the **same logical analytical universe** used by other components. Statistical originals and forecast working material stay in their own roots. The common database need not ingest the working directories.

| Code | Integration choice | Result on two scenarios and an actual | Decision |
|---|---|---|---|
| M1 | Label the forecast a reported observation, put reviewer and scenario in extra columns | Under a common economic key equal amounts can collapse. Different amounts can appear as conflicting reports | Reject. It changes the meaning of the inputs |
| M2 | Put role, document, issue and scenario into observation dimensions | Protects identity in the local test, yet an unqualified facts consumer still sees forecasts among facts | Useful counterexample. Inadequate default for general consumers |
| M3 | Distinct forecast relation in a common analytical service, with explicit comparison joins | Forecasts coexist by document, scenario and issue. Existing observation-only requests keep their meaning | Recommended target. Require typed selection and a controlled bridge |
| M4 | Federated read of a released forecast set and a pinned observation slice | Can compare a few values before a persistent projection exists. Availability depends on both sources | Useful first adapter when there is no durable combined query requirement |
| M5 | Separate complete statistical database per author | Isolates experimentation at the cost of duplicated observation history, reconciliation and inconsistent selection | Reserve for deliberately isolated analysis. It cannot provide one common answer by itself |

The physical forecast relation may share the analytical database if its authorization, retention and recovery can meet the scope. Otherwise expose a separately governed relation through the same query layer. The choice of physical store should never force consumers to opt out of forecasts to get ordinary facts. Make the ordinary facts route observation-only by construction.

### 12.4 The minimum cross-root contract

Publish from an explicit accepted selection. For the common consumption route, use an **issued**, authorized numerical subset by default. Allow an analysis team to examine submitted forecasts before issue only through a separately selected and labeled scope with its own recipients. Never send drafts to the default common relation. A released original-only document remains a valid issue even when it contributes no machine-readable values.

| Code | Group of fields | Purpose |
|---|---|---|
| UF1 | Origin authority, stable document, revision occurrence, set, issue, release purpose and contribution identity | Reconstruct the selection and distinguish identical editions sent for different purposes |
| UF2 | Statement kind, scenario ID and role, local definition, confirmed common measure and dimensions if available | Keep paths and authors separate. Never infer comparability from a shared title |
| UF3 | Target period and basis, horizon, unit, scale, decimal value or state, entered or calculated role | Preserve economic meaning and identify the effective forecast that was reviewed |
| UF4 | Forecast information cutoff, production and issue times, eligibility interval, supersession or withdrawal reference | Answer “What was usable then?” separately from “What is recommended now?” |
| UF5 | Contributed scope, expected population, component identities, mapping and calculation provenance, aggregate limitations | Detect a partial selection and explain a change without sending the entire workbook |
| UF6 | Permitted audience or policy reference, authorized packet reference, receipt and reconciliation state | Bound further use and trace an item to its permitted source without copying deliberations |

A useful uniqueness key is origin, document, issue, scenario, local measure and full dimensional and temporal key, including the applicable value role. Bind the issue to one exact revision and one projection specification per contribution. Store input and alternate values separately if explicitly needed. Never let them appear as duplicate effective forecasts. A changed mapping or a reclassification needs a distinct contribution identity with a declared relationship to the earlier one. A new mapping cannot change the approved packet in place.

An example of the minimum exchange is “Issue I2, document A, revision R2, set 2, two disclosed corporate closing levels for 2028, Base 115 and Alternative 120, trillion RUB.” A request for those two values can be complete even when the author's original contains twelve levels. It must not be presented as coverage of every path and year. The reader can trace the selection to I2 without receiving private messages, a copy of the workbook or a participant directory.

The minimum bridge is a manifest, verified records and a recipient-side receipt. The producer names the intended selection and type. The consumer verifies membership, permissions, definition and eligibility, stages the complete set and commits one selectable projection. Retrying the same contribution with the same body returns its prior receipt. A changed body under that identity is a conflict. An interrupted staging attempt remains unavailable to ordinary readers.

Do not assume a transaction spanning the review service and the analytical store. Record “issued, projection pending,” then confirm the contribution independently. If withdrawal is recorded before a delayed publication arrives, retain the withdrawal or a generation barrier at the receiver. A late older publication cannot reactivate it. If current eligibility is unknown, withhold a claim of current authority. Historical queries can disclose the last verified state qualified by time and permissions.

### 12.5 Facts are optional and have three uses

1. **Context beside the forecast.** Show a selected historical series, its source vintage and availability if permitted. Refreshing this panel changes context. Preserve any historical reference explicitly included in the decision packet.
2. **Adopted calculation input.** Freeze the operand, exact vintage, transformation, units and selection evidence. Period end, source publication, local receipt and eligibility under the forecast cutoff are separate facts. Recalculation with a correction makes a candidate revision. Replaying a prior decision opens its retained result.
3. **Subsequent evaluation.** Pair an issued forecast with a chosen outcome vintage using a confirmed economic crosswalk. State the error direction. With forecast minus actual, 115 against 116 gives −1 trillion RUB. Against corrected 114 the result is +1. The error changes sign while every approval remains intact.

If two author paths or successive outcomes are present, specify the scenario, issue, target period, perimeter, unit conversion and outcome selection before calculating an error. Joining only on label and year can multiply matches. Keep unmatched rows visible with a reason. Do not select an arbitrary first match or replace missing observations by zero.

A rounded display match is insufficient evidence of an unchanged input. Consider a historical level of 100 published in January and corrected to 120 in February. Growth of 10% gives 110 or 132. A forecast claiming January information should demonstrate which entry was available in January. This is a question about admissible information, independent of whether someone approved the explanation. The person reviewing the ordinary 117-to-115 example needs no historical database.

## 13. Where the behavior should run

### 13.1 Package and application boundaries

The given location is `stratbox/src/stratbox_forecast/`. A later source location is `stratbox-forecast/src/stratbox_forecast/`, with the same import. Keep review rules, typed requests, read models, comparison and the domain's persistence interfaces inside that independent package. Keep statistical integration behind optional adapters. One application composition point selects the available implementations. A change of installation layout must never change document IDs, issued material, recognition of receipts or assignment identity.

| Code | Owner | Responsibilities | Boundary test |
|---|---|---|---|
| PK1 | Forecast package | Documents, records, interpretation, discussion, task rights, route rules, effect classification and packet validation | Open a saved view and answer without statistical acquisition, GUI or platform startup |
| PK2 | Author workspace | Editable material, import preview, saved draft state, retained originals and local recovery | A private change does not replace a shared review |
| PK3 | Shared decision authority | Trusted actor binding, grants, ordered acceptance, durable records, delivery intents and current projections | Two clients agree on task ownership and recover one answer after loss of a reply |
| PK4 | Application clients | Compose, compare, respond, explain blocked actions and recover uncertain effects | Desktop and local clients show the same subject and outstanding positions |
| PK5 | Statistical adapters | Supply optional qualified observations and receive a separate analytical contribution | Remove the adapter. Review still works. Ordinary facts remain free of forecasts |
| PK6 | AppDock boundary | Application delivery, activation context and available workspace or runtime capabilities | An allowed application launch alone grants no review permission |

The examined public SDK imports the existing nested forecast workspace, the forecast code uses core definitions, and the core package search includes only the core name and its descendants. Adding a sibling directory alone cannot prove independent delivery. Plan a deliberate change in discovery, imports, dependencies and application binding. The collaboration contract should require neither a statistical workspace nor a particular presentation library simply to interpret a request.

For a managed launch, validate the actual handoff and installed dependency selection before exposing review actions. In a local application, obtain the same business capabilities from its composition point. Both may open an authorized request directly. If only a read capability exists, offer inspection. If the review authority is unavailable, show last confirmed state and hold binding actions. If the forecast package is absent, give the host a specific unavailable-feature result and let unrelated statistical work continue. These are target behaviors.

### 13.2 How much shared infrastructure is justified?

| Code | Alternative | What it can establish | Limit and appropriate use |
|---|---|---|---|
| HOST1 | Portable packet with a separate response | Inspect exactly what was sent, prepare a reply offline and submit it for reconciliation | A detached copy cannot establish current assignment or replacement. Good for advisory exchange and controlled import |
| HOST2 | Shared collection of immutable messages with one ordered accepting writer | A single decision history if all writers submit through the same checked owner and readers verify accepted results | Requires dependable ownership, handover, discovery and recovery. Direct edits around the owner break the guarantee |
| HOST3 | Small online service with an ordered store and durable receipt lookup | Fresh inbox, actor binding, independent tasks, conditional commit and prompt replacement status | Requires availability, monitoring, recovery and an accountable operator. Best default for binding multiuser review where available |
| HOST4 | Every participant copies and edits a personal database | Local history and independent drafts | No authoritative current grant, roster or order across copies. Unsuitable for binding exchange |

Start with one logical authority for each live review. A compact service is the simplest user experience when it can be operated. A supervised accepting writer can satisfy the same semantics in a constrained pilot if it demonstrably controls all decisions, handles restart and has a safe handover. A directory can transport immutable requests to it. Do not have independent clients open one shared live SQLite database on the assumption that local test behavior transfers to a network filesystem [S4].

These alternatives leave the package portable. The specific transport, full extraction proof, installation matrix and complete client delivery design remain open. The proposal assumes a shared decision owner can identify participants, conditionally serialize decisions and preserve accepted material. When a host cannot offer those capabilities, label the exchange an opinion or a pending response. Do not silently downgrade an approval request to an informal share.

### 13.3 A small application contract

Keep a few comprehensible actions. **Prepare review** returns the exact packet, excluded material, permitted recipients and outstanding checks. **Submit** accepts that prepared subject and expected predecessor. **Open request** returns the fixed presentation, history permitted to this viewer, next actor, current task, comparison coverage and allowable actions. **Respond** distinguishes message, opinion, proposal, resolution and decision. **Settle** retrieves the result of an earlier operation. **Issue** checks the mandate and commits an exact selection. **Read issue** returns the immutable record and current use status separately.

A reviewer should be able to follow a link, inspect changes, answer and leave. Requiring that person to configure a data root, select a calculation profile, import the author's database or open an editable workbook imposes work unrelated to the decision. For both application routes, the review surface must remain navigable without any of those steps.

## 14. What the experiments established

### 14.1 Method, controls and reproducibility

The local exercises used Linux, CPython 3.12.16, SQLite 3.55.0 and openpyxl 3.1.5. The public source anchors were Stratbox `49ad633e4d6589754503c33a704fe83c1c429632` and Stratbox Windows `4348d8f3e23bd2c2787feda81d4edade282a8b6a`. The application exercised the examined core via source imports. Its declared core pin was 26.1221.2053 while the examined core reported 26.1229.1437. This difference is material to any claim about installed behavior.

| Code | Local selection | Observed | What the check establishes |
|---|---|---|---|
| T1 | Forecast calendar, calculations, patch and revision tests, export | 8 passed | Local forecast operations including conditional changes, retained content and spreadsheet output |
| T2 | Universe integration and universe transition tests | 24 passed | Behavior of the existing economic integration and transition cases |
| T3 | Product publication ledger, notification actions, consumption, notification recovery review and product delivery | 99 passed | Adjacent conditional transitions, receipt resolution, delivery and recovery cases |
| T4 | Windows forecast workspace, AppDock entry and runtime contract tests | 11 passed | Application operations and consumer-side fixtures using the source path |

These are separate selections totaling **142 passed tests**. They exercise existing behaviors. The proposed collaboration rules have no such product test suite. For T1–T4 the selected test groups were `forecasting`, `test_universe`, `test_universe_transitions`, `test_publication_ledger`, `test_notification_actions`, `test_notification_consumption`, `test_recovery_notification_review`, `test_product_delivery`, `test_forecasting_workspace`, `test_appdock_entry` and `test_runtime_contracts`. Run the corresponding pytest selections in fresh temporary workspaces and keep the two source roots explicit for the cross-application exercise.

The remaining trials used generated workbooks, local stores and small isolated models. **Native** means an existing callable produced the result. **Prototype** means experimental logic supplied a missing capability. **Model** means the result follows from a deliberately restricted state space. No prototype was integrated into the product.

### 14.2 Separate originals, direct records and a live forecast workspace

**Fixture.** Use year-end stocks in trillion RUB. Generate a workbook with a cover and two scenario sheets, a merged heading over the year columns, labels and units at the left, year headers in row 4, and the two segments in rows 5 and 6. The source amounts are as follows.

| Code | Path and segment | 2027 | 2028 | 2029 |
|---|---|---:|---:|---:|
| FX1 | Central · Business loans | 105 | 117 | 130 |
| FX2 | Central · Households | 40 | 43 | 47 |
| FX3 | Other path · Business loans | 106 | 120 | 134 |
| FX4 | Other path · Households | 41 | 45 | 48 |

**Prototype input handling.** Retain each input under a different capture in a temporary forecast root using exclusive creation. Replace the editable source under the same filename. Reverse the scenario sheet order and both segment orders, arrange columns as 2028, 2029, 2027 and change only FX1 for 2028 to 115. Use confirmed sheet and row aliases and require the expected unit. Write CSV tables retaining source addresses. Reject repeated local keys before assignment. Compare an equivalent direct table with empty spreadsheet locators against the parsed one. The mapper handles this fixed layout and known aliases only.

**Native continuation.** Create the three-year lending example through the Windows application layer. Apply the twelve levels multiplied by 10¹² for the preset's RUB unit, and a rates paragraph, in one SDK patch. Seal the result. Apply the successor data and note, then a note-only edit, then restore the original inputs and note. Seal after each. Start a second document using a direct table with 109 in the corresponding base cell. No historical dataset, statistical root or persistent readable layer participated.

| Code | Intervention | Observed result |
|---|---|---|
| E1 | Replace the working file and independently read back the retained first capture | Its original digest and parsed records remained recoverable. The two captures differed |
| E2 | Compare by confirmed local key | Twelve matched, one level changed. Central D5 117 became C6 115. Other path D5 120 became C6 120 |
| E3 | Feed the same successor levels from direct records without source coordinates | The same ordered sequence of cell edits. Source evidence still differed |
| E4 | Use a deliberately incorrect tenfold interpretation of the first capture | The candidate returned 1,170. Reading the retained first set still returned 117. The trial kept the candidate separate |
| E5 | Compare effective SDK cells after changing 117 to 115 | Exactly three numeric differences, the level and the 2028 and 2029 growth rates in §7.2. No alternative amount changed |
| E6 | Change only “Rates stay high” to “Rates stay high until June” | A distinct content identifier with equal evaluated cells |
| E7 | Restore the first content in draft 4 | The original identifier and stored draft number 1 returned. Three distinct sealed contents remained for A |
| E8 | Submit the other author's direct table | Its separate document retained 109 under the same local indicator and period |
| E9 | Synchronize two application clients on draft 4, one changing the paragraph and one editing the alternative | One save, one `forecast.version_conflict`, draft 5. Even disjoint edits require reconciliation under this local contract |

E4 demonstrates the benefit of retaining accepted records. It makes no claim that the existing application would automatically detect a changed parser. E9 used two threads and a barrier in one process. Its result qualifies the draft condition, independently of any shared task design.

### 14.3 Proposal, presentation and recipient controls

**Effective annual value.** In another full lending fixture set base December 2028 to 117 as well as annual 117, with the corresponding closing-quarter rule. Select derived authority for the annual balance. Preview and apply a single annual manual replacement to 115. The preview was applicable. The entered amount became 115, the calculated annual amount remained 117, a discrepancy was visible and sealing was allowed. A new seal resulted. The reopened XLSX main table showed 117 and the trace carried 115 as the alternate. This native counterexample is why “Patch applied” cannot close Pat's question.

**Presentation identity.** Render the first sealed content from §14.2 using the Cartesian product of note included or omitted, base only or alternative only or all, and zero or two decimals. Reopen each workbook and inspect the revision field and all sheets.

| Code | Test | Native observation | Consequence |
|---|---|---|---|
| E10 | Compare the twelve outputs | Twelve distinct byte identities with one revision identifier in the basis | A decision identifying only the seal leaves the representation uncertain |
| E11 | Count rows referring to the alternative in the checks sheet for base-only exports | 17 rows in each of the four outputs | Filtering the main table is insufficient to restrict the packet |
| E12 | Intersect a requested base-only set with an alternative-only grant in a synthetic caller, then pass the empty tuple as the scenario option | Eight primary data rows covering both paths, byte-identical to default export. Explicit base-only gave four | Distinguish explicitly granted whole, enumerated subset and empty or denied before calling export |
| E13 | Render two note-only variants with note output disabled | Forecast, calculation trace and checks matched. Only draft and revision differed in the basis. Neither copy contained the note | An unchanged visible table cannot establish approval of an unseen explanation |

E12 tested option semantics through an intentionally faulty caller. No deployed access controller was involved. The right first product response is to require a complete, explicitly authorized packet and refuse a silent reduction of its scope. A later excerpt feature needs tests of every output member and the recipient's ability to reconstruct excluded data.

**Local assignments and activation.** Load two active assignments into two independent snapshots. Complete the first in one and save, then complete the second in the stale copy and save. Reopening moved from completed/active to active/completed. Replacing the disposable list with malformed JSON produced an empty list. This deterministic interleaving tested a history cache in one process.

A separate structural check accepted the desktop connector declaration. An activation sample accepted by the desktop adapter produced three errors under the examined producer schema. Two synthetic schema-valid contexts, one with workspace data available and one disabled, failed the strict consumer decoder. These checks isolate a handoff mismatch. They do not prove the outcome of an actual installed launch. Require an actual producer-to-consumer test before claiming the managed review route works.

### 14.4 A transactional prototype for the disputed handoff

The first model tests the receipt and issue rules with an intentionally permissive vote gate. The stricter combined action is tested in §14.8. Use a fresh local SQLite file. Give each operation a new connection and enter a write transaction with `BEGIN IMMEDIATE`. Represent the request by ID, revision, view, fixed required roster and state. Key tasks by request and position, with a holder, grant number, purpose and return recipient. Key final responses by request and position, receipts by actor and client operation ID, events by increasing sequence and pending notices by event. Retain the exact command body beside its receipt. Give blockers a request, thread, resolver, source request, expected evidence and state.

For each reply first compare any prior receipt body. Otherwise check the holder, grant, revision, presentation, advisory or decision purpose and empty position. For a retired round record a historical response. For a live one record the answer in its own role. Insert event, notice and receipt alongside the answer. For the limited issue test require the live state, nonempty intact roster, one positive decision per required position and no unresolved blocker. The prototype uses synthetic identity strings and fixed view references. It does not implement full authentication, all stages of §9.3 or real delivery.

| Code | Operation and negative control | Observed prototype result |
|---|---|---|
| E14 | Open Q1 for R1/P1. Append Pat's question at D5 117 and the author's reply. Retire Q1 and create Q2 for C6 115 with a link to the unresolved thread | The successor query could display the original question, reply, old amount, new amount and subsequent historical answer |
| E15 | Submit the Q1 approval after replacement. Terminate its process immediately after commit and repeat with the original operation ID | One Q1 affirmative answer marked late. Retry recovered event 3. Q1 was inactive and Q2 was waiting |
| E16 | Change the answer under that ID, then retry with a fresh ID for the occupied position | Changed command rejected. Fresh ID found the position already filled |
| E17 | Try the wrong reviewer, stale assignment number and wrong presentation on Q2, then the wrong resolver and old evidence on its question | No qualifying response or clearance from any of the five attempts |
| E18 | Confirm with the designated resolver and current evidence, then reopen. Kill a process after inserting Q2's answer, event, receipt and notice but before commit | Only the earlier answer and receipt plus the first three events and notices survived. Q2 was still waiting |
| E19 | Release eight processes at a barrier with the identical Q2 approval command | One insertion and seven matching receipt replays, all pointing to event 4 |
| E20 | Try issue with the reopened question, then mark the answer ready and have the resolver confirm again | The open question prevented issue. After confirmation, only Q2 was issued |
| E21 | On a separate Q3 with two required reviewers, let one commission a consultation. Try to vote using the advisory task, then answer the consultation twice | The vote was refused. One advisory response returned to its requester at event 5. Both required decisions were still due |
| E22 | Submit one approval and one objection to Q3 from two synchronized processes | Both answers persisted. Issue was blocked |
| E23 | Start Q4 on the identical R3/P3, remove a required task and test a separate empty roster | Q4 began waiting with zero inherited answers. The missing task and empty roster each failed the completeness test |
| E24 | Read through a fresh isolated interpreter using only SQLite in read-only mode | The original store counted five responses, five receipts, seven events, seven pending notice rows and one issue. The independent reader checked all five answer classifications, including the late vote and advice, and the sole issued request |

The table uses the participant names from §1 for the corresponding synthetic roles. The first prototype exercised the decision part of the delayed answer separately from confirmation. The experiment deliberately separated **vote completeness** from **issue eligibility**. In E19 it allowed recording the affirmative answer during an open blocker and held issue. The recommended approval interface is stricter for a holder's own unresolved blockers. Section 14.8 tests the combined action in isolation. Both paths still require a test in the actual product. The model's notice table contained pending work only. Its counts provide no delivery guarantee.

**Anchor controls.** In a separate string experiment search for “rates fall” alone, then require the preceding “Base” label and the following “in June.” The four cases were a unique paragraph, a different scenario repeating the phrase, two identical base passages and a rewrite. Bare matches numbered 1, 2, 2 and 0. Context gave 1, 1, 2 and 0. The repeated identical case must remain ambiguous. A separate eight-combination projection check showed the old quote, answer and value only when the old view, current view and same-discussion relationship were all permitted. It tested a Boolean display rule with fixed values, leaving real access enforcement open.

### 14.5 Exhaustive comparison of small review policies

Use two distinct required positions A and B. Each independently returns approve, object or return. Include an exact replay **a** of A, a positive consultation **C**, a replacement **S** and one attempted issue **I** of the original request. Enumerate permutations of A, a, B, C, S, I with A preceding a. This gives 360 orders. Multiply by nine decision pairs to obtain **3,240 traces per replacement type**. Repeat for a changed amount, a changed note with identical amounts, and withdrawal followed by a fresh request on exactly the same revision. Hold all unrelated gates true.

The independent expected answer follows directly from order. Both required outcomes must be approve and both first arrivals must precede I, which must precede S. This allows **42 traces per type**, or 126 of 9,720. A second implementation processed events incrementally with a live round, distinct required positions and recorded replies. The following table counts false authorizations relative to this particular mandate. The alternatives intentionally relax one or more safeguards.

| Code | Rule used at I | Changed amount | Note only | Same revision requested again |
|---|---|---:|---:|---:|
| M01 | Active round and both distinct required approvals, deduplicated | 0 | 0 | 0 |
| M02 | Any positive required response while live | 366 | 366 | 366 |
| M03 | Most recent distinct required response positive while live | 282 | 282 | 282 |
| M04 | Count replay as another positive, still veto on an observed negative and require live round | 36 | 36 | 36 |
| M05 | Count positive advice as another approval with the same veto and live checks | 72 | 72 | 72 |
| M06 | Two recorded required approvals including late ones, check numerical equality only | 0 | 108 | 108 |
| M07 | Two recorded required approvals including late ones, check revision identity only | 0 | 0 | 108 |
| M08 | Two recorded required approvals including late ones, omit freshness entirely | 108 | 108 | 108 |

No model in this table missed an eligible issue under these inputs. M01 matched the independent expectation throughout. In each group 1,080 traces put S between A and its replay. The recorded result at A matters even when the caller tries again after replacement.

**Two short witnesses.** In the order A, a, I, B, C, S a repeated yes can reach a count of two before B acts. In A, B, S, I, a, C with both affirmative and identical content reused at S, an exact revision check still permits an invalid issue of the original request. These examples explain why both position and round identity matter. The counts measure logical exposure within a deliberately enumerated model. They are neither observed user behavior nor estimates of failure probability.

### 14.6 A returning delegate and an old action

Begin after granting B the position formerly held by A. Enumerate the order of revocation R, A's delayed original action, its exact retry a and B's decision, with A before a. This leaves 12 orders. R restores A only while the position is unfilled. The expected decision is B when B precedes R and none otherwise, since A's only action used the old grant. Both policies accepted the six legitimate B decisions. Checking just the actor incorrectly accepted A in three orders. Checking the assignment generation produced zero such errors.

For example, transfer, revoke, delayed A, replay and B leaves A as today's holder at the moment the old action arrives. The current name fits. The mandate that produced the action has already ended. This model covers one position, one transfer and one possible restoration. Multiple delegations and eligibility changes require separate tests.

### 14.7 What happens in the actual economic universe

**Native experiment.** Publish temporary CSV record members through the existing space store and call `Universe.integrate` with a common mapped subject, closing stock, metric, perimeter, date 31 December 2028, RUB and scale 10¹². Register measure mappings for two synthetic source targets. Keep the economic key identical unless the test varies dimensions. Inspect facts, observation restrictions and conflicts. Repeat in reversed input order. The mislabelled rows below are deliberate negative controls.

| Code | Input | Observed integration result |
|---|---|---|
| E25 | A 115 row with `value_status=forecast` | One row, zero facts, one unmapped observation with `value_not_reported` |
| E26 | Mislabel that forecast as `reported` with author, scenario and review in ordinary extra columns | One fact with value 115 and empty dimensions |
| E27 | Add an observed 115 at the same coordinate | Two rows became one fact |
| E28 | Add an alternative 120 and another author's 109 with ordinary extra columns | Four rows, zero facts and one conflict group |
| E29 | Give the three wrongly reported forecast rows explicit role, document, issue and scenario dimensions | Four separate facts including the actual. Forecasts still appeared in the facts result |
| E30 | Present a retained record reference from the first temporary space to another newly created space | Integration refused the unconfirmed reference |

Reversed input order reproduced each tested snapshot identity. The experiment used the normal mapping behavior for a particular registered model and synthetic CSV inputs. It does not imply that every extra column is always discarded from retained evidence. It shows which distinctions affected this fact key and why a consumer of facts would need protection. In particular E30 rules out a casual handoff by passing the author's local reference alone.

**Separate prototype.** In an isolated analytical database use a contribution table, a forecast table keyed by issue, scenario, measure, period and unit, and an observation table keyed by vintage and compatible economic fields. Require exactly the two expected scenario roles for the example and use a uniqueness constraint on the forecast keys. Reject a one-role packet. Inject an error after the first row and confirm that both the contribution and row rolled back. Deliver the complete issue containing 115 and 120, then retry it, then substitute 117 under the same identity. Results were stored, replayed and conflict respectively. A reopened reader found two forecast rows. An explicit base-case join against 116 and 114 reproduced −1 and +1.

The numerical projection test used a manually supplied issue identity. It was independent of the review prototype and did not add a forecast relation to the existing universe. Testing a real cross-root bridge, protected issue lookup, withdrawal propagation and stale contribution ordering remains necessary.

### 14.8 Stronger confirmation and out-of-order withdrawal

**Prototype extension.** A separate run tightened the controlled approval action. Require the exact live Q2/R2/P2, the named holder and grant, one answered blocker and its expected evidence at C6. Record the confirmation and the approval as separate events in one transaction. Refuse an incorrect actor and the stale D5 evidence. Raise an exception immediately after writing the confirmation. The blocker returned to answered, and the event, notice, response and receipt tables were empty. A clean retry produced both events and allowed issue. Repeating the combined action after issue returned the prior receipt. Changing the evidence to 116 under the same operation ID produced a conflict.

**Out-of-order handoff.** Send the resulting synthetic issue proof at generation 1 and a withdrawal at generation 2 to a second SQLite database. Deliver two copies of each. Enumerate the six distinct orderings of P, P, W, W. For each origin, retain the first body seen at each generation, compare exact repeats and change the visible selection only for a strictly newer generation.

Across all 24 delivery steps the receiver matched the expected current state. Every ordering ended withdrawn, including withdrawal first. The six cases retained twelve distinct origin-generation records in total. Substituting a changed body under generation 1 was refused in each case. This experiment used full-state messages for **one selection** and an authoritative ordering supplied by the fixture. Numeric projection, real credentials, competing issuers, missing generations in an incremental stream and distributed recovery were outside this extension. A receiver of incremental events would also need gap detection and recovery before claiming completeness.

## 15. First implementation and acceptance

### 15.1 The shortest useful release

The first target is a pair of people who can send, question, revise, decide and reopen a real forecast. Implement the whole short route before exposing multiple routing templates. A purely local demonstration can validate authoring and presentation. Calling it shared approval requires a qualified shared authority and a second independent participant.

| Order | Product increment | Minimum behavior to demonstrate before relying on it |
|---|---|---|
| 1 | Freeze the subject | Separate forecast root. Open an ordinary workbook, accept direct records or retain a visual fragment. Keep a note, exact view and retrievable packet. No mandatory actuals or manual transcription |
| 2 | Send to one person | One composer with three purposes, current access checks, sent list, recipient inbox, durable task and receipt. Confirm the recipient opens exactly the intended material |
| 3 | Resolve a concrete question | Select a mapped cell, original fragment or paragraph, reply, offer a change, accept or decline and verify the effective outcome. Preserve the thread across replacement |
| 4 | Make one accountable decision | Assign one independent approver. Return advice to its requester. Support approval, objection, return, withdrawal and replacement. Settle uncertain responses and block an incomplete route |
| 5 | Issue and reopen | One explicit issue action for the reviewed XLSX and note, controlled retrieval, recorded delivery status, replacement and withdrawal. A second session can reconstruct the decision |
| 6 | Connect one usable numerical subset | Export an authorized contribution and verify a typed forecast-only read and one explicit comparison. Hold back the integration if the ordinary facts route could include forecasts |

The first five increments form one workflow. Define the contribution boundary during the first increment so that records will be usable later. The sixth can follow independently. A pilot can use controlled in-application retrieval before adding unattended email, subscriptions, rich delivery templates or background processing.

The first default sends one complete disclosed view to one independent decision maker. A person asked for advice may respond without editing. Any content or explanation replacement starts a fresh request. Explicitly suppress the old task. The author can answer and propose a resolution. The named reviewer confirms it. The issuer validates and releases exactly the reviewed packet. This route does not require simultaneous spreadsheet coauthoring, automatic forecast generation, mandatory definitions for every original cell, a full statistical database or a general process engine.

### 15.2 Negative tests that should stop expansion

| Code | Exercise with two independent clients | Required observable outcome |
|---|---|---|
| AT1 | Remove access to all statistical facilities and the author's personal workspace | Recipient can inspect the authorized table and note and answer. A missing required review authority prevents confirmed approval |
| AT2 | Replace an original under the same filename, move both axes, and introduce another author's 109 | Q1 still opens 117, Q2 shows the correct 115, the alternative remains 120 and 109 has its own lineage |
| AT3 | Reparse the same bytes differently, or update an accepted table under a stale draft | Preview exposes the candidate and changed basis. No submitted view or decision moves |
| AT4 | Review an unmapped workbook with two similar fragments and a repeated paragraph | Original selection remains inspectable. No automatic transfer to a disputed counterpart |
| AT5 | Accept a change to an alternate input while the effective result remains 117 | Show both numbers, retain the discrepancy and withhold automatic resolution |
| AT6 | Change only the note, reuse an earlier seal after undo, then reissue the same request material | Each replacement receives its own obligations. The comparative screen states exactly which content changed |
| AT7 | Ask for advice, prepare a conclusion, try to vote from a child task, then reassign a position twice | Advice goes to its initiator. Invalid decisions are refused. Only the current mandate can fill the position |
| AT8 | Race two distinct reviewers, one approving and one objecting. Repeat in reverse order | Both outcomes survive and block issue in either order. The sender sees why |
| AT9 | Lose a response before commit and after commit, repeat with the same and changed body and a fresh operation ID | Exactly one effective decision per position and an unambiguous receipt, or an explicit unresolved state pending recovery |
| AT10 | Revoke access to the prior view, request an empty permitted subset and inspect all members of a restricted export | No unauthorized former value, quote, indication in a detail sheet or silent fallback to all scenarios |
| AT11 | Remove a roster member, corrupt the local cache or delay a notification indefinitely | Incomplete authoritative roster blocks issue. A cache or delivery failure cannot erase an accepted decision |
| AT12 | Race issue with replacement, withdrawal, retraction and a new blocker | Exactly one admissible order. Earlier issuance, if it occurred, remains visible with subsequent use restrictions |
| AT13 | Reopen with the original author absent and a changed evaluator available | Historical packet and decisions remain recoverable. A new computation is labeled as a new comparison |
| AT14 | Interrupt numerical contribution, replay it, then deliver publication after withdrawal | No partial active set, duplicate effective contribution, restored withdrawn selection or forecast in an observation-only result |
| AT15 | Launch via each client with actual supported packages, then remove the optional fact capability | Both open the same review and agree on the next actor. Optional context degrades independently |

These are proposed end-to-end gates. Passing the bounded controls in §14 does not turn them into completed product tests. In particular the real recipient must use a distinct identity and a clean environment. A second window sharing the author's permissions cannot establish a separation of duties.

### 15.3 What to measure with real users

Give a reviewer an old link, a current request and a similar submission from another author. Before any click on Approve, ask which number they are judging, which note goes with it, what changed, who can still block release and which file they would use next month. Observe whether they can answer without help. Repeat with a note-only revision, an unrecognized workbook and a deliberately ambiguous row.

Measure wrong-target attempts, silent substitutions, false confirmations of a changed result, omitted mandatory reviewers, duplicate effective answers, unrequested disclosures and mistaken current issues. Each is a reason to stop the affected route and investigate. Separately measure time to find the required action, time to identify the changed assumption, re-entry effort after a conflict, unnecessary notifications and cases requiring assistance. Collect baseline observations before setting time targets.

A pilot should compare direct packet review with the team's existing manual process on the same fixtures, alternating order across participants. Record whether the improved evidence costs too much preparation. If the burdensome step is mapping a workbook, simplify the original-only route. If reviewers repeatedly need peers, prioritize return-to-requester consultation. If independent contributors outnumber revisions of one shared forecast, prioritize collections before a complex hierarchy of approvals.

### 15.4 Decisions to keep open

The concrete defaults above permit a first implementation. Several policies require explicit selection before a broader deployment.

- **Independence and absence.** Which roles may issue their own authored material after independent approval, appoint substitutes or authorize a different escalation route?
- **Scope.** Which decisions may cover only an excerpt, which require a full return, and can a verified equivalent rendition ever be issued without another decision?
- **Time and retention.** Which deadlines are binding, how long must the original, disclosed view, messages and receipts remain retrievable, and what history remains available after membership changes?
- **Correction.** When must recipients acknowledge a withdrawal, who determines the effect on dependent summaries and which previous issue, if any, may be reinstated?
- **Integration.** Which numerical selections justify a persistent analytical relation, and which can remain side-by-side reads? Which definitions permit comparison across authors?
- **Operations.** Which host can establish identity, ordering, recovery and independent retrieval for the expected audience? What happens when that host is temporarily absent?

The study did not run a Windows GUI, a packaged AppDock launch, production messaging, an authenticated multiuser service, a real shared filesystem, a month-long retention exercise or an independent user study. It did not migrate the package or implement deployment. Process termination and a fresh interpreter demonstrated bounded local recovery. Actual authority, long-term retrieval, end-to-end disclosure control and operational suitability require direct qualification.

Can two people independently recover what they were asked to decide, what changed, what each person did and which forecast was ultimately issued? If that answer survives an edited workbook, a changed explanation, a lost reply and a later factual correction, the first route has earned the right to grow.

## 16. External evidence

| Code | Specific claim supported | Technical reference and limit |
|---|---|---|
| S1 | An exact quote can include preceding and following text to help distinguish repeated occurrences. Position-only selectors are fragile under edits | [Web Annotation Data Model, sections 4.2.4–4.2.5](https://www.w3.org/TR/annotation-model/#text-quote-selector). The model leaves business equivalence and confirmation to the application |
| S2 | A state-changing HTTP request can use a strong representation precondition to avoid a lost update | [RFC 9110, section 13.1.1, If-Match](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1). This supplies neither a receipt ledger nor a rule for human approval |
| S3 | Status changes in markup can be exposed programmatically for assistive presentation without moving focus | [Web Content Accessibility Guidelines 2.2, criterion 4.1.3](https://www.w3.org/TR/WCAG22/#status-messages). The desktop interaction in §11 is an analogous design recommendation |
| S4 | SQLite relies on file locking and synchronization whose behavior varies across network filesystem implementations | [SQLite over a network, caveats and considerations](https://www.sqlite.org/useovernet.html). Local transactions in §14 do not qualify a remote filesystem |
