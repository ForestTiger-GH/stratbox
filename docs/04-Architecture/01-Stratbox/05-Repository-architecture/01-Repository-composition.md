# Which repositories supply a running Strategy Box?

**Choose the lifetime of the work first, then select the packages that can honor it.** A statistical calculation and an authored forecast each have an independent entry. One Engine can serve several clients. A service supplier holds only the work it explicitly accepted.

**Proposed physical architecture, edition 1.** This is the composition contract for all six [logical boundaries](../../README.md). Paths describe the target, relative to a workspace unless qualified by a project root. They make no installation or availability claim. A project is an ownership boundary. A deployment selects particular materials from it.

## Contents

1. Repositories and authoritative roots.
2. Source, installation and extraction.
3. Application lifetimes and imports.
4. Protocols, resources and state.
5. Tests, failure and change.

## 1. Repositories and authoritative roots

**FIXED.** The following roots delimit development authority. Each row has one package origin in a running role. An adjacent checkout has its own release evidence even in a common workspace.

| Unit | Project and source root | Who owns the result |
| --- | --- | --- |
| C | `stratbox/src/stratbox/` | Statistical semantics, plans, analytical selections, books and direct SDK. |
| F | `stratbox/src/stratbox_forecast/` initially, separable into `stratbox-forecast/src/stratbox_forecast/` | Authored document, revision, review and distribution decisions. |
| E | `stratbox-engine/src/stratbox_engine/` | Sessions, application decisions, accepted work, browser and machine interfaces, recovery. |
| W | `stratbox-windows/src/stratbox_windows/` | Windows activation, local interactions and journal. |
| A | `stratbox-android/app/src/main/` | Android participation, local holdings and notices. |
| P | `stratbox-sample/src/stratbox_sample/` for one neutral conforming supplier | Offer, actual resource, consequence and settlement for the selected service. Apply the same boundary separately to each supplier. |

A shared source tree gives F low-cost exchange examples beside C. A nested forecast module makes independent document use depend on the enclosing package. Separate import roots preserve both uses. E needs a distinct release and shutdown boundary so a browser can return while every desktop process is closed. Embedding the sole host in W would tie its service lifecycle to a client. A common client repository would couple device storage and platform release conditions. Share the offer and conformance examples across clients instead. Combining suppliers into a permanent core registry would make independent replacement and proof of absence difficult.

For each project the root owns `README.md` for supported entry, `LICENSE` for use terms and `.gitignore` for local outputs. Root governance, review instructions, editorial collections, repository automation and history are outside all packages. The handbook, its earlier editions and editorial records stay outside runtime inputs. No example, benchmark, development script or administrative file supplies a missing contract or resource. The product chapters enumerate further root files. Ancestor directories of named files are implicit. Additional product-bearing paths require allocation before use.

## 2. Source, installation and extraction

Use [the independent combinations](../../../02-What/02-Forecast/04-Revision-continuity/13-Independent-package-and-supported-combinations.md) and [the placement conditions](../../../02-What/06-Plugins/02-Compatibility-and-permissions/02-Versions-and-supported-combinations.md). Within a profile choose one of the following origins **for each present unit**.

| Unit | Source choices | Installed choice |
| --- | --- | --- |
| C | C root above | `stratbox/` at the selected Python package origin |
| F | Sibling or extracted F root above | `stratbox_forecast/` at the selected origin |
| P | Adjacent P, `stratbox/src/stratbox_sample/`, or `stratbox/src/stratbox-sample/src/stratbox_sample/` | `stratbox_sample/` at the selected origin |

Installed means an already supplied, independently qualified package. Direct sources need no prior install. A placement beneath `stratbox/src/` can have an empty statistical slot. For example, F and the direct P directory can run together with C physically absent. A containing checkout is a discovery boundary, never a package to import. Select one supported Python environment per process. A role using a different environment crosses an explicit service or document boundary.

| Requested set | Independent witness | Additional witness or refusal |
| --- | --- | --- |
| C | Calculate the supplied increment. | Refuse a forecast contribution. |
| F | Open, amend, compare and prepare a review copy. | Keep an absent factual selection unresolved. |
| C F | Repeat each alone, then identify the actual and forecast positions in a comparison. | Reject a mismatched definition while retaining the authored contribution. |
| C P | Calculate without a service, then read one eligible resource through P. | Deny a stronger action outside its offer. |
| F P | Compare a document, then request an authorized copy through P. | Query a lost reply without C. |
| C F P | Transfer a qualified selection and request an eligible service for a specific result. | Reject incompatible evidence without changing either independent result. |

Apply the origin choices as a Cartesian product over the selected set. For one P these give 2, 3, 6, 8, 12 and 24 nominal arrangements, respectively. Test the six uses separately even where two arrangements share files. A positive design case requires compatible editions, environment, grant and resources. Also try duplicate candidate roots, a stale loaded copy and an incomplete installed resource set. Establish the eligible origin **before** importing supplier code. A second eligible source for the same package is a conflict even with identical bytes. A shadowing installed copy or changed in-memory generation requires isolation and a fresh selection or refusal. No first-hit search, silent mixing or in-place reload.

Extraction carries exactly the selected package, its contract resources and its own test and release responsibilities. Record the change of origin separately from the supported operation and object identity. Close old users or keep their exact previous generation available for outstanding inquiries. A fresh reader must reopen representative material and compare the meaning, permissions and effects. A successful import settles none of those questions.

## 3. Application lifetimes and imports

