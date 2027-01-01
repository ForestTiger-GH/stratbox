# Which provider contract does a public import expose?

Work 05 and 06 under DEC-392 at 8254cbe62e58c8b6818c674e79e3000ad34b50d8. Sources/SRC-049 P1558,2039. Compare the whole surface with the Python files at 9340d34e, then inspect the activation, host grant and receipt boundaries. An integration author needs to tell a usable name from an admitted action. No dynamic loading, environment inspection or execution.

## 1. Count from both ends

P1558.8–94. Generation 2, eleven distinct capability names, 58 mappings to 22 owners. For each mapping, translate its qualified module to the matching file or initializer. Locate a definition, assignment, reexport or lazy lookup key for the requested name. All 58 have a candidate. Preserve the alias paths. P647 delegates exports through a second table. Sorted mapped names plus generation, capability set and check make 61 names in the public list. An unknown attribute fails. Resolved attributes are cached. Count names once per table even when two lead to one owner.

| P and number of mapped names | Responsibility |
| --- | --- |
| 578 ×4,579 ×2 | Network interfaces and routes |
| 640 ×3,641 ×2 | Spreadsheet style values and registry |
| 647 ×7,655 ×1,656 ×2,671 ×1,674 ×1 | Runtime binding, selection, optional dependencies and interactive input |
| 679 ×3,710 ×3,712 ×1 | Byte operations and file access |
| 1645 ×3,1653 ×7,1659 ×2,1663 ×1,1676 ×1 | Grants, settings, notebook and source startup |
| 1677 ×4,1750 ×3 | Space and publication |
| 1761 ×1,1997 ×1 | Implementation and byte identity |
| 2039 ×5 | Recipient handoff |

P2039.1–14 publishes ten names. Both surfaces expose HandoffEvidence, TransferIntent, TransferPayload, MutationRejected and coverage_digest. Use stratbox.transfer for HandoffResult, SendPlan, TransferDestination, TransferEvent and TransferObserver. Follow P710,1741,1753,1754,1870 for actual behavior. T505.8–38 walks the declared names, expects exact integer generation, rejects a Boolean and an unknown capability, checks two callable members, access to sample values, preservation of supplied whitespace and closure of the input channel. Its four test methods use framework assertions despite the zero assert statements in SRC-337. Deleting a name from the list and the matching map could evade its enumeration. Keep this independent consumer list and the paths in SRC-342.

## 2. Conditions at use

P1645.10–69 and P1726.24–48. Check action, exact run when opening or resuming, named resource, revision and principal, requested operation and its nonnegative integer byte limit. For a local host directory check an existing absolute resolved non-root directory, current grant and filesystem identity. T631.11–56 separates disappearance, substitution, a four-byte allowance, a changed revision, a detached object and the frozen effects of nested options. A valid object grant cannot supply a directory.

T325.17–328 has sixteen named tests. Lines 50–117 compare single binding, required shared context and malformed resume. Lines 118–198 compare opening, preview, publication and changed review inputs. Lines 199–264 compare a changed manual input, the primary requirement and empty selection. Lines 265–328 reject a companion alone, changed selection and unauthorized intent. Preserve SRC-309–311, Stratbox How 05/04,06/05. A successful role check has no receipt effect.

T632.25–258 has ten named tests. Lines 25–78 separate the exact policy scope, file condition and successive reads. Lines 81–135 separate reusable state and a changed lock or journal. Lines 139–198 compare a limited session exception against the protected input and state requirements. Lines 201–258 change one of seven active conditions, compare seven alternative routes and four state destinations. Compare P1653.72–144,195–231,295–403 and SRC-311. Preserve Plugins How 01/01–03. No inference of continuing authority at recipient commit, even if discovery, settings and a prior operation all succeeded.

Recheck the count against consumer calls on any changed map, alias, declaration, grant semantics or new host. The receipt contract is the new decision at SYN-322.
