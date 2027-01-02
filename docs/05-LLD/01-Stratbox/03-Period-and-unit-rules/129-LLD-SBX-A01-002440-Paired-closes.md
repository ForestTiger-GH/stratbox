# LLD-SBX-A01-002440 · Which closes form a pair

**A common end date can hide two different investment periods.** This proposed [schedule decision](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md#1-what-defines-a-pair) constructs [the endpoints of each expected pair](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/29-Pairing-dates-and-return-intervals.md) before reading quotes or suppressing missing values.

[Direct dependencies](130-Paired-closes-dependencies.md#lld-sbx-a01-002440) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01) · [R02](#lld-sbx-a01-002440r02). Resolves the expected intervals and both ends of a proposed pair.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002440r01). Checks the role of each observation and the alignment basis.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R03](#lld-sbx-a01-002440r03). Supplies a qualifying interval calculation where aggregation is required.

## Contents

1. Define both clocks.
2. Build the intended pairs.
3. Test against the actual closes.
4. Move a scheduled closure.

## 1. Define both clocks

### LLD-SBX-A01-002440#I01

**FIXED.** The pair owner first resolves the target calendar and the relationship between observations. The same schedule governs positive and negative outcomes. An absent record cannot change which calendar was commissioned.

### LLD-SBX-A01-002440#R01

Freeze both series, frequency, financial or economic role, interval boundary convention, market, time zone and calendar edition with exceptional closures, local session identifiers, close definition and rule for early or delayed closes. Identify any distinct comparison timezone and the intended alignment. Resolve each relevant local instant to an absolute time with the applicable offset and disambiguation on repeated times. A nonexistent local time, ambiguous offset or unresolved exception stays open unless the schedule explicitly resolves it.

Generate the finite expected target dates, needed earlier bounds and candidate intervals. Map each position to an eligible instant, a flow over an interval, an interval change or a reporting label. Keep the actual time and label distinct. A time tolerance, if commissioned, must specify direction, equality, selection among multiple eligible observations and age limit. A tolerated offset cannot prove simultaneity.

## 2. Build the intended pairs

### LLD-SBX-A01-002440#R02

For a session comparison establish the two calendars separately and then the intended joint relation. At a given eligible end apply the selected construction.

| Question | Required earlier point |
| --- | --- |
| Single session on each side | The immediately preceding scheduled close on each side, with the two starts and the two ends corresponding under the rule |
| Consecutive common scheduled closes | The preceding member of the intersection of corresponding scheduled closes |
| Consecutive observed common closes | The preceding qualified observed common close with any skipped scheduled positions disclosed |

For the third rule retain the scheduled roster and require sufficient evidence of every intervening qualification. A failed read is no proof that an intermediate close did not exist. Repeated matches require an explicit resolution. Reject a purported single session containing two sessions on either side.

## 3. Test against the actual closes

### LLD-SBX-A01-002440#R03

Resolve [actual closes](05-LLD-SBX-A01-001550-Close-evidence.md#lld-sbx-a01-001550r01) on each schedule at the requested information boundary. For monthly amounts entering a quarterly flow verify three distinct complete months on compatible terms before summation. A copied quarterly amount in each of three months supplies one measurement and cannot stand for three monthly flows. For mixed frequency require the intended alignment, weighting and information basis separately.

Check cardinality, actual times, duration, observed sessions and economic roles for each proposed pair. Return intended and actual intervals, applicable exceptions and unmet conditions. Mark earlier or later access through the separate information decision. A valid difference of successive observed points cannot fill a failed scheduled comparison.

### LLD-SBX-A01-002440#R04

**BOUNDED_OPEN.** The analyst chooses the schedule before examining the outcome. Enumeration or ordered intersection must produce the same roster including the preceding base beyond the view. Bound calendar expansion, lookback, matches per role and evidence size. An unresolved segment retains its expected place. After a schedule correction rebuild adjacent intervals and every dependent transformation.

## 4. Move a scheduled closure

### LLD-SBX-A01-002440#V01

For closes 100 on Monday and 104 on Wednesday after a scheduled Tuesday closure, the other market at 200, 202, 206 trades all three days. Single-session returns of 4% and 100 × 4/202% have different starts. The joint scheduled interval gives 4% and 3%.

### LLD-SBX-A01-002440#V02

Now Tuesday was open in both markets and one quote was lost. The same Monday and Wednesday quotations cannot establish either of two joint scheduled changes. An observed-close comparison may span the missing day with a recorded gap. Two same-date closes four hours apart also fail an exact instant rule.
