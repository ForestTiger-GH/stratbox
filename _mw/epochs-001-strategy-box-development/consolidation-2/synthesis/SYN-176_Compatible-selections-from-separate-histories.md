# Which combinations of histories preserve a corrected report?

**Work 12 on SYN-001 H.** At 897e903b5d4fb3fcbc053bdd4a13a0fe5cad5db8 combine SYN-175 §§1–3, coverage/SRC-202 on 244:97–113,125–130,181,245–254 and 245:35–90,135–139,198–202, IN-0041:753–761,944–952,974–981,1012 and IN-0047:519–556,589–593. These observations motivate one formal comparison. The examples below are invented. The earlier texts and their original studies share evidence. No demonstration with an installed host.

## 1. Recoverability of a prefix

Engine Science 02/04 supposes one ordered history. Here the local order for each of several owners is known but the cross-history evidence consists of implications. Each event requires all earlier events of its own history and the listed events elsewhere. Use a single compatible lineage per history, all indispensable bytes and associations for each offered copy and verified complete prefixes, including an empty prefix. A saved prefix preserves its earlier events. It may have to be used in full. An unsaved intermediate prefix is unavailable for separate selection. Permit any combination subject only to those implications. This allows a recorded request with no later response yet. The consumer wants to preserve selected events, without requiring the exclusion of any later one. Neither a wall-clock instant nor a newly actionable command is inferred.

The union of two possible selections is possible. Its last position per owner is one of the two allowed endpoints. Every included event brings its prerequisites with it. Finiteness therefore gives a greatest selection. Repeatedly reduce a currently offered length which includes an event lacking a prerequisite. Choose the greatest available endpoint strictly before that event. A valid selection bounded by the current lengths can never have that prerequisite, so it remains bounded after the reduction. Each step removes at least one endpoint. The end satisfies the conditions and dominates every alternative. A jointly retained backup proves a possible selection more directly but need not be the greatest one available.

In the opposite direction start with the needed events. Follow links from an event to earlier local history and to required events. Also draw a link from each unavailable endpoint to its immediate successor or to impossibility at the last position. Every selection containing an event must include everything thus reached. If impossibility is absent the reached positions themselves supply feasible prefixes, since a highest reached position cannot require a later one. They give the least selection supporting the request. Cycles introduced by unavailable endpoints are harmless when closed without reaching impossibility. Equivalently mark every position from which impossibility is reachable and keep the others to obtain the greatest selection. Each search can mark each vertex once and follow each link once.

## 2. A concrete dependency and missing copies

Use S for source records, C for calculations and R for reports, with positions one through three each. S1 records balances 200 and 210. S2 replaces 210 by 212. S3 records a receipt referring to R2. C1 uses S1 to get growth of 5 percent. C2 uses S2 for 6 percent. C3 records the one percentage point change from C1 to C2. Each report Ri requires Ci, and successive local positions include the earlier history. This lists all cross-history dependencies, including S3 requiring R2. No delivery beyond the recorded evidence follows.

Use available nonempty lengths S 1,3, C 1,2 and R 1,3. Write the lengths in that order. From 323 remove R3 for lack of C3, then S3 for lack of R2, then C2 for lack of S2. All 27 choices leave just 000,100,110 and 111. Changing **one** availability can change the result as follows.

| Additional length | Feasible choices | Greatest | What is regained |
| --- | ---: | --- | --- |
| S2 | 9 | 221 | Corrected calculation |
| R2 | 5 | 322 | Corrected report and the associated source receipt |
| C3 | 5 | 333 | All three histories |

For C2 follow its requirement for S2, then the gap to S3, the requirement for R2, the gap to R3, the requirement for C3 and the final gap to impossibility. Any single additional endpoint must remove a gap on this path. All three possibilities suffice by the table. Starting from R2 itself the shorter path through R3 and C3 rules out S2 alone. In particular the report copy can rescue the earlier calculation even though the calculation never used that report as a numerical input.

When each missing endpoint can be made available at a fixed nonnegative cost independent of the others, the least cost is that of separating the requested positions from impossibility by deleting only gap links. Any recovery must break every such path. Conversely the reached positions after a separation provide a sufficient set. Allow multiple requested positions by taking their union as the starting set. The argument does not assume that one shortest path suffices. For example two separate last entries with no offered copy and no cross-links have two disjoint paths. Both copies are needed. Selection fees, rights that conflict, mutually exclusive deployments and changing lifetimes can defeat this cost model.

## 3. Check and limits

Enumerate all 512 availability patterns of the nine positive lengths, retaining zero. For each inspect all 64 triples of lengths from zero to three. Require availability at the selected endpoints, s ≥ 1 for c ≥ 1, s ≥ 2 for c ≥ 2, c ≥ r and r ≥ 2 for s = 3. Across the 32,768 pairs of an inventory and a triple, 2,176 selections qualify. Each inventory has a feasible union. Compare each union to the complement of positions reaching impossibility by successively allowing each of nine positions as an intermediate. The first comparison detected an omitted R3 to C3 requirement in the link representation. Restoring that edge gives agreement for all 512. The 96 inventories with only the empty selection and the 96 preserving R3 are disjoint.

| Requested event | Recoverable | Its own endpoint offered but event unrecoverable |
| --- | ---: | ---: |
| C2 | 256 | 88 |
| R2 | 192 | 112 |
| R3 | 96 | 160 |

**Work 10 result.** E can infer the retained report evidence, V still decides what the numbers mean as of the selected date, and H must establish who may act now. If the restored copy cannot answer whether a transmission already happened, the inference ends before sending again. A coherent collection can be stale or impossible to read by a deadline. See Engine Science 02/05 for time and Plugins 02/04 for surviving copies. One mutually exclusive pair of histories can defeat closure under union. A summarized state lacking earlier evidence defeats the prefix premise. Gaps in the prerequisite list leave only a conditional conclusion. Return changed lineage, missing evidence, actual recovery costs or exclusive choices to this comparison. Return actual profile behavior to 146. No policy for deletion, retention, grants or resubmission.
