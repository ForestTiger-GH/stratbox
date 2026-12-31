# Recovering a residual category

An analyst adds the eight district amounts headed **Other** and gets 88. The national row headed **Other** shows 8. In this example the first comparison to make is **88 against 80**. Whether even that difference can be explained by rounding depends on the individual entries.

A residual category contains what remains after the named categories have been taken out. The national table names individual industries. The district tables name whole sections of industries. Start with the membership of each remainder.

## Contents

1. Reconstruct the two groups and the amount to compare.
2. Check an eight-unit discrepancy, including a printed zero.
3. Test a proposed list with six questions.
4. Allow for a wrong reply.
5. Recover an unknown list with sixteen questions and check the minimum.

## 1. Which classes enter Other?

Use one date, portfolio, measure, unit and industry classification. The eight districts partition the country. Every exposure has one district and one industry class. Each class belongs to exactly one section. The following example uses 88 classes in 21 sections and hypothetical amounts.

The national table prints an individual line for every class except 80, 84, 87, 88, 96, 97, 98 and 99. These eight go into national Other. Each district reports sections A through M, P and R individually and pools the rest. The two remainders are related as follows.

| Section in district Other | Also in national Other | Individually reported at national level |
| --- | --- | --- |
| N | 80 | 77, 78, 79, 81, 82 |
| O | 84 | — |
| Q | 87, 88 | 86 |
| S | 96 | 94, 95 |
| T | 97, 98 | — |
| U | 99 | — |

The district remainder contains **sixteen classes**. Add the eight individual national lines in the last column to national Other once. With eight individual amounts of 9 and a national remainder of 8, the comparable printed sum is 80. The district side has eight terms. The national side has nine. The accounting identity concerns their underlying amounts.

Check the section list for **each district and measure**. One missing heading in the last district could still appear in the union of headings from all the sheets. A missing row can mean an omitted observation, a change to the residual or a different layout. Obtain the rule for that issue before assigning it. The same applies if one of the eight national lines is blank.

An exact agreement can hide a wrong list. Suppose every class has one unit in every district. Each district remainder totals 16 and the national comparison gives 64 + 8 × 8 = 128. Replace Q in the district remainder by A, also of size three. The totals still agree. Classes 87 and 88 have disappeared from the district remainder along with 86. Three different classes have taken their place.

## 2. Can rounding explain the gap?

Assume nonnegative amounts divisible into arbitrarily small parts. Each line rounds separately to the nearest whole unit with halves rounded up. A printed 11 admits amounts from 10.5 up to but excluding 11.5. A printed zero admits amounts from zero up to but excluding 0.5.

| Figures on the extract | Sum as printed | Interval for the hidden sum |
| --- | ---: | --- |
| Eight national lines of 9 plus one of 8 | 80 | [75.5, 84.5) |
| Eight district lines of 11 | 88 | [84, 92) |
| One district zero, three 12s and four 13s | 88 | [84.5, 92) |

The first district list fits. Take 10.5 for each district, 9.45 for each of the eight individual national amounts and 8.4 for national Other. Both sums are 84. The second district list fails. Its smallest possible total is the **excluded** national upper endpoint. The zero removes half a unit of downward room.

For a reproducible test, take a list of n printed terms with sum P and z printed zeros. The smallest hidden sum is P − (n − z)/2. The upper limit is P + n/2, excluded. Every intermediate sum can occur. Starting at each lower endpoint, use the same fraction of each line's available width. As that fraction increases from zero toward one the total covers the entire interval.

Compare the larger printed sum with the smaller one. In this eight-against-nine comparison, count zeros **on the larger side**. Its lower limit must be strictly below the smaller side's upper limit. In symbols, with gap g and that zero count z,

**2g < 17 − z.**

The other direction of overlap already holds. With no zeros the largest possible integer gap is eight. With one or two it is seven. With three or four it is six. With different numbers of lines replace 17 by the total number of lines on both sides. For another common step, first express all quantities in units of that step.

If all crossings are allowed, overlap suffices for these margins alone. Choose amounts on each side giving a common positive sum T. Allocate to each crossing the district amount times the national category amount divided by T. Summing by either dimension recovers the chosen amounts. The national pool can be divided among its classes when there are no other restrictions. For T equal to zero every entry is zero.

Other published totals, indivisible contracts, a prohibited crossing, a signed adjustment or a different rounding convention can change the result. A failed test challenges the joint assumptions. It does not locate the faulty line. A successful test leaves the membership question open.

### When a numerical check misses a possible total

A reviewer might try integer multiples of 1/m to check the arithmetic. For these **eight and nine lines**, every integer m of **17 or more** preserves the answer for every pair of lists. Every smaller positive m misses some compatible lists. This bound concerns an artificial search for a witness under the same rounding rule. Actual amounts confined to particular denominations have their own model.

