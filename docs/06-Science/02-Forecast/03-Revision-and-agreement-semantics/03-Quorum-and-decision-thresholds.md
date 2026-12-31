# Quorum and decision thresholds

Two reviewers support a forecast of 115. A third objects. A fourth participates but abstains. The fifth is absent. **The same five positions produce a majority by one rule and a tie by another.** Before counting, identify who could decide, which answers count as participation and which votes enter the denominator.

The examples compare hypothetical mandates for one live proposal. They assume the authority of each answer for that proposal has been established. A vote count cannot establish those premises.

## Contents

1. Identify the question put to the reviewers.
2. Compare three majorities on one ballot.
3. Derive the number of qualifying ballots.
4. Test a veto and an incomplete view.
   Test whether every yes could depend on the same input mistake.
5. Check what survives a renewed request.

## 1. Who was asked to decide what?

A position is one place in the decision rule. A person acting twice for one position still fills one place. A substitute can replace the original holder. Depending on the mandate, two positions held by one person may fail a requirement for independent reviewers. A participant who advises, records or prepares a response may have no decision position.

Consider five distinct positions with one effective outcome each. The complete roster is fixed. Let Y mean yes, N mean no, P mean present and abstaining, and M mean absent with no answer. A recorded absence differs from an answer the reader may not see. An unresolved objection that suspends the round also differs from an ordinary negative vote. In the first example all other conditions for the decision hold.

The question covers a forecast and an accompanying calculation based on 500. A manual forecast of 115 with a replacement calculation based on 501 can be a different proposition. Count answers only after establishing the applicable scope. Even an affirmative decision may concern readiness for circulation to reviewers, with a different condition for release to recipients.

## 2. One ballot, three tests

Let y and n be the numbers of affirmative and negative votes. Let r count those present including abstainers. Each rule requires a quorum of at least three present. A strict majority requires more than half. A tie fails. No other restrictions apply yet.

| Rule | Test after quorum | Ballot Y,Y,N,P,M |
| --- | --- | --- |
| Full roster | 2y > 5 | Two of five fall short. |
| Present positions | 2y > r | Two of four tie. |
| Decisive votes cast | y > n | Two of three win. |

Moving the abstainer to absence gives Y,Y,N,M,M. Quorum still holds. The present majority now passes without a new affirmative. Moving the negative to absence as well leaves just two people. The votes are unanimous among those two, yet every rule fails quorum.

When all five participate without abstention the three rules coincide. More generally, under these assumptions a full majority implies a present majority, which implies a cast majority. Each successive denominator can only shrink while retaining the same y. This comparison depends on keeping eligibility, quorum and any additional conditions fixed.

## 3. Counting all outcomes

There are four possibilities for each labelled position and therefore 4^5 = 1,024 ballots. They need no probability model. The number passing each rule follows from attendance and the distribution of answers.

| Present r | Full roster | Present positions | Decisive votes cast |
| --- | --- | --- | --- |
| 3 | 10 | 70 | 100 |
| 4 | 45 | 45 | 155 |
| 5 | 51 | 51 | 96 |
| All | 106 | 166 | 351 |

To reproduce any column, first choose the r positions attending. Of these choose y voting yes. Of the remaining r − y choose n voting no. Everyone else attending abstains. Count the choices for each qualifying pair of y and n. Omit attendance below three.

For example, with three attending there are ten ways to select the participants. All three must approve for a full majority. For a present majority there can also be two yes and one no or abstention, six additional patterns per trio. A cast majority admits three further patterns with one yes and two abstentions. Thus the counts for three attending are 10, 70 and 100.

For a separate check on the full roster column, choose three of five yes votes and give the other two any of three nonaffirmative outcomes. This gives 90. Four yes votes give 15 more and five give one. Quorum already holds, giving 106.

## 4. A veto or a restricted view

Suppose a negative vote by the **first** position can veto a cast majority. It removes 37 of the 351 wins. Fix that first vote at N and look at the remaining four.

- With two yes votes, both other positions must abstain or be absent. Six choices for the yes pair times four ways to fill the rest give 24.
- With three yes votes, any of the three remaining nonaffirmative outcomes is possible at any one of four positions. This gives 12.
- With four yes votes there is one further case.

The result is 314 wins. Thirteen of the vetoed ballots would even have passed the full majority rule without a veto. The earlier implication between mandates can fail when only one has this additional condition. In Y,Y,N,P,M the first position is affirmative and this veto has no effect. Assigning the veto to the third position or using N,Y,Y,P,M with the original veto changes the outcome.

