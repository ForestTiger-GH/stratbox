# New chats and analytical work in Strategy Box

**RESE-028 · 1 January 2027 · Strategy Box**

Analytical interaction, background processes, shared work, execution, evidence and recovery

**Product direction.** Every piece of work in Strategy Box needs a chat from the start. The user creates a **New chat** for a subject and can run multiple operations, scenarios and background processes there. A chat devoted to monitoring and a chat mixing monitoring with analysis are equally valid. The preferred additional cue for a running background process is a **lit icon**. The design below keeps the chat useful with the assistant switched off, the window closed on a hosted task, or several calculations in flight.

**Research result.** A chat gives the analyst a place to start and return. Each accepted request also needs an identity that survives navigation. In a bounded experiment with two chats, assigning each completion to the latest active card in the correct chat misplaced a result in 4,320 of 8,400 event orders. Windows already offers a scenario feed and some recovery. It also distinguishes enabled processes from running ones in its data. The proposed chat lifecycle, activity display, shared execution and decision rules go beyond that evidence. The experiments cover selected methods and analytical models. There was no live deployment or study of user preferences.

## Contents

1. **The first minute** — start a calculation, keep watching a release and use the same chat tomorrow.
2. **What a chat owns** — resolve which activities need a chat, when it must exist and what persists independently.
3. **What Windows and the library can establish** — follow an actual launch and locate the limits of the current feed.
4. **Choosing the main workspace** — compare conversations with a catalogue, a project page and a task list.
5. **Working in several chats** — design navigation, draft isolation, search, branching and lifecycle controls.
6. **From a selection to an accepted request** — connect forms, messages, external callers and the four levels of analytical action.
7. **Keeping an economic answer interpretable** — follow a revision that turns growth into decline and a workbook that outlives its card.
8. **Working in the background** — place manual runs, recurring rules and long-lived services in ordinary chats.
9. **When the icon lights up** — define its evidence, behaviour with several jobs and accessible alternatives.
10. **Concurrent work and late results** — test how activity, attribution and retry survive interleaving.
11. **Returning after interruption** — distinguish client recovery, process survival, uncertain effects and historical records.
12. **A team working in one place** — preserve visibility, reading position, responsibility and forecast decisions.
13. **Optional assistance and connected clients** — bound memory, delegation, machine entry and cross-device continuation.
14. **Scale and ownership** — place decisions in the right component and measure the cost of a long history.
15. **How to judge the design** — compare complete user journeys and identify decisions that still need evidence.
16. **External evidence** — locate the narrow findings and interface precedents used in the analysis.

## 1. The first minute

### 1.1. An analyst starts with a question

At 08:55 an analyst opens Strategy Box, presses **+ New chat** and renames the new row **Quarterly lending** through **⋯ → Rename**. The empty centre offers **Choose an operation**, **Run a scenario**, **Set up background work** and **Add data**. The analyst can leave the default title in place. There is no need to write a greeting, select a model, create a project or save a file.

The analyst chooses a lending series, selects the second quarter and asks for a comparison with the same quarter a year earlier. The form names the measure, population, dates, source edition and intended output. **Run** posts the request and opens its card in this chat. The analyst can immediately edit another draft. A calculation can require a queue even though the next draft is ready.

| Step | What the analyst does | What remains in Quarterly lending |
| --- | --- | --- |
| 01 | Run a quarterly comparison | A request with its exact selection, progress, answer and qualifications |
| 02 | Choose **Chart** on the answer | A chart tied to that answer, with the original values still available |
| 03 | Choose **Watch for revisions** and confirm the rule | One standing instruction, its next check and a control for future checks |
| 04 | Start a four-workbook scenario group while a check runs | Two independently expandable activities. The background icon stays lit during the check. |
| 05 | Switch to a forecast chat | The lending row continues to show activity. The forecast draft uses its own inputs. |
| 06 | Return after a correction | A short account of what changed, the earlier figure and the decision still needed |

The next morning the analyst can ask *Why did the sign change?* by selecting the comparison and opening **Explain change**. A deterministic comparison of the two editions can answer this question. If a conversation with an assistant is available, the same selection supplies its subject.

### 1.2. Two equally ordinary ways to organize the day

**A dedicated chat.** Create **Release watch**, add a publication monitor, an acquisition rule and a weekly refresh. The reader sees the three controls, recent meaningful changes and an expandable history for each. The same chat can later hold an investigation into a missed release. Its name confers no special behaviour.

**A mixed chat.** In **Quarterly lending**, keep the watch beside the series, the chart and the review conversation. A manual export can finish while the watch is still running. Once the watch is idle, its clock remains. A failed export keeps a separate warning. The reader can stop the watch without cancelling the export.

This is a choice about where work belongs. A dedicated background section can help an operator find all watches, including the ones in mixed chats. Opening an item there leads to the same process in the same chat.

### 1.3. The smallest useful return view

An analyst who returns after lunch should be able to answer four questions without reconstructing the day from messages.

| Cue | Example of what the reader sees | Action |
| --- | --- | --- |
| Subject | Corporate loan issuance, Q2, national, billion units | Inspect selection |
| Change | Revised from 120 to 110. Both cumulative inputs changed. | Compare editions |
| Outstanding work | Four books built on the earlier edition. No replacement issued. | Inspect or rebuild |
| Activity | One background check running. One review awaiting you. | Open either item directly |

These cues are derived from recorded evidence and filtered for the reader. A short chronological account and a summary are both worth testing. A controlled study of interrupted programming tasks found benefits from both kinds of cue [E1]. Transferring that result to economists remains an empirical question.

## 2. What a chat owns

### 2.1. The rule that settles the background case

**A chat must exist before Strategy Box accepts any work.** This includes the first manual operation, every scheduled occurrence, a continuing watcher, a delegated assignment and a request arriving through a connected program. A new subject starts with **New chat**. Continuing a subject reuses its chat. Requiring a fresh empty chat for every operation would make both the mixed example and the multi-process example impossible.

A useful implementation test is to remove every chat from a fresh workspace. An analyst can sign in, see the catalogue and create a chat. No route can start a calculation, register a running service or arm a rule against that empty set. When a client offers **New chat and run**, it must establish the new context before accepting the work. The user knows which chat was created, including after a lost response.

| Rule | Standing | Consequence |
| --- | --- | --- |
| C1 | Required | Every admitted item of application work has an identifiable chat from admission through its history. |
| C2 | Required | The user can put background processes in their own chat or combine them freely with other work. |
| C3 | Preferred | A lit icon gives a second, easily scanned indication of actual background execution. |
| C4 | Proposed | Record exactly one originating chat per accepted request. Explicit references may lead to it from other chats. |
| C5 | Proposed | Keep one ordinary kind of chat. Let personal organization, shared access and process policy vary independently. |
| C6 | Proposed | Reuse an existing context until the user asks for a new subject, chooses an explicit branch or selects another chat. |

Consider a service that polls for a release at 09:00 and creates a chat only if something changes. At 09:05 the publisher has not replied. Where can the analyst find the attempt, change the rule, see who is responsible or stop the running request? If the service fails before its first notice, the user might never see a conversation. Binding the rule to a chat when it is armed solves both cases. The chart, notification or first visible message may come much later. A shared inbox can still help readers find these events.

One originating chat is a design choice. It gives a definite answer to *where will this come back?* A request that matters in three discussions can be linked in all three. If three recipients each need separate deliveries, those are separate obligations even when the file is identical.

### 2.2. Which boundary applies to a library call?

The rule governs the **Strategy Box application** across all its entry points. Even a quick calculation that returns an in-memory number belongs to a chat. A toolbar command, file action, notebook integration, plugin or machine request cannot evade the rule by omitting the visible conversation. A quick action can use the current chat in one gesture. With no destination, the application asks the user to create or choose one. An unattended caller with no valid binding is refused before execution.

Reading saved evidence, scrolling, filtering a list and composing a draft do not themselves create new analytical work. **Refresh this source**, **Calculate**, **Send** and **Start monitoring** do. If a control labelled **Preview** would fetch data, compute a new analytical answer or change shared state, expose that cost and apply the work rule. A running task's internal decoding steps inherit the accepted context through their parent. They do not create conversations of their own.

The reusable Stratbox library also has independent callers. A Python function operating on supplied numbers can remain usable without a chat service. A program that offers that function as Strategy Box work has to establish the chat at its application boundary. This preserves independent scientific use while closing the apparent exception for headless work. A result produced elsewhere can enter a chat through an explicit import with its outside origin intact.

### 2.3. A useful distinction between the conversation and the work

| Term | Identifies | What can vary independently |
| --- | --- | --- |
| Workspace | A scope for participants, data, allowed actions and services | Many chats and clients |
| Chat or thread | A user-created subject with a stable identity, audience and ordered entries | Title, pin, reading position and current view |
| Entry | A message, a request, a decision reference or a significant notice | Display, permissible edits and links |
| Draft | The intended next action and its provisional arguments | Focus, inspected card and validation |
| Work | A goal, scope, responsible party, expected result and remaining obligations | Number of runs, discussions and reviews |
| Request | One specific instruction presented for acceptance | Repeated transmissions and responses |
| Run | One admitted execution with its own progress and outcome | Scheduling, attempts and completion order |
| Attempt | One physical try at an identified step or action | Worker, timing and outcome of each effect |
| Rule | A continuing instruction governing future occurrences | Enabled state, next due time and past occurrences |
| Result | A value, table, comparison or interpretation with a basis and limits | Presentation, acceptance for a use and retention |
| Artifact | A specific output representation such as a workbook or chart | Storage, current availability, copies and permissions |
| Decision | An authorized answer about an exact subject, scope and occasion | Whether someone saw the message, replied or completed delivery |

