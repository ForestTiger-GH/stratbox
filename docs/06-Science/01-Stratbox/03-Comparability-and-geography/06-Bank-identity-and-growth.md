# Bank identity and growth

**Three banks gained 35 million between them. Did most banks gain?** Even with every balance known at both dates and exactly the same three banks in the study, the answer can depend on which later row belongs to which bank. In the example below, one bank certainly grew and another certainly shrank.

All balances and identifiers are invented. The analysis concerns changes in comparable closing balances. It can establish the direction of a change without identifying every row. It cannot explain what caused the change.

## Contents

1. Decide what would count as the same bank.
2. Recover the changes that survive every possible pairing.
3. Correct one link without changing any balance.
4. Bound the number of rises when any pairing is possible.
5. Find the gap between two attainable counts.
6. Reassess the briefing and the forecast.

## 1. What counts as the same bank?

A register lists bank 7. A second table lists banking group 7. The number distinguishes entries within each list. The repetition tells us neither whether the bank belongs to that group nor whether it accounts for the group's entire balance. Even a verified parent can report a different amount from the consolidated group.

Start with the claim. An analyst comparing individual banks needs the issuing register, kind of entity, identifier, interval for which the identifier applies and evidence that the measured business remains comparable. A dated record of a rename can supply the link. A search result for a similar name is a reason to investigate. The order of two lists or the similarity of their balances is particularly weak evidence. Pairing by the smallest change would favour the very stability the analyst might be trying to measure.

Suppose two banks merge into one. There may be a useful comparison with the sum of their earlier balances if the business included is unchanged and the amounts are additive. If the combined figure excludes claims between the two banks, first recover the corresponding earlier amount on that basis. Even a valid combined comparison cannot tell how the two former banks would each have fared. A split, an entry or an exit also calls for a fresh definition of the population.

## 2. Two histories for the same three banks

For this example the register confirms that the same three individual banks appear exactly once at each close. All balances refer to the same loan category, currency and reporting basis. The amounts are exact millions. The identifiers change between the two issues. Dated records establish the following possible links independently of the amounts. Every pairing that respects the links and uses each later row exactly once is admissible.

| Earlier bank | Earlier balance | Possible later identifiers |
| --- | ---: | --- |
| A | 100 | X or Y |
| B | 70 | X or Y |
| C | 40 | Y or Z |

The later balances are **X 130, Y 85 and Z 30**. A rise means that the later balance is strictly greater than the earlier one. A tie contributes no rise.

Only C can take Z. Equivalently, A and B need both X and Y, leaving no place for C at Y. The candidate link from C to Y looks reasonable in isolation and cannot occur in a complete history. There are just two ways to finish.

| Later rows for A, B, C | Change at A | Change at B | Change at C | Banks that grew |
| --- | ---: | ---: | ---: | --- |
| X, Y, Z | +30 | +15 | −10 | A and B |
| Y, X, Z | −15 | +60 | −10 | B |

B grew even though its later identifier is uncertain. C shrank. The direction at A and the majority claim remain open. Both histories give an increase of 45 for A and B together, from 170 to 215. The total rose from 210 to 245.

Notice the cost of treating the individual ranges as independent. Adding the smallest possible changes for A and B gives −15 + 15 = 0. Both calculations used Y. They cannot happen together. To assess a group, add the changes **within each complete history** before comparing histories.

## 3. A correction that changes no amount

A corrected register allows A to take Z as well. If it does, C must take Y and B must take X. This adds exactly one history.

| Later rows for A, B, C | Change at A | Change at B | Change at C | Change at A and B together |
| --- | ---: | ---: | ---: | ---: |
| Z, X, Y | −70 | +60 | +45 | −10 |

The total still rose by 35. B still grew. The earlier conclusion that C shrank is now uncertain. Even the sign for A and B together is open. The correction provides an alternative to the earlier conclusion. It does not establish that the pair fell.

Return to the original evidence and remove C's link to Z instead. Now each bank has a candidate but none can take Z. There is **no consistent history**. Check the population and the source of the links before making an individual comparison. If the two lists are independently established as complete measures of the same population, their totals can still be compared directly. If the contradiction also puts that premise in doubt, keep the sums as descriptions of the two lists.

## 4. Limits when every pairing is allowed

