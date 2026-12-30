# A single home for methodology statements

**RESE-026 · Strategy Box · 31 December 2026 · Economic meaning, contextual help, Universe, wiki and portable source delivery**

**Recommendation for review.** Keep all Stratbox explanations in `src/stratbox/methodology/`. Give each statement one file such as `2025-01-000101-R2-model-fit.txt`. Start the filename with the month the formulation entered use, then give its six-digit ID and a short English subject in sentence case. Its body contains just the words the analyst sees. Group files under numbered headings for common methods, registries and domains. Code binds the ID at the decision that makes the explanation true. A reader needs only **Why?** beside the result.

**Local findings.** A stable subject name can serve successive rules. Keep a distinct ID for each meaning. Selecting by observation month gave two wrong answers in four deliberately difficult cases. Binding to the actual treatment got all four right. Moving 18 statements preserved the tested explanations and workbook uses. The notebook selector retained all 18 and their inventory. The assessed Python build omitted the inventory until given a targeted inclusion rule. The reader, dated layout and interactions are proposals. No installed product behaviour has been changed.

## Contents

1. **One question at the point of use** — follow an explanation from a result back to its author.
2. **The boundaries of the collection** — decide what belongs together and what stays with the calculation.
3. **Choosing the directory layout** — compare grouped topics and individual files and the cost of finding, editing and checking a statement.
4. **Writing and finding a sentence** — see the author workflow, dated names and earlier meanings.
5. **How to prevent drift** — separate runtime lookup, repository checks and independent evidence of loss.
6. **Choosing the right statement in code** — test what the numerical result and its history can establish.
7. **A chart and two regressions** — follow the same series through a change, a forecast and a later check.
8. **Reopening Universe and wiki** — preserve the exact contributors, blanks and destinations that matter.
9. **What survives transfer** — test the delivered package, build rules and several kinds of identity.
10. **Reproducing the failures** — run a small independent check and compare the eight acceptance cases.
11. **Implications for design** — separate established constraints from choices still open to review.
12. **External evidence** — identify the language, packaging and statistical claims supported by each source.

## 1. One question at the point of use

### 1.1 Why is August blank?

An economist selects a monthly volume, chooses **Change from previous month**, then opens the August point. This is the proposed first encounter with the feature.

| Item | July | August |
|---|---:|---:|
| Y · new lending, millions | 23 | 27 |
| Change from previous month | +9.52% | +17.39% |

> **August · +17.39%**
>
> Compared with July, 23 million. August was 27 million, up 4 million.
>
> Compare with the preceding calendar month. Leave the change blank if that month is missing.

The full selection includes June at 21. Remove July from the underlying selection. The August detail becomes **Change unavailable · July is missing**. The same comparison rule still applies. A figure of +28.57% would answer a different question about June. Section 6 shows both outcomes in the library.

Only the last two sentences are reusable methodology. The selected dates, amounts, unit, reason and answer come from the result. The application can show the short explanation on hover, focus or tap. **Why?** opens its evidence. Put the optional reference under details so a reader can report a problem. The ordinary flow needs no lookup key, file path, storage vocabulary or manual calculation.

### 1.2 What happens when a colleague corrects the explanation?

| Person | Short action | What must follow |
|---|---|---|
| A · Author | Open the methodology folder, search for “preceding calendar month”, inspect related statements and correct the sentence. | One authoritative change. An edit that preserves meaning leaves the ID and list alone. |
| D · Developer | Link the condition to the existing calendar comparison. Select the actual reason from its outcome. | A missing July still has an explanation. The adjacent-observation calculation never inherits the calendar claim. |
| R · Reader | Select the point, open **Why?** or copy the chart with its caption. | The period, unit, comparison and gap remain understandable outside the application. |
| P · Publisher | Build a particular book using its final selection. | Its own printed explanations and locations travel with it. An earlier issue retains its own wording. |

A correction to an inaccurate description merits checking already issued interpretations. A change to which observations qualify requires a separate scientific review and possibly recalculation. A promising design lets an author fix a typo without silently changing either the arithmetic or the account of an earlier issue.

## 2. The boundaries of the collection

### 2.1 One place for words, many places that can make them true

The owner requires a single home in the repository, plain editable text, stable ID references from across Stratbox, automatic collection and a complete account in each relevant book. The design also considers the preference for one file per statement, a leading year and month, a plain numeric ID, a short hyphenated English subject in sentence case and access to earlier formulations. The definition of the month and the choice of carrier below are engineering proposals.

**Proposed starting layout.** The discussion abbreviates IDs to the final three digits. Filenames, code references and the inventory always use all six. Create only populated topics. The paths in this table describe a possible collection. They do not designate shipped files.

| Key | Path below `src/stratbox/methodology/` | Question that takes a colleague there |
|---|---|---|
| L0 | `methodology.ids` | Which identifiers should be present? |
| L1 | `01-Core/01-Periods/2025-01-000002-Period-end-balance.txt` | How is a closing balance selected? |
| L2 | `01-Core/02-Regression/2025-01-000101-R2-model-fit.txt` | What does R² measure? |
| L3 | `02-Registries/01-Geography/2025-01-000007-Location-of-reporting-office.txt` | Which location determines the territory? |
| L4 | `03-Domains/01-Offices/2025-01-000009-Offices-included-in-count.txt` | Which establishments enter the count? |
| L5 | `03-Domains/01-Offices/2026-07-000107-Offices-included-in-count.txt` | How did the definition change? |

The first folder groups statements by responsibility. `01-Core` covers reusable analytical conventions regardless of where the function lives. `02-Registries` explains distinctions a reader needs when using reference data. The entities, lookups, revisions and crosswalks stay with their existing owners. `03-Domains` contains subject-specific rules. Give a topic a publisher prefix where ambiguity warrants it. The two-digit folder numbers order the menu locally. They have no meaning in code. The optional second level groups related statements. Create no empty categories.

**Placement test.** Ask who should receive the next clarification. If corporate and household balances share one closing convention, put that sentence in periods. If one sector allows a specific substitute observation, bind the exception at the decision that authorises it. When an exception contradicts the general statement, select a qualified replacement or restrict the general one. Printing both claims unqualified leaves the reader to resolve a contradiction.

A point-in-time headcount and an annual mean can have the same unit and territory. A January reading alone cannot establish the published annual average. A helpful explanation might say “The average uses the population over the year.” The answer “Annual average unavailable for this release” requires evidence about that release. A statement about coverage must never manufacture an observation.

### 2.2 What changes relative to RESE-024?

| Key | Retain | Change for a single home |
|---|---|---|
| C1 · Text | UTF-8, stable six-digit references and one or two sentences | Use a month, six digits and a readable subject in the filename. The single directory already identifies this collection. Keep grouped TOML as the tested alternative. |
| C2 · Binding | The declaration or selected branch knows when to use a statement. | A code move has no effect on the text path. Folder membership never selects a sentence. |
| C3 · Inventory | A generated, sorted ID-only list and comparison with previously accepted IDs | Keep the sole list beside the topics. Read only this root during use. Look elsewhere solely to detect misplaced files. |
| C4 · Delivery | Validate the actual receiving copy, including the words. | Drop pre-collection from external folders, subtraction of already transported pairs, generation of a catch-up TOML file and collision handling for that staging file. |
| C5 · Time | The code selects applicability. | Earlier meanings remain addressable. A new meaning with the same label gets a new ID. The month helps browsing. |
| C6 · Results | Resolve the applicable subset and every use. Preserve historical output. | Apply the same selection to an ephemeral chart or regression card. A workbook is optional. |

The distinction developed in RESE-023 remains useful. The person writing a mathematical rule knows its scope. The person maintaining a sentence needs a reliable place to find it. A reference connects these tasks. A publisher's annex remains source evidence. A reviewer's comment, an analyst's forecast rationale and an explanation of a standard calculation have different audiences and lifetimes.

### 2.3 What exists today?

The following observations refer to Stratbox `baa24c1c20b15e7c6990bfcee7adaa073d28c488` and Strategy Box Windows `152986be30a2e0afdf4ad2732f2b3705bcb81e36`. The applicable source, tests and packaging files were unchanged on recheck at `24cde1d271291f81412ce1c15285eb47d047d8ae`. The library identified itself as `26.1229.1437`. The examined Stratbox tree contained 6,201 tracked paths, including 2,036 under `src/stratbox/`. No tracked file matched the proposed statement, topic or inventory names. There is no migration of a deployed 18-statement collection to perform. Those statements belong to the experiment.

