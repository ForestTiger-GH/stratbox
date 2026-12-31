# Recovering earlier issues from archives

**Three archives can preserve every figure in a comparison and still leave one of the original pairs without a surviving copy.** An analyst who can recompute a ratio and a reviewer who must open the two inputs as issued together can need different files.

Suppose a team has eight saved packages. Each contains the two most recent eligible tables at the time of collection. The team has an independently checked inventory and can still read every package. Which ones would suffice for a later inquiry?

## Contents

1. Identify the material that has to survive.
2. Count the choices for eight packages.
3. Allow for a lost archive.
4. Find a minimum when each issue appears without a break.
5. Check what changes when an issue returns.
6. Compare the number of archives with their storage cost.

## 1. What must a reader recover?

Consider two series for one reference date. A and B are different issues of a loan balance. X, Y and Z are different issues of a funding balance. The balances are positive and comparable, in the same monetary units. The later issues are corrections. The letters identify the exact tables, including the basis needed to read the figures.

| Archive in collection order | Loans | Funding | Loans divided by funding |
| --- | ---: | ---: | ---: |
| 1 and 2 | A, 120 | X, 100 | 1.20 |
| 3 | A, 120 | Y, 110 | 12/11 |
| 4, 5 and 6 | B, 132 | Y, 110 | 1.20 |
| 7 and 8 | B, 132 | Z, 120 | 1.10 |

Each number from 1 through 8 identifies a separate archive. A repeated pair has the same two tables. Assume the inventory survives separately and binds each collection to its exact members. For the following questions any intact instance of a required table or pair is sufficient.

- **Separate issues.** Can a reader retrieve all five exact tables and use the inventory to reconstruct the four calculations? The reader may take the two tables from different archives.
- **Pairs as issued.** Can a reviewer open at least one original archive for each distinct pair? The reviewer must see both tables together in that archive.

If the obligation is to reproduce the exact enclosing file from each collection, even a second package with the same pair can be insufficient. Different notes, order, compression or signatures can matter. If the inventory is lost, the five tables alone leave open which of the six possible pairs were ever distributed. Even the displayed ratio 1.20 fits two different pairs.

## 2. How many choices are there?

Keep archives **2, 6 and 8**. They contain AX, BY and BZ. They supply every table. The inventory says A was once used with Y. Take A from 2 and Y from 6 to reproduce 120/110. The archive presenting AY together is missing.

The following counts include every subset that works, including sets with extra archives. Each archive can be kept or omitted, so there are 256 subsets to consider.

| Obligation | Smallest number kept | Choices of that size | All sufficient subsets |
| --- | ---: | ---: | ---: |
| Separate issues | 3 | 16 | 135 |
| Pairs as issued | 4 | 12 | 63 |

For separate issues, X needs one of 1–2, Y needs one of 3–6 and Z needs one of 7–8. These disjoint groups force at least three. They also suffice, since each X brings A and each Z brings B. The minimum gives 2 × 4 × 2 choices. Allow any nonempty subset of each group to get 3 × 15 × 3.

For pairs, split the middle group. AY needs 3 and BY needs one of 4–6. There are now 2 × 1 × 3 × 2 minimum choices, or 3 × 1 × 7 × 3 sufficient subsets altogether. Adding archive 3 to the original three is one solution.

## 3. What if one archive is lost?

Suppose any one retained archive can become unreadable. The others and the independent inventory remain usable. A required item must appear in at least two retained archives. With only one, loss of exactly that archive defeats the promise. With two, at least one remains.

For separate issues, keep **1, 2, 5, 6, 7 and 8**. X and Z each force both of their appearances. Y needs any two of four, so six archives are necessary and sufficient. There are six choices of the two middle archives, four choices of three and one choice of all four. That gives eleven sufficient subsets out of 256.

For pairs, even all eight fail the test. Loss of 3 eliminates AY. The loan figure 120 and the funding figure 110 can both survive. Their joint presentation does not.

More generally, to tolerate any f distinct archive losses, require f + 1 appearances of each item in different retained archives. The same necessity and sufficiency argument applies. Two paths to one object need a different failure model. One incident affecting a whole store may remove several archives together. When checking that promise, remove all affected copies together and recheck access to the inventory too.

## 4. A minimum for uninterrupted appearances

Write the collection numbers at which each required item was actually present. For the separate tables the ranges are A 1–3, B 4–8, X 1–2, Y 3–6 and Z 7–8. For a required pair take the intersection of its two ranges, provided both tables in the same archive suffice. A requested AZ would have an empty intersection.

