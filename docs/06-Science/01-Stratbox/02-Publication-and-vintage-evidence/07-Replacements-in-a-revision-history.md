# Replacements in a revision history

An analyst used a June balance of 100. Two corrections give 105 and 103. Both refer to the same month and both say they replace 100. **The order in which the analyst received them cannot settle which correction to use.** Even finding a single current figure can leave a question about a particular earlier result unanswered.

This article examines one rule for choosing a replacement. It shows when missing records can change the answer and how to identify a specific gap worth investigating. The figures are illustrative.

## Contents

1. Decide what a replacement link means.
2. Distinguish competing corrections from a path to the chosen result.
3. Check when every branch leads to the same end.
4. Test a proposed answer when links are missing.
5. Check the rule on small histories.
6. Identify what still needs review in a report.

## 1. The meaning of a link

Let A, B and C denote three accepted calculations giving 100, 105 and 103 million respectively. Keep the question fixed, including the reporting date, entity, perimeter, unit, definition and permitted basis of comparison. Ask which **different** calculation can replace a particular one for present use at a specified cutoff.

Write **A → B** when the evidence establishes that B replaces A for this question. The arrow says something stronger than “B arrived later”. It requires competent evidence of replacement in the same scope. Even two calculations giving 100 could be separate occurrences.

Use a finite history where replacement can be followed through successive links. If the first change concerns one bank and the second concerns only another, this condition may fail. Exclude cycles. A path back to its starting point calls the direction of replacement into question. Assume the original is sufficiently identified, historical evidence is suitable for the inquiry and any required access has been established. A revoked qualification needs its own assessment.

First consider a complete history. Two searches have different jobs.

- Find the **family** by following links in either direction from the selected calculation. This search finds competing branches, including ones connected through an earlier result.
- Find **possible successors** by following the arrows forward from the selected calculation. This search establishes which replacements actually apply to it.

An **end** is a calculation with no outgoing arrow. Assess each end for this use on separate evidence. It may be current, known to be unsuitable for present use, or unresolved. For example, a control file can establish that a calculation used a stale classification. A missing control may leave its status unresolved.

## 2. Two competing corrections

Suppose the reader requires agreement across the family. Choose a replacement only if the family contains **one current end, no unresolved end and a forward path to that current end from the selected calculation**. The path must include at least one arrow. A current end may itself require no correction.

| Established links | Evidence about the ends | Replacement for A | Replacement for C |
| --- | --- | --- | --- |
| A → B and A → C | B and C both current | Two candidates | No agreed choice |
| A → B and A → C | B current, C unresolved | Undetermined | Undetermined |
| A → B and A → C | B current, C known stale | B | No path to B |
| A → B, A → C and C → B | B current | B | B |

In the third row the analyst holding 100 can follow the link to 105. The analyst holding 103 would have to travel **back** to 100 and then forward to 105. That explains why the two figures compete. It supplies no evidence that 105 replaced 103. The last row adds precisely that evidence.

A search restricted to forward arrows can miss the opposite problem. Suppose A → B, A → C and B → D, with C and D current ends. From B, only D is reachable going forward. A reader concerned solely with B's branch might accept D. A reader who needs the whole family to agree must also examine C. Specify which claim the report makes.

## 3. Agreement across every branch

If every end is current, there is a useful local test for a single end in a connected family. **Whenever one calculation has two immediate replacements, those two must be able to reach a common calculation.** Either one can itself be the meeting point. With more than two replacements, check every pair.

For example, A leads separately to B and C. If B and C both lead to D and there are no other links, D is the only end. Agreement on the number alone would be insufficient. The meeting point must be the same occurrence.

To see why the test works, first suppose there is only one end. Every path can be extended to it because the history is finite and has no cycle. Any two branches can meet there.

Conversely, work back from the ends. An end has itself as its only final destination. Suppose every immediate replacement of an earlier calculation has just one final destination. Two replacements that can meet must have the same destination, since they can both continue from the meeting point. The pairwise test therefore gives the earlier calculation a single destination too. Repeating this argument assigns the same end to the two sides of every arrow and thus to the whole connected family.

The conditions matter. Two calculations pointing at each other have no competing immediate replacements and no end. Also, a family with a proven stale end may still provide an answer for A under §2 even when the branches never meet.

## 4. A test for missing links

Suppose A → B is established. Two records might be missing, one for A → C and one for C → B. Assume B and C would each be current if left as an end. The list of calculations and the list of possible links are complete.

