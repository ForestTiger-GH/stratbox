# Accuracy of suggested actions

An analyst proposes taking the highest-scoring suggestions without review. In a comparison with lower scores, these suggestions picked the right measure more often. They also picked the right publication more often. **They could still have a higher error rate on the complete request.**

The missing fact is whether the two kinds of mistake occurred together. In the example below, even an exact count of the completely correct suggestions **across both groups** leaves the choice of which group to review open.

## Contents

1. Decide what would count as a correct suggestion.
2. Recover two ways to place the same three mistakes.
3. Compare the cost of four review rules.
4. Calculate the range from a different set of counts.
5. Find the smallest useful additional observation.
6. Reconsider a refusal, a missing answer or a changed default.

## 1. Which number did the analyst ask for?

A monthly lending report includes both the amount issued during the month and the outstanding balance at month end. Two editions are available. An analyst asks for the **amount issued in June as first published**. The following invented amounts are in millions of the same currency for the same population.

| Measure | First publication | Corrected publication |
| --- | ---: | ---: |
| Loans issued during June | 120 | 124 |
| Balance on 30 June | 119 | 120 |

A suggestion to open the corrected balance gives 120. It fails on both counts. Even an exact numerical comparison with the requested amount would miss that error. Conversely, someone investigating a revision may need both issues. Choosing either one alone would leave that different request incomplete.

Consider 28 distinct requests like the one above, each for exactly one measure from exactly one issue. For each task both measures and both issues are present and permitted. Hold every other choice fixed. Establish the intended pair independently of the suggestion. Score the proposed action after resolving its options, including defaults, but before any review or execution. In this exercise there is exactly one complete proposal per task and both parts can be judged even if the other part is wrong.

## 2. Where did the two errors coincide?

The analyst has three accurate summaries. The first compares the score with the measure chosen. The second compares the score with the issue chosen. They appear together below. The third compares the two choices with each other over all 28 tasks.

| Score shown | Suggestions | Right measure | Right issue |
| --- | ---: | ---: | ---: |
| Higher, 0.94 | 16 | 15 | 15 |
| Lower, 0.92 | 12 | 11 | 11 |

| All suggestions | Right issue | Wrong issue |
| --- | ---: | ---: |
| Right measure | 25 | 1 |
| Wrong measure | 1 | 1 |

The scores happen to match the fraction with the right measure in each group rounded to two decimal places. They also match the fractions with the right issue. Neither agreement establishes a probability for a whole request.

There are two measure errors and two issue errors. One suggestion has both, leaving three incorrect suggestions. Put that double error among the sixteen higher scores. It uses up both mistakes in that group. The two remaining mistakes must then fall on different suggestions in the lower group. Now place the double error in the lower group instead.

| Location of double error | Group | Both right | Measure alone wrong | Issue alone wrong | Both wrong | Incorrect suggestions |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Higher | Higher | 15 | 0 | 0 | 1 | 1 of 16 |
| Higher | Lower | 10 | 1 | 1 | 0 | 2 of 12 |
| Lower | Higher | 14 | 1 | 1 | 0 | 2 of 16 |
| Lower | Lower | 11 | 0 | 0 | 1 | 1 of 12 |

These are the only two allocations of counts. In the first the error rates are 6.25% and about 16.67%. In the second they are 12.5% and about 8.33%. The order reverses. In the second case taking only the higher scores reduces the **number** of wrong suggestions used from three to two while raising the **fraction** wrong from 3/28 to 2/16.

Multiplying 15/16 by 15/16 assumes that getting one part right leaves the chance of getting the other right unchanged within the group. Applied to sixteen cases that product gives an expected 14.0625 correct. It cannot reconstruct the actual count of fourteen or fifteen. An assistant that carries both choices over from the last inquiry could make the two errors together.

## 3. Which group is worth reviewing?

Compare four ways of preparing these same 28 entries for a draft. Suppose a reviewer catches and fixes every mistake without introducing new ones. Reviewing a suggestion costs one unit regardless of its quality. Leaving a wrong suggestion in the draft costs ten units regardless of which part failed. All choices here are permitted. These figures are illustrative.

| Suggestions reviewed | Review cost | Total cost if double error is higher | Total cost if double error is lower |
| --- | ---: | ---: | ---: |
| All | 28 | 28 | 28 |
| Lower scores only | 12 | 22 | 32 |
| Higher scores only | 16 | 36 | 26 |
| None | 0 | 30 | 30 |

