# Universe selection and analysis in chat

**RESE-029 · 1 January 2027 · Strategy Box**

Desktop workspace, statistical discovery, calculations, charts and activity across chats

**Product direction.** Keep the list of chats on the left. Let an analyst open Universe alongside Explorer and Scenarios, choose a few series and send them to the conversation. Show each requested table, calculation or chart as a new message. Keep a visible sign of background work at the top even while the analyst is working in a different chat. The whole sequence should work with the assistant switched off.

**Research result.** The most consequential design choice is what the check mark beside a series means. In a small complete catalogue, an apparently natural translation of two checked rows into two filters returned four rows. Across all 511 nonempty selections of nine members, that translation enlarged **462**. A compact picker can preserve exact choices if it keeps the checked members separately from the search and assigns each delivered message its own analytical basis. This also lets an analyst calculate from an older message while preparing a different question.

A right-hand panel for tools is the leading layout to test. Its position, size and default visibility remain open. The study distinguishes product direction, observations of existing code, measured behaviour of a disposable prototype and recommendations for a future application. It introduces no new storage level, required file format, public method or commitment to a specific renderer.

## Contents

1. **One conversation** — follow an analyst from the first check mark to a chart and a background result.
2. **Where the controls belong** — compare layouts and fit the proposal to the current desktop.
3. **Exploring Universe** — give the folder a statistical view and keep selection compact.
4. **Exactly the series selected** — test filters, exact membership and stale replies.
5. **Messages with a stable meaning** — separate an unfinished choice from a result and its descendants.
6. **Calculations and graphs** — handle calendars, gaps, wide results and changes to a chart.
7. **Work across chats** — make the top indicator useful during activity, waiting and disconnection.
8. **Implementation evidence** — locate reusable behaviour and the gaps between present components.
9. **Prototype observations** — report measured layouts and interaction tests with their limits.
10. **Product decisions and acceptance** — identify a small first implementation and tests that can overturn the design.
11. **External evidence** — explain where interface guidance applies.

## 1. One conversation

A lending analyst wants a quick comparison of household and business disbursements. A release watcher is operating in **Releases**. Another watch belongs to **Budget**. Both may be left alone. All figures below are fictional, in billions of the same currency. Edition U1 is a convenient human label for this example.

| Action | The analyst sees | What remains available |
| --- | --- | --- |
| Choose **New chat** on the left | An empty conversation with a place to write and a direct way to select indicators | The two watches still appear in the top activity summary |
| Open **Universe** beside Explorer and Scenarios | The lending branch, a search field, a few relevant filters and checkboxes | The conversation stays in place |
| Check household disbursements, search for business and check business disbursements | **Selected 2 · 1 outside current filter** and a July–December period control | The first check survives the second search |
| Choose **Show in chat (2)** | Message 1 with a table of levels, dates, scale, edition and available actions | The selection remains editable for the next question |
| Choose **Month over month** on message 1 | Message 2 with percentages and a link back to message 1 | The levels in message 1 still have their original meaning |
| Choose **Chart** on message 2 | Message 3 with both growth series, dates, units and an exact-value alternative | **Chart** on message 1 would still draw the levels |
| Start **Check coverage** in Scenarios and switch to Budget | The top indicator includes the check while its execution is confirmed | Budget has its own draft and messages |
| Open the completed check from the top panel | The originating chat at the relevant card, with the finding nearby | The Budget draft survives the round trip |

### 1.1. What should fit in the conversation

This is a compact rendering of the last three columns of the first two answers. The common header reads **Disbursements · Country · monthly · July–December 2026 · U1**. The first message also identifies the currency. A period omitted from this illustration remains available in the answer.

| Message | Member | October | November | December |
| --- | --- | ---: | ---: | ---: |
| 1 · Level in billions | Households | 114 | 112 | 120 |
| 1 · Level in billions | Business | 96 | 103 | 108 |
| 2 · Monthly change in % | Households | +8.57 | −1.75 | +7.14 |
| 2 · Monthly change in % | Business | −2.04 | +7.29 | +4.85 |

In December household lending grew faster, even though its November change was negative. The analyst can see that reversal on the new chart, check **112 → 120** in the earlier table, copy the percentages and leave. Nothing in that sequence requires a prompt, a saved workbook or a new permanent indicator.

The most revealing variation is to change the picker to **North** before drawing the chart from message 2. A correct chart still says **Country**. If the chart silently moves north, the interface has broken its central promise even if the arithmetic is perfect.

### 1.2. The minimum visible vocabulary

Use **Chats** for subjects, **Tools** for ways to work, **Show in chat** for submitting the current choice, **Calculate** and **Chart** on the result, and **Activity** for work continuing elsewhere. A chat may contain several investigations. Asking the user to create a project, a case and a run before showing a table would put internal distinctions in the path of a simple question. Keep those distinctions available in details when they matter.

## 2. Where the controls belong

The left list answers *where am I working?* Explorer, Universe and Scenarios answer *what can I use here?* The centre answers *what did I get?* These questions persist at the same time. Switching a tool should leave both the selected chat and its position intact.

### 2.1. Four arrangements worth comparing

| Arrangement | Advantage | Cost during a repeated comparison | Assessment |
| --- | --- | --- | --- |
| Replace the chat list with the current tool on the left | Large centre and a familiar existing tool position | Returning to a different chat requires changing modes. Activity in another chat is harder to locate | Useful fallback when width is scarce |
| Keep two permanent columns on the left plus a separate inspector | Existing tools and chat names can coexist | A table competes with three fixed areas. There are two adjacent lists with different meanings | Avoid as the default |
| Open a full catalogue page or a modal wizard | Space for a dense table or a complex hierarchy | Comparing candidates against the last reply requires leaving or covering it | Offer for unusually wide discovery |
| Keep chats left, results central and one collapsible tool panel right | The analyst can change the next selection while reading the previous answer | The right side must accommodate inspection too. Narrow windows need an alternative | Leading desktop proposal |