| Key | Existing mechanism inspected | Reuse and remaining gap |
|---|---|---|
| O1 | `domains/lifecycle.py` builds rule references using declaration and command information. `shared/data/indicator.py` defines a `Sheet` with metric, unit, targets and period rule. | Keep these typed owners. A rule reference and a prose reference answer different questions. |
| O2 | `shared/data/period_conversion.py` appends a conversion to series lineage. Regional period derivation retains method, inputs, missing dates and status. | Resolve the chosen method from that evidence when available. Prevent loss when projecting a single cell. |
| O3 | `sdk/space/universe.py` distinguishes facts, observations, conflicts, slices and evidence. | Present a scoped explanation against a selected edition. The application still needs the resolver. |
| O4 | Regional and national Excel writers validate their projected layouts. | A new sheet requires a coordinated writer and verifier change. |
| O5 | The Windows `ForecastTableModel.data` tooltip uses the origin and optional rule ID. An absent cell returns before the tooltip branch. | That path cannot explain a planned blank today. Supply an explanation for a position independently of cell presence. Keep text resolution outside Qt. |

The maintained scientific treatment already distinguishes statement identity, selected treatment and exact workbook placement. Its examples show why matching counts and a correct display can both mislead. The proposed quarterly increment in WHAT and HOW additionally protects withheld values and requires a fixed selection, unit and qualification. Resolve help against that completed answer, including a permitted refusal reason. Never echo withheld input in a message. The current quarterly workflow and the proposed direct calculation have different guarantees. The maintained discussion of information cutoffs also distinguishes the date measured, the applicable definition, the release and the time of use. Section 4.3 tests the consequence for dated files. This study proposes a location and a delivery mechanism. It changes neither calculation contract.

## 3. Choosing the directory layout

### 3.1 Four ways to organise the same sentences

A single file is a strong baseline. Opening it gives the reader the entire vocabulary and TOML itself checks for repeated keys. The cost appears when independent authors edit different subjects, or when an economist wants neighbouring definitions without browsing the full collection.

| Key | Arrangement under the same root | Finding and editing | Correctness, reuse and change |
|---|---|---|---|
| A | One `methodology-all.toml` | One file to open. Finding a topic among thousands of lines depends on knowing its words. | One duplicate check. All edits touch the same file. Group order matters more as it grows. |
| B | Flat named topics | One choice by topic. The best small alternative when only a few subjects exist. | Independent edits and one folder search. The filename list grows with every subject. |
| C | One level, `common/`, `calculations/`, `references/`, `domains/` | Small menus when subjects divide evenly. A period conversion could plausibly fit either of the first two. | Separating common rules from calculations introduces a placement choice even for a shared formula. |
| D | A shallow mirror, `core/`, `registries/`, `domains/`, optionally `domains/<publisher>/` | A familiar route for someone who knows the area. A search from the root works for everyone. | Reuse a single cross-domain rule. A strict copy of Python modules would tie navigation to refactoring. |

**First comparison.** D supplies familiar headings. B has the fewest choices for a small collection of grouped files. A separate question is whether a topic should be a file or a folder of individually named statements. Section 3.4 tests both at the same scale.

### 3.2 A reason to mirror only the first level

I enumerated `sheets_for("ru-macro", frequency)` for monthly, quarterly and annual outputs. The plans contained 92, 90 and 91 entries respectively, spanning 93 distinct metrics. Grouping by `Sheet.rule` and the publisher prefixes of its targets gave the following counts.

| Rule | Plan entries | Distinct metrics | Target families |
|---|---:|---:|---|
| `end` | 219 | 73 | CBR 171, FNS 45, Rosstat 3 |
| `sum` | 51 | 17 | CBR 51 |
| `ratio` | 2 | 2 | Rosstat 2 |
| `year_to_date` | 1 | 1 | Rosstat 1 |

A definition in each of three publisher folders would create three places to maintain one shared closing convention. In a deliberate copy test the same ID in three folders failed collection. With three valid IDs the collector accepted all three. Editing one left two stale copies. That is a human ownership error. No uniqueness check alone can discover it.

These are **plan entries**, including monthly declarations. They establish opportunities to share wording, not 219 executed aggregations or 219 uses of one balance sentence. For instance, an end-of-period rate and a balance can both select `end`. A shared statement about the observation date can apply to both. A sentence calling the number a balance needs the stock condition too. A monthly input can be direct even when quarterly construction uses a sum.

### 3.3 Measured work versus reader effort

Two synthetic collections held 18 entries in four topics and 2,400 entries in 120 topics. Each arrangement held the same pairs within a size. Layout D deliberately used the optional publisher level in this comparison. The proposed shallower four-topic copy was also tested separately for delivery in section 9.

Times below are **median milliseconds** across 21 warm runs after a warm-up, CPython 3.12.16 on local Linux temporary storage. A search enumerated every TOML file and returned matching paths, with no index. The edit read the known file, replaced a unique term, wrote and parsed it, then restored the original bytes. Full collection included enumeration, parsing, flat value checks, duplicate detection and sorted list comparison. Duplicate time ends at rejection.

| Trial | Files | Largest directory, entries | Word search | ID search | Edit and restore | Full collection | Duplicate |
|---|---:|---:|---:|---:|---:|---:|---:|
| A · 18 | 1 | 2 | 0.028 | 0.028 | 0.208 | 0.261 | 0.221 |
| B · 18 | 4 | 5 | 0.078 | 0.061 | 0.090 | 0.319 | 0.244 |
| C · 18 | 4 | 5 | 0.105 | 0.103 | 0.086 | 0.309 | 0.367 |
| D · 18 | 4 | 4 | 0.130 | 0.130 | 0.113 | 0.388 | 0.367 |
| A · 2,400 | 1 | 2 | 0.376 | 0.309 | 28.769 | 30.776 | 28.493 |
| B · 2,400 | 120 | 121 | 2.279 | 2.307 | 0.259 | 35.596 | 35.368 |
| C · 2,400 | 120 | 30 | 2.491 | 2.401 | 0.262 | 36.307 | 36.693 |
| D · 2,400 | 120 | 60 | 5.521 | 2.512 | 0.267 | 35.283 | 36.053 |

**Reproduction.** For the small collection use the six regression lines below and the twelve meanings in section 10. Search for `R²` or `000101 =`. For the larger collection, cycle periods, geography, offices and regression 30 times, adding the cycle number to the topic. Use 20 consecutive IDs per file starting at 1. Use `Use the closing observation for item 000001. An earlier value is unsuitable.` with the corresponding six digits each time, double quotes, one space around `=` and LF. Assign periods and regression to core in D and spread the 30 office files cyclically over ten publishers. In C use a different section for each topic. Combine in generation order for A. Search for `item 002400` or `002400 =`. Prefix the search term with X for the edit. For duplicate detection append the first assignment of the lexically first path to the last file. The edited large file was 211,200 bytes in A and 1,760 bytes in B–D. Exact times depend on the machine, path order and cache.

A separate loop retrieved one fixed ID 10,000 times from the validated in-memory mapping in 0.45–0.58 ms across these cases, including list construction. That is a lookup microbenchmark. It excludes permission checks, selection, layout and display.

| Task from the open root | A | B | C | D |
|---|---|---|---|---|
| Browse to a known topic, counting directory and file opens | 1 | 1 | 2 | 2, or 3 for a nested publisher |
| Search by word or ID with topic filter already set | 1 search + 1 hit | Same | Same | Same |
| Correct a known line | 1 edit + 1 save | Same | Same | Same |
| Discover a duplicate across the proposed collection | 1 validation | Same | Same | Same |

These are counted operations in a prescribed route. They do not measure where people hesitate. Opening a file can still leave hundreds of lines to scan. The difference between 35 and 37 ms on a warm local tree is a weak basis for choosing headings.

### 3.4 One file for one statement

The individual-file trial retained D's broad headings, numbered the directories and made each topic a folder. Each name began with `2025-01`, followed by the same six-digit key and a hyphenated label. I tested a sentence alone in TXT and a single `text = "…"` assignment in TOML. Both avoided copying the key into the body. The inventory remained separate. Under the grouped convention a TOML key still carries the ID. Choose one convention for the active collection. Accepting both would restore two ways to author the same definition.

| Trial | Largest directory | Word search, ms | ID by filename, ms | Edit, ms | Full collection, ms | Duplicate, ms |
|---|---:|---:|---:|---:|---:|---:|
| TXT · 18 | 7 | 0.442 | 0.188 | 0.021 | 0.563 | 0.684 |
| TOML · 18 | 7 | 0.437 | 0.183 | 0.038 | 0.889 | 0.475 |
| TXT · 2,400 | 60 | 44.278 | 27.642 | 0.021 | 51.932 | 53.348 |
| TOML · 2,400 | 60 | 49.364 | 21.855 | 0.051 | 79.536 | 84.869 |

