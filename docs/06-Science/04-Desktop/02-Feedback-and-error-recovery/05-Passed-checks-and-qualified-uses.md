# Passed checks and qualified uses

An analyst opens a comparison of three forecasts. The desktop reports that all three checks passed. Does that qualify the first forecast for ranking by percentage error? **All three passes could concern correct refusals to calculate an error.** Even a separate count of one qualified result leaves open which forecast it belongs to.

Assume the summary is fresh, complete for the three tasks and accurate under its counting rule. The examples below vary what the checks establish and what survives in the totals. They describe conditional readings of evidence, without assuming any particular desktop implementation.

## Contents

1. Examine how refusing a calculation can pass a check.
2. Compare controlled checks, publisher material and historical exercises.
3. Count the outcomes behind three passes and behind three missing positives.
4. Identify which task supplied a qualified result.
5. Establish what the selected result can support in a different setting.

## 1. When refusal is the expected answer

Consider a forecast of 110 against a reported value of 100. The analyst wants the percentage error relative to the reported value. Assume both amounts describe the same population, unit and period and the reported value is eligible for this comparison. Taking the forecast minus the reported value and dividing by the reported value gives (110 − 100) / 100 = 10%.

Now supply a reported value of zero. Suppose the assertion requires a refusal that identifies the zero denominator. An explicit refusal on those grounds passes the check. A missing input file followed by silence would be poor evidence for the same assertion, even though neither attempt yields a number. The reason for the refusal is part of the assertion.

There is useful positive evidence here. An analyst investigating how a zero denominator was handled can learn exactly what happened in the examined case. Someone trying to rank forecasts by percentage error still lacks a score. An absolute error of 110 in the original units would answer a different question. Replacing the missing percentage with zero would give this forecast the same score as an exact prediction against a positive amount.

## 2. Three questions about the evidence

An **assertion** states the expected behavior in a particular exercise. **Execution** describes what the operation did. **Qualification** describes how far the result supports a specified use. For example, a calculation over the supplied months can succeed and agree exactly with a reference calculation while the evidence covers only eleven of the twelve months required for an annual comparison.

Consider three possible summaries, each with its own evidence.

- **Controlled check.** Report the assertion outcome for a case with specified inputs and expected behavior. Correct refusal and correct calculation can both pass.
- **Publisher check.** Require evidence on the identified publisher material. A positive requires a passed assertion, successful execution and a result assessed as complete or qualified for the stated scope. A failed assertion gives failure. All other cases take a default value.
- **Historical check.** On the identified historical material, count a passed assertion and successful execution as positive for that exercise. This rule omits the additional qualification test. Its positive can therefore coexist with partial coverage of the proposed use.

The table compares these rules under parallel assumptions. For each examined case assume that the appropriate evidence exists separately for each question. A controlled example alone supplies no observation of a publisher issue. An exercise with one historical issue supplies no series of successes across other issues.

| Case | Outcome | Controlled assertion | Publisher summary | Historical positive? |
| --- | --- | --- | --- | --- |
| U | Unexamined | Unexamined | N · Default | No |
| R | Correct refusal | Passed | N · Default | No |
| P | Successful calculation, only partial qualification | Passed | N · Default | Yes |
| G | Successful calculation, fully qualified in scope | Passed | Y · Positive | Yes |
| X | Failed assertion | Failed | F · Failure | No |

If the publisher default reads `not_run`, the detailed evidence for P can still describe a completed calculation. Conversely, X can arise when a calculation finished and returned an incorrect number. Seeing a number alone establishes neither a passed assertion nor an eligible result.

## 3. How many outcomes fit the summary?

Take three distinct tasks in a fixed order. Allow any of the five cases for each, giving 125 ordered triples. Exactly 27 have three controlled passes because every position must be R, P or G. To count the triples with a particular number of publisher positives, choose the positions for G and fill the remaining positions with R or P.

| Publisher positives | Choices of positions for G | Ways to fill the rest | Triples with three passes |
| ---: | ---: | ---: | ---: |
| 0 | 1 | 8 | 8 |
| 1 | 3 | 4 | 12 |
| 2 | 3 | 2 | 6 |
| 3 | 1 | 1 | 1 |

The eight triples with zero positives include RRR and PPP. All three calculations were refused in the first. All three succeeded in the second. Every controlled assertion passed in both.

Start instead with the publisher summary NNN. Each task can be U, R or P, giving another set of 27 triples. These include UUU, where nothing was examined. Only the eight triples made entirely of R and P belong to both sets. Knowing that there were no positives is weaker still if failures are possible and the count omits them. XXX would then fit too.

These are counts of alternatives, with no frequencies assigned. A common defect or a shared input could rule out some combinations. The ambiguity survives as long as two permitted histories give the same summary and different answers to the analyst's question.

## 4. Which forecast supplied the positive?

Let the positions correspond to forecasts A, B and C. GUR and UGR each have one publisher positive. Only the first places it at A. Suppose the analyst also knows that all three controlled assertions passed. GRP and PGR remain possible, with one publisher positive each. The first qualifies A and the second qualifies B.

A task name alone can also repeat. Suppose the same method checks a value on an individual record and in a publication containing that record. Evidence for the record can survive an error in the publication's choice of period. The analyst needs the target, the action and which occurrence it concerned. Counting two copies of the record check would lose the premise of distinct tasks.

For a narrower question the total can suffice. Three publisher positives establish one for A if the population is exactly A, B and C, each counted once under the same rule. Even then the conclusion extends only to the material and use covered by A's check.

## 5. From a checked case to the selected use

Suppose A's forecast of 110 was checked against a first issue of 100. A corrected issue gives 125. The percentage error changes from 10% to (110 − 125) / 125 = −12%. The earlier result remains informative about the first issue. Even if the two issues report the same value, a check on the later one alone cannot establish what was available at the original cutoff.

To carry the check forward, compare the catalogue, source revision, exact method and settings, action, occurrence, input material and assertion with the proposed use. Matching identifiers help locate the evidence. Its authenticity and the applicability of the method to this subject and period still need grounds of their own.

A preliminary assessment can establish that a method is available while deferring checks on inputs, coverage and output. If it stops at a limit, even the remaining preliminary checks are unsettled. A small successful exercise says little about a year's workload. A retained example can remain informative during an outage. Transferring evidence between installations with different versions of the calculation library requires a reason to expect the same behavior on the selected desktop route. The analyst can retain a justified conclusion about the original exercise while leaving the new use open.