The third area is a **single shared place**. Explorer, Universe and Scenarios are its primary peers. A result inspector can temporarily occupy it. Back returns to the previous tool, search position and draft. A full table may expand over the central area with a clear way back. Never charge the normal table for a second permanent inspector. Keep cascades, activity management, people and assignments reachable through appropriate additional entries or an overflow menu. Their exact grouping deserves testing with existing users.

A less disruptive comparison keeps today's tool controls close to their current position and opens the tool body on demand. Test this against the right panel with identical content, including a task where the analyst has to switch chats midway. Otherwise it is too easy to credit position for an improvement caused by a better picker.

### 2.2. Sizing and navigation

Reserve a thin top area across the workspace for identity, scope and activity. Keep a visible **New chat** action and a search over accessible conversations on the left. Show a short title, selection state and distinct cues for work and unread outcomes. An activity heartbeat should never reorder the list. A pinned subject can stay in place. Chat search filters this list alone.

Allocate width to the central table first. On a wide desktop, try approximately 220–250 logical pixels for chats and 320–360 for tools, with user adjustment. Collapse tools before the last usable comparison column disappears. Keep the active chat title, the current tool entry point and the top activity control accessible. At smaller widths show the chat list or tools as a temporary panel below the header. On confirmation, close the picker and return to the new message. Dismissal alone keeps the draft intact.

Determine the final thresholds from readable labels, text scaling, minimum usable columns and platform controls. The measurements in section 9 describe one rendering environment. A device name makes a poor width rule. Responsive navigation guidance supports testing several arrangements [E1].

### 2.3. Two ways to enter the same view

An analyst who starts in Explorer should be able to open the **Universe** folder and choose **Browse indicators**. An analyst who starts in the conversation should reach the same place from the Universe tab. In a fresh chat, show a direct **Choose indicators** action that opens this tool. In an existing chat let the analyst resume the last valid position in that workspace and chat.

If a user opens a folder without an active conversation, local navigation of already available descriptions can remain read-only. Where a new application request is required even for discovery, establish its chat before sending it. Before a submission, show the destination or offer **New chat**. Create a durable application origin as required at admission. Avoid littering the left list with empty conversations for every folder visit. Never silently send a selection to the most recently active shared audience.


## 3. Exploring Universe

### 3.1. A folder with a statistical view

Make Universe feel like a familiar place under the data root. A breadcrumb might read **Universe / Credit / Disbursements**. Back, search within the current branch, broaden the search and return to a previous location should behave as they do in a browser. An analyst can reach the same member through topic, source or a recognised alias. Keep one selected member even when it is found through two routes.

The folder names help people navigate. The economic identity comes from the permitted catalogue of harmonised material. A database partition, a file in a cache and a table of contributions cannot serve as the list of indicators. A hosted reader may have no path to a file at all. Explorer can still expose permitted file operations separately. Browsing indicators should work when the physical store changes.

In an empty space explain how to choose an available edition or open the relevant preparation scenario. If the catalogue is offline, identify the last usable edition and whether it may still be read. Distinguish an exhausted search of visible entries from a failed lookup or an unfinished page. A private entry must have no effect on suggestions, counts, spelling corrections, order or continuation offered to another audience.

### 3.2. A compact picker

| Area from top to bottom | Everyday content | Content reached on demand |
| --- | --- | --- |
| Location | Short breadcrumb, edition or as-of label | Change branch, inspect source or select another permitted edition |
| Find | One search field with a clear action | Recognised names, codes and aliases in supported languages, with a reason for a match |
| Narrow | Two useful filters for this branch and **More** with the number in effect | Frequency, source, currency, unit, adjustment, territory, category or coverage as applicable |
| Candidates | Checkbox, economic name and one short line of distinguishing terms | Definition, availability, revision, applicable methodology and permitted preview |
| Selection | **Selected 3 · 1 outside filter**, expandable list and individual removal | Reorder, review dimensions, deal with unavailable members or clear the choice |
| Submit | Period, destination and **Show in chat (3)** | Explicit range, common reference period or last observation per member |

In a monthly credit branch, try territory and **flow / stock** first. In a multi-frequency series list, frequency may matter more. Within a branch keep the positions stable as search terms change. When two candidates have the same visible name, surface the terms that distinguish them before the user checks either. For instance, **Country · monthly flow · billion** and **North · monthly flow · billion** work only while the currency, population and adjustment are unambiguous. Promote any further distinction needed. A shortened label with the distinguishing word cut off is a defect.

Search reduces candidates immediately when possible. Delay expensive readings until the user asks for an answer. One change to a filter should cause neither an analytical message nor a calculation. The batching rationale in [E2] is useful here. A cheap catalogue lookup and an economic calculation need different triggers.

### 3.3. Selection rules that should be visible

- **Reset filters** affects the candidate list. **Clear selection** removes checked members. Present the latter inside the expanded selection with a way to undo a local mistake.
- Changing the filter, page or sort order preserves checked members and their presentation order. Selecting a known alias twice does not double a series. A deliberate comparison of two vintages needs two labelled roles.
- **Outside filter** applies to an existing choice the current reader can still inspect. Loss of permission calls for revalidation and removal of protected details, including cached labels. Present only an allowed explanation.
- A search for a word is never a request to calculate over every matching series. Offer distinct actions for **this page**, **all matching members of this edition** and **whole reviewed table** only where supported. Show the extent and the reference edition. A limited page cannot establish an all-members count.
- An empty choice disables submission. If a necessary term remains undecided, ask the smallest useful question at the affected row. Allow a descriptive comparison of diverse series where meaningful. Gate each mathematical operation on its own requirements.
- A narrow screen may replace the expanding list with **Review 3**. The user must be able to inspect and remove the member outside the current search without reconstructing the previous filter.

