# Versions and supported combinations

Two copies report the same release. One has the geography table needed to interpret an issue. The other can still list every operation. **The caller needs to know which copy can actually answer the question.**

**Target definition PI-1.** Proposed compatibility obligations for [provider offers](../01-Provider-capabilities/02-What-a-caller-can-ask-for.md). These apply separately to a source arrangement, an installed package where supported and the environment selected for actual execution.

## Contents

1. Which versions must agree?
2. Which combinations are promised?
3. What can a missing dependency break?
4. When does earlier evidence travel?

## 1. Which versions must agree?

**PI-01 · Different editions.** Identify the participating core, extension interface generation, release of the supplying package, version of the service contract, relevant settings definition and actual resources. A release supporting two interface generations can still offer an operation under only one service contract. State the accepted combinations and any exclusions.

**PI-02 · Compatibility decision.** Distinguish an unsupported generation, a missing interface, an incompatible operation, invalid evidence and an unknown combination. A positive compatibility answer must have the agreed meaning and form. For example, where a decision must be Boolean, the text “false” is an invalid answer. Its mere presence cannot qualify a service.

## 2. Which combinations are promised?

**PI-03 · Source placement.** Support a separately maintained supplemental package alongside the core source and its permitted inclusion under the core source root. Distinguish a direct package from a checkout containing its own source directory. For a supplemental package called `stratbox_sample`, the three source choices are as follows. Paths are relative to the workspace.

| Arrangement | Location of the one package |
| --- | --- |
| Adjacent checkout | `stratbox-sample/src/stratbox_sample/` |
| Package under the core source root | `stratbox/src/stratbox_sample/` |
| Checkout under the core source root | `stratbox/src/stratbox-sample/src/stratbox_sample/` |

A supported move must preserve the identity of each package, version, required resources and effective offer. The portable unit contains its own modules and required resources. Its ordinary operation must not require a separate copy of the development repository. Two simultaneous copies claiming the same package in the applicable source selection are a conflict even when the bytes agree. A combined arrangement keeps one authoritative source of the package. It creates no obligation to merge development histories or to install a packaged distribution first.

**PI-04 · Independent use.** For each advertised arrangement, the applicable uses in [PS-01](../01-Provider-capabilities/01-Optional-services-and-effect-evidence.md) must be assessed from an environment in which absent participants cannot supply the result. Proving one import or listing the catalogue is insufficient. A successful statistical call cannot qualify a forecast opening or an application that imports both on entry.

| Claim | Distinguishing case |
| --- | --- |
| Statistical use alone | Supply two eligible observations with the optional service and Forecast absent |
| Forecast use alone | Open an authored table with its evidence and no statistical lookup under [FC-01](../../02-Forecast/01-Documents-and-scenarios/01-Forecast-ownership-and-independent-use.md) |
| Use with an extension | Obtain the exact service from the chosen supplier with the other optional participant absent where supported |
| Joint use | Preserve all required constraints when both participate and the result crosses the boundary |

## 3. What can a missing dependency break?

**PI-05 · Required material.** Identify the expected code, resources, applicable environment constraints and versions for the selected use independently of what survived delivery. A complete inventory of files found cannot establish that a required table was included. Loss of a reference table can invalidate one operation while a supplied arithmetic calculation remains valid.

**PI-06 · Actual participant.** Distinguish the distribution offered, the copy available at the selected origin and the implementation and resources actually in use. A matching release number or a change on disk cannot determine which version an active session uses. A mixed set requires its own qualification or a refusal of the affected use.

## 4. When does earlier evidence travel?

**PI-07 · Transfer of support.** Evidence may travel where the required input, output, failure, resource and access guarantees remain supported and the relevant differences have been bounded. Compatibility of a later release for new reads cannot by itself establish the ability to reopen a saved edition, interpret old settings or settle an earlier write. No general promise to accept arbitrary historical versions follows.

**PI-08 · Joint claim.** Identify the combinations for which support is declared, which have direct evidence and which depend on a stated argument about interactions. A source success is evidence for an installed use only to the extent their relevant conditions agree. Keep the actual user, execution host and reader of the result in that comparison under [PY-03 through PY-06](07-Evidence-for-a-supported-use.md).