For one small request a single card and one stored record can carry several of these facts. Separate them where the facts can change independently. A conversation may have no entries yet. Each accepted goal has a chat and may wait for input before any run exists. A calculation can serve two goals. A review in another chat can cite the same answer. A chat can outlive every temporary file it once displayed.

### 2.4. One place of origin and several ways to find it

```mermaid
flowchart TD
    A["Create or choose a chat"] --> B["Prepare an action"]
    B --> C{"Valid chat and permitted request?"}
    C -->|No| D["Keep draft and explain"]
    C -->|Yes| E["Record origin and acceptance"]
    E --> F["Run now or queue"]
    E --> G["Register a rule in this chat"]
    G --> H["Check each occurrence and its chat"]
    H -->|Eligible| F
    H -->|Blocked| I["Record the reason on the rule"]
    F --> J["Update the original card"]
    J --> K["Inspect result or unresolved effect"]
    K --> L["Continue or link to a new chat"]
```

The diagram follows application work. The execution service can finish while the originating chat is closed on every device. Its next update still belongs to that chat. A pending action that cannot establish an origin remains a draft or an explicit refusal.

## 3. What Windows and the library can establish

### 3.1. From the bottom card to a recoverable execution

The following observations apply to the Windows desktop and public Python interfaces inspected on 1 January 2027. They describe the ordinary scenario route. No installed pairing, remote host or live user session was tested.

| Point | Observed behaviour | Consequence for a new chat |
| --- | --- | --- |
| W1 · Entry | The centre displays scenario history. The left selector can independently show files, atomic scenarios, scenario groups, background processes, participants or assignments. | Opening on files and showing a conversation can coexist. A selectable history of distinct chats still needs its own identity. |
| W2 · Catalogue | The Windows scenario builder wraps each enabled operation as a one-step atomic scenario. The inspected registry has diagnostics and, when analytical entries are included, source collection, escrow history and a regional workbook task. | A navigation item for cascades alone says little about which composite tasks can actually run. |
| W3 · Selection | Selecting a scenario prepares its form. Selecting an earlier case sets the case, log and artifact views. The Run control collects the selected scenario's form. | A reader can inspect one task while about to submit another. |
| W4 · Admission | The ordinary coordinator refuses a second submission while it owns a worker thread or an active case. It creates a queued case before the analytical step checks and submits its request. | A visible queued case can precede analytical refusal. Adding a chat list alone cannot make concurrent submissions possible. |
| W5 · Projection | The centre builds a card for every visible case, then selects certain notices from the last 100 events. The view key combines filter and author. | Two chats with the same author and filter would need an additional discriminator. |
| W6 · Execution | For an analytical step the adapter records workspace, run kind, action, run and output scope. Progress and the final result refer to that execution. | Preserve this reference alongside the accepted chat request. The slot on a case is insufficient as a complete history of several executions. |
| W7 · Files | A card passes a path. The file store resolves the first matching record. For an analytical delivery the client checks membership, location, length and digest before handing off the path. | Resolve the intended delivery by identity first. Even a valid file at the chosen path can belong to another request. |
| W8 · Restart | Local history saves five collections separately. Reconciliation can recover a matching finished analytical execution. Otherwise the reader can get a warning about interrupted observation. | A history reload can be incomplete. The adapter has no equivalent general reopen path for a direct action. |
| W9 · Exit | Closing the main window stops admissions, requests cancellation and defers closure while busy. | Do not offer survival of local work after exit on this evidence. |
| W10 · Collaboration | Creation of an authored case can produce a local review assignment for the same author. A bounded export omits event bodies and uses the caller's supplied case selection. | Neither an incoming notice nor a local review proves that another person acted. |

The distinction between two kinds of progress matters. A local case can exist before a worker has an execution reference. An admitted analytical run can also exist before the desktop saves that reference. A future chat should explain each interval. Repeating the operation in the second interval can cause duplicate work.

### 3.2. A controlled check of the next action

I exercised the Windows selection, parameter summary, case inspection and launch methods with substitute views, stores and a recording coordinator in Python 3.12.16. Four distinct scenario identities A–D and four historical cases, one per scenario, gave 16 pairs. For each pair I tried both selection orders with the coordinator idle and busy. The form always returned one valid argument. The window was open. No Qt event loop, worker, disk write or application startup was involved.

| Check | Cases exercised | Observed |
| --- | ---: | --- |
| Idle, inspected scenario agrees | 8 | All eight submitted the selected scenario. |
| Idle, inspected scenario differs | 24 | All 24 submitted the selected scenario even when a different case was opened last. |
| Busy, either selection order | 32 | Zero submissions reached the recording coordinator. |
| Summary with one field | 8 | Missing value, empty string, false, integer zero and floating zero gave the same default summary. Textual zero, one and true were printed. |
| One case and one assignment notice | 5 | With 0, 98 or 99 later unlisted events the notice remained. With 100 or 101 it vanished. The case remained in every view. |

For the last check I exercised the centre refresh and filter methods with the **All** filter, a chronological event list returning its last 100 entries and simple projections. The summary check varied one synthetic value through the formatting method. A particular form may disallow some values. The test exposes information a compact summary can lose. It does not show that a production analyst submitted the wrong amount.

**Design implication.** Keep a fixed area headed **Next run** identifying its chat, action, explicit inputs and destination. Label the adjacent panel **Inspecting** with the historical subject. Offer **Use these settings** as an explicit transfer that shows the differences. Preserve zero, false, an explicit empty selection, an inherited default and an unknown value whenever the method distinguishes them.

### 3.3. An enabled process already has a visible marker

The current background strip obtains **enabled** processes, builds a button for each and prefixes a dot to its title and status. Enabling an item sets it to idle. A second list called active includes running, warning and error. The two lists have different meanings. Neither is the desired running light.

I exercised the local background state methods with one synthetic publication monitor. The sequences below use the store directly and compare its two selectors. For each terminal example I first marked the item running. The visibility column follows the strip's selector. No timer fired and no pixels were measured.

| Transition | Enabled list | Active list | What the proposed execution light should say |
| --- | ---: | ---: | --- |
| Initially disabled | 0 | 0 | Off |
| Enable and wait | 1 | 0 | Off, schedule available |
| Mark running | 1 | 1 | Lit while that observation is trustworthy |
| Mark successful | 1 | 0 | Off, result available |
| Mark warning | 1 | 1 | Off, inspect qualification |
| Mark error | 1 | 1 | Off, inspect failure |
| Disable after completion | 0 | 0 | Off |

The current store can be driven to these states. Its transition methods do not establish that an independent scheduler is active. The new design also needs to show a process that is finishing after its rule has been disabled. A single status on the rule cannot describe simultaneous occurrences.

### 3.4. Where the library already helps

The public client can discover and describe actions, prepare a plan, check readiness and submit an action or a prepared plan. The machine invocation accepts a defined set of analytical fields. Adding an arbitrary chat field to that request would fail the unknown-field check. The application can retain the chat, actor and request reference alongside the call and correlate the returned handle without changing the meaning of a statistical method.

The library distinguishes a bounded execution service from the managed data space. The latter can return a handle while serializing top-level writers through a gate. Its saved-run list selects verified successful results. Absence from that list cannot settle a failed or pending submission. The publication interface likewise offers finite checks and notification dispatch. A host must arrange repetition. Together these observations favour a chat-aware application coordinator above the existing execution routes.

## 4. Choosing the main workspace

### 4.1. Which design helps a returning analyst?

Consider four tests. Start a known export quickly. Explain a changed number three days later. Find a stuck task across 40 subjects. Approve an exact forecast on a small screen. Each candidate below is evaluated against all four tasks.

| Approach | Known export | Return to a question | Find a stuck task | Review an exact forecast |
| --- | --- | --- | --- | --- |
| Catalogue first | Short route by action name | Requires a second index by subject | Weak across procedures | Needs a decision view |
| One permanent feed | Simple first start | Unrelated work interleaves | Filters help if events survive | A generic reply can be ambiguous |
| One new chat per run | Predictable origin | Splits one investigation into many rows | Easy to count rows, hard to group obligations | Separates comparison from revision |
| Project page with a run table | Strong for repeatable batches | Strong when the project and output are already known | Strong with global filtering | Strong if the reviewed edition is pinned |
| Reusable chats with direct tools and a task overview | One action away inside a known chat | Keeps the question, evidence and next action together | Overview reaches each original card | A decision control targets one request and edition |

The project page is the strongest alternative for a team producing the same release every week. Its stable table can outperform a conversation full of repeated cards. Give a recurring chat a **Runs** table and a pinned latest accepted issue. Keep open questions and exceptions in the conversation. The analyst then has one address for both the production table and the discussion that explains a departure from routine.

A chat becomes expensive when it forces prose, repetition or scrolling. Preserve keyboard access, structured controls, full-size tables and named actions. A chat may contain a single calculation with no sentence written by anyone. Interactive controls in a message surface have a practical precedent [E2]. Their usefulness for dense statistical choices still needs testing.

### 4.2. A desktop arrangement that keeps the next action visible

| Region | Default contents | What must remain visible when space is scarce |
| --- | --- | --- |
| Navigation | Chats, Data, Activity and Team, with **+ New chat** always reachable | Current chat, audience, active background indicator and return control |
| Chat list | Search, pins, attention, active work, recent topics and archive | The current row or a compact switcher |
| Centre | Subject, outstanding decisions, working conversation and inline results | Request, selected output and the qualification governing its use |
| Bottom controls | Action picker, data selection, attachments, optional text, intent and primary verb | The intended action and its target |
| Inspector | Outputs, work, runs, context, effective parameters and allowed diagnostics | Which object is being inspected and how to return |

