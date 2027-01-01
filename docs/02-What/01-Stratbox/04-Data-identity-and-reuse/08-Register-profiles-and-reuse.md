# Register profiles and reuse

**An extract with one number can answer a question and still lack the evidence to repeat its check.** Identify the profile, actual selection and supporting observations before asking a second reader to use it.

**Target definition RP-1.** This proposed Stratbox definition covers compact records, projections and harmonisation of the two [Federal Tax Service series](../02-Publisher-coverage/12-Federal-Tax-Service-publications.md). A profile identifies the statistical scope a table can carry. Its name alone gives no assurance of completeness.

## Contents

1. Choose a table for the next use.
2. Preserve scope when reducing a table.
3. Identify the harmonised properties.
4. Decide whether another reader can repeat the work.

## 1. Choose a table for the next use

**RP-01 · Profile choice.** Identify the source family, purpose, issue and profile edition. Offer the following distinguishable scopes, including a distinction between the publisher's observations and a separate calculation.

| Profile | Eligible contents | Limit |
| --- | --- | --- |
| R1 | Form 1-YUR, all legal forms combined for each supported measure | No individual kinds. Partition checks can require additional evidence. |
| R2 | Form 1-YUR, the dated measures and kinds under [YR-03 through YR-05](../02-Publisher-coverage/13-Form-1-YUR-and-legal-kinds.md) | No automatic mapping of a historical field without a direct counterpart. |
| R3 | M02 and M04 through M06 | Legal-entity class of the SME register with Q1. Excludes entrepreneurs and all-class totals. |
| R4 | Regional M01 and M04 through M09 | Subject level only with Q4. Excludes published class totals, country and districts. |
| R5 | M01 through M09 at available levels | Reported roles only. Apply [SM-05 and SM-06](../02-Publisher-coverage/14-SME-register-counters-and-controls.md) to the selection. |
| RD | One calculated subtotal member with formula and parents under [SC-02 through SC-04](../01-Statistical-objects/12-Register-subtotals-changes-and-shares.md) | Separate result and scope. Cannot answer a request for a reported value. |

**RP-02 · Compact identity.** A recipient can identify the native date, level, geographic label and applicable code, series, selection and units for every row. Keep fixed context outside the rows where the file identity or bound evidence supplies it reliably. For an R4 regional file without a date column the issue must be established independently of the values. A matching name on a loose CSV supplies no confirmation of its publication. Respect [CR-01 through CR-05](02-Compact-records-and-detached-extracts.md) for evidence, economy and early harmonisation.

## 2. Preserve scope when reducing a table

**RP-03 · Projection.** A caller can select supported fields and a proved geographic subset without promoting supporting fields to requested results. Preserve the exact subject set, requested and observed fields, extra evidence, gaps, controls, excluded and protected roles. Require every requested subject and field for a complete subset. A filter cannot turn a regional extract into the full release or erase a release-wide dispute. A new request for a disjoint region needs additional evidence.

**RP-04 · Check evidence.** For a check preserve its participants, source positions, expected and actual amounts, edition, status and affected scope. Distinguish evidence available for independent calculation from an attestation of the previous result. A compact R1 can retain a conclusion about a form partition. Repeating the check requires both component counts as well as the total. An R4 M04 with Q4 cannot meet the requirement for Q1 in an R3 request. Obtaining the missing reported M02 from a later revision does not validate the earlier issue.

## 3. Identify the harmonised properties

**RP-05 · Partial enrichment.** A user can request one supported property with its prerequisites, or a full determination for the stated use. Keep the native basis and dates intact. Identify each addition, its applicable rule and reference editions, prior evidence used, scope, result and unresolved points. Repeated application must preserve the quantity and scale. The property names below describe the evidence a user can demand.

| Property | Meaning and dependencies |
| --- | --- |
| H1 Role | Published field in the applicable layout. |
| H2 Dimensions | Legal kind or entity class and size for that role. |
| H3 Indicator | The concept supported by the role and dimensions. |
| H4 Territory | Dated subject, reporting level and perimeter under [TP-01 through TP-04](06-Territorial-identity-and-reporting-perimeters.md). |
| H5 Quantity | Exact amount in units of the identified indicator, with scale accounted for once. |
| H6 Placement | Boundary for the source and native date under [FR-02](../02-Publisher-coverage/12-Federal-Tax-Service-publications.md), independent of territorial matching. |
| H7 Names | Requested Russian or English terms or both for the concept and dimensions, with the original wording recoverable. |
| H8 Comparability | Fitness for the stated use given H1 through H7 and the controls and history below. |

**RP-06 · Comparison decision.** Identify unresolved assignments, restrictions, missing values, failed or outstanding controls, competing editions and duplicate positions. For a comparable reported stock require the right definition and permitted use, a unique selected representative, qualified quantity, date and territory, and satisfied required checks. A successful H6 alone can coexist with a disputed territory. A successful source reading of Y3 cannot qualify it for a stock comparison. A separately calculated count retains its origin and needs its own admitted comparison basis.

**RP-07 · History.** Keep revisions and their alternatives at affected coordinates. A release can carry both selected and superseded observations. A comparison must identify the exact coherent operand set for that use. Test changes of profile, coverage, status definitions, classification, geographic rules and authority. Reassess dependent properties under [IS-06 through IS-08](04-Issue-selection-and-historical-use.md) when a premise changes. A translation correction need not alter a quantity. A newly assigned legal kind can alter both membership and comparison.

## 4. Decide whether another reader can repeat the work

**RP-08 · Detached use.** Match the exact retained data with the evidence of profile and version, issue and edition, actual selection, status, controls, origin, allowed loss, integrity and the references needed for the promised use. Distinguish physical reading from verified statistical reuse. Reject or qualify a changed body, wrong selection, missing operand or unavailable reference. Require a check against the intended prior edition before replacement. A stale copy may remain usable for a dated citation.

A reader who can verify a count can use it in a [permitted direct report](01-Statistical-positions-and-permitted-routes.md) with the relevant qualifications. A shared analytical edition requires [UE-01 through UE-03](03-Harmonised-Universe-editions.md), including full harmonisation for its declared use. Neither a saved table nor a panel grants permission to share the evidence with a new audience. Apply [SC-05](../01-Statistical-objects/12-Register-subtotals-changes-and-shares.md) to the combined disclosure.