### 3.4. Keyboard, touch and access to details

Use normal checkboxes with visible labels for a short selectable list. Moving focus to another result should leave the choice unchanged. Space toggles a focused checkbox. Give the details action its own accessible control. A composite listbox is a poor home for rows containing several interactive children [E3]. If a richer grid becomes necessary, test its keyboard model independently.

A real tab interface should expose the selected tab, focused tab and related panel. Where opening a tab incurs noticeable delay, let arrow keys move focus and use an explicit activation key [E4]. Announce the resulting count or a completed answer without interrupting typing or moving focus on every reply [E5]. Hover can show a short methodology note. A keyboard action and a tap must reach the same information. Expensive related-series analysis belongs behind a deliberate request.

## 4. Exactly the series selected

### 4.1. A counterexample using the current filter

Suppose the edition contains the following four members with all other terms fixed. Our analyst checks the two cells marked **Yes**.

| Measure | Country | North |
| --- | --- | --- |
| Household disbursements | **Yes** | No |
| Business disbursements | No | **Yes** |

The current `SliceQuery` accepts a collection of measures and a collection of entities. In `_filtered` a row passes both tests when its measure occurs in the first collection and its entity occurs in the second. Both collections here contain both possible values. All four members pass. With a sparse edition the same mistake can appear to work until a later edition fills a previously missing cell.

This is appropriate behaviour for **both measures in both territories**. It is unsafe to silently reinterpret **these two particular rows** that way. A second trap is that empty tuples impose no restriction on these dimensions. On a nine-member fixture the empty filter admitted all nine. A cleared picker must stop before issuing such a query.

### 4.2. Exhaustive small experiment

I extracted the current `SliceQuery` definition and `_filtered` function from the library revision in section 8, loaded them with their standard-library dependencies and supplied enumerated dictionaries with one accepted row per pair. I fixed all other conditions, passed no checkpoint and used the default projection. For each nonempty subset of three measures crossed with three entities, I compared the actual filter output with the requested set. This isolates predicate semantics. It exercises no database, catalogue permissions or I/O.

| Observation | Result |
| --- | ---: |
| Nonempty selections examined | 511 |
| Selections preserved by the two independent lists | 49 |
| Selections enlarged | 462 |
| Extra member occurrences summed across those requests | 1,296 |
| Selections preserved by grouping entities with identical requested measure sets | 511 |
| Largest number of disjoint groups in that construction | 3 |

In this complete fixture, the exact cases are the nonempty rectangles. There are seven nonempty subsets of measures and seven of entities, hence 49. The result says nothing about the frequency of these choices in real use. One legal two-row selection is already enough to justify preserving membership.

The following independent reproduction uses only the standard library. The loop substitutes direct set operations for the extracted predicate so the reader can check both the counts and the proposed decomposition.

```python
from itertools import combinations, product

grid = list(product("ABC", "xyz"))
exact = widened = surplus = max_groups = 0
for n in range(1, len(grid) + 1):
    for chosen in combinations(grid, n):
        wanted = set(chosen)
        measures, entities = map(set, zip(*chosen))
        flat = set(product(measures, entities))
        exact += flat == wanted
        widened += flat != wanted
        surplus += len(flat - wanted)
        groups = {}
        for e in entities:
            key = frozenset(m for m, j in wanted if j == e)
            groups.setdefault(key, []).append(e)
        parts = [set(product(ms, es)) for ms, es in groups.items()]
        assert set.union(*parts) == wanted
        assert sum(map(len, parts)) == n
        max_groups = max(max_groups, len(parts))
assert (exact, widened, surplus, max_groups) == (49, 462, 1296, 3)
```

### 4.3. A practical translation rule

Keep an ordered list of resolved members for the answer. Where a user deliberately requests a product of dimensions, preserve that intent too. Resolve an all-members request against the governing edition and keep track of the expected positions, including any without an observation.

1. Establish the permitted edition, audience, complete distinguishing dimensions, requested periods and outcomes. Separate a reported observation, a derived value and the contributions supporting it.
2. Use a single existing slice where its predicates express the intended membership exactly. Otherwise group entities with identical requested measure sets **only within identical remaining terms**. Each emitted group covers disjoint pairs. Carry the original display order separately since the query canonicalises the lists.
3. When measure and entity leave several currencies, perimeters or other distinctions unresolved, require an exact authorised restriction at the responsible reader. A pair alone is insufficient. Prefer a bounded exact-member request close to the store when many partitions or additional dimensions are needed. Never ship a broader, potentially restricted table to the desktop to discard the extras there.
4. Bind every page and group to the same admitted edition and basis. Keep distinct continuations per physical selection. On a stale continuation or an unavailable group, identify the incomplete answer. Do not repair it with pages from a newer edition.
5. Reconcile results with expected positions, evidence, conflicts and gaps. Multiple contributions can support a single value. A conflict calls for its stated policy. Counting or summing every returned row as a different indicator would corrupt the table.

This is a correctness fallback, with no claim that repeated scans are cheap. The observed read path can perform significant work before filtering. Compare grouped reads with a single exact request using realistic editions, access boundaries, page counts, bytes read and time to the first complete answer. A different physical implementation must preserve the same checked members.

### 4.4. When a previous search arrives last

Consider three searches issued before any reply, **A₁ → B₂ → A₃**. The last A may refer to a different edition, changed filters or simply a newer request. I enumerated all six completion orders and recorded the generation finally displayed. Each reply was considered eligible under one of three rules.

