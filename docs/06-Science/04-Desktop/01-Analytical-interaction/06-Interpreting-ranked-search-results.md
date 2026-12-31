# Interpreting ranked search results

**A list can put a useful candidate within reach more often while making automatic selection less reliable.** Count which tasks the list helps, which actions would be correct and which questions remain open. A single visible result can still be the wrong answer.

Suppose an analyst is searching for lending indicators. A colleague wants a shorter screen and fewer prompts. The following comparisons use invented tasks and fixed rankings to isolate what a displayed list can establish. They make no assumption about the software on the reader's machine.

## Contents

1. Compare two lists on the same five tasks.
2. Find when the value of an extra answer reverses.
3. Check what happens when visibility and page size interact.
4. Distinguish an empty page from an unsupported search.
5. Carry a selection across a change of view.
6. Test a ranking that changes after each choice.

## 1. One hit or every requested measure?

Let A mean the amount of loans issued, B the closing balance, C the overdue balance and D the number of loans issued. Each letter here denotes one fully specified candidate. The fourth task asks for **both** measures. The fifth asks for the number of driving licences issued, outside this lending catalogue.

| Task | Literal search | Broader search |
| --- | --- | --- |
| Find A | A | A |
| Find B | B | B |
| Find C | Empty | C |
| Compare A and D | A, D | A |
| Find the unrelated count | Empty | A |

A *hit* means that one requested candidate appears in the first three places. Of the four tasks with an answer in the catalogue, the literal list has three hits and the broader list has four. If success requires **all** the requested candidates in those places, each list succeeds three times. One misses C. The other drops the count from the comparison.

Now simulate a shortcut that acts whenever the list contains exactly one candidate. A single A cannot fulfil a request for A and D together. Acting on A for the unrelated count is also wrong.

| Question | Literal search | Broader search |
| --- | ---: | ---: |
| Did the list contain any requested item in its first three? | 3 of 4 | 4 of 4 |
| Did it contain every requested item there? | 3 of 4 | 3 of 4 |
| How many automatic choices were wrong? | 0 of 2 | 2 of 5 |
| How many empty results were justified? | 1 of 2 | No empty results |
| How many unsupported tasks received an empty result? | 1 of 1 | 0 of 1 |

With no empty results the share of justified empties is undefined. Calling it zero or perfect would invent an observation. Neither table estimates how a person would act. A candidate at the top might be inspected and rejected. A user might abandon a promising list.

## 2. What is an extra answer worth?

In the shortcut experiment the broader list produces three correct automatic choices instead of two. Give each correct choice one unit of benefit. Charge *c* units per incorrect choice and, for this comparison only, assign zero to abstention, review and indexing costs. The gain from broadening is

$$
(3 - 2c) - 2 = 1 - 2c.
$$

At a cost of one quarter the gain is half a unit. At a cost of one it becomes a loss of one. If a silent substitution is forbidden, an expected benefit cannot grant permission. Removing the shortcut changes the comparison too. A broader list may be excellent for inspection and still need a separate check before use.

A spelling suggestion can change the decision in either direction. A correction that replaces an ambiguous phrase before asking about amount versus count can hide the question. Waiting for an empty list can leave an important misspelling untreated whenever an irrelevant item happens to match. Compare the original phrase, the proposed repair and any unresolved condition together. An exclusion that reverses the intended population is more consequential than a minor change in rank.

For a real comparison, fix the eligible catalogue and the reader's task before inspecting the answers. Include new wording from other readers, unsupported requests and requests for several measures. Count all starts, including abandonment. Check completion after a clarification, unnecessary prompts, wrong uses, time, effort to maintain the vocabulary and the second reader's ability to recover the choice. A faster display may still leave both readers opening the wrong workbook.

## 3. What happened before the first two places were filled?

Hold three visible entries in order A, B, C. Two other entries are outside this reader's grant. Imagine a service that takes the first two positions in the combined ranking and then removes any restricted entries before display. Even if no restricted name appears, how often could this screen lose B?

Keep the internal order of each group fixed. There are ten ways to place the two restricted entries among five positions. These are possible orderings, without a probability assumption.

| Restricted entries in the first two positions | Ways to place the two restricted entries | What appears |
| --- | ---: | --- |
| None | Choose two of the last three positions, giving 3 | A and B |
| One | Choose one of the first two and one of the last three, giving 6 | A |
| Two | Both first positions, giving 1 | Empty |

Seven arrangements lose B. One hides the entire visible result. If the limit applies to the eligible entries in their fixed order, A and B appear in all ten arrangements. No larger page is needed to show the intended first two.

This correction alone can leave a second problem. Compare a catalogue of A, B, C with one containing the same visible names plus the two restricted entries. Both can now display A and B and still report totals of three and five. Where the existence of additional entries is itself restricted, the total reveals a difference. A suggested spelling, a category count, a new revision indicator or a ranking computed from the wider population can have the same effect.

Check the entire response meant for that audience while changing only material outside its permitted view. The desired equality depends on what the reader may know. An authorised aggregate can legitimately reveal a count without revealing its members. Matching two visible pages gives no general assurance about other queries, timing or caches.

## 4. What does an empty result settle?

Consider three superficially similar statements.

