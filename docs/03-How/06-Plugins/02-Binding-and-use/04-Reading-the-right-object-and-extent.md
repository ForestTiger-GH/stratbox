# Reading the right object and extent

**An eight-byte answer can be a complete object, the first part of a larger object or a mixture of two editions.** Establish the name, version and required extent before using the bytes.

**Target Plugins procedure.** Apply to a service offering inspection, listing or reading. Specify whether the caller needs original material, an equivalent interpretation or evidence of presence at a particular time.

## Contents

1. Resolve the name within the permitted collection.
2. Establish what an inventory can show.
3. Qualify an empty or unsuccessful response.
4. Check the requested extent and limit.
5. Establish coherence and fidelity on return.

## 1. Which object does the reader mean?

**A1 · Resolve the address.** Under [OB-01](../../../02-What/06-Plugins/01-Provider-capabilities/03-Objects-names-and-reads.md#1-which-object-does-the-name-select) identify collection, authorized scope, name or selection rule, effective edition and purpose. Check the [actual grant](03-Verifying-permission-at-the-point-of-use.md). A direct right to one member can leave the collection itself undiscoverable.

For [OB-02](../../../02-What/06-Plugins/01-Provider-capabilities/03-Objects-names-and-reads.md#1-which-object-does-the-name-select) compare supported rules for case, spaces, separators, equivalent written forms and length. Resolve the actual object selected on both sides. A collection distinguishes “March A” from “March a”. Its recipient folds case. If both must travel, establish two distinct authorized names with an explicit correspondence or refuse the conflicting part before [placing anything at risk](08-Copying-or-moving-a-specific-edition.md). A listing position cannot resolve the loss of distinction.

## 2. What did the listing cover?

**A2 · Recover the enumeration contract.** Under [OB-03](../../../02-What/06-Plugins/01-Provider-capabilities/03-Objects-names-and-reads.md#2-what-can-a-listing-establish) identify the reader, collection, visibility, time, order, pages inspected and end evidence. A stable inventory can support a statement about one edition. Successive readings of a changing collection can omit a member moved behind the reader or repeat one moved ahead. Retain the actual coverage or start a fresh supported inquiry. A listed name establishes no right to its body.

## 3. Is the answer empty?

**A3 · Classify the evidence.** For [OB-04](../../../02-What/06-Plugins/01-Provider-capabilities/03-Objects-names-and-reads.md#2-what-can-a-listing-establish) state the narrowest applicable finding within [disclosure limits](../../03-Engine/02-Web-access-and-sessions/04-Searching-the-permitted-catalogue.md).

| Observation | Supported finding |
| --- | --- |
| Complete authorized inventory contains no names | Empty within that scope and observation |
| First page ends after three names without end evidence | Three names observed |
| Decisive lookup excludes the name | Absent at that lookup and time |
| Complete body has length zero | A present empty object |
| Access refused or read interrupted | Contents unestablished by that attempt |

Do not infer absence where the service cannot disclose existence. A direct permitted read can still succeed without a listing.

## 4. Did the eight bytes satisfy the order?

**A4 · Check the extent.** Under [OB-05](../../../02-What/06-Plugins/01-Provider-capabilities/03-Objects-names-and-reads.md#3-which-part-was-read) record starting position, requested and received lengths, version, end condition and interruption. Distinguish a complete read, a requested range and a sequence with an unfinished end. Check whether the provider supports arbitrary positioning, forward continuation only or a new complete read.

For [OB-06](../../../02-What/06-Plugins/01-Provider-capabilities/03-Objects-names-and-reads.md#3-which-part-was-read) with a complete-read limit of eight bytes, eight bytes with a verified end fit. The same bytes from a known nine-byte body fail. With the end unknown, use only end evidence available within the terms. If one more byte would breach a hard limit, stop without consuming it. An explicit range of the first eight may still succeed. Account separately for the amount [processed or decoded](../../03-Engine/03-Submission-and-supervision/14-Resuming-a-conversion-within-its-limits.md), temporary space and amount returned.

## 5. Can the reader continue on another service?

**A5 · Verify a single basis.** For [OB-07](../../../02-What/06-Plugins/01-Provider-capabilities/03-Objects-names-and-reads.md#4-what-can-be-reused) suppose edition 7 contains `AAAABBBB` and edition 8 contains `CCCCDDDD`. With four bytes read before replacement, continuing against the new edition could return `AAAADDDD`. Neither source contains this body. Require evidence for the same selected occurrence across reads, restart or provider change. Otherwise preserve the incomplete extent and obtain a fresh coherent reading if authorized.

For [OB-08](../../../02-What/06-Plugins/01-Provider-capabilities/03-Objects-names-and-reads.md#4-what-can-be-reused) verify the actual promised fidelity. A permitted re-encoding may preserve fields, order, units, classifications, missingness and qualifications. An original needs exact material. For an [analytical selection](../../01-Stratbox/04-Integration-and-calculation/08-Reading-one-Universe-edition-across-engines.md) preserve its edition and evidence of the interpretation actually used. Mark a later complete answer separately.

**FIXED.** The object, extent, edition and fidelity govern the reading. Equal lengths do not establish any of them.

**BOUNDED_OPEN.** The caller may accept a verified range, complete original or defined equivalent. Change the last byte, remove end evidence and switch the edition at the midpoint.