| Rule | Orders ending with an obsolete display |
| --- | ---: |
| Apply every reply | 4 of 6 |
| Apply replies whose text equals the current text | 3 of 6 |
| Apply only the current request generation in its original context | 0 of 6 |

The model assumes three successful replies and an unchanged destination after issue. It establishes a counterexample to text matching. For a real picker also bind the search to the view, workspace, participant, audience, catalogue edition, filters, order and continuation. Once the draft changes, older replies must lose their right to replace it. A failure of the current search should explain what failed. It cannot turn an older success into the current answer. This rule applies to browsing. An **accepted calculation** keeps its own destination even when the picker has moved on.


## 5. Messages with a stable meaning

### 5.1. Four different things the analyst can change

| Thing | Example | Lifetime and effect |
| --- | --- | --- |
| Browsing position | Credit, search for business, page 2 | Personal navigation state. It may change on every keystroke |
| Draft selection | A checked pair, an interval, an unfinished note | Personal to the participant, destination and draft. It may change before submission |
| Accepted question | Two resolved members of U1 for July–December, in this order | One intention with a recorded origin, terms, permitted effects and recovery conditions |
| Delivered answer | A table linked to that question, or a chart of that table | A dated analytical basis and an allowed presentation. Retention and present access determine what can be reopened |

The panel can reduce these distinctions to two short sentences. **Next table · 2 series · Lending** belongs near the button. **From message 2 · U1 · Country** belongs on the derived card. Show a short, unambiguous title in both places. If two chats have the same title, include their workspace or audience and enough context to tell them apart.

An accepted request captures its destination, case or purpose where applicable, input references, resolved members and order, edition, period rule, output, effective parameters and intended audience. An action on a message names that message's answer and revision as its basis. Keep presentation preferences, scroll positions and unfinished text out of those terms. These are responsibilities for existing components to distribute. A universal new message schema would be premature.

### 5.2. What earns another message

| Interaction | Observable effect |
| --- | --- |
| Search, check, uncheck, change a draft period | Update the tool only |
| Show a selection | Add one table answer to the chosen chat, or a clear account of what prevented delivery |
| Calculate, explicitly draw a chart, refit or refresh on a new edition | Add a separate answer with a return link to the precise input |
| Hover, switch colour, zoom, inspect methodology or expand the underlying table | Change the view. Preserve the analytical question |
| Copy visible values | Give brief feedback about what was copied. Preserve the conversation |
| Run a slow scenario | Show an acknowledged request and coalesced progress, then one substantive outcome linked to it |
| Receive a repeated notification about the same outcome | Reconcile the existing entry and preserve the reader's position |

For a quick direct action the result can carry its own compact request summary. Requiring a synthetic user speech bubble, a second acknowledgement and a third completion for every button press makes a long comparison hard to read. A pending action needs a visible place while its outcome is uncertain. Distinguish an input problem found before admission from a failure of work already accepted.

When a response disappears, look up the original intention before offering to send it again. A repeated delivery of the same accepted work cannot create a second result. An explicit **Run again** can. When two questions finish in reverse order, each names its own request and parent. A list index or the currently focused card cannot supply that association.

### 5.3. Reuse an answer without changing it

Offer **Use this selection** on a prior table. Restore its members, dates and edition to a draft after checking access. If the current draft has edits, let the user keep it or replace it knowingly. A later **Show** creates a sibling answer. **Use latest edition** should preview material membership, period and definition changes and produce a new answer with a reference to the old one.

Suppose the December household amount is later revised from 120 to 108 while November stays 112. The monthly change moves from **+7.14%** to **−3.57%**. Opening the earlier chart must never make that sign change silently. If only a retained summary survives, label its limits and offer a fresh calculation separately. A chart whose exact values have expired cannot claim that a new lookup reconstructs them.

A chat may keep an entry longer than its temporary analytical payload. Explain what survives closing the tab, application or host, and until when, before a user relies on it. A useful first choice is an ordinary temporary result with **Copy**, plus a separate deliberate action for saving or publishing where available. A chat message alone creates no Universe write, wiki delivery, shared file or permanent derived series.

### 5.4. Returning to the right place

Keep the visible message anchor, position within a wide table, draft text and picker state separately per chat and participant. With two windows, an unfinished edit belongs to its own draft until explicitly reconciled. A new background reply may follow the end of a conversation when the user is already there. While reading an earlier card, leave the viewport still and offer **New result**. Jumping straight to one result does not imply that intervening messages have been read.

A personal selection in a shared chat is still personal while it is a draft. Show the audience at submission. Check whether each proposed recipient may see the answer and evidence under the applicable policy. A user who can see a label may lack permission to calculate, share or copy its values. Recheck on reopening, changing audience or following a link. If shared delivery is unavailable, offer a clearly identified personal alternative where permitted.

## 6. Calculations and graphs

### 6.1. Keep common actions close to the answer

For a compatible monthly level table, show **Month over month**, **Chart**, **Copy** and **More**. Put absolute change, year over year and a small set of applicable alternatives in the latter. If a frequent action is unavailable, explain the missing condition where it would be used. Do not make the user browse a catalogue of every implemented procedure.

A form is useful when a choice materially changes meaning. For rates distinguish a difference in percentage points from percentage change. For a cumulative flow distinguish deriving the month's flow from comparing two cumulative amounts. For a stock, never infer quarterly output by adding end-of-month balances. For a share, make the denominator and perimeter clear. An operator with incomplete inputs should offer the smallest correction, such as selecting a denominator or agreeing on a frequency.

The same standard calculation should work on an admitted Universe series, an eligible temporary harmonised result and an equivalent library request. The desktop supplies choices and presents the answer. A notebook caller can receive the typed result directly. It should need neither a GUI session nor a separate implementation of the arithmetic.