- **No title matched.** A separate alias or calculated indicator may still answer the request.
- **No eligible source was found in the complete permitted catalogue.** The conclusion concerns that catalogue, its date and the precise interpretation used. It says nothing about a later publication.
- **The first page contained no usable value.** A description may be present while its issue is unchecked, its required month absent or its measurement incompatible. An incomplete reply may even stop inside the first item.

A bounded response can count fields inside an entry as well as entries themselves. Seeing a final marker and a partial item does not identify the total number of candidates. A limit on visible rows also leaves the cost of scanning the catalogue or retrieving the source open. One observation can require the same file as a thousand.

One verified match suffices to show that a candidate exists. To establish uniqueness, identify all eligible alternatives or obtain a reliable rule that excludes the rest. The rule must concern the right object. A single economic concept can have several sources, each with several currency variants. Showing just one group heading leaves the choice of variant open.

## 5. Which choice did the next screen inherit?

Suppose the analyst chooses the second item B. A new search moves B to third place and C to second. A selection that follows the position now concerns C. Following B by identity preserves the candidate. A changed definition, publication or grant can still invalidate its use.

A reply from another workspace can also put the right label on the wrong request. Before carrying a choice forward, establish which question, view and permission the response described. A late reply can remain useful as a record of what was returned earlier. It cannot establish current eligibility by itself. A reader entitled to inspect the candidate may still lack permission to retrieve its observations.

For an exact saved choice, compare the selected source and variant with the current definition. For exploration, it can be useful to show the new alternatives. For a citation, the decisive evidence is the original issue and the selected observation behind the words. Moving B back to second place cannot supply that evidence.

## 6. Would a different starting order help?

A colleague sees that a bank was chosen more often than its group and proposes always showing the bank first at the start of a session. **The list itself can help produce that pattern.** Even knowing the right answer on every task can leave the better starting order undecided.

Take eight lookups in a fixed order. The two permitted results are **Bank** for the legal entity alone and **Group** for the consolidated group. Each task specifies which balance to use independently of the search. Both results are visible. The first lookup shows Bank first. Each subsequent lookup puts the last selection first. Score one point for choosing the requested balance and zero otherwise.

| Lookup | Requested | Shown first | Chosen | Points |
| --- | --- | --- | --- | ---: |
| 1 | Group | Bank | Bank | 0 |
| 2 | Bank | Bank | Bank | 1 |
| 3 | Bank | Bank | Bank | 1 |
| 4 | Group | Bank | Bank | 0 |
| 5 | Group | Bank | Group | 1 |
| 6 | Group | Group | Group | 1 |
| 7 | Group | Group | Group | 1 |
| 8 | Bank | Group | Bank | 1 |

Bank was selected five times. Six of eight choices were correct. Suppose that on each task the analyst would choose the same named result in either order or would take whichever comes first. The response can differ between tasks. Keep it fixed for each task when comparing the two starts. Assume the display order is the only way one selection affects the next.

Start with Group instead. The first choice could change to Group. If it does, Group also comes first on the second lookup. **As soon as a choice agrees with the recorded one, all later choices agree.** The next list is then identical and the analyst has the same response to it. On lookup 5 the analyst took Group from second place. Under our assumption this means choosing Group in either order. The two histories must therefore agree by lookup 5.

| Number of initial choices that change | Change in points | New score |
| ---: | ---: | ---: |
| 0 | 0 | 6 |
| 1 | +1 | 7 |
| 2 | +1 − 1 | 6 |
| 3 | +1 − 1 − 1 | 5 |
| 4 | +1 − 1 − 1 + 1 | 6 |

Every row is possible. Take the first item on just that many initial lookups, then insist on the recorded names regardless of order. All five explanations fit the original record. Counting explanations gives no probabilities.

Two extra facts could settle the narrow question of a **strict improvement**. With Group shown first on each of the first two tasks separately, would the analyst choose Group on task 1 and Bank on task 2? Only that pair changes exactly the first choice. If both answers were Group, the score could still fall or stay even. A fall requires a third change followed by agreement on task 4. Repeating an old task can cost time and change the response through learning. A later selection alone cannot establish what the analyst would have done earlier.

Now allow a person to take whichever item is second. On lookups 5 and 8 they could have followed that rule. On every other lookup they could have taken the first. This still gives the recorded history. Reversing the start now reverses **all eight** choices, leaving only two correct. The earlier lower bound of five depended on how the analyst responded to position.

For a real comparison, retain the task, permitted alternatives, order shown and rule that produced it alongside the choice where permitted. Distinguish an explicit instruction about future ordering from a habit inferred under an existing order. Reassess the comparison if the task mix or access changes, if searches can be skipped or if earlier choices leave other traces in memory. A history of selections alone gives no authority to remove an alternative.

## Related reading

- [Selecting an economic series](../../01-Stratbox/01-Economic-measurement/04-Selecting-an-economic-series.md)
- [Source pairs and independent filters](05-Source-pairs-and-independent-filters.md)
- [Selection and the scope of a preview](01-Selection-and-preview-scope.md)
- [Coverage of a bounded result view](../02-Feedback-and-error-recovery/02-Coverage-of-a-bounded-view.md)
- [Accuracy of suggested actions](09-Accuracy-of-suggested-actions.md) compares complete requests when the measure and the issue can each be wrong.