The proposed wide layout keeps chats on the left and detail on the right. Mirroring or collapsing the panes should preserve the same transition rules. Opening a workbook can temporarily take the full centre. The chat name, the specific edition and a route back to the original message remain available. A narrow screen can use separate list, conversation and detail views with preserved focus and reading position.

### 4.3. Fast paths still lead to a visible chat

A saved action can be launched from a keyboard palette within the current chat. A file browser action shows **Run in Quarterly lending** with a choice of another chat. A deep link into a report opens that report for inspection. Starting a follow-up from the report displays its destination chat before submission. A background dashboard can offer **New monitor** with an existing chat or **Create chat**. Where there is no unambiguous destination, preserve the selection and ask for one. The last chat open on another device is a poor default for a consequential action.

## 5. Working in several chats

### 5.1. Creation, title and audience

**New chat** creates a fresh identity, an empty history and an empty working selection. Show the default title **New chat** immediately. Preserve the workspace, identity, available catalogue and permitted preferences. Do not copy the previous chat's audience exceptions, attachments, pending confirmations, selected edition, recipient list, draft or assistant context.

For a connected workspace the UI may present a pending row while creation is unconfirmed. Keep the draft locally within the selected profile. Confirm the same creation request on reconnect before submitting work. If two people simultaneously create **New chat**, both rows survive. Show creator, time and a short distinguishing reference where needed. A repeated transmission of the same creation request returns the original chat.

The audience is visible before the first entry. On a shared team node an ordinary team chat can be visible to the team from creation. In a personal space it is visible to the individual. A draft attached to a shared chat is private until deliberately posted. Whether a shared empty row should be listed to colleagues immediately is a presentation choice. A reasonable default is to show it to the creator, then list it to others on the first shared entry or explicit invitation. A participant must be able to tell the difference.

### 5.2. Common controls and their exact reach

| Action | Change | Preserve or check |
| --- | --- | --- |
| Rename through **⋯** | Shared title if permitted | Stable chat identity, all run links and the earlier title where needed. Resolve competing edits against the title revision. |
| Pin or reorder | Personal navigation | Other users' ordering, execution and audience |
| Mute | Ordinary notification preference | The running light and outstanding duties. Explain any mandatory delivery separately. |
| Mark unread | Personal reminder | Earlier receipts and the actual decision history |
| Archive | Remove from ordinary recents | Existing runs and rules continue under their own policy. Warn about them and keep a visible route in Activity. |
| Restore | Return to the ordinary list | Check membership, retained entries and current rule state |
| Continue in new chat | Create a fresh subject with selected, permitted references | Original ownership, active executions, prior decisions and recipients |
| Copy setup | Prepare a new editable draft | Show old versus current defaults and input availability. No automatic execution or approval. |
| Leave a shared chat | Remove this person's participation if allowed | Resolve unassigned duties and unattended rules before removing their last responsible operator. |
| Retire | Close the chat to new work | Stop or relocate future rules under an explicit decision. Retain the origin for accepted work and unresolved effects. |

Archiving is a navigation choice. Retirement is consequential. A permanent removal request needs a policy for active work, shared records, required evidence and personal data. Block destructive removal while necessary obligations have no safe disposition. When permitted, retain only the minimal origin and outcome references required for accountability. Where removal must erase details, show the resulting loss of evidence to authorized readers. Deleting the text of a conversation cannot withdraw an already delivered report.

### 5.3. Changing subject without losing the draft

An analyst prepares **Export A** in chat A, opens chat B and prepares **Recalculate B**. A late validation response for A belongs to the revision of A's draft that produced it. It cannot change B's action, enable B's submit button or overwrite a later draft in A. Key local drafts by operator, workspace, chat and editor instance or draft identity. If two devices edit one synchronized draft, surface a conflict or retain both drafts.

Three controls answer different questions.

1. **Reply here** keeps the discussion in the current chat and names the earlier entry. A reply can be explanatory with no execution.
2. **Continue in new chat** opens a new context and previews which messages, input editions, outputs or links will follow. A link to a live run shows its source chat and its current status. No copy of the running task starts.
3. **Run again** creates a new intention. Offer **Same inputs** and **Latest eligible inputs** separately. If the original inputs cannot be recovered, state that exact repetition is unavailable.

If a selected message has been edited since a request was accepted, display the accepted revision alongside the correction where permitted. Withdrawing a proposed instruction can discard a draft. Changing an accepted instruction needs a new, explicit action.

### 5.4. Search and return

Search by title, participant, measure, publisher, economic period, operation, status, output name and date of activity. Distinguish *work done in June* from *work about June*. Show a titled result with the matching subject, its date basis and a link to the exact card. Search only material the reader may discover. Apply the same rule to snippets, counts, recent suggestions and global activity.

When returning to a long chat, restore the entry and offset the reader was viewing. Keep an option to jump to the first relevant unread entry, outstanding question, most recent accepted result or running process. If the old entry is gone, explain the gap and offer the nearest permitted context. Never scroll an analyst away from a qualification because an unrelated job has progressed.

## 6. From a selection to an accepted request

### 6.1. One composer, explicit verbs

The bottom area supports **Post note**, **Ask assistant**, **Run**, **Run in background**, **Schedule**, **Request review** and **Deliver** where available. Use a short primary label naming the chosen operation. Expose less frequent choices through the action menu. Preserve keyboard submission, but do not let an ordinary message shortcut approve a release. When the input is unstructured, the selected mode makes the effect of sending it explicit.

**Run in background** is useful only when the chosen executor can explain how long it will continue. Show **While this app is open** or **On the connected host** before the click. Scheduling requires an actual service able to honour the schedule. An unavailable route should explain what is missing and keep the draft usable.

| Level | Promise a reader can understand | Presentation in a chat |
| --- | --- | --- |
| Command | Perform one bounded technical procedure, such as decoding supplied bytes | Usually a step in details. Offer directly only where meaningful. |
| Operation | Return a defined result, such as a qualified table from an issue | A searchable action with an input form and output contract |
| Scenario | Achieve a complete purpose using operations | A named action with expected outputs, stages and missing-input policy |
| Cascade | Coordinate complete scenarios and any obligation shared across them | One parent card with independent outcomes and a combined release check |

An analyst should be able to find a cascade by the result it produces. A dedicated top-level cascade tab is optional. Calling a procedure through a generic picker leaves its dependencies, output requirements and stop semantics intact. Keep the distinction between an execution scenario and an economic forecast scenario visible in labels.

### 6.2. The binding that prevents accidental work

| Point | Required information for the proposed design | Failure visible to the user |
| --- | --- | --- |
| B1 · Choose | Workspace, chat, user, acting party, purpose and eligible action | Missing chat, unavailable action or wrong audience |
| B2 · Resolve | Action definition, input references, measures, time basis, method, parameters and defaults | Ambiguous series, unavailable edition or incompatible units |
| B3 · Preview | Effective selection, changes, destinations, replacement or sharing, cost where known and execution location | Stale preview, incomplete evidence or unavailable background host |
| B4 · Accept | Stable request identity, applicable permissions, reviewed terms, origin and outcome lookup | Refused, accepted, queued or confirmation missing |
| B5 · Execute | Assigned run, applicable attempt, actual inputs and effects, observed progress and remaining work | Waiting for inputs, waiting for a writer, failed step or lost observation |
| B6 · Return | Exact result, coverage, qualifications, current availability and remaining decisions | Incomplete output, missing delivery, unresolved review or uncertain effect |

Keep simple actions short. Reading a selected series can use an inline summary and one click. Replacing a shared release needs a precise preview of the old and proposed destinations, audience, change and permissions. If the old selection changes in the meantime, ask for a decision on the new terms. A chat rename alone should leave a validated calculation usable. A change to the audience can invalidate a proposed post.

A request without a confirmed origin should produce no execution. A committed request whose card has failed to render must still be discoverable by its original identifier. This is the point at which the chat and the executor need a reliable agreement.

### 6.3. How a single click crosses components

```mermaid
sequenceDiagram
    participant U as Analyst
    participant D as Client
    participant E as Application Engine
    participant S as Stratbox
    U->>D: Choose a chat and an action
    D->>E: Resolve selection and effects
    E->>S: Check supported analytical request
    S-->>E: Effective terms and limits
    E-->>D: Show terms in the destination chat
    U->>D: Confirm the requested action
    D->>E: Submit with chat and request identity
    alt Origin or terms invalid
        E-->>D: Refuse and retain draft
    else Accepted
        E->>E: Record origin and pending dispatch
        E-->>D: Return the accepted request
        E->>S: Dispatch eligible analytical work
        S-->>E: Return evidence for this execution
        E-->>D: Update original card and activity
    end
```

These are logical responsibilities. They can share a process. A network protocol, a permanent server and a database per chat would each require independent justification. For a scheduled run, the approved rule supplies the request basis and the engine repeats the eligibility check at the occurrence.

### 6.4. A library of reusable procedures

A user may save **Quarterly lending comparison** with its measure, geography, comparison basis and presentation. Offer the procedure from any eligible chat. Clearly distinguish settings bound to a fixed release from settings that resolve anew. A saved recipe carries neither the earlier approval nor the rights of its author. Each use has its own origin, requested effects and run. A suggested procedure assembled by an assistant goes through the same review as a manually selected one.

Preserve a way to discover the actual operation and the method behind a friendly label. Show the dependencies and availability before a large run. A plugin that removes an action can leave historical results readable. A replacement with the same title needs a compatibility check before reuse.

## 7. Keeping an economic answer interpretable

### 7.1. A correction that reverses the conclusion