Keep the national list totaling 80. Take two district zeros, five 14s and one 17, totaling 87. The hidden sums overlap from 84 through values strictly below 84.5.

- In fifteenths, each positive district figure can be reduced by 7/15 and each national figure increased by 7/15. Both sides reach 84.2.
- In sixteenths, the district minimum is 84. The national maximum is 80 + 9 × 7/16 = 83.9375. An extra subdivision has lost the witness. The new grid leaves out most of the old one.

To see the exact limit, work in ticks of 1/m. Each line allows consecutive integers. Every integer between the smallest and largest possible sum is attainable by increasing one entry at a time. If the two lists have a common tick sum, it can also be allocated to unrestricted crossings. Fill one row and one column at a time with the smaller of their remaining totals. At least one of the two is exhausted at each step.

Whenever the continuous test passes, either lower endpoint is at least half a unit below the opposite upper limit. This follows because all endpoints are integers or half-integers and the overlap is strict. Check both directions after moving to ticks.

- **Even m.** The lower endpoints are available. Each upper limit loses 1/m per line because the limit itself is excluded. The largest possible loss on one side is 9/m, at most half a unit from m = 18 onward.
- **Odd m.** The lower endpoint rises by 1/(2m) per positive line. The upper limit falls by 1/(2m) per line, including zeros. The total loss across the two ends being compared is at most 17/(2m), at most half a unit from m = 17 onward.

Equality after these adjustments is allowed because both adjusted endpoints are attainable. For necessity return to eight 11s against the national 80. The available margin is exactly half a unit, all entries are positive and the excluded upper limit belongs to the nine national lines. Both loss bounds are attained here. Every smaller grid size fails this example. A grid witness always supplies a continuous witness. The possible error runs in the other direction.

## 3. Six questions about a proposed list

Suppose the district definition has been separated from the figures. Reliable information says the remainder covers sixteen classes in whole sections. A colleague proposes N, O, Q, S, T and U. You can ask whether one specified class belongs to the remainder. Each answer concerns a single unchanged district definition. A trusted complete list would settle the question directly.

The numbers of classes in the available sections are as follows.

| Classes per section | Sections |
| ---: | --- |
| 1 | D, L, O, P, U |
| 2 | I, T |
| 3 | A, F, G, K, Q, S |
| 4 | E, R |
| 5 | B, H |
| 6 | J, N |
| 7 | M |
| 24 | C |

Ask about **80, 84, 87, 96, 97 and 99**. Each represents a different proposed section. Six yes answers imply that all six sections are included. Their sizes sum to 6 + 1 + 3 + 3 + 2 + 1 = 16. Nothing else can fit. A single reliable no rules out the proposal. Knowing that all eight national residual classes are included would also suffice, with two redundant checks.

Why can five questions fail? Any one of the following exchanges preserves both the class count and the section count.

| Proposed section | N | O | Q | S | T | U |
| --- | --- | --- | --- | --- | --- | --- |
| Possible replacement | J | D | A | F | I | L |

The six pairs use twelve distinct sections. The proposal and one exchange differ only on that pair. On a run that agrees with the proposal, each question can rule out at most one of these six particular rivals. Even choosing the next question after hearing the previous answer requires six in the worst case.

If the publisher may split a section, a yes for class 87 says nothing decisive about 86. Even inclusion of the entire national eight then leaves eight more classes to choose among eighty.

## 4. One erroneous reply

Keep the proposed list. Suppose at most one reply in the entire examination can be wrong, including repeated questions. Count each received yes or no once.

- **Questions fixed in advance need eighteen replies.** Ask each of the six three times and use its majority. For necessity, consider each exchange in turn. If at most two replies would change under that exchange, the same received answers could be within one error of either list. With two differing replies, take one from each. Each of the six disjoint pairs therefore needs at least three questions.
- **Questions chosen as replies arrive need at most thirteen.** Ask each twice. If a pair of replies disagrees, ask a third time. Only one disagreement is possible under the assumption.

Thirteen is sometimes necessary. On the path of truthful replies for the proposal, each of the six exchange pairs needs at least two questions. Otherwise the exchanged list could imitate the proposal with one error. When the last pair would get its second question, give the answer for the exchanged list instead. At least twelve questions have now been asked. Each list explains the replies with one error. A further question is essential.

More generally, with at most b wrong replies, the sharp counts are 6(2b + 1) fixed or 6(b + 1) + b adaptive. For the fixed case, the two lists must differ on at least 2b + 1 answers in each pair. With fewer, split the differences so that each list explains the replies within budget. For the adaptive case, continue on each proposed section until one answer occurs b + 1 times. At most b replies overall can be on the losing side. To see the lower bound, take the last exchange pair to reach b + 1 questions on the truthful path. Every other pair has already received at least b + 1 questions. After the first b truthful answers on that last pair, reply in favor of its rival for the next b questions on that pair. Give truthful replies elsewhere. Both lists remain possible through those 2b answers on the pair, so one further distinguishing question is needed.

