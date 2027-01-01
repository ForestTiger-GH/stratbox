# Resolving territories and reporting rows

**Identify the place, its role in the measure and the population of this particular row.** A verified regional name can occur in two valid totals with different territorial boundaries.

**Target Stratbox procedure.** Apply while interpreting [records](02-Preparing-compact-records.md), integrating observations or checking a report. A successful name match can leave aggregation or comparison unresolved.

## Contents

1. Recover the native designation.
2. Select the applicable rule.
3. Identify the reporting perimeter.
4. Test coverage before adding.
5. Carry the assignment across dates and extracts.

## 1. Which place is meant?

**A1 · Read the native evidence.** For [TP-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md#1-from-a-label-to-a-subject) retain label, original code as text, code system, publisher, family, applicable date, table location and material qualifications. Keep leading zeros, administrative category and phrases excluding a territory. Establish whether the geography describes office location, business registration, residence of the borrower or another role. A spelling simplification belongs to candidate search. Preserve the authoritative text.

## 2. Does the proposed match apply?

**A2 · Resolve within scope.** Under [TP-02](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md#1-from-a-label-to-a-subject) generate candidate subjects from the original code and name, then test the evidence for each. Moscow city and Moscow Oblast remain distinct. “Altai” alone can leave a republic and a territory in contention. For [TP-03](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md#1-from-a-label-to-a-subject) identify the rule, authority, effective dates, source context and reference edition. An exercise using a supplied correspondence cannot promote that rule into a shared reference.

| Evidence | Decision |
| --- | --- |
| Supported unique name or verified alias in context | Confirm the subject. Continue to the row perimeter |
| Missing label, valid scoped code | Use the code only if its system, source and period suffice |
| Several eligible subjects | Retain alternatives and seek the missing distinction |
| Missing date or required field role | Hold the restricted match. Report the missing condition |
| Name contradicts code | Keep the disputed material and seek authoritative resolution |

Neither row order nor the number expected by an analyst settles the conflict. A current mapping needs evidence of historical applicability before being used for an earlier issue.

## 3. What does the row include?

**A3 · Establish the perimeter.** Under [TP-04](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md#2-a-territory-with-two-totals) identify country, district, constituent territory, inclusive parent, remainder after exclusions, component, other group or unassigned position from the actual source structure and notes. Preserve every legitimate role. The display hierarchy can guide the inquiry but cannot determine membership.

For Arkhangelsk Oblast check inclusion of the Nenets Autonomous Okrug. For Tyumen Oblast check the Khanty-Mansi and Yamalo-Nenets autonomous areas. Distinguish an inclusive row from the row excluding those areas and from the areas themselves. Reopen this question on another sheet, date, measure or publisher. A shorter display caption must still lead to the intended row.

## 4. Can these rows be added?

**A4 · Prove coverage.** For [TP-05](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md#3-proving-coverage) define the target population independently of available rows. Enumerate the units each proposed contributor covers. For an additive total verify exactly one contribution per required unit and none outside the target, allowing only justified exclusions. Report overlaps, gaps, unallocated observations and unidentified residuals. Preserve any independently published total.

Suppose a parent has 40 sites, the remainder 23 and its two disjoint components 12 and 5. The reconstruction gives 40. Summing all four rows gives 80. If the publisher reports 41, retain the two results and flag a difference of one. Recheck coverage, interpretation and source values. The difference cannot locate a missing site. If the last component is suppressed, a reader with the reported 40, 23 and 12 could recover 5. Check disclosure before releasing that combination.

## 5. Is the comparison still valid after a change?

**A5 · Reconcile the two populations.** For [TP-06](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md#4-joining-and-comparing) compare geography, attribution role, classification, native dates and perimeters on both sides. A name change can preserve membership. After a split, merger or transfer establish an exact common reconstruction or identify the mismatch. A weighted allocation gives an estimate with its own assumptions. Unknown allocation blocks an exact constant-area comparison. A published difference on changing areas can still have a narrower meaning.

A count by servicing region and a count by residence may both be correct. They cannot automatically supply each other's role in a [joined observation](04-Matching-statistical-operands.md).

**A6 · Preserve the assignment.** For [TP-07](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md#5-handover-and-correction) carry the confirmed interpretation with the original row through shortening, filtering, sorting and export. Reconcile all rejected, repeated, ambiguous and missing positions. Reopen two rows with the same displayed name after reordering. If the recipient cannot recover which one excluded a component, limit use to the evidence still available. Route a changed mapping to [review of affected claims](../07-Monitoring-and-recovery/11-Finding-the-uses-of-a-correction.md) even where every displayed number survives.

**FIXED.** An identified place alone cannot establish inclusion of another territory. Selecting a parent total and all its parts must fail a disjoint-sum request.

**BOUNDED_OPEN.** The analyst may use a documented native perimeter or a supported constant-area reconstruction when the question allows it. Vary only the date of the mapping. A change of coverage must remain visible.