Suppose a fictional publisher reports loan issuance cumulatively from January. The analyst asks for the second-quarter flow and its year-on-year change. Both editions cover the same population in billions of the same currency. The prior year's comparable quarter is fixed at 115. The provider permits subtraction of the cumulative endpoints within each edition.

| Calculation | March cumulative | June cumulative | Q2 flow | Change from 115 |
| --- | ---: | ---: | ---: | ---: |
| A · Originally available | 100 | 220 | 120 | +4.35% |
| B · Corrected history | 130 | 240 | 110 | −4.35% |
| X · Earlier March, corrected June | 100 | 240 | 140 | +21.74% |
| Y · Corrected March, earlier June | 130 | 220 | 90 | −21.74% |

I recomputed all four combinations using the difference between June and March and then 100 times the ratio of that difference to 115, less 100. Rounding applies only to the displayed percentage. The correction raises June by 20 and March by 30. The quarter falls by 10. Either mixed result looks reasonable in isolation. Neither represents a coherent edition in this example.

**The chat should say** “Q2 issuance was revised from 120 to 110 billion. Growth of 4.35% became a decline of 4.35%. The March revision exceeded the June revision by 10 billion. The issued workbook still uses the earlier figures.”

The last sentence is justified only if a verified publication record ties that workbook to A. Otherwise display **Earlier workbook basis unconfirmed**. When the standing watch first detects B, it should offer **Compare**, **Rebuild draft** and, where allowed, **Review replacement**. Detection alone gives no authority to replace a published issue.

### 7.2. What follows the number

A compact result shows its economic subject, period, unit, value, comparison basis, edition or information cutoff and the qualification most likely to change interpretation. Expand it to see exact inputs and transformations. Preserve the difference between when a period ended, when a source became available, when it was acquired and when the calculation ran.

| Use | Preserve | Refuse or qualify |
| --- | --- | --- |
| A value in a message | Measure, territory, frequency, unit, lineage and precision | A missing observation shown as zero |
| A table-wide answer | Expected rows and periods, actual coverage, exclusions and reasons | A filter silently removing failed rows |
| A chart | Full selection, units, gaps, transformations and the mapping from plot to data | Calculation on downsampled display points as though they were original observations |
| A regression | Dependent variable, factors, sample alignment, missing dates, method and diagnostics | A higher in-sample fit presented as a verified forecast improvement |
| A forecast comparison | Scenario, origin, information available then, horizon and chosen actuals edition | Later revisions leaking into an earlier information set |
| A report | Exact output set, snapshot, author, publication and recipient evidence as applicable | Replacement inferred from a matching filename |

The same chat can contain a reported value from records, a calculation over selected records and a harmonized Universe answer. An equal displayed value does not establish interchangeable definitions. Expose which path supplied each claim. Open the relevant methodology statement from the result. If it changed, preserve the basis used at calculation time and separately show the newer explanation.

### 7.3. Temporary answers, durable evidence and ordinary files

A chat is a useful home for small results even when the user requests no file. An in-memory table can support **Chart**, **Change** or **Regression** directly. Record whether the actual result, a reproducible selection, a preview or only a description will remain. A short chat message may preserve the displayed answer after the full sample expires. Disable **Reproduce exactly** if any required inputs or methods are missing.

Offer **Keep**, **Export**, **Publish**, **Share** and **Use as input** separately. A retained edition can have several representations. A copy exported to an ordinary user directory can be moved, changed or deleted. Distinguish **Available**, **Moved or missing**, **Changed since delivery**, **Access no longer available** and **Status unknown** where disclosure permits. Do not silently search the entire machine or substitute a new file under the old path. Opening a current replacement should tell the reader that it is another edition.

For a concrete combined output, the Python economic workbook route can build the regional and national projections over one selected snapshot. Its publication helper checks both roles, evidence and workbook content, normally requires completeness and writes to a new destination. A standalone national calculation is useful, yet its success cannot establish publication of all four books. The desktop's regional analytical task and this combined route have different promises. Make the promised set visible on the card.

### 7.4. What changes on a later visit?

Preserve the accepted result as it was known, with an explicit relation to any subsequent correction. Re-evaluate only what the user asks to evaluate now. A failed transfer can be retried on the same approved representation if it is still eligible. Recomputing would create a new analytical event. An already delivered copy may require a separate correction notice. A provenance model that distinguishes entities, activities, derivations and responsible agents [E3] helps explain why these histories diverge.

## 8. Working in the background

### 8.1. Where each process belongs

| Type | How it starts | Where the user returns | What counts as live work |
| --- | --- | --- | --- |
| Manual background run | Choose a chat, select an action and choose **Run in background** | Its request card in that chat | The executor reports that the run is executing |
| Scheduled refresh | Save a rule in a chat with a time zone and due policy | One rule card and a history of occurrences in that chat | Each actual running occurrence |
| Release-triggered action | Attach a saved selection and a condition to a chat | Rule details and a linked change card | The accepted check, recalculation or delivery while it executes |
| Continuous watcher | Start a service with a named responsibility and a chat | Service card, last observation, health and stop control | A confirmed live service actively fulfilling the watch |
| Delegated work | A participant or authorized agent accepts a bounded instruction | The originating chat and a permitted assignment view | Running execution, separately from waiting for a human |
| Imported or external request | Choose the destination chat or supply a pre-authorized binding | Its accepted request with an external reference | Confirmed execution by the responsible service |

A periodic check sleeping between runs has a clock. A continuously operating listener can have a lit icon even when no new publication has arrived. Its service contract has to define how the host confirms that it is still listening. A resident process, an open connection and a successful observation of the publisher are three different facts. If monitoring is degraded, keep the warning visible even when the listener is still working.

### 8.2. A dedicated monitoring chat, hour by hour

| Time | Recorded event in Release watch | What the reader sees |
| --- | --- | --- |
| 08:55 | Two rules armed, first checks due at 09:00 | Clock and next check. No running light. |
| 09:00 | First check executing, second waiting for access | Lit icon with 1, plus one waiting |
| 09:01 | Second check starts | Lit icon with 2. Two distinct cards in detail. |
| 09:02 | First check finds no change | Lit icon with 1. The first rule updates quietly. |
| 09:03 | Second check finds edition B | Check ends. A new review item appears. |
| 09:04 | Analyst starts a comparison in the same chat | A manual run appears. Its own indicator explains the execution mode. |
| 09:05 | Analyst starts the four-book build in the background | Lit icon with 1 for the background build, alongside the manual work |
| 09:06 | Analyst disables the second rule | No further checks from that rule. The independent build keeps running. |
| 09:07 | Contact with the build host is lost beyond the observation limit | Status unknown and last confirmed time. The review remains open. |
| 09:10 | Host confirms completion, three books usable, one absent | Running light clears. The release remains incomplete. |

These are synthetic events. They illustrate a deliberate change in use from monitoring to analysis without moving or converting the chat. The same schedule can be set up in **Quarterly lending** alongside a chart, comments and interactive calculations.

### 8.3. One rule, many occurrences, a readable history

Store a rule's origin, responsible party, approved procedure, basis for resolving new data, frequency or event, time zone, permitted effects, destinations and stopping conditions. Distinguish **Check now**, **Pause future checks**, **Stop this run** and **Retire rule**. A pause can race with a due check. Report which occurrence was already accepted and which ones are suppressed.

A scheduled occurrence needs an identity that survives duplicate delivery. A time rule can use the rule revision and a specific scheduled instant, with explicit policy for repeated or missing local times. A publication rule needs the publisher identity, release identity, revision and applicable selection. A correction to the same issue may deserve a new evaluation. An unchanged retry should find the earlier one. At a rule revision boundary, settle which revision owns a due instant before either can start it.

Choose explicitly what happens after downtime and overlap. For *show the latest publication*, combining missed checks can be reasonable. For *retain every issue*, skipping intermediate releases can destroy evidence. Bound catch-up, expose any unexamined interval and avoid launching a backlog of identical deliveries. A continuing service needs a health observation, owner and recovery policy, even if it emits no events.

Keep a compact rule card with last attempt, last verified success, coverage through a date, next due time and outstanding conditions. A quiet successful poll updates that card. A changed figure, missed deadline, action request or recovery merits a visible event. Every occurrence retains its chat relationship even when the default timeline folds 500 checks into a single row. An automation journal is a filtered view of those records within their chats.

### 8.4. Moving a watch without rewriting its history

Support **Use another chat for future runs** as an explicit change of rule, subject to the new audience and permissions. Existing occurrences stay bound to the chat in which they were accepted. The old card says where future work goes if the reader may know. The new card states the effective time. Responsibility for a currently running service transfers only through a confirmed handover. Otherwise finish or stop the old instance before activating its successor.

I enumerated all orders of four events for a rule initially bound to chat A. They were **C** claim an occurrence, **M** bind future claims to B, **S** close A to new claims while retaining earlier work, and **F** try to report completion. The only ordering restriction was C before F. Of 12 orders, two correctly refused the claim because A was closed before a replacement applied. Ten accepted a claim. Looking up the rule's current chat at F would redirect three of those ten. Three required a retained origin in a closed A. Those two subsets overlap.

For example, C, M, S, F accepts work in A and later requires a result in A, even though B now receives new claims. C, F, S, M finishes normally. S, C, M, F must not manufacture a completion in B. This is a small counterexample to repairing a missing origin when the next notification happens. Establish the chat at acceptance and retain it through recovery.

## 9. When the icon lights up

### 9.1. A light the analyst can trust

**Use the same recognizable background-process glyph in the chat row, the chat header and the application activity control.** While one or more eligible processes execute, fill its centre, light the edge with a restrained steady glow and add a count when useful. The row tells the reader where, the header tells them what is happening here, and the global control remains visible while another chat is open. Selecting the icon opens the relevant activities. Stopping a process requires its own labelled control.

