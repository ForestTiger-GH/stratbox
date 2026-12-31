# Reconciling a workbook and a briefing

**A slide can correctly show 0.1 billion, 0.2 billion and a difference of 0.0 billion.** The figures can come from the same two cells. Before reporting an error, establish whether the author subtracted the amounts before rounding or subtracted the two printed labels.

This example concerns a workbook and a briefing from one statistical issue. The amounts are invented. The rounding rule is an assumption for this comparison. A recipient can test what the labels imply even with no permission to see more detailed data.

## Contents

1. Follow two quarterly amounts into a briefing.
2. Determine how far the printed comparisons can disagree.
3. Recover the possible signs behind a printed zero.
4. Distinguish a display change from a changed value.
5. Decide what to correct and what to leave open.

## 1. One calculation, two ways to print it

Assume two comparable cumulative series in millions, each covering January through the stated month. A reports March 100 and June 260. B reports March 90 and June 240. The second-quarter amounts are 160 and 150. A later edition changes March A to 130. Suppose the publisher confirms that June A includes the revised first quarter. Then the new amounts are 130 and 150.

For the briefing, express amounts in billions to one decimal place. One printing step is 100 million. Round to the nearest step, with ties away from zero. Print a rounded zero as 0.0 regardless of the original sign. Each printed amount in the table is in billions.

| Edition | A | B | Subtract the printed labels | Print the independently calculated difference |
| --- | ---: | ---: | ---: | ---: |
| First | 0.2 | 0.2 | 0.0 | 0.0 |
| Revised | 0.1 | 0.2 | −0.1 | 0.0 |

For the first edition, +10 million becomes +0.010 billion. For the revised edition, −20 million becomes −0.020 billion. Both round to zero. The sign of the actual difference changed even though the last column stayed the same.

If the briefing promises a rounded comparison of the underlying amounts, the last column answers that question. If it promises that readers can subtract the labels to obtain the displayed difference, the preceding column does. The revised row proves that **both promises cannot hold for every input at this precision**.

If June came from an unreconciled basis, the revised difference itself remains open. A display rule cannot supply that missing premise.

## 2. How large can the disagreement be?

Assume nonnegative amounts in whole millions. Write the rounding error as the printed amount converted back to millions minus the original amount. Within each 100-million step, the last value before the tie rounds down by 49 million. The tie rounds up by 50 million.

The error in subtracting the labels is the error for A minus the error for B. Its greatest possible magnitude is 50 + 49 = 99 million. For example, 150 and 149 million print as 0.2 and 0.1 billion. Their labels differ by 100 million while the actual gap is 1 million.

Rounding the exact difference introduces at most 50 million of error in either direction. The two printed differences can therefore be at most 99 + 50 = 149 million apart. Each is a multiple of 100 million. Their disagreement can be **at most one printing step**, and the revised example attains it.

A discrepancy of two steps rules out the stated explanation. A discrepancy of one step merely passes a necessary test. An incorrect issue, a unit error or a missing component could also produce one step. Use the actual operands when available.

## 3. What can a reader recover from a printed zero?

First restrict the evidence to two amount labels. Suppose every ordered pair of underlying whole millions in the matching ranges is possible. Count how the **independently calculated** difference would print.

| Printed A and B, billions | Possible A, millions | Possible B, millions | −0.2 | −0.1 | 0.0 | +0.1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.2 and 0.2 | 150–249 | 150–249 | 0 | 1,275 | 7,450 | 1,275 |
| 0.1 and 0.2 | 50–149 | 150–249 | 1,275 | 7,500 | 1,225 | 0 |

Each row describes 100 × 100 = 10,000 possible pairs. These counts describe the information lost under the rule. They say nothing about how common those amounts are.

### Two equal labels

A positive difference first prints as +0.1 at exactly 50 million. There are 50 pairs with that difference, from (200, 150) through (249, 199). There are 49 pairs with a difference of 51, down to one pair at 99. The sum is 50 × 51 / 2 = 1,275. Swapping the two amounts gives the same count in the opposite direction.

That leaves 7,450 pairs with a printed difference of zero. Only 100 have equal amounts. Symmetry gives (7,450 − 100) / 2 = 3,675 pairs in each strict direction. Even all three printed figures together leave the sign open.

### Two adjacent labels