Suppose every required item occurs on **one uninterrupted interval** of collection numbers. Every archive costs one place. Let each item have its own positive required number of appearances. For example, a replaceable input might need one while a particular correction needs two. Count only usable archives and their evidenced memberships.

1. Process the intervals by increasing last collection number. Ties can be taken in either order.
2. Count the archives already chosen in the current interval. If the count is enough, continue.
3. Otherwise add exactly the shortfall, using the **latest unchosen numbers inside the interval**. If the interval itself has too few numbers, the request is impossible.

For one loss, process X and choose 1 and 2. A is covered. For Y add 5 and 6. B is covered and Z still needs 7 and 8. Processing Z before B gives the same answer.

### Why latest works here

Start with any smallest sufficient set. Suppose it contains every choice made before the current interval. Earlier requirements are already met by those fixed choices. If the rule needs another two places now, this smallest set must contain at least two additional places inside the interval. The same argument applies to any shortfall.

Keep any of the proposed latest places already in the set. Exchange enough of the other unfixed places inside the interval for the missing proposed ones. Each replacement moves to the right. It remains in the current interval. A later interval containing the old place starts no later than that place and ends no earlier than the current interval ends. It therefore contains the replacement too.

The new set is just as small and meets every requirement. Repeating the exchange leaves a smallest sufficient set containing all the rule's choices. Since those choices already suffice, their count is minimal. The proof does not require the same number of copies for every item.

## 5. What if an earlier issue returns?

A table can disappear and return after a correction is withdrawn. Suppose the only required tables are A and X. Other tables may occupy their positions in the intervening archives.

| Required table | Archives containing it |
| --- | --- |
| A | 1 and 3 |
| X | 1 and 4 |

For one appearance each, archive 1 alone works. Choosing the latest appearance of the first table to finish gives 3 and then requires another archive for X. Moving from 1 to 3 lost an opportunity for X even though X's last appearance is later.

Replacing each set by its first and last numbers with everything in between is worse. That rule might claim archive 3 alone supplies both. Splitting each set into two mandatory intervals also changes the question. It would demand all of 1, 3 and 4.

For a small collection use the exact memberships. Form every subset of archives. For each item count the chosen archives that actually contain it. Discard a subset on the first shortfall and compare the sizes of the rest. This also reproduces sections 2 and 3. The number of subsets doubles with each additional archive.

A version can be absent from **every** latest-only package. A late May correction delivered after a June issue may never become the latest by issue date. Recovering it requires some other source. Its absence from all the packages does not establish that it was never delivered.

## 6. What if the archives have different costs?

Consider three archives. One required issue appears in 1–2 and the other in 2–3. One copy of each suffices. Archive 2 alone meets both obligations. If the costs of keeping the archives are 2, 8 and 2 units respectively, keeping 1 and 3 uses half the space of the one-archive solution.

For continuous intervals and one required appearance each, an exact cost comparison can avoid listing every subset. Add an empty position before the first archive and another after the last. Both cost zero. Consider jumping from one kept position to a later one, including these endpoints.

**Allow a jump only when no entire required interval lies strictly between its ends.** A jump from 1 to 3 is allowed in the example. Both intervals touch a kept end. Jumping straight from the empty start to 3 would miss 1–2.

Process the positions from left to right. Start at cost zero. At each position take the least accumulated cost among earlier positions with an allowed jump to it, then add the current cost. Record which earlier position gave that minimum. Trace back from the empty end. The calculation considers each possible last jump. A missed interval would have to lie entirely in a single gap, and any gap containing one would miss it. This proves that the allowed paths are exactly the sufficient choices.

The gap test presumes additive costs and one appearance per interval. With shared storage, protecting another archive can cost less than its standalone size. With a requirement for two copies, even a sequence with no missed interval can leave just one appearance. For a small case compare actual costs and counts on the exact subsets.

A minimum answers a question about a specified collection and permitted use. Before relying on it, check the selected bytes, associations, retention period and the reader's access under the stated losses. The calculation gives no authority to remove the other files.

## Related reading

- [Delivery order and retained revisions](05-Delivery-order-and-retained-revisions.md) explains when an old issue can become the latest delivery.
- [Recovery after loss of a store](../../06-Plugins/02-Provider-guarantees-and-limits/04-Recovery-after-loss-of-a-store.md) examines a loss that can remove several copies at once.
- [Detecting short-lived revisions](../../03-Engine/01-Authority-and-work-lifetime/04-Detecting-short-lived-revisions.md) considers which issues might have escaped observation altogether.
