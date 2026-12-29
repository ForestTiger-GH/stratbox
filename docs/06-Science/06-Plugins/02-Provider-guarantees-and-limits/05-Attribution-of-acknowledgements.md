# Attribution of acknowledgements

**A provider can confirm an outcome without identifying which request a particular reply describes.** Sometimes every admissible assignment gives the same answer for one transfer. Sometimes the same number of positive replies leaves a required transfer unresolved. The difference depends on what the channel guarantees and what other evidence distinguishes the occurrences.

Suppose an extension reports on three transfers for one edition. The caller has three responses and wants to establish which files were accepted. This article tests the inferences possible under different public guarantees. It assumes no particular provider, storage technology or message format.

## Contents

1. Determine the strength of the acknowledgement.
2. Recover possible associations from independent evidence.
3. Identify the outcomes that all associations preserve.
4. Check the effect of incomplete and contradictory evidence.
5. Separate a past occurrence from a present state before any repeat.

## 1. What the provider attests

Begin with one request to deliver a table. A successful return can describe several events.

| Statement supported by the response | Further question still open |
| --- | --- |
| The provider received the request. | Did it accept the work? |
| The provider accepted responsibility. | Did the named change take effect? |
| The required material was observed at the destination. | Did this request place it there? |
| The specified conditional replacement occurred. | Is that edition still there? |
| A delivery channel accepted a notice. | Did the intended person read or act on it? |

The choice of guarantee matters even for a response that confidently says “confirmed”. Fix the provider and its authority, the exact occurrence, operation, object, destination, relevant conditions and required event. A successful call can establish the association through a channel that binds its one response to the exact invocation. A later search across many calls needs its own basis for that association.

A client can add a local request number to its copy of a reply. This helps the reader find the request. It cannot establish that the provider answered that request unless the association was already justified. If an outer description and the enclosed reply identify different operations, resolve the conflict before relying on either. A positive description around an uncertain response cannot establish the missing effect.

## 2. Three transfers and three distinct replies

Consider a tightly limited example. The provider guarantees exactly one authentic distinct response per transfer. The three responses form the entire set for transfers A, B and C in one scope. Their order in the report has no significance. Evidence independent of the status narrows each reply to a nonempty set of possible transfers. There are no other constraints. A response can say that the effect is unknown while still counting as a response.

Write AB for “could concern A or B”. An assignment such as BAC means that the first reply concerns B, the second A and the third C. Check the six permutations ABC, ACB, BAC, BCA, CAB and CBA against the three candidate sets. A transfer cannot be used twice.

| First reply | Second | Third | Assignments that survive |
| --- | --- | --- | --- |
| AB | B | BC | ABC |
| AB | AB | ABC | ABC, BAC |
| AB | BC | AC | ABC, BCA |
| A | A | BC | None |

In the first row B is occupied by the second reply. Removing that possibility from the other two sets locates both replies. In the second row C can occur only last, although the last reply by itself carries the least specific evidence. In the third row each reply can change its association. The fourth mentions all three transfers but has no consistent interpretation. The first and second replies both require A.

At least one assignment must survive before the model can support an inference. If none survives, check scope, counts and witnesses. Declaring a particular occurrence confirmed because no surviving assignment contradicts it would accept a conclusion from inconsistent premises.

## 3. Identifiability of the effect

Take two confirmations followed by an unknown result. With AB, AB, ABC, both assignments confirm A and B. Nobody can tell from these facts alone which confirmation belongs to A. Yet every possible assignment places the uncertainty on C. A promise requiring just A and B can be met if these confirmations have the right strength.

Change only the candidate sets to AB, AC, BC. ACB and BAC are now possible. Under ACB the unknown is B. Under BAC it is C. A is confirmed in both. The positive count remains two. The evidence no longer settles a promise requiring A and B.

This gives a general test. For each intended transfer, collect the statuses assigned to it by all compatible histories. A single status is determined under the assumptions. Even if several statuses remain, a narrower statement that holds in all the histories can survive. For instance there may be evidence of at least one successful handoff in a pair without evidence about which one. Deciding a requirement about named members by counting alone would lose the distinction.

### 3.1. Exhaustive check for three transfers

Each reply has seven possible nonempty candidate sets. For each of the 343 ordered triples of sets, count the surviving permutations. In a separate pass over those survivors compare the letter at each position. The distribution is a check on the logical test, independent of any chosen pattern of statuses.

| Compatible assignments | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Triples of sets | 96 | 150 | 69 | 18 | 9 | 0 | 1 |

One forbidden association removes two permutations, ruling out exactly five survivors. Among the 247 consistent triples, 150 fix every position, 63 fix one and 34 fix none. Fixing two positions necessarily fixes the third. Among the 96 inconsistent triples, 18 still mention all the transfers. To verify the last count, omitting a given letter leaves three possible sets per reply. There are 3 × 3³ such triples counting all choices of omitted letter. Three triples with just one letter were counted twice, leaving 78 that omit a letter. The remaining 96 − 78 are inconsistent despite full apparent coverage.

These counts describe a small constructed population. A real provider can systematically supply stronger or weaker evidence. A single direct binding may answer the question with no enumeration.

## 4. A duplicated response or a missing witness

Relax the guarantee of distinct responses. Two confirmations might now be copies of one reply to A. Even if the third concerns C, there may be no evidence about B at all. Equal response bodies do not prove a duplicate either. Two genuinely separate occurrences could have produced identical statements.

A delayed reply from yesterday can cause a similar error. Matching the table name and destination does not bind it to the current edition. Even an identical edition can have been requested in two distinct transfers. A provider change can also reset the meaning of a local sequence number. Restrict the comparison to the right scope and establish whether an earlier reply can legitimately answer a new question.

If the set is incomplete, a direct authoritative record can still settle one transfer. The inference by elimination for the other two requires a new argument. Losing a witness and finding a contradictory witness both weaken the original inference, for different reasons. The latter can call into question the reliability of the surviving evidence itself.

## 5. Before a repeat

Suppose a write of X was conditional on the old contents being Y. A later inquiry finds X. Compare two histories.

1. The requested conditional replacement changed Y to X. Its acknowledgement was lost.
2. Another writer placed X before this request took effect. The requested change was refused.

The present contents agree. A promise to make X available now may be satisfied. To prove that the specified transition occurred under the condition, seek evidence tying that occurrence to the prior state and the actual change. Reading the current contents again cannot settle the disagreement. The reverse can happen too. A successful replacement followed by another change can leave Y in place today.

A missing result from a search after a retention boundary can mean that the provider no longer knows. It gives no general permission to repeat the transfer. Revisit the exact intent, the event still owed, the reliability of the inquiry and the effect a second attempt could have. Any new grant or new condition applies on its own terms. A receipt can establish a historical fact without authorizing another action.

## Related reading

[Required transfers and completion markers](../../01-Stratbox/06-Release-and-receipt-evidence/05-Required-transfers-and-completion-markers.md) asks what the edition promise requires once the individual effects have been established.
