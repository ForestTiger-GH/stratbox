# Coverage after successive omissions

**Three sources can survive for three checks and still leave one check without evidence.** Every check can even have an eligible source. The problem arises when two checks must draw on different sources and only one of the survivors qualifies for either of them.

An analyst wants to know whether a quarterly review will remain possible under the stated rules for preparing and transferring a report. The answer depends on which sources can disappear together and when the analyst must commit to a choice. The example uses hypothetical rules. All the counts below describe possible selections, without assigning a probability to any of them.

## Contents

1. Follow two permitted omissions and a later loss.
2. Count the different sets the reader could receive.
3. Find the weakest group of checks.
4. Calculate the exact guarantee for a larger review.
5. Compare protection at one stage, both stages and after arrival.
6. Establish what an actual recipient could use.

## 1. Three checks and six sources

Consider a comparison of loan balances. The reviewer wants to check the opening balance, the closing balance and a change of perimeter. A rule for this review requires a **different source for each check**. This prevents a single statement with the same classification error at both dates from serving as both checks. The rule concerns evidence for a review. Calculating the change from two figures in the same statement is a different task.

Assume that six identified records come from six distinct eligible origins. The dates, definitions and units have already been checked. Records a and b each give both balances. The other records have narrower uses.

| Check | Eligible records |
| --- | --- |
| U, opening balance | a, b, c |
| V, closing balance | a, b, d |
| W, perimeter change | e, f |

Allow these choices, including the choice to omit nothing.

1. When preparing the report, leave out at most one record from {a, b} and at most one from {c, d, e, f}.
2. In transfer, leave out at most one of the **remaining** records from {c, d}. Nothing else can disappear. An omitted record cannot reappear.
3. On receipt, inspect what survived and then assign the checks.

Consider two histories. Both obey the rules. Both leave three records.

| Omitted at preparation | Omitted in transfer | Available to the reviewer | Result |
| --- | --- | --- | --- |
| b, e | d | a, c, f | Give c to U, a to V and f to W. |
| b, d | c | a, e, f | U and V both need a. One must go without. |

In the first row assigning a to U immediately would also leave V without evidence. Changing the assignment solves that case. No reassignment can solve the second. Allowing the same source to serve twice would change the answer again.

## 2. How many different sets can arrive?

Count the possibilities for a and b separately. There are three choices, keeping both or losing just one. For the other four, there are five choices at preparation. Keeping both c and d leaves three possible transfer choices. Omitting one of them leaves two.

| Preparation within {c, d, e, f} | Preparation choices | Transfer choices per preparation | Histories |
| --- | ---: | ---: | ---: |
| Omit nothing, e or f | 3 | 3 | 9 |
| Omit c or d | 2 | 2 | 4 |

There are 3 × (9 + 4) = **39 histories**. Several leave the same evidence. For the last four records the different omissions are the empty set, four singletons and five pairs. The pairs are cd, ce, cf, de and df. Losing both e and f is impossible. The reviewer can therefore see 3 × (1 + 4 + 5) = **30 distinct sets** across the six sources.

At least one of a and b remains and at least one of e and f remains. If both a and b remain, split them between the balance checks. If only one remains and at least one of c and d survives, use the date-specific record for its date and the shared record for the other. Failure requires losing c and d **and** exactly one of a and b.

This gives two failed sets of omissions, acd and bcd. Either c or d can go first, so four histories fail. A list of surviving files alone may identify the shortage without locating the stage that caused a particular absence. Neither 2 out of 30 nor 4 out of 39 is a measured failure rate.

## 3. Which group of checks is short?

For each group take the union of its eligible records, counting each record once. Subtract the largest possible number of omissions **inside that union**. The result is the least supply the group can have. Compare that number with the number of checks.