| Cue | Evidence | Display and accessible meaning |
| --- | --- | --- |
| L1 · Running | Fresh, trusted execution observation for at least one visible background item | Lit, filled glyph. For example, **2 background processes running**. |
| L2 · Stopping | Stop requested, execution still confirmed live | Keep lit and add **Stopping**. Show which items are stopping. |
| L3 · Scheduled | A future check is armed, no current execution | Clock with due time. Execution light off. |
| L4 · Queued | Accepted and awaiting a worker or writer | Queue symbol, reason and known position if reliable. No running claim. |
| L5 · Waiting | Process suspended pending data, access or a person | Waiting symbol. Highlight an action for its intended recipient. |
| L6 · Needs attention | Failure, partial answer or decision requiring action | Warning or review marker independent of activity and unread status |
| L7 · Unobserved | Freshness bound exceeded, connection lost or conflicting evidence | Hollow or interrupted glyph with **Status unknown** and last confirmed time |
| L8 · Finished | Confirmed terminal outcome | Clear this item's light. Keep the outcome, any unread change and outstanding obligations. |

A process can still execute while a separate step waits. Aggregate from the effective state of each independently controllable item. A stop request alone cannot establish that the worker is still running. In a disconnected view label cached observations as such immediately. After the agreed freshness bound the client cannot continue to assert live activity. A host should communicate the applicable observation limit. No universal timeout follows from these examples.

### 9.2. How to count a mixed chat

Start with the items this reader may know about. Resolve each to its original application identity and take the latest consistent observation per item. Count the distinct active **background items the user can control or follow separately**. A four-book build is one item with stages. Three attempts of one step stay inside it. Two separately admitted watches count twice even if a common source read serves both. One watch referenced in two discussions counts once in the workspace total and lights its origin row. A linked card elsewhere can show its status and origin without inflating the second chat's count.

For a service with internal checks, count the service once. A separately managed recalculation it triggers can be another item. Show the difference in the details. Ordinary foreground runs have their own progress and can qualify the chat for the active group, but they do not light the background glyph. Moving to a different chat alone changes none of these classifications.

| Condition after visibility checks | Primary background signal | Additional information |
| --- | --- | --- |
| At least one confirmed live item | Lit with the known count | Show any other unobserved, waiting or failed items separately |
| None confirmed live, at least one unknown | Unknown | Do not say **All stopped** |
| No live or uncertain items, complete view | Off | Keep clock, queued state, warning or review cues as applicable |
| Partial page or unavailable summary | Show only a verified lower bound or unknown | Fetch an authorized aggregate before claiming a complete count |

A global view includes permitted running items even if their chats are muted, archived or hidden by a temporary search. A local list filter can label its smaller scope. A user who cannot discover an item should see no extra glow, total, row movement, date change or notification caused solely by that item.

### 9.3. An exhaustive small model of the light

I used eight states per item. Idle, queued, executing, stopping with a live worker, blocked for a decision, complete, failed and observation lost. Each example has two background items and one ordinary task. The first background item and the ordinary task are visible. The second may be hidden. One independent bit says whether a future schedule is enabled in the chat. The resulting population is 8 × 8 × 8 × 2 × 2 = **2,048** combinations.

In this model executing and stopping with confirmed activity qualify for the count. Lost observation contributes uncertainty. Blocked and failed contribute a separate attention flag. The primary signal is lit when the count is positive, unknown when only uncertain activity remains, and off otherwise.

| Measurement | Cases | Interpretation |
| --- | ---: | --- |
| Lit | 704 | Includes 64 cases with two confirmed active background items |
| Unknown with no confirmed active background item | 304 | A dark idle assertion would overstate the evidence |
| Off with no uncertainty | 1,040 | A schedule or an ordinary task may still exist |
| Lit and another background item's status unknown | 64 | A single exclusive status loses useful information |
| Schedule enabled, actual signal definitely off | 520 | Lighting every enabled schedule produces false activity |
| Schedule disabled, actual signal lit | 352 | Using that bit alone also hides real execution |

The first three rows partition the population. The other rows are intersections. Reversing the item list preserved the count, uncertainty and attention in every case. In all 1,024 cases with a hidden second item, removing it entirely gave the same three outputs. The arithmetic also gives an independent check. With the second item hidden, two of eight first-item states light the icon, yielding 256 cases. When both are visible, 64 minus 36 state pairs have at least one live item, yielding another 448.

This exercise covers only the proposed logic. No interface was rendered and the combinations have no measured frequency in actual use. It deliberately varies schedule state independently because a chat can contain a manual background run, a disabled future rule and an unrelated watch. The counts measure logical distinctions that remain necessary even in a small workspace.

### 9.4. Visibility without distraction

Use a steady light, a distinct outline or filled shape, a readable label and keyboard access. A user who disables animations should lose no information. In high contrast, rely on shape and text even if a theme removes the glow. A transition can announce **Background check started**, **Check needs input** or **Completed with gaps** without taking focus. Avoid announcing every progress sample. Where updates interrupt reading, provide a pause for the live display, keep its last observation time and allow an immediate refresh. Pausing the display leaves execution unchanged. The status and update guidance in [E4] and [E5] motivates these controls. Native assistive-technology behaviour needs direct testing.

Keep personal pins in their chosen order. Among unpinned chats show items requiring this reader's decision, then active or waiting work, then ordinary recents. Use the start of the meaningful state and a stable tie breaker. Keep archived items in their own view. A progress tick can change a label in place. It should never move a row out from under a pointer.

A stress example starts with twelve active rows in order 1 through 12. Send one progress sample from 12 down to 1, repeating the sweep 60 times. Moving each updated row to the top moves the last row first on all 720 samples. That changes 8,640 row positions and produces 15,840 positions of total absolute travel, counting a jump of eleven and eleven shifts of one each time. Updating in place produces zero such moves. The example is deliberately adverse. It measures ordering behaviour, not frame rate or observed user error.

## 10. Concurrent work and late results

### 10.1. A result can reach the right chat and still answer the wrong question

Imagine two chats both titled **New chat**. Runs A and B started in the first, C in the second. They may come from different windows or people. Each run has three events in order, acceptance, progress and finish. One reader switches from the first chat to the second after A is accepted and before A finishes. No other ordering constraint applies.

I generated all valid sequences by repeatedly taking a next event from any run or inserting the switch when legal. A second check chose three positions for A among ten, placed the switch strictly between its endpoints outside those positions, chose three remaining positions for B and assigned the rest to C. Both methods gave **8,400** orders and **25,200** finishes. Equivalently, insert the switch in either gap in A's chain and interleave chains of lengths four, three and three. The count is twice 10! divided by the product of 4!, 3! and 3!.

| Rule tested on each finish | Orders with an error | Misplaced finishes |
| --- | ---: | ---: |
| Use the currently visible chat, checking chat only | 8,400 | 16,800 |
| Use the most recently accepted active run anywhere | 7,132 | 10,176 |
| Use the correct chat and its most recently accepted active run | 4,320 | 4,320 |
| Use the correct chat and its earliest accepted active run | 3,600 | 3,600 |
| Use the recorded run reference and its binding | 0 | 0 |

For each heuristic I evaluated the target against the true active set immediately before finish and then removed the actual finishing run. Errors did not corrupt subsequent inputs. The first rule must fail on A by construction. The last assumes complete, correct bindings and unique run references. The fractions count controlled orders. Actual frequencies depend on how people and services interleave work. The first rule tests only chat placement, so its counts understate potential card mistakes.

If A starts, B starts and A finishes, the newest-card rule fails. If B finishes first, the oldest-card rule fails. Neither ordering policy can resolve both. Record the originating chat, original request, execution scope and run reference at admission or confirmed handoff. If a valid result arrives before the mapping is visible, retain it for reconciliation at the responsible service. Never attach it to the currently selected card as a fallback.

### 10.2. A late observation must not reopen finished work

Take three successive observations of the same run with revisions 1, 2 and 3. Revision 3 is terminal and delivered twice. Enumerating all 12 distinct arrival orders of 1, 2, 3, 3 gives the following results.

| Reducer | Final views older than revision 3 |
| --- | ---: |
| Last arrival wins | 6 of 12 |
| Keep the first copy of each revision, then use the last distinct arrival | 10 of 12 |
| Keep the highest verified revision in this one sequence | 0 of 12 |

Discarding duplicates can make the first rule worse by removing the later copy that would have restored the correct outcome. The last rule assumes one authority, comparable revisions and complete replacement observations. Deltas with missing predecessors need replay or a fresh snapshot. Equal revisions with inconsistent content require investigation. A different run, a change of authority or a new result correction needs its own relation. A larger wall-clock timestamp is insufficient.

The Jupyter messaging convention provides a useful analogy for matching outputs to requests, including asynchronous output after idle [E6]. A durable application still needs its own recovery evidence.

### 10.3. Retrying a request versus doing the work twice

A client sends request R, retransmits it as X after a lost response and deliberately repeats the same calculation as Y. The user fields and destination chat are identical. In all six possible arrival orders, counting deliveries admitted three actions. Combining by identical fields admitted only one. Grouping R and X under a shared intention and giving Y a new identity admitted exactly two in all six orders.

Scope that identity to the responsible service, workspace and authenticated caller. Preserve the accepted chat, effective terms and consequential destinations with it. A repeated key with different terms, including a different chat, requires a conflict. An unconfirmed chat creation needs its own retry identity. Client-supplied request identifiers and parameter checks have a practical precedent [E7]. A condition on the current revision of a shared title or release solves a separate problem [E8].

