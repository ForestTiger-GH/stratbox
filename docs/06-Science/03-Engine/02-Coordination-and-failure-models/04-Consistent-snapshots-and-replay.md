# Consistent snapshots and replay

A returning client asks for a case and a position from which to resume reading events. Each returned field can be accurate when read, yet **the combined view can describe a state that never existed**. A subtler error arises when the view did exist, but at a different position. Continuing from the reported position can then miss an accepted change permanently.

The host here can account for an ordered history of changes to the case. The examples concern the relation between that history, a summary and later updates. They apply equally to a local caller and a remote reader.

## Contents

1. Define the boundary of the snapshot.
2. Exhibit an impossible pair of observations.
3. Count all orders of two changes and three reads.
4. Test whether replay repairs the result.
5. Distinguish current state from historical evidence.

## 1. What does the position cover?

A **cut** through an ordered history includes a specified prefix of committed changes. A snapshot at that cut gives the state resulting from the prefix for the promised scope. A continuation strictly after the cut should then supply the later changes relevant to the same scope. An event position needs its history, subject and selection rule to make that statement meaningful.

Suppose a snapshot includes changes through 1034. A change occurs at 1035 during the read. Returning a final position of 1035 while leaving the case at 1034 will cause a reader requesting changes after 1035 to skip the update. Recording 1034 first and then reading a case already reflecting 1035 can deliver the same change twice. A reader counting assignments can get the wrong total in either direction.

A valid cut at 1034 may still be useful even after a later change. Consistency at a stated position and freshness at the moment of use are separate properties. An order over case events also need not include an outside change to a file or a separate observation of whether someone is online.

## 2. A pair that never existed

Let X record acceptance of an answer and Y record a later replacement of the request. Assume these two acts occur exactly once, in that order. Each sets its own occurrence flag permanently from zero to one. The pair is initially 00, then 10, then 11. The first flag continues to report historical acceptance after replacement. Whether that answer is effective now requires the decision rule.

Read the first flag at x, the second at y and the number of committed acts at p. The five events are individually reliable and strictly ordered. There is no common read guarantee.

| Order | Returned pair and position | Discrepancy |
| --- | --- | --- |
| x, X, p, Y, y | 01 at 1 | At position 1 the pair was 10. The returned pair never existed. |
| x, y, X, p, Y | 00 at 1 | A real earlier state omits the already accepted answer. |
| p, X, x, y, Y | 10 at 0 | A real later state includes acceptance too early. |
| X, y, p, x, Y | 10 at 1 | All three observations describe the same cut. |

Reading both flags together can rule out 01. It still leaves the need to associate the pair with the right position.

## 3. How often do the readings agree in this model?

With only X before Y fixed there are 5! / 2 = 60 orders. For each, the first bit is one when X precedes x, the second when Y precedes y. Count how many of X and Y precede p to find the column.

| Read pair | Position 0 | Position 1 | Position 2 |
| --- | --- | --- | --- |
| 00 | 8 | 4 | 3 |
| 10 | 7 | 11 | 7 |
| 01 | 2 | 1 | 2 |
| 11 | 3 | 4 | 8 |

A second count places x, y and p independently before X, between X and Y or after Y. If the three regions receive i, j and k reads, the allocation contributes i! j! k! orders. For 00 at position 0, x and p must be before X. Put y there too for six orders or between X and Y for two more. For 01 there is only one possible placement of x and y, before X and after Y respectively. Adding p to the three regions gives two, one and two orders.

Only 8 + 11 + 8 = 27 orders agree with the reported cut. Five show the impossible pair. Seventeen omit at least one fact already committed by p. Seventeen include at least one later fact. The two sets overlap in exactly one order, x, X, p, Y, y. Thus 17 + 17 − 1 = 33 inconsistent observations. These are counts under a deliberately unrestricted read order. No timing frequencies are assumed.

## 4. Will the next page put it right?

Replay every act strictly after p and let each act set its flag to one. A missing act at or before p has no later opportunity to set its own flag. Each prematurely observed act, in contrast, is harmless to the final pair when applied again. The final state is therefore 11 in 60 − 17 = 43 orders. Sixteen of those began with an inconsistent snapshot. A correct final display can conceal a wrong earlier decision.

Now change the meaning of the event. An accepted answer increments a count. Applying it again to a snapshot already including it can produce two answers from one. Repeated delivery of a notification can have a further effect even if resetting the displayed count is harmless. A guarantee that covers one state update says little about a separate irreversible action.

Several forms of evidence can make continuation sound.

- Bind the represented state and its position to the same cut. The reader still needs the applicable later history.
- Allow overlap and retain enough identity and evidence to distinguish events already reflected from new ones. This trades coordination during the read for reconciliation work and retained history.
- Obtain a new trusted snapshot when only current state matters. This may lose the sequence needed to explain an earlier action.

If history has expired, starting from the oldest remaining page without reconciling the omitted interval gives no general assurance. A missing change could have been the only one affecting a field.

## 5. What can be recovered about the past?

In the two-act model 11 confirms both occurrences and the stipulated order. That result uses permanent occurrence flags, no other writers and known ordering. Now relax those premises and retain only the current status. A waiting assignment could have been cancelled directly or passed through running first. Both can end cancelled. A new snapshot can settle the current state without revealing whether a worker ever started.

For a reply under dispute, distinguish the order of historical acts, the governing terms for an accepted answer and the position the reader actually saw. A complete current history can answer the first while leaving the last unknown. Likewise restoring a correct snapshot after an error cannot by itself undo a release made in reliance on the earlier view.

## Related articles

- [Competing histories and writer handover](01-Competing-histories-and-writer-handover.md) considers what happens when the authoritative order itself is disputed.
- [Conditional changes and past decisions](03-Conditional-changes-and-past-decisions.md) tests the validity of changing a previously observed state.