### 6.2. The visible interval and the required history

For the July–December monthly growth table, the July row requires June. In U1 the June and July household values are 100 and 102. The first visible growth rate is **+2.00%**. Show the six requested months, identify June in the calculation details and obtain it only under the same applicable authority and basis. If the supporting month cannot be used, say so at the July position. A clipped table alone may be insufficient to calculate from.

I executed the extracted `_calendar_pairs` helper on ISO dates with a one-month lag, substituting a local exception class that preserved the failure text. The tests concern the calendar helper alone.

| Input | Observed helper behaviour | Implication for the interface |
| --- | --- | --- |
| 31 July and 31 August 2026 | One pair | The normal comparison is available |
| 31 August and 31 October 2026 | `calculation.selected_period_missing` | A missing September cannot turn August into October's monthly base |
| 7 and 31 August 2026 | `calculation.change_selection_invalid` | Resolve repeated monthly positions before calculating |
| 31 December 2026 and 31 January 2027 | One pair | The calendar can cross a year boundary |
| July alone | No pair | Ask for supporting history or mark that position unavailable |

The inspected change operation also has an adjacent-row path when no calendar lag is specified. The **Month over month** action must request calendar semantics explicitly. A strict operation may reject the entire supplied group on a gap. A product promising partial output needs an operation or bounded orchestration that can account for each expected position. Catching an exception and silently dropping a series is inadequate.

For the northern example, household disbursements are 25 in August, absent in September, 27 in October and 28 in November. September has no current value. October has no previous value. November is **+3.70%**. Show two distinct gaps on the calculated line. A second example with September zero and October two allows an absolute increase of two while ordinary percentage growth has a zero denominator. Missing, zero and an exact zero change need visibly different treatment.

### 6.3. One result, many members and the meaning of latest

For a request covering all reviewed lines in a release, the table is one chat answer. Present a compact summary, visible exceptions, a bounded preview and access to the full permitted result. For 47 expected members with 19 current amounts, account for the other 28 as well. Fewer than 19 monthly rates may be calculable. A missing base, conflict or inapplicable measure needs its own explanation.

**Latest release period** fixes one reference month for the whole table. A member whose last value is in October has a November gap in a November comparison. **Latest per series** may return October for that member and November for others. Print the dates beside those values. An empty future column alone does not establish a new release. For identical questions the single-member answer and its position in the wide table must agree, including units, basis and exceptions. A rank or a share may legitimately depend on other members.

The same result can serve an authorised downstream consumer choosing an interesting change for a notification. Supply members, periods, outputs, statuses, units and the scope of coverage. Leave editorial choice to that consumer. Avoid a special extraction routine per source and avoid a message per cell.

### 6.4. A chart and its source table

Build a chart from the referenced answer, keeping its identity, values, units, gaps, role labels, edition and revision. With comparable monthly values start with a time line and visible markers. Use a zero reference for changes where appropriate. Break a line across missing positions. Offer exact values, a text summary and a reachable table [E6]. A visually reduced line must still let the reader distinguish a genuine observation from a point drawn between observations.

For different units, start with aligned small charts or a table. Offer an explicit indexed comparison with a stated valid base if useful. Never align unrelated scales silently. For a very wide answer, ask which members to draw and disclose any displayed subset. Let the analyst inspect more without implying that the excluded members have disappeared from the parent table.

Zooming July–December down to September–November changes the view. A command **Calculate for visible dates** should preview September–November, name any earlier supporting period and post a new result on acceptance. Hiding one series while reading the chart should leave the membership of a later fit unchanged unless the analyst explicitly chooses the visible members.

A richer renderer such as AppRay in a compatible AppDock delivery can add interaction. A basic local renderer may show a static chart and a keyboard-readable table. A constrained client can expose the table and state that drawing is unavailable. The same values, gaps and revision must survive each route. The client must say what it could present.

### 6.5. How far the first version should go

A linear fit is a good test of whether the design can grow without becoming a modelling suite. Choose the response, explanatory series and estimation dates on the table. Show the effective sample, exclusions, constant policy, coefficients and R² on a new card. Distinguish fitted values from predictions conditional on supplied future inputs. Report an undefined statistic as such. Charting the fit should use the existing fit. Changing the estimation period is a separate action.

Seasonal adjustment needs an eligible series, supported method and execution environment, sufficient history and visible treatment of revisions and diagnostics. Offer it when those are established. A labelled X-13 request cannot quietly become a moving average. Neither regression nor seasonal adjustment is necessary to validate the first interaction. A personal inspection of fitted values should have no side effect on a collaborative forecast round.


## 7. Work across chats

### 7.1. Background is a way of running an action

A user may launch an ordinary operation, a scenario, a cascade or a continuing watch in any chat. A dedicated monitoring chat is convenient for some analysts. Others may keep a monthly check beside the table it explains. Both arrangements should use the same commands and the same top indicator. A separate administration view can help manage schedules without becoming the mandatory home of their results.

Before starting, tell the user what the executor can sustain. **Continue while I work elsewhere** can be as simple as leaving a local task running while another chat is open. **Continue after I close this application** requires an executor that has accepted that responsibility. Switching chats, closing a window, shutting down the local process and losing contact with a host are four different events.

### 7.2. The top indicator has a specific job

Reserve one stable place in the application header. Light the symbol when at least one authorised background item is confirmed active. Pair it with a count when the count is justified, a still shape and an accessible name. The indicator should remain reachable in Explorer, during chart inspection and when either sidebar collapses. The chat list can echo the signal against the relevant conversations. A filtered chat list cannot narrow the workspace total without an explicit change of scope.

