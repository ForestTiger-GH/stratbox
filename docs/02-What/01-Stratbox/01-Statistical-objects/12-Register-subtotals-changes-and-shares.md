# Register subtotals, changes and shares

**A number may be uniquely determined and still be unavailable for use.** A reported total, an authorized sum and an inference about a protected value have different origins and permissions.

**Target definition SC-1.** These proposed Stratbox obligations govern class and size totals from the SME register, comparisons between register snapshots and disclosure of results. Counts are exact units. The examples describe fictitious populations.

## Contents

1. Choose a reported or calculated result.
2. Test the right to form the total.
3. Check what the recipient can infer.
4. Calculate change and a share.

## 1. Choose a reported or calculated result

**SC-01 · Requested origin.** A user can ask for a reported value, a permitted calculation or either in that order. Keep a verified published value as reported. When the request is strictly for the publisher's figure, absence stays visible. If a separate arithmetic check is requested on a reported total, return its comparison and evidence without issuing a second competing observation. Preserve conflicts under [SM-07](../02-Publisher-coverage/14-SME-register-counters-and-controls.md).

**SC-02 · Supported sums.** For the [SME register members](../02-Publisher-coverage/14-SME-register-counters-and-controls.md) the five explicit choices are as follows. Keep the requested output member, formula edition, ordered operand roles and each exact value and occurrence. Count each role once.

| Output | Required addition | Population |
| --- | --- | --- |
| M02 | M04 + M05 + M06 | All legal entities in the register |
| M03 | M07 + M08 + M09 | All individual entrepreneurs in the register |
| M10 | M04 + M07 | All microenterprises |
| M11 | M05 + M08 | All small enterprises |
| M12 | M06 + M09 | All medium enterprises |

Only the first two have a corresponding reported subtotal in this reference population. No calculation here supplies a missing M01, infers a component by subtraction or forms a national total by adding territories.

## 2. Test the right to form the total

**SC-03 · Eligible operands.** Require the same source occurrence and edition, native date, level, geographic identity and perimeter, compatible class and size definitions, identical units, disjoint and exhaustive membership for the target, directly reported operands and satisfied mandatory controls. Missing parents, duplicates, overlapping classes, a concealed operand, or evidence from competing editions defeat the affected sum. Preserve independent results that remain supported.

For M02 and M03 require the [R4 regional profile](../04-Data-identity-and-reuse/08-Register-profiles-and-reuse.md) with successful Q4 and evidence that both subtotal columns were structurally absent from that source scope. A narrower copy of a table containing either key cannot establish this. A present empty, withheld or deliberately unread class total blocks the omission argument. For M10 through M12 require the corresponding two originals and the controls for their actual profile. A missing unrelated field matters only if it defeats an applicable requirement.

**SC-04 · Result and reuse.** Return each admissible calculated count with its separate [RD evidence](../04-Data-identity-and-reuse/08-Register-profiles-and-reuse.md). Keep the original unchanged. If a request covers both published and computed results, separate them visibly by origin and applicable coverage. A demand for one homogeneous table cannot be met by silently mixing the two. A later correction to an operand or its eligibility reopens the dependent sum even when another change offsets it.

Suppose the two size triples are (6,3,1) and (5,4,1), and R4 reports 20. The eligible legal and entrepreneur totals are 10 each. The size totals are 11, 7 and 2. If the reported triples are instead (6,4,0) and (5,4,1), the legal total stays ten and the small total becomes eight. That last legal zero is a reported operand. Replacing it by a blank loses the evidence for the legal total and for the medium total. It also prevents the required seven-field check.

## 3. Check what the recipient can infer

**SC-05 · Joint disclosure.** Before releasing a reduced view, check whether the intended audience can recover a protected count from the proposed figures together with related information available to them under the applicable disclosure rule. Include margins, overlapping releases and previously issued results. A zero total can identify every constituent. Two individually acceptable extracts can reveal a withheld cell when combined. Restrict or withhold the affected release if it would disclose a protected value or if required assurance is unresolved. Preserve the reason for authorized review without revealing the protected content in the refusal.

For example, publishing a legal subtotal together with every legal size except one can identify the remaining size. Replacing its value with a dash leaves that information in the other cells. The same issue arises if a retained earlier extract supplies the subtotal. Apply the same restriction to a recalculation, explanation or handover under [FS-08](../04-Data-identity-and-reuse/05-Finding-and-fixing-a-series.md).

## 4. Calculate change and a share

**SC-06 · Net change.** For comparable stocks return closing count minus opening count, signed in whole units, with the two exact observations, definitions, classification, geographic bases, periods, selection rules and revisions. Require the requested endpoints, continuity of meaning and permitted use. No automatic carry-forward. A change from 100 to 104 gives +4. Four entries alone or eleven entries and seven exits give the same change. Gross movements remain unknown. [YR-02](../02-Publisher-coverage/13-Form-1-YUR-and-legal-kinds.md) limits proceedings and liquidation comparisons.

**SC-07 · Ratio and share.** Require compatible stock populations on the same native date, unit, classification and geographic perimeter. Identify the numerator and denominator and preserve the exact fraction. For the word *share*, require separate evidence of inclusion and a numerator no larger than the denominator. A denominator of zero leaves the ratio undefined even for zero over zero. A missing or disputed input leaves the answer unsupported. A common monthly heading alone cannot supply the same date.

**SC-08 · Display precision.** Return the unrounded fraction for further use. For the reference percentage multiply by 100 and round once to two decimal places, nearest with exact ties to an even final digit. For example, 1 of 32 gives 3.125%, displayed as 3.12%. Three of 32 gives 9.375%, displayed as 9.38%. Identify the unit explicitly. Keep exact counts recoverable even where a spreadsheet would lose integer digits.