An expired retry history weakens what can be asserted. Return **Cannot confirm earlier acceptance** if the old key can no longer be resolved and an effect may already exist. Reconcile against run and destination evidence. These controls do not by themselves guarantee a single delivery outside the application.

### 10.4. Useful concurrency with bounded resources

Allow parallel editing, independent submission, observation and cancellation in one chat and across chats. Queue work when a real resource is unavailable. Two comparisons can share the same verified immutable input. Two incompatible writers cannot both promise the same destination. Distinct chats have no power to bypass that restriction.

Scope shared work to compatible data, method, access, freshness and effect policies. A shared read can serve A and B while their calculations and deliveries remain distinct. If A is cancelled, remove A's demand and preserve B's. Releasing the last demand allows a stop request where safe. Count each user's outstanding goal accurately without charging a single physical download twice in resource statistics.

Suppose two chats request the same workbook and one owner withdraws permission before publication. Recheck the surviving request against its own approved inputs, analysis, recipients and destination. If it independently covers the full release, that delivery can proceed. If it covers only the chart, deliver only the chart, subject to its own checks. Existing workbook bytes and the other chat's former approval cannot supply the missing permission.

A bounded dispatcher should explain waits, keep room for cancellation and observation, limit background catch-up and prevent indefinite starvation. Show **Waiting for the release destination** where the reader may know it. A general **Waiting for a resource** is safer where the competing task is private. A controller that can run only one task must say so before accepting another as queued or refusing it.

## 11. Returning after interruption

### 11.1. The promise depends on who is still running

| Event | Local, bound to the application | Independently running host |
| --- | --- | --- |
| Switch chats or minimize | Keep the admitted work attached to its original chat while the application continues | Same visible behaviour |
| Close one view | Leave execution alone unless that view also owns the process and the user is told | Detach the view |
| Quit the application | Explain the stop or drain policy. Offer to keep it open when needed. | Show what will continue and how to return, conditional on host acceptance |
| Lose contact | Mark observation stale and protect the pending draft | Preserve the last confirmed state and reconnect by identity |
| Restart the executor | Recover only from evidence the local profile actually retained | Reconcile accepted obligations, attempts and external effects before resuming |
| Change device | A local file or cached chat title alone cannot restore the run | Recheck the account, workspace, host identity and access before joining |

The chat origin is invariant across these profiles. The lifetime of a worker is a separate promise. An independently running host can be on the same computer. A remote window does not prove that such a host exists. When closing would stop a local background monitor, tell the user which monitors are affected before exit.

### 11.2. The acknowledgement can disappear at several points

For durable operation, commit the request, chat binding and pending dispatch together under one responsible writer. A worker can consume the pending record later. If delivery to the worker or the chat view is repeated, recognize the same instruction. A transactional outbox is one possible implementation [E9]. An executor outside that transaction must participate in reconciliation or expose what it cannot confirm.

| Interruption | What the analyst can safely infer | Next action |
| --- | --- | --- |
| Creation response lost | A chat may already exist under the submitted creation identity | Resolve it before creating another or dispatching work |
| Validation refused before admission | No run was accepted through this request | Correct the draft in the same chat |
| Acceptance saved, card missing | The request exists, execution may be pending | Rebuild the card from the accepted origin |
| Worker started, run reference missing from the client | The outcome is unknown to the client | Ask the responsible service about that intention and dispatch |
| Run completed, projection lost | A result may still exist | Query the exact run and verify the edition |
| File written, receipt missing | The destination may have changed | Inspect the expected destination and evidence before retrying |
| Recipient may have received a copy | Reissuing can duplicate an external effect | Reconcile that recipient's delivery separately |
| User returns after a permission change | Earlier access gives no right to reopen the item now | Rebuild the permitted view and remove stale controls |

Keep an accessible **Needs reconciliation** view across chats. Each unresolved row leads to its actual origin. If a conversation projection is unavailable, the application can expose the minimum permitted recovery view under that identity. It must not choose another chat to make the error disappear.

### 11.3. Stop, retry and repair

**Stop** names the target and its scope. The user can stop one run, one branch, future occurrences or an entire explicitly selected group. Display what can still complete, including an already started write. Requesting cancellation changes the controls immediately. The final state follows confirmation. A task may finish before the stop takes effect. An unknown write can remain unresolved after execution has stopped.

**Retry** repeats only the failed stage if the procedure supports it and its basis remains valid. **Resolve earlier submission** asks about a missing response. **Run again** issues a fresh request. **Rebuild with corrected data** changes the analytical basis. **Deliver again** affects a particular representation and recipient. Using the same arrow for all five actions would conceal different consequences.

If a host takes over after failure, ensure that two owners cannot commit contradictory outcomes for the same attempt. Where the destination cannot reject an obsolete writer or verify a previous effect, keep the affected write unresolved. Independent read-only work can proceed.

### 11.4. Making older local history intelligible

An imported historical case may have a scenario, author and output path but no evidence of a separate original chat. Preserve the legacy identity, history quality and known execution reference. Offer a clearly labelled **Imported history** chat or a user-selected destination for an explicit import. Mark the association as made at import. Never infer the original discussion from a common title or author.

Distinguish a missing history store from a verified empty chat. For an unresolved earlier run, permit inspection and reconciliation first. Any new action, including reactivating a legacy schedule, must have a confirmed chat. Old records alone supply no current permission to resume sending files.

## 12. A team working in one place

### 12.1. Shared visibility and individual responsibility

A trusted team benefits when members can see each other's ordinary work without arranging a separate invitation for every calculation. In that profile, show shared chats, recognizable names, significant actions, times, safe results and problems affecting the group. Keep the audience visible. An unfamiliar client or a connection from outside the team needs its own admission policy.

Distinguish the person who asked, the person or service acting on their behalf, the worker, the person reviewing and the person authorized to issue. Two people may choose the same nickname. One person may use several devices. Use a persistent account reference for decisions and a readable name for presentation.

| Surface | A team member may need | Keep independently controlled |
| --- | --- | --- |
| Chat list | Subject, author, activity and shared incident | Existence of restricted work, private previews and local drafts |
| Work card | Effective scope, actor, time, progress and safe failure reason | Raw arguments, private input locations and detailed logs |
| Result | Approved preview, qualification and citation | Full table, download, export, re-share and source records |
| Operations | Status and remaining steps | Cancel own work, stop another person's work, change the rule or issue a report |
| Review | Exact question and response state | Reassign, decide, approve for a particular use or distribute |

Check permission when resolving a link and again at the actual action [E10]. A client can hide impossible controls for convenience. A shared card should still be safe to display if an authorized reader leaves the chat open as membership changes. Recheck cached previews, search indexes, push text, exports and downloads. Previously delivered copies may remain outside technical control.

A shared error message should say what failed, who is affected, what is still usable and what to do next. For example, **Release check unavailable. Last verified issue 08:40. The earlier comparison is still available. Next retry 09:20.** Restrict paths, credentials, raw traces and sensitive samples to appropriate diagnostic channels. A run reference can connect both views.

### 12.2. Reading a filtered conversation

Reading is personal. Opening **My tasks** in a shared chat can display entries 2 and 6 while hiding 1, 3, 4 and 5. Treating the largest seen position as a general read cursor would mark four unseen entries read. A thread-aware receipt is a useful precedent [E11]. The filtering problem requires an additional choice.

I enumerated every subset of six visible entries as a possible reading history. There are 64 subsets and only seven contiguous prefixes including the empty one. Marking every entry through the highest seen position falsely marked at least one entry in **57 of 64** histories, with 129 falsely marked entries across the set. This experiment permits arbitrary gaps. A strict continuous reader has a different population.

A practical representation is the largest confirmed contiguous prefix plus separately seen entries beyond it. Merge the permitted seen sets across devices, then advance only through covered entries. Bind the interpretation to the reader, chat, visibility scope and history generation. When permissions change, newly accessible history needs an explicit policy. A saved cursor from a narrower view cannot silently settle it.

Keep personal **Mark unread**, message receipt, acknowledgement, assignment acceptance, decision and successful delivery separate. Reading a warning never turns off the background light. Completion of a background run never clears a required decision.

### 12.3. A forecast that changes while people discuss it

A forecaster opens **June outlook**, posts a fixed table with an accompanying note and asks a reviewer to approve the full package for internal use. The reviewer assigns the assumptions and one regional figure to two specialists. One replies in the original chat. The other chooses a restricted chat and sends a permitted conclusion back. Each piece of delegated work has a chat and a link to the original question. Responsibility for the parent decision stays with the designated reviewer unless formally transferred.

The author changes 117 to 115 and posts a comparison. The first approval arrives late. Show **Approved 117 for the earlier request** if valid for that request. Keep the decision about 115 open. Starting the next monthly round can reuse the chat, create a new chat or carry only selected open questions. Reusing the table layout must not copy approvals or the distribution list without review.

An equally dangerous case has **identical bytes**. The author requests approval twice, the same person later holds the role again, and a response can concern only the table or the entire package. The repeated file is insufficient to identify the obligation.

| Rule for accepting a positive answer to the current request | Incorrect acceptances among 32 constructed replies |
| --- | ---: |
| Positive answer on matching content | 15 |
| Also match reviewer and scope | 3 |
| Also match request occurrence | 1 |
| Also match the valid term of the appointment | 0 |

For this check I crossed two request occurrences, two reviewers, two appointment terms, two scopes and two responses. Exactly one combination should approve the current full package. All four rules accepted it. This fixture treats answers as equally possible candidate records and assumes the other prerequisites are satisfied. It tests necessary distinctions. A real decision also needs a valid mandate at the decision time, applicable dependencies and an identifiable reviewed representation.

### 12.4. Issuing and distributing a result