When the double error is in the higher group, reviewing only the lower scores costs 12 + 10 = 22. When it is in the lower group, reviewing only the higher scores costs 16 + 10 = 26. If the editor wants the smallest **worst** cost over these two possibilities and must choose one of the four rules in advance, reviewing all wins at 28. Averaging the two columns would require weights for the alternatives. Their presence in a table supplies none.

For a group of *n* suggestions with *w* wrong, perfect review saves money precisely when the cost of *w* errors exceeds the cost of *n* reviews. If a double error costs twice as much as a single one, each group here would incur twenty units without review. Reviewing both groups then wins in either allocation. A change to what counts as harm can remove the need to recover the overlap. A required approval cannot be replaced by any of these comparisons.

## 4. How far can the counts move?

For one group let *m* count wrong measures, *i* wrong issues and *d* suggestions wrong on both. Count each suggestion once. The number wrong is **m + i − d**. The four counts are then fixed.

| Classification | Count |
| --- | ---: |
| Both wrong | d |
| Only the measure wrong | m − d |
| Only the issue wrong | i − d |
| Both right | n − m − i + d |

For integer counts with *m* and *i* between zero and *n*, the possible values of *d* run from **L = max(0, m + i − n)** to **U = min(m, i)**. Every value works because the four rows are nonnegative and sum to *n*. This assumes the tasks impose no further restrictions on which errors can coincide.

For two groups use the subscripts h for higher scores and l for lower scores. Suppose the total number wrong on both parts is *D*. If the record gives only the total number of incorrect suggestions, subtract it from the sum of all measure and issue error counts to obtain *D*.

The higher group can have any integer number of double errors from

**max(Lₕ, D − Uₗ)** to **min(Uₕ, D − Lₗ)**.

The lower group must absorb exactly the remainder. Subtract the larger endpoint from the higher group's sum of errors to obtain its smallest number of incorrect suggestions. Subtract the smaller endpoint to obtain its largest. If the first endpoint exceeds the second, the summaries cannot describe one population under these rules.

For example, suppose each group has five suggestions, four wrong measures and three wrong issues. At least two suggestions in each group must be wrong on both parts. A combined count of three double errors is impossible. A combined count of four forces exactly two in each group. All ten suggestions are then wrong on at least one part.

## 5. What extra evidence would settle the choice?

In the exercise with 28 requests, ask one question. **Did the suggestion with both errors belong to the higher group?** The answer selects the corresponding two rows of the allocation table. Counting correct whole suggestions within that group would also suffice. Without such evidence both choices remain possible. A second report of the separate accuracies, even at full precision, adds nothing.

If an authorized reviewer can locate the one higher-scoring proposal with a wrong measure, checking its issue alone settles the question. If the reviewer knows only the totals, checking a proposal that turns out to be wholly correct may leave both possibilities open. A scoped count can avoid copying every request into a review report. It may still reveal an individual decision when the group is small.

## 6. When does the calculation stop applying?

- **A justified refusal.** Add four requests for an issue outside the permitted catalogue. Refusing all four on the right grounds would give 29 appropriate responses in 32 tasks, with 25 correct suggestions in 28 proposals. Neither number is the success rate of an operation that actually ran.
- **Missing evidence.** If the issue was checked only when the measure was right, the issue-error column for all suggestions is missing. Do not assign zero errors to the unchecked cases. If two of sixteen proposals are unresolved and exactly one of the other fourteen is wrong, between one and three of the sixteen could be wrong.
- **A changed default.** Suppose a suggestion omits the issue and the old reader selected the first issue while the new one selects the latest. The same text can now choose 124 for the first task. Compare the effective terms under the version being assessed. Reopening today's form cannot establish yesterday's selection.
- **A different consequence.** An operator might accept a suggestion after changing the issue. A host might refuse the request or be unable to confirm a previous attempt. Retain the original suggestion, any correction and the evidence about the actual result separately where authorized. A score gives no permission to submit, repeat or publish.

The bounds describe this fixed exercise. New wording, another catalogue, changes in access, incomplete reporting or a fallible reviewer require fresh evidence before drawing conclusions about future use.

## Related reading

- [The effective request behind a visible summary](02-Effective-request-and-visible-summary.md)
- [Interpreting ranked search results](06-Interpreting-ranked-search-results.md)
- [Passed checks and qualified uses](../02-Feedback-and-error-recovery/05-Passed-checks-and-qualified-uses.md)
- [Observation identity and analytical use](../../01-Stratbox/01-Economic-measurement/02-Observation-identity-and-use.md)
- [Scope of an accepted request](../../03-Engine/01-Authority-and-work-lifetime/02-Scope-of-an-accepted-request.md)
