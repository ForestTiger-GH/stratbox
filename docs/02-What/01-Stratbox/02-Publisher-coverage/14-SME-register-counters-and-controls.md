# SME register counters and controls

**A request for corporate microenterprises has one target count.** The evidence needed to check it can include three more legal-entity counts or a wider set covering both classes. Identify which check the table supports before relying on a subtotal.

**Target definition SM-1.** This proposed Stratbox definition covers one dated Federal Tax Service (FNS) register of small and medium enterprises. The unit is a registered subject. Employment, entries, exits, all legal entities and loan balances have separate populations.

## Contents

1. Choose a class and size.
2. Establish the source row.
3. Identify the arithmetic check.
4. Tell a control result from a complete answer.

## 1. Choose a class and size

**SM-01 · Member identity.** Select the registered SME concept by entity class and size independently. Support Russian and English discovery under [FS-01 through FS-04](../04-Data-identity-and-reuse/05-Finding-and-fixing-a-series.md). For example, corporate microenterprises selects M04. A search for micro alone can also find M07 and M10. Keep the nine published roles and three calculation choices distinct. The shorter spelling in the last column identifies the same published field in a compact extract.

| Member | Entity class | Size | Publisher field | Short name |
| --- | --- | --- | --- | --- |
| M01 | Both | All | cnt_total | total |
| M02 | Legal entities | All | cnt_ul_total | ul_total |
| M03 | Individual entrepreneurs | All | cnt_ip_total | ip_total |
| M04 | Legal entities | Micro | cnt_ul_micro | ul_micro |
| M05 | Legal entities | Small | cnt_ul_mini | ul_small |
| M06 | Legal entities | Medium | cnt_ul_normal | ul_medium |
| M07 | Individual entrepreneurs | Micro | cnt_ip_micro | ip_micro |
| M08 | Individual entrepreneurs | Small | cnt_ip_mini | ip_small |
| M09 | Individual entrepreneurs | Medium | cnt_ip_normal | ip_medium |
| M10 | Both | Micro | Calculated under [SC-02](../01-Statistical-objects/12-Register-subtotals-changes-and-shares.md) | — |
| M11 | Both | Small | Calculated under SC-02 | — |
| M12 | Both | Medium | Calculated under SC-02 | — |

The field fragment `mini` means small and `normal` means medium here. The three sizes are disjoint within each class. M02 counts only legal entities in the SME register. It cannot replace [all non-ceased entities in YR-01](13-Form-1-YUR-and-legal-kinds.md).

## 2. Establish the source row

**SM-02 · Snapshot.** Require the [chosen issue](12-Federal-Tax-Service-publications.md) to agree with the date on every source row. The reference response uses `stat_date` with day, month and year followed by midnight. It describes one dated population. It gives no evidence that the publisher made the material available at midnight. A mixed-date or empty response cannot qualify as one snapshot.

**SM-03 · Geography.** Establish the integer level in `cnt_level`. Level 0 is a constituent territory with a text `ssrf` code of one to three decimal digits. Level 1 denotes a federal district and level 2 the country, each identified by its published label at that level. Preserve leading zeros. Use the supplied nonempty `cnt_name` in preference to `name`, retain both when supplied and expose a difference. Require a usable label and a unique native identity per level. A conflicting identifier or a repeated subject at the same level requires resolution. Keep [territorial interpretation](../04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md) separate from native recognition.

**SM-04 · Count evidence.** For every requested and supporting field identify the source row, field, literal, applicable edition and status. Require exact nonnegative integers at scale one. For the reference JSON accept an integer in the range 0 through 999999999999999999 or its canonical unsigned decimal string, including the single digit zero. Reject Boolean, fractional, signed string and padded count forms. The text rule for geographic codes is different. Preserve unknown fields as findings outside the admitted measures.

| Evidence | Status and effect |
| --- | --- |
| Exact zero | Reported, participates in arithmetic. |
| No key | Absent. Check the source scope before calling it a structural omission. |
| Null or empty count | Missing. Preserve the distinction from a key that never existed. |
| A dash, ellipsis or letter x used as a protection mark in this response | Withheld. Preserve the restriction across projections. |
| Key present but deliberately excluded | Outside the numerical selection. Its presence still matters to a claim of omission. |
| Invalid count token | Failed reading. Keep separate from a reported gap. |

## 3. Identify the arithmetic check

**SM-05 · Identities.** For each geography, date, edition and perimeter, expose the applicable exact checks, supporting operands and pass, conflict or unavailable state. Direct verification requires reported figures in every position of the relevant equality.

| Check | Equality | Question |
| --- | --- | --- |
| Q1 | M02 = M04 + M05 + M06 | Does the reported legal subtotal agree with its three sizes? |
| Q2 | M03 = M07 + M08 + M09 | Does the entrepreneur subtotal agree with its three sizes? |
| Q3 | M01 = M02 + M03 | Do the two reported class totals support the grand total? |
| Q4 | M01 = M04 + M05 + M06 + M07 + M08 + M09 | Do all six reported sizes support it directly? |

**SM-06 · Requested scope.** Identify the evidence profile and mandatory controls before accepting the result. For a standard full-response selection require Q1 when selecting any reported legal-class member, Q2 for any reported entrepreneur-class member, Q4 for M01 and Q3 when all three totals are requested. For the declared seven-field regional scope use Q4, including for a narrower output from that scope. A request for additional checks preserves those obligations even if the table cannot meet them. Validate the applicable controls and expose supported conflicts already known. Do not silently downgrade a wider request to the seven-field scope.

A full-response M04 alone needs M02, M05 and M06 as supporting values. A seven-field [R4 selection](../04-Data-identity-and-reuse/08-Register-profiles-and-reuse.md) may instead show the same M04 with Q4. A user requiring Q1 needs the published M02 as well. If the seven roles are requested without choosing the reduced profile, keep the full-response obligations. A seven-column answer can require more than seven inputs. A check can cover more fields than appear in the answer.

## 4. Tell a control result from a complete answer

**SM-07 · Conflicts.** A failed required equality blocks an unqualified answer for its affected scope. Preserve the actual and expected numbers and the conflicting evidence. A diagnostic candidate cannot repair a contradictory publication. If the class figures are reconstructed, Q3 remains unverified from reported totals even when Q4 succeeds. Preserve an unverified check separately from a failed equality.

Suppose M01 is 20. Both classes have ten members. Legal sizes are 6, 3, 1 and entrepreneur sizes are 5, 4, 1. All four checks pass. Replace the legal subtotal by 11 and only Q2 and Q4 survive. Alternatively, starting with ten, move one legal microenterprise to small. All checks still pass and M04 falls to five. A balanced table alone cannot certify the size assignment.

**SM-08 · Coverage.** Compare expected levels, territories and fields to the actual combinations. One reported territory at level zero cannot establish a second. A passed equality in one territory cannot fill a gap elsewhere. Show the difference between complete selected values, satisfied controls and the broader publication or [book coverage](../05-Product-and-release-obligations/04-Register-comparisons-and-monthly-books.md). A qualified subset can travel subject to [SC-05](../01-Statistical-objects/12-Register-subtotals-changes-and-shares.md).
