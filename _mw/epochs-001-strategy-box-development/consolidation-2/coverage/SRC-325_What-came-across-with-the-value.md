# What came across with the value?

Work 05 and bounded 06 under DEC-377 at 09101f96. Use the same S, G028, G040 and source revision as coverage/SRC-324. Static contract and handler comparison.

## 1. What the separate file loses

G028 30.34–45,101–116. S/actions/commands/value/encode.py 9–25 and decode.py 10–33 bind through core/commands/serialization.py 1–10 to core/formats/serialization.py 13–62. The encoded product carries bytes, media type, lineage, a descriptor with the expected value fingerprint and optional source uses and assessment. Its byte identity derives from its current bytes. See shared/data/products.py 31–48 and shared/data/materials/carriers.py 15–36.

Keeping only data and wrapping those bytes in Material drops the outer product descriptor. A typed source use carried inside the encoded value can still survive. Decoding validates the admitted structure and restores the typed tree. Only a supplied value_identity in the descriptor triggers the additional expected-fingerprint comparison there. The experiment separately compares the old typed fingerprint. Both a new valid encoding of 8 and the intended encoding of 7 can pass a syntax check. The reader needs independently saved evidence to tell which was wanted.

G040 233.30–70,73–125,127–167 tests partial coverage, missing members, decimal scale, typed sources, ordering, binary and floating distinctions, frames, workbook evidence, source identity, a changed body under a retained descriptor, small output budget, aggregate cells and time. G040 177.13–68 separates constructor refusals, text, syntax and nesting failures from a valid raw encoding. See also S/shared/data/codecs/portable.py 17–86,103–214 and identity.py 16–21,69–194. The freshly accepted object may preserve a missing member exactly. Equal value is compatible with incomplete coverage.

## 2. Which budget decides?

The encoding handler defaults to 256 MiB and applies the smaller remaining output allowance when supplied. The decoding handler defaults to 32 MiB for the complete encoded representation. S/core/materials/access.py 24–28,35–73 checks declared size and charges decoded bytes, including for in-memory inputs. The streamed branch reads with an excess-byte check and verifies actual length and digest. Matching the configured size is allowed by this comparison. Other limits, data types and earlier operations still apply.

For a 33,554,433-byte encoding created under sufficient allowances the first default byte comparison can pass and the second must refuse. Raising the storage quota or showing a valid checksum cannot alter that decision. An explicit decoding allowance must fit the actual operation and the available resources. A refusal alone gives no diagnosis of corruption.

## 3. Why a condensed comparison is insufficient

G028 36.1–64 is already bound in SRC-303 §1. The seven managed preparations construct references, policy, candidate, assessment, edition, publication and delivery arguments. They cannot confer acceptance or publication. G028 37.1–89 writes the full sorted JSON plus newline in a gzip member before its separate summary. Two byte counts and digests cover different objects. No atomic pair is established. Inventory drops detail and groups selected native raises by disposition kind, retaining the first group's attributes and a per-site subset. Plan summaries remove both plan bodies and replace each difference side above 4,096 canonical bytes by a path, size, type and digest. The count includes the newline and ASCII escaping. G040 41.14–72,75–134 checks reconstruction for the supplied inventory and 53 comparisons. The full companion, matching summary, omission list and intended capture are separate requirements. A newly written companion beside an older summary can retain the same name. Preserve the historical populations and mismatches under SYN-249,261 and SRC-303. No current capture or release result follows.
