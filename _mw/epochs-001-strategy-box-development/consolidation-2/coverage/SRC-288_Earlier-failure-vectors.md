# Which of the earlier failure questions were actually linked?

Work 12 on U, B, H, E and V under DEC-311 at 1d5f1452. Use sources/SRC-046 for G009 at 37de5750 and its item 159 for subject numbers. Take the four source tables themselves, the complete records in the four ledgers below, their contemporaneous documents, the common edition at de6f26a12 and the comparison at dc0c33c34. Compare G025 by the same document suffix. Read notes 23,57,61,76,104, historical checks 195,212,213,217,221 and the relevant portions of 197. All were read as text. No historical checker or proposed exercise was run.

## 1. Recover four populations

| Source rows | Physical lines / fields on LF split | First cut and note | G009 ledger | Design rows by G025 number | Other owner |
| --- | --- | --- | --- | --- | --- |
| 558.1002–1031 | 1,205 / 1,206 | f2eab662b, 76 | 357.1–30 | 201.17–46, SEC | 254 |
| 559.1008–1017,1023–1037 | 1,165 / 1,166 | 2880543d6, 57 | 336.1–25 | 193.15–39, MAC | 218 |
| 561.1070–1097 | 1,263 / 1,264 | 97ed67627, 61 | 342.1–28 | 198.15–42, OBS | 238 |
| 562.567–584 | 683 / 684 | eced61587, 104 | 365.1–18 | 194.69–76,78–85,111–112, PR | 232 |

For each row compare the commit and blob with 159, the literal case identity at the stated line, the two owners, the published line and its meaning. The MAC sequence skips five source lines. For OBS use the ordinal of the original O item. Ledger 342 lacks a publication_test_id field. Do not select only keys containing that field. In the retained four ledgers the 101 entries have 101 distinct published questions by family and number, each with one exact destination row. All have open independent review, unaccounted source status and unexecuted proposals. The extra LF field is empty. This accounts for both reported lengths within 61.

A collision survives individual checks. At f2eab662b the check in 217.18 expects 1,206 physical lines. At df26fc906 the count becomes 1,205. At both cuts the first twenty identifiers of 357 collide with the twenty of 331. For example, 331.1 addresses a proportional authority model at 558.165. The other item with the same key concerns two people using one name at 558.1002. At 6d5ba46bd all thirty unit identifiers in 357 switch from the SEC form to the T05 form, the only changed field across the thirty records. The corresponding check in 217.24 changes too. There are now zero such collisions. The number of distinct unit identifiers in the then present ledgers rises from 5,760 to 5,780. This change adds no questions.

For the other three ledgers the bodies at their introduction match the retained ones. Read the assertions separately. In 212.14–28 the source position, ordinal, label and target row constrain the association. In 213.15–28 the generated ordinal and destination occurrence do so. In 217.17–32 the case field itself is compared. In 221.15–26 the target identifier is taken from each item. Substituting another existing PR row can pass this last membership test even if the answer changes. The additional check of two labels in the other document cannot correct that substitution.

## 2. Compare the meanings as well as the keys

For the first 83 remove the inserted expected-outcome marker and compare letters, digits and underscore in order ignoring case and punctuation. The English ledger wording occurs within the corresponding historical destination in all 83. For the other eighteen the similarly normalized wording in 365 matches the original source row. These two directions differ. The former needs comparison with the original, the latter with the English destination. Neither supplies a second witness.

Take also 332.1–18. Each has the corresponding source position and T number. Its English scenario and expected property appear together at 232.175–192, in that order. This is a second treatment of the same eighteen. See 197.535–548. Do not count it as another eighteen tests. The 20 + 20 + 20 English summaries of 331,324,327 have their meaning strings in 254,218,238 respectively at both readings. They are separate conceptual summaries in the sense of 197.560–586. Even where an ordinal agrees, the primary source line can differ.

Read 365 and 104.7 in T order. The suffixes of PR are 01,02,03,04,05,06,07,10,08,15,11,14,12,16,27,28,13,17. The remaining PR-09 and PR-18 through PR-26 are outside this source table. Preserve the earlier sixteen matches and two additions. In particular T10 concerns a crash after staging and before publication. PR-15 is broader. Retain the timing and conditional prior receipt through 232.184 and the specific uncommitted output question in MAC-17. T13 covers headers as well as a locator. T14 can change assumptions in either direction. A particular weakening in PR-16 is one instance. T18 tests package contents even if the package version stays unchanged. An unchanged operation label in PR-17 is insufficient for this test on its own.

At de6f26a12 all four design documents and the crosswalk match the later dc0c33c34 blobs. Only 193 of these five differs in G025. At 946d2c81e the 55 lines of 193 retain their order but lines 9,24,26 change. At the same transition 218 changes at 21,42,47,214,312 among 312 lines. Keep SYN-150 §5, including MAC-10 conflict versus selection and MAC-12 input versus revision checks. Neither the old ledger nor a stable question number settles the later reader's choice.

## 3. Test the crosswalk from both ends

Read 23.3–9, 195.9–24 and 235.13–43. Across de6f26a12, 8e2507d5b, 46145b4f3, dc0c33c34 and G025 the fifteen families retain the same text. Resolve the 55 labeled links from the article to the exact four owners. There are 53 distinct referenced questions. MAC-12 and PR-14 each occur twice. The count of original rows outside the crosswalk is 48. There are also ten other PR rows outside the original population. Thus of 111 published rows, 58 are outside the 53. Use SYN-185 §4 for the complete forward associations and SYN-279 for the omitted questions in reverse.

The claim of a single target occurrence is true on inspection. The check in 195 verifies presence, path, order of family labels and thresholds of fifty links and forty distinct identifiers. A second occurrence inside an owner can pass that check. The four detailed checks are stronger for the actual subset. Conversely replacing both occurrences of MAC-12 in the crosswalk by MAC-11 leaves 55 links, 52 distinct and all four owners individually intact. It loses the stale invocation challenge while meeting the thresholds. Existence, uniqueness and right purpose have separate evidence.

Use coverage/SRC-168,173,180,190,214,222,231,246 for the earlier destination comparisons. Keep independent and execution status unchanged. Reopen for different source positions, revised ownership, a different expression of an outcome or a real consumer verdict.
