# Compatibility of delegated permissions

An analyst can authorize an export, an automated delegate is allowed to deliver reports and a provider can write to a destination. Each pair can agree on some permitted operation. **There may still be no single operation that all three can undertake together.**

This is a question about a specific delegated effect at one time. The examples hold time fixed to isolate differences in scope. They assume an explicit rule requiring the overlap of all three parties' terms. An independently authorized service raises a different question.

## Contents

1. Define the complete proposed action.
2. Find the missing common route.
3. Count the failures of pairwise comparison.
4. Compare the same arithmetic for separate analytical goals.
5. Revisit authority after the operation has started.

## 1. What must agree?

A **route** in this example is one complete way of achieving an effect. It fixes the source edition, operation, provider, destination, audience, use and any relevant size or handling limits. Two routes can have the same menu label. Creating a new copy for one audience and replacing the existing copy for another have different effects.

Three sets determine whether the candidate qualifies.

| Set | Question |
| --- | --- |
| H | Which of these operations may the human authorize someone else to perform? |
| D | Which operations may this delegate perform under the applicable mandate? |
| P | Which operations can the selected provider perform with the required conditions and authority? |

The human's personal ability to perform an operation can exceed the right to delegate it. A delegate's general capabilities can exceed its mandate for a particular request. A provider might be able to store a file and still lack the required guarantee for replacement of a particular previous edition.

A list of permitted verbs and a separate list of locations can already discard a material distinction. Suppose a delegate may read from the archive and write to the review area. The verb “write” and the location “archive” both occur in the lists. Combining them would invent a permission. Compare whole allowed combinations or a rule that recovers exactly those combinations.

## 2. A route for each pair

Assume three alternatives can each serve the broad purpose of making an authorized result available. A is a new limited copy, B is replacement of an identified edition in an agreed location, and C is delivery through a separate approved channel. Each has fixed terms. The author of the request accepts any of the three if all conditions hold.

| Route | Human may delegate | Delegate has mandate | Provider meets conditions |
| --- | --- | --- | --- |
| A | Yes | No | Yes |
| B | Yes | Yes | No |
| C | No | Yes | Yes |

The human and delegate agree on B. The human and provider agree on A. The delegate and provider agree on C. Each column has two choices and every pair has a witness. No row has three yes entries. A successful check on B for the first pair and another on A for the second cannot authorize a single delivery.

If the provider now meets all the conditions for B, that route enters the common set. This establishes eligibility under the stated rule. It still leaves the actual effect to be observed. If the agreed request required A specifically, gaining B would not settle it.

## 3. The smallest example and its size

For three routes each party can hold one of seven nonempty subsets. There are 7³ = 343 ordered assignments. To count those with a common route, first allow empty sets. For each route there are eight ways to assign its membership across three parties. Exactly seven of those avoid full membership. Hence 8³ − 7³ = 169 assignments have at least one common route. None of those includes an empty party set, so all 169 belong to the initial 343.

Suppose every pair agrees but all three do not. Each of the three pairs must have a witness. A route witnessing two pairs would include all three parties. The three witnesses must therefore be different. With three routes there is exactly one witness per pair, giving 3! = 6 assignments, the permutations of the example above.

| Number of routes | All parties share a route | Every pair agrees but no common route | At least one pair has no overlap | All nonempty assignments |
| --- | --- | --- | --- | --- |
| 2 | 15 | 0 | 12 | 27 |
| 3 | 169 | 6 | 168 | 343 |

With two routes the same common-choice count gives 8² − 7² = 15. There is no room for three different witnesses. This also explains why testing only two alternatives can miss a logical defect. The counts measure set assignments, without any claim about their frequency in an operating environment.

The geometry matters. Three continuous validity intervals on the same timeline with pairwise overlap have a common instant. For a finite set of alternative actions that argument fails. Where time and scope both vary, a shared instant for different actions is as inconclusive as permission for the same action at disjoint times.

## 4. Why two separate operations do not solve the same problem

Take the very same three sets and reinterpret them as the acceptable source issues for three independent analytical requests. Reading issues A and B can serve all three requests in the example. One request can use A, another B and the last A. Each receives a complete acceptable input. This assumes separate reads are allowed and there is no shared-edition requirement.

In the delegated operation, a partial agreement on one route cannot supply a missing authorization on another. Splitting an operation into two effects requires grounds for **each** effect and for their permissible combination. A provider cannot obtain a missing mandate by doing more work.

There is even a numerical coincidence. Of the 343 assignments, exactly 168 require a minimum of two reads for independent requests. That count excludes the 169 with one common choice and the six permutations of three distinct singleton sets requiring three reads. It includes the six pairwise-only assignments. The 168 in the permission table instead exclude the pairwise-only assignments and include the disjoint singletons. Equal counts conceal different populations.

## 5. What can change after agreement?

A short-lived delegation can expire after admission but before the destination is changed. Whether an earlier acceptance still suffices depends on which act the mandate governs. A condition on the destination's prior edition can also fail while all participants retain their roles. A separate service could have its own standing authority to act after the client exits. It would have to establish that authority and its limits independently of the earlier human request.

After a lost reply, a new delegate with a valid route can still lack access to the earlier effect. A reader permitted to inspect a receipt might have no permission to repeat the transfer. Identify what the earlier operation actually did before interpreting a new permission as grounds for another attempt. The cost of comparing complete routes can be reduced by holding shared terms fixed, provided every expansion recovers exactly the authorized combinations.

## Related articles

- [Eligibility at the time of use](03-Eligibility-at-the-time-of-use.md) compares overlap on a timeline.
- [Conditions for a shared read](../../01-Stratbox/08-Goals-and-result-evidence/02-Conditions-for-a-shared-read.md) gives the independent analytical interpretation.
- [Replacement after an interrupted transfer](../02-Provider-guarantees-and-limits/01-Replacement-after-an-interrupted-transfer.md) considers how a successor can establish a prior effect.
