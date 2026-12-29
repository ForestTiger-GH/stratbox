# Which combinations survive a change of membership?

Work 10. Constructed controls for SYN-065 at the same input cut. The counts exhaust the specified finite sets. They measure neither prevalence nor operating performance. For the issue and temporary space examples use EVD-014 and 015 unchanged.

## 1. Complete routes

The alternatives in SYN-063 §1 require A, B and C together or D alone. Partition the sixteen availability masks by ABC all present or incomplete and D present or absent. Counts for both routes, ABC alone, D alone and neither are 1, 1, 7 and 7. A search accepting any available ancestor would reject only the empty mask. Conversely, requiring the union would reject eight feasible masks.

Consider two desired outputs with three eligible purchases. One covers both for five units. Two others cover one each for three units apiece. For each demand enumerate the eight sets of purchases, reject sets leaving any demand unmet, and add each purchase once. The singleton demands have minima three each. The two together have minimum five. If the two uses require incompatible source vintages, the common purchase no longer suffices. If using that route twice actually incurs two separate charges, the advantage can disappear.

At S, src/stratbox/actions/preparation/solver.py 13–26, 108–196. Vary only the order of the five dependencies in SYN-064 §3. They contribute 32, 32, 32, 32 and one rejected option. The root contributes the 130th rejection after its join fails, distinct from considering the root option first. The early limit here applies to retained reasons. Across 120 permutations of distinct dependencies, exactly the 24 with the singleton conflict last omit it from the first 128 reasons. The other 96 retain it. Removing one missing option restores the conflict in all orders. Do not extrapolate the graph to an actual domain request.

## 2. Means of compatible forecasts

Use authored parts (60, 40), (30, 90), (90, 30) with exact totals 100, 120 and 120. For each of the two parts and the total choose a nonempty subset of these three authors independently. Give equal weight within a chosen subset and zero outside. A missing row is left out of that mean, without automatic inference even when the remaining amounts allow it.

I enumerated 7³ = 343 triples of masks. For each sum the chosen numbers and multiply by six divided by the number chosen, then subtract the two scaled component means from the scaled total mean. Six clears all denominators. Divide back at the end. The smallest gap is −80, the largest +60, and 25 triples balance. The extremes respectively choose 100 against 90 + 90 and 120 against 30 + 30. A single author A on the first part, B and C on the second and B on the total gives 60 + 60 = 120. No common set was used.

For a second test let just one part of one author be one, setting all other parts to zero and deriving the totals. A rule valid on all six probes must use each author's total weight on both parts separately. Matching weights also suffice by expansion of the sum. Seven subset triples pass. The other 18 numerical agreements depend on the particular figures. The probes concern fixed weights and independently variable components. An aggregate fixed for every author can remove directions of perturbation.

## 3. Pairs in a selection

One field has three possible publishers, the other three possible formats. Each source in this control has one of each. Put one source at each of the nine intersections. For each nonempty subset of intersections, replace it by the Cartesian product of its two projections. Count new intersections.

| Extra sources | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Selections | 49 | 81 | 126 | 114 | 90 | 45 | 6 |

The enumeration uses all 511 nonempty subsets. The 49 exact cases are the seven nonempty publisher groups times seven nonempty format groups. Maximum expansion requires a full projection in each direction with just three entries. These are the six permutations. On a sparse catalogue an unintended pair can have no matching source until the catalogue grows. Multiple formats on one descriptor can collapse several pair matches to a single source. Neither fact changes the semantics of the pair predicate.

## 4. A portable change

Each of three named coordinates has one of three states, absent, present at zero or present at one. Use the same authorized scope throughout. A complete change list between two maps overwrites each changed coordinate with its final state, explicitly including removals. A receiver with a different starting map produces the intended values precisely when the starting maps agree off the changed subset.

| Changed positions k | Ordered pairs of origin and target | Starting maps yielding target out of 27 |
| ---: | ---: | ---: |
| 0 | 27 | 1 |
| 1 | 162 | 3 |
| 2 | 324 | 9 |
| 3 | 216 | 27 |

For each of 27 origins choose k positions and one of two different replacements at each. A receiver may start in any of three states on those k positions. I checked every one of 27³ triples by direct overwrite. The row products sum to 9,261 correct final maps. Even a correct final map need not demonstrate the specified predecessor.

In another enumeration use a chain of three maps and apply its two change lists to the first, in reverse order. A position fails precisely if both lists change it. With 27 local triples, three first values times two different second values times two different third values give 12 such failures per position. Thus 15³ = 3,375 of 19,683 chains still give the final map and 16,308 fail. Repeating a fixed overwrite is harmless to the final values in isolation. Replaying the first change after the second has the same conflict as reversing them. An absolute snapshot, a relative increment, a hidden coordinate or an independent side effect changes these arguments.

## 5. Preservation after losing one store

Assume three named required identities of a single edition. Each is readable with its assignment from a nonempty subset of three separate stores. One failure removes at most one store. All surviving copies can be joined in the first test. In the second the reader must obtain the whole edition from one survivor.

For every one of 7³ = 343 placements I removed each possible store in turn. Test for every identity having a surviving copy, then for a common survivor across identities. In 279 placements even the first guarantee fails. In 42 only the first holds. In 22 both hold. For a separate derivation, a row of the placement table needs at least two copies, hence 4³ = 64 placements pass the first test. For a fixed pair of complete stores the third can hold any of eight subsets. Across three pairs the case with all three complete is counted three times. This gives 24 − 2 = 22.

Two logical stores lost through one dependency invalidate the one-store premise. Three versions held on three stores can represent three different obligations. Recovering a byte sequence need not restore its names, associations, reader or authority. A historical copy receipt alone establishes none of these placement assumptions.
