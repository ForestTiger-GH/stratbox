# Coverage of a bounded result view

**A final page can end two lists while their combined reading still misses an item.** To assess a claim such as “no unresolved effect remains”, identify which population was recorded, what the view could expose and which parts the reader actually received.

Consider a desktop inspector that shows output names alongside references to unresolved actions. A person can follow the rows visually. A program can follow the same evidence in bounded responses. The examples describe what those readers can establish under explicit limits, without assuming a particular interface.

## Contents

1. Match the scope of the view to the claim.
2. Find a missing item when two lists share space.
3. Detect stalled and moving collections.
4. Distinguish a missing detail from a missing judgment.
5. Decide when a narrow observation is enough.

## 1. What does the last page close?

A run produces a record. The record feeds a view limited by rights, filters, size and time. A reader sees one or more pages of that view. These boundaries separate three questions.

| Question | Sufficient evidence under the stated scope | Failure that can survive a complete page |
| --- | --- | --- |
| P1 · Did I see output X? | A reliable observation of X in the identified result | A later page need not contain X. |
| P2 · Have I seen every output in this view? | A fixed population, stable ordering or member identities and coverage of all its members | A skipped position or repeated member can hide an omission. |
| P3 · Did the run leave any unresolved effect? | A record that accounts for the relevant effects and a reading that covers their applicable states at the required time | The view may exclude a whole class of effects or omit their status. |

P1 needs no exhaustive search. P2 and P3 differ even when the counts match. A record of every printed output can omit an attempted transfer that produced no file.

## 2. A gap across two terminal lists

Assume a fixed result with two lists, X and Y. Indices start at zero. Each request supplies one starting index for both lists. The response packs X first, then Y, in order, without splitting items. It reports a separate next index for each list. There are four space units available after metadata and at most two items per list.

| List | First item and cost | Second item and cost |
| --- | --- | --- |
| X · Outputs | X0 costs 4 | X1 costs 1 |
| Y · Unresolved actions | Y0 costs 2 | Y1 costs 1 |

A reader advances by the continuation of X alone.

| Request | Start | Space | Returned from X | Returned from Y | Next for X | Next for Y |
| --- | ---: | ---: | --- | --- | --- | --- |
| A | 0 | 4 | X0 | None | 1 | 0 |
| B | 1 | 4 | X1 | Y1 | End | End |
| C · Separate authorized read | 0 | 7 | X0, X1 | Y0 | End | 1 |

Request A spends all four units on X0. B starts both lists at 1. Both end on **B**, yet across A and B the reader has never seen Y0. If Y0 concerns the selected workbook and Y1 concerns another one, a search of those two responses can wrongly clear the selected workbook.

C illustrates a possible recovery when a larger request is permitted. X consumes five units and Y0 fits in the remaining two. C together with B now accounts for every position on the same basis. Counting rows across the three responses would count X0 and X1 twice. The useful check is the union of positions for each list, with the corresponding member identities.

## 3. Failure to advance and a moving population

A first item that needs five space units cannot fit in a four-unit response. A truthful reply could report one available item, zero returned and a next index of zero. Repeating the same read on an unchanged basis cannot help. Advancing by one would skip the only item. A permitted larger read, another projection preserving the necessary detail or a separate inquiry could settle it. Otherwise the result remains incomplete.

For a changing list, position coverage alone is weaker. Suppose the order starts as A, B. The first page returns A. Before the second read, B is replaced and the order becomes C, A. The second page at index 1 returns A. Both positions have been read and the total remained two. Neither version has been fully examined.

A shared run identifier can coexist with different observation times for progress, outputs and effects. A question about one instant requires a common basis or a reason those different observations imply the same answer. When a list is append-only, a previously confirmed positive entry can remain informative even though a negative inference about later entries is unsafe.

## 4. Missing detail or missing judgment?

An output name can identify several uses. If the limit applies separately to the uses under each name, reaching every name leaves the inner question open. A detail view could recover the missing use. If the producer retained only the first ten findings, no choice of page size over that record can retrieve the eleventh.

A third possibility is more subtle. A summary counts restrictions only for explicit assessments other than complete. In one history the assessment was complete. In another the result carried an unknown assessment while open and the stored row omitted that property. Both summaries can show zero restrictions. If the live value has expired, a later reader can verify every recorded field and still fail to distinguish the histories.

Ask whether the judgment was required, whether it was made, whether it survived and whether this reader may see it. An inapplicable assessment on a transfer and a lost assessment of a statistical amount can look equally blank. A fresh check of the underlying material may support a new assessment. It cannot alone reconstruct what the original operator saw.

## 5. The smallest sufficient view

A reader verifying the spelling of one visible title may stop at that entry. A reader claiming uniqueness needs the eligible candidate population. A reader deciding whether to repeat a transfer needs evidence about the exact earlier effect and who can still act. Showing more pages of output names cannot supply that authority.

A smaller view can reduce reading time and exposure. A larger view can reduce requests but still hide the controlling qualification. Compare views by changing one omitted fact at a time. If the justified answer changes while the visible evidence stays fixed, preserve the narrower conclusion or seek the missing fact through an authorized route.

## Related reading

- [Local history and delayed feedback](01-Delayed-feedback-and-local-history.md)
- [Completion of a request](../../01-Stratbox/08-Goals-and-result-evidence/01-Completion-of-a-request.md)
- [Transfer and notification](../../03-Engine/02-Coordination-and-failure-models/02-Transfer-and-notification.md)