The small test used the names in section 10.2. The large text and TOML file tests used the same date-first naming rule. The large case used the same 120 topics and 20 statements per topic. Use `Closing-item-000001` and successive numbers as labels in the stress test only. ID lookup here enumerated and sorted paths and compared the six characters immediately after the month and its separator. Text lookup read the files. The large test edited a file of 77 bytes in TXT or 86 bytes in TOML. For the duplicate, copy the first file into the last directory. The TXT reader checked the full name and contents. The individual TOML control extracted the six digits and checked the one-field table. These are different implementations. Their small timing differences give no reliable parser ranking.

**The price is paid per file.** I also compressed just the collection and its inventory with Python ZIP deflation, extracted into a new empty directory and checked the whole mapping. The control put the same statements into one TOML file per topic, grouped by the same numbered area. For this ZIP control, use `methodology-` followed by the lowercase numbered topic name and `.toml`, with assignments sorted by key and a blank line before keys 005, 103 and 105 if present. Medians use seven trials after one warm-up.

| Layout | ZIP bytes | Extract, ms | Extract and validate, ms |
|---|---:|---:|---:|
| 18 statements in 4 topics | 1,540 | 0.37 | 0.95 |
| 18 dated text files | 4,773 | 1.18 | 1.77 |
| 2,400 statements in 120 topics | 46,274 | 9.49 | 50.32 |
| 2,400 dated text files | 664,113 | 127.05 | 192.65 |

**Decision.** Prefer individual TXT files here. A colleague can pick a subject, ID or earlier month directly in a repository or file picker, edit one sentence without quoting rules and review a move or correction on its own. A name search followed by an open still takes two actions. Direct browsing takes up to three opens. Reading all six neighbouring sentences separately costs six opens in a basic viewer. Opening their grouped topic costs one. A folder search with previews or an on-demand list can recover that reading convenience.

The choice would change if ordinary sessions read thousands of files across a slow share, or if authors routinely need the entire topic in front of them. At a hypothetical extra 1 ms per serial file open alone, 2,400 files instead of 120 add 2.28 seconds. This is a sensitivity calculation. No network volume was measured. Time the first real help request and cold extraction on the intended medium before expanding. If this cost interferes with daily use, prefer grouped TOML using the same binding and inventory rules. Do not begin with a second generated text store.

**Growth rule.** Add a topic when people repeatedly open the wrong family or need unwieldy prefixes. Split a crowded subject by the distinction people recognise, for example balances and turnover. Keep one or two navigation levels. Avoid moving a topic whenever the implementation moves. A useful countertrial would give unfamiliar readers the same six tasks in both arrangements — find by word, find by ID, compare adjacent definitions, edit, move and recover earlier wording. Reverse the order for half the readers. Compare first correct file, wrong edits, completion time and requests for help. No participant trial was run.

## 4. Writing and finding a sentence

### 4.1 A filename that does real work

Open `01-Core/02-Regression/2025-01-000101-R2-model-fit.txt`. Here is its entire content.

```text
R² gives the share of variation in the outcome explained on the fitting sample. Forecast accuracy needs a separate check.
```

Keep the same filename for a spelling correction. No repeated key, title, quotes, tags, condition, date field or front matter appears in the body. A reader who knows only the words can search the folder. A developer sees the ID in the path. Code compares that ID exactly. A change to a topic number or a descriptive label leaves the binding intact. On a case-insensitive filesystem, use a temporary name for a case-only rename and check the recorded spelling in the final tree.

| Part | Proposed convention | Role |
|---|---|---|
| Month | `YYYY-MM` at the very start of the filename, Gregorian year 0001–9999 and month 01–12 | First month this meaning is in use in the collection. See section 4.3. |
| Identifier | `000001` through `999999`, exactly six ASCII digits kept as a string | Unique across active and retained definitions. Preserve leading zeros. |
| English name | A short English phrase in sentence case, normally two to five words joined by hyphens | A colleague should recognise the subject from the filename alone. Keep it when only the applicable definition changes. |
| Body | One nonempty UTF-8 line, preferably one or two plain sentences, ordinary final newline allowed | Display the original characters. Review length and inseparable qualifications together. |

**Name the question the reader can recognise.** In `YYYY-MM-NNNNNN-Subject-in-words.txt` the English phrase is required. Capitalise the first letter of the English name after the ID. Keep subsequent words lowercase. Prefer full words when an acronym would otherwise lose its conventional spelling. Separate the parts and the words with single hyphens. The directory identifies the collection and the binding field identifies the reference in code. Neither needs a repeated letter prefix. The file extension stays lowercase. Prefer the measure and the distinction that matters. An abbreviation can help search when paired with its meaning. Generic labels such as `Rule-description` still fail the editorial test even if they pass a syntax check.

| Filename | What a reader can identify before opening it |
|---|---|
| `2025-01-000005-Change-from-previous-month.txt` | The calendar comparator |
| `2025-01-000006-Zero-base-for-growth.txt` | Why a growth rate can be undefined |
| `2025-01-000101-R2-model-fit.txt` | The statistic and its purpose |
| `2025-01-000103-Mean-absolute-error.txt` | The particular error measure |
| `2025-01-000104-Root-mean-square-error.txt` | The other error measure |

**What sorting buys.** Within a topic, ordinary ascending filename order puts the earliest formulation month first. Filter on the subject to see its successive formulations in that order. The middle six digits identify one of them across all folders. Search by name for discovery and compare the parsed ID for an exact match. A month shared by two formulations gives no precedence between them.

**Edit procedure.** Open the root. Use **Find in Files** for words or **Open File by Name** for an ID. Check related lines or filenames, edit the original, save and review affected examples. Move by renaming the file in one change. A new meaning needs a new file and a new ID. Only a change to the set of IDs requires new inventory bytes.

### 4.2 Search the right part of the original

| Probe | Procedure and observation |
|---|---|
| F1 · Editor | In Vim 9.1 in Ex mode, UTF-8 literal `R²` succeeded and `R2` failed. Replacing one phrase and saving changed only 101 in the mapping. A line tested in a separate fixture preserved Cyrillic, double quotes, a hyphen, an em dash, a decimal comma and `1,5%`. |
| F2 · Filename | `git ls-files 'src/stratbox/methodology/*-000101-*.txt'` found one original. Searching file **contents** for the ID found only the inventory. The label `R2-model-fit` lets a reader use ASCII in a filename search. |
| F3 · Repository | In an isolated Git index, `git write-tree` and `git show` recovered the original. `git grep` for the symbol found the same file. On a shared branch a colleague can browse to that file and read its source. No repository web editor was tested. |
| F4 · Recipient | After selective ZIP extraction a fresh editor found the closing-balance phrase in 002. A separate Python process reproduced every pair. |
| F5 · Application | Applying `unicodedata.normalize("NFKC", text).casefold()` to both query and candidate text found 101 for `R2` [E4]. Preserve original spelling for display. Compatibility matches are suggestions and must never establish identity or applicability. |

I compared the 18 dated files with the four grouped originals using the same six-digit keys. All 18 ID-to-text pairs were identical. In case-insensitive filename-only substring searches, `balance`, `absolute`, `scenario`, `r2`, `growth` and `residence` each found one file. `office` returned two — `Location-of-reporting-office` and `Offices-included-in-count`. Those are different questions. A person can choose by the distinguishing words. These are controlled search results, with no measured claim about readers.

In a second search I added a different statement named `2026-06-000108-Reference-number-000101.txt` in the temporary tree. A substring search for `000101` returned two names. Comparing the parsed ID returned only the R² definition. Keeping the key as a string also protects its leading zeros in code and workbook cells.

A plain folder is sufficient for direct authoring. A combined reading view, if needed, should search both the filenames and the decoded text. It can show nearby subjects and open the one original. It needs no synonym fields or manual maintenance.

### 4.3 A stable subject across a change in methodology

Use **the first month of use of the formulation in Stratbox** for navigation. This interpretation is proposed because even a timeless definition such as MAE has an introduction month. It does not assert that a statistical method was invented then. Confirm that meaning before adoption. If the owner instead needs the effective month of a publisher rule, first establish a unique such month for every affected treatment. A retroactive release and an already issued answer still need separate evidence.

Consider two filenames with the same English name.

| File | Text inside |
|---|---|
| `2025-01-000009-Offices-included-in-count.txt` | Count permanent offices open on the observation date. |
| `2026-07-000107-Offices-included-in-count.txt` | Include staffed mobile offices as well as permanent offices. |

