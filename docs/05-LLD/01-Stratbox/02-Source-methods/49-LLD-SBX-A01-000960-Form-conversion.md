# LLD-SBX-A01-000960 · Physical DBF evidence

**A converted table can reproduce every visible balance and still omit an original record.** This proposed [DBF conversion](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/07-DBF-evidence-and-transfer.md#1-selection-and-physical-evidence) defines a complete [physical reading for a selected issue](../../../03-How/01-Stratbox/02-Collection-and-decoding/10-Converting-and-reopening-DBF-issues.md) and the evidence needed to replay it.

[Direct dependencies](50-Form-conversion-dependencies.md#lld-sbx-a01-000960) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m02) · [R01](#lld-sbx-a01-000960r01). Owns the form revision and its required member roles.
- Decides [ARC-SBX-A01-000250#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m02) · [R02](#lld-sbx-a01-000960r02). Establishes physical record order, original tokens and deleted positions.
- Contributes [ARC-SBX-A01-000250#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m01) · [R02](#lld-sbx-a01-000960r02). Admits the bounded format profile and preservation terms.
- Contributes [ARC-SBX-A01-000250#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m03) · [R03](#lld-sbx-a01-000960r03). Writes and checks the paired representation against actual positions.

## Contents

1. Establish the edition and material roster.
2. Preserve tokens, order and deleted records.
3. Pair a detached table with its evidence.
4. Qualify an issue and each preservation effect.

## 1. Establish the required material

### LLD-SBX-A01-000960#I01

**FIXED.** The form interpreter identifies the member roles required for the selected revision. The bounded file reader establishes physical occurrences and decoding. The writer and return examiner account for the exact table and evidence pair. This decision establishes a physical reading. It never grants a financial interpretation.

### LLD-SBX-A01-000960#R01

For every [expected form and date](45-LLD-SBX-A01-000940-Form-calendar.md#lld-sbx-a01-000940r04) bind publisher, actual selected revision, reporting date, permitted actions and roster basis. Identify each container and [member occurrence](../07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r02). Reconcile the complete material expected for this revision against the actual members. Require an applicable role, original designation, exact content evidence and any [required companions](../07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r01) for each. Distinguish an amount table, participant register and other supporting material. An older edition's member count cannot settle the list.

Resolve duplicates, competing deliveries, missing members and actual recipient naming equivalence before promising a complete issue. Check [target collisions](../07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r03) even for two different original names. Do not repair ambiguity by retrieving or silently substituting another issue. Require explicit terms for any additional material access.

## 2. Establish the physical reading

### LLD-SBX-A01-000960#R02

Fix the authorized [actual format and version](../07-Delivery-and-reader-evidence/17-LLD-SBX-A01-000500-File-use-contract.md#lld-sbx-a01-000500r02), effective field descriptors and widths, record boundaries, count convention, deletion markers, number convention, encoding and grounds for that encoding per member. Require an applicable supported profile. Preserve unresolved alternatives. An identifier that decodes differently on two viable readings needs a decision. A permissive replacement character cannot establish the original token.

Before expansion compare declared fields, widths, counts and record extent with the actual container. Check the complete record structure under the selected version including any required companion material. Assign physical ordinals starting at one in original order. Preserve field order, original names and descriptions, raw tokens including padding or their exact reversible correspondence, and each actual deletion status. A deleted record occupies its original ordinal. An unresolved marker blocks a full active-set claim. Never infer the count solely from rows still visible.

### LLD-SBX-A01-000960#R03

**BOUNDED_OPEN.** Use an admitted paired representation. For the detached CSV offer require a declared encoding and dialect including headings, quoting, escaping and line endings. Transcribe the original fields in physical order, one logical CSV record per physical data record. Use a separate companion for the original schema, effective decoding basis, lossless field correspondence, record count, physical order and deleted positions. Retain the original token separately where its printed form is insufficient. Neither a placeholder nor a normalized value can stand in for lost evidence.

Bind table and companion to one conversion, source member, issue and revision. Establish their content identities and the supply relation independently of file names. Reopen using the admitted profile. Compare every ordinal and field to the authoritative expected representation including embedded record breaks, empty tokens and deleted positions. Require exact agreement of count, order, original roles and status. Recheck access for raw strings and deleted records. If retention is forbidden, decline the full preservation promise and qualify any narrower permitted reading.

## 3. Establish completion

### LLD-SBX-A01-000960#R04

Count inspected members, complete pairs and complete issues separately. A full issue requires every expected member with its own accepted evidence, no unresolved membership or conflicting version and complete final checks. Return distinct findings for a publication unavailable, access denied, decoder unavailable, delivery disputed, material invalid, interrupted inspection, conversion unverified and completed conversion. A damaged required member invalidates full conversion. Retain the evidence of independently inspected members.

Apply [separate custody terms](../04-Plan-and-value-lifetime/01-LLD-SBX-A01-000120-Statistical-route-admission.md#lld-sbx-a01-000120r03) to the publisher container, extracted members and conversion. A transcription can serve a readable role, the companion an evidence role and a commissioned conversion the primary result. Confirm each requested retention effect at its own boundary. A conversion alone proves no original was retained.

Bound container expansion, records, fields, token lengths, encoded and recovered volume, memory, working space and elapsed checks. For n records and f fields inspect n × f field positions plus descriptors and actual bytes. Reject unsupported size products before allocating. Resume only on the [same established member and prefix](../07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r04) with its exact decoding state. A partial member remains incomplete after a lost session.

### LLD-SBX-A01-000960#V01

Three source records have ordinals 1, 2 and 3. The second is deleted. A conversion of records 1 and 3 can give identical active totals. It fails the physical count and cannot recover the deleted token. A table of three with the deletion flag transferred to 3 instead passes the count and fails the position test.

### LLD-SBX-A01-000960#V02

The participant register opens and the amount table has its predecessor's companion. The member names and counts agree. Reject the pair and withhold the full issue. A separate verified retention of the original container remains attributable to its own request.
