# Reconciling number conventions across forecast tables

**The total forecast rose by 5 million. Exactly two divisions raised their forecasts. Which two?** Even with a separate, exact control total and all four submissions in hand, a reviewer may be unable to name either division. Another period can resolve the question if the same number convention applies to both entries from each division.

Consider a revision of one lending scenario before either forecast period begins. No historical observations are needed. The example uses exact figures and two possible readings of a comma. It tests which claims the evidence supports before anyone approves the forecast.

## Contents

1. Find the scope of each choice of convention.
2. Recover both readings consistent with the first total.
3. Test a statement about the revisions.
4. Use a second control without assuming a common convention across divisions.
5. Check what happens when the evidence changes.

## 1. Four submissions for one scenario

Each division supplies its own table of lending planned for two future quarters. The four portfolios are disjoint and together cover the whole forecast. Every amount is in millions of the same currency. The quoted fields below have intact boundaries. A comma inside a field belongs to the number. The earlier forecasts are known amounts for the first of the two quarters.

| Division | Earlier forecast for Q1 | Revised Q1 text | Revised Q2 text |
| --- | ---: | --- | --- |
| A | 500 | `1,000` | `2,000` |
| B | 1000 | `2,000` | `3,000` |
| C | 1500 | `3,000` | `1,000` |
| D | 2000 | `4,000` | `1,000` |

If the comma introduces a fractional part, `2,000` means 2. If it separates groups of three digits, the same field means 2000. All the quoted fields admit both readings. Assume no other possibilities. The unit, period, scenario and membership are settled independently.

Start with Q1 alone. A division can use a different convention from another division. There are four choices between two readings, giving 16 possible assignments. If the four rows were known to come from a single export with a uniform convention, only two assignments would be possible. Pasting them together into a new table does not establish that fact about their origins.

## 2. An exact total with two solutions

A separate statement gives a Q1 total of **5005 million** for this same revision. It was prepared from independently confirmed amounts. Its number convention is known.

Read every comma as a decimal mark. The four amounts sum to 10. Changing the reading of a field with leading digit d increases the sum by 999 times d. The leading digits of the fields read with a grouping comma must therefore add to

$$
(5005 - 10) / 999 = 5.
$$

With 4 present, only 1 can complete the sum. Without 4, the sum requires 3 and 2. Both readings below satisfy every condition.

| Grouping comma used by | A | B | C | D | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| A and D | 1000 | 2 | 3 | 4000 | 5005 |
| B and C | 1 | 2000 | 3000 | 4 | 5005 |

A single convention for the entire table gives either 10 or 10000. Under that stronger premise there is **no solution**. Check the source of the convention, the coverage and the control before trying to correct an entry. The contradiction alone cannot identify a faulty division.

## 3. Which sentence can the reviewer support?

The earlier forecasts sum to 5000. The total rose by 5 in both cases. In each row of the solution table the divisions using a grouping comma are exactly the two whose forecasts rose. The two sets have no division in common.

Consider the sentence “A and D together account for the rise.” Their earlier subtotal was 2500.

| Reading | Revised A and D | Change in A and D | Change in B and C |
| --- | ---: | ---: | ---: |
| A and D use grouping | 5000 | +2500 | −2495 |
| B and C use grouping | 5 | −2495 | +2500 |

The reviewer can report the total revision and the count of increases. Even the sign of the contribution from A and D remains open. Learning that A and D share a convention changes nothing. Both solutions already have that property. A trusted statement about **which** convention A used would decide the question.

## 4. A second period as evidence

An independent control puts the Q2 total at **3004 million**. The four leading digits now sum to 7, so the grouped digits must sum to (3004 − 7) / 999 = 3. This time there are three possibilities. B alone contributes 3. A contributes 2 and can be joined by either C or D. Without A or B the maximum is 2.

Suppose each division confirms that its own table uses one convention throughout both quarters. Only A and D together appear among the solutions for both periods. The Q2 check gives 2000 + 3 + 1 + 1000 = 3004. Under the other Q1 solution it would give 2 + 3000 + 1000 + 1 = 4003.

Now withdraw that confirmation. If the columns were prepared independently and any pairing is possible, two Q1 readings and three Q2 readings give six combinations. The control totals have the same digits as before, yet the attribution of the Q1 rise is open again.

Suppose instead the reviewer knows that **exactly one division switched conventions**. Starting from A and D, reaching the three Q2 possibilities would require three, two or zero switches respectively. Starting from B and C would require one, two or four. Only B and C followed by B qualifies. C switched. The same two totals now support the opposite account of the Q1 rise.

## 5. How strong is the control?

Keep the Q1 total exact and the convention stable within each submission. Let the Q2 check allow an absolute difference up to and including a stated tolerance. The competing Q2 sums differ from the stated control by 0 and 999 million. Any nonnegative tolerance below 999 leaves one solution. At 999 both fit. This threshold follows from the invented values. It gives no reason to adopt such a tolerance.

A second total calculated by adding the very rows just interpreted provides no independent test of their meaning. A report that repeats that calculated total has the same limitation. A control for a different scenario, issue or contributor set may be independent but irrelevant.

For another table, first identify the groups of fields that must share one interpretation. Apply each allowed choice to the whole group. Compare the resulting figures against every applicable control, with its own units, precision and scope. If no reading survives, investigate the premises. If several survive, evaluate the proposed statement under each. A statement that changes needs more evidence. A statement that survives may still cover only the total, leaving individual figures outside the review.

## Related reading

- [Interpreting pasted amounts](../../04-Desktop/01-Analytical-interaction/04-Interpreting-pasted-amounts.md) shows how a second ambiguity in the unit can cancel a mistake in the coefficient.
- [Comparison of forecast tables](01-Comparison-of-forecast-tables.md) follows the period, scenario and effective value after a layout change.
- [Component means and contributor weights](../04-Calculation-rules-and-consistency/02-Component-means-and-contributor-weights.md) tests a different reason a summary can balance.
- [Scope of a forecast review decision](../03-Revision-and-agreement-semantics/01-Scope-of-a-review-decision.md) distinguishes a checked claim from the decision to issue it.
