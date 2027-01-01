# Which read labels have evidence outside a unit ledger?

Work 12 on U, V, B and O under DEC-300. Compare G009 31.1–37,59.1–29,71.1–54 with 159, the 156 ledgers and the historical editions named here. Use the fixed ordinal rules of sources/SRC-046 and coverage/SRC-278–280. Each number without a G009 prefix in the lists of source keys means the position in 159. This is a comparison of the earlier evidence assignments. It does not award semantic coverage.

## 1. Recover changes before comparing totals

At 37de5750 take the path of 159 and walk every retained revision changing that path in chronological ancestry order. Compare rows by exact key and each field by name. There are 70 snapshots, sixteen with 553 entries and 54 with 566. Apart from the append in SRC-278 the only differences in existing rows are 177 read_state changes. There are no changes in material_unit_state and no releases from pending_destination. For auxiliary and authority roles keep the evidence distinctions of 59.7–23 and 71.18–48. A working configuration and an exercised product require distinct evidence.

- At a23caa3b4 there are 541 not_full_read, nine governing_read and three targeted_read_not_extracted. The last three are keys 47,48,55. At 786c1594a the longer roster has 19 full, nine governing, three targeted and 535 other. At 82f5a37e4 the added orientation 566 enters governance. All 176 promotions to full are retained. The final totals 176,10,380 are historical flags.
- G009 31.11–21 correctly distinguishes the four Git origins and 566 identities. Use the separate physical comparison in SRC-280. The 76 in 31.27 agrees with the count at a42b76355 but its composition does not. That edition has 53 substantive originals, orientations 12 and 17, and 21 code or test entries. The proposed 54,1,21 has the same sum and the wrong population. At 21b1ffcd6 the sole addition to full is orientation 45. Both the parent of c2a438d1f and that publication of 31 already have 77. The 77,10,479 in 71.14–39 are consistent with f8f2d9225.
- At 5a9257e71 the residual 402 in 59.25 agrees with 154 full and ten governing. Its 510 excludes the 53 and three orientations. The 513 in the broader role reading of SRC-279 excludes the 53 only. The governance entry 566 remains inside 510. At the final cut all 566 material dispositions remain unaccounted. Neither the published identity total nor the role plan authenticates other material, proves a live result or supersedes the earlier limits on independent assurance or use of restricted content.

## 2. Compare a read with the change made at that time

The 103 keys represented by ledger rows all occur among the 176. For each of the 73 remaining full flags take the change first promoting that key. The following categories are disjoint, in the priority printed. Include all co-changes, then look only at added lines outside 159, excluding diff headers. Search for a full key, recorded blob or exact path as in SRC-280 §3.

| Change alongside 159 | Keys | Cuts |
| --- | ---: | --- |
| A coverage note, with other evidence | 14 | 850e9ef63,2d225f9f1,0040b5676,501f07f6a,55d69ffb4,2cca4bb2d,144f7bde1 |
| A published document without a coverage note | 24 | 1f9e026ba,5792fec42,3e17379f2 |
| Only G009 8 in addition | 4 | c0bff60ad |
| Only the roster | 31 | 21b1ffcd6,5f4d5f86e,e3f0b9f94,209081fa6,ca5dfc779,1e83f84a9 |

Only 37 of the 73 have such a literal lead in the accompanying additions. All fourteen first-row keys are platform contracts. The 24 are 23 Windows implementation entries and the manifest. The four are 201,214,272,308. The 31 are 45,103,106,110,129,131–133,150,151,156,274,276–279,290,331,338,371,372,374–376,395,396,417,418,466,469,522. A roster-only commit can be followed by a substantive comparison in another commit. It also permits no inference of completed judgment from the promotion alone.

## 3. Recover additional leads without reclassifying the evidence

At SRC-046 use G009 9–121 as one body set and 8 separately. Use the 115 published Markdown paths under docs at dc0c33c3 as the third set. Within each set give a full key priority over an exact blob and that over a literal source path. Count once per key and body set.

| Search population | Full key | Blob | Path | Distinct of 73 |
| --- | ---: | ---: | ---: | ---: |
| 113 coverage notes | 11 | 3 | 16 | 30 |
| Historical publication | 11 | 27 | 29 | 67 |
| Checkpoint at the retained cut | 10 | 0 | 1 | 11 |

The union is 70. Compare the three misses by earlier identity and actual contents. G009 121.10 gives 544 and 547 by abbreviated key and basename under the four contracts in 8.461. At 1f9e026ba, 8.3 uses the same abbreviation pattern for 363 within an eight-key group. The line leaves that checkpoint at b62ebab78. A search of the last checkpoint cannot recover every earlier lead.

All 73 now have a route for review. A common substring can yield a false association and a shortened reference can escape a mechanical search. Apply the same caution to the other 390 keys with no ledger row under SRC-280. Use SYN-272 for the direct challenge of the three missed sources. The other coverage notes, actual historical uses of the linked material and assessment of the earlier checkers remain separate work.
