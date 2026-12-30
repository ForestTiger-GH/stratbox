# Institutional shares from territorial counts

**Two tables can agree on every common total and leave one bank's share anywhere from zero to the entire market.** The missing quantity is a count that identifies both the institution and the kind of office. A regional total for that kind and a bank total for other kinds can each be accurate.

Consider one question that can arise when daily bank files and monthly territorial files sit together. How many mobile offices belong to Bank A? All names, counts and restrictions below are invented. The examples distinguish evidence for an exact share from evidence strong enough to settle a comparison.

## Contents

1. Read the categories before joining the files.
2. Construct two allocations that preserve both tables.
3. Derive attainable bounds from independent restrictions.
4. Test a majority claim with one extra subtotal.
5. Identify what the records and an accompanying statement can support.

## 1. The category behind a total

Suppose an archive holds the following two tables. Grant an unusually favourable case. Both describe the very same instant, the two banks exhaust the population, the territories partition the country and each mobile office belongs to exactly one bank and one territory. All counts are exact.

The first table counts staffed permanent offices, including branches. Here **Total** means head offices, branches and other permanent offices together. Mobile offices are a separate category.

| Territory | Bank | Head offices | Branches | Other permanent offices | Total |
| --- | --- | ---: | ---: | ---: | ---: |
| North | A | 1 | 1 | 16 | 18 |
| North | B | 0 | 1 | 1 | 2 |
| Centre | A | 0 | 1 | 17 | 18 |
| Centre | B | 1 | 0 | 1 | 2 |
| South | A | 0 | 2 | 16 | 18 |
| South | B | 0 | 1 | 1 | 2 |

The second table counts offices by territory.

| Territory | Head offices | Branches | Other permanent offices | Mobile offices |
| --- | ---: | ---: | ---: | ---: |
| North | 1 | 2 | 17 | 4 |
| Centre | 1 | 1 | 18 | 5 |
| South | 0 | 3 | 17 | 3 |
| Country | 2 | 6 | 52 | 12 |

All nine common detail counts agree after adding the two banks. Across the country they account for all 60 units in the first table. Subtracting these categories from that table's totals produces zeros everywhere. The residual measures how much of a **permanent** total remains unexplained. It says nothing about mobile offices.

## 2. Two networks with the same reported figures

Bank A operates 54 of 60 permanent offices. Applying its 90% share to all 12 mobile offices would give 10.8. A proportional allocation might serve as an explicit estimate under a model. Rounding it to 11 does nothing to establish actual ownership.

Let A's mobile counts in North, Centre and South be x, y and z. B owns the respective remainders 4 − x, 5 − y and 3 − z. All of the following preserve **every cell** in the two tables.

| A's mobile counts | B's mobile counts | A's national share |
| --- | --- | ---: |
| 0, 0, 0 | 4, 5, 3 | 0% |
| 2, 3, 1 | 2, 2, 2 | 50% |
| 4, 5, 3 | 0, 0, 0 | 100% |

There are 5 × 6 × 4 = 120 feasible assignments. Every integer numerator from 0 to 12 is possible. Fill North up to four, then Centre up to five, then South. The requested denominator is known. A second table with more detailed counts of the other categories cannot supply the missing attribution.

Joining on territory alone repeats each mobile count twice. Summing the joined column would give 24. Keeping the national row in the territorial detail would already have doubled the count before the join. Removing duplicates by the **number** would introduce a different error whenever two territories happened to report equal counts.

## 3. Restrictions that actually concern mobile offices

Suppose a separate, complete roster sets certified upper limits on the mobile units each bank can operate on that date. These limits apply simultaneously. Assume no shared national cap, cross-territory dependence or other condition. For a territorial total m and limits a and b, A can have at most the smaller of m and a. It must have at least the larger of zero and m − b.

| Territory | m | A limit | B limit | A's feasible counts |
| --- | ---: | ---: | ---: | --- |
| North | 4 | 4 | 1 | 3 or 4 |
| Centre | 5 | 3 | 3 | 2 or 3 |
| South | 3 | 2 | 2 | 1 or 2 |

Each lower choice gives B exactly its limit. Each upper choice also leaves a feasible remainder. A's country total lies between 6 and 9 inclusive. The eight possible assignments have totals 6, 7, 8 and 9 with multiplicities 1, 3, 3 and 1. Start at the three lower choices and raise any subset by one. This construction proves attainability. With a joint restriction, test complete allocations before adding individual extremes.

A **strict majority** means more than six. Seven of the eight assignments satisfy it. The eighth is a valid counterexample. There is no probability model that makes all eight equally likely merely because we can list them.

## 4. A decisive subtotal

A separate count now establishes that Bank A operates six mobile offices in North and Centre together. The only possible pairs are (3, 3) and (4, 2). Either can combine with one or two in South.

- A has seven or eight of the twelve mobile offices. It has a strict majority.
- The exact share is still open. At least two thirds is true for eight and false for seven.
- At least three quarters is false in every surviving allocation. A stronger, undefined adjective such as “overwhelming” has no unique numerical test here.

A total of five across those two territories would instead force (3, 2) and leave six or seven nationally. A total of eight would contradict the upper limits. No conclusion follows from an empty set of feasible assignments until the conflict is resolved. If the national count itself is zero, a percentage share has no positive base.

## 5. Scope of the evidence

First check the reporting instant. The day a bank table was captured can differ from the date its counts describe. A monthly table can have an official reference date and a different publication day. Next check whether the categories are exclusive, whether any mobile office can serve more than one territory and how the publisher handles transfers. A dash may leave a count unknown. A country line may include units beyond the territories shown. Each departure changes the calculation.

The two compact records tables can remain useful together. Their date and table names help the reader find the pair. Keep the distinctions that vary within each table. If an authorised source supplies the missing ownership breakdown, establish its date, coverage and relation to the same total before use. An aggregate bound can sometimes answer the narrower question without disclosing any individual assignment.

A note explaining which offices count defines a population. A note saying one bank operates most of them makes a claim about that population at a time. Even a perfectly preserved sentence and a correct national figure leave the second claim open until the numerator or a decisive bound is established.

## Related reading

- [Two counts from a common population](02-Bounds-on-membership-and-change.md)
- [The daily and monthly office tables](../07-Data-roles-and-transformations/07-Compact-records-and-table-identity.md)
- [A definition used in a later issue](../10-Methodology-and-evidence/04-Dated-statements-and-restatements.md)
