# Selecting an economic series

**A search can find the right words and still miss the requested observation.** First identify the quantity, the population and the source variant. Then work backwards from the intended result to the evidence a permissible method needs. For a second-quarter flow that evidence can include a January start and a March close.

An analyst asks for “loans issued to companies in region A in Q2, in billions of roubles”. A colleague asks to see the same result a month later. We will follow both requests using invented amounts. The examples distinguish what a search can establish from what a particular application offers.

## Contents

1. Decide which question a title can answer.
2. Test the scope of a candidate before selecting it.
3. Find the inputs that lie outside the requested quarter.
4. Count the answers lost by filtering too early.
5. Preserve the choice when the catalogue changes.

## 1. Which question does the title answer?

One catalogue entry is called “Loans issued”. Another is called “Loans issued, number”. Suppose the first is a monetary amount. An exact title match on the shorter expression can hide the second meaning. Searching by a fragment can return both. Neither test establishes what the reader meant. A request in billions settles amount versus count, but leaves open which loans enter the amount.

A topic, an issuer catalogue, a chart and a query can all lead to this choice. Their first answers differ.

| Starting point | Useful first result | What remains to be established |
| --- | --- | --- |
| Topic | Lending to businesses, including new lending, debt and overdue amounts | Whether the reader wants a flow, a closing balance or a rate |
| Issuer | A series and its published table variants | Which variant covers the intended borrowers and territory |
| Chart or workbook | A labelled value in a particular edition | The exact observation, calculation or estimate behind that place |
| Territory and time | Descriptions that might cover the requested slice | Whether the required combination was observed, checked and available |
| Words in either language | Candidate concepts and their matched terms | Which conditions survived the match and which are still open |

For a Russian query the common spelling of a word with the Cyrillic letter U+0435 in place of its dotted counterpart U+0451 can give different literal hits. Searching both forms can recover a candidate. The original wording and identifier remain useful for checking the match. An English service alias can also reach the right entry when the translated title differs. A search confined to titles will miss that route.

Consider a second change. Replace “oil and gas revenue” with “non-oil and gas revenue”. The shorter phrase occurs inside the longer. Ignoring the difference can reverse what enters the calculation. A spelling repair and an economic exclusion need different checks. Change one term and ask whether the same series could still qualify. If the meaning changed but the returned candidate did not, look for a lost condition.

A search over ordinary published measures can also miss a valid calculation. An industry grouping might be available only as a rule combining four activities. An answer about agriculture alone could be too narrow. The analyst needs the grouping definition and its effective dates. An empty list of measures leaves that question open.

## 2. Test the candidate against the request

Take three invented entries. All report money in billions of RUB. The amounts are deliberately close enough to make a wrong match plausible.

| Series and variant | Coverage | Q2 amount |
| --- | --- | ---: |
| P, all denominations | Incorporated borrowers and sole proprietors, by borrower location | 174 |
| P, RUB contracts | Same borrowers and location, contracts denominated in RUB | 150 |
| Q, all denominations | Incorporated borrowers only, by borrower location | 160 |

For a request covering incorporated borrowers alone and all denominations, Q qualifies on these fields. P, all denominations could be the first hit and the only one visible. It still includes a different population. For P, changing “reported in RUB” to “RUB contracts only” changes 174 to 150. A scale conversion cannot implement that filter. Whether loans were booked in A and whether their borrowers live in A are two further questions.

If the reader instead asks for the rate on these loans, identify the weights and the period. Suppose 90 of old principal pays 8% and ten of new principal pays 14%, with identical terms for averaging and no repayments. The closing weighted rate is (90 × 8 + 10 × 14) / 100 = 8.6%. The rate on new business is 14%. A single rate in the catalogue can leave one of those questions unanswered.

A useful clarification separates the remaining possibilities that change the answer. Preserve a visible, already accepted year or territory when it still applies. Distinguish such context from a speculative translation or inferred default. A request merely to explore can stop at two alternatives. A request to quote one source needs the actual binding. If only a broader population is supported, it can be inspected on those terms. Using it for a new comparison changes the question.

## 3. Find the operands before restricting dates

Suppose Q satisfies the remaining geographic, currency, access and issue conditions. Three methods could establish 160 for 1 April through 30 June.

| Permitted method | Required observations | Calculation |
| --- | --- | --- |
| Quote a reported quarter | A complete amount for exactly those dates | 160 |
| Sum disjoint monthly flows | April 40, May 50, June 70 on one basis | 40 + 50 + 70 = 160 |
| Difference cumulative flows | January through March 100 and January through June 260 | 260 − 100 = 160 |