A wording correction preserves ID and month. When the population changes, the measure owner introduces the new treatment, reviews comparability and changes its binding for that treatment to 107. Keep 009 available. A method change can affect numbers and scientific identity. A reader choosing **Earlier explanations** should see the earlier phrase with its month and the scope in which it was used. This action neither rebinds the selected result nor recomputes it.

For a concrete test, suppose ten permanent and two staffed mobile offices were open throughout June and July. The new policy enters use in July. In August one June result is restated and a separate July comparison is requested on the earlier basis. These are different uses of the same subject.

| Use | Observation | Issue | Applied population | Count | Expected ID |
|---|---|---|---|---:|---|
| T1 | June 2026 | June | Permanent | 10 | 009 |
| T2 | July 2026 | July | Permanent and mobile | 12 | 107 |
| T3 | June 2026 | August | Permanent and mobile, restated | 12 | 107 |
| T4 | July 2026 | August | Permanent, earlier basis | 10 | 009 |

Always taking the latest file failed T1 and T4. Choosing by observation month failed T3 and T4. Choosing by issue month failed T4. A mapping keyed by the selected population returned the four expected IDs. A local workbook with T2 alone printed only 107. A comparison printed 009 against T1 and T4 and 107 against T2 and T3. Reopening the older file after a wording correction retained its original sentence.

Reusing 009 with another month at the start of the name failed duplicate validation. Treating `(ID, month)` as the key would allow two meanings under one ID, make an ID-only reference ambiguous and hide the loss of one of those meanings from the simple inventory. Two distinct choices with the same label and month also survived as separate IDs in a stress case. Within-month changes need their exact selection in the rule evidence. A third file, 108, in the same month as 107 cannot be ordered reliably by the month or allocator.

**History without a second registry.** For the same qualified measure and role, use the treatment owner's existing alternatives or retained selections to find earlier IDs. Matching subject labels can help an author search. Only the owner's evidence establishes a historical relationship. If that history is unavailable, offer a browse result with its limits. A day-specific rule, an announcement date, a later correction and the exact printed words require their own evidence. Moving 107 from a July filename to a June filename left the tested ID and text mapping unchanged. Review such a change in the source diff and compare expected filenames on transfer.

### 4.4 The complete grouped alternative

Here is the complete experimental `core/methodology-regression.toml` for the grouped comparison. TOML treats a bare all-digit key as a string [E1]. The reader preserved the leading zeros. The numbers are illustrative. No IDs are reserved by this study.

```toml
000101 = "R² gives the share of variation in the outcome explained on the fitting sample. Forecast accuracy needs a separate check."
000102 = "These projections use the factor values supplied in the scenario."

000103 = "MAE is the average absolute error in the original units."
000104 = "RMSE gives more weight to large errors. It uses the original units."

000105 = "These values use factors observed later. They describe a retrospective calculation."
000106 = "Compare the fixed predictions with actuals withheld from estimation. Error is actual minus prediction."
```

Keep related lines together, with optional blank lines. TOML rejects repeated keys within a file [E1–E2]. Reject non-text values and check other files before combining them. A content search for `000101` found both the inventory and the authoritative assignment in this design. Restrict it to `*.toml`. The grouped alternative makes neighbouring definitions easy to read, but its filename can no longer date each individual meaning. It would need another agreed way to navigate historical uses. The alternatives were evaluated in separate copies.

### 4.5 Three lists with different jobs

| Key | Reader | Contents and lifetime |
|---|---|---|
| I1 | Maintainer | `methodology.ids`, sorted unique IDs only, one per line. Generated and checked in with the source. |
| I2 | Colleague | The original statements. If needed, a searchable ID and wording view computed on demand from the same mapping. No second edited document. |
| I3 | Recipient | Only the permitted uses in the selected result or book. Include actual locations, relevant wording and context, with blanks covered where applicable. |

When two different definitions both say “Use the reported count”, retain both if a later clarification should reach only one. When a single definition has a hundred uses, update its words once. The ID is the stable reference. The filename and topic help the author find it.

## 5. How to prevent drift

### 5.1 Runtime reads one known resource

**5.1.1 Resolve.** Start from the already selected Stratbox package. Use `importlib.resources.files("stratbox").joinpath("methodology")` and child resource operations [E3]. Read the inventory and the admitted statement files under this root. An archive-backed reader should not require an ordinary path. Do not import candidate domains or scan the working directory to discover text.

**5.1.2 Validate.** On the first request for help or publication, enumerate the allowed structure and reject ambiguous names, malformed statements and duplicate IDs before building the lookup. Require exactly one inventory at the root. Reject unexplained files inside this dedicated resource area, including a misspelled statement that would otherwise be skipped. At transfer, check path aliases, repeated ZIP members and symlink escapes before materialisation. The small example in section 10 assumes trusted, unambiguous resource entries.

**5.1.3 Reuse.** Give the session a read-only mapping tied to a coherent source copy. A hover selects existing references and looks them up. A numerical operation with no demand for help need not open the collection. Treat an updated source as a new coherent read. A failed refresh must never present part of one collection as a complete new one. With mutable source directories use a verified snapshot or restart after the change. A map cached solely under a release label or ID list can be stale after a wording edit.

| State | Reader response | Publication response |
|---|---|---|
| H0 · No binding applies | No extra help. Normal result and evidence remain available. | No row for that use. |
| H1 · Binding resolves | Show the sentence with its own scope and the result's details. | Include the exact destination. |
| H2 · Required ID absent, malformed resource or incomplete collection | Indicate that help is unavailable. Preserve an independently valid number and any mandatory qualification already supplied. | Block an issue promising complete explanations. Identify the missing IDs or broken resource to the maintainer. |
| H3 · Evidence cannot identify the treatment | State what is known, or decline the unsupported interpretation. | Withhold the unsupported claim. Restoring text alone cannot repair missing treatment evidence. |

If wording is indispensable for safe interpretation, a bare number is insufficient for a qualified display. Send an explicit incomplete result or refusal under the existing result policy. Enforce access rights before projecting contextual details, including counts and reasons.

### 5.2 Repository review uses a wider boundary

Scan **names** from the proposed project tree, including intended additions during local review. Use `methodology.ids` and the specific `YYYY-MM-NNNNNN-Subject-in-words.txt` shape as signals. Check for misplaced grouped candidates named `methodology-*.toml` during review. Allow for case variants and report a misplaced path with a destination such as `Move this statement under src/stratbox/methodology/03-Domains/ and check for an existing definition.` Only the approved root supplies definitions. Checking a stray file by importing it into the collection would let an accident expand the active vocabulary.

A date and number can also occur in an unrelated attachment. Outside the resource root, review a matching candidate in its source context. Do not reserve all dated files or treat six digits in prose as an ID. A malformed name outside the root can evade this check. Inside it, every entry is checked.

In the experiment, a file with a new ID beside a domain changed the number of misplaced paths from zero to one. Runtime still returned 18 statements. In the grouped control, an ordinary research Markdown file, a sample ending in `.toml.example`, a source file and a PDF did not trigger that name check. Keep test constructions temporary. A genuine publisher attachment in a data collection remains publisher material. If a checked-in fixture needs to illustrate a reserved name, store the illustration as data in the test or with a fixture suffix. Never search arbitrary user data for definitions.

The initial scope is one Stratbox source package. A separately delivered package has no effect merely because its directory is visible. If an actual joint reader is commissioned, declare the participating roots explicitly, validate each against its own admitted inventory and check the union for collisions before use. Do not silently give one package priority. No new package, discovery protocol or cross-project allocator is needed for the present problem.

### 5.3 A list that can expose its own replacement

Let D be the keys after validating every definition, P the previously accepted keys from the independent base, R the proposed inventory, U the references exposed by declarations and known branch alternatives, and A the uses actually selected for the current result. The following order matters.

| Check | Evidence | Failure response |
|---|---|---|
| V1 | Each key occurs once within and across topics. | Report the parser location or both files. Equal words do not excuse duplicate ownership. |
| V2 | Compare P with D **before** replacing the list. | Stop on a disappearance. Report additions separately. In a first adoption, explicitly establish the initial baseline. |
| V3 | Generate sorted D with one final newline. Compare the entire sequence to R. | Repair the proposed inventory, including order and repetitions. A set comparison alone loses both. |
| V4 | Every exposed reference in U and every selected reference in A resolves. | Report the referring owner or failed use. Test dynamic choices at selection time as well. Keep valid unused definitions available. |
| V5 | An independent example specifies which ID belongs where and what each ID means. | Reject a known ID applied to the wrong role. Review changed text and uses separately. |
| V6 | Reopen the delivered collection against expected paths and ID and text pairs. Reopen a book against its expected uses. | Detect stale words and omissions even when each local inventory agrees with its own files. |

