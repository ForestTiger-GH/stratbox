# Can every selector match when most cases are absent?

Work 05 and bounded 06 under DEC-381 at 4fe03730. Use G028 45 and G040 45 at SRC-328. Compare the archived evidence in G025 57 and 113 at SRC-270–271, SYN-248–249. Reconstruct the join from stored rows. The sensitivity checks remove observations from an independent in-memory set only. No test run or change to any source.

## 1. What exactly disappeared?

45.16–77,156–184. The 28 new rows have 52 assignments to required tools and the fourteen route rows have four. The ordered IDs and gate lists agree with 113. For the 49 earlier criteria 45.171–173 copies the identifier, criterion and test selectors and constructs an empty required list. All 49 ordered selector lists match. This locates the mechanism behind SYN-249 §4. The lost relation has twenty edges on thirteen rows.

| Earlier gate in 57 | Required rows |
| --- | --- |
| Inventory | T01, T02, T07, T21, RT01, RT15, RT25 |
| Release | T02, T21, T22, RT15, RT25 |
| Plan comparison | T13, RT22 |
| Fundamental and closure benchmarks, each | T24, RT20 |
| Full suite | RT23, RT25 |

The retained rows cannot fail from a missing tool assignment as constructed. Withhold the later performance report alone and five new requirements and one route lose their required report. Neither earlier timing row inherits that requirement through the retained selector. Keep the older evidence on its own cut. This proves loss of a relation in the check, not loss of the underlying historical measurements.

## 2. Reconstruct case membership

45.80–107,138–155. Derive a case ID from module, any Test class portion and test name. Duplicate IDs or an empty execution report are refused. Match a directory by prefix, a file at its case delimiter and an individual name exactly or with its parameter suffix. Require each selector to find something. Include matching rows at most once per requirement. A selected failure, error or unapproved skip blocks success. Failed gates take precedence over absent tests or missing gates. G040 45.5–45 separates a similarly named case, parameter variant, missing gate, skip, failed case and runtime inventory failure.

From the union of the 1,697 selected IDs in SYN-249 §4, reproduce all 91 sets exactly. There are 457 selector occurrences and 297 distinct selectors, comprising nine directory, 94 file and 194 individual selectors. The resulting 295 distinct nonempty case sets have no crossing pair. For every pair they are disjoint or one contains the other. The 265 inclusion-minimal sets are therefore disjoint. They have 144 singleton sets and 121 larger ones. One contains 105 parameter cases.

## 3. Challenge the inference

One witness is necessary for each of the 265 disjoint sets. Choose the lexically first ID in each. Every other set contains at least one such set, so 265 are sufficient for the presence comparisons. Rejoining that selection gives 546 row memberships. The selected populations for new, retained and route families have respectively 146,194 and 45 distinct IDs with overlap. Removing a single case independently can change the presence of a selector for only the 144 singleton witnesses. Any one of the other 1,553 can be absent while every selector still matches.

This construction deliberately holds other evidence apart. It would change the actual case totals, membership, report identity and possibly other qualification evidence. It does not describe the archived run or a valid replacement for it. It disproves completeness from matching selectors alone. The result requires the actual set relations. For crossing sets such as {a,b} and {b,c}, two minimal sets can both be met by b.

45.109–135 has separate predicates for architecture, inventory, plans, release, migration, contracts, cutover, limits and performance. A check count of at least fifteen with selected fields in a cutover is insufficient to identify the comparison in SRC-324. Other named reports can rely on a status and evidence field. The global verdict in 45.176–184 depends on the assigned rows. A failed case entirely outside all selectors cannot change their selected outcomes. An independent full-suite obligation must still be checked. Return these distinctions to SYN-315.
