# Which runs have an attributable result?

Work 12, O and B under DEC-289. Use the fixed paths and ordinals of sources/SRC-046. Select every zero-length log, including resumed attempts. In reverse enumerate individual sample JSON in sample directories with fixture, role and index, plus the separately named mapping refusal. Parse aggregate samples separately. A value in a matrix, another directory or a later source edition requires its own join. Keep successes as reported observations. Actual settings, error outcomes and the narrower decisions in SYN-262 control use.

## 1. Complete allocation

Intervals select empty logs only. Near counts the literal sibling obtained by changing the last extension. Measured and warm count successes after attribution. Missing means that no result of that particular attempt is established. The refusal has a result and is excluded from all three latter counts.

| Group and positions | Empty | Near | Measured | Warm | Missing | Direct witnesses |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| G020 24–28 | 3 | 3 | 3 | 0 | 0 | 23–30 short baseline |
| 32–164 | 67 | 67 | 56 | 11 | 0 | 31–166 full baseline |
| 216 | 1 | 0 | 0 | 0 | 1 | 174 mapping attempt |
| 228–274 | 26 | 22 | 18 | 4 | 4 | 174,226–276 frontier |
| 330–367 | 20 | 19 | 15 | 4 | 1 | 280,328–369 allocation |
| 440–491 | 27 | 26 | 21 | 5 | 1 | 385,438–493 source assets |
| 717 | 1 | 1 | 0 | 0 | 0 | 715–718 mapping refusal |
| 759–881 | 64 | 60 | 50 | 10 | 4 | 742–745,758–882 retained |
| 884–955 | 37 | 35 | 30 | 6 | 1 | 725–726,883–958 resumed pair |
| 963–1033 | 36 | 36 | 30 | 6 | 0 | 962–1035 later pair |
| 1037–1049 | 7 | 7 | 6 | 1 | 0 | 1036–1052 remaining |
| G021 8–42 | 18 | 18 | 15 | 3 | 0 | 7–44 baseline |
| 132–166 | 18 | 18 | 15 | 3 | 0 | 131–168 target |

Reverse checks use directory, fixture name, variant, role and index. In the G020 reports 30,166,957,1035,1051 and G021 reports 44,168 there are respectively 3,67,36,36,7,18,18 one-to-one members. All shared fields match the individual JSON values. The added fields are raw_path and, only in 957 and 1051, raw_sha256. Check those 43 hashes independently against the raw bytes. Among individual samples in this selection only G020 940 has no ordinary same-stem log. Exclude other forms of evidence from the denominator, including separate workload samples with other schemas. Their substantive allocation stays in SYN-261.

## 2. Interruption and replacement

At G020 174 and 385 the full sets of 101 and 111 referenced paths and raw SHA-256 values match, including 27 blank logs apiece. The first interruption followed a replay problem on a fresh acquisition of previously seen bytes. The second followed grant and source-change basis failures. Completed samples retain their versions. There is no separate outcome for 216,269–270,273–274 or 489. See 276.43–48 and 493.49–53 for started work. At 280 the retained run was interrupted before a change in diagnostic reference allocation. Position 369.37–39 ends with the start of the first measured single-source case, 365. The warm-up completed separately. Positions 275,368,492,882,1050 each still say running. Even 1050 has a separate completed report. A controller marker cannot decide an individual result.

Positions 866–869 concern three measurements and one warm-up at 100,000 observations. The same names recur in 1036–1049. Compare 744,742 and 1051. The 60 completed digests in 742 resolve only within 758–880. The seven later results come from another executable tree. Preserve those four interrupted attempts separately.

At 958.69 the controller starts the fourth baseline measurement with fifty sources. Use 725.reason, preexisting_sample_sha256 and resumed_samples, 726.1–5 and 1098.26–65. The 34 existing hashes match. The first attempt at 938 had no result. Attribute 937 to 939 and 940 to 941. Changing extensions alone would assign one result to a lost attempt and miss the fifth measurement. The 36-member result is recovered across an interruption. Contiguous measurement conditions remain unproved.

## 3. Test identity independently of file names

Compare git_revision, implementation_identity and executable_tree_sha256 on individual reports to build_identity, executable_tree_sha256 and source_commit in the corresponding freezes. Positions 226,328 and 438 match the build and executable tree of respectively 22,19 and 24 completed samples. Two further reports 487 and 490 use the same f988476b revision label as the other 24 but different builds with executable prefixes 48b6dad1 and c242f199. Exclude a uniform 26-sample comparison. The d3a93f1b label spans baseline 0.31.0 and an allocation candidate 0.32.0 with different executables. Preserve the differences.

Use 747 for the 60 prior results, 746 for 716, the first pair's 18 targets and the seven later results. The 18 targets in 1035 match 749 and 750 on executable and build while recording revision 16807b83 against source_commit b1c0488c. Track those fields separately. The G021 baseline and target observations carry 4bdc94e5 and b5e30a54 respectively. No transfer across revision labels follows from the joins.

## 4. Check the disputed limit

At G020 549 and 715 both native_report digests resolve to 716. Their assessment_script_sha256 values resolve respectively to 550 and 1096. Both source and build identities agree with 746. Direct recovery of revision 880873cd0da1b7d8f0c6161dc035432a84e36f2d failed in repository lookup and Git fetch. Instead enumerate path history reachable from the SRC-046 cut. Retain only blobs whose bytes reproduce the corresponding files entry in 746. Under src/stratbox/core/execution/ the following suffice to distinguish the counters.

| Path | Git object | Evidence |
| --- | --- | --- |
| contracts.py | 2f9976da89ea5931eb402cc094276de448fb68f2 | 26 default 10,000 plan nodes |
| admission/owner.py | 0a87aa3f854cd33de6a0bdd35f3c589b63a6fb2b | 28–29 cumulative node refusal |
| admission/plans.py | 662d746ef1e16a5864701896df7fdc6c71822454 | 25–62 identity deduplication, one million objects, separate nodes |
| coordinator/engine.py | 85202476fc2d008c4d07db3fc579dd0f1ad9a242 | 272,279,297 supplies node and byte limits |
| graph/engine.py | 58cffe60ef55d239afa1711775b0b92a829791ff | 205–207 supplies remaining nodes and bytes |

This establishes relevant historical source fragments. It does not reconstruct the full installation or prove which frame issued the error. Use 716.configuration, scientific_input, error, worker, journal_records, journal_checkpoint, source_applied_through and both storage snapshots for the reported observation. Reopen for additional native records, contradictory identities, a new assembly, new test scope or a changed source. Retain broader build, timing and release decisions for their own comparison.