For a new entry, have the check propose one more than the highest number in the accepted and working definitions. With a validated nonempty union of keys, `f"{max(map(int, keys)) + 1:06d}"` gives the next suggestion below exhaustion. Start at 000001 when both sets are empty. Never fill gaps automatically. Stop at exhaustion. In a separate collision trial both authors proposed 107. Combining two different files exposed the collision before accepting the list. Have the authors distinguish shared intent from independent meanings and move one assignment and its own references together if necessary. A merge can also collapse identical lines at the same path. Compare competing additions to the same base when reviewing concurrent edits. The combined mapping alone cannot reveal an edit that has vanished.

Keep a valid old definition after its last current use. Deliberate retirement would require checking retained consumers and preventing number reuse. For the ordinary workflow there is no need for retirement fields. A standalone copy with no prior inventory proves only internal coherence. Losing a file and regenerating R removed six keys while satisfying V3. An edit to 101 also passed V3. Only the former broke V2. Only a text comparison distinguished the latter from a stale delivery.

## 6. Choosing the right statement in code

### 6.1 Three short associations

The snippets are proposals. `explain` represents a small association between an existing object or selected position and one or more statement IDs. The declaration assembler or result projector separates the association before passing the original object to a numerical function. A caller that already retains a typed choice can resolve it directly.

```python
# A domain measure. Its definition already fixes what counts as an office.
office_count = explain(permanent_office_measure, methodology="000009")

# A shared conversion. The completed result still carries its chosen rule.
if conversion.rule == "end" and kind == "stock" and value is not None:
    closing = explain(period_result, methodology="000002")

# A result. Apply the statement to the conditional segment alone.
if segment.factor_origin == "user_scenario":
    projected = explain(segment, methodology="000102")
```

A reviewed territory mapping can similarly supply 007 for the location of the office or 008 for residence. A lookup by territory label would miss that distinction. On the calculation side, prefer the existing typed decision and a nearby ID over threading an extra parameter through the arithmetic. On the reader side, keep a small association of **selected object or position, role and ID** until projection is finished. Roles such as input, condition, result and comparison are properties of the use.

| Binding | Best evidence | Counterexample to a broader binding |
|---|---|---|
| B1 · Measure | All permitted instances share the definition. | An indicator that can be supplied directly or as a sum cannot claim every value was summed. |
| B2 · Treatment | The typed rule, economic kind, period and outcome identify the choice. | A missing close calls for the requirement and the gap reason. It cannot support a claim that the balance was observed. |
| B3 · Result | A particular alternative, diagnostic or segment makes a statement true. | A single chart may contain facts, fitted values and conditional projections. A caption applied to all three contaminates the facts. |

A display-only companion can be derived once from qualified declaration keys. Avoid a manually maintained global table of bindings, a string attached to every mathematical helper or a process-wide accumulator. A shared mutable collection of uses would let a cancelled selection leak into the next result. The read-only text mapping can be shared across requests. The selected uses belong to one answer.

### 6.2 Three equal quarterly details

Using `convert_series`, I supplied one value of 6, the same coordinate, unit `count` and date 31 March 2026. Each request used `PeriodConversion("quarterly", rule)`. The three resulting `PeriodValue` objects compared equal, including the input and missing dates.

| Case | Source frequency and kind | Rule in final lineage entry | Applicable text in the trial |
|---|---|---|---|
| Q1 | Quarterly `flow` | `direct` | 001 · The publisher reports the whole quarter directly. |
| Q2 | Monthly `stock` | `end` | 002 · Use the balance at the close of the period. |
| Q3 | Monthly `flow_ytd` | `difference` | 003 · The first cumulative total covers the quarter from the annual reset. |

Each detail described 1 January through 31 March, value 6, one input dated 31 March and no missing dates. The input dates themselves could not distinguish the histories. The conversion in `series.lineage[-1]` did in this direct call. In a multistep calculation locate the relevant step through its evidence. Assuming every last lineage entry is a conversion would be unsafe. For the direct quarterly case the source role is stipulated. The `direct` token alone cannot prove who published a number.

For a later quarter, a difference needs the earlier cumulative close too. A reported fiscal headline on a quarterly tab may still be cumulative. For March 100 and June 260, the April–June increment is 160. Putting the increment explanation on 260 because the tab says “quarterly” changes the economic claim.

### 6.3 An ID in numerical settings changes scientific identity

I used the fiscal flow declaration `minfin.budget.period_flows`, its `command.calculate.flow` settings and the reviewed row construction from `test_scientific_calculation_profiles.py`. Two cumulative observations from 1 January through 31 January and 28 February were 10 and 25. I passed the same `SourceDataset` to `calculate_flow` and compared the last value, definition identity, methodology identity, derivation settings identity and dataset identity.

| Experiment | Last value | Identities equal to baseline |
|---|---:|---:|
| Original settings passed unchanged, with the note kept alongside the output | 15 | 4 of 4 for each variant |
| Extra settings member `methodology` holding an empty tuple | 15 | 0 of 4 |
| Same member holding a singleton tuple with 001, then 002 | 15 | 0 of 4 for each |
| Same member holding a new phrase | 15 | 0 of 4 |

The code in `_qualified_derived` fingerprints settings and uses that fingerprint in derived meaning. A note ID can perturb scientific identity even if no user ever opens the explanation. January and February shared a derived methodology identity in this example, while their derivations used one and two operands respectively. Thus `methodology_identity` also fails as a unique lookup for the reset explanation. The experiment used an external pairing, without changing any declaration class.

### 6.4 When a change needs a different explanation

For the first eight monthly observations in section 7, I called `calculate_change` with one monthly interval per row, mode `absolute` or `percent` and `calendar_lag_months=1`. August returned 4 and 17.391304… with July as comparator. Removing July raised `calculation.selected_period_missing` for the invocation. Omitting the lag instead allowed adjacent available rows and returned 28.571429… against June. With a reported July zero, the percentage was undefined with `prior_zero`. The absolute increase remained 27.

The current strict call can fail the batch. The proposed chart should identify the missing comparison on the requested calendar, keep valid points from separately established comparisons and display a gap. It must not pretend that the failed call returned a partially populated series. Use the calendar requirement for the missing month, a separate zero-base explanation for the undefined percentage and the absolute result where it remains valid. Reuse the standard calculation. The chart chooses which established answers to display.

### 6.5 The minimum evidence after closing a session

1. **Transient result.** Keep the selected associations in memory. A copied image needs visible units, roles, dates and indispensable qualifications in its labels or caption.
2. **Reopenable result with surviving evidence.** Recover the agreed selection, qualified rule, outcome and scope from the existing result, period evidence or publication plan. Reconstruct the applicable use only when the mapping is unambiguous for that edition.
3. **Reopenable result that would lose a distinction.** Preserve only the missing association in the result's existing evidence, for example `(result position, role, selected rule or statement ID)`. A uniform choice can cover a range with explicit exceptions. If the treatment itself would disappear, retain the treatment and its evidence first. An ID for prose cannot certify the arithmetic.
4. **Historical wording.** Keep the exact issued representation or sufficient accepted material to reconstruct its words and placements. A bare ID answers a question about current guidance.

These choices add no repeating prose, service columns or ID chains to records. A short records filename or header can still carry shared context. A reopened anonymous number with ambiguous history must remain ambiguous.

## 7. A chart and two regressions

### 7.1 One selection and one visible question

Assume the analytical action returns the selected series, dates, fit, factor origin, predictions and later observations. This study uses supplied equations and independent arithmetic. It does not depend on a particular implementation of that feature.

**Joint check with RESE-025.** I also read its illustrative three-month chart data at `b9a124fffe0864cb2c5b20d90cad5b9551df9199` into the local selector. August's actual and fitted values both equal 27. The actual statement reached only the three observed amounts, including the first 27. The scenario statement reached only the September and October projections, 29 and 31. The second 27 remained fitted. The empty August scenario slot precedes the forecast horizon. A missing July inside the requested history has a different meaning. This checks the agreement of two proposed representations, without a running chart client.

| Month | Actual Y, millions | X | Z | Available for estimation in August |
|---|---:|---:|---:|---|
| Jan | 13 | 1 | 1 | Yes |
| Feb | 13 | 2 | −1 | Yes |
| Mar | 15 | 3 | 0 | Yes |
| Apr | 19 | 4 | 0 | Yes |
| May | 21 | 5 | 0 | Yes |
| Jun | 21 | 6 | 0 | Yes |
| Jul | 23 | 7 | −1 | Yes |
| Aug | 27 | 8 | 1 | Yes |
| Sep | 26 | 9 | 1 | No |
| Oct | 25 | 10 | 1 | No |