When A prints as 0.1 and B as 0.2, A is strictly smaller. The smallest possible shortfall is 1 million and the largest is 199. The independently calculated difference prints as zero for shortfalls from 1 through 49. There is one pair with a shortfall of 1, two with a shortfall of 2 and so on. The sum is 49 × 50 / 2 = 1,225.

At the other end, shortfalls from 150 through 199 print as −0.2. There are 50 + 49 + … + 1 = 1,275 such pairs. The remaining 7,500 give −0.1. With the extra observation of a printed zero the reader can say **A fell short by at least 1 and at most 49 million** under these assumptions.

The last inference changes if the publication uses a different tie rule, permits fractional millions, suppresses small values or computes the gap from the labels. For instance, a rule sending a half step to the nearest even multiple would allow a 50-million shortfall to print as zero. A blank, a withheld amount and a reported zero require separate evidence.

## 4. Where did the digits disappear?

Compare three authorized copies of the revised A amount. They can look identical when first opened.

| Copy | What it contains | What a more precise display can reveal |
| --- | --- | --- |
| Workbook with the underlying amount | Numeric 0.13 billion displayed as 0.1 | The second decimal can recover 0.13. |
| Workbook with a value rounded before writing | Numeric 0.1 billion | Showing 0.10 adds a place without restoring the missing 3. |
| Picture of the briefing | An image of the label 0.1 | Enlarging it supplies no further numerical observation. |

A selected style can set two decimal places and a subsequent layout rule can replace that format in the value column. The header still looks right. Another writer can round values before applying the very same format. Check the stored value, type, unit, final format and the calculation that supplied the value. In a retained calculation, check the exact inputs separately from the numerical precision of the workbook.

A common set of presentation rules helps coordinate headings, units, warnings and source notes. Different templates can still move a qualification away from its column. A fixed form may allow changes only in certain areas. A data table can preserve the numbers without any font. Check which roles are required in each representation and which substitutions the release permits.

Suppose a workbook uses a solid line for actuals and a dashed line for a forecast. A slide orders the series differently and assigns the solid line to the first series again. Keeping the same two line styles can now reverse the apparent meaning. Match each series and its label, including in monochrome and after a font substitution. A profile name or a preview with short headings cannot establish that the final reader saw the right qualification.

## 5. What would settle the discrepancy?

1. **Identify the release.** Match period, cumulative basis, subject, edition, workbook and briefing. Confirm the recipient may use the relevant detail. Two files under familiar names can belong to different releases.
2. **Recover the promised comparison.** Check the unit, increment, precision, treatment of ties and missing values, and whether the calculation preceded presentation. Distinguish a required template from an optional appearance choice.
3. **Reconcile the members.** Compare stored and visible figures where permitted. Recover the actual writer, variant, substitutions and relevant notes if the claim depends on them. A saved preference or a document's author label cannot establish approval or delivery.
4. **Report only what the evidence supports.** With access to the precise revised values and authority to publish them, *A was 20 million below B* is clear. If only the rounded statement is permitted, a note that the difference was calculated before rounding can explain the apparent discrepancy. Check whether even a sign or bound may be disclosed before adding it.

A permitted correction can change the unit, add precision, identify a small nonzero gap or qualify the existing figures. If the heading or the underlying basis is wrong, correct that first. If the earlier comparison informed a forecast, preserve its original inputs and review scope. Changing the briefing does not retroactively change the information used in that forecast.

## Related reading

- [Identification from rounded values](../04-Inference-and-reconstruction/01-Identification-from-rounded-values.md) examines other constraints on hidden amounts.
- [Rounding a rate twice](../05-Reproducibility-and-cost/07-Rounding-a-rate-twice.md) follows successive rounding on a single calculation.
- [Verifying a delivered edition](01-Verifying-a-delivered-edition.md) traces a country amount back through the books.
- [Methodology in a delivered workbook](../10-Methodology-and-evidence/03-Methodology-in-a-delivered-workbook.md) checks which cells a note actually qualifies.
- [Restored choices and effective settings](../../04-Desktop/01-Analytical-interaction/03-Restored-choices-and-effective-settings.md) considers a missing presentation choice.
- [Numerical use of an issued forecast](../../02-Forecast/03-Revision-and-agreement-semantics/02-Numerical-use-of-an-issued-forecast.md) asks what the recipient can use in another calculation.
- [Identify a series after a change of format](08-Identifying-series-across-report-formats.md) when the order or the legend has changed.
