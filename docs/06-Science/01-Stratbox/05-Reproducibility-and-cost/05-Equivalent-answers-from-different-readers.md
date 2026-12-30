# Equivalent answers from different readers

**A three-month extract can be sufficient to verify a quarter and insufficient to verify the edition that supplied it.** Which reader can take over depends on the claim, the controls it requires and the evidence still available after the first session closes.

An analyst hands a colleague a result of 30 million and an extract from a four-month Universe edition. The colleague uses a different query engine. Both see 30. The following tests concern the meaning of that agreement. They assume a fixed definition and use invented amounts.

## Contents

1. Recover the exact monthly observations behind the total.
2. Decide when a smaller extract can replace the full edition.
3. Check arithmetic even when the totals agree.
4. Detect a missing row between pages of an unchanged table.
5. Establish what another session can still verify.

## 1. Three months with the wrong February

The request is for the sum of the **published all-currency totals** for January, February and March. These are disjoint monthly flows on the same basis. The edition also contains April. Each month can carry three distinct observations, all expressed in millions of the same reporting currency.

| Month | Published total | Domestic component | Other component |
| --- | ---: | ---: | ---: |
| January | 10 | 7 | 3 |
| February | 12 | 12 | 0 |
| March | 8 | 6 | 2 |
| April | 9 | 5 | 4 |

The published totals give 10 + 12 + 8 = 30. Replace February's total by its domestic component. The number of rows, month coverage, unit and result all survive. The source of the middle term changes. Even a verified zero for the other component would support a reconstruction only under a suitable rule. It cannot establish that the issuer actually published a total of 12.

How selective is a test of month coverage alone? Consider every subset of the nine possible first-quarter observations. Take each row at most once and assume each is individually well interpreted. An extract can include extra components. The calculation selects one published total per month and requires no component check.

- Each month has eight possible subsets. Seven are nonempty. The month test passes 7³ = 343 of the 512 extracts.
- Four subsets per month contain the total, since either component can be present or absent. Only 4³ = 64 extracts support the requested sum.
- Among the remaining 279 passes, 144 lack one total, 108 lack two and 27 lack all three. For one missing total, choose its month in three ways, one of three nonempty component subsets there and one of four qualifying subsets in each other month. The same count with two missing totals gives 3 × 3² × 4.

Requiring exactly three rows as well as all three months still leaves 27 ways to pick one row per month. One gives the intended three observations. These are counts of possible extracts, with no assumption about how likely they are. Accounting for all nine rows would be a different test again.

## 2. When can April stay behind?

Suppose the second analyst has evidence identifying the admitted edition, the three selected assertions, their definitions and source roles, and the rule that selected them. The January to March calculation has no other dependency. Under these assumptions the months can appear in another file format or in reverse physical order. Recovering the three exact terms in the required roles suffices. The reader need not receive a fourth month.

Now require the reviewer to check that no incompatible contribution was left unresolved anywhere in the four-month submission before admission. Consider two submissions with the same three-month extract. In the first, April has one eligible total of 9. In the second, two equally eligible contributions say 9 and 11 with no priority rule. Only the first can pass that control. A reader given the extract alone cannot tell which submission it came from.

A trustworthy finding covering the whole submission can bridge the gap if the reviewer may rely on that finding. A mandate to repeat the control personally calls for the corresponding evidence. If access to April is withheld, the reviewer can still check the addition while leaving the broader conclusion open. The second submission cannot qualify as an admitted edition under this rule.

| Claim made about a copy | A useful challenge |
| --- | --- |
| The transfer preserved the selected file. | Compare the received bytes with the independently identified member. Swapping the file and its self-description together defeats a check against that description alone. |
| The reader recovered the same facts. | Change a definition, absence status, origin or period while keeping the displayed numbers. Compare full coordinates, multiplicity and required evidence. |
| The calculation is reproducible. | Keep the three operands and change one rule outside the extract that could disqualify them. Check the dependencies of that rule. |
| The copy contains the entire issued edition. | Remove April and produce a valid new file. Check its actual membership against the issuer's four-month expectation. |