At the August boundary hide the last two Y values. Treat the September and October factors as assumptions entered then. In the control, reveal these same factor values only later. The origin of the factors changes the claim even when every displayed number agrees [E6].

| Step | Analyst's action and proposed display | What the explanation follows |
|---|---|---|
| S1 | Open Y. Monthly actuals, in millions, through August. | 010 on the actual line. Keep the date axis and unit. |
| S2 | Choose **Change from previous month**. August +17.39%. Plot the rates. | 005 on the calendar comparison. With July missing, show the reason at the gap and break the line. A zero in the base month invokes 006 for the percentage. |
| S3 | Return to Y in millions. Select X and choose **Fit**. January–August, 8 observations, R² 0.9545. | 101 on the statistic when ordinary least squares has an intercept and positive centred total variation. The target is the original volume. |
| S4 | Add Z. Same months, R² 0.9773. Display the changed equation and fitted line. | Keep 101 with the statistic. Show the factors, dates and sample count from the fitted result. |
| S5 | Supply future factors. The conditional segment shows 29 and 31. | 102 only on the scenario segment. No measured errors while the actuals are hidden. The fitted portion has no scenario claim. |
| S6 | Reveal 26 and 25. Compare fixed predictions without refitting. | 106 on the holdout comparison and 103–104 on their respective measures. The later-factor control gets 105 and a retrospective label. |
| S7 | Copy the table or chart and close. | Keep enough visible context to read the copy. Create no saved model, Universe indicator, wiki book or Forecast document by default. |

The temporary selector was exercised for actual, fitted, scenario and later-factor roles before and after the two observations became available. It kept the R² assignment separate from line and error assignments. Controls with a missing intercept, zero total variation or a different estimator omitted 101. For a partially revealed interval, report the actual matched dates and count if partial scoring is supported. Never label one observation as a two-month evaluation. That partial case is a recommendation.

### 7.2 The apparent improvement reverses

| Method | Rule | Jan–Aug R² | Sep, Oct | Actual minus prediction | MAE | RMSE |
|---|---|---:|---|---|---:|---:|
| A | Ŷ = 10 + 2X | 0.9545 | 28, 30 | −2, −5 | 3.50 | 3.8079 |
| B | Ŷ = 10 + 2X + Z | 0.9773 | 29, 31 | −3, −6 | 4.50 | 4.7434 |
| C | Last actual held at 27 | — | 27, 27 | −1, −2 | 1.50 | 1.5811 |

On the first eight Y values the mean is 19 and the centred total is 176. Substitution gives squared residual sums of 8 and 4. Each fitted equation has zero residual sum and zero residual cross-product with each included factor. The intercept-model R² values follow from `1 − SSE / 176`. For B, MAE is `(3 + 6) / 2` and RMSE is `sqrt((9 + 36) / 2)`. Scores use millions, with rounding at display. The extra factor improves fit and raises holdout MAE by 1 million. Two months do not establish durable superiority for any of the three methods [E6–E7].

A useful copy can be as short as the following.

> **Monthly lending · millions**
>
> Fitted on January–August, 8 observations. Adding Z raised R² from 0.9545 to 0.9773.
>
> September–October, using August assumptions. MAE rose from 3.50 to 4.50 million.
>
> Two observations checked. The last-value comparison had MAE of 1.50 million.

When the factors came later, replace the second line of interpretation with **Retrospective calculation using subsequently observed factors** and identify the same months. Preserve the actual and conditional series with distinct labels or line styles in an image. If relevant, mark the missing month directly. Tooltips disappear on copying. The analyst can skip searching for definitions, retyping periods, choosing storage, creating a book to see a chart and looking up IDs. The economic distinctions remain visible.

## 8. Reopening Universe and wiki

### 8.1 A fact, its support, alternatives and a gap

The local Universe trial reused `records` and `approved` from `tests/integration/space/test_universe.py` with invented counts. In a fresh `SpaceStore`, register the reviewed entity and measure mappings. Integrate two source occurrences, 7 and 7.0 on 10 November 2026, with a matching expected position for 10 December. In a separate integration combine the two earlier occurrences with a later 8 for November. Retain the snapshot identifiers, close and use a separate process to reopen both.

| Object | Observed on readback | Proposed reader behaviour |
|---|---|---|
| U1 · Measure | The reviewed mapping identifies the same count. | Show what is counted and how the territory is defined. A definition alone cannot establish one occurrence. |
| U2 · November fact | One resolved value 7. Its evidence retained two distinct inputs and raw tokens. | Show the selected value and date. Expand to the two authorised contributions. Agreement alone says nothing about statistical independence. |
| U3 · Conflict | Three contribution rows, two supporting 7 and one supporting 8. Zero resolved facts in that snapshot. | Keep the support attached to its own alternative. An inspection of 7 must not borrow the source of 8. Do not invent a winner. |
| U4 · December gap | The missing slice returned `expected_fact_missing`. | Show that an expected observation is absent. A release delay or a parsing failure needs separate evidence. |

With `page_size=1` the accepted query needed two rows and the conflicting query three. Following `next_cursor` recovered two and three distinct source keys. The first page alone could not establish complete support. A client should preserve the selected edition, entity, measure, period, alternative and permissions while requesting evidence. Discard a delayed response for an earlier selection. Suppress unauthorised details and counts. Use the same scoped answer in notebooks and applications.

This exercised the existing local store and queries. The proposed explanation mapping is independent of the database backend and supplies no harmonisation or admission authority. An application can show an existing missing position even if a rendered cell contains no value. A chart and a regression summary can use the same resolver without opening Universe.

### 8.2 A workbook is a selection of uses

Construct an independent expected relation from the authorised output plan and actual choices. Finalise the displayed coordinates after filtering, ordering and removing rows. Keep the scope of each association. Group by ID only for printing on one visible **Methodology** sheet. Under each sentence show the affected sheets, ranges or positions with their roles. Expand ranges and exceptions for verification. A location can carry several statements. A different book starts with a fresh selection.

The trial uses one quarterly sheet. Column B assigns amounts by office location, 007. Column C assigns them by residence, 008. Each position also carries exactly one period statement. These are separate views of the amounts. Summing across columns is inappropriate.

| Position | Amount | Period selection | Expected IDs |
|---|---:|---|---|
| B7 | 6 | Direct quarterly flow | 001, 007 |
| C7 | Blank | Sum requires all months. February missing. | 004, 008 |
| B8 | 0 | Reported closing balance | 002, 007 |
| C8 | 6 | Reported closing balance | 002, 008 |
| B9 | 6 | First increment from a cumulative flow | 003, 007 |
| C9 | 6 | Direct quarterly flow | 001, 008 |

I wrote two small XLSX files in memory with XlsxWriter 3.2.5 and reopened them with openpyxl 3.1.5. For deterministic comparisons set the creation time to 1 January 2000, disable formula and URL conversion and print each ID once in sorted order. Write the actual location and role for every use. The gap reason resides next to the relevant row. The reduced book projects C7 and C9 to B7 and B8. Both retain residence even though they now appear in column B.

| Trial | Expected and observed result |
|---|---|
| W1 · Full | 6 distinct IDs, 12 uses. Ignoring zeros and blanks would keep only 8 uses. |
| W2 · Reduced | 3 IDs, 4 uses. B7 has 004 and 008. B8 has 001 and 008. The office convention is absent. |
| W3 · Move | Distributed source pairs, grouped central files and dated individual files produced the same selected wording and destinations. With fixed properties the compared original and central renderings were byte-identical. |
| W4 · Correct 002 | Only B8 and C8 in the full book acquired different help. Its appendix changed. The reduced book was byte-identical. The previously issued full book reopened with its earlier wording. |
| W5 · Exchange the period references for C7 and C9 | All references resolved, all per-ID counts survived and two intended uses were missing. The position comparison rejected the result. |
| W6 · Swap 002 and 003 in both definitions and uses | All six displayed period explanations still read correctly. Three intended ID placements were wrong. Independent checks of the ID meanings and destinations caught both faults. |

This verifies the proposed relation on small books. The exact zero in B8 is different from a small amount rounded to zero. A missing requirement and a completed calculation also differ. A blank caused by inapplicability needs only the conditions that actually apply. The selected output population determines whether there is a position to explain at all.

### 8.3 Why the existing Excel verifier must participate

