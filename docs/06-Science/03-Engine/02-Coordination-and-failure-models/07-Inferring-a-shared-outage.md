# Inferring a shared outage

A regional workbook and a macroeconomic workbook both fail to open. Each needs the same release list. Should a third analyst who wants to read the list postpone the work? **The list might be available even after a hundred identical failures.** A single successful check of a different resource could change the answer.

This is a way to reason from known dependencies during one stable interval. It gives conditional conclusions about access. It cannot identify why a resource failed or establish how a particular installation behaves.

## Contents

1. Find five explanations for two failed reads.
2. Choose a check that distinguishes the explanations.
3. See when a third failure settles the question.
4. Predict a blocked task without identifying a failed resource.
5. Test a new task against all the evidence.
6. Limit the warning to the work and time it covers.

## 1. Two failures, five explanations

Take three resources. C is the common release list. R and M are the regional and macroeconomic files. Opening a workbook here requires reading its file and verifying the edition against C. The third analyst only needs to look up an edition in C.

Assume that each resource is either available or unavailable for the exact read in question. These states stay fixed throughout the checks. The readers have equivalent access to the same editions. Every check succeeds exactly when all its required resources are available. There is no alternative copy, unrelated error or missing reply. A failed check tells us only that at least one of its requirements failed.

The two failed reads require C with R and C with M respectively. Allow any combination of unavailable resources.

| Unavailable resources | Why both reads fail | Can the analyst read C alone? |
| --- | --- | --- |
| C | Both require the list | No |
| C and R | Both require the list | No |
| C and M | Both require the list | No |
| C, R and M | All three resources are unavailable | No |
| R and M | Each read lacks its own file | Yes |

If C is down, each file can be in either state. That gives the first four rows. If C is available, both files must be down. That gives the last row. Four out of five explanations involve C. Assigning an 80% chance to a list outage would need additional evidence about their relative likelihoods.

## 2. Which check is worth making?

Repeating the regional read adds the same condition again. It rules out none of the five rows. Repeating it after conditions change can be useful for the next briefing, but the result then concerns another interval.

An authorized read of C alone settles the third analyst's question either way. Suppose that check is unavailable. A file custodian can instead test R alone under the same conditions.

- **R is readable.** Only the first and third rows remain. The regional read must have failed for lack of C. We still cannot say whether M was available.
- **R is unreadable.** The second, fourth and fifth rows remain. The list might work. Even proof that M is also unreadable leaves the fourth and fifth rows.

A cheap file check can therefore settle the question on one branch. If the briefing cannot wait for a second inquiry, a direct list check can be worth a longer wait up front. Reading yesterday's copy of R or reading with broader permissions might be faster but would leave the original alternatives intact.

## 3. When a third failure is enough

Add a third workbook needing C and a separate file T. All three workbook reads fail. Suppose there is independent evidence that **at most two resources** among C, R, M and T are unavailable. Count resources here. A single incident could disable more than two of them.

With C available we would have to lose R, M and T together. That exceeds the bound. The four remaining explanations are C alone, C with R, C with M and C with T. A lookup of C alone must fail. Allow three unavailable resources and the alternative R, M and T returns.

Now keep the bound of two but change the workbooks. Each still needs C. Their additional requirements are respectively R with M, M with T, and R with T. Any two unavailable files now suffice to defeat all three reads. With C available there are three possible pairs. With C down the same four explanations as before survive. **Seven explanations fit and the list lookup is open again.**

The number of reports stayed the same. What changed was how many distinct losses could account for them without involving the list. A count of incidents, guesses about reliability or the mere fact that three files have different names cannot supply the bound.

## 4. A blocked task with no identified failure

Take a different set of checks. A short briefing needs a release list C and a table of totals T. A regional check pairs C with a regional file R. A check on the totals compares them with a macroeconomic file M. An extended briefing needs an extra commentary file X.

