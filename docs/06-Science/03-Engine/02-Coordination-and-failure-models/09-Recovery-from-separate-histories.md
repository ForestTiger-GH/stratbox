# Recovery from separate histories

A corrected balance changes growth from 5% to 6%. The analyst can find a saved copy of the calculation. The operator can find a later copy of the source records. **Neither copy may be usable in a coherent account of the correction.** In this example a missing report can prevent recovery of a calculation that preceded it.

There are two useful questions. How much of the recorded work can the operator recover together? If the analyst needs just one correction, which missing copy would make the difference?

## Contents

1. Follow the correction through three histories.
2. Find the greatest recoverable history.
3. Start with the one event the analyst needs.
4. Decide which extra copy would help.
5. Check every inventory of these nine copies.
6. Identify what the recovered history leaves open.

## 1. Three histories for one correction

Each column lists a separate sequence of accepted entries. The numbers down the left give local positions. Entries in the same row can have different dates.

| Position | Source register S | Calculations C | Reports R |
| ---: | --- | --- | --- |
| 1 | S1 records opening and closing balances of 200 and 210. | C1 calculates growth of 5% using S1. | R1 gives the first result from C1. |
| 2 | S2 corrects the closing balance to 212. | C2 calculates growth of 6% using S2. | R2 gives the corrected result from C2. |
| 3 | S3 records a receipt referring to R2. | C3 compares C2 with C1, a rise of one percentage point. | R3 explains the correction using C3. |

The two calculations use the same units, scope and opening balance. Dividing the increase of 10 or 12 by 200 gives 0.05 or 0.06. The receipt in S3 belongs to the source register because the custodian recorded the use of the correction there.

A **prefix** of length two contains the first two entries of a history, with the evidence needed to interpret them. In this example an operator can use a saved copy in full or omit that history. Each copy holds one such prefix. A copy through S3 includes S2. It gives no right or ability to present the register as stopping at S2 unless that shorter prefix is separately available.

Use these assumptions throughout the example.

- All copies are intact, accessible together and drawn from one history per column. Position zero is always available and means no entries.
- Each entry requires its predecessors in the same column. A later correction preserves the record of an earlier calculation.
- Across columns, C1 requires S1, C2 requires S2, each report requires its corresponding calculation and S3 requires R2. These are all the cross-column requirements.
- A selection is coherent if it uses available lengths and includes every prerequisite of every included entry. There is no further restriction on combining the copies.

This is a test of dependency order. A selection can preserve that order without ever having been the exact state of all three columns at the same instant.

## 2. How much can be recovered together?

Suppose the operator finds copies ending at S1 and S3, C1 and C2, R1 and R3. Write the three selected lengths in the order S, C, R. The latest copy of each gives **(3, 2, 3)**.

| Selection | What fails | Greatest remaining possibility |
| --- | --- | --- |
| (3, 2, 3) | R3 needs the missing C3. | Reports must stop at R1 because R2 has no separate copy. |
| (3, 2, 1) | S3 records a receipt for R2. | The register must stop at S1 because S2 has no separate copy. |
| (1, 2, 1) | C2 uses S2. | Calculations must stop at C1. |
| (1, 1, 1) | Every prerequisite is present. | The original 5% can be recovered in context. |

Keeping C2 and merely dropping the receipt from S3 would silently assume an option the operator lacks. With three choices per column including zero there are 27 combinations. Just four work, namely (0, 0, 0), (1, 0, 0), (1, 1, 0) and (1, 1, 1).

**Why does this method find the greatest selection?** Start with the longest available prefix of every history. When an entry lacks a prerequisite, shorten its history to the longest available prefix before that entry. Any coherent selection still within the current lengths must also lack that prerequisite. It must therefore omit the entry and everything after it in that history. The reduction has ruled out no coherent selection.

Each step removes at least one possible length. With finitely many copies the procedure ends. The final lengths satisfy every requirement and are at least as large in every column as those of every coherent selection. Any order of correcting violations gives the same answer.

Another way to see why a greatest answer exists is to take the longer prefix in each column from any two coherent selections. Every included entry belonged to one of them, so its prerequisites are present too. Each new length was already available. Repeating this operation combines all coherent selections.

## 3. What does one event force us to keep?

Ask for C2. Including C2 requires S2. There is no copy ending at S2, so including S2 forces us to go on to S3. That brings in the receipt. Follow the consequences one at a time.

| Required entry | Further requirement | Reason |
| --- | --- | --- |
| C2 | S2 | The calculation uses the correction. |
| S2 | S3 | No available copy stops at S2. |
| S3 | R2 | The register records a receipt for that report. |
| R2 | R3 | No available copy stops at R2. |
| R3 | C3 | The report explains the change in growth. |
| C3 | Impossible | No copy reaches C3. |

One chain ending in impossibility is enough to rule out C2. To establish success we must check **all** the requirements. This distinction matters when a report has several sources.

For any finite set of such histories, make a map of implications. Draw a link from each entry to its immediate predecessor, if any, and to each required entry elsewhere. Draw one more kind of link, a **gap**. Whenever a copy ending at a position is unavailable, link that position to the next position in the same history. At the final position link it to “impossible” instead. These extra links describe the available choices. They assert no change to the original sequence of events.

