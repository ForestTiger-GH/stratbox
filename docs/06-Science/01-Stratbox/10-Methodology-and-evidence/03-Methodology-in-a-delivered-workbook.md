# Methodology in a delivered workbook

**A book can contain all the right explanations and give every figure the wrong one.** Check the relation between each statement and each place where it applies. A count of notes, a count of destinations and a successful jump to every cell can all miss the error.

The example below follows a fictional quarterly book from its economic definitions to a colleague's copy. It tests the evidence for a printed explanation. The layout is an example of a check, independent of the application that produced the book.

## Contents

1. Recover the six intended destinations before looking at the appendix.
2. Count the errors that can survive tests of coverage.
3. Establish what a shared note says about an exception.
4. Check the actual copy in the hands of the reader.
5. Find the places to review after a change.

## 1. Six positions and five statements

An analyst prepares results for the first quarter. All amounts are in millions of the reporting currency. The population is assigned by the location of each office. Each office belongs to exactly one of the two areas for the whole quarter. The two columns refer to the same period.

| Planned row | East, column B | West, column C |
| --- | ---: | ---: |
| 7 · Advances during the quarter | 6 | *blank* |
| 8 · Repayments during the quarter | 0 | 6 |
| 9 · Outstanding balance at the close | 6 | 6 |

The economic plan supplies three measure definitions and two scope statements.

| Label | Statement | Intended destinations |
| --- | --- | --- |
| A | Advances require a complete sum of the three monthly disbursements. | B7, C7 |
| P | Repayments cover principal received during the quarter, excluding interest. | B8, C8 |
| S | The balance is outstanding principal at the close of 31 March. | B9, C9 |
| E | Include only offices in East. | B7, B8, B9 |
| W | Include only offices in West. | C7, C8, C9 |

The table shows the intended scope. It can be derived independently from the planned measures and column populations. Each position needs both roles. There are five distinct sentences, six positions and twelve uses. A statement can be printed once with its destinations.

East reported advances of 1, 2 and 3. West lacks February's report. The completeness condition applies to C7 even though it has no number. A separate account of the missing report explains this occurrence. The condition makes no assertion that a sum was produced. B8 is a reported zero. Filtering to numeric cells loses two uses at C7. Filtering to nonzero numbers loses four uses in total. Both filters can leave every one of the five sentences somewhere in the book.

## 2. What the counts miss

Suppose each position is assigned one measure statement and one area statement. The reviewer first checks that A, P and S occur twice each and E and W three times each.

Choose two of six places for A, then two of the remaining four for P. The last two take S. This gives 15 × 6 = 90 assignments. Choose three of six places for E in 20 ways. There are **1,800** combinations passing those counts.

Now require each of the six possible pairs, such as A with E, to appear exactly once. The six pairs can still be placed in 6 × 5 × 4 × 3 × 2 × 1 = **720** ways. Only one puts every pair in its intended place. Moving each pair one position along a cycle through the six cells gives a book in which all the links can resolve and all six placements are wrong.

How many arrangements get every position wrong? Choose a particular pair and place it in any of the other five positions. Its displaced counterpart can go back into the first position, leaving four pairs to place with no correct matches. Otherwise remove the first pair from the cycle it joined, leaving the same problem on five pairs. For each of the five choices these two cases are disjoint and reversible.

Starting with one empty arrangement and no way to misplace a single pair gives the following counts. For each next size, multiply the sum of the previous two counts by one less than the size.

| Number of distinct pairs | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All positions wrong | 1 | 0 | 1 | 2 | 9 | 44 | **265** |

A check that verifies the right measure on every row still allows the two areas to exchange places independently on each row. That leaves eight possibilities among the 720. A check of only the area allows all six orders of measures within each column, leaving 36. Checking both relations against the plan leaves one. These are counts of possible arrangements under explicit constraints. They give no estimate of a publisher's error rate.

## 3. A change of treatment inside a row

Now an authorised direct quarterly report for West supplies 6 despite the missing month. The figure can be usable on that independent basis. The original unconditional statement that advances require a complete monthly sum would mislead a reader of C7.

One option is to limit the original statement to the East calculation and give West the direct-report explanation. Another is to state the conditional rule for sums and identify the direct use explicitly. In either case a reader must be able to recover which basis applied to each figure. Printing a broad false claim and hoping that a second line will cancel it leaves two competing accounts.

A common heading can carry a unit for a whole table. A general rule over an interval with a few explicit exceptions can save many repeated lines. Expand the rule and exceptions to the exact affected positions to test it. If treatments vary frequently, a short list of individual uses may be easier to verify. Matching by the displayed amount already fails on the four original sixes.

## 4. Checking the copy

First recover the expected uses from the agreed output population and the actual choices. Then inspect the delivered representation. A list made from surviving rows after an omission will repeat that omission perfectly.

1. Locate the final sheet, row and column by their intended meanings. Insert a section heading ahead of row 8 in a trial copy. The old B8 may still be a valid destination while the repayment has moved to B9.
2. Compare each intended statement, role and scope with the words the reader receives. Inspect literal text, signs, exclusions, units and any continuation. A clipped line that loses “excluding interest” changes the answer.
3. Follow each note to the positions it names and each position back to every applicable explanation. Inspect blank and zero positions separately. Check that a note for another alternative has no unintended audience.
4. Reopen the actual file. A visible line in an editing view can be hidden on a narrow screen or dropped from a printed page. File contents alone cannot prove legibility in every view. A test of the print claim needs the corresponding output.

A short note beside one cell can make an exceptional use obvious. An appendix can carry longer wording once with many destinations. An independently supplied national workbook needs its own usable explanations even if a regional book contains similar material. A single rectangular text table cannot carry a second sheet. A separately delivered explanation can work if the correct pairing and required scope survive the handoff.

## 5. A correction after delivery

Suppose the original repayment sentence accidentally included interest. The figures already excluded it. The two repayment uses need review in the original book. The two balance uses can remain correct even though both happen to show the same number as West's repayment.

If the actual calculation included interest, examine the amounts and their consumers as well. If the sole mistake was a link from C8 to the explanation for C9, keep the correct measure definitions and investigate the misplaced use and its reverse route. Each case can produce the same complaint from a reader.

Preserve the exact earlier representation for the question of what was issued. An updated list of notes does not establish which readers received an amendment. Recovering a wrong occurrence, authorising a correction and confirming its delivery require separate evidence.

## Related reading

- [Identity of a methodology statement](01-Identity-of-a-methodology-statement.md)
- [The evidence for one treatment](02-Evidence-for-the-selected-treatment.md)
- [National coverage across catalogues](../06-Release-and-receipt-evidence/04-National-coverage-across-catalogues.md)
- [Verification of the delivered edition](../06-Release-and-receipt-evidence/01-Verifying-a-delivered-edition.md)
- [Attributing a review to a revision](../02-Publication-and-vintage-evidence/06-Attributing-a-review-to-a-revision.md)
