# Which owner survived the change of version?

Work 09,05 and bounded 06 under DEC-377 at 09101f96267d453e1ba689b62f0831a4a7c270ca. Use the fixed ordinal populations of coverage/SRC-294 at 9340d34e, S for src/stratbox. Compare G028 30,38–40 to G025 64 via coverage/SRC-271 and SYN-249 §3. Inspect the drivers as text. No checkout executed, profile opened or historical result recreated.

## 1. One stream across the two processes

G028 38.1–18 with 39.1–70 and 40.1–113. The early exercise selects 0.29.0 and requires 164dc3a471e99655c299970f8f4243b48ce69ce5 at creation. The second process reports its target version. Its file name cannot select it. Creation writes a local original, reads and commits it, opens an unresolved claim, advances the index, records the retained reference and checks accepted facts lack the later authority field. The expectations include host-bound paths. The example is temporary.

| Question | Witness in 40 | Limit |
| --- | --- | --- |
| What reopened? | 21–45, same stream and tail, applied checkpoint, acquisition, file size and digest, confirmation identity and location, exact listed unknown fields and refused fresh acquisition of that claim | A path and a file alone would lose the effect comparison. |
| Can the index be rebuilt? | 46–60, separate index advanced, retained identity and location, acquisition present | The retained-reference predicate here omits the effect ID checked at creation in 39.46–48. |
| What did the package preserve? | 61–70, one unknown, at least one dependency, package ID and original set of directory markers | Equality reads the previously listed paths only. A new marker elsewhere is outside the comparison. |
| Who can write? | 72–100, matching unknown fields, no new claim, same stream, acquisition and confirmation, original provider bytes, refusal of a fresh effect and of the old writer | The file read uses the retained provider. This test transfers the writer. It cannot certify restoration from a package alone. |

The compact list has 2 + 3 + 1 + 2 + 2 + 3 + 1 + 1 = 15 check names. Several are grouped assertions, others use the same material. Preserve the 67 bytes and four legacy acceptances in SYN-249 for their own cut. A status literal at 40.101–113 relies on earlier assertions running. It cannot substitute for them or the version record.

## 2. A new stream and one transported value

G028 30.1–59,62–144 uses a different experiment. The comparison process begins an unresolved effect and accepts an encoded representation of a dated decimal. It exports the representation bytes, value identity and selected metadata. The current process expects storage.schema_incompatible. It compares ordered relative file names and lengths with contents under two roots before and after that refusal. Empty directories, metadata and changes reverted before observation escape that test. The prior version must differ. There is no equality check to 0.29.0 or a specific commit here.

In a fresh profile it decodes the bytes, compares the typed fingerprint, checks the new reference and profile streams differ from the prior one, observes an empty claims tuple and an absent old effect key, checks integrity, epoch and the export. A second invocation of the comparison code checks the prior stream, unknown status and integrity. Source comparisons bookend the exercise. There are also 15 named predicates here. Different stream is tested twice through different handles. The prior accepted ID is recorded but never compared, and the prior process does not repeat the field-by-field unknown comparison from 40. Absence of a key in the new ledger cannot exclude an external action. A nonzero process exit or exception can prevent a report altogether. Preserve assertions as conditions here too.

## 3. Where can a refusal leave new state?

S/__init__.py 1–4, sdk/profile.py 9–24, core/runtime/profiles/local.py 37–92 and core/storage/schema.py 10–42,45–100,103–135. In 26.1229.1437 the decoder requirement check precedes the profile marker. A nonempty unmarked profile other than the allowed lock is refused. Empty or absent roots can acquire markers. Directory checks distinguish owner, integer epoch 4, supported structure and any allowed feature list. The disjoint mapping feature is specific to the journal. An existing database needs the expected user version and owner row. An absent or empty database with a remaining side file can also fail.

G040 227.16–91 has nine parameter instances. Three SQLite owners and two directory owners have unmarked examples. The others cover early profile refusal, owner and epoch, reopening under the correct owner and a stranded write-ahead log. They support local boundaries. Consider an admissible fresh profile pointed at an unmarked nonempty dataset directory. Profile preparation, lock, checks for interrupted transfer and closed writer, artifact root, source database, journal, effects and notifications precede dataset binding. See S/core/storage/source_state/sqlite.py 76–106 and datasets/stores.py 68–75. A late refusal can leave earlier files even when the rejected owner was preserved. G040 495.105–192,203–241 distinguishes busy coordinator, same-stream handover, separate repair, damage and cursor conflicts. Keep current How 07/03 for those decisions. Use SRC-325 and SYN-313 for the narrower portable-value route.