Suppose the continuing population is established but the links are lost. Any earlier bank may have any later identifier. For two lists of the same length, count the following differences at each distinct balance in either list. Call that balance the threshold.

| Question | Count at the threshold | Why this many are unavoidable |
| --- | --- | --- |
| How many rises must there be? | Later balances **above** the threshold minus earlier balances **above** it | A later amount above the threshold can avoid a rise only with an earlier amount also above it. |
| How many banks must have stayed level or fallen? | Earlier balances **at or above** the threshold minus later balances **above** it | An earlier amount at the threshold or higher needs a strictly larger later amount to rise. |

For each row take the largest difference or zero, whichever is greater. Call the first result **r** and the second **s**. If the population has **n** banks, the minimum number of rises is **r** and the maximum is **n − s**.

In the original lists, at 100 there is one later balance above 100 and no earlier one. At least one bank grew. At 40 all three earlier balances are at least 40 but only two later balances exceed it. At most two banks grew. The two histories in section 2 reach these limits even with the original restrictions.

### Why both limits can be reached without link restrictions

Sort each list from largest to smallest. To minimise rises, set aside the **r** largest later balances. Pair the remaining later balances in order with the largest earlier balances. If the later amount at position *j* in this shortened list exceeded its partner, use that earlier partner as the threshold. At least *r + j* later amounts would exceed it, against at most *j − 1* earlier amounts. The difference would exceed **r**, contradicting its definition. Thus all these pairs avoid a rise. Pair the reserved amounts with the remaining banks. The lower bound forces all **r** of those pairs to rise.

To maximise rises, set aside the **s** largest earlier balances. Pair the remaining earlier balances in order with the largest later balances. If a pair at position *j* failed to rise, use its later amount as the threshold. At least *s + j* earlier amounts would be at or above it, against at most *j − 1* later amounts strictly above it. That would contradict the definition of **s**. Every pair in this shortened list rises. Pair the remaining amounts to complete the history.

If all three earlier amounts were 100 and the later amounts were 130, 95 and 85, exactly one bank would have grown. Each bank could be that bank. If all six amounts were 100, the second count at 100 would be three, correctly ruling out any rise.

## 5. A missing count between the limits

With restrictions, the sorted pairings might be forbidden. Try earlier amounts A 30, B 60 and C 90 and later amounts X 40, Y 70 and Z 100. A may take X or Z, B may take X or Y, and C may take Y or Z.

- If A takes X, B must take Y and C must take Z. All three gain 10.
- If A takes Z, C must take Y and B must take X. A gains 70 and the others each lose 20.

Both histories add 30 to the total. **Exactly one or exactly three banks grew. Two is impossible.** The endpoints alone hide this distinction. Without the restrictions, giving A, B and C the rows X, Z and Y would produce two rises.

For a small list, write down every possible ordering of the later rows and reject an ordering as soon as it violates a link or other known condition. Retain the distinct answers to the question. With more banks this can grow quickly. Ten distinct rows already have 3,628,800 orders before exclusions. A single admissible example can prove possibility. To claim necessity, exclude every admissible counterexample and show that at least one history exists. Counting histories gives no probability unless there is a basis for weighting them.

## 6. Which sentences need another look?

In the first example, a briefing reports the rise of 35, the fall at C and the increase for the first two banks together. After A becomes a possible match for Z, retain the first statement if the population still holds. Qualify the other two. Checking only totals, file dates or the number of selected banks would miss both changes.

A missing balance presents a different problem. If Z is a published zero, its change from 40 under the original links is −40. If Z is missing, the link can still identify C, but neither its change nor the sum of the three later rows follows from the observed rows alone. An independently supplied complete total could restore the amount under the same additive rule. Rounded figures also require their own uncertainty check before declaring a strict increase.

For a forecast made before the correction, recover the links the analyst could use then and the population the forecast named. A forecast for all three banks and a forecast for the original A and B can require different reassessments. Preserve the earlier information set when explaining the original decision. Label a fresh assessment with the evidence it uses.

## Related reading

[Bounds on membership and change](02-Bounds-on-membership-and-change.md) deals with uncertainty about which members the two lists share. [Attributing a review to a revision](../02-Publication-and-vintage-evidence/06-Attributing-a-review-to-a-revision.md) follows claims that change while the reported totals stay fixed.
