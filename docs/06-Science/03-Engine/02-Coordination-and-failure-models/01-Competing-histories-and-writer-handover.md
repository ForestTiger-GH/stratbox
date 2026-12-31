# Competing histories and transfer of writing authority

**A unique result can come from the wrong writer.** One question is whether two changes competed for the same place. Another is whether the party that changed it still had authority. A count of duplicates can miss every error of the second kind.

Consider a record that permits one binding entry for a specified obligation. A writer is a party capable of making that entry. This model asks who was entitled to act when responsibility moved. The content of the entry and the rule for evaluating it are separate questions.

## Contents

1. Compare two histories with the same starting point.
2. Define a handover with six events and one position.
3. Count correct and incorrect histories.
4. Examine the limits of recovery from a copy.

## 1. Independent copies of the same record

Two copies begin with the same request at event 1. One accepts “yes” at event 2 and refuses a later “no.” The other accepts “no” at event 2 and refuses a later “yes.” Each contains one locally valid entry. Picking the largest sequence number cannot choose between them. Adding an unrelated event at sequence number 3 to the second copy makes its sequence longer without establishing its authority over the first.

If the entries are independent proposals, retaining both may be exactly right. An exclusive outcome instead needs grounds for ordering conflicting changes or resolving the conflict under an applicable rule. Ordering every unrelated task would add cost without deciding which of these histories is entitled to prevail.

## 2. A handover with six events

Assume one shared, initially empty position. Once filled, it stays occupied. Each event occurs once in a total order. Each attempt observes the effects of earlier events. Nothing retries automatically. A premature check or grant fails and has no later effect.

| Key | Event in the reference rule |
| --- | --- |
| X | The old writer A receives one copy of a command. It acts only before closure and only if the position is empty. |
| Y | A receives a distinguishable second copy of the same command under the same conditions. |
| F | A loses the right to make this change. |
| C | An inquiry establishes the complete history only if F has already occurred. |
| G | The successor B receives authority only if C succeeded. |
| N | B attempts the change once. It needs the grant and an empty position at that moment. |

For example, the order **F, X, C, G, N, Y** yields one entry by B. If A ignores closure, X fills the position, N encounters an occupied position and the entry belongs to A. Both histories have exactly one effect. Only one follows the reference rule.

## 3. The 720 possible orders

All six events are distinguishable, so there are `6! = 720` orders. The counts compare rules under identical orders. They imply no likelihood of any order in actual use.

**Reference rule.** A wins when the earliest among X, Y and F is X or Y. Two of three choices give `720 × 2/3 = 480` orders. For B to win, F must precede both copies and the four events must satisfy `F < C < G < N`. F must therefore be first. Among the five remaining events only one of the six relative orders of C, G and N works. This gives `5! / 3! = 20` wins for B. The remaining `720 − 480 − 20 = 220` positions stay empty.

**B ignores occupancy.** Let B act on a valid grant even when A already filled the position. There are `6! / 4! = 30` orders with `F < C < G < N`. Twenty already gave B a legitimate win. The other ten now produce both effects, leaving 470 orders with only A.

**A ignores closure.** Restore the occupancy check for both writers. Now the earlier of X and Y will fill any empty position regardless of F. B can win only when F, C, G and N occur in that order before either copy. X and Y have two possible orders at the end. B keeps two wins. A takes the other 18 legitimate B wins and fills the 220 positions that should have stayed empty.

| Key | Rule | A only | B only | Empty | Both | Orders differing from reference |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| R1 | Both checks hold | 480 | 20 | 220 | 0 | 0 |
| R2 | B ignores occupancy | 470 | 20 | 220 | 10 | 10 |
| R3 | A ignores closure | 718 | 2 | 0 | 0 | 238 |

Every row accounts for 720 orders. R3 gives **238 wrong histories without a duplicate**. Even identical amounts in the final record could conceal the difference in authority.

## 4. What a recovered copy can establish

The count assumes a single shared position, complete inquiry after closure and no further arrivals. Independent copies violate the first premise. A restored record missing the last accepted action violates the second. A delayed worker that can reserve or write after losing authority defeats the closure premise. Rejecting its final acknowledgement can leave its earlier effect intact.

A credible handover therefore depends on evidence of the original scope, outstanding attempts, the accepted history through the transfer and effective exclusion of conflicting older writes. A verified backup can preserve the record through its capture time without supplying any of the later evidence. If the former owner cannot be reached, silence alone cannot establish that it has stopped. Historical reading under permission can remain useful while the right to make the next exclusive change remains unresolved.

A supervised writer may provide the required order with modest infrastructure and long interruptions during absence. A continuously available service can shorten those waits at the cost of operating, protecting and recovering it. Neither arrangement proves the premises by its name. The six-event comparison establishes a distinction between checks, leaving the choice and reliability of any actual arrangement open.

## Related reading

[Determine how many publications must have followed withdrawal](../01-Authority-and-work-lifetime/09-Publication-after-withdrawal.md)
