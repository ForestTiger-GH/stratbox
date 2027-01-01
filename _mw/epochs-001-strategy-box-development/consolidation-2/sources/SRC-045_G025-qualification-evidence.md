# Which qualification records travel together?

Work 09 under DEC-264. Use sources/SRC-036 G025, verification/EVD-041 §4 and coverage through SRC-268. Keep the numbering, order and former publication of SRC-036 §1. Reconcile the remaining historical sources at b0abe1f0120018d6961f90be0305739a140d896b against the original docs directory at 563156da0f9a42b5f925eb2a5f38d3642fb757bc. No change in authority or intake edition. This lookup supplies Work 12 with the residual set and Work 10 with its boundary. It carries no judgment about a reported pass.

## 1. Find the existing assignment first

Use the coverage/SRC suffix on the left to locate each original G025 position on the right, or find the position on the right to recover its primary reading. Secondary references do not consume another position. Each block below is independent. A title search for qualification alone would lose the 0.30 entry guide and repeat the state report at 115.

| Coverage to position | Coverage to position | Coverage to position |
| --- | --- | --- |
| 168 → 1, 2, 16, 17, 193 | 209 → 210, 211, 212 | 246 → 254, 255 |
| 169 → 5, 23, 171, 196, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268 | 211 → 138, 179, 192 | 247 → 202, 243 |
| 171 → 184, 197, 233 | 214 → 234, 235, 246, 253, 256 | 248 → 122, 137, 139, 144, 165 |
| 173 → 11, 24, 173, 186, 187, 198, 199, 201 | 216 → 132, 133, 134, 135, 177, 190, 226 | 251 → 124, 125, 128, 161, 162, 164 |
| 175 → 10, 14, 19, 115, 126, 143, 160, 163 | 219 → 180, 214 | 252 → 25, 27, 34, 136 |
| 177 → 20, 183, 195, 240, 241, 242 | 221 → 213 | 253 → 26, 31, 32, 36, 37 |
| 178 → 119 | 222 → 181, 218 | 254 → 29, 30, 33, 123 |
| 180 → 131, 224, 232 | 225 → 215, 216, 217 | 255 → 129, 130 |
| 184 → 221, 249 | 227 → 225, 227, 229 | 256 → 140, 141 |
| 187 → 219, 220, 222 | 229 → 28 | 257 → 152, 153, 154 |
| 190 → 149, 156, 158, 182, 194, 231 | 231 → 238, 239 | 258 → 145, 150, 151 |
| 192 → 35, 157, 228, 230 | 232 → 257, 258 | 260 → 18, 118, 127, 147, 168, 169, 170, 172, 174 |
| 196 → 155, 159, 200 | 234 → 203, 204 | 261 → 21, 121 |
| 199 → 117, 120, 166 | 235 → 248, 250, 251 | 262 → 22, 142 |
| 200 → 207, 223 | 236 → 247, 252 | 264 → 3, 4, 6, 7, 8, 9, 12, 13, 15 |
| 202 → 244, 245 | 240 → 205, 206 | 265 → 175, 176, 178, 185, 188, 189, 191 |
| 204 → 146 | 241 → 208, 209 | 266 → 167 |
| 206 → 148 | 245 → 236, 237 |  |

These 53 assignments cover 190 distinct Markdown files in 1,922 ranges, 3,225,923 bytes and 30,000 lines. The complement among the 197 texts is 38,39,41,56,58,114,116 with 150,346 bytes and 2,176 lines. Add the entire non-Markdown population of 71 in SRC-036 §2. Read the resulting 78 files by the following owner groups.

| Question for the next reading | Positions and role | Bytes |
| --- | --- | ---: |
| 0.27 to 0.28. What changed in the population tested? | 38 prior claim, 39 comparison, 40 evidence, 41 claim | 336,754 |
| 0.29. Which report covers each comparison and gate? | 42–46 measured and derived rows, 47–50 inventories and plans, 51 publication, 52–54 tests, 55 release, 56 claim, 57 trace | 3,246,361 |
| 0.30. What was replaced, retained or omitted? | 58 guide, 59–67 bases, contracts, cutover, documentation, environment and suite, 68–82 inventories, limits, map failures and migration, 83–98 commits and performance, 99–102 plans and publication, 103–105 tests and release, 106–108 allocation, 109–113 reviewed changes, limits, installation and trace, 114 claim | 8,888,971 |
| 0.34. What earlier evidence can still be attributed? | 116 claim. Cross-read 115 only via coverage/SRC-175 | 13,386 |