For a separate production-code control I used the small `ledger` fixture from `test_country_projection.py`. Its twelve monthly flows are eleven amounts of 12 and a final zero. The actual country projector and national renderer accepted the four-indicator layout. The selected monthly, quarterly and annual amounts were 0, 0.024 and 0.132 after scaling. A temporary interception of the workbook close operation added a fifth worksheet before the ordinary check. The renderer failed with `Unexpected XLSX package members.`

Both national and regional writers call `inspect_layout`. It checks package members, drawing parts, sheet identity, visibility and order. The regional writer also verifies report destinations. Include the appendix in the expected plan, its navigation and resource limits, then verify the actual printed relation after reopening. Do not weaken the existing checks or append a sheet after acceptance. A national appendix is driven by the final national layout and eligible periods. A regional appendix follows the specific frequency plan. A shared package of four books provides no reason to copy all explanations into each book.

## 9. What survives transfer

### 9.1 A source copy and a build select different things

Use the proposed directory as **resources only**, without `__init__.py`. Locate it from the existing package. In a temporary grouped copy, making the directory a Python package removed a setuptools discovery warning for that directory when paired with its own package-data rule. It also produced one `unexpected top-level owners` violation in `scripts/qualification_wave_ii.py`. The actual `inspect_source` check recognises six functional packages. Both the dated resource-only copy and the grouped resource-only control had zero violations in that check. The new directory needs no seventh functional owner. The neutral reader can live with shared values and the caller-facing projection with the SDK.

**Notebook test.** I compared the parsed definitions of `_tree_digest` and `_hosted_source` from `scripts/build_analytical_notebooks.py` with all eight tracked loose notebooks. Both definitions matched in all eight. I exercised the functions from the regional notebook with the revision variable set to the assessed checkout and the download replaced by a local ZIP stream. The synthetic archive contained the examined source package, the candidate resources, project files, a neighbouring example package and documentary controls. This tests the selector independently of any revision pinned by a shipped notebook.

The selector took `pyproject.toml`, `LICENSE` and files under `src/stratbox/`. The dated copy contained 2,057 files — 2,036 package files, 18 texts, one inventory and two project files. The grouped copy had 2,043. The neighbouring package and material under `docs/`, `docs_old/` and `_mw/` were absent. In each case a new `python -I -B` process launched in an empty directory with only the test source added to its import path verified the package origin and all 18 pairs. Repacking just the package for a ZIP-backed resource read also worked. The ZIP was a local test fixture.

**Build test.** Run `setuptools.setup(script_args=["-q", "build_py"])` with setuptools 84.2.1 in separate temporary copies containing the source, project configuration, licence and README. Use clean metadata and output directories. Inspect and read `build/lib` directly. The assessed project has `include-package-data = true` and `namespaces = false`. Its manifest already selects `*.txt` under the package. Its existing explicit package-data families do not select this inventory [E5].

| Copy | Files in the resource directory after the build | Readback |
|---|---:|---|
| P1 · Existing configuration, dated TXT | 18 | All statements survived. Missing `methodology.ids` prevented an accepted read. |
| P2 · Same tree plus the single inventory inclusion below | 19 | All 18 pairs resolved in a new interpreter. |
| P3 · Existing configuration, four grouped TOML files and inventory | 0 | Neither resource type travelled. |
| P4 · Explicit flat package-data patterns, then two topics moved into subdirectories | 3 | The list and two files survived. Ten IDs were missing. |
| P5 · Patterns covering the tested levels, or scoped recursive TOML inclusion plus the list | 5 | All 18 pairs resolved. |

For the proposed TXT layout the only additional manifest line needed in this experiment was

```text
include src/stratbox/methodology/methodology.ids
```

Setuptools still warned that the resource directory could be interpreted as an importable package absent from its package configuration. The clean build copied the files despite that warning. This remains a distribution qualification question. The test produced no wheel, installer or deployment. A future packaging change should verify final files under the supported toolchain. Direct source use needs no new installation step.

### 9.2 The surprising difference between three checks

With the same extracted package, I edited one phrase in 002 and separately restored the wording and renamed its label. I recomputed each identity in the appropriate source context.

| Check | Phrase changed | Label changed, same words |
|---|---|---|
| Hosted `_tree_digest` | Changed | Changed |
| `sdk/source_layout.py` package `_digest` | Changed | Changed |
| `shared/build.py` function `implementation_identity()` | Unchanged | Unchanged |
| Sorted ID-only list | Unchanged | Unchanged |
| ID to decoded text | Only 002 changed | Unchanged |

The hosted reuse check raised `SOURCE_INCOMPATIBLE` after the text edit. The implementation identity walks selected extensions and files under `_resources`. It did not cover these TXT, TOML or IDS files at the proposed root. A check of that identity alone cannot guarantee help content or invalidate its cache. A filename month change may also leave every ID and sentence intact.

Use the already verified source snapshot when it covers the actual resources. Otherwise compare the expected paths and bytes at delivery, or compute a scoped digest of their ordered paths and bytes when the session opens them. Keep that evidence with the delivered representation. Exclude it from mathematical settings. Preserve the existing source restart discipline. Git-backed source verification and successful application entry are separate checks. In particular, a successful resource read says nothing about whether a particular managed Desktop launch will reach its window.

## 10. Reproducing the failures

### 10.1 A small independent reader

The following is the plain-text reader exercised on directory and ZIP-backed resources. It uses only Python's standard library. The caller supplies one trusted root. It permits up to two numbered directory levels and checks every entry encountered. A production repository check should also check approved area names and archive or path ambiguity before this reader runs. The reader checks the leading month, six-digit ID and subject shape, including an uppercase initial, a lowercase letter and at least two parts. A human judges whether the English phrase is clear. A browse view can retain the month and subject from the same pass. They have no part in selecting a result.

```python
import re
from types import MappingProxyType

name = re.compile(
    r"((?!0000)[0-9]{4}-(?:0[1-9]|1[0-2]))-"
    r"((?!000000)[0-9]{6})-([A-Z][a-z0-9]*(?:-[a-z0-9]+)+)\.txt"
)
folder = re.compile(r"[0-9]{2}-[A-Z][a-z0-9]*(?:-[a-z0-9]+)*")

def collect(root, previous=()):
    texts, origins = {}, {}

    def visit(node, depth):
        for f in sorted(node.iterdir(), key=lambda p: p.name):
            if depth == 0 and f.name == "methodology.ids" and f.is_file():
                continue
            if f.is_dir() and depth < 2 and folder.fullmatch(f.name):
                visit(f, depth + 1)
                continue
            match = name.fullmatch(f.name)
            if not match or not f.is_file():
                raise ValueError(("unexpected entry", str(f)))
            month, key, label = match.groups()
            if not re.search("[a-z]", label):
                raise ValueError(("missing English label", str(f)))
            if key in origins:
                raise ValueError(("duplicate", key, origins[key], str(f)))
            text = f.read_text(encoding="utf-8").removesuffix("\n")
            if not text or text != text.strip() or not text.isprintable():
                raise ValueError(("bad text", str(f)))
            texts[key], origins[key] = text, str(f)

    visit(root, 0)
    lost = set(previous) - texts.keys()
    if lost or not texts:
        raise ValueError(("missing from base or empty", sorted(lost)))
    return MappingProxyType(texts)

def inventory(texts):
    return "".join(k + "\n" for k in sorted(texts))

def open_help(root):
    texts = collect(root)
    saved = root.joinpath("methodology.ids").read_text(encoding="utf-8")
    if saved != inventory(texts):
        keys = set(saved.splitlines())
        raise ValueError(("inventory", sorted(keys - texts.keys()),
                          sorted(texts.keys() - keys)))
    return texts
```

For a short replay on a temporary directory, run the following after the reader above. It creates two definitions and verifies the loss that a freshly generated inventory alone would hide.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as work:
    root = Path(work)
    area = root / "03-Domains" / "01-Offices"
    area.mkdir(parents=True)
    old = area / "2025-01-000009-Offices-included-in-count.txt"
    new = area / "2026-07-000107-Offices-included-in-count.txt"
    old.write_text("Count permanent offices open on the observation date.\n",
                   encoding="utf-8")
    new.write_text("Include staffed mobile offices as well as permanent offices.\n",
                   encoding="utf-8")
    accepted = collect(root)
    index = root / "methodology.ids"
    index.write_text(inventory(accepted), encoding="utf-8")
    assert open_help(root) == accepted
    assert sorted(accepted) == ["000009", "000107"]
    assert sorted(area.glob("*.txt")) == [old, new]

    old.unlink()
    index.write_text(inventory(collect(root)), encoding="utf-8")
    assert len(open_help(root)) == 1
    try:
        collect(root, previous=accepted)
    except ValueError as error:
        assert error.args[0][1] == ["000009"]
    else:
        raise AssertionError("Lost the earlier meaning without detection")