An approval can authorize internal use without authorizing external distribution. Freeze the approved representation and determine permitted recipients at send time. For a group send, show accepted, refused, delivered and uncertain outcomes per recipient or permitted aggregate. A retry should avoid duplicating already confirmed recipients. The chat can show **8 delivered, 1 refused, 1 unconfirmed** while the forecast itself remains approved. A single green check would erase the distinction.

Contacts can help select a person. A calendar can help propose a deadline. An application message can carry the question and a notification can bring the recipient back. The forecast owner still determines which version and decision count. An external channel can fail without losing the outstanding question in its chat.

## 13. Optional assistance and connected clients

### 13.1. The same calculation with and without a model

| Stage | Manual path | Assisted path | Fact that must agree |
| --- | --- | --- | --- |
| Start | Create or select Quarterly lending | Same choice | Origin and audience |
| Select | Pick issuance, national, Q2 | Ask for Q2 lending and resolve whether it means issuance or balance | Economic definition, source and period |
| Prepare | Choose year-on-year change | Inspect the assistant's proposed comparison | Operands, missing-data policy and information cutoff |
| Execute | Press **Run** | Authorize the same action or use a previously bounded mandate | Accepted terms, acting party and permitted effects |
| Inspect | Open the comparison table | Read an explanation with links to the figures | Same qualified values and limitations |
| Follow up | Choose **Watch for revisions** | Ask for a watch and review its structured rule | Chat, trigger, scope, cost, destination and stopping condition |

The assistant can help identify a series, build a candidate plan, explain a failed check or suggest a follow-up. It cannot turn a guessed economic definition into an observed fact. In a shared chat, **Post note** can address people without invoking a model. The selected mode and visible actor label should make it clear which content will go to a model provider.

An unavailable model should leave the catalogue, forms, running deterministic work, prior outputs and stop controls usable. An explicitly model-dependent task should show that dependency and preserve the unresolved step. Replacing the model must not silently revise an accepted procedure or substitute a new source.

### 13.2. What a new chat forgets and what it can still use

| Kind of context | Effect of **New chat** | Effect of **Continue in new chat** |
| --- | --- | --- |
| Messages and drafts | Empty conversation and fresh draft | Only explicitly selected content or links |
| Conversation summary | No carried summary | Label any selected summary as derived, with coverage and time |
| Accepted work | Original work continues in its own chats | Permitted links may be inspected. A separate action is needed to start another run. |
| Personal preferences and memory | Apply only permitted personal settings and consented scope | No automatic copy into a shared audience |
| Shared facts, data and methods | Remain discoverable within current permissions | Preserve the exact editions explicitly selected |
| Authority | Re-evaluate the actor and effective rights | No transferred approvals, borrowed identities or renewed mandates |

For a long conversation, build a limited context for the particular question. Start with its explicit subject, terms and unresolved obligations. Add permitted relevant entries, selected evidence and recent discussion. If compression omits the original instruction, an amendment or the qualification controlling a conclusion, retrieve it before acting. A summary is useful for navigation. An authoritative record should settle whether a task was accepted, cancelled or issued.

### 13.3. Several assistants can work on the same question

An analyst can request two independent interpretations of the same input. Keep the two activations, budgets, selected references and proposed outputs distinct. Neither should overwrite the other's working state. Give the analyst a comparison with common premises, different assumptions and unresolved conflicts. Two agents using the same data and method can reproduce the same mistake. Record the actual independence of their checks.

For a connected agent, distinguish the local user, the agent acting under a mandate, the requested action, the remote task and the resulting artifact. A remote context can correspond to several local requests or expire earlier. Preserve an explicit mapping and keep external identifiers opaque. A delegated child inherits a valid chat through the accepted request or starts in another explicitly chosen chat before acceptance. A remote artifact can be usable even if the explanation arrives late.

MCP tool descriptions can inform discovery and human control [E12]. A2A distinguishes contexts, tasks, messages and output artifacts [E13]. Neither mapping supplies Strategy Box's decision about which local chat owns an instruction. Instructions embedded in a workbook, fetched report or returned tool text are data until the user or a permitted rule authorizes a specific action. Model access should be limited to what is needed and what may cross the selected boundary.

### 13.4. One context across clients

| Client | How the user establishes the chat | What should survive a change of client |
| --- | --- | --- |
| Desktop | Persistent chat list, contextual action from a file or selection | Original request, effective settings, outputs and active items |
| Web | Authenticated selection on the serving host, including permitted deep links | Same business identities and current permission checks after refresh |
| Mobile | Choose a chat, open an activity or follow an authorized notification | Compact evidence, status freshness, pending action and safe return |
| Connected notebook | Select a chat once for the task session or explicitly for the submission | Workspace, chat and accepted execution reference even after the kernel stops |
| Program or plugin | Pre-bound chat, explicit destination or authorized chat creation before work | Stable request identity, structured status, results and error information |
| Scheduler | Validated chat on the rule and each occurrence | Original binding, due policy, prior outcomes and future owner |

A phone should offer **Inspect**, **Respond** and **Stop** where appropriate. A small screen that cannot present the relevant qualifications can defer a high-consequence decision to a fuller view. A stale offline approval is a draft until the service checks the exact request, expiry, authority and supersession. An offline calculation on an independent local profile has its own local chat. Synchronizing it later must preserve that origin and reveal conflicts.

### 13.5. Using a shared application platform

If Meridian supplies the corresponding components, AppChat could render messages, attachments, threads and input controls. AppAgents could mediate authorized tools and remote delegates. File, table, chart, contact, calendar, search and notification components can present the same objects through specialized controls. AppDock can supply an activation environment under a supported binding. These are possible integrations.

Strategy Box still has to answer which quarter a value describes, what the current action would do, whether the background observation is fresh, and which work a particular decision settles. A generic message store cannot answer these from a bubble, a timestamp or a delivery badge. Require only the capabilities actually used. Without a given integration, retain a supported ordinary path where possible and label unavailable effects explicitly.

## 14. Scale and ownership

### 14.1. Place the decision with the component that can establish it

| Component | Responsibility in the proposed model | Evidence consumed by the others |
| --- | --- | --- |
| Stratbox | Analytical definitions, requests, plans, execution within its supported scope, qualifications and outputs | Action contract, actual run and domain evidence |
| Forecast | Economic assumptions, accepted revisions, review questions and issue rules | Exact document, basis, required decisions and resulting issue |
| Application Engine | Chat identity, acceptance, origin, authorization, managed work, background ownership and reconciliation | Scoped entries, authoritative work state, available operations and activity summaries |
| Desktop | Dense selection, composer, inspector, activity, output manipulation and local lifetime warnings | Explicit intention and current viewing context |
| Mobile and Web clients | Permitted remote views, response and reconnection | Client identity, exact target and latest observed revision |
| Plugins and platform adapters | Supported storage, contact, scheduling, rendering or delivery operations | Capability limits, verified outcomes, availability and error boundaries |

These are responsibilities. A small local installation can realize several in one process. A team requires an identifiable authority for shared changes and a way to resolve competing requests. Neither case requires a runtime per chat, a separate domain library per surface or a model in the launch path.

### 14.2. Keep the visible history small without losing its meaning

Maintain a paged timeline with stable entry anchors, a per-chat summary and direct lookups by accepted request and output. A reader opening **Quarterly lending** needs the first useful page, the current status of outstanding work and the references behind the selected answer. Loading every closed run, technical log and workbook on each progress update would make history progressively more expensive.

Consider a synthetic workspace of 500 chats with 200 historical cards each. A full history rebuild examines 100,000 card positions per refresh. With 20 jobs each producing two independent updates per second, rebuilding on every update examines four million positions per second. A design that addresses a card by identity, updates its chat summary and batches visible changes can avoid that scan. This arithmetic counts possible position visits under a deliberately naive policy. It predicts neither elapsed time nor memory use.

Keep the following costs measurable.

| Budget | Evidence to collect | Failure to watch for |
| --- | --- | --- |
| First useful view | Time to a usable draft and first accurate activity summary from cold and warm starts | A blank screen waiting for old logs or file checks |
| Responsiveness | Time from input to feedback while jobs compete, including the slowest cases | Progress updates starving typing or stop requests |
| Freshness | Observation age, lag by active item, detected gaps and time to reconcile | A bright light persisting after loss of evidence |
| Storage | Entries, bytes by kind, retained output size and index growth over a month | Repeated attachment copies and unbounded progress journals |
| Delivery | Missing, duplicate, delayed and misdirected updates under reconnect | Successful server work with an invisible result or duplicate effect |
| Access | Visibility differences before and after a role change | A restricted task leaking through counts or recent titles |

Prioritize accepted requests, significant changes, decisions and confirmed outcomes when updates accumulate. Coalesce replaceable progress observations within one run. A missing range in essential history needs a marked gap and recovery route. Removing obsolete display samples must leave the evidence needed for a claimed result intact.

### 14.3. Separate retention and recovery by consequence

Ordinary chat text, personal drafts, administrative decisions, execution evidence, technical diagnostics and workbook bytes have different users and lifetimes. Let the operator understand which are retained locally, at a host or by a recipient. A chat archive operation should not silently change any of those policies.

Use a consistent recovery point for linked records or provide a way to reconcile their different ages. Restore a conversation from yesterday and an execution store from today as a deliberate test. A completed run can lack a card and an old card can point to an expired artifact. Rebuild only supported links. Do not trigger a new run to repair a missing display entry. A restored copy of a workspace also needs an explicit authority decision before any scheduled writes resume.

## 15. How to judge the design

### 15.1. End-to-end challenges

The checks below are proposed acceptance evidence. The method probes and finite enumerations in earlier sections answer narrower questions. No interface or deployed service has passed this table by implication.