An unanswered question supplies no vote. A repeated lookup in the same mistaken list can return the same error every time. In that case the assumed error budget needs justification before these counts have any practical meaning.

## 5. Sixteen questions when the entire list is missing

Now remove the proposed list. Any union of whole sections covering sixteen classes is possible. Assume truthful replies and choose the questions in advance. The task is to recover **which** union the district used.

To count the alternatives, begin with the empty list. For each section in order, keep every list so far and also make a copy with the new section whenever its addition fits within sixteen classes. At the end keep only lists totaling sixteen.

| Number of sections | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Possible lists | 20 | 345 | 1,674 | 2,970 | 2,266 | 709 | 52 |

There are **8,036** possibilities. Even knowing that six sections are present leaves 2,970.

### A set of questions that always works

Skip C because its 24 classes cannot fit. Also skip A, B, J and M, of sizes 3, 5, 6 and 7. Ask about one class in each of the other sixteen sections. Subtract the sizes of all confirmed sections from sixteen.

| Remaining classes | Sections to add |
| --- | --- |
| 0 | None |
| 3, 5, 6, 7 | A, B, J, M respectively |
| 8, 9, 10 | A and B, A and J, A and M respectively |
| 11, 12, 13 | B and J, B and M, J and M respectively |
| 14, 15, 16 | A B J, A B M, A J M respectively |

The only two larger subset sums are 18 and 21. Every possible remainder has one explanation. For example, if the answers establish exactly O, Q, S and T among the asked sections, they account for nine classes. The remaining seven imply M. A remainder of four would contradict the assumptions.

### Why fifteen fixed questions can fail

As a direct check, consider every choice of fifteen of the 21 sections. For each choice record just the yes or no answers for every one of the 2,970 six-section lists. Every choice leaves at least two lists with identical answers. The argument below proves the collision without requiring a search.

Fifteen questions leave at least five unasked sections of sizes one through seven, even after excluding C. Choose any five. We can make two lists of six sections totaling sixteen that differ only among these five.

**If two sizes agree**, exchange the two sections. Complete the list with five common sections using the following sizes. Each row leaves enough distinct sections of the necessary sizes after removing both alternatives.

| Size exchanged | Sizes of five common sections |
| ---: | --- |
| 1 | 3, 3, 3, 3, 3 |
| 2 | 1, 1, 3, 3, 6 |
| 3 | 1, 3, 3, 3, 3 |
| 4 | 1, 2, 3, 3, 3 |
| 5 | 1, 1, 3, 3, 3 |
| 6 | 1, 1, 2, 3, 3 |

**If all five sizes differ**, two different pairs have the same sum. Here is why. Suppose all pair sums differed. There are ten positive pair differences but only six possible distances from one through six. Two pairs at the same distance must share an endpoint, since disjoint pairs a, a + d and c, c + d would give a + (c + d) = c + (a + d). Sharing an endpoint puts three sizes in arithmetic progression. A third pair at that distance would give two disjoint pairs. Each repeated distance therefore needs a middle size. Two progressions with the same middle would again give equal pair sums from their outer terms. Only three of the five sizes can be middle sizes. This allows at most six first occurrences and three repeats, short of ten.

Equal sums among distinct sizes use disjoint pairs. Their common sum lies between 5 and 11. Exchange the two pairs. Four common sections must supply between 5 and 11 classes. The following choices remain available because the exchanged sizes are all distinct.

| Classes still needed | Sizes of four common sections |
| ---: | --- |
| 5 | 1, 1, 1, 2 |
| 6 | 1, 1, 1, 3 |
| 7 | 1, 1, 2, 3 |
| 8 | 1, 1, 3, 3 |
| 9 | 1, 2, 3, 3 |
| 10 | 1, 3, 3, 3 |
| 11 | 2, 3, 3, 3 |

In either case the answers to every planned question agree for two different valid lists. Sixteen is therefore the exact minimum for a fixed set of reliable questions, even if the number of sections is known to be six. The proof leaves open the cost of choosing questions adaptively to recover an arbitrary list.

For an actual comparison, keep the applicable classification, named sections by district and measure, issue, individual figures and rounding rule. When a list is available, take its complement directly. The question counts describe how much information can be lost when only part of that evidence survives.

## Related reading

- [Identification from rounded values](01-Identification-from-rounded-values.md) covers a single reported quantity and threshold claims.
- [Reconstruction from intersecting totals](02-Reconstruction-from-intersecting-totals.md) bounds a cell once the two partitions are known.
- [Territorial assignments and coverage](../03-Comparability-and-geography/03-Territorial-assignments-and-coverage.md) checks which geographic observations can fill each required position.