Start with the entries requested. Mark everything reached by following links, taking each marked entry in turn and inspecting its outgoing links once. A return to a marked entry needs no further work. Every satisfactory selection must include all the marked entries. If the search never reaches impossibility, the marked entries themselves suffice.

- They are prefixes because each predecessor is required.
- The highest marked position in each nonempty column is available. Otherwise its gap would force a higher mark or impossibility.
- All cross-column requirements were followed.

This gives the **least** coherent selection containing the requested entries. The direction of inquiry matters. To recover the greatest selection instead, start at impossibility and follow links backwards. Leave out everything reached. The remaining entries require only other remaining entries, and any omitted entry would force impossibility. Both searches inspect at most all the positions and links.

## 4. Which additional copy would help?

Return to the first inventory. Suppose one further verified copy can be obtained from another custodian. The following costs are invented and use one common unit.

| Extra copy | Cost | Coherent selections out of 36 | Greatest selection | New evidence available |
| --- | ---: | ---: | --- | --- |
| S2 | 1 | 9 | (2, 2, 1) | The corrected calculation |
| R2 | 2 | 5 | (3, 2, 2) | The corrected report and the receipt |
| C3 | 5 | 5 | (3, 3, 3) | The explanation of the change as well |

The cost of recovering C2 can be just one unit. With the new S2 copy, the least selection for that purpose is (2, 2, 0). Recovering the report R2 costs at least two. The chain starting at R2 in section 3 still reaches impossibility if only S2 is obtained. With the extra R2 copy, the least selection containing R2 is (3, 2, 2). The receipt and report now require each other for recovery. The report was written before the receipt. The reverse requirement comes from the missing S2 copy.

A useful rule follows. Obtaining a copy removes the corresponding gap link. **One copy suffices exactly when its gap lies on every path from the requested entries to impossibility**, assuming at least one such path exists. An unbroken path rules the purchase out. If none remains, the marked entries give a solution.

More generally, suppose any missing copies can be acquired independently at fixed nonnegative costs. The cheapest sufficient purchase is a minimum cost cut separating the requested entries from impossibility, with only gap links eligible for removal. Every successful purchase must make that separation, and every such separation suffices by the marking argument. For a small inventory try the subsets of missing copies in order of total cost. A search through every subset of *m* missing copies can require 2ᵐ trials. Testing one proposed purchase needs only one search of the map.

Two unrelated requested final entries can each have a direct gap to impossibility. Buying the cheaper of the two only solves one problem. If the same fee obtains both copies as a bundle, charging independently for each gap can overstate the actual cost.

## 5. All inventories for the correction

Each of the nine positive lengths can be available or missing. This gives 512 inventories. For each, allow the three selected lengths *s*, *c* and *r* to range from zero to three. Test endpoint availability first. Four more tests suffice.

1. If *c* is at least one, *s* must be at least one.
2. If *c* is at least two, *s* must be at least two.
3. The length *c* must be at least *r*.
4. If *s* is three, *r* must be at least two.

Of 512 × 64 = 32,768 combinations of an inventory and a selection, 2,176 pass. For 96 inventories only the empty selection works. Count an event as recoverable if any passing selection for that inventory includes it.

| Event | Inventories permitting recovery | Inventories with a copy ending at that event but no coherent way to include it |
| --- | ---: | ---: |
| Corrected calculation C2 | 256 | 88 |
| Corrected report R2 | 192 | 112 |
| Explanation R3 | 96 | 160 |

For a separate count of R2, first choose which of S2 and S3 are available. Three of the four choices provide the correction. Among the 16 patterns for C2, C3, R2 and R3 there are two successful groups.

- When R2 is available, either C2 or C3 must be available. The choice of R3 is free. This gives 3 × 2 = 6 patterns.
- When R2 is unavailable, both R3 and C3 must be available. The choice of C2 is free. This gives two more patterns.

The three first positions are optional, giving eight possibilities. Thus 3 × (6 + 2) × 8 = 192 inventories recover the corrected report. Of the 256 inventories offering R2 itself, only 3 × 6 × 8 = 144 succeed. The other 112 offer the report without enough context. The counts measure logical possibilities under the assumptions. They give no estimate of incident frequencies.

## 6. What remains uncertain?

If a later copy keeps only the current value, C2 may have erased the old calculation. The prefix argument then fails. If a reader can use either of two protected histories but cannot combine them, (1, 0) and (0, 1) can both be allowed while (1, 1) is forbidden. There need be no greatest choice. Conversely, if a custodian can extract and certify arbitrary shorter prefixes, some gaps disappear. In the first inventory, allowing that operation for all copies makes (3, 2, 2) available immediately.

A verified snapshot taken across all owners can establish one coherent selection directly. It still needs to cover the required files and the associations that give them meaning. A collection recovered from separate histories can likewise be coherent and too old for the intended review. Check its time and access conditions separately.

Finally, omitting a later event from the recovered selection says nothing about whether it happened. The original 5% can be documented even if 6% was already sent to a reader. Before sending a replacement, establish the history of the earlier delivery and who may act now.

## Related reading

- [Consistent snapshots and replay](04-Consistent-snapshots-and-replay.md)
- [Recovery points and deadlines](05-Recovery-points-and-deadlines.md)
- [Recovery after loss of a store](../../06-Plugins/02-Provider-guarantees-and-limits/04-Recovery-after-loss-of-a-store.md)
- [Competing histories and writer handover](01-Competing-histories-and-writer-handover.md)
