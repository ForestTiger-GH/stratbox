# Monthly change from cumulative totals

An October revision changes the reported cumulative amount from 140 to 138 million. The November close stays at 178. **A 5% fall in monthly activity becomes a rise of about 5.26%.** The corrected October amount enters both months.

**Target definition ZF-1.** Proposed monthly comparison from an additive cumulative series. The standard example uses complete calendar months, a 1 January reset and exact amounts in millions in a common currency.

## Contents

1. Which observations are required?
2. Which two changes can be reported?
3. What can one correction do?
4. Is the direction established?

## 1. Which observations are required?

**ZF-01 · Three boundaries.** For two consecutive months within a cycle, establish a at the close preceding both, b at the first close and c at the second. Require compatible cumulative observations, actual month ends, matching definitions and a coherent basis for both subtractions. Retain any [history required by the chosen method](../03-Operation-contracts/19-Required-history-and-shared-checks.md) in addition to the mathematical inputs.

**ZF-02 · Cycle boundary.** For February against January use an established reset for a. For January against December derive December on the preceding cycle's November and December closes, and January from the new cycle's reset and January close. If those cumulative amounts are 900, 960 and 66, the monthly amounts are 60 and 66. Subtracting 960 from 66 would cross a reset.

## 2. Which two changes can be reported?

**ZF-03 · Monthly amounts.** Recover b − a and c − b in their actual months. Check both results against the measure's domain. A negative signed budget balance and an inadmissible negative amount of gross disbursements require different treatment. Preserve [the specific breakdown conditions under BI-01 through BI-04](14-Budget-increments-changes-and-ratios.md) where applicable.

**ZF-04 · Growth.** For eligible quantities with a positive first amount, monthly growth is 100 × (a + c − 2b) / (b − a) percent. Keep [the difference and any missing growth reason](22-Absolute-and-relative-movement.md) separate. With a = 100, b = 140 and c = 178, monthly activity moves from 40 to 38. The cumulative amount rises by 38 on 140, about 27.14%. These results describe different changes.

## 3. What can one correction do?

**ZF-05 · Shared close.** Reassess both adjacent flows and all comparisons using either flow. Replacing b by 138 on a confirmed common basis gives 38 and 40, hence growth of 100/19 percent. A new b that also revises the prefix of c requires evidence for the corresponding c before reuse. An unchanged printed endpoint cannot settle that question.

**ZF-06 · Other corrections.** A change confined to a can change the growth rate with the current flow fixed. Adding the same amount to a, b and c leaves both monthly flows unchanged. Record the [changed evidence](../04-Data-identity-and-reuse/20-Revisiting-a-comparison.md) even then. A complete calendar-year history or an earlier cumulative quotation can still change.

## 4. Is the direction established?

**ZF-07 · Joint uncertainty.** State the allowed combinations of corrections before asserting a direction. With separate integer changes of at most one to each of 100, 140 and 178, the 27 possibilities give 20 falls, four ties and three rises. With a common shift alone all three cases give −5%. These are possible cases under the stated assumptions, with no assigned likelihoods.

**ZF-08 · Relative position.** Treat comparison with another series as a further claim. Against a fixed peer at −5%, the 20 falling cases include 12 below the peer, three tied and five above. Compare 20 times the new monthly amount with 19 times the earlier one before rounding. A verified decline need not imply loss of rank. A claim about all peers requires [the appropriate membership and controls](../03-Operation-contracts/18-One-result-or-a-table.md).