For the last calculation the first quarter included in June must be the same quarter represented by the March amount. The two closes do not determine the monthly path. They are compatible with 40, 60 and 60 as well. If the source excludes a group starting in June, establish the scope of both cumulative amounts before using the difference.

Imagine a search that keeps only observations whose **entire intervals** fall within Q2. Both cumulative observations start on 1 January. The search correctly returns neither one. A search by closing day finds June but still misses March. With the method fixed, looking for the two exact intervals can suffice. A blanket request for six separate monthly flows imposes another condition altogether.

The same issue arises with controls. Suppose a group totals four amounts of 10 each. A report also requires proof that a subgroup of 7 fits inside the first amount. The subgroup enters the sum with weight zero. Removing it leaves 40 and removes a premise for the report. An alternative calculation with no such control can still be valid for its own use.

## 4. How many answers does a narrow input search lose?

Give each of the six observations in the table an independent present-or-absent switch. Every present observation is qualified. Each complete method suffices, the methods agree and there are no other dependencies. These assumptions allow 64 availability patterns. They describe possibilities, without assigning probabilities.

There is one way for the direct observation to be absent and one for it to be present. The monthly set can be incomplete in seven ways and complete in one. The cumulative pair can be incomplete in three ways and complete in one. Multiply the choices within each row below.

| Complete methods | Patterns |
| --- | ---: |
| None | 1 × 7 × 3 = 21 |
| Direct only | 1 × 7 × 3 = 21 |
| Months only | 1 × 1 × 3 = 3 |
| Cumulative only | 1 × 7 × 1 = 7 |
| Direct and months only | 1 × 1 × 3 = 3 |
| Direct and cumulative only | 1 × 7 × 1 = 7 |
| Months and cumulative only | 1 × 1 × 1 = 1 |
| All three | 1 |

A search that examines the necessary inputs can answer in **43** of the 64 patterns. Restricting the input intervals to Q2 removes the cumulative method. The seven patterns in which it was the only method now fail. The other nine patterns with a complete cumulative pair retain an answer but lose a possible cross-check. The number of answerable patterns falls to **36**.

The count changes if the monthly figures are themselves calculated from the same cumulative series, if every discrepancy must be investigated or if only a reported quarter is acceptable. In the last case just the 32 patterns containing the direct observation qualify. A month-by-month claim brings its own obligations. The six switches measure availability of observations, not the number of files to open or the cost of a read.

## 5. What was saved?

The analyst selects Q and issues a statement that A led B by 10. A had cumulative amounts 100 and 260. B had 90 and 240. A subsequent issue gives A a March amount of 130 and retains June at 260. If both pairs remain comparable, the new difference is (260 − 130) − (240 − 90) = −20. Without evidence for the revised first quarter inside June, that new difference remains unproved.

Now a new source appears and the catalogue changes. Four promises lead to different actions.

| Retained object | What reopening can establish | Response to the change |
| --- | --- | --- |
| A question | The words, reviewed conditions and original search scope | Search again and show new alternatives. |
| A favourite | The chosen series and variant together, their meaning and the policy for following releases | Recheck coverage and compatibility. Review a split or a change of definition. |
| An issued citation | The retained words, selected occurrences, operands, displayed units, method and evidence at the original cutoff | Open the earlier +10 on its own basis. Present the correction separately. |
| A subscription | Which series or changing topic the reader asked to follow | A new source can merit a notice for a topic while remaining outside a subscription to Q. |

The catalogue may have changed without a new observation. A replacement at the old location can also change the observation without a catalogue change. To verify the original comparison, a second reader needs the four operands and their qualifications. To repeat the search as it stood then, that reader also needs the relevant alternatives and selection rules. To establish what was actually issued, retain the statement and its link to that result. A new search cannot recreate a lost citation by returning the same number.

## Related reading

- [Observation identity and analytical use](02-Observation-identity-and-use.md)
- [Quarterly flows from cumulative amounts](01-Quarterly-flows-from-cumulative-amounts.md)
- [Equivalent answers from different readers](../05-Reproducibility-and-cost/05-Equivalent-answers-from-different-readers.md)
- [Compact records and table identity](../07-Data-roles-and-transformations/07-Compact-records-and-table-identity.md)
- [Source pairs and independent filters](../../04-Desktop/01-Analytical-interaction/05-Source-pairs-and-independent-filters.md)