| Group | Eligible union | Most lost from it | Least left in it | Checks | Surplus |
| --- | --- | ---: | ---: | ---: | ---: |
| U | abc | 2 | 1 | 1 | 0 |
| V | abd | 2 | 1 | 1 | 0 |
| W | ef | 1 | 1 | 1 | 0 |
| U, V | abcd | 3 | 1 | 2 | −1 |
| U, W | abcef | 3 | 2 | 2 | 0 |
| V, W | abdef | 3 | 2 | 2 | 0 |
| U, V, W | abcdef | 3 | 3 | 3 | 0 |

For U alone at most one of a and b can disappear. Both a and c can disappear. That gives the exact maximum of two. For U and W together, omit a and e at preparation and c in transfer. That attains the maximum of three. Swap c for d to check V and W. The failed balance pair is invisible to every single-check test and to the total.

The rows can have different worst histories. To defeat a guarantee for **every** permitted history it suffices to find **one** group and **one** permitted history in which that group is short. There is no need to realise all seven worst cases together.

## 4. An exact test for distinct evidence

Take a finite roster of records and a finite nonempty list of checks. Each check needs one eligible record and any record can serve at most one check. Fix eligibility before examining possible losses. A loss allowance can remove at most one record from a stated list, with no obligation to use it. Represent a quota of two omissions from a list by two such allowances. The lists may overlap. The only interaction is that the same record cannot be removed twice.

### Count what can disappear

For a nonempty group of checks G, write N(G) for its union of eligible records. Match the available omission allowances to different records in N(G), using only the listed choices. Find the largest possible number of pairs, L(G).

Each actual loss within the union uses one allowance and one record. Conversely, every matching can be carried out in stage order. Each assigned record is still present when its turn arrives, and the unused allowances can be skipped. Thus L(G) is exact. A greedy assignment can understate it. If the first allowance permits a or b and the second only a, using a first loses just one. Choosing b first permits both losses.

The least supply is |N(G)| − L(G). Define the group's **surplus** as that supply minus |G|.

**Every allowed history admits a full assignment after arrival if and only if every nonempty group has nonnegative surplus.**

### Why the group test suffices

For a fixed set of surviving records, start with any assignment of distinct eligible records to some checks. From an uncovered check follow eligible choices to records, then from an occupied record to its present check. Repeat with all newly reached checks. If an unused record is reached, reverse the choices along the path. This covers one more check while keeping all previously covered checks supplied.

If no unused record is reached, every record eligible for the reached checks is already assigned to another reached check. The starting check still has none. The group has fewer records than checks. This proves that a nonnegative difference for every group suffices for this fixed set. The same search for additional pairs also computes L(G), using allowances in place of checks.

Search from all uncovered starting points before stopping. If there are k uncovered starts and none reaches a free record, combine their reached sets. Every reached record is occupied and its partner is reached. Every reached check except those k starts was reached through its own partner. The group is short by exactly k, so no assignment can cover more checks. This also proves maximal size for the omission calculation.

Now take any allowed history. Each group's actual supply is at least its least supply. Thus the group test supplies the desired assignment in that history. Conversely, a negative row gives a concrete failing history by taking the matching of omissions that attains the row.

### How many checks can still be guaranteed?

Take the largest shortage over the rows, or zero if none is short. Call it D. In some history at least D checks must be left open if D is positive. For the other direction, add D hypothetical records that can serve any check and cannot be lost. They raise the supply of every nonempty group by D, so the enlarged problem always has a full assignment. Drop those hypothetical records from the assignment. At most D checks have lost their evidence.

In this example D is one. Two checks can always be covered. For example, U and W always draw on disjoint, nonempty sets. The records chosen for them can vary. This bound does not give permission to skip a mandatory check.

For q checks the direct group test has $2^q - 1$ nonempty groups. With 20 checks that is 1,048,575. A single witnessed shortage can settle a refusal early. Passing just the groups examined before a search limit leaves the full guarantee open.

## 5. Which records should be protected?

Suppose a protected record must survive both ordinary stages. All other permissions stay the same. The answer changes with the promise to the reviewer.

