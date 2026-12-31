# File checks under a shared budget

A review of three unchanged files confirms two of them. Give the reviewer one more unit of reading capacity and the next review may confirm **only the file skipped the first time**. Before treating a missing confirmation as evidence of a change, compare the files actually read and the cost of reaching each one.

This result concerns a particular way of sharing a limit. It matters, for example, when a calculation requires a table and two separate checks on it. A count of two cannot tell the analyst whether anyone checked the table.

## Contents

1. Reconstruct the reading rule and an exchange of two files.
2. Follow the loss of a confirmation when costs fall due during the review.
3. Find the largest possible decrease for a given list length.
4. Identify a payment rule that protects the count.
5. Calculate the budget needed for every file and test a change of order.
6. Reproduce the comparisons and interpret a gap in the evidence.

## 1. The share available to one file

Take a fixed list of distinct files in a fixed order. The reader has access to all of them. Each would match the expected content if checked. Sizes are positive whole units. A unit can be a byte. A short description gives the expected size and identifies the content to check. Reading the description has a fixed nonnegative integer cost, paid even if the file itself is skipped.

Measure the starting budget **after** reading the first description. Hold the list, charges and access fixed across passes. At each position, including the first, do the following.

1. With the current description paid for, take the remaining balance R and the number m of files still to visit, **including this one**.
2. Divide R by m and round down. A file of size s fits if this share is at least s + 1. The extra unit allows the reader to detect content beyond the expected end.
3. A matching file consumes s units. If the share is too small, skip the file and spend zero on its content. In either case move on, paying for the next description before working out the next share.

Each file gets one opportunity. Compare only passes that can visit the whole list with a positive balance after paying for each description. **Visiting every position and checking every file are distinct outcomes.**

Suppose the two sizes are 100 and 196 and the descriptions have already been paid for. With 201 units the first share is 100. The first file needs 101, so the second gets all 201 and passes. With 202 units the first share reaches 101. The first file passes, consumes 100 and leaves just 102 for the second. Both passes check one file. They have no confirmed file in common.

## 2. A loss of coverage at the next unit

Let A be a table of size 100. Files B and C contain separate controls and have sizes 98 and 196. Pay six units for the description of B and one for that of C, each just before calculating the corresponding share. The shares needed are 101, 99 and 197.

| Starting budget | Share for A | Share for B | Share for C | Files checked | Balance at end |
| ---: | ---: | ---: | ---: | --- | ---: |
| 301 | 100 | 147 | 196 | B | 196 |
| 302 | 100 | 148 | 197 | B, C | 1 |
| 303 | 101 | 98 | 196 | A | 196 |
| 304 | 101 | 99 | 99 | A, B | 99 |
| 401 | 133 | 147 | 196 | A, B | 196 |
| 402 | 134 | 148 | 197 | A, B, C | 1 |

At 302, skipping A leaves 296 after the next description. B consumes 98 and the final description consumes one. The remaining 197 is just enough. At 303, A consumes 100. The next description leaves 197 to split between two files. B misses by one. The final description takes one more, so C misses by one too. The 196 units left over could cover B, but its turn has passed.

**Why six units?** With three files, a one-unit increase can reduce the count only if it gains the first file and loses both later ones. At the first difference the larger budget always has the larger balance. If the first size is x, its admission must occur at exactly 3(x + 1). The smaller pass then has x − 1 more units than the larger one. To keep any advantage after it alone pays for B, the size of B must be at most x − 2.

For the larger pass to skip B, its share must be no greater than that size. If the next description costs d, dividing 2x + 3 − d by two and rounding down must give at most x − 2. Thus 2x + 3 − d is at most 2x − 3, so **d must be at least six**. This condition is necessary. It does not force a loss for every list.

The example attains six. More generally, use sizes x, x − 2 and 2x − 4 for any integer x at least three. Keep the two charges at six and one. At budgets 3x + 2 and 3x + 3 the last file receives 2x − 3 and 2x − 4 respectively. Only the former suffices. The two charges can be a vanishing fraction of the cost of checking all the files.

## 3. The largest possible drop

For a fixed order of n files, with n at least two, the count can fall by **at most n − 2** between two completed passes as the allowance increases. Until the first different decision, both have spent the same amount. At that decision the larger budget gains one check. Even if every later position favors the smaller budget, at most n − 1 checks can be lost.

The bound can be reached with a one-unit increase.

- Use a file of size n followed by n − 1 files of size one.
- Charge n(n − 1) + 1 for the second description and one for each subsequent description.
- Start at n(n + 1) − 1. The first share is n, so the reader skips the first file. After the second description, 2(n − 1) units remain. Every small file gets a share of two. Each consumes one and the next description, if any, consumes one.
- Raise the starting amount to n(n + 1). The first file now consumes n. Only n − 1 units remain after the second description. Every small file gets a share of one and is skipped.

Both passes end with one unit. The number checked goes from n − 1 to one. The construction permits an expensive description. Tighter limits on the charges change what can be proved.

## 4. A guarantee for the count

If all descriptions have been paid for in advance, increasing the budget can never reduce the count. The two-file example shows why **the identities can still change**. The argument for a one-unit increase also works when each later description costs at most one unit and both passes reach the end.

