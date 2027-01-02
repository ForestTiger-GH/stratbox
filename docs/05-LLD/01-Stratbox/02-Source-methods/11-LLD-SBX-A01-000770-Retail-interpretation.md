# LLD-SBX-A01-000770 · Evidence behind a retail workbook reading

**A workbook of the right shape can still carry the wrong measure.** This proposed [interpretation decision](../../../02-What/01-Stratbox/02-Publisher-coverage/25-Reading-a-delivered-workbook.md#1-three-bases-for-a-reading) binds [each Frank RG reading](../../../03-How/01-Stratbox/02-Collection-and-decoding/07-Reading-a-Frank-RG-workbook.md) to its source, declared basis and controls. It does not elect the newest issue.

[Direct dependencies](12-Retail-interpretation-dependencies.md#lld-sbx-a01-000770) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000050#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000050m01) · [R02](#lld-sbx-a01-000770r02). Resolves the applicable workbook reading and its complete supporting extent.
- Contributes [ARC-SBX-A01-000250#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m02) · [R01](#lld-sbx-a01-000770r01). Establishes physical members and evidence of the actual examination.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R03](#lld-sbx-a01-000770r03). Qualifies each distinct position and the meaning of its named dimensions.

## Contents

1. Bind the independent reading basis.
2. Establish the visible matrix.
3. Reconcile physical and economic uniqueness.
4. Interpret amounts and qualify the result.

## 1. Select the basis before values

### LLD-SBX-A01-000770#I01

**FIXED.** The supplied report reader qualifies a specific interpretation. The file adapter establishes which material was inspected. The supplier or an expressly authorized caller can supply a definition within its own scope. A caller's interpretation cannot be attributed to the publisher without supporting evidence.

### LLD-SBX-A01-000770#R01

Freeze the [identified original](07-LLD-SBX-A01-000750-Retail-supply.md#lld-sbx-a01-000750r03), actual format, family, source assignment, applicable workbook edition, required [parts and controls](../07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r01), inspected features, hidden areas, missing material and losses. Select exactly the commissioned basis per table and any workbook-wide constraints.

| Basis | Necessary evidence |
| --- | --- |
| Self-describing matrix | The workbook passes the complete bounded examination in R02 |
| Instructions for this original | Exact material matches, locations, business roles, scope, shapes and every stated condition hold |
| Previously reviewed set | Actual membership and review, ordered sheets, extents, reference cells and applicable reading rules agree |

Check the required type, value and formula at each reference cell. A numeric 1 displayed as 01 can fail an expected text `01`. A same-shape replacement does not inherit review. Failure on the specified basis returns its own finding. A different basis needs a separate accepted choice.

## 2. Establish self-description

### LLD-SBX-A01-000770#R02

Bound inspected sheets, allocated and examined cells, heading search, rows, columns, generated positions, memory and elapsed work. Compare intended coverage with actual extent. Account for all sheets before asserting a workbook-wide property. A boundary reached without sufficient evidence leaves an unresolved remainder. A positive contradiction survives an incomplete search.

For this basis examine each populated sheet as follows.

1. Require one visible matrix. Reject a hidden populated sheet, unexplained populated tab, displaced content, unexplained note or mixed measure. Require one matching title and one unambiguous supported monetary unit above the header.
2. Determine all header and body boundaries consistent with that evidence. Require one interpretation. The first subject is region for the five regional families and bank otherwise. All further adjacent axes need distinct applicable meanings. Reject a conflicting population or product label.
3. Assign one unique real date to each stock column or an ordered inclusive interval to each flow column. An equal end date cannot resolve two different beginnings. Match the measure and period convention as well as the heading.
4. Require complete body labels, unique row combinations and at least one populated amount position per row. Reject formulas in the amount area. A solitary dash can constitute an occupied position. Require at least one actual reported number in the workbook.

A proved empty sheet contributes no matrix. A sheet that could not be inspected is not proved empty. Increasing an inspection limit can resolve an unknown extent. It cannot remove a contradiction already found.

## 3. Check two keys

### LLD-SBX-A01-000770#R03

For each assigned position preserve the exact original, sheet occurrence, row and column. Within this reading reject a second assignment of that physical position. Independently form the economic key of measure, subject kind and identity, complete period, frequency, perimeter and all other named dimensions with their typed values. Compare names and values in canonical dimension order, retaining the actual header order for evidence. Reject a duplicate axis name before constructing a map.

A second physical position for the same economic key is a collision. A new display unit, equal number or reordered pair of axes cannot distinguish the observations. Require independently established different roles, revision or population before treating them separately. Keep both origins for reassessment. Bound the key sets by generated positions. An interrupted scan cannot establish global uniqueness.

## 4. Interpret the evidence

### LLD-SBX-A01-000770#R04

Preserve the exact token or stored value, sign, convention, finite positive multiplier, currency and available precision. Require an unambiguous valid finite number for monetary arithmetic. Under a decimal-comma convention `1,250` can be 1.25. With a grouping comma it can be 1,250 whole units. Without evidence hold the value. Preserve reported zero, blank, dash, explicit withholding, inapplicability and unresolved reason separately.

**BOUNDED_OPEN.** Under an explicit basis permitting formulas, distinguish the expression, stored result, presentation and independently authorized [recalculation evidence](../07-Delivery-and-reader-evidence/23-LLD-SBX-A01-000530-Editable-return.md#lld-sbx-a01-000530r03). Require any prescribed saved answer and establish whether it still applies. Never upgrade a stale result to a current amount on equal display. For an optional reader check the [exact service return](../07-Delivery-and-reader-evidence/65-LLD-SBX-A01-000740-Service-at-invocation.md#lld-sbx-a01-000740r03).

Return the supported extent, controls passed, unresolved uses and attributable positions. Preserve parent evidence for any reusable extract. On a changed binding heading, note, original, interpretation or control recheck all dependent positions before reuse. An explicitly understood withheld table can be fully accounted for with no numerical result.

### LLD-SBX-A01-000770#V01

A sheet of dashes alone fails the number requirement. A separately valid row containing zero meets that test without assigning a value to the dashes. Add a hidden populated note sheet. The simple basis fails even if the first sheet remains identical.

### LLD-SBX-A01-000770#V02

The first reading binds a bank's housing issuance to April through June. A second sheet reverses bank and product in its dimension description and gives the same amount in thousands. The economic key collides if both mean the same observation. Change only the start to January. The two intervals are now distinct and an end-date-only selection is ambiguous.