| Promise | Fewest protected records | One choice |
| --- | ---: | --- |
| Assign the three checks after seeing what arrived | 1 | c |
| Name a fixed record for each check in advance | 3 | c for U, a for V, e for W |
| Assign after arrival and tolerate one further arbitrary loss | 4 | c, d, e, f |

### Choose after arrival

Protect c. Use it for U, any surviving a or b for V and any surviving e or f for W. Protecting d instead works by exchanging the two dates. These are the only single records that work. Protecting a leaves the omission bcd possible. Protecting b leaves acd possible. Protecting e or f leaves both failures possible.

The stage matters. With c protected only during preparation, omit b and d, then c. With c protected only during transfer, omit b and c first, then d. Both end with a, e and f.

### Name each record in advance

Each unprotected record can be omitted on its own. A fixed assignment must therefore use three different protected records, with one eligible for each check. Naming three protected records without checking eligibility can still fail. For example, a, b and c leave W unprotected. With c alone guaranteed, the flexible assignment works precisely because the reviewer can change the other two choices.

### Survive one more loss

After ordinary preparation and transfer, let one more record disappear from anywhere, **even from the protected records**. This additional loss is outside the earlier protection. A zero surplus now leaves the review exposed. Each nonempty group needs a surplus of at least one. Otherwise, in a history where a group has just enough records, losing any one of them defeats coverage.

Both e and f must survive the ordinary stages. If either is unprotected, remove it in preparation and lose the other later. The pair U and V also needs at least three ordinary survivors among a, b, c and d. If any two of these four are unprotected, both can disappear unless they are a and b. A choice from {a, b} and a choice from {c, d} can go in preparation. The pair c and d can go in different stages. Thus at least two of the four must be protected. With exactly two protected the only safe pair is c and d.

Protecting c, d, e and f suffices. At least one of a and b remains. If the extra loss takes c or d, use the surviving shared record for that date. If it takes e or f, use the other for W. If it takes a or b the two date-specific records remain. This proves both the minimum of four and the unique four-record choice.

More generally, once all surpluses are nonnegative, the smallest surplus equals the greatest number of additional arbitrary record losses the review can always tolerate. Losing that many removes at most the surplus of any group. To show failure with one more, take a group with the smallest surplus, realise its worst ordinary history and remove that many plus one from its remaining eligible records. At least that many are present because the group has at least one check.

## 6. What actually reached the reviewer?

An allowance to omit a file does not establish that it went missing. After receipt, identify the accepted edition, observed copies, original sources and all unsatisfied or uncertain transfers. For a known roster of surviving records, match the checks directly. If several histories remain possible, show an assignment for each or identify the history that still threatens the decision.

Revisit the assumptions before using the bound.

- A CSV and a workbook made from the same statement may give two ways to open it. They still give one origin for this review.
- A single lost archive may remove several records together. One allowance that deletes a single record understates that exposure. If the second stage must compensate for an earlier omission, independent allowances can instead overstate the loss.
- If the reader needs a complete pair of files to perform one check, treating either file as sufficient changes the question. If one record can legitimately serve both dates, the distinctness restriction may be too strong.
- A file that cannot be attributed, opened or interpreted may fail eligibility before counting begins. A complete delivery under the sender's rules cannot settle a stricter reading requirement.

In the failed example the useful report names the two balance checks, the sole source left for them and the allowed omissions that produced the shortage. Another perimeter record would raise the total while leaving exactly that shortage.

## Related reading

- [Count substitute and supplementary rows](03-Coverage-with-substitute-and-supplementary-rows.md).
- [Interpret a completion marker](05-Required-transfers-and-completion-markers.md).
- [Check routes that need several inputs together](../08-Goals-and-result-evidence/03-Alternative-routes-and-joint-constraints.md).
- [Distinguish a usable subset from unresolved work](../08-Goals-and-result-evidence/04-Partial-results-and-unresolved-members.md).
