# Product lifecycle architectural decisions

The owner commissioned full implementation of the Wave V specification on
2026-12-02. These decisions govern the target implementation; an accepted
decision is not an executed qualification result.

| Decision | Accepted boundary |
| --- | --- |
| PL-A01 | Preserve the five package owners and the single Action Engine. |
| PL-A02 | Extend ProductSpec in the single immutable catalog snapshot. |
| PL-A03 | Analytical, one-shot and managed product modes remain explicit. |
| PL-A04 | Acceptance, composition qualification, publication, availability and delivery are independent facts. |
| PL-A05 | Authority belongs to exact accepted occurrences; physical deduplication never transfers scientific authority. |
| PL-A06 | Declare expected membership independently of actual execution outcomes. |
| PL-A07 | Edition bodies are immutable; current pointers change through exact conditional transitions. |
| PL-A08 | The existing canonical ledger exclusively owns product publication. |
| PL-A09 | External effects use durable intent, verification, receipts and reconciliation. They share no transaction with the ledger. |
| PL-A10 | Current publication and suitability for current use remain separate; withdrawal creates no implicit fallback. |
| PL-A11 | Product impact and selective work reuse exact basis and dependencies in the existing lifecycle engine. |
| PL-A12 | Historical and pinned reads retain exact facts; competent invalidation still constrains reliance. |
| PL-A13 | Incompatible storage formats receive a direct guarded cutover before mutation. |
| PL-A14 | Mutations run through ordinary Actions; SDK helpers read, describe and prepare explicit work. |
| PL-A15 | Compact facts refer to immutable proofs; normalized indexes and all public reads are bounded. |
| PL-A16 | Guarantees are qualified in the actual local SQLite and filestore profile. |
| PL-A17 | Existing scientific rules, exact numerical values and unknown scopes retain their meaning. |
| PL-A18 | Lightweight one-shot work remains proportional; unresolved performance gates retain explicit status. |

## Representation and edition identity

The existing View and EncodedProduct contracts retain their representation
responsibilities. Product lifecycle contracts have a separate neutral package.
An edition is an ordinary accepted ProductEdition value and is addressed by
AcceptedUseRef. The manifest has a content identity; this identity supplies no
authority for a different accepted occurrence.

The twelve baseline product identifiers have eleven logical product definitions.
`rosstat.kep2.monthly` owns explicit CSV and XLSX profiles. The former
`rosstat.kep2.monthly.xlsx` ProductSpec is removed without an alias; that spelling
remains only where it names the explicit XLSX representation profile. Both
formats retain the same exact scientific content requirements.

## Canonical storage and physical destinations

Edition acceptance updates the existing ledger in its acceptance transaction.
Publication uses a full token containing stream, slot, generation, current
edition or tombstone and last transition. Equal transition IDs require equal
payloads. Reconciliation resolves the original transition after an uncertain
acknowledgement.

Local delivery records its exact intent before external copies. Member effects,
aggregate receipt and optional manifest marker retain distinct evidence. A
marker certifies only its declared verified postcondition, with no atomic
multi-file directory or recipient-read claim.

The admitted persistent format is storage epoch 4 with `stratbox.recovery.v4`.
Incompatible formats are rejected before writable mutation. Native payload
decoders form a finite closure resolved from the selected trusted catalog;
package and surviving-suffix verification require the exact installed codec
identities before restore. This format decision is separate from the measured
size and latency of any individual recovery profile.

## Qualification and release scope

All repository changes use English, direct main commits and local verification.
GitHub Actions are excluded from this implementation. The work does not publish
a package release or modify external applications. The final
[qualification](qualification.md) and [machine decision](final-decision.json)
separate implementation verification from formal release qualification.
Unavailable original source archives, open scale or attribution scopes, five
inherited cost flags, 27 new paired storage flags and one additional core
comparison flag remain explicit. Those 33 metric entries include overlapping
observations of the same storage floor; they are not 33 independent regressions.

The global product proof-read allowance remains 4 MiB. Explicit authored scopes
use measured finite allowances: 8 MiB for reviewed FNS Part I, 16 MiB for KEP2
monthly profiles and 32 MiB for the selected-industry route. Their tests preserve
the default-bound unknown/refusal result and use the same authored allowance
for downstream currentness after actual publication. Larger future inputs do
not expand a contract's allowance automatically.
