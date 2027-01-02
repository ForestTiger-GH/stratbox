# LLD-SBX-A01-000820 · Bank observations and territorial office classes

**One monthly territorial total cannot identify a bank's offices.** This proposed [Bank of Russia office decision](../../../02-What/01-Stratbox/02-Publisher-coverage/05-Bank-of-Russia-office-counts.md#1-which-observation) establishes [which count is supported](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/06-Reading-bank-and-territorial-office-counts.md) before comparing days or attributing a mobile network.

[Direct dependencies](22-Office-counts-dependencies.md#lld-sbx-a01-000820) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R02](#lld-sbx-a01-000820r02). Resolves the stationary and mobile roles against the actual territorial issue.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-000820r01). Supplies the applicable publication and observation evidence.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-000820r03). Verifies that combined counts share a date and compatible scope.

## Contents

1. Bind one of two observation units.
2. Select the classes on the official day.
3. Qualify contributions and localize damage.
4. Distinguish an attribution from a measured share.

## 1. Find the observation

### LLD-SBX-A01-000820#I01

**FIXED.** The banking source interpreter returns a scoped count or an explanation of the unresolved position. Keep a single discoverable [records family](05-LLD-SBX-A01-000110-Compact-statistical-records.md#lld-sbx-a01-000110r01) with two different table identities. A matching file date, count or caption cannot transfer a dimension from one table to the other.

### LLD-SBX-A01-000820#R01

Freeze the question, series, issuer, publication, revision, qualified material, knowledge event and cutoff. Apply [eligibility at that event](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02). Identify measurement, release, actual capture, encounter and later retrieval separately.

| Series | Native observation and identity |
| --- | --- |
| Daily `OFFICES` | Capture, source registration as issued, institution, territory, section and office role. Preserve a separately supported official date. |
| Monthly `OFFICES-REG` | Official reference day, release, territory and category. Preserve national and intermediate totals, exclusions and components. No institution key. |

Retain [each actual visit](../01-Issue-and-revision-selection/05-LLD-SBX-A01-000080-Observation-windows.md#lld-sbx-a01-000080r02) even if the body repeats. A historical copy label can identify an item with unknown capture. Leave the corresponding day unproved. Resolve [the row perimeter](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02) and the counting unit. Preserve the publisher's total, subtotal of selected banks and sum of classes separately. Require positive coverage evidence before generalizing a selection to all banks.

## 2. Establish membership

### LLD-SBX-A01-000820#R02

For territorial stationary counts start with head offices, branches and additional offices. For a native day **before 1 April 2022** append operating cash desks outside the cash unit, credit and cash offices and operating offices. Exclude representative offices, combined totals and mobile categories. For the mobile role use mobile cash points before 1 October 2023 and mobile offices from that day. Resolve the actual native headings, section and note for each required role in one eligible issue. Preserve the native wording. Decline an unsupported classification, including on an older issue republished after the change.

Qualify the institutional layout independently. Require evidence that a broad subdivision total covers the requested classes. Subtracting stationary classes from a stationary-only total supplies no mobile observation. A change of category name or membership calls for separate evidence of comparability across the boundary.

### LLD-SBX-A01-000820#R03

For each expected role collect every [qualified coordinate](../01-Issue-and-revision-selection/03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r03). Collapse repeated evidence of the same contribution only with demonstrated identity. Reject missing roles, disputed assignments, unexplained multiplicity and reuse of one contribution for two additive roles. Inspect each term as a nonnegative integer in offices at unit resolution. A signed adjustment is a different measure. Preserve verified zero, blank, dash, unresolved token and confirmed withholding separately.

A marked heading can establish a role. Decide a marked amount from its own evidence. Apply a shared note to all affected terms. Where reach is unresolved, hold each potentially affected calculation. Sum qualified terms exactly. For a combined count require both stationary and mobile decisions on one date, population and perimeter, with disjoint sufficient coverage. Mark the result as calculated. Compare a like-defined reported total independently. On discrepancy preserve the native result and require [a scoped qualification](../01-Issue-and-revision-selection/03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r04) for each use.

Bound positions, headings, note references, count magnitude and competing readings. With indexed role lists visit each entry and applicable link once after matching. Stop on exhaustion with the unexamined remainder. An independent count can survive an interrupted inspection only with all its own checks established.

## 3. Attribute an institution

### LLD-SBX-A01-000820#R04

**BOUNDED_OPEN.** The question can concern attributed wording, a specified threshold or an exact share. Keep the December 2026 assessment of an overwhelming Sberbank majority in the national mobile population attached to `OFFICES-REG`. The date of the assessment does not identify a count date.

For a numerical claim establish an independent institution assignment on the same reference day, definition, unit and perimeter as the compatible national total T. Verify inclusion and a positive T. Return the exact count or the supported lower and upper integer constraints within [0, T]. Without further evidence every allocation in that interval remains possible. Apply the [threshold and share test](../01-Issue-and-revision-selection/17-LLD-SBX-A01-000370-Methodology-meaning.md#lld-sbx-a01-000370r02) only to these qualified inputs. Restrict any disclosure of the underlying assignments.

### LLD-SBX-A01-000820#V01

Take stationary inputs 1, 2 and 4 and three representative offices. On 31 March 2022 three more classes require evidence. On 1 April the stationary sum is seven if the new reading is supported. A 2025 mobile amount `4**` with an unresolved local note leaves seven stationary offices and no combined result. Resolve it as four on the same basis to obtain eleven. Extend the note to branches and recheck the stationary count too.

### LLD-SBX-A01-000820#V02

On 30 September and 1 October 2023 two native mobile columns can each report twelve. Before accepting zero change establish equivalent economic coverage. Even with twelve confirmed nationally and one bank holding 90 percent of stationary offices, zero and twelve for that bank's mobile units remain compatible. A verified lower bound of seven establishes a strict majority only on the stated basis.