| Adequate evidence for this workspace | Header treatment | What a click reveals |
| --- | --- | --- |
| No active work and complete information | Quiet icon, accessible description **No background work running** | Recent results and configured rules if relevant |
| One operating listener and a schedule waiting for tomorrow | Lit **1**, separate clock if useful | The live listener and the next planned check |
| A background scenario is queued behind the listener | Still **1**, waiting cue | The queued item, its chat and what it awaits |
| Both listener and scenario are running | Lit **2** | Two separately followable items and their origins |
| A stop request was sent while execution is still confirmed | Keep the supported count, mark **Stopping** | The affected occurrence and whether future checks continue |
| One running item and one expired observation | Lit **1** plus uncertainty | One confirmed, one unknown with last observation |
| No fresh evidence after disconnection | Unknown state, never a confident zero | Last supported state, time, coverage gap and reconnect option |
| Work finished with a failure requiring review | Attention cue independent of running state | The specific failure and any permitted recovery |

A clock, an unread badge and a request for a human decision carry different information. Avoid a row of competing alarms. The shortest useful treatment is a stable activity icon, the supported count and a distinct marker when attention or uncertainty also exists. Give the expanded panel text and group the reasons. Announce material changes without announcing each heartbeat. Animation is optional. The still presentation must communicate the same facts.

### 7.3. Count distinct work and return to it

A three-stage scenario leading to four files can be one item. Two independent watches using one source visit count twice. A link to either watch from a third chat adds zero. Internal retries, worker threads and progress messages also add zero. A separately managed recalculation can be another item. Count only items the user is allowed to know about. Where coverage is incomplete, report the confirmed scope instead of extrapolating from a page.

On opening the indicator, show **Running**, **Waiting**, **Needs attention** and **Recently finished** as relevant, grouped by origin. Identify the observation time and scope. A row can have several properties but contributes at most once to the activity total. Provide **Go to task** and an accessible route to its outcome. Keep stop, pause, skip next check and disable future checks separate from navigation. Describe remaining shared work before changing anything.

If a watch moves from Releases to Budget, a check accepted before the move keeps its original destination. Future checks may belong to Budget. Archiving the old chat should surface the implications for continuing work. When an origin can no longer be opened, preserve only the permitted status and recovery actions. Never deliver its private outcome to whichever chat is available.

A missed observation interval is itself meaningful. On reconnect, reconcile accepted requests and later outcomes. A successful current poll cannot prove continuous coverage during the outage. A sleeping schedule can display the next due time without implying that an executor is running now.

### 7.4. Which Windows states can support the count?

I ran the Windows background model and store definitions locally using four synthetic enabled process specifications. I left I idle, completed W with a warning, recorded an error for E and marked R running. I then marked R complete without a warning. No desktop service, scheduler or worker was launched.

| State of the fixture | `enabled_states()` | `active_states()` | Status explicitly running |
| --- | ---: | ---: | ---: |
| I idle, W warning, E error, R running | 4 | 3 | 1 |
| R finishes, other states unchanged | 4 | 2 | 0 |

The existing strip reads the first collection. The second includes warnings and errors. Both are useful collections for other purposes. Neither answers *how many tasks are executing now?* Even the last column lacks expiry and evidence of an operating remote listener. A new header needs a statement of current activity by the responsible executor, distinct from configuration and last outcome. This finding affects the meaning of the indicator before it affects its artwork.

## 8. Implementation evidence

### 8.1. What can be reused

Code observations refer to library revision `2368628fb132` and Windows revision `152986be30a2`. The inspected paths establish bounded behaviours. Target definitions, experiments and the proposed desktop layout have different evidential weight.

| Current component | Observed behaviour | Consequence for the design |
| --- | --- | --- |
| Windows `ModeRail` and shell body | A 96-unit rail offers Explorer, Scenarios, Cascades, Background, People and Assignments. A configured left panel, central scenario panel and right inspector are already separate | Reuse the tool grouping and collapsible presentation. A persistent chat list needs a deliberate allocation of left-side space |
| `CenterScenarioPanel.refresh` | Projects visible cases, adds selected notices from a recent window of 100 events and sorts them. The filter context uses mode and author | This path cannot establish a full per-conversation history, origin or workspace activity total on its own |
| `WorkspaceExplorerService` construction | Uses a mount and a workspace root | Keep an entry from the folder. Resolve economic entries through the permitted statistical catalogue |
| `ActiveBackgroundStrip.refresh` and `BackgroundProcessStore` | A chip can open a selected process. The displayed population uses enabled state | Keep direct access to an item. Separate the confirmed running total, attention and uncertainty |
| Desktop scenario coordinator `submit` | Raises a busy error for a second scenario on this path | Multiple chats alone cannot promise simultaneous execution. Offer explicit busy handling, admitted queuing or a capable executor |
| `Universe.slice`, `iter_slice` and `export_query` | Expose bounded reading, iteration and export. The read view checks the selected snapshot and ties continuation to the selection | Reuse verified reads. Add a way to resolve exact named members without relying on search text or page position |
| `SliceQuery` and `_filtered` | Sorts predicate values, applies independent conditions and checks whole interval bounds. The default projection is contributions | Keep presentation order, the analytical projection, evidence and required history explicit |
| `calculate_change` and `_calendar_pairs` | Support grouping and calendar comparison with explicit failure paths | Invoke the intended method and preserve the reason for an unavailable result |

A viable local first step can permit a chat switch during one running scenario and give an honest busy response to a second submission. Show **Queued** only after something has taken responsibility for that queue. A host capable of accepting concurrent work can allow it without changing where the result appears.

### 8.2. Implications for the target model

The existing target concepts cover much of the necessary behaviour. The following questions locate the remaining decisions. Identifiers refer to proposed functional definitions and make no claim of implementation.

