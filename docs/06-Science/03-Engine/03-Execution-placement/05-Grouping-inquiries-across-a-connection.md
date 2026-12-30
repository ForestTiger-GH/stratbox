# Grouping inquiries across a connection

An operator wants a definite answer for every proposed delivery. Asking for everything at once saves contacts. Asking one question at a time can avoid collecting facts that no longer matter. **A limit on the number of contacts can favour a strategy that never wins at any uniform price per contact.**

The comparison below derives that result for four separately readable facts and one fictional delivery rule. It counts complete, reliable exchanges. It supplies neither a measured network cost nor a recommendation to expose the facts to a particular client.

## Contents

1. Define one review, the available requests and their costs.
2. Build six ways to reach a decision on every input.
3. Check all possible first requests and their continuations.
4. Choose under a price or a hard limit.
5. Change the population, permissions or place of decision.

## 1. What does one contact buy?

An analyst proposes sending a regional workbook, alone or in an archive. Only the archive can include original files, which the recipient may never receive. Any gap in the required population is marked. A recipient may require complete coverage or accept a marked gap.

| Fact | Value 1 | Value 0 |
| --- | --- | --- |
| A | Archive | Workbook alone |
| S | Include originals if using an archive | Omit originals |
| G | Gap confirmed | Complete coverage confirmed |
| R | Recipient requires completeness | Recipient accepts a marked gap |

Hold if A and S are both 1 or G and R are both 1. Otherwise pass these two conditions. A pass establishes neither release authority nor actual delivery. Assume all answers concern the same fixed proposal and rules. Each fact is available separately, including the setting S when A is zero.

A client can obtain a nonempty set of facts in one contact. It chooses the whole set before seeing any answer in it. The next request can depend on the replies. Asking for two facts costs two answers even if the first would have sufficed. Assume permission to see all four, reliable replies, no change on reading and no other information. The client must settle every case correctly.

Evaluate the same deterministic strategy independently on each of the sixteen combinations once. The strategy knows only the answers for the case at hand. It cannot infer an answer from the order or results of other reviews. Let *F* count individual answers across those trials and *C* count contacts. Each answer costs one unit and each contact adds *r* units, with *r* nonnegative. Total cost is *F* + *rC*. Divide by sixteen for a mean under equal weights. There is no charge here for making a local decision.

## 2. Six attainable pairs

**One question at a time.** Ask A. For a workbook ask G and, only on a gap, R. For an archive ask S. Stop on originals, otherwise ask G and, only on a gap, R. Every case needs two answers. Eight need a third and two a fourth. The totals are 32 + 8 + 2 = 42 answers and 42 contacts.

Change only the last part. When A = 1 and S = 0, ask G and R together. Four cases now use eight answers in four contacts instead of six answers in six contacts. The new totals are **(44, 40)**.

**One question from each condition.** Ask A and G together. That uses 32 answers in sixteen contacts. Each row describes four cases.

| A, G | Further inquiry | Extra answers | Extra contacts |
| --- | --- | ---: | ---: |
| 0, 0 | Neither condition can cause a hold | 0 | 0 |
| 0, 1 | Ask R | 4 | 4 |
| 1, 0 | Ask S | 4 | 4 |
| 1, 1 | Ask S and, only if zero, R | 6 | 6 |

This gives **(46, 30)**. Asking S and R together in the last row gives **(48, 28)**. The extra two answers save two contacts.

**Three or four at once.** Ask A, S and G. Four cases already require a hold for originals. Among the remaining twelve, six have a gap and need R. The totals are **(54, 22)**. Asking for all four initially gives **(64, 16)**, the fewest contacts possible while every review starts without evidence.

## 3. Could another grouping improve both counts?

A pair dominates another if it uses no more of either resource and strictly less of at least one. To reproduce the comparison, start with the sixteen rows formed by the four binary columns. Mark the seven holds. At any point retain the rows consistent with the replies for that case.

1. If all retained rows have the same verdict, the only necessary continuation costs (0, 0). Otherwise consider every nonempty subset of the remaining questions.
2. With *n* rows and *k* questions in the proposed contact, charge (*kn*, *n*). Partition the rows by their joint answer to those questions.
3. For each distinct reply find the attainable continuations by applying the same calculation to its smaller table. Choose one continuation for each reply. Add their pairs to the initial charge, component by component. Keep every combination of choices.
4. Drop dominated pairs. Compare the remaining pairs across the possible requests.

