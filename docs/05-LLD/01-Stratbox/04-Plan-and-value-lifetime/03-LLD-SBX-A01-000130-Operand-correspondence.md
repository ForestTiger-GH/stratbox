# LLD-SBX-A01-000130 · Matching operands in time and scope

**Build the expected positions before searching for compatible operands.** A repeat of the same denominator must not double a numerator. A later observation cannot win an earlier-only match by being closer.

This proposed decision applies the [operand requirements](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/21-Matching-observations-across-sources.md#1-which-roles-need-counterparts) and [matching procedure](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/04-Matching-statistical-operands.md) to records and integrated editions. It returns an explicit correspondence with rejected alternatives and unresolved positions.

[Direct dependencies](04-Operand-correspondence-dependencies.md#lld-sbx-a01-000130) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-000130r03). Selects corresponding operands under time, eligibility and multiplicity constraints for each required role.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R01](#lld-sbx-a01-000130r01). Fixes row dimensions and reference identity before matching.

## Contents

1. Fix the role and membership of each position.
2. Select in time and resolve multiplicity.
3. Distinguish shared evidence from allocation.
4. Check reversal, loss and repeatability.

## 1. Define the expected relation

### LLD-SBX-A01-000130#I01

**FIXED.** The statistical position owner decides whether evidence matches a role. A later calculation cannot make an earlier join valid by producing a plausible number. Retain the output identity, required role, source occurrence and coordinate together. A lost or ambiguous binding suspends the dependent use.

### LLD-SBX-A01-000130#R01

Freeze the output roster independently of available rows. For each role specify measure, type of quantity, scale, unit and currency, authorized use, population, dated territorial perimeter and role, classification, target date or interval, release choice, multiplicity, controls and admissible substitutions. Bind a blank category to an unknown state unless a valid definition establishes its meaning. An explicit total is a separate position.

For two dated populations distinguish continuing members, union, current membership and a separately named fixed set. Given verified sets A, B and B, C respectively, only B continues and A, B, C form the union. Unobserved membership leaves entry or exit unproved. Require the [dated correspondence](../02-Source-methods/03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r04) after a split or change of role.

## 2. Eliminate ineligible candidates

### LLD-SBX-A01-000130#R02

Check actual observation time and independent [information eligibility](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02) for each selected occurrence, mapping, rule and control. Preserve the native instant or interval. First resolve compatible meaning, common units and coverage. Then apply the requested temporal relation.

| Relation | Test before choosing |
| --- | --- |
| Common instant or interval | Actual instants equal, or both endpoints and their inclusion rules agree |
| Exact lag | Shift by the specified units and calendar with an explicit end-of-month rule, then compare actual coverage |
| Fixed benchmark | Require the named benchmark period and keep its date distinct in the answer |
| Last eligible | Exclude future candidates. Check maximum age in the declared calendar or elapsed unit and the equality rule. Choose the latest eligible time. |

A tie at a time requires the stated issue precedence. Hold a rival whose unresolved eligibility could displace the choice. Never silently mix vintages. A later reconstruction under a different information boundary is a new selection.

### LLD-SBX-A01-000130#R03

For each output and role group by qualified observation identity including version and perimeter. Remove duplicate transport occurrences from arithmetic only after demonstrating they support the same assertion, retaining their evidence. Keep corroborating sources, rival values and required distinct contributors separate. Check the exact cardinality after resolution. Preserve missing, excluded, disputed, withheld, newly introduced and unresolved positions explicitly. No cross-product of equally named rows is a valid allocation rule. Hold a protected combination if another visible amount would reveal the restricted one.

**BOUNDED_OPEN.** The analyst can preselect or evaluate in the join under the same frozen inputs and decision rules. Each path must recover identical assignments, reasons and remainder. An indexed sort over n candidates and m requests costs O((n + m) log(n + m + 2)) key comparisons plus the actual eligible-group inspections. Test the candidate expansion bound before visiting large groups. At exhaustion report unresolved groups, without promoting a partial maximum.

## 3. Account for shared values

### LLD-SBX-A01-000130#R04

A common benchmark may appear in several comparisons. Count it once for a contribution to its own aggregate. To allocate, bind authorized weights, target population, overlap rules, allocation date, rounding, residue destination and conservation law. Use exact quantities in common units. Multiply each amount by its approved weight. Subtract the sum of assignments from the original amount. Keep the residual explicit. A required full allocation fails on an unresolved residual, unauthorized overlap or incompatible weights. Rounding requires a second conservation check with the prescribed residue treatment. No automatic renormalization is allowed.

Return each assigned role with qualification, original coordinate, version, comparison rule and unresolved extent. A repeat after interruption must preserve the roster and rights or rematch the affected groups. Sorting by amount must not separate an observation from its support. Reopen whenever a population, rule, tie or availability record changes.

## 4. Distinguishing checks

### LLD-SBX-A01-000130#V01

At 30 June, an earlier reading up to three calendar days old inclusive allows 27 June but excludes 26 June and 1 July. A June value first usable on 12 July fails an 11 July information boundary regardless of measurement age. Change only the tie rule or availability and check which earlier alternatives remain.

### LLD-SBX-A01-000130#V02

Match 60 and 40 to a common denominator received twice. Expect a combined numerator of 100. A raw many-to-many sum gives 200. Allocate a separate 100 with weights 0.6 and 0.3. Preserve 60, 30 and residual 10. Normalizing the weights changes the requested quantities. Swap the evidence of two equal amounts and require the reverse correspondence test to fail.
