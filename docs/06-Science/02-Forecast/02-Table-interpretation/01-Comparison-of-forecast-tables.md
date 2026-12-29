# Comparison of forecast tables

Two workbooks show different numbers at all twelve addresses in a small forecast. After matching the labels, **one amount has changed**. A check of the calculations then reveals two more changes in growth. All three counts can be correct because they count different things.

The examples below distinguish what was visible, what the author entered and what the calculation used. A reader can establish some of these facts even when a formula, a source link or the relationship between submissions is unknown.

## Contents

1. Decide how much correspondence the comparison needs.
2. Locate a moved amount and a repeated quotation.
3. Check units, precision and the meaning of formula results.
4. Reconcile a returning workbook with a local change.
5. Trace the effect of an edit through a calculation.

## 1. The claim determines the evidence

Start with the relationship between submissions. A **revision** changes an earlier statement. A **scenario** explores a different possibility. Two authors can independently submit the same layout. Yesterday's alternative may become today's central path. Without evidence of the relationship, the two statements can be compared side by side, but attributing an edit to either author would be speculative.

| Code | Intended conclusion | Evidence and cost |
| --- | --- | --- |
| Q1 | “This is what the author showed.” | An identifiable edition, location, readable fragment and surrounding qualifications may suffice. Manual inspection costs little to set up and recurs with every comparison. |
| Q2 | “These selected amounts changed.” | Establish both meanings and a unique correspondence for each selected amount. Confirmed labels help with recurring layouts. A suggested match can cost more to detect and correct than a missing one. |
| Q3 | “These are all the changes in the return.” | State the expected population independently, check both editions against it and account for extra, missing or ambiguous entries. A fixed template simplifies repeated checks at the cost of defining and maintaining its scope. |

An unreadable formula can prevent Q3 while leaving Q1 useful. Agreement on a mapped range says nothing about the unseen remainder. An author who types a table directly can supply the definitions and assumptions without a source workbook.

The population matters even when all entries are comparable. One author forecasts 115 centrally and 120 as an alternative. Another gives a central forecast of 109. Equal weight for each author's central forecast gives `(115 + 109) / 2 = 112`. Equal weight for each row gives `(115 + 120 + 109) / 3 ≈ 114.67`, assigning two thirds of the weight to the first author. Showing both paths on a chart need add no prediction. Offering either average as a prediction creates a new claim with its own rationale.

## 2. A moved amount and a repeated quotation

Consider two editions from one author. The expected return covers two scenarios, two loan series and three year-end balances in trillions of one currency, for one unchanged bank and accounting basis. Each scenario occupies one sheet. In the first edition, row 4 labels columns C, D and E as 2027, 2028 and 2029. In the second, the labels read 2028, 2029 and 2027. Both sheets reverse their data rows. The sheet order also reverses.

| Series | Sheet | First row | First C, D, E | Second row | Second C, D, E |
| --- | --- | ---: | --- | ---: | --- |
| L1 · Business | Central | 5 | 105, 117, 130 | 6 | 115, 130, 105 |
| L2 · Household | Central | 6 | 40, 43, 47 | 5 | 43, 47, 40 |
| L3 · Business | Alternative | 5 | 106, 120, 134 | 6 | 120, 134, 106 |
| L4 · Household | Alternative | 6 | 41, 45, 48 | 5 | 45, 48, 41 |

Compare first by sheet name, row and column. Every address differs. Central D5 now contains 47, a household balance for 2029. Compare instead by confirmed scenario, series and year-end. Central business loans for 2028 moved from D5 to C6 and fell from 117 to 115. The corresponding alternative also moved from D5 to C6 and stayed at 120. Eleven of the twelve economic amounts agree.

The three labels suffice here only because the other dimensions are fixed. To check uniqueness, ask both where each earlier item went and where each later item came from. A second business row under the same labels defeats the match even if the old row is untouched. A split or merger calls for a supported relation between the populations. A renamed sheet can preserve a scenario if its continuity is established. If both editions silently drop the same key, joining the surviving entries misses the omission. The independent expectation of twelve exposes it.

With the specified labels, the two sheets can be ordered in two ways. On each sheet the rows have two orders and the years six. All `2 × (2 × 6)² = 288` layouts preserve the same keyed comparison when headings and values move together. This counts permutations under known meanings. It gives no evidence that an unfamiliar workbook can be recognized automatically.

The same risk arises before any edit. In a view with years 2027, 2028 and 2029, the second period is 2028. Expand each year to show its four quarters immediately after it. The second period is now 2027 Q1 and annual 2028 is sixth. A selection can still point to a valid column while the intended period has moved.

**A note can move too.** A reviewer asked about “Rates stay high” under Central. In the next edition the phrase occurs under both scenarios. Surrounding text may identify the intended passage. If the context repeats as well, preserve the original question against its original fragment and leave its successor open. Even a unique match to “Rates stay high until June” includes a changed condition. Finding that passage does not settle the concern.

## 3. What a cell can establish