First follow one pass. Its share cannot decrease. With m files left and a positive share q, the balance is at least mq. A read consumes at most q − 1 and a skip costs zero. After allowing one more unit for the next description, at least (m − 1)q remains. A share of zero cannot fall further either.

Now follow two adjacent starting budgets together.

1. At their first different decision the pass with one extra unit pays s and the other skips. If s is one they now have the same balance and will agree thereafter.
2. Otherwise the payer falls behind by s − 1. Its share at the time of payment was at least s + 1 and cannot decrease. So its deficit is smaller than every subsequent share it will receive.
3. Identical decisions keep the difference unchanged. At the next disagreement only the pass with more money left can pay. The other skips, so the file size is at least the skipping pass's share. The payment therefore exceeds the entire difference in balances.
4. The payer is now the one behind, by less than the size just paid. Its own share was larger than that size. The same argument applies again.

The extra checks alternate between passes, starting with the larger budget. It gains either zero or one in the final count. With prepaid descriptions, every positive intermediate budget reaches the end, so the conclusion extends one unit at a time to any increase. With later charges the adjacent comparison assumes both passes finish.

## 5. The minimum budget for every file

For each position calculate the starting budget that would let the reader check this file **after checking all earlier ones**. Add three quantities.

- The sizes of all earlier files.
- All description charges through the current position, excluding anything paid before the starting balance.
- The number of files still to visit, including this one, multiplied by the current size plus one.

Take the largest of these sums. Every complete review must meet every one of them. Conversely, if the budget meets them all, the first file fits. Once all earlier files have passed, the sum for the next position guarantees that it fits too. This proves sufficiency through the last file.

| Position in the three-file example | Earlier content | Descriptions | Required balance | Starting amount needed |
| --- | ---: | ---: | ---: | ---: |
| A | 0 | 0 | 3 × 101 | 303 |
| B | 100 | 6 | 2 × 99 | 304 |
| C | 198 | 7 | 1 × 197 | 402 |

A budget of 302 can cover C on a pass that skips A. The 402 at C is the requirement when **both A and B have already passed**.

### When a different order is allowed

A required sequence takes precedence. If all orders have the same meaning and all descriptions are prepaid, putting the smallest files first minimizes the complete budget. Consider adjacent sizes a then b with a greater than b and m positions left. Relative to the prior spending, the first requires m(a + 1). After exchanging the two, the corresponding demands are m(b + 1) and b + (m − 1)(a + 1). Neither exceeds the old first demand. Later positions see the same sum already paid. Repeating the exchange eliminates every inversion without increasing the maximum.

Smallest first is also optimal if each later description costs **at least one** and the total charge is fixed. The last file forces an overall budget of at least the sum of all sizes and outstanding charges plus one. In increasing order that amount suffices throughout. At a file of size s there are still at least ms units of content, at least m − 1 units of future charges and the final spare unit. Together these give the required m(s + 1).

A mixture can defeat the rule. Keep charges of five and zero at the second and third positions. Sizes 2, 1, 2 require starting amounts 9, 11 and 11. Sorting them to 1, 2, 2 gives 6, 12 and 11. The minimum budget rises from 11 to 12.

## 6. Reproduction and limits

To check the arithmetic on small lists, take every length n from one through N and every ordered list of sizes from one through S, allowing equal sizes. At each position after the first, independently choose every charge from zero through D. For each combination use every starting budget from one through n(S + 1) + (n − 1)D + 1 inclusive.

Stop a pass if its balance after a description is zero or negative. Count each pair of successive budgets only if both passes reach the end. Count a lost file whenever at least one file checked on the lower budget is skipped on the higher one. Count the pair once even if several files are lost.

| N, S, D | Lists with charges | Budgets tried | Eligible pairs | Pairs losing a file | Pairs with a lower count |
| --- | ---: | ---: | ---: | ---: | ---: |
| 6, 7, 0 | 137,256 | 6,542,592 | 6,405,336 | 102,860 | 0 |
| 5, 4, 1 | 18,724 | 545,688 | 490,852 | 6,758 | 0 |
| 3, 12, 8 | 141,276 | 7,883,736 | 6,498,516 | 94,144 | 262 |

In the last comparison, 53 decreases occurred with a second charge of six, 54 with seven and 155 with eight. Sorting the files while leaving the charges at their positions increased the required budget on 196 of the 141,276 lists. The minimum in §5 correctly predicted whether each budget tried would cover the entire list. These counts describe the chosen lists. They give no estimate of the frequency of a problem in a working archive.

For an actual review, recover the required files, their order, what was already paid and which checks succeeded. A skip leaves the file unverified. It gives no evidence that the file vanished or that its numbers changed. Even a match establishes only the comparison performed. The economic meaning of the table and the adequacy of the checks are separate questions.

A shared physical file, another way to establish a match, a charge for failed reads, a changed version, a denial of access or an early stop can change the calculation. Reconstruct the applicable evidence and payment rules before applying these bounds.

## Related reading

- [Equivalent work and reuse](01-Equivalent-work-and-reuse.md)
- [Order and cost of shared checks](../08-Goals-and-result-evidence/05-Order-and-cost-of-shared-checks.md)
