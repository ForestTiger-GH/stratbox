# Reconciling conflicting release records

**Three copies say 160 million. Two records point to 170 million. Under the conditions below, the only possible issued amount is 170 million.** All three copies repeat one summary. The other records can each be wrong, but it would take two separate mistakes for both to give the wrong edition.

An analyst needs to quote a quarter from a report that has since been replaced. A reviewer also needs to name the edition issued at the time. This example asks how much they can recover when they know the possible editions and have grounds to limit how many original records could be wrong.

## Contents

1. Identify the event and the origins of the five reports.
2. Test an amount and an edition separately.
3. Reconstruct all eighteen patterns of disagreement and agreement.
4. Remove one answer or change the limit on mistakes.
5. Find one further question that distinguishes the editions.

## 1. Five reports from three origins

One publisher issued exactly one of three editions to a particular audience at a known time. A separate inventory establishes the complete list of candidates and the exact amounts below. It does not record which one was issued.

The figures are cumulative loan disbursements in millions since the start of the year. Each June total includes its own March total on the same basis. The population, unit and calendar agree across editions. The second quarter is the difference **within one row**.

| Edition | Through March | Through June | Second quarter |
| --- | ---: | ---: | ---: |
| J | 100 | 260 | 160 |
| K | 130 | 290 | 160 |
| L | 100 | 270 | 170 |

The analyst finds five reports of the same event.

- A summary states the quarter. A download and a printed copy reproduce that summary exactly.
- A dispatch register names an edition.
- A recipient's receipt also names an edition.

The summary and its two copies have **one origin**. The two names come from separate records. Suppose the records were meant to describe the actual issuance, all three refer to this event and **at most one origin can be wrong**. A mistaken origin can give any other answer in its column. The amount must be 160 or 170 and each name must be J, K or L. Either record of the name can be the mistaken one.

These are strong assumptions. A receipt that merely repeats the dispatch entry would violate the separation needed here. A record of a proposed release could be accurate about a different event. Several storage locations alone cannot justify the error limit.

## 2. What the disagreement allows

For each candidate, write what the three origins would report if all were correct. Compare with the observed amount and the two names, in that order. Keep the candidate if it needs **at most one** wrong answer. This test is sufficient as well as necessary. For a surviving candidate, take it as the issued edition and let the one differing origin, if any, give the observed answer. That produces the entire observation.

| Observed reports | Differences from J | Differences from K | Differences from L | What follows |
| --- | ---: | ---: | ---: | --- |
| 160, L, L | 2 | 2 | 1 | L was issued. Its quarter was 170. |
| 160, J, K | 1 | 1 | 3 | J or K was issued. The quarter was 160. |
| 170, J, K | 2 | 2 | 2 | No edition fits the assumptions. |

In the first row the summary can be wrong and both copies can reproduce it faithfully. In the second, a file containing just the quarterly figure could have identical bytes under both histories. The first-quarter amount remains unresolved. Even a reviewer known to have used the issued edition could have used J or K.

In the last row, check the candidate list, the identity of the event, how the reports were made and the limit on errors. Picking the most frequent printed amount would hide a contradiction. Nor does the contradiction establish that nothing was issued.

## 3. All eighteen readings

There are two possible summaries and three possible names in each of two distinct records. Count both orders when the names differ.

| Names in the two records | Readings | Reasoning |
| --- | ---: | --- |
| Same name twice | 6 | Both names cannot be wrong. The named edition survives either summary. |
| J and K, either order | 4 | A summary of 160 allows both editions. A summary of 170 leaves none. |
| L and one of J or K, either order | 8 | One name must be wrong. The summary must be right and picks the matching name. |

Thus **14** readings identify one edition, **2** settle only the quarter and **2** contradict the premises. Every consistent reading settles the quarter. These counts describe the possibilities. They do not measure how often a publisher makes a mistake.

## 4. One answer is unavailable

Now the reader can consult only the summary and the dispatch register. The receipt is out of reach. Suppose one of the two remaining origins could still be wrong.

| Summary | Dispatch name | Possible editions | Possible quarter, millions |
| ---: | --- | --- | --- |
| 160 | J | J, K | 160 |
| 160 | K | J, K | 160 |
| 160 | L | J, K, L | 160 or 170 |
| 170 | J | J, L | 160 or 170 |
| 170 | K | K, L | 160 or 170 |
| 170 | L | L | 170 |

For the third row, if the register is right, L explains the two reports with a wrong summary. If the summary is right, J and K each explain them with a wrong name. Losing just the receipt from the opening example leaves **every edition possible**.

Two changes of premise lead to different conclusions.

- If loss of a record itself uses up the only permitted failure, both surviving records must be correct. The third row is then inconsistent. A reader losing permission to see a record gives no such assurance about the surviving records.
- If one mistake could affect both names, even the original five reports can leave the amount open. The two L entries could repeat one mistaken name for a release of J or K. Alternatively, the summary alone could be wrong about L.

## 5. One more question

Return to all three original origins with no missing reports. A custodian can consult a fourth, separately created record of the issuance. The same limit of at most one mistaken origin applies **across all four**. Which single yes-or-no question would always let the analyst identify the edition when the assumptions hold?

Ask **“Was the issued March total 130 million?”** The correct answers are no for J, yes for K and no for L.

- J and K already differ in the two name records. The March answer gives a third difference.
- J and L, and likewise K and L, already differ in the summary and both names.

For any pair, at least three correct answers differ. To explain the same observed reports with either edition, each difference would have to be a mistake under at least one of the two explanations. They can account for at most two differences between them. So two different editions cannot both fit.

Check the count another way. There are now 36 possible readings. For each edition there is one wholly correct reading. A single error can change the amount in one way, either of the two names in two ways each, or the March answer in one way. That gives seven readings per edition. The three sets are disjoint, so 21 identify an edition and the other 15 contradict the premises.

Asking a new origin to confirm the **quarter** again would still leave J and K together in the second row of section 2 if it answered 160. Deriving the March answer from the dispatch name would also fail. If the reports were 160, J, K and the derived answer were no, a single false dispatch name could explain both the J entry and the negative answer when K was issued.

A separate inquiry costs time and may reveal more than the analyst is entitled to know. If only the quarter is needed and all editions consistent with the reports agree on it, the name may add nothing to that task. Before using a historical result, distinguish what can be reconstructed from what the reader may inspect, quote or send today. Identifying an edition cannot restore a missing workbook or authorize another distribution.

## Related reading

- [Recovering release decisions](06-Recovering-release-decisions.md) asks what can be inferred when the register of choices is lost.
- [Verifying a delivered statistical edition](../../01-Stratbox/06-Release-and-receipt-evidence/01-Verifying-a-delivered-edition.md) separates the selected issue, its calculation and its delivery.
- [Recovery after loss of a store](../../06-Plugins/02-Provider-guarantees-and-limits/04-Recovery-after-loss-of-a-store.md) tests whether the identified members are still available.
- [Resuming a decision from a compact record](../../05-Mobile/02-Constrained-participation/02-Resuming-a-decision.md) distinguishes a historical inquiry from a new decision.