| Area | Existing point of agreement | Additional question exposed by the workspace |
| --- | --- | --- |
| Harmonised editions and discovery, UE, UA and UM | Discover and read permitted material with a clear scope | Can the two entrances to Universe return to exactly the same branch and resolved members? |
| Statistical membership, YS | Preserve the expected members, positions and meaning of latest | Can a checked list survive filtering, pagination and translation into physical reads without adding combinations? |
| Origins and submissions, CO, AT and TM | Bind accepted work to its origin, including retries and transfers | Can the user see the next destination and the earlier parent simultaneously? |
| Temporary work and presentation, TL, TJ, CG and TO | Separate inspection from new analytical work and keep exact evidence available within the promised term | Can a chart of a result remain correct after the draft or edition changes? |
| Activity, BA and AC | Separate confirmed work, uncertainty and attention | Can a persistent header lead to the contributing item even when the visible chat list is filtered? |
| History and drafts, HV and DF | Recover reading position and identify the state of unfinished edits | What is personal to this draft, and what has already reached its audience? |

Record the observable answers first. Then decide how the catalogue, selection resolver, execution service and presentation components collaborate. The names of new classes, transport messages, table layouts and directory structures can wait for those choices.

### 8.3. Local, connected and small-screen use

Keep the same economic selection and parent relationship across capable clients. A local application can resolve a checked set and run a short calculation itself. A connected client identifies the host that accepted the work and qualifies the age of observations. If a reader sees the table from another device, the current host and permitted actions must remain identifiable. Opening the chat does not transfer execution to that device.

On a phone, prioritise finding a chat, seeing activity, reading one result and reaching exact values. A single-column selector can return to the conversation after confirmation. A supported Web connection and a managed Windows connection have separate capabilities. The latter alone provides no assurance of Android access. A responsive prototype establishes neither native client availability nor any particular hosting entitlement.


## 9. Prototype observations

### 9.1. A deliberately small trial

I built a disposable local browser prototype using nine fictional monthly series, two territories, stocks and flows, two display intervals, an earlier supporting month, two simulated watches and an eight-second coverage scenario. It starts with a levels table and a chart. The analyst can also begin with an empty chat. The primary controls use Russian labels. The interface contains no network or data-store integration. Reloading ends the session.

The trial deliberately limits a comparison to four series of the same kind to exercise a short explanation of an unavailable action. That limit and the blanket separation of stocks and flows belong to the demonstration. The intended product checks compatibility per action and supports wide results. The prototype calculates from fixed arrays and demonstrates the presentation of individual gaps. It does not implement a production partial-result service.

### 9.2. Space for a useful first answer

I exercised the document in a local offscreen Qt WebEngine view with a resizable frame. The table gives measured dimensions in CSS pixels, rounded to the nearest pixel. The initial conversation has two selected series, the source table and the levels chart. The candidate height is the scrollable list viewport with the selection details collapsed. The last column is the scroll distance available inside the conversation. Positive values mean that reading the complete thread requires scrolling.

| Viewport | Chat list | Centre | Tools | Candidate height | Conversation scroll |
| --- | ---: | ---: | --- | ---: | ---: |
| 1440 × 900 | 245 | 835 | 360 | 419 | 0 |
| 1366 × 768 | 232 | 792 | 342 | 294 | 0 |
| 1280 × 720 | 218 | 739 | 323 | 246 | 45 |
| 1100 × 700 | 210 | 567 | 323 | 226 | 65 |
| 1061 × 680 | 210 | 528 | 323 | 206 | 80 |
| 1024 × 640 | 215 | 809 | 370 overlay | 166 | 125 |
| 800 × 640 | Hidden | 800 | 370 overlay | 159 | 261 |
| 720 × 600 | Hidden | 720 | 370 overlay | 153 | 282 |
| 640 × 480 | Hidden | 640 | 370 overlay | 83 | 376 |
| 390 × 844 | Hidden | 390 | 370 overlay | 363 | 2 |
| 360 × 700 | Hidden | 360 | 342 overlay | 219 | 136 |
| 320 × 620 | Hidden | 320 | 304 overlay | 173 | 202 |

At 1366 × 768 an earlier arrangement required 167 pixels of conversation scrolling. Reducing the header, card spacing and initial chart height allowed both messages to fit in this fixture. At 640 × 480 an early submit button ended below the viewport. The revised button ends at 465 pixels with the top activity control still available. All twelve initial states kept the page within the viewport width and the bottom of **Show** inside the viewport. A wide data table can still scroll internally. Under an overlay the centre measurement is its underlying width, part of which is covered.

The weakest result is height. At 640 × 480 the 83-pixel list has room for fewer than two rows even at the 55-pixel minimum. At 1366 × 768 at most five complete minimum-height rows fit. The practical conclusion is to protect the candidate list and move occasional filters or selection review into a separate temporary view on short displays. Shrinking text further would sacrifice the distinguishing terms the analyst needs. The small default chart also merits a full-size inspection action.

### 9.3. What the interaction checks established

A scripted pass made **22 assertions** in the local document, including a real wait for the eight-second simulated scenario.

| Check group | Count | Example observation |
| --- | ---: | --- |
| Initial state, change, chart and return | 4 | The December household rate displayed +7.14 and the chart linked back to that calculated message |
| New draft, filter persistence, gap handling, mixed selection and zero base | 6 | A hidden checked member survived a search. October retained the missing-base explanation |
| Switch chats and restore the draft | 2 | The note and three-month interval returned to the correct chat |
| Pause, quiet state, scenario, late completion and activity navigation | 5 | The foreground chat kept its message count. The other chat received the result and could be reopened |
| Folder entry and narrow-screen operation | 5 | At 390 pixels the activity button remained above the open picker, opened its panel and the picker could still submit and close |

