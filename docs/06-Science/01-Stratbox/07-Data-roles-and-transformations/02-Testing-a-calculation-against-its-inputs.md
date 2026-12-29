# Testing a calculation against its inputs

A reader receives a table showing December, the fourth quarter and the year. All three cells agree with a control sheet. Eleven earlier months are outside the display. **How much would those months have to change before the check noticed?** The answer depends on which evidence stays fixed, what changes are possible and which claim the reader needs.

The following examples use exact synthetic amounts. Their counts describe possible mistakes under specified rules. They say nothing about how often an error occurs in a published series.

## Contents

1. Decide what a successful comparison would establish.
2. Follow the monthly observations behind three cells.
3. Count the errors that leave both totals unchanged.
4. Distinguish an independent expectation from a repeated mistake.
5. Find the first check that could actually distinguish the two cases.

## 1. The claim under test

Start with a change that would matter to the recipient. Suppose an exact copy of the approved file is required. An independent comparison with the retained file can settle the question even when the approved calculation is wrong. Now ask whether a figure in that file was calculated from the approved months. Two copies of the output offer no independent evidence about those months.

| Claim | Evidence that bears on it | Change that could escape |
| --- | --- | --- |
| C1. The recipient has the selected table. | Compare the actual contents with a separately identified selection. | The wrong scale already appeared in the approved table. |
| C2. Every expected month has a source. | Fix the required month keys independently. Resolve the references and check uniqueness, coverage and scope. | Each reference resolves to the correct month while a value copied from it differs. |
| C3. The displayed total follows from these amounts. | Recompute with the declared rule, units and rounding point. | A common error in both inputs and total preserves the equation. |
| C4. The inputs mean what the calculation assumes. | Inspect the actual source coordinates, legend, applicable population, method and revisions. | The publisher used an incorrect value. Establishing correspondence to a publication stops short of establishing the external fact. |

A small assurance statement can be useful. For example, “the year is the sum of these twelve recorded monthly flows” can be true even if one of the months is a provisional estimate. “The year consists only of final observations” requires a separate status check.

## 2. Three visible amounts

Assume a flow over disjoint months, the same perimeter and definition, and no adjustments outside the monthly amounts. January through November each contribute 12 million. December contributes an observed zero. The quarter contains October and November plus zero. In billions the expected amounts are **0, 0.024 and 0.132**.

Keep a copy of that expectation outside the material being changed. For the arithmetic check use the amounts reached through each reference. Both checks use exact amounts before display rounding.

| Intervention | Visible cells in billions | What a fresh check finds |
| --- | --- | --- |
| M1. Remove the link to November, leaving the cells fixed. | 0, 0.024, 0.132 | Visible values match. The quarter lacks required support. A missing input cannot stand for zero. |
| M2. Multiply only the quarter by 1,000. | 0, 24, 0.132 | Fixed expectation and recomputation both challenge the quarter. |
| M3. Multiply all eleven hidden amounts by 1,000. | 0, 0.024, 0.132 | The display still passes. The amounts now imply 24 and 132 billion. |
| M4. Also replace both totals with those newly computed values. | 0, 24, 132 | The equations now hold. The original expectation still challenges both totals. |

A complete comparison of the selected monthly inputs would catch M3 and M4 if those inputs had been independently retained. A fixed control generated afresh from the changed months can lose precisely this power.

The calculation rule is part of the evidence. A closing stock requires the eligible endpoint. A period rate may require a ratio of sums with the correct population at risk. An independently published annual total can incorporate a revision or a separate adjustment. In that case preserve the reported total, reconstructed total and difference. Establish comparability and the rounding convention before diagnosing an error.

## 3. Two ways to change eleven months

**Only upward scale errors.** Suppose each hidden amount can be either 12 or 12,000 million. There are 2¹¹ = 2,048 possible sequences. Every changed month increases the annual sum. Even the original year alone therefore identifies the unchanged sequence in this model.

For other totals, let j be the number of changes in October and November, and k the number in the first nine months. In millions the quarter gains 11,988j and the year gains 11,988(j + k). The quarter determines j and subtraction determines k. There are 3 × 10 = 30 distinct pairs of sums. A pair with one change in the final two and four in the first nine allows 2 × 126 = 252 monthly sequences. The sums locate neither the four affected months nor which of October and November changed.

**Errors in both directions.** Now allow each hidden amount to be 11, 12 or 13 million. There are 3¹¹ = 177,147 sequences. For the two original totals to hold, changes in October and November must cancel, and changes in January through September must cancel separately.

1. For the final two months the changes in millions can be (0, 0), (1, −1) or (−1, 1).
2. In the first nine months choose i increases, then i decreases among the remaining months. For i from zero through four the counts are 1, 72, 756, 1,680 and 630. For instance, three increases occupy three of nine positions in 84 ways. Three decreases occupy three of the remaining six in 20 ways.
3. The sum is 3,139. Combining each choice with the three final pairs gives **9,417 sequences**, including the original. Thus 9,416 different wrong sequences agree with the original quarter and year.

| Unchanged months among the eleven | 1 | 3 | 5 | 7 | 9 | 11 |
| --- | --- | --- | --- | --- | --- | --- |
| Sequences preserving both totals | 1,260 | 3,990 | 3,192 | 900 | 74 | 1 |

To check a column, take three unchanged months. Either all three lie in the first nine and the final two change in opposite directions, or one lies in the first nine and the final two stay fixed. That gives 2 × 1,680 + 630 = 3,990. A check of the grand total would miss a transposition of two column counts.

The remaining ambiguity matters as soon as the reader asks another question. Raise January to 13 and lower February to 11. The two totals survive. An index giving January twice the weight of February, with all other terms unchanged, gains one unit in its weighted sum when those weights are two and one. For the original two totals alone the ambiguity may be harmless.

## 4. A shared error in the check

Take 30 service points and 150,000 residents. A rate per 100,000 residents is 30 divided by 1.5, or 20. A calculation and its verifier both using 10,000 as the multiplier agree on 2. Reordering the inputs or repeating the work elsewhere can preserve the error. The simple independent calculation by groups of 100,000 challenges it.

The same control can still accept a denominator from a different territory with exactly 150,000 residents. Test membership independently. Similarly, a reported 25.125 in millions means 25,125,000 base units. Reading the same cell in thousands gives 25,125. A verified row and column, a recognized title and a plausible number leave the scale question open. A file issued in May can carry an April closing value. The issue name cannot settle the economic date.

## 5. When a refusal proves too little

Consider a check intended to reject a table submitted for the wrong subject. Try a matching request and a foreign one against the same table. Both fail because the entrance rejects an unrecognized parameter. The evidence supports a problem with the requests. It gives no answer about the subject comparison. Use an admitted request, establish that the matching subject passes, change just the subject and identify where the second decision changes. A refusal reached for the intended reason is informative even if later processing remains untested.

The cost of assurance depends on the promise. Checking a few independent expectations is inexpensive and can expose a shared multiplier. Inspecting all parents can require additional access, retention and work. A qualified reader with access can sometimes attest to the exact calculation and its scope without releasing all inputs. Such a statement cannot support a new weighting of the months unless it preserves enough information for that weighting. Reconsider the checks when the use, error model, source edition, grouping or precision changes.

## Related reading

[Evidence for another calculation](01-Evidence-for-another-calculation.md) · [Verifying a delivered edition](../06-Release-and-receipt-evidence/01-Verifying-a-delivered-edition.md) · [Populations and weights](../03-Comparability-and-geography/01-Populations-weights-and-boundaries.md)