| Failed check | Complete requirements |
| --- | --- |
| Regional edition | C and R |
| Totals comparison | T and M |
| Extended briefing | C, T and X |

Again at most two of these five resources can be unavailable. Could the short briefing work? If both C and T were available, the three failures would require R, M and X to be unavailable. That is one loss too many.

To see which resource failed, start with the first two checks. They use disjoint pairs, so one resource from each pair must be down. The pair R and M alone would allow the extended briefing to work. That leaves exactly three pairs of losses.

| Unavailable | Can the list be read? | Can the totals be read? | Can the short briefing be prepared? |
| --- | --- | --- | --- |
| C and T | No | No | No |
| C and M | No | Yes | No |
| R and T | Yes | No | No |

It is accurate to say that the short briefing is blocked in this interval. Naming either C or T as definitely unavailable would go beyond the evidence. A colleague who needs only one of them still has a useful question to ask.

## 5. A test for another task

For a small number of resources list the possible sets of losses, including no loss. Keep only the sets satisfying the bound, if one is justified. Cross out a set if it contains a resource from a successful check or if it misses every resource in any one failed check. An unattempted check contributes no observation.

First establish that **at least one set remains**. Suppose all three workbooks with separate files in section 3 failed, yet a direct read of C succeeded in the same interval. With the bound of two there is no explanation. Review the bound, actual requirements, access, times and reported outcomes. An impossible record cannot establish an outage.

Compare the remaining sets with the new task.

- If every set contains at least one requirement of the task, it must fail.
- If every set avoids all its requirements, it must succeed.
- Otherwise keep two examples, one in which it works and one in which it fails. A new observation is useful when it can distinguish them.

For a larger case, to test whether success is possible, set aside every resource required by the new task or already known to work. For each failed check, write down the remaining resources it could have lost. An empty row rules out success. Otherwise find the fewest distinct resources that together touch every row. The same choice can cover several rows. With no failed checks the minimum is zero.

This is exact when every set of losses within the bound is allowed. Any explanation in which the new task succeeds must supply at least one such loss in every row. Conversely, making just the chosen resources unavailable reproduces all the failures, preserves every success and lets the new task work. Compare the minimum with the bound. Without a bound, choosing all the remaining candidates suffices if every failed row still has a candidate.

A short list of choices within the bound proves possibility. A long list built by taking the first candidate in each row need not be minimal. To rule out success one must exclude **every** permitted choice. With no bound, each additional resource doubles the number of sets in an exhaustive comparison. Sometimes a few disjoint rows already supply the needed lower bound, as in the short briefing.

## 6. What the warning can say

For the first two failures, a justified message might say “Both workbook checks failed. Access to the release list is still unconfirmed.” For the short briefing in section 4, “The short briefing could not be prepared during this interval” is stronger and still justified. Neither statement says that someone actually attempted the short briefing.

Tie the message to the operation, edition and time. A fallback to a saved copy changes what success means. A right limited to one file changes whose observation applies. An unrecorded shared requirement can explain every failure while all listed resources work. If the next check succeeds after repairs, it establishes only what that check covered then.

An analyst drafting a forecast without any of these inputs may have no reason to stop. Affected readers can need an operational conclusion without permission to see another person's work. Establish who may receive it and what they can act on now. Confirming that a warning reached a service still leaves the earlier workbook deliveries to be checked on their own evidence.

## Related reading

- [Failures hidden by an earlier stop](../../01-Stratbox/05-Reproducibility-and-cost/06-Failures-hidden-by-an-earlier-stop.md) examines a report that identifies the first failed check.
- [Passed checks and qualified uses](../../04-Desktop/02-Feedback-and-error-recovery/05-Passed-checks-and-qualified-uses.md) asks what a positive test actually establishes.
- [Transfer and notification](02-Transfer-and-notification.md) separates the remaining effects of an order.
- [Delayed notices and current permission](../../05-Mobile/02-Constrained-participation/01-Delayed-notices-and-current-permission.md) follows the recipient after conditions change.
