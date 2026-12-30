# Evidence for an analyst-defined indicator

An analyst reports household debt of 60,000 per resident. A colleague obtains 62,500 for the same June. **Both calculations can be correct even if the debt estimate has never changed.** The denominator can refer to an earlier date and have its own revision history.

This example follows an invented regional briefing. All the quantities are exact. It distinguishes a definition another person can apply, the calculation the author actually made and the sentence a reader can defend.

## Contents

1. Specify the population, the two dates and the meaning of the ratio.
2. Recover the answer available on each decision date.
3. Distinguish changes in observations from changes in the method.
4. Check which source supports each part of the calculation.
5. Find what a second analyst can still do after some evidence disappears.

## 1. The quantity behind the caption

A region wants a measure of the scale of debt relative to its population at the start of the year. Use **outstanding household debt at 30 June per resident counted on 1 January of the same year**. Both observations refer to one fixed territory. Allocate debt by residence. Count all residents, including people with no debt. The two dates are deliberate.

| Role | Required evidence | A plausible substitution that changes the question |
| --- | --- | --- |
| Numerator | Stock at the close of 30 June, in billions of the reporting currency, on the stated household perimeter | Advances made during June or a stock allocated by branch location |
| Denominator | Positive number of residents at the opening of 1 January, in persons | Number of borrowers, a midyear estimate or a twelve-month mean |
| Association | Same year, agreed territorial boundaries and population definitions, one eligible observation per role | The most recent pair bearing the same region name |
| Output | Currency units per opening resident, with native dates and estimate editions preserved | An average amount owed by each June borrower |

For a debt reading D and a count N the rule gives `D × 1,000,000,000 / N`. The two roles have different units, populations and dates. A join requiring the very same observation date would exclude the intended pair. A join by area alone can pair a revised count and an earlier count with the same debt. Two results or a doubled balance can follow. Establish the eligible edition for each role first.

Suppose a second region has no opening count. An inner join can return one perfectly valid answer and conceal the missing region. To answer a request covering both regions, start with both and give the second a reason for the missing result. A reported zero population makes division undefined. An unknown population leaves the quotient undetermined. Neither supplies a zero amount per resident.

## 2. One reference year and three decision dates

The original count of 2,000,000 becomes available on 5 March. The June stock of 120 billion becomes available on 12 July. On 20 August a revised opening count of 1,920,000 supersedes the first estimate for new calculations. Assume all three observations are authorised for this use from those dates and the figures have the required definitions.

| As of | Latest eligible answer | What the date tells the reader |
| --- | ---: | --- |
| 11 July | Unavailable | The June reference date has passed. Its stock is still unavailable. |
| 18 July | 60,000 | The two original observations are both eligible. |
| 21 August | 62,500 | The denominator refers to the same January day with a revised estimate. |

The population estimate falls by 80,000, or 4% of two million. Dividing by 0.96 multiplies the ratio by 25/24. It rises by 2,500, or 4⅙%. The increase is entirely attributable to the denominator revision in this calculation. No change in June debt or migration between July and August follows.

An analyst can still ask what the July briefing said. The dated calculation can be reproduced with its original observations if retained and usable. Establishing that the editor actually quoted it requires the issued passage or equivalent evidence of use. Even a complete list of eligible inputs cannot settle that historical question.

## 3. A changed input, a changed rule and a changed assertion

Consider three edits to the briefing.

1. **Replace the opening estimate.** Keep the definition and the debt. The second row and third row above are different applications of one rule.
2. **Estimate a contemporary ratio.** Assume 1,950,000 residents in June. The result is about 61,538.46 per assumed June resident. This is a sensitivity calculation. Even if that count happened to equal the January count, the date and evidential status would differ.
3. **Describe greater borrowing.** A larger ratio across releases supplies no such evidence. Even a larger stock can include valuation changes. If a balance grows by 12 and revaluation accounts for 5, advances of 7 with no repayments and advances of 97 with repayments of 90 both fit when other changes vanish. So do advances of 7 + t and repayments of t for every nonnegative t.

