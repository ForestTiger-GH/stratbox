# Delivery order and retained revisions

**Saving every distinct input can still lose the answer to “Which one came last?”** An earlier file can arrive again. A new search among retained revisions can then choose a different answer from the one an observer saw.

Consider one reporting period, one delivery channel and one place where successive files replace each other. Assume every observed delivery is eligible, the order is known to the original observer and the files pass integrity checks. The results below compare selection rules under these assumptions. They do not determine the publisher's correction policy.

## Contents

1. Compare a delivery, a revision and a fixed selection.
2. Count histories that put the two selection rules in conflict.
3. Find the least evidence needed to recover an answer.
4. Locate a change between observations with imperfect timing.

## 1. When the old file returns

Let A and B be two different files. Give a file its next revision number on first appearance and reuse that number for a repeat. A carries 100 and B carries 130 for the same March cell. The revision numbers are local labels for distinct content.

| Delivery sequence | First appearances | Most recent delivery | Highest revision | Earlier exact choice of B |
| --- | --- | --- | --- | --- |
| A, B | A then B | B | B | B |
| A, B, B | A then B | B | B | B |
| A, B, A | A then B | A | B | B |

In the last row a reader asking for the last delivery gets 100. A reader selecting the highest revision from an allowed set containing A and B gets 130. Reversing the stored order of those two keys cannot change the highest revision. An exact choice of B needs no election. It still needs an intact, accessible B.

A policy requiring the publisher's effective correction needs independent evidence of that act. The return of A could be an intentional withdrawal of B or a stale copy sent again. Another admissible policy can hold both in conflict. If the issues themselves differ, precedence by reporting period can dominate both local rules.

## 2. How often can the two elections differ?

Count ordered histories of six observations drawn from A, B and C, allowing repetitions. The sixth observation gives both rules the same winner if it introduces a new file. If the first five observations contain k distinct files, exactly one old file agrees with the highest revision. The other k − 1 old choices produce disagreement.

| Files seen in the first five | Prefixes | Choices causing disagreement per prefix | Disagreements |
| --- | ---: | ---: | ---: |
| One | 3 | 0 | 0 |
| Two | 3 × (32 − 2) = 90 | 1 | 90 |
| Three | 243 − 3 × 32 + 3 = 150 | 2 | 300 |

For two files choose the pair and exclude the two constant strings. For three subtract every string missing a specified file, adding back the three constant strings counted twice. Thus 390 of 729 histories disagree. This is a count of possibilities. The model supplies no probability for a real return.

For m possible files and n observations, write U(t,k) for the number of strings of length t using every one of k specified files. Compute it by excluding missing letters, or start with U(0,0) = 1, use zero for impossible counts and apply for positive t and k

$$
U(t,k)=kU(t-1,k)+kU(t-1,k-1).
$$

The last letter either repeats one of k already present or introduces the one previously absent. For exactly k files in the complete history, choose the k labels in C(m,k) ways. Per choice there are (k − 1)U(n − 1,k) disagreements and U(n − 1,k) + kU(n − 1,k − 1) agreements. With three possible files and lengths one through eight the disagreement counts are 0, 0, 6, 30, 114, 390, 1,266 and 3,990.

## 3. What survives compression?

Suppose only the order of first appearance and the total observation count survive. If n = k every observation introduced a file and the last is known. When n exceeds k, first list the k files in the recorded order, then repeat the last until one place remains. Any of the k can fill that place. With just one file this makes no difference. With two or more, the last delivery is undetermined. If adjacent repeats are forbidden, two files must alternate and the first file plus the length suffices.

Collapsing consecutive repeats preserves the last file and the order of first appearance. It can lose the observation count, the time of a repeat and the selected file at a numbered observation. A verified choice at one cutoff is cheaper to keep than a full event history. It answers that particular question. For several earlier cutoffs, keep the changes with enough timing evidence to place each cutoff, including any gaps in observation.

## 4. Which clock locates a replacement?

At 09:00 an analyst reads the old contents. At 09:10 a request fails. At 09:20 the listing still shows the same publication date. At 09:30 the replacement is visible in the file. With comparable, fresh reads and one persistent switch, the switch visible to this observer lies after 09:00 and no later than 09:30. Neither intermediate observation narrows that interval. A verified read of the old contents at 09:20 would narrow it.

If the file can disappear, return or vary by access channel, those endpoints need not bound the first public appearance. Even two identical endpoint files can hide an intervening replacement. Record what each check could see. The time a reader could obtain the file can precede the time a qualified table existed and both can precede actual use. More frequent listing checks alone cannot repair a missing content observation.

## Related reading

[Revisions in narrow histories](04-Revisions-in-narrow-histories.md) changes which competitors survive. [Information available at a cutoff](01-Information-available-at-a-cutoff.md) examines the evidence for using a particular issue.

[Recovering earlier issues from archives](08-Recovering-earlier-issues-from-archives.md) asks which saved packages suffice if the same issue disappears and returns.
