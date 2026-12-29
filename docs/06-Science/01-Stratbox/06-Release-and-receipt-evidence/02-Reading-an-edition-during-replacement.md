# Reading an edition during replacement

**A reader can collect a combination of workbooks that was never present together.** The possible combinations depend on how the reader selects each member as well as how the writer replaces them. Even a single switch from one complete edition to another can split a sequence of reads.

Consider a national book and three regional books. An analyst needs the four members of one selected edition. The examples distinguish the bytes collected, the states at the destination and the decision that authorized a release.

## Contents

1. Reconstruct a collection that never existed at the destination.
2. Count the combinations for different reader orders.
3. Examine a single change of edition.
4. Distinguish a changed member from a changed decision.
5. Check what a recipient can actually prove.

## 1. Four names that never disappear

Number the roles 1 through 4 in writer order. Let **A** mean the old member of a role and **B** its new member. Each role changes once. All four new members differ from their predecessors. Each read or replacement of one member takes effect at a single instant. There is one writer and every read succeeds. The model excludes a torn file, a missing name and other changes.

| Event | Contents at the four names immediately afterwards | Reader's observation |
| --- | --- | --- |
| Read role 1 | AAAA | A for role 1 |
| Replace role 1 | BAAA | |
| Replace role 2 | BBAA | |
| Read role 2 | BBAA | B for role 2 |
| Read role 3 | BBAA | A for role 3 |
| Replace role 3 | BBBA | |
| Replace role 4 | BBBB | |
| Read role 4 | BBBB | B for role 4 |

The analyst gets **ABAB**. At the destination the new members always formed a prefix. In particular, role 1 was already new whenever role 2 was new. The reader's copies cannot represent a single instant at that destination.

## 2. Reader order and the number of possible collections

Count only roles whose contents differ, and call their number k. Keep membership and role identities fixed. For k greater than zero two vectors represent the intended editions. Any other vector of these old and new contents is mixed.

| Observation | Possible vectors for positive k | Mixed vectors for four changed roles |
| --- | ---: | ---: |
| One instant in a fixed sequence of individual replacements | k + 1 | 3 |
| Separate reads in writer order | 2ᵏ | 14 |
| Separate reads in reverse writer order | k + 1 | 3 |
| Separate forward lookups across a single switch of the entire edition | k + 1 | 3 |
| One selection held for all reads of immutable members | 2 | 0 |

For a single instant, each write adds one new member to the prefix. For separate forward reads, handle each role in turn. Read before its write to get A, or immediately after to get B. Then move on to the next role. The writer order and the reader order both hold for every choice. This constructs all 2ᵏ vectors. At k equal to four, 16 minus the two complete editions gives 14.

For a reverse reader, once a new member is seen, every lower-numbered role has already changed. Those roles are still to be read. The new contents must form a prefix when the observations are put back into role order. Every such prefix is possible by pausing the writer at that stage. Reverse order therefore excludes ABAB. It still admits BBAA.

### 2.1. A test for any fixed read order

For individual replacements, write the desired observations in the order the reader will ask for them. Look for a request for new role i followed by old role j with j smaller than i. That pair is impossible. The write of j must already have occurred before the new i could be read.

The absence of such a pair is sufficient under the model. Start with all old members. Advance the writer only as far as necessary for each requested new member. Read an old member without advancing. If it were already new, a previous request for a higher-numbered new member would have produced the forbidden pair. Finish any remaining writes after the reads.

This test decides whether a history is possible. It cannot establish that the writer actually followed that history or how often a collection would occur.

## 3. One switch and several lookups

Now prepare two complete immutable editions in separate locations. A single designation changes once from A to B. At any one instant it identifies a complete edition. Suppose the analyst asks for the designated edition again before opening each role.

Reading roles 1 and 2 before the switch and 3 and 4 after it gives **AABB**. In a forward read the new members now form a suffix. There are five possible results, one for each place to put the switch. The count equals the number of instantaneous states in the earlier example, but the three mixed vectors are different. BBAA is impossible in this forward read under a single A-to-B switch.

Resolving the designation once, then reading every role from that same immutable edition, excludes both kinds of mixing. The selection must identify the exact members. The reader also needs continuing access to them. If a member expires halfway through, the result can be incomplete. Switching to the current edition for the missing member reintroduces the original problem.

Holding an old edition available costs storage and can conflict with retention limits. Excluding changes during a read can delay writers. Comparing the collected set with a reference held independently can detect a mismatch after collection at the cost of a failed read. It does not repair the collection. A reader who needs just one specified historical value may have no reason to collect all four books.

## 4. Fewer changed roles and different decisions

If three books are reused and only the national book differs, k is one. Both contents vectors correspond to intended editions. No combination of these bytes alone exhibits a mixture. If k is zero there is only one vector. Two approvals can still cover different dates, evidence or uses. Unchanged bytes cannot establish which decision applies.

Conversely, an edit to a heading's color can change the bytes without changing a single amount. For a numerical check suppose cumulative March and June disbursements are 100 and 260 **thousand** on a common basis. Their difference is 160,000 base units, or 0.00016 billion. A correction to 270 gives 0.00017 billion. Both display as 0.000 billion at three decimal places. If the source unit were millions, the first answer would be 0.16 billion. The role, issue, source scale and stored amount matter even when the screen looks unchanged.

## 5. Correct copies and simultaneous presence

Even exact agreement with a prior expectation can leave one question open. Relax the earlier assumption of a transition between two complete editions. Suppose the expected first two members are P and Q. The destination passes through these pairs, with X and Y different from the required members in their positions.

| State | First role | Second role | Read |
| --- | --- | --- | --- |
| S1 | P | X | First matches. |
| S2 | Y | X | Neither matches. |
| S3 | Y | Q | Second matches. |

A reader can now hold the exact required pair. The destination never held it together during these states. Keep two other correct members unchanged and the same objection applies to a four-book edition.

For the copy in hand, check all required roles and their actual bytes against a separately established expectation. For joint presence at the destination, also establish one common view or stability throughout the inspection. For a claim about a particular dispatch or approval, seek the corresponding occurrence and decision. A receipt generated from the same erroneous selection can agree with every member while the original observations contradict the reported number.

## Related reading

[Verify the calculation and destination](01-Verifying-a-delivered-edition.md) · [Identify the information available at a cutoff](../02-Publication-and-vintage-evidence/01-Information-available-at-a-cutoff.md)
