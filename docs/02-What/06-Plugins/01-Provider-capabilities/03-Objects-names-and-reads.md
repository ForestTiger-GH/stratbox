# Objects, names and reads

A caller asking for the March edition can require **the original bytes, an equivalent reading or a particular observation about its availability**. These requests can yield different answers for the same name.

**Target definition OB-1.** Proposed object access under [PO-01](02-What-a-caller-can-ask-for.md). Applies to advertised inspection, listing and reading operations. Each operation has its own scope.

## Contents

1. Which object does the name select?
2. What can a listing establish?
3. Which part was read?
4. What can be reused?

## 1. Which object does the name select?

**OB-01 · Address.** Identify the collection, the permitted part of it, the name or selection rule and the version that governs the answer. A right over one object cannot be extended to its parent or neighboring names. The same label in another collection can refer to unrelated material.

**OB-02 · Name equivalence.** A reader can establish how the service treats case, spaces, separators, equivalent written forms and length limits for the supported names. If a distinction would be lost, preserve it by an agreed unambiguous correspondence or reject the affected use before confusing the objects. The caller must be able to identify the actual object selected.

Suppose two permitted names are “March A” and “March a”. A receiving service regards them as one name. Reading either by position in a listing cannot settle which one to replace. A caller needing both requires two distinct destinations under [PW-01](04-Creating-copying-and-moving-material.md).

## 2. What can a listing establish?

**OB-03 · Extent.** Identify the scope, visibility to this reader, completeness and time basis of an enumeration. State whether successive parts describe one edition or a changing collection. A list of names proves no ability to open them. An object held under a direct grant can be readable without permission to enumerate its neighbors.

**OB-04 · Negative evidence.** The caller must be able to distinguish the following within authorized disclosure. If revealing existence is forbidden, give an answer insufficient to assert absence.

| Observation | Supported conclusion |
| --- | --- |
| A complete authorized inventory is empty | No members in that scope at the stated observation |
| The first part stops after three names | At least those three were observed |
| The complete body has length zero | An empty object was read |
| The name was absent under a decisive lookup | No such object for that lookup and time |
| Access was refused or observation failed | Contents are unestablished by this inquiry |

## 3. Which part was read?

**OB-05 · Requested extent.** Distinguish a complete object, a bounded range, a sequence with an unfinished end and an interrupted read. Identify the version, starting position, requested length, delivered length and applicable end condition. A service allowing successive reads need not support returning to an earlier position or reading an arbitrary range.

**OB-06 · Bounds.** For a complete read limited to eight bytes, an eight-byte body fits. The first eight bytes of a nine-byte body fail the complete-read request even if they are the same eight bytes. Where the total is unknown at the limit, completeness remains open until the end can be established within the terms. A separate range request for the first eight may succeed. An allowance on returned size alone gives no bound on work or memory under [WC-03](../../01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md).

## 4. What can be reused?

**OB-07 · Coherent reading.** Reading the first four bytes of edition 7 and the last four of edition 8 can yield eight bytes belonging to neither. A caller entitled to a single edition needs evidence of the common basis, including across continuation, restart and provider change. A new complete reading can qualify separately.

**OB-08 · Fidelity.** For an original, preserve the exact required material. For a permitted equivalent reading preserve the agreed fields, units, classifications, missingness, order where significant and qualifications. A different encoding might preserve the second promise. It cannot establish the first. Apply [UE-05 and UE-06](../../01-Stratbox/04-Data-identity-and-reuse/03-Harmonised-Universe-editions.md) to an analytical selection and retain the evidence for the actual reading.
