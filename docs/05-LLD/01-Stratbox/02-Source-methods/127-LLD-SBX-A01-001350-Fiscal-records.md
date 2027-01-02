# LLD-SBX-A01-001350 · Fiscal records after projection

**One empty field can conceal three different source states.** This proposed [fiscal record](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/09-Fiscal-tables-and-evidence.md#1-what-the-name-and-header-can-establish) specifies what must survive [projection, sorting and transfer](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/16-Preserving-fiscal-observations-and-evidence.md) for a particular use. A compact table can preserve a quotation without supporting a new audit.

[Direct dependencies](128-Fiscal-records-dependencies.md#lld-sbx-a01-001350) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000080#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m03) · [R02](#lld-sbx-a01-001350r02). Establishes exact fiscal record coverage and the required evidence of gaps.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R01](#lld-sbx-a01-001350r01). Preserves the line identity and common descriptors needed by the reader.
- Contributes [ARC-SBX-A01-000080#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m02) · [R03](#lld-sbx-a01-001350r03). Qualifies the five specialized fiscal calculations and their evidence.
- Contributes [ARC-SBX-A01-000250#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m02) · [R04](#lld-sbx-a01-001350r04). Recovers the actual selected body and surviving associations.

## Contents

1. Bind the actual publication.
2. Recover the matrix and its status evidence.
3. Preserve a statement or calculated result.
4. Verify the detached use.

## 1. Bind the release

### LLD-SBX-A01-001350#I01

**FIXED.** The fiscal records owner defines the fields and qualifications owed to a reader. The actual edition, source role, native position and intended use determine the retained evidence. A convenient file name can locate a candidate but cannot establish its publication or availability.

### LLD-SBX-A01-001350#R01

For each perimeter keep the three cadences discoverable together under the [reference designations](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/09-Fiscal-tables-and-evidence.md#1-what-the-name-and-header-can-establish). Group NWF-M and the three fund reports for lookup while preserving four independent selections. Resolve the [actual occurrence](109-LLD-SBX-A01-001260-Fiscal-selection.md#lld-sbx-a01-001260r03) behind a rolling selection. Keep the claim of a dated issue distinct from a timed capture of undated material and from a measurement column. Two bodies captured under the same name can require separate identities.

Apply [compact placement](05-LLD-SBX-A01-000110-Compact-statistical-records.md#lld-sbx-a01-000110r02). Bind fixed edition, perimeter, definition, currency and scale once at their actual scope. Preserve each varying dimension, exceptional multiplier, actual date, relevant note and restriction with a stable association to its position. A detached representation that loses a required association cannot support that use.

## 2. Establish the rectangular population

### LLD-SBX-A01-001350#R02

For the reference UTF-8 CSV require one header and one row per selected line. Begin budget rows with `line,indicator` and movement rows with `line,indicator,unit`. Keep codes as text, including 2.10. Preserve distinct parent and continuation roles. Use unique ordered periods such as `2024-02`, `2024-Q1` and `2024`. Carry explicit position days separately where one shared heading cannot represent every applicable date.

Generate the expected roles, endpoints and intervening periods independently under the [budget roster](111-LLD-SBX-A01-001270-Budget-roles.md#lld-sbx-a01-001270r04) or [fund roster](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r04). Compare every selected line with the entire ordered column set. Resolve applicability by role and measured year. Reject a full export on an unknown measured line, unexplained omission, duplicate, ambiguous period or unaccounted position. A complete rectangle still needs a value status at each applicable coordinate.

Keep exact signed decimals, zero and literal dash distinct. For an empty field distinguish structural exclusion by the effective rule, an absent cell and an observed blank. Preserve the reason for an applicable empty field in evidence keyed by table identity, line and actual period or day where needed. Keep failed readings and withheld facts separate within authority. Refuse an interpretation that would turn protected evidence into an apparent zero.

## 3. Establish specialized evidence

### LLD-SBX-A01-001350#R03

For each [document reading](115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r04) retain the report, date, subject, field meanings, institution and instrument where applicable, actual grid and inspected scope. Preserve original and conversion evidence for a promised source check. A placement gives no territorial allocation.

For a calculated table carry the formula and revision, original occurrences and operands, effective settings, status, unit, scale, precision, perimeter, cadence, actual day or interval and permitted use. Require the following checks on reopening.

| Claim | Decisive evidence |
| --- | --- |
| [Budget increment](121-LLD-SBX-A01-001320-Fiscal-increments.md#lld-sbx-a01-001320r02) | Confirmed reset or preceding close, current close and inclusion |
| [Annual change](123-LLD-SBX-A01-001330-Fiscal-ratios.md#lld-sbx-a01-001330r01) | Actual matched windows and applicable lag rule |
| [Budget ratio](123-LLD-SBX-A01-001330-Fiscal-ratios.md#lld-sbx-a01-001330r03) | Ordered reported roles in one edition and denominator status |
| [Fund residual](125-LLD-SBX-A01-001340-Fund-residual.md#lld-sbx-a01-001340r01) | Both lines of the exact valued pair and permission to derive |
| [Fund change](125-LLD-SBX-A01-001340-Fund-residual.md#lld-sbx-a01-001340r02) | Consecutive reported stock positions on one closing convention |

An undefined ratio needs an explicit disposition even when the numeric field is blank.

## 4. Test reader independence

### LLD-SBX-A01-001350#R04

**BOUNDED_OPEN.** Supply the narrowest sufficient projection or a wider authorized evidence set. Reorder and reopen one line and period. Check that the [actual material](../07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r02) still supports its identity, meaning, original role, status and promised controls without the old row number. Preserve evidence of checks performed, lost or never supplied. A new audit requires the actual original details. Separate that claim from an eligible retained quotation.

Resolve supported codes, calendar and units at records formation. Preserve unresolved native distinctions. A direct fiscal view can use a qualified subset. For Universe require [complete destination-specific harmonisation](../06-Edition-commit-and-recovery/01-LLD-SBX-A01-000150-Universe-admission.md#lld-sbx-a01-000150r02). Test the same [pinned result](../04-Plan-and-value-lifetime/07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r05) across permitted readers for release competition, missing states and origin. Establish custody separately. Bound rows, periods, evidence associations, decoded bytes and time. A stopped inspection certifies only its verified extent.

### LLD-SBX-A01-001350#V01

Three headlines over 36 months need 108 positions. Dropping the final month on all rows leaves 105 in a regular rectangle. Keeping only one complete line leaves every month visible and 72 missing positions. Neither result satisfies the original full request.

### LLD-SBX-A01-001350#V02

After sorting, both a missing applicable cell and an inapplicable historical role display empty. Only the latter is resolved by the annual applicability rule. Remove the bound reason for the former and its audit fails. Substituting another pair with the same calculated residual also fails.
