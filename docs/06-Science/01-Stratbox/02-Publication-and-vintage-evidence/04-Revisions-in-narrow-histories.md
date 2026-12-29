# Revision choice in a narrow history

**An observation can disappear from the latest edition and reappear when an analyst asks for less data.** The date, the ranking rule and the surviving source rows can all be correct. What changed is which editions still have a voice in the comparison.

Consider a publisher that replaces an entire issue. The question is whether a smaller history can reproduce the answer to a fresh inquiry about that issue. The examples distinguish reading a recorded answer from repeating the selection that produced it.

## Contents

1. Compare two requests against a replacement.
2. Identify exactly when the two orders disagree.
3. Count the failures and the affected observations.
4. Determine which evidence a smaller view can preserve.
5. Change the scope of the correction or the inquiry.

## 1. Two requests on the same day

One issue reports two monthly amounts, X and Y, for the same reporting date. The publisher then issues a complete replacement. Both editions qualify at the time of the inquiry. The publisher orders the second above the first. Assume the reader has established the full membership of each edition.

| Edition | X | Y |
| --- | ---: | --- |
| Earlier | 20 | 60 |
| Replacement | 20 | Absent |

A reader requests Y. Choosing the governing edition first gives **no Y**. An explanation can still quote the earlier 60 and say why it lost. A record of this decision with an explicit expectation for Y retains a useful answer even if X is omitted from the display.

A second reader takes just the historical rows for Y and repeats the rule “use the highest eligible edition represented in the rows”. The only row says 60. Its edition now wins. All the surviving rows for Y were authentic, yet the calculation answered a different question.

Ask the second reader for **both** X and Y. Even though the two values of X are equal, its later occurrence restores the missing competitor. With the whole-issue rule back in force Y disappears. Keeping an arbitrary representative of equal amounts can destroy this protection again.

## 2. Condition for a reversal

Let A and B be the sets of positions supplied by the earlier and later editions. Q is the set requested. All three are nonempty. Each present position has one qualified amount. A reported zero counts as present. A position absent from the governing edition stays missing. Hold the ranking fixed, retain the expectation Q and suppose an edition enters the new comparison exactly when at least one of its rows survives.

| Rows surviving within Q | Choose first, then restrict | Restrict first, then choose |
| --- | --- | --- |
| B contributes at least one | All and only the rows of B in Q | The same. B still wins for the entire issue. |
| Only A contributes | No rows | The rows of A in Q |
| Neither contributes | No rows | No rows. The evidence about the winning edition may still differ. |

Thus the **amounts returned** differ exactly when B misses Q entirely and A meets it. In particular a request can contain three missing positions and one position still present. That single survivor suffices to prevent revival of all three old amounts under these assumptions.

With more than two strictly ranked editions the governing question stays the same. If the true winner has no row in Q, the restricted comparison goes back to the highest eligible edition that does. It takes only its matching rows. Looking back separately for each missing position can instead collect amounts from several different issues or revisions. No one edition need have contained the resulting table.

**Splitting first can also change the result.** Suppose a first edition contains X alone and its complete replacement contains Y alone. Two analysts work on disjoint positions. The first selects X from the earlier rows, the second Y from the later rows. Their union has no duplicate positions, yet the publisher's latest issue contains only Y. Resolving independent groups separately works when no decision in one group can affect the other. Disjoint output coordinates alone cannot establish that independence.

## 3. Counts of requests and of values

Suppose there are n possible positions. Count each ordered triple of nonempty sets A, B and Q once. There are `(2^n − 1)³` triples. For a request of size k, the number of discrepancies is

`C(n,k) × (2^(n−k) − 1) × (2^n − 2^(n−k))`.

Choose the k requested positions. The later edition can contain any nonempty subset of the other positions. For the earlier edition remove every selection drawn entirely from outside the request. This counts a request that recovers two old values just once.

| Positions | Triples | Discrepancies | Old values returned across discrepancies |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 0 | 0 |
| 2 | 27 | 4 | 4 |
| 3 | 343 | 54 | 60 |
| 4 | 3,375 | 496 | 608 |
| 5 | 29,791 | 3,870 | 5,200 |
| 6 | 250,047 | 27,664 | 40,512 |

For n = 3 a request for one position accounts for 36 failures, a pair for 18 and all three for none. Of the 18 failures on pairs, six recover both earlier values. Choose the omitted position in three ways. B then consists of that position alone. A contains the requested pair and can include or omit the third position. This explains the six extra values in the last column.

Two counts check the general result. At each position there are six assignments of membership in A, B and Q that avoid a coincidence of B and Q. Five of those also avoid a coincidence of A and Q. Four keep B absent, and three meet both exclusions. Inclusion and exclusion therefore give `6^n − 5^n − 4^n + 3^n` discrepancies. A counted case necessarily has a nonempty A, B and Q.

To count old values, mark one position in both A and Q. B must omit it. At each other position again allow six assignments, then exclude the cases in which B is absent everywhere. The total is `n × (6^(n−1) − 4^(n−1))`. The table counts logical possibilities. Publisher practice and the way users choose subsets could make their frequencies quite different.

## 4. A sufficient record of absence

Suppose a reviewer can learn which issue governs Y but has no reason to see X's amount. To establish the historical answer it can suffice to retain all of the following facts with a trustworthy link between them.

- The identity of Y, its membership in the requested scope and the applicable issue family.
- The eligibility boundary, the whole-issue rule and evidence that the identified replacement outranked every applicable alternative.
- Coverage of Y by the replacement decision and evidence of Y's absence within that complete scope.

A trusted complete inventory of positions can establish the third fact. So can an authoritative determination about Y specifically. A list of edition titles alone cannot. A partial extraction that found no Y leaves open a failed read, an omitted worksheet or a restricted field. Keeping the last visible value with a label such as “old” helps explain an earlier answer but cannot close those alternatives.

Reading the old determination can be much cheaper than comparing the history again. It supports the original question within its stated assumptions. A reader who needs to challenge the ranking may need the discarded alternatives. A reader asking for the latest answer needs evidence through a new boundary. When learning that a correction exists is itself restricted, even the explanation of absence can require a different grant.

## 5. Changes to the question

If the second publication was a **patch to X**, the first Y can remain effective. If the cutoff preceded the replacement, 60 may be the right historical answer. A correction that explicitly withdraws Y can leave a row recording the withdrawal. Such a row may keep the replacement in the comparison without supplying a numeric value. Count evidence-bearing entries separately in that model.

An edition with no rows at all, a tie without precedence, an unresolved change of definition or a population assembled from more than one independently revised issue violates the counting assumptions. Establish the replacement boundary separately for each affected group. A fresh comparison can sometimes be made on very little data. Its sufficiency depends on the decisions those data can still support.

## Related reading

[Eligibility at a cutoff](01-Information-available-at-a-cutoff.md) · [Evidence in a reopened table](../05-Reproducibility-and-cost/04-Reopening-selected-tables.md)