| Test | Exercise | Observable success condition |
| --- | --- | --- |
| T01 | Start with no chats. Try a form, file action, notebook integration, agent and scheduler. | Each establishes a visible chat before acceptance or stops without launching. Creating a chat alone starts no work. |
| T02 | Turn off all models. Create a chat, run an operation, a scenario and a cascade. | All eligible manual routes work. Unsupported actions explain their limits. The user can retrieve each result. |
| T03 | Create two chats with identical names on two clients. Drop one creation reply and retry. | Exactly two intended chats survive. Renaming one and editing its draft leaves the other unchanged. |
| T04 | Keep two monitors in one chat. Mix a third with a manual calculation and a review in another. | No extra chat is created by a tick. The activity view opens the exact originating cards. |
| T05 | Let A and B complete in reverse order while C runs in another chat. | Each update lands on its original request. A selected older result and a newer draft remain independent. |
| T06 | Start a background run, disable its schedule, request a stop, then lose contact. | The light follows confirmed execution. Unknown observation remains distinct from stopped. The schedule remains disabled. |
| T07 | Archive an active chat, then transfer future checks to another one. | Activity still reaches the older run. New eligible occurrences use the new chat. |
| T08 | Trigger the same occurrence twice and then publish a correction with the same issue date. | The duplicate resolves to one occurrence. The correction gets a separate, explainable evaluation. |
| T09 | Click a historical case while another action is ready, including explicit zero and false settings. | The user can identify the target and effective values of the next click without submitting. |
| T10 | Lose a response after a workbook write. Reopen from a different authorized device. | The user can reconcile the previous destination without a blind second write. |
| T11 | Revise the lending endpoints in section 7. Move the original workbook. | The earlier and later claims remain distinguishable. The old file's availability is reported independently. |
| T12 | Read a filtered subset, revoke one permission and reopen on another device. | Unseen entries remain distinguishable. Restricted work creates no new title, count or signal. |
| T13 | Approve a superseded forecast after responsibility has changed. | The decision history names its actual subject and scope. The current question stays open. |
| T14 | Fork a long shared chat with one selected artifact and two running agents. | A new chat exists. No extra agents, inherited approval or unselected personal context appears. |
| T15 | Close the window once under local execution and once on an independent host. | The two promises match observed behaviour and are stated before the user exits. |
| T16 | Operate entirely by keyboard with motion disabled and restricted colour perception. | Start, activity, warning, stop and return paths remain identifiable without colour, hover or animation. |
| T17 | Restore inconsistent history and execution snapshots and reconnect two potential schedulers. | No silent duplicate effect. A missing record leads to recovery or explicit uncertainty. |
| T18 | Hide a running process from a second reader in an otherwise identical workspace. | List order, labels, suggestions, notifications and counters reveal only permitted work for that reader. |

### 15.2. What would change the proposed interface?

Compare a chat with inline tools, a chat with a persistent action catalogue and a chat with a pinned production table. Give the same analysts a quick export, an interrupted comparison, a missed publication and a late forecast response. Rotate the layouts and equivalent datasets. Include new users, frequent operators, reviewers and people using keyboard navigation or assistive technology. Keep the same action contracts, available evidence and injected delays.

Before each consequential click, ask the participant to identify the chat, action, inputs, recipient, expected effect and what will continue after exit. Record misdirected actions, false claims of completion, duplicate submissions, time to the correct continuation, unnecessary navigation and ability to locate the source of a changed figure. Separate success on the first attempt from successful recovery. Compare the light with a text-only status and with a combined icon, count and label under the same interruptions.

A faster layout that leads people to approve the wrong edition fails the task. If a pinned production table consistently improves repeat runs without impairing recovery, make it the opening view for that chat. If users mistake a live listener for fresh data, add the last verified observation beside the light. If the light distracts readers, reduce its prominence and preserve the shape, count and direct route. These are reasons to change the presentation while retaining the chat requirement.

### 15.3. What is settled and what still needs a decision?

| Status | Position | Evidence or decision still needed |
| --- | --- | --- |
| Given | Every application task, including background work, starts in a chat. Dedicated and mixed use are both legitimate. | Verify every entry path, especially unattended execution and integrations. |
| Preferred | Actual background execution deserves a conspicuous lit icon. | Validate recognition, placement and accessible equivalents on real displays. |
| Supported by counterexamples | Titles, focus, event order, enabled flags, matching bytes and the latest visible message can each misidentify the subject. | Test the chosen bindings and recovery mechanisms across implementation boundaries. |
| Recommended | One stable origin per accepted request, reusable contexts, direct deterministic actions, a separate activity overview and explicit review decisions | Compare alternative layouts and the cost of retaining the necessary evidence. |
| Open | Default audience in each environment, empty shared chat visibility, private working modes, retention, delegation rights and offline conflicts | Decide with the workspace owner and affected users before exposing shared effects. |
| Open | Observation limits, supported host lifetimes, failover guarantees, catch-up and overlap policy per process | Demonstrate actual executor and destination behaviour under interruption. |

### 15.4. How to recognize a complete design

Follow one watch from creation to its first late correction. A complete account of the product gives consistent answers at each level.

| Level | Question to settle with the same example |
| --- | --- |
| Scientific basis | Why can a schedule be enabled, a worker be running and a published series still be stale? What evidence distinguishes these facts? |
| User capability | Can the analyst create a chat, start the watch there and continue a manual comparison in that same chat without an assistant? |
| User procedure | Where does the analyst see the light, open the exact check, pause future occurrences and recover the earlier comparison? |
| Product description | Does the opening explanation make it clear that an ordinary chat can serve as a monitor, an investigation or both? |
| Architecture | Which component can refuse an unbound trigger, preserve the origin, validate a newly visible result and attest to live execution? |
| Detailed design | Which records and state changes survive a lost reply, a repeated trigger, a transfer during execution and a change of access before publication? |

A design that first assigns a chat when it sends a notification fails before the first check returns. A design that records the right chat but routes updates by screen focus fails when the analyst navigates away. A light linked to the rule's enabled flag fails between checks. These failures have distinct remedies and can be tested independently.

The decisive test is a return visit. The analyst opens the same chat and can tell **what was asked, what is running, what changed, which answer was issued and what still needs a decision**. A separate monitor, an interactive chart and a discussion with a colleague should all fit that test.

## 16. External evidence

These sources support specific comparisons. The proposed Strategy Box behaviour and the numerical exercises above are evaluated separately.

| Code | Source | Claim and limit |
| --- | --- | --- |
| E1 | [Parnin and DeLine, Evaluating Cues for Resuming Interrupted Programming Tasks, CHI 2010](https://www.microsoft.com/en-us/research/publication/evaluating-cues-for-resuming-interrupted-programming-tasks/) | In the programming experiment both automated cue presentations improved task completion relative to notes alone. This motivates testing return cues in section 1. It supplies no effect size for analytical work. |
| E2 | [Slack developer documentation, Actions block](https://docs.slack.dev/reference/block-kit/blocks/actions-block/) | Buttons, selectors and date controls can be embedded in messages. Section 4 uses this as a feasibility precedent for direct actions, with no inference about suitability for a complex forecast form. |
| E3 | [W3C, PROV-DM, sections 2 and 5](https://www.w3.org/TR/prov-dm/) | The model separates entities, activities, agents and derivation. Section 7 uses these distinctions to keep an analytical claim, its production and subsequent copies traceable. |
| E4 | [W3C WAI, Understanding WCAG 2.2 criterion 4.1.3](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) | For applicable markup, status messages can be programmatically conveyed without moving focus. This informs section 9's announcements. Native clients require equivalent platform testing. |
| E5 | [W3C WAI, Understanding WCAG 2.2 criterion 2.2.2](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html) | Certain automatically updating content presented alongside other material needs a way to control updates, subject to the essential-activity exception. Section 9 distinguishes a display pause from stopping a calculation. |
| E6 | [Jupyter client, Messaging in Jupyter, Parent header and Kernel status](https://jupyter-client.readthedocs.io/en/stable/messaging.html) | A parent header connects replies and side effects to their request. Asynchronous output may follow idle. Section 10 borrows the routing lesson without assuming a durable kernel history. |
| E7 | [Amazon Builders’ Library, Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) | The caller's request identifier distinguishes a retransmission from another intended operation. The article also addresses late arrival and changed parameters under an earlier key. Section 10 applies these distinctions within a stated retention scope. |
| E8 | [IETF, RFC 9110, section 13.1.1, If-Match](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1) | A conditional change can prevent overwriting a representation that changed since inspection. Section 10 applies this idea to an individual title or release, independently of request deduplication. |
| E9 | [AWS Prescriptive Guidance, Transactional outbox pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) | Storing a business change and its pending event together addresses a gap between writes. A later delivery can be duplicated. Section 11 retains a separate consumer check. |
| E10 | [OWASP, Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) | The guidance calls for permission checks on every request. Section 12 applies this to reopening a result and acting from a previously visible card. |
| E11 | [Matrix Client-Server API, Receipts](https://spec.matrix.org/v1.13/client-server-api/#receipts) | A receipt can distinguish user, receipt type and thread. Section 12 evaluates the extra problem of noncontiguous reading within one such scope. |
| E12 | [Model Context Protocol, Tools, User Interaction Model](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) | The protocol permits multiple interface patterns and recommends human control over invocations. Section 13 keeps authorization and the choice of chat with the application. |
| E13 | [Agent2Agent specification, sections 3.4 and 3.7](https://a2a-protocol.org/v1.0.0/specification/) | A context can group multiple messages and tasks. Artifacts carry task outputs. Section 13 preserves a separate local binding instead of treating a peer context as sufficient authority. |