Now reveal just two eligible affirmatives in the first two positions. There are 4³ = 64 possible completions. Among them 37 pass the full rule, 43 pass the present rule and 56 pass the cast rule, before any veto. The first-position veto cannot remove any of these wins.

To check the bounds, a full majority needs at least one further yes. Excluding the 3³ completions without another yes leaves 37. The present rule adds six cases, one additional participant voting no or abstaining and two absent. The cast rule with no further yes permits just zero or one no, with quorum still required. Zero no gives seven ways to use P and M while excluding three absences. One no gives twelve ways. Adding 19 to 37 gives 56.

None of these counts tells the restricted reader which decision occurred. An authoritative determination for the exact question, governing rule and relevant time can supply that answer without disclosing every individual response. Checking the determination independently may demand stronger access.

### 4.1. Could every yes depend on the same mistake?

Two analysts separately check the calculation supporting a manual forecast of 115. Both use a saved list that still points to 500. The latest eligible observation is already 501. Both can correctly reproduce the original calculation and miss the change. The mistake would be to use the list as evidence that 500 is still current.

Suppose the first two reviewers alone used that list. All five are eligible and hold distinct positions. The vote concerns the fixed packet. A colleague knows the motion passed, but cannot see the ballot. **Must someone outside the pair have voted yes?**

Keep the quorum of three and allow all the attendance and voting choices above, with no veto. For each rule, find the smallest possible number of affirmative votes in a win.

| Majority of | Fewest yes votes | One winning ballot | Must a win include a yes from outside the pair? |
| --- | --- | --- | --- |
| The full roster | 3 | Y,Y,Y,M,M | Yes. Two cannot supply three votes. |
| Those present | 2 | Y,Y,P,M,M | No. Two out of three present suffice. |
| Decisive votes cast | 1 | Y,P,P,M,M | No. Two abstentions can complete the quorum. |

The bounds follow from a roster of five, attendance of at least three, and the need to beat even zero negatives. The ballots attain them. In this example, **a win guarantees at least one affirmative outside a specified group exactly when the group is smaller than the minimum in the table**. For a smaller group the count forces an outside vote. For any larger group or one exactly at the minimum, put the affirmative positions of the example inside the group. The rules treat all positions alike. A compulsory reviewer or a fixed attendance list could change that argument.

How often is the pair sufficient among the possible ballots? Count wins in which **every** yes comes from that pair. The two need not both support.

- Under the full rule there are none.
- Under the present rule both must support. Just one other person can attend, either voting no or abstaining. Three choices of person and two answers give six ballots.
- Under the cast rule, if both support, the remaining three can supply no negatives with at least one present (seven patterns), or exactly one negative with the other two abstaining or absent (twelve). If just one supports, choose that person in two ways. At least two of the other four must abstain and the rest must be absent. There are 6 + 4 + 1 = 11 ways. In total there are 7 + 12 + 2 × 11 = 41 ballots.

These are possibilities, without odds attached. Knowing that all five attended would already raise the minimum for a present majority to three. With the actual ballot Y,Y,N,P,M the cast majority passes entirely on the two votes exposed to the old list.

An outside vote only establishes participation in the majority by someone outside that group. A reviewer who used another list might have consulted the same outdated catalogue. If that is the suspected fault, identify everyone who relied on the catalogue and repeat the test. To check currency, [verify the selection independently](../../01-Stratbox/08-Goals-and-result-evidence/02-Conditions-for-a-shared-read.md#4-independence-of-the-work) against the publication history at the relevant cutoff. Repeating the arithmetic with 500 cannot answer that question. A finding about the original packet also leaves approval of a refreshed attachment open.

## 5. A new request on identical content

Suppose the first round ends, the author restores a former draft and a second round opens on the same numbers. A content comparison could identify the earlier edition exactly. It would still leave open which round each reviewer answered. Even an exact repeat of an accepted first-round response supplies no new independent position.

A mandate could expressly preserve judgments about an unchanged part. Test the scope, dependencies, holder's authority, expiry, audience and the evidence presented for that part. Changing the attachment from 500 to 501 can defeat a decision on a fixed packet. Permission to refresh it under a stated rule could survive. A remaining blocker or a later withdrawal can independently change the force of the count.

A decision also differs from execution. Authority to issue the admitted packet does not establish that a permitted route existed, that a write succeeded or that the intended analyst received it.

## Related articles

- [Scope of a review decision](01-Scope-of-a-review-decision.md) identifies the original question, authority and response.
- [Numerical use of an issued forecast](02-Numerical-use-of-an-issued-forecast.md) considers what the recipient can use after issue.