A local copy can have a new storage identity while retaining the same issue. An independently issued edition can contain the same facts. A label such as “current” can resolve to a different edition on the next visit. Record which of those differences matters before comparing two readers.

## 3. Equal totals under two arithmetic rules

In a separate calculation divide two signed adjustments, 5 and −5, by two. Exact division gives 2.5 and −2.5. Discarding fractional parts toward zero gives 2 and −2. Each pair sums to zero. A check of the final sum cannot establish that either component was computed as requested.

Even the range of the final answer can be misleading. Let M be the largest positive integer a particular accumulator can hold. The ordered sum M + 1 − 1 has mathematical result M. Its first addition exceeds the limit. A wider intermediate and a specified refusal are distinguishable outcomes. A matching final type tells the reader little about the intermediate calculation.

Compare the operations actually needed. For a ratio, settle what happens at a zero denominator. For an average, identify the eligible observations, weights and rounding stage. For a previous-month comparison, establish the calendar predecessor even if it lies outside the displayed interval. A faster implementation has to meet the same conditions for the requested use.

## 4. Every page arrived, yet a row is missing

Consider a second selection with four distinct regions A, B, C and D for the same date, each reporting 10. The rows are sorted by date alone. A first call returns the first two rows. A second call skips two and returns the last two. The edition, rows and permission remain fixed. The two calls can order ties differently.

The first order is ABCD and the next is ACBD. The reader gets AB followed by BD. Both pages are full. The sum is 40, B appears twice and C is absent.

For any first order, the next call can put any two regions last. There are six possible pairs, with four arrangements of the whole table for each pair. A complete answer requires the complement of the first page.

| Distinct regions missing | Possible final pairs after AB | Second orders per first order | Pairs of full orders |
| --- | --- | ---: | ---: |
| None | CD | 4 | 96 |
| One | AC, AD, BC, BD | 16 | 384 |
| Two | AB | 4 | 96 |

There are 24 choices of first order, so only 96 of the 576 pairs cover all four regions. If the first page has *k* of *n* tied rows, both orders must place the same **set** in the first *k* positions. For each first order there are *k*! × (*n* − *k*)! compatible second orders. The positions within either part may change if only coverage matters.

Keeping one order with a unique final key suffices on this fixed population. Another method checks the exact returned members and multiplicities against an independent expectation. That can detect a gap without repairing it. Removing the duplicate B still leaves C missing. If the selection or permission has changed, even a stable sort cannot justify continuing on the old basis.

## 5. What can the colleague do after a restart?

The colleague can have read access to a shared edition and permission to save a private calculation. Neither action requires changing the shared input. The right to publish a corrected result for others is a separate matter.

- With only the retained report, a reader can quote the identified issue within its surviving qualifications. Recomputing may be impossible.
- With the pinned question, its permitted inputs, method and controls, a reader can repeat the calculation. This leaves open which result the first analyst actually saw.
- With an accepted job reference and access to the responsible executor, the reader can inquire about unfinished work. A lost session alone establishes neither cancellation nor completion.
- With only the aggregate 30, a forecaster can check that applying an assumed 2 percent increase gives 30.6. Verifying the original monthly choice or its availability at a historical cutoff requires more.

If a correction moves one million from January to February, the quarter still reads 30 and the projection still reads 30.6. The monthly explanation has changed. A reader reopening the old forecast needs its original selection. A reader assessing the correction needs the new parents too.

## Related reading

[Identify the stage saved for reuse](04-Reopening-selected-tables.md) · [Check a delivered edition](../06-Release-and-receipt-evidence/01-Verifying-a-delivered-edition.md) · [Compare the cost of verifying each page](../../03-Engine/03-Execution-placement/01-Placement-and-capacity.md) · [Find who accepted the work](../../03-Engine/01-Authority-and-work-lifetime/01-Acceptance-and-work-lifetime.md)
