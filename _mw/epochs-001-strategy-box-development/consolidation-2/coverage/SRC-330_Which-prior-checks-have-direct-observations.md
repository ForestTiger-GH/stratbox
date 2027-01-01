# Which prior checks have direct observations?

Work 09,05 and bounded 06, DEC-382 at 38254949e665119b5054d54e8de4a35ff8fd7e6c. G019 at sources/SRC-046, unchanged at 9340d34e. Bind the execution and evidence relations behind the third qualification. This is a reconstruction from saved objects. No repeat of any test or release decision.

## 1. Recover both stored and original objects

G019 1.1–32, 578.60–99,444–469, 582.478–485, 593 evidence and reviewed_evidence_roles, 577 captured_evidence, 588 steps. Read the stored bytes for every reference. All paths, stored lengths and hashes agree. The original length and hash must be checked at the correct layer. When a file was already compressed at capture, the original object is itself compressed.

| Relation | References | Distinct paths | Unwrapped plain inputs | Captured with compression | Already compressed originals |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main evidence | 551 | 551 | 312 | 225 | 14 |
| Decision | 85 | 85 | 65 | 13 | 7 |
| Steps | 517 | 61 | 360 | 117 | 40 |
| Reviewed roles | 66 | 61 | 53 | 9 | 4 |

The last three columns count occurrences. The 551 entries represent 368 distinct stored objects. G019 7–575 contains another eighteen paths. Positions 410,411,419,461,462 duplicate 161,162,165,168,170 respectively. 568–571 and 572–575 duplicate 400,401,403,404 and 405,406,408,409 as well as later copies. Only five remaining objects are distinct from the main set. Preserve 460 as a separate formatting observation with exit 2, 543 and 557 as attempts stopped before launch, 496 as 141 passes and one failure on shared reuse and 495 as 168 passes. All 142 earlier IDs recur in 495 with 26 additions. Neither an unstarted attempt nor the earlier failure can be erased by that overlap. Preserve the separate attribution in SRC-276.

## 2. Compare the exact observations

G019 362 inputs, counts, checks and baseline_test_dispositions against 474, 591–593, 4 and 584.69–84. All nine input identities are present as originals at 500,474,472,328,327,170 or 462,4,591,558 in input order. Recover case IDs from XML using the module, class and parameterized name. All 2,850 are distinct, with 2,843 successes and seven skips. Expand every original function selector by equality or a following parameter bracket and require exact instance membership in both directions. Compare every selected outcome.

| Relation | Rows | Instance memberships | Distinct cases | Mismatched sets or outcomes |
| --- | ---: | ---: | ---: | ---: |
| Checks | 78 | 469 | 427 | 0 |
| Earlier function dispositions | 1,561 | 2,527 | 2,518 | 0 |

There are 250 common cases and 2,695 in the union. Another 155 executed IDs lie outside these two mappings. The first mapping selects only passed cases. The second includes all seven skips on six function dispositions. Keep the 1,555 fully passed dispositions separate. G019 592 retains the executed dispositions. The checks of 577 agree with 593, including counts from 362 and expected functions. Collection comes from the earlier freeze while final execution belongs to the later one. G019 558 lists 1,357 entries and one changed test file. Its four production groups have equal reported before and after identities. The change waits for actual ownership by two preparations before releasing the caller. Thread entry alone could not show that both had pinned the value. Restrict reuse of observations to the reviewed scope of 558 and 577. Preserve the eight findings with their recorded resolutions in 577.

## 3. Follow the stage in both directions

G019 582.125–203,506–538 constructs a preliminary index by declared stages. The finalizer 578.318–356 instead takes the union of checks on the reviewed steps in 589. Match all 67 step IDs, their tests and required roles against 588 and the nested steps of 593. The steps in 588 and 593 agree exactly. Every final stage list equals that union. All 132 check-to-invariant links invert exactly across 25 invariants. Neither property implies equality of the two stage relations.

| E stage | Declared by checks | Required through steps | Shared pairs |
| --- | ---: | ---: | ---: |
| 00 | 0 | 22 | 0 |
| 01 | 9 | 23 | 7 |
| 02 | 21 | 27 | 15 |
| 03 | 18 | 26 | 16 |
| 04 | 18 | 22 | 17 |
| 05 | 9 | 16 | 8 |
| 06 | 27 | 24 | 23 |
| 07 | 15 | 15 | 13 |
| 08 | 7 | 17 | 7 |

Of 124 declared and 192 required pairs, 106 agree. E07 is an equal-count substitution. Q11 belongs to E01 and E07 in 4 and 593 but occurs in no final stage list. It is the only such check. Its three passed executions in 362 address arrays, numeric encodings and scientific scalar distinctions. It also belongs to I25 and P-G10. Losing the stage path would hide those routes. The check is not missing from the full decision. See SYN-316. This accounts for these joins and exceptions only. Keep the content of other evidence roles for their respective consumers.