## 2. Recover the exact representation

Append each path to current-how/ under docs_old/2.0 at the bound cut, or under docs at the earlier cut. The integer is the position in the **whole** tree. A number in the last column binds the expanded JSON byte count. Match the compressed file to full_evidence in the next position in the same directory. Check both lengths and both SHA-256 values there. All seven pairs match after decoding. Total expanded bytes 117,215,631. Neither an equal basename across directories at 49 and 100 nor an equal byte count at 54 and 103 establishes identity.

| Position | Path below current-how | Git blob | Stored bytes | Expanded |
| ---: | --- | --- | ---: | ---: |
| 38 | core-0-27-qualification.md | 446a1c0aeeb23e10b7d2f1cd852077dad276b500 | 17801 |  |
| 39 | core-0-28-action-comparison.md | 0e66afb04b46e078fb419e1e3cdd32aa69e01c62 | 20579 |  |
| 40 | core-0-28-evidence.json | 382c643e9546a248151770d74bc62b16dd89a3ba | 276466 |  |
| 41 | core-0-28-qualification.md | 29665a1e8b72862224c856e04f269550bb15081e | 21908 |  |
| 42 | core-0-29-evidence/benchmark-closure-baseline.json | 660eb02704411889dc21c660a80e9ca49f41bf45 | 23364 |  |
| 43 | core-0-29-evidence/benchmark-closure-current.json | 8a78deb25aa19c31ed92634fbd3c5864d976c59d | 24447 |  |
| 44 | core-0-29-evidence/benchmark-comparison.json | f309c88b59d9a91a49add5bc812354e8adfe3b5a | 11966 |  |
| 45 | core-0-29-evidence/benchmark-fundamental-baseline.json | a6f1a094091dd4cbd5f573680f213ffdf43df89d | 8542 |  |
| 46 | core-0-29-evidence/benchmark-fundamental-current.json | 3172fa090b2a8a8f36c6b4bf9d20ab3d795c28bf | 8560 |  |
| 47 | core-0-29-evidence/inventory.full.json.gz | 0a22cf035779ebdedce33e5a54a3e726c0564936 | 1296184 | 23989722 |
| 48 | core-0-29-evidence/inventory.json | b29e64d9a16d084a4b906edea86022e7ac7e1e1d | 229639 |  |
| 49 | core-0-29-evidence/prepared-plans.full.json.gz | 163fb5039ad9511a1316dbe166cfd044106dc8dc | 479600 | 12915793 |
| 50 | core-0-29-evidence/prepared-plans.json | a83baaa528bf2f0890b8c98bbbeed0fd8b17ae63 | 604903 |  |
| 51 | core-0-29-evidence/publication.json | 6158a71a382cee34d29885ab49a3cc4aae2fec30 | 2014 |  |
| 52 | core-0-29-evidence/pytest-summary.json | 4cfe6b281a6aae16b0b015e5235a6b4705d598a6 | 5060 |  |
| 53 | core-0-29-evidence/pytest.log | 4c77e0485fca140a25a5007801eb1fe9b4f22eae | 5610 |  |
| 54 | core-0-29-evidence/pytest.xml | 8cb222cd4df81caa2a42677f05319fbf49899319 | 386702 |  |
| 55 | core-0-29-evidence/release.json | f77a88875d4a462d9121b23406a1f21ec62be5f6 | 12818 |  |
| 56 | core-0-29-qualification.md | b697b2d0bd02de96d4395a1c88b12578224799fe | 28079 |  |
| 57 | core-0-29-traceability.json | 3b766fdfe1328622a28c737c0d2beea64014fcdc | 118873 |  |
| 58 | core-0-30-evidence/README.md | 171b7bf8fb1f349ca9bde60965ab166f9e298c7c | 9375 |  |
| 59 | core-0-30-evidence/baseline.json | fef373d49fff329d3c667f460d36069a811feab1 | 3009 |  |
| 60 | core-0-30-evidence/benchmark-row-replacement.json | f365cef544974e7d67e1f193ad8586949333c6e7 | 6832 |  |
| 61 | core-0-30-evidence/capture-basis.json | a5a9dd939ac41e2117137929db6582c1bebb3f5e | 6165 |  |
| 62 | core-0-30-evidence/contracts.full.json.gz | 3a7f499a38089b9fcd2cf890f869eca179b71376 | 31427 | 526333 |
| 63 | core-0-30-evidence/contracts.json | 59306f0135ee16199bf830a49ed014bee92968f0 | 2633 |  |
| 64 | core-0-30-evidence/cutover.json | 9843a9ee585b3d419bc9048e323e2cbba95bed67 | 2115 |  |
| 65 | core-0-30-evidence/documentation.json | 47b95656d1d92ce726ce4015de7ba82625a43a28 | 80386 |  |
| 66 | core-0-30-evidence/environment.json | 34eb5bab3f4baf3d4c4b2c09de9b00bbe74c5c71 | 973 |  |
| 67 | core-0-30-evidence/full-suite.json | e02ad86ce17a0c0318c9c8ad33a3974d952be826 | 3315 |  |
| 68 | core-0-30-evidence/inventory-baseline.full.json.gz | c6419463bbbddeda27eb756c66635b0d86ed7389 | 1561957 | 28577616 |
| 69 | core-0-30-evidence/inventory-baseline.json | 85b2b0d48f53e3909a39b6bc7f375bec770881f6 | 131209 |  |
| 70 | core-0-30-evidence/inventory-current.full.json.gz | 1f29466b5ca6a4b03bd163bcddba40f01103420e | 1595735 | 29117331 |
| 71 | core-0-30-evidence/inventory-current.json | 2fc49f9aec72b1cc7197f80c95eb072147b6099e | 3902 |  |
| 72 | core-0-30-evidence/limits-baseline.json | afd0208736bcd658aa7ca5b965fb779d3efd0578 | 7154 |  |
| 73 | core-0-30-evidence/limits-current.json | eef549afd81d1de0eb1dc35ccc447556f4515ba9 | 7151 |  |
| 74 | core-0-30-evidence/map10000-admission-budget.json | 716d55ff840c3e829c4f5bd97f410f64b84e93cb | 3578 |  |
| 75 | core-0-30-evidence/map10000-byte-limit.json | b2032fbfd984bd240ad247bdebf02319a92e5ee6 | 2229 |  |
| 76 | core-0-30-evidence/map10000-envelope-review.json | d7d1a0b69e1e02bd06fc196b46e579befed78fbb | 8994 |  |
| 77 | core-0-30-evidence/map10000-failure-capture.json | 4eb5d3cd344f670af371ccf74bca6a3114929042 | 5221 |  |
| 78 | core-0-30-evidence/map10000-journal-budget.json | 1119739892c1a8adfa6ef874210103e19988c573 | 1987 |  |
| 79 | core-0-30-evidence/map10000-node-limit.json | b50095bcadc6896f297f2252f9719e29e4313adf | 2421 |  |
| 80 | core-0-30-evidence/map10000-record-limit.json | ab998cd4afd87940672d067e523dbb465684eaa9 | 2185 |  |
| 81 | core-0-30-evidence/migration.full.json.gz | c946ddcb7ef177238517af79c20306379b71b02b | 272834 | 2956764 |
| 82 | core-0-30-evidence/migration.json | 5c4a3d3d19e8752e9ec05a048dd5b4fd6cee43ed | 2819 |  |
| 83 | core-0-30-evidence/original-commit-records.json | 283e9d5f6f761ecf94f6f1d8a77535286aed623d | 5395 |  |
| 84 | core-0-30-evidence/performance-acquisition-baseline.json | 54ca41d96144ae8a31ba26f9393410139630e0c3 | 5000 |  |
| 85 | core-0-30-evidence/performance-acquisition-current.json | 99f766831aef97f51ce79ce3c864622b882dda42 | 4996 |  |
| 86 | core-0-30-evidence/performance-baseline.json | 3ddb286f0ac8d320008d3c21b5b0a4aadd1884f1 | 21055 |  |
| 87 | core-0-30-evidence/performance-comparison.json | 6f2ab9c516410a3ce42aaf01ab7e57b2c5329638 | 182010 |  |
| 88 | core-0-30-evidence/performance-contracts-baseline.json | 5eab9e1c099ee4dc419124be7cfbf0b6adcce28c | 24981 |  |
| 89 | core-0-30-evidence/performance-contracts-current.json | 066dfe86c63e752dac74d22393613e5366bf1f2d | 24998 |  |
| 90 | core-0-30-evidence/performance-formats-baseline.json | b8a05835e498e3775f1748d32b7b77fc83ad12c8 | 7609 |  |
| 91 | core-0-30-evidence/performance-formats-current.json | a9950ae73d9763f780ccd976a7af3604209e4657 | 7606 |  |
| 92 | core-0-30-evidence/performance-map10000-baseline.json | 9169bab9e34f584900b3dcc0a1768f883412ce00 | 5507 |  |
| 93 | core-0-30-evidence/performance-map10000-current.json | 3d40437a40de60d179110d3c92e7335f12caf7ae | 5501 |  |
| 94 | core-0-30-evidence/performance-review.json | 48cb47d47cb8b055a4a7af7757b7131bff60adb6 | 13231 |  |
| 95 | core-0-30-evidence/performance-runtime-baseline-original.json | 8dac3ccd0c24a5ce3160c351462a06b37b909ab8 | 27951 |  |
| 96 | core-0-30-evidence/performance-runtime-baseline.json | 8f224fcb6be91ff68122b85fc7f6a22f8e18d958 | 28791 |  |
| 97 | core-0-30-evidence/performance-runtime-current-original.json | 62c1ba6d3f9a405b9ccf4fbf10555daa5bac9201 | 26856 |  |
| 98 | core-0-30-evidence/performance-runtime-current.json | 1fe6caaef4bce47dd9db97dae40c1d100254b238 | 28777 |  |
| 99 | core-0-30-evidence/plan-metadata-review.json | dbe3806578189e894e62a74f55994dc33de01499 | 1181617 |  |
| 100 | core-0-30-evidence/prepared-plans.full.json.gz | eb1de4ea0984a8f140ca62aa2d3cb0ff4fea5409 | 820411 | 19132072 |
| 101 | core-0-30-evidence/prepared-plans.json | 40157d69b2cb50b326ba87742c0e22e81768f7ac | 838965 |  |
| 102 | core-0-30-evidence/publication-basis.json | 9803c9bf52566062cd647c9a4cd2d472b500fdee | 9753 |  |
| 103 | core-0-30-evidence/pytest-baseline.xml | cc9940b11e51a524bae5db87ee5ce6bb1e41c650 | 386702 |  |
| 104 | core-0-30-evidence/pytest-current.xml | 1b443b11b033524fcc2be12394cc9cb78ec22e7a | 423080 |  |
| 105 | core-0-30-evidence/release.json | 27c9751805accc8ee0fa1081f88259dbb506a3f4 | 12635 |  |
| 106 | core-0-30-evidence/retained-allocation-baseline.json | 35c7ce1879a1cce457c86caeba355cf74b992477 | 3897 |  |
| 107 | core-0-30-evidence/retained-allocation-current.json | 61d4460f966c8b2d316ba7193c713f83b518fa7f | 3898 |  |
| 108 | core-0-30-evidence/retained-allocation-probe.py | 7be3432f3dfe84f2bebb9646e111065364814706 | 4065 |  |
| 109 | core-0-30-evidence/reviewed-migrations.json | d864d5dcc5f90574f762719b181a267377c9feb8 | 81025 |  |
| 110 | core-0-30-evidence/reviewed-state-migrations.json | 21cd659093d4c6dacf34f5e0873a7a893d5feac6 | 15420 |  |
| 111 | core-0-30-evidence/scope-limits.json | 9d226ef5527819b2d52c02810671413a38f67dd1 | 4614 |  |
| 112 | core-0-30-evidence/sdist-installation.json | 296b0d840bde0153154c811a0cb03be1cc3a8d69 | 12799 |  |
| 113 | core-0-30-evidence/traceability.json | 08f1c3991ccea0fc210cd44561679b0831aa5651 | 875002 |  |
| 114 | core-0-30-qualification.md | fa254d48b904438c801d7ac59b2c59e2b9c6fbf4 | 39218 |  |
| 116 | core-0-34-qualification.md | 8b35101cf0945dab95b0ff0f6dcf30605db4fc9e | 13386 |  |

## 3. Check and return

All 78 path, blob and body comparisons with the original match, including the seven previously retrieved texts. Compare decoded bytes for binary carriers. All 59 plain JSON records and seven expanded records parse. The 78 positions add 12,485,472 bytes. The two sides together reproduce 268 distinct positions, paths and blobs and 15,711,395 bytes. For each of 268 joined records substitute the next record's blob cyclically with its position and path held fixed. All substitutions fail the join. Keep each full and reduced pair, test log and summary, failed and replacement capture addressable. Establish trial independence separately.

The source return for this set is closed only for membership and navigation. Use §1 in both directions. Reopen on a missing position, changed edition, broken decoder or contested lineage. Take additions separately under BASELINE. Retain the versions of G009–010 and G019–021 separately even if tests or titles recur. No execution, current product qualification, coverage verdict or permission to write a design follows.
