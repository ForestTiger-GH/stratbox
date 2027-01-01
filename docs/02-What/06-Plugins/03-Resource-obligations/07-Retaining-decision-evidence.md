# Retaining decision evidence

A watch has examined the latest event. Its queue is empty. The analyst asks why yesterday's correction generated no notice. **The service can know where to continue without being able to explain yesterday's decision.**

**Target definition RK-1.** Proposed retention duties for service decisions under [PS-04 through PS-06](../01-Provider-capabilities/01-Optional-services-and-effect-evidence.md). Applies to advertised inquiry, explanation and protection against repeated effects. [EX-01 and EX-02](../../03-Engine/04-Continuity-and-retention/06-Expiry-correction-and-retirement.md) govern the corresponding application claims.

## Contents

1. What must still be answerable?
2. Which decisions use the allowance?
3. What can disappear first?
4. Which rights continue after expiry?

## 1. What must still be answerable?

**RK-01 · Purpose.** Distinguish the last processed position, each individual selection or exclusion, the accepted order, attempted effect, final decision and evidence of receipt. Identify the promised questions and the material available for each. An empty queue cannot show whether a notice was unnecessary, delivered, withdrawn or lost.

**RK-02 · Retention term.** State the start and end conditions for each promise, including any clock, limit, renewal, competition and rule at equality. A promise to answer all inquiries for a day requires protection for that day under the agreed demand. Room for a fixed number of decisions alone cannot establish that term.

## 2. Which decisions use the allowance?

**RK-03 · Population.** Identify the deciding scope, event stream, watch or request, position, applicable selection rule and relevant versions. State whether a decision to exclude uses space, whether prior answers can be revised, what counts as an update and which other consumers draw on the allowance. Two subscriptions examining one event can produce two decisions.

**RK-04 · Loss rule.** A caller relying on an exact interval must know the effective retention guarantee for that interval. Identify whether limits apply by age, entry, size, consumer or shared use and how competing updates can displace earlier evidence. A rule preserving the latest position per watch need not preserve its last decision.

## 3. What can disappear first?

**RK-05 · Shared limit.** Two services each retain five decisions across watches A, B and C. Both begin with A1 through A5. Each receives B1, B2, A6, C1 and A7 in order, all exclusions. Each addition removes one decision. Consider two permitted offers.

| Rule | Final decisions |
| --- | --- |
| Remove the earliest addition overall | B1, B2, A6, C1, A7 |
| Mark the receiving watch as most recently updated, then remove the earliest decision from the least recently updated nonempty watch | A3, A4, A5, A6, A7 |

In the second offer the first two additions displace A1 and A2. A6 and C1 displace B1 and B2. A7 displaces C1. Both services can continue from the same three positions. Only the first can still supply the C1 decision from this history.

**RK-06 · Substitution.** For a promised review of C1, require the relevant decision and any necessary inputs, rule, authority and explanation. The two retained histories agree on A6 and A7 only. A replacement preserving the same count and continuation points can still fail the inquiry. A new calculation on changed inputs cannot recreate the old evidence.

## 4. Which rights continue after expiry?

**RK-07 · Distinct terms.** Ability to disclose an earlier answer, protection against duplicate effects and entitlement to retain material may end separately. A supplier promising protection beyond the answer period must still meet that promise. When protection itself is unestablished, apply [IQ-05](06-Inquiry-and-repetition.md) to any repeat.

**RK-08 · End of evidence.** Within permitted disclosure identify what has expired, what remains protected and where any continuing duty can be pursued. If the service retains only a general statement of its limit, it cannot assert expiry of a specific decision it cannot identify. Omission from the surviving window cannot establish a negative outcome.