| Code | Visible evidence | Further distinction |
| --- | --- | --- |
| C1 | A blank opening rectangle | A later row or another sheet may contain the table. A merged heading may apply across years. A merged body cell need not repeat its value in each year. |
| C2 | `1,234` or `2028` | A decimal comma and a grouping comma imply 1.234 and 1234 respectively. A displayed year can be an integer or a formatted date. The date system and period convention matter. |
| C3 | `6.25%` or `117` | The first can represent the fraction 0.0625. In a common currency, 117 trillion equals 117,000 billion. Keeping the number 117 and changing only its label from trillions to billions divides the represented amount by 1,000. |
| C4 | `117.00` in both editions | 117.004 and 117.003 both round to that display. Conversely, 117 and 117.00 can express equal amounts with different stated precision. |
| C5 | An apparently empty result | A blank entry, dash, error, absent formula result and explicit zero have different interpretations. A saved number can also be stale. |

For a formula, distinguish the expression, its referenced inputs, the saved result, any independent recalculation and the author's assertion. A saved total of 1,180 agrees with 760 + 420. Change 760 to 770 and the same saved result is low by 10. A copy can preserve the expression and lose its saved value. When a necessary external input is missing, it may still be possible to quote the old value without being able to reproduce it.

In a **move-only** variant of §2, move 117 to C6 and put 47 at D5. Changing `D5*2` to `C6*2` preserves 234. Keeping the original expression yields 94. A formula and a saved result agreeing with one another can both refer to the wrong item. The intended operand needs an independent check.

## 4. A source change and a local override

Suppose the last common source showed 117 before any local edits. Compare it with both the local draft and the new submission on the same definition. An **override** is a deliberate local choice that takes precedence over an inherited value.

| Case | Local | Incoming | What the comparison establishes |
| --- | ---: | ---: | --- |
| R1 | 117 | 115 | Only the source changed. |
| R2 | 116 | 117 | Only the local draft changed. The new source still says 117. |
| R3 | 116 | 116 | Both sides changed to the same value. The two origins remain distinct. |
| R4 | 116 | 115 | Competing changes. Neither arrival order nor numerical closeness identifies the intended choice. |
| R5 | 116 | Blank | The meaning of the absence is unresolved without the terms of the submission. |

For R2, taking 116 as the next source baseline would make an identical repeat of 117 look like a new change. Keeping the source value and override distinct preserves the explanation. For R4, a common source of 116 instead of 117 would turn the very same pair into a one-sided change. Without the parent one cannot distinguish these histories. The same issue arises when two editors independently change a paragraph.

A blank in a sparse paste may mean “leave untouched.” A blank in a complete replacement may be a missing required value. Clearing an entry can leave a gap. Removing an override can expose the inherited 117. Entering zero supplies a value. A dated exception can survive a general change of assumption. Each interpretation predicts a different effect.

The destination also matters. Changing 117 to 115 lowers a value by 2. Sending that edit to another copy at 109 raises it by 6. The two copies can share a document name and draft counter. Even restoring an earlier value leaves open who edited which copy.

## 5. The effective value and its consequences

With annual balances of 105, 117 and 130, consecutive growth rates are about 11.43% and 11.11%. Replace 117 by 115. The first rate becomes `115 / 105 − 1 ≈ 9.52%` and the second becomes `130 / 115 − 1 ≈ 13.04%`. The same edit changes a numerator and then a denominator. A zero base leaves the absolute difference available while making relative growth undefined. A move from −100 to 10 gives a formal quotient less one of −1.1 despite the increase of 110. Interpretation across zero depends on the measure.

Now let a December closing balance of 117 determine the annual balance. The author changes the annual entry to 115. The **effective value**, used by dependent calculations, stays at 117. The discrepancy, entered less derived, is −2. A rule giving precedence to the annual entry would instead use 115. A third rule could flag the disagreement for resolution. A request to record 115 and a request to change the effective result now have different answers.

Suppose a check allows the larger of one unit and 2% of the derived value. The tolerance is `max(1, 0.02 × 117) = 2.34`, so a difference of magnitude 2 passes. Tightening the relative allowance to 1% lowers the tolerance to 1.17 and the same difference fails. Neither check changes the discrepancy or decides which value controls.

Check the rule against the economic quantity. A closing stock uses the appropriate endpoint. A flow needs the interval covered once, including any inherited portion of a scenario. Four consecutive increases of 10% compound to `1.1⁴ − 1 = 46.41%`. Four overlapping year-on-year rates cannot be combined this way. Weighted averages need weights belonging to the intended exposures. Currency comparisons require a common conversion basis and date.

From 100, a path gaining ten then losing ten and a flat path both close at 100. Only the first reaches 110. Endpoint agreement leaves the intermediate funding need open. Missing inputs or circular dependencies can likewise leave a particular result unresolved while unrelated amounts remain comparable. State which inputs changed, which consequences followed and which parts could not be checked.

## Related reading

[Interpret a revised forecast](../01-Assumptions-and-information-sets/01-Forecast-claims-and-revisions.md) · [Determine what the reviewer settled](../03-Revision-and-agreement-semantics/01-Scope-of-a-review-decision.md)