```

A maintainer generates `inventory(collect(candidate, previous))` only after checking the base. In the first experiment the base was the original mapping. For normal edits take the accepted ID list from the base revision. The separate use tests and delivery comparison still apply.

### 10.2 A repeatable set of inputs

For the 18-file test use `2025-01` throughout, the directory numbers in section 2 and a single LF after each statement. Under regression use the six values from section 4.4, with labels `R2-model-fit`, `User-supplied-scenario-factors`, `Mean-absolute-error`, `Root-mean-square-error`, `Factors-observed-later` and `Errors-on-held-out-months` in ID order. Here are the other twelve. The calendar date and every ID in this fixture are invented.

| ID ending | Topic and label | Body |
|---|---|---|
| 001 | 01-Periods / Direct-quarterly-flow | The publisher reports the whole quarter directly. |
| 002 | 01-Periods / Period-end-balance | Use the balance at the close of the period. |
| 003 | 01-Periods / First-quarter-after-reset | The first cumulative total covers the quarter from the annual reset. |
| 004 | 01-Periods / Required-months-for-quarter | A quarterly sum requires all three monthly flows. |
| 005 | 01-Periods / Change-from-previous-month | Compare with the preceding calendar month. Leave the change blank if that month is missing. |
| 006 | 01-Periods / Zero-base-for-growth | The percentage change is undefined when the base is zero. |
| 007 | 01-Geography / Location-of-reporting-office | Use the location of the office. |
| 008 | 01-Geography / Place-of-residence | Use the place of residence. |
| 009 | 01-Offices / Offices-included-in-count | Count permanent offices open on the observation date. |
| 010 | 01-Periods / Observed-monthly-amounts | The line shows observed amounts. |
| 011 | 01-Offices / Reported-branch-count | Use the reported count. |
| 012 | 01-Offices / Reported-desk-count | Use the reported count. |

For the distributed control put the four topic mappings under separate temporary directories for shared, reference, domain and documentation content. Begin with 010 in offices. Encode one assignment per line with the full key and quoted value. Compare the complete dictionary before and after the move, then compare the independently specified selected answers. For section 4.3 add 107 separately. Reset to the 18-entry baseline before testing concurrent additions.

### 10.3 Acceptance tests and their limits

| Test | Intervention and required outcome | Observation |
|---|---|---|
| M1 | Move scattered definitions into the sole root. Preserve selected use, wording and book locations. | 18 equal pairs. Three distinct quarterly answers, the tested card roles and both book projections survived. |
| M2 | Leave a new reserved file beside a domain. Detect the path without loading it. | One misplaced candidate. Still 18 loaded. |
| M3 | Rename 02-Regression to 02-Models, move 010 and change its label. Correct only 002 to “Take the closing balance. An earlier observation cannot fill a missing close.” | Same IDs and one changed meaning-preserving clarification. Only the closing tooltip and its two full-book destinations changed among the quarterly checks. |
| M4 | Delete 101 and regenerate the list from survivors. Separately lose the six regression statements. | Internally consistent lists of 17 and 12 passed. Comparison with the earlier 18 identified the missing one and six respectively. |
| M5 | Exchange valid IDs for closing and first increment. Also try exchanging the definitions in tandem. | Inventory checks passed. The independent rule examples detected both wrong choices. The two-sided swap survived a check of visible phrases alone. |
| M6 | Remove the documentation trees, extract through the actual selector and reopen independently. | All 18 definitions in the portable copy and in a package-only test ZIP. |
| M7 | Keep the list and drop part of the wording. | The final dated copy reported 101 missing. Removing a grouped regression file reported 101–106. A missing inventory was a separate resource failure. |
| M8 | Build full and reduced books, correct the shared closing wording, reopen old and new copies. | 12 and 4 uses respectively. Exact placement and old text survived. The reduced book was unaffected. |

Additional controls rejected blank or multiline text, surrounding whitespace, the zero ID and malformed months including `2026-00`, `2026-13`, `2026-7` and `0000-01`. A duplicated assignment in one grouped file failed TOML parsing. Equal and unequal wording under a repeated ID in different files failed both readers. Two different IDs with equal words remained distinct.

**What remains unverified.** Local calculations, source selection, fresh-process reads, fixture workbooks and the negative renderer test are execution evidence. The explanation adapter, role selector, correction history and extra sheets are experiments. The chart and card are interaction examples. No GUI, commercial econometrics application, live notebook service, production network share, mobile client, real user study or full release qualification was exercised. The numerical exercise checked the supplied equations and error definitions independently. It establishes no software equivalence or economic forecast quality.

## 11. Implications for design

The smallest useful implementation would combine one resource reader, the generated ID list, an out-of-place file check and an explicit association at an existing decision. Reuse typed choices and final result evidence before adding any persisted mapping. Start with a closing balance, a missing comparison and a changing population. Add a visible workbook appendix together with its acceptance checks. A dedicated editor, network service, second text database, automatic application by filing date and independent calculation engine have no demonstrated role here.

The first column below identifies the level of the proposed handoff. **Reinforces** means the underlying constraint is already expressed in the maintained material. **Proposal** identifies a specific way to meet it. **Open** requires evidence beyond the experiments.

| Level and status | Basis | Observable behaviour | Mechanism and responsible component | Test that should fail |
|---|---|---|---|---|
| Science · Reinforces | Equal values can arise from different treatments. Period, release and method clocks differ. | A restated June figure and the original have their own explanation. | The statistical owner preserves the chosen treatment, scope and evidence. | Select solely by observation month in T3. |
| Science · Reinforces | Fit and predictive accuracy answer different questions. | Higher R² and higher MAE appear together. | The calculation owner distinguishes fit, assumptions, later factors and held-out actuals. | Show an August forecast using factors learned later. |
| WHAT · Proposal | Readers need a reason beside the result and an intelligible copy. | A blank names the missing comparator. Earlier meanings appear on request. | The SDK provides the permitted answer and the client exposes it on the position or segment. | Attach the scenario sentence to the actual line or hide all help for a blank. |
| HOW · Proposal | One correction should reach precisely its intended uses. | Find by name or words, edit once, keep the current ID on a clarification. | The author maintains one file per statement with month first, six digits and a short English name. Repository review compares the proposed change against accepted IDs and examples. | Regenerate a consistent list after dropping one file and accept the loss. |
| Architecture · Proposal | Mathematical and distribution identities reacted differently. | A text edit preserves the calculation and updates newly opened help. | Shared resource reader, qualified domain bindings, SDK projection and session-scoped source verification. | Pass a note as a numerical setting or reuse stale help under the same implementation identity. |
| LLD · Proposal | Equal counts hid misplaced uses. | Each book retains all and only its authorised destinations. | Product planner supplies expected uses. The writer groups and the independent reader expands and checks them. | Exchange C7 and C9 while preserving the number of occurrences. |
| LLD · Open | Per-file access dominated the transfer comparison. | A first request remains responsive on the selected medium. | Measure source selection, extraction and first use on the actual host. Reconsider grouping if needed. | Benchmark warm dictionary hits alone and declare transport acceptable. |

## 12. External evidence

| Key | Source and specific support |
|---|---|
| E1 | [TOML 1.0 specification](https://toml.io/en/v1.0.0) defines UTF-8 input, defines all-digit bare keys as strings and rejects repeated definitions in one document. Cross-file uniqueness belongs to the collector. |
| E2 | [Python tomllib](https://docs.python.org/3.12/library/tomllib.html) documents the standard parser from Python 3.11, its dictionary result and decode errors. The application adds its flat text checks. |
| E3 | [Python package resources](https://docs.python.org/3.12/library/importlib.resources.html) describes resource traversal and the possibility of resources inside a ZIP. Inclusion in a particular transfer requires a separate check. |
| E4 | [Python Unicode data](https://docs.python.org/3.12/library/unicodedata.html) describes compatibility decomposition and composition in NFKC. The R² spelling result was tested locally. |
| E5 | [Setuptools data files](https://setuptools.pypa.io/en/latest/userguide/datafiles.html) explains how manifest selection, package data and exclusions interact, including the risk of stale build contents. |
| E6 | [Hyndman and Athanasopoulos, Time series regression models](https://otexts.com/fpp3/regression.html) separates historical fit from predictive ability and distinguishes forecasts based on information available in advance from calculations using later predictors. |
| E7 | [Hyndman and Athanasopoulos, The forecaster’s toolbox](https://otexts.com/fpp3/toolbox.html) defines holdout errors and the scale-dependent MAE and RMSE used in section 7. |