| Additional links present | Ends in A's family | Answer for A |
| --- | --- | --- |
| Neither | B | B |
| C → B only | B | B |
| A → C only | B and C | Disputed |
| Both | B | B |

Reading only the first and last rows gives the same answer twice. The third row exposes the gap. A useful next check is whether **C → B is established**. If it is, B wins either way. If the record is absent and that absence is conclusive, the evidence for A → C still matters.

### The exact test

Draw a lower history with just the established arrows and an upper history with every possible arrow, including the established ones. Assume the upper history has no cycle. Any subset of the optional arrows can be present. Each calculation has a fixed assessment that would apply if it were an end. In particular, adding a link cannot itself change that assessment.

For a proposed replacement T of S, require all three conditions.

1. There is a forward path of positive length from S to T in the lower history.
2. T would be current and has no outgoing arrow even in the upper history.
3. Examine every other calculation V that would be current or unresolved and has no outgoing arrow in the lower history. Start afresh with the upper history for each V. Remove **only the arrows leaving V**. Follow the remaining arrows in either direction from S. The search must **fail to reach V** in every such check.

The first two conditions keep T reachable and current as an end in every history. They are necessary because both extreme histories are allowed.

The third condition asks if a rival can join the family while still being an end. If a search reaches V, the history used in that check is an allowed example. It keeps V connected and gives V no replacement. A second current end defeats uniqueness. An unresolved one defeats the claim that all material alternatives are settled.

Conversely, suppose some allowed history contains such a rival. It has no arrow leaving V, so it contains every link needed to connect S to V without using an arrow out of V. The test retains that entire connection. It will therefore find the rival. Together these arguments prove that the three checks are necessary and sufficient.

For the table above, remove C → B from the upper history. A → C survives. This recovers the third row directly. Now suppose A → C is ruled out. The only possible link touching C is C → B. Removing it isolates C. When the link is present, C ceases to be an end. When absent, C is outside the family. B is certain in both cases.

### What the test costs and when it stops working

One forward search and at most one family search per possible rival suffice. Mark each calculation as it is reached. With lists of incoming and outgoing arrows, each family search can visit each calculation once and inspect each arrow at most twice.

If A → C and C → B must occur together, the third row is impossible. The test still gives a sufficient guarantee when it succeeds, but a failed check may now describe an impossible history. If the population itself is open, a missing calculation could introduce an entirely new branch. An incomplete page of search results alone supplies no upper history.

## 5. A check on small histories

Number n calculations in an order that allows arrows only from a smaller to a larger number. The order prevents cycles. For every possible arrow choose absent, optional or established. For each calculation choose one of the three assessments it would have as an end. Count each possible starting calculation separately, including starts without successors.

For each case, include or omit every optional arrow in turn until all combinations have been considered. In each resulting history apply §2 directly. Record whether both extreme histories name the same replacement and whether every allowed history names that same replacement. A refusal at both extremes counts as no named answer.

| Calculations | Cases | Same replacement at both extremes | Same replacement throughout | Misleading agreements |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 3 | 0 | 0 | 0 |
| 2 | 54 | 3 | 3 | 0 |
| 3 | 2,187 | 177 | 171 | 6 |
| 4 | 236,196 | 20,628 | 18,336 | 2,292 |
| 5 | 71,744,535 | 6,196,974 | 5,089,410 | 1,107,564 |

For three calculations there are three possible arrows, so there are 27 link descriptions, 27 assignments of assessments and three starts. Their product is 2,187. The test in §4 gives exactly the same guaranteed replacements as checking the complete set of histories for every row. The count includes differences in assessments that may never be used. It describes these examples and gives no probability for a real archive.

## 6. The report that used the earlier calculation

A report added 10 to A and showed 110. Suppose B is established as A's replacement. If the other input and the rule stay fixed, repeating the arithmetic gives 115. **The link A → B identifies a reason to review 110.** Establish separately whether anyone repeated the calculation, accepted a replacement report or sent it to a reader.

For a question about the original decision, keep the 100 and the evidence available then. For a question about present use, identify the relevant corrections and check their scope and competing branches. For a question about a delivered document, verify the edition actually received. A single “latest” label cannot answer all three.

## Related reading

- [Information available at a cutoff](01-Information-available-at-a-cutoff.md)
- [Attributing a review to a revision](06-Attributing-a-review-to-a-revision.md)