| Offer | Entry and required participants | Exit and decisive negative test |
| --- | --- | --- |
| Direct | The selected C or F entry in the caller, including a notebook. P only for a commissioned service. | Caller controls local lifetime. Closing a notebook leaves no implied background task. |
| Foreground | W starts a local E authority for local tasks, with only the required C, F or eligible suppliers. | Exit settles or exposes remaining commitments. An unsupported durable watch is refused. |
| Web host | Independent E with durable ownership and a browser surface. Machine, W and A connections use its compatible network contract. | End all client sessions and inquire from a new authorized session. Removing W must leave browser submission and inquiry intact. |
| Managed host | Host-capable Windows installation runs E under AppDock. A distinct managed Windows installation uses W to attach. | End the interactive surface and reconnect from the other installation. A second window cannot prove this route. Browser and A require an additional Web offer. |

A combined host exposes two entrances to the same decision history for a shared scope. If histories differ, require separate scopes or an explicit ownership transfer with prior authority fenced. The selected analytical or forecast worker can be local or separately supervised. A remote placement must preserve the same operation, evidence, budget and effective grant. A remote viewer need not carry either domain package.

**Import rule.** C, F and each P are independent roots. Their static imports exclude one another, E and both clients. A consumer's selected service adapter may load the qualified public entry of P at activation only. That exception conveys no internal access. An application or caller connects C and F by value through their public entries. E composition may load the chosen domain entries and service adapters. W may load E's foreground composition or a connection adapter. Neither E nor a domain imports W. A uses the published exchange only. Client rendering, device services and platform activation stay outside the task libraries. A declared logical dependency may be met by supplied evidence. It never justifies a reverse import.

## 4. Protocols, resources and state

Each Python unit contains `__init__.py` for its stable public surface, `py.typed`, `contracts/package.json` for unit identity, versions and supported contract sets, `contracts/settings.json` for accepted settings and scope, and `resources/index.json` for required material per operation. Empty sets are explicit. Child Python directories containing modules have inert `__init__.py` markers. Resource and contract directories are data. No package initializer starts discovery, reads user storage or opens a service. Each standalone Python project owns `pyproject.toml` for that unit only. Bound discovery to the indicated import root and its descendants. Include declared data, type marker and contract files as part of the unit.

The releasing owner compares the expected operation-specific inventory with both the delivery and the effective selection. Keep the approved expectation separately available to the verifier. A list generated from surviving files cannot prove completeness. Separate settings defaults from a caller's approved override and the host's limits. Reject a missing mandatory value, contradictory authorities or a stale schema before acquisition. Keep credentials, writable stores, user notebooks and working outputs outside all source, test and package roots. Identify their owners by granted handles. A relative path in an input grants no access.

A contract author maintains its data definition and neutral accepted and rejected examples. A consumer may carry a versioned projection under its declared contract directory. It records the source contract identity, compatible edition and comparison evidence. No projection can amend its author. A consumer can read a supported older document while declining a new write. Preserve the actual origin, settings revision, resource set, contract and authority on outstanding decisions. When a contract changes, check both callers and retained obligations, including denied actions.

## 5. Tests, failure and change

Each Python project has `tests/`. For each assigned Python module `x/y.py` relative to its package, the local test is `tests/x/test_y.py`. Preserve every intervening directory and use `tests/test_y.py` at top level. Cover entry and marker behavior in `tests/test_entry.py`, package and data presence in `tests/test_materials.py`, and permitted imports and absence cases in `tests/test_isolation.py`. Tests may consume the public entry and their subject's internals. Production never consults tests. Each product names its cross-boundary cases separately. Use synthetic fixtures only. Separate expected answers from produced outputs.

Start with a supplied cumulative 100 and 260 in the same unit, period definition and vintage. Require 160 as a separate increment. Repeat under a host, then remove the reference material needed for a different operation. That removal cannot invalidate the closed subtraction. Now ask for a workbook through a service. Lose the reply after possible placement, remove the initiating client and change the selected supplier. Require the original attempt and inquiry owner before any repeat. A successful calculation, fresh provider and visible file together still cannot prove which act committed.

**BOUNDED_OPEN.** The release owner may select a compatible installer, application storage implementation or process isolation technology within the named contracts. Require clean-origin comparison, loss and recovery trials, comparable result and cost, and evidence that old rights cannot silently survive withdrawal. A missing owner, altered import boundary, new authoritative store, unsupported move or missing inquiry route reopens the corresponding allocation. Hold the affected use until resolved. These are design checks. Evidence for an actual delivery must come from that delivery.

## Locate a module

- [Which modules decide what an observation means?](02-Statistical-contracts-and-source-owners.md)
- [Where do methods, estimates and executions separate?](03-Methods-models-and-execution.md)
- [How does an analytical selection reach a reader?](04-Editions-products-and-adapters.md)
- [What travels with Forecast?](../../02-Forecast/04-Package-layout/01-Portable-documents-and-decisions.md)
- [Which files can select and replace a service?](../../06-Plugins/03-Provider-layout/01-Supplier-and-caller-boundaries.md)
- [Where can the host run without a desktop?](../../03-Engine/05-Host-layout/01-Application-entry-and-continuity.md)
- [Which decisions stay on Windows?](../../04-Desktop/04-Client-layout/01-Windows-activation-and-local-state.md)
- [How does Android return to the right question?](../../05-Mobile/03-Device-layout/01-Android-participation-and-return.md)
