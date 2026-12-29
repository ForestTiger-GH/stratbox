# Partial results and unresolved members

**An analyst can have enough data to start a calculation while an operator still has work to account for.** A useful answer names the members that qualify for the calculation and identifies outstanding obligations separately. One overall success or failure cannot always convey both.

Imagine three monthly returns. The first is usable. The second contains an unreadable amount. The third may already have reached its destination, but the reply was lost. The analyst wants any usable return. The operator needs a disposition for every transfer. A third reader wants an account of the errors. This article compares explicit rules for those questions. They illustrate the consequences of a choice, without prescribing a rule for every collection.

## Contents

1. Decide what counts as one member and what qualifies it.
2. Compare three ways to combine the same individual outcomes.
3. Identify the cases hidden by one outcome and a count.
4. Test coverage after grouping and limiting the evidence.
5. Recover the remaining obligations from a partial report.

## 1. Members, results and reports

Give each requested return its own position before looking at the results. A position might mean a particular publication, period and series. If the same document supplies four series, having the document proves neither the presence of four values nor their suitability. Conversely two attempts to obtain one return still concern one position.

Take the first month. A reported total of 42 is valid for local analysis. A mandatory save fails later. For a request to calculate locally the number can qualify. For a request to provide a saved return the very same number falls short. Keep the two assessments separate. If the second month's amount cannot be interpreted, an intact original and a useful description of the failure may survive. The description can satisfy a request for diagnostics.

For the comparison below fix one use and assess each position once. Set aside cancellations, active work and disputes about which positions belong. Assume each usable position contributes one distinct, accessible result. Give the four outcomes short names.

| Outcome | Meaning for the chosen use | Example |
| --- | --- | --- |
| S | Fully usable | All required observations are present and checked. |
| P | Usable with a known limitation | A declared subset is accepted with an explicit gap. |
| F | Known failure for this use | The required line cannot be interpreted. |
| U | Unresolved | An effect required for this use may have happened. |

P requires positive evidence for the narrower use. If a missing month invalidates a continuous series, recalculate eligibility for that series before counting any P. A known missing amount and an uncertain effect can occur together. For these four labels give the unresolved effect priority and retain both reasons in the individual account.

## 2. Three aggregate questions

Consider nonempty collections. The following three assessments each return one of the four labels. They use the same member evidence.

- **All required.** Any U makes the whole unresolved. Otherwise any F defeats it. If all qualify, any P leaves a limitation. Only all S gives S.
- **Usable subset.** Require at least one usable item. If none qualifies, return F. Among the qualifying items return P if any is limited, S otherwise. Keep the excluded items visible to the person responsible for them.
- **Subset with unresolved work highlighted.** Give any U precedence, then apply the preceding subset rule.

In the second rule S means that all the items supplied for this subset are fully usable. It carries no assertion that the subset covers the original collection. In the third rule U signals a reason to check outstanding work. It leaves the number of immediately usable items open.

For the monthly returns the vector is (S,F,U). The first and third rules report U, the second reports S. A diagnostic request has a fourth criterion. A report that accurately identifies all three dispositions can be complete even here. Losing the link between a diagnostic and its month can defeat that request without changing any analytical value.

## 3. What disappears from the summary?

For three positions there are 4 × 4 × 4 = 64 ordered possibilities. Grouping by the three answers gives the following exhaustive comparison. The counts measure logical possibilities. Real returns need not be equally likely or independent.

| All required | Usable subset | Subset highlighting uncertainty | Triples |
| --- | --- | --- | ---: |
| S | S | S | 1 |
| P | P | P | 7 |
| F | F | F | 1 |
| F | S | S | 6 |
| F | P | P | 12 |
| U | F | U | 7 |
| U | S | U | 12 |
| U | P | U | 18 |

To reconstruct the last three rows, remove the 3³ triples without U. Of the 37 left, 2³ − 1 contain only F and U with at least one U. They leave no usable item. Among the remaining 30, those with S and U but no P number 3³ − 2 × 2³ + 1 = 12. The other 18 include P.

With n positions, the number containing both unresolved work and something usable is

**4ⁿ − 3ⁿ − 2ⁿ + 1.**

Subtract the possibilities without U and those without any S or P. The all-F vector was subtracted twice. At n = 1 this gives zero, at two it gives four and at four it gives 160.

Even adding the usable count to the subset outcome can lose the distinguishing evidence. Both (S,F,F) and (S,F,U) give S and one item. The second still calls for an inquiry into a possible past effect. Sending another copy on the assumption of a definite failure could create a second effect. Conversely the third rule returns U for both (F,F,U) and (S,S,U). Only the latter supplies two usable items.

## 4. Group coverage and evidence limits

### 4.1. Two months or two areas?

Request two months in each of two areas. Require two usable positions. Now add a condition that both areas must be represented. With the two successes concentrated in the first area the first test passes and the second fails.

Exclude U to isolate grouping. There are six ways to choose two usable positions and four ways to label those two S or P. Of these 24 cases, eight have both in a single area. Sixteen span both. For m months per area, the concentrated pairs number 2 × m(m − 1)/2 before choosing the labels. The split pairs number m². Even passing the area test leaves two omitted positions in the four-position example. A demand for both months in both areas needs another answer.

### 4.2. A short view or a missing basis?

Suppose a complete comparison was made on twenty observations and the screen gives just four examples. Access to the full assessed membership and its basis may still substantiate the comparison. Now suppose the assessment itself accepts between one and sixteen distinct references and declines to assess coverage outside that range. A seventeenth reference that repeats the sixteenth leaves sixteen distinct references. A seventeenth distinct reference removes the assessment under this rule. The observed values can be identical.

Truncating the references to get back under the ceiling would require showing that the omitted reference cannot change the comparison. If it covers the only observation in the second area, the omission matters. An unassessed population differs from an assessed population with a known shortage.

## 5. The next reader's decision

Return to the three months. For a limited illustration, the first usable month suffices if its selection and qualification are clear. A quarterly sum still lacks two usable months. The original of the second may be worth retaining for interpretation. The third needs an inquiry about the exact transfer before anyone concludes it is safe to repeat.

The useful handoff keeps the original positions and groups, the intended use and threshold, each accepted result or reason for exclusion, and the outstanding effect with its inquiry status. A new interpretation can change F to S without resolving U. A recovered receipt can resolve U without filling a missing statistical observation. Recompute the conclusion whose premise changed.

## Related reading

[Completion of a request](01-Completion-of-a-request.md) considers several obligations over the same value. [Required transfers and completion markers](../06-Release-and-receipt-evidence/05-Required-transfers-and-completion-markers.md) examines a different order of tests for a delivered edition.