These checks cover a limited sequence in one engine. Geometry measurements are not a visual review or an accessibility audit. The test did not use a real Windows shell, host, Android device, user study, assistive technology or production catalogue. It does not establish performance, reliable persistence, stale-host detection or support for arbitrary languages and font sizes. The separate predicate, calendar and process-store experiments test components in isolation.

## 10. Product decisions and acceptance

### 10.1. The smallest coherent implementation

Start with one complete route. Create or resume a chat, open an authorised Universe edition through either entry, choose two exact members and a period, present a table, calculate monthly change, graph that result and return to the table. Include a second chat and an operation that can continue while the first chat is out of view. A user must be able to find its outcome from the header and recover the unfinished selection. Make the whole route possible using direct controls.

For the first test use available monthly series with a known source and one designed gap. Include a deliberately non-rectangular choice. A beautiful demonstration on two measures for the same territory would never expose the membership defect. Include a sleeping schedule and a completed warning alongside real running work for the same reason.

The first version can defer a full-screen catalogue, every advanced calculation, arbitrary dashboards, automatic highlights and persistent chart collections. Preserve the underlying distinctions now so that adding these later requires no change to the meaning of an existing message.

### 10.2. Acceptance situations

| Situation | Required observation |
| --- | --- |
| Open Universe through the folder and through the tab | The same permitted catalogue and current selection appear. Changing entrances alone cannot submit a second analytical request or post a message |
| Select one country series and a different northern series | Exactly two named members reach the result. Swapping their order affects presentation alone |
| Clear the selection and submit by keyboard | No unrestricted slice starts |
| Check a member, filter it out and move to another page | The selected count and individual removal remain available. Reset and clear behave differently |
| Search A, B and A again. Finish the first A last | Only the newest applicable reply controls the list |
| Change edition during a multi-page answer | The original basis is preserved or incompleteness is explicit. No silent mixture appears |
| Compare the same member alone and in an unchanged broader question | Value, method, unit, period, status and evidence agree |
| Calculate July–December with June available, September absent or a zero base | The first valid rate uses June. Each unavailable position gives its actual reason |
| Change the draft, then chart a previous rate table | The chart shows the previous rates, dates, edition and membership. Its return link reaches the precise table |
| Zoom a fit, then request a new fit for the visible dates | Zoom alone preserves the fit. The explicit request produces a separate answer naming the changed sample |
| Submit twice because acknowledgement was lost | Recover the original undertaking where supported. Otherwise expose uncertainty before another consequential action |
| Run a scenario, switch chats and receive a late error | The active draft stays untouched. The header leads to the correct originating item and its error |
| Disable tomorrow's schedule while a current occurrence runs | The current occurrence remains visible until its own state changes |
| Lose contact with one executor while another is active | Confirmed activity and uncertainty coexist. Reconnection preserves any gap |
| Withdraw access or add a protected member | Visible counts, ordering, messages and previews respect current access. Protected existence cannot influence an unauthorised display |
| Increase text size, remove the mouse and shrink the window | The user can distinguish the members, inspect checked rows, submit, reach exact values and return from activity |

### 10.3. What should still be decided by observation

Compare two usable variants, the right-hand panel and an on-demand tool area closer to the current controls. Alternate their order across participants. Use equivalent unfamiliar series and include a switch to an unrelated chat during selection. Ask analysts to explain which series the next button will use, which table a chart came from and what the lit symbol counts. Capture wrong series, wrong destinations, accidental submissions, missed background outcomes, successful returns, elapsed time and panel changes.

A wrong economic scope, misdirected result or misleading activity signal warrants investigation before optimising speed. If the persistent panel forces frequent horizontal movement, prefer an on-demand default at that width. If users frequently reopen it just to verify the previous answer, first improve the answer's own labels. If they repeatedly mistake checked members for the source of a previous chart, make the parent and draft distinctions visible before adding more tools.

The durable decision is simple. **The picker prepares the next question. A message explains the answer already obtained. The top indicator leads back to work that still needs following.** The three should remain understandable even when each concerns a different set of data.

## 11. External evidence

These sources inform specific interface decisions. The statistical selection rules and the experimental findings above come from the stated examples and code checks.

| Reference | Application and limit |
| --- | --- |
| E1 · [Microsoft, NavigationView](https://learn.microsoft.com/en-us/windows/apps/develop/ui/controls/navigationview) | Adaptive navigation supports considering multiple pane states. It supplies no proof that a right-hand tool panel is optimal for analysts |
| E2 · [Microsoft, Apply all slicers and Clear all slicers in Power BI](https://learn.microsoft.com/en-us/power-bi/create-reports/buttons-apply-all-clear-all-slicers) | Batching filter decisions can avoid repeated expensive queries. Strategy Box can still update inexpensive discovery results as users type |
| E3 · [W3C, Listbox pattern](https://www.w3.org/WAI/ARIA/apg/patterns/listbox/) | The listbox interaction model has limitations for controls inside options. Section 3 proposes labelled checkboxes with a separate detail action |
| E4 · [W3C, Tabs pattern](https://www.w3.org/WAI/ARIA/apg/patterns/tabs/) | Focus and activation can be separated when loading a panel takes noticeable time. Native controls need equivalent tested interaction |
| E5 · [W3C, Understanding status messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) | Status changes can be communicated without taking focus. Activity also needs a persistent, inspectable explanation |
| E6 · [W3C, Complex images](https://www.w3.org/WAI/tutorials/images/complex/) | Short identification and a more detailed equivalent help readers inspect charts. The analytical application must additionally preserve exact values, units, edition and gaps |