Now suppose the stock estimate also changes, from 120 to 126 billion. The revised ratio becomes 65,625. How much of the 5,625 increase belongs to debt?

| Order of substitution | Intermediate ratio | Debt contribution | Count contribution |
| --- | ---: | ---: | ---: |
| Replace debt first | 63,000 | +3,000 | +2,625 |
| Replace count first | 62,500 | +3,125 | +2,500 |

If the question holds the original population fixed, use the first debt contribution. For a descriptive split giving both orders equal weight, average each column of contributions. The resulting 3,062.50 and 2,562.50 sum to 5,625. Both orders require meaningful crossed pairs. A simultaneous boundary change might rule out both intermediate comparisons. In that case the endpoints can still be quoted with their definitions.

## 4. Correct files and incorrect associations

Return to the 120 billion stock. A second analyst receives three tables covering a broader briefing.

| Table | Entries used by the briefing | Count |
| --- | --- | ---: |
| Groups | A balance and a rate for each of two debt groups at each of two dates | 8 |
| Total | The reported June debt stock | 1 |
| Residents | The opening resident count in the selected estimate | 1 |

A check finds ten numerical entries, one source reference per entry and exactly the three expected files. It even verifies that eight references point to Groups and one to each of the other files. Does this establish which figure came from which table?

There are ten choices of entry for the Total reference. For each there are nine remaining choices for Residents. The other eight go to Groups. **All 90 assignments pass the count test.** Only one matches a specified assignment of files to these ten named entries. Interchanging the two single references leaves the figures and the list of files unchanged. Inspection of their units and roles can expose that swap. Even the right assignment of files can exchange two groups inside one table.

Check the expected relation in both directions. For the ratio, locate the exact edition, table, row and column supporting each operand and verify the meaning, unit, date and value. From a changed population row, find which calculations, displays and quotations drew on that estimate. Stable subject keys can be more useful than remembered row numbers after sorting. A compact file can carry a common date in its name and a unit in the heading. The evidence has to keep those facts connected to the extract if it is renamed or combined with another issue.

Suppose June balances of 12 and 108 billion exhaust the same stock without overlap. Their sum recovers 120. It cannot establish that the Total table actually reported 120. If that table was generated by adding those same entries, agreement is also a weak check on a common omission. A separately obtained total with its own basis could challenge the omission.

## 5. The second analyst's remaining options

Fix the question before deciding how much evidence to retain. The following comparisons assume permission for each indicated use.

| What survives | What the colleague can still establish | What remains open |
| --- | --- | --- |
| Issued sentence with amount and unit | The words in that edition | Method, original inputs and validity |
| Exact rule and the two original operand values | July arithmetic and whether 60,000 exceeds a chosen threshold | Whether those numbers occur in the claimed sources or were quoted |
| Rule, July source coordinates and both July originals | Original calculation and correspondence to those originals | August update until the new count is available |
| Rule, June debt and only the revised population file | August answer | Original July source check |
| Only the group balances and revised population, with a verified exhaustive partition | A reconstructed August ratio under a method allowing that substitution | The separate reported total and its use by the author |

Retaining more inputs improves some checks and increases exposure. An exact quotient and the population reveal the original debt by multiplication, even if the debt column is hidden. A rounded quotient may still confine it to a narrow range. Check what the recipient can infer from the combination.

A colleague may prepare a new calculation while the earlier quotation remains accurate about its own edition. Replacing the quotation, issuing a corrected report and confirming that its recipients received it each require further evidence. A successful recalculation settles none of those actions.

## Related reading

[Observation identity and use](02-Observation-identity-and-use.md) · [Changes in weighted rates](../03-Comparability-and-geography/04-Changes-in-weighted-rates.md) · [Compact records](../07-Data-roles-and-transformations/07-Compact-records-and-table-identity.md) · [A forwarded calculation](../05-Reproducibility-and-cost/03-Reproducing-a-forwarded-calculation.md)