Every useful contact fixes at least one new fact. Thus the calculation ends within four levels. A repeated fact costs more and cannot change the partition. Any deterministic strategy must choose one of the considered requests and a continuation for every possible reply. Conversely, those choices describe a strategy. Replacing a dominated continuation can only improve the totals because costs add and the replies in one branch have no effect on another.

There are fifteen possible initial sets. Exchanging the conditions or the two facts within either condition preserves the rule and weights. This leaves five forms. The last column removes dominated continuations **within each form**.

| First contact | Number of such sets | Remaining totals (answers, contacts) |
| --- | ---: | --- |
| A | 4 | (42, 42), (44, 40), (46, 38), (48, 36), (50, 34), (56, 32) |
| A, S | 2 | (50, 34), (52, 32), (54, 30), (56, 28) |
| A, G | 4 | (46, 30), (48, 28) |
| A, S, G | 4 | (54, 22) |
| A, S, G, R | 1 | (64, 16) |

For example, A and S together leave three replies that each require testing G and R across four rows. Each can use (6, 6) or (8, 4). Add the three choices to (32, 16) to obtain the second row. Even its fastest option by contact count uses eight more answers than (48, 28) with the same number of contacts. Comparing all rows leaves exactly the six pairs in section 2.

## 4. A price and a limit give different answers

At (42, 42) the client saves four answers relative to (46, 30) but needs twelve more contacts. The saving pays for them below *r* = 4/12. At (54, 22) ten additional answers save the last six contacts on the way to (64, 16). Comparing all six totals gives these choices.

| Cost per contact in answer units | Cheapest totals (answers, contacts) |
| --- | --- |
| 0 ≤ *r* < 1/3 | (42, 42) |
| *r* = 1/3 | (42, 42) and (46, 30) |
| 1/3 < *r* < 1 | (46, 30) |
| *r* = 1 | (46, 30), (48, 28) and (54, 22) |
| 1 < *r* < 5/3 | (54, 22) |
| *r* = 5/3 | (54, 22) and (64, 16) |
| *r* > 5/3 | (64, 16) |

What happened to (44, 40)? To equal or beat (42, 42), the two saved contacts must pay for two answers, requiring *r* ≥ 1. To equal or beat (46, 30), the two saved answers must cover ten contacts, requiring *r* ≤ 1/5. No price satisfies both.

Now impose a ceiling of **40 contacts over these sixteen trials** and minimize answers. The only undominated pair with fewer than 44 answers needs 42 contacts. The strategy costing (44, 40) wins. It can still take three contacts on one review. A ceiling of two contacts **per review** excludes it. The (48, 28) strategy meets that second constraint. A bound on total traffic cannot by itself establish a deadline.

## 5. What changes the comparison?

**Unequal frequencies.** At *r* = 1/2 the first sequential strategy costs 63 and the A, G strategy with sequential follow-up costs 61. Add eight more reviews, all archives with originals and complete coverage for recipients who accept gaps. Keep the same strategies. Each such review now costs 3 for the first strategy and 4 for the second. The totals become 87 and 93. This reverses that comparison. Finding the new optimum would require reweighting all branches.

**Different rights.** Asking for everything at once might disclose a setting that the reviewer has no right to see. If S is unavailable, an archive with complete coverage can have either verdict. No sequence of inquiries about the other three facts can guarantee a decision. A restriction on what may be retained after a disconnect can also remove the option of using old answers in the next round.

**A decision where the evidence resides.** An authorized host could evaluate both conditions and return one finding for the exact proposal, rule and recipient. That can satisfy a user permitted to learn only the conclusion. It changes the available operation and the party responsible for the evaluation. The client no longer observes enough to reconstruct every reason, apply a changed rule or discharge a duty of independent inspection. Charging one raw answer for the entire evaluation would conceal that difference.

**An unreliable connection.** A lost reply can force another contact. A replaced proposal can invalidate the saved prefix of answers. Variable reply sizes, overlapping work, time to establish a consistent view and unequal costs of obtaining facts also fall outside the calculation. Count the evidence still valid for each decision before assigning a price to a shorter conversation.

## Related reading

- [Choosing the next review question](../../05-Mobile/02-Constrained-participation/07-Choosing-the-next-review-question.md) asks what can be settled when some reviews must stay open.
- [Order and cost of shared checks](../../01-Stratbox/08-Goals-and-result-evidence/05-Order-and-cost-of-shared-checks.md) considers several demands known before work starts.
- [Conditional changes and past decisions](../02-Coordination-and-failure-models/03-Conditional-changes-and-past-decisions.md) tests whether an earlier finding still permits a change.
