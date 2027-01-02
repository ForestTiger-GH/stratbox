# Reconciling budget balances and releases

**Keep the signed discrepancy.** A balance can be inside an allowance and still differ from the implied figure. A comparison can contain no differences because there was nothing eligible to compare.

**Target Stratbox procedure.** For controls on [budget execution figures](../03-Interpretation-and-alignment/14-Matching-budget-execution-lines.md) in billion RUB. It covers the reported amounts, a requested preview and comparisons of two publication frequencies.

## Contents

1. Reconcile one reported triple.
2. Distinguish precision from an alert.
3. Compare two frequencies.
4. Decide which uses survive.

## 1. What is the discrepancy?

**A1 · Select the reported operands under [BC-01](../../../02-What/01-Stratbox/01-Statistical-objects/13-Budget-balances-and-release-comparisons.md#1-three-numbers-for-one-interval).** For each requested period require unique reported revenue R on 1, expenditure E on 2 and signed balance B on 3. Match actual interval, perimeter, definition, source edition, frequency and scale. Resolve duplicate claims. Keep the statuses. Report an untestable triple for a missing, withheld or unreadable term. Preserve any independent conflicts too.

Convert exact decimal amounts to a common scale. Calculate implied balance R − E, then residual B − (R − E). A positive residual means a higher reported balance. For R = 10.1, E = 11.0 and B = −1.0, keep B alongside the implied −0.9 and residual −0.1.

**A2 · Test the error model for [BC-02](../../../02-What/01-Stratbox/01-Statistical-objects/13-Budget-balances-and-release-comparisons.md#1-three-numbers-for-one-interval).** An exact term contributes zero. For a known positive nearest step require a value on that grid, then use half the step. Other rounding rules require their own established limits. Reject a conflicting grid. Add the absolute limits for all three terms. One unknown leaves the precision judgment open.

At three steps of 0.1 the bound is 0.15. The first example falls inside. Changing B to −1.1 makes the residual −0.2, outside. With exact inputs both fail. Zero residual establishes equality of the representatives. Retain their uncertainty. At an included bound check the actual rounding rule before claiming that underlying values can agree.

## 2. Why did the warning disappear?

**A3 · Identify the representation under [BC-03](../../../02-What/01-Stratbox/01-Statistical-objects/13-Budget-balances-and-release-comparisons.md#2-what-the-display-can-hide).** Test native values, evidenced issuer display and new preview separately. A surviving formula result can support the stored reading. A missing result stays unavailable. Local recalculation cannot supply an issuer observation. Label a fixed warning threshold independently of the actual precision.

For [BC-04](../../../02-What/01-Stratbox/01-Statistical-objects/13-Budget-balances-and-release-comparisons.md#2-what-the-display-can-hide) round each input to tenths once, nearest with an even last digit at a tie. Work with absolute magnitudes and restore signs. Recalculate both differences. With 0.15, 0.17 and 0.14 the original residual is +0.16. The preview gives 0.2, 0.2 and 0.1, hence +0.1. Rounding just the residual gives +0.2. At an alert above 0.15 only the original crosses among the two prescribed comparisons.

## 3. Which pairs were tested?

**A4 · Name left and right releases and the intended comparison population under [BC-05](../../../02-What/01-Stratbox/01-Statistical-objects/13-Budget-balances-and-release-comparisons.md#3-a-comparison-needs-a-denominator).** Fix the evidence cutoff, occurrences, revision convention, perimeter, definition, representation and actual window. For cumulative March, June, September and December compare with corresponding quarter closes. For a calendar year compare December or the fourth cumulative quarter with the annual issue. Label different revisions. Exclude July against June and a three-month increment against a six-month cumulative.

Apply [BC-06](../../../02-What/01-Stratbox/01-Statistical-objects/13-Budget-balances-and-release-comparisons.md#3-a-comparison-needs-a-denominator) before intersecting available cells. Give each requested pair one coverage disposition while retaining all reasons. Identify exclusions, either or both sides missing, unresolved competition, unusable evidence, noncomparability and actual comparisons. Count agreements and differences within the last group. Report left less right. Two nearest steps of 0.1 allow a combined 0.1 and still leave a nonzero difference visible.

For three perimeters and three headlines expect nine December versus annual comparisons. Losing one balance on both sides leaves eight. For Q4 versus annual start a second nine-pair count. Reuse an annual observation with both pair identities intact.

## 4. What is affected?

**A5 · Isolate the finding under [BC-07](../../../02-What/01-Stratbox/01-Statistical-objects/13-Budget-balances-and-release-comparisons.md#4-consequences-for-use).** Identify occurrence, date, exact conflict and dependent claims. Refuse an unqualified reconciliation when unsupported. A separately justified series comparison may remain usable with a warning. A correct balance cannot establish the date or the continuity of the components.

Under [BC-08](../../../02-What/01-Stratbox/01-Statistical-objects/13-Budget-balances-and-release-comparisons.md#4-consequences-for-use) check residuals, totals, earlier releases and possible inferences before disclosure. Withhold a combination exposing a protected operand. Never solve for a withheld input as a reported fact. On change, [reopen the control and dependent uses](../07-Monitoring-and-recovery/11-Finding-the-uses-of-a-correction.md) even for equal revised balances. Correcting a released statement requires its own authority.

**FIXED.** The original triple, error model, presentation rule and paired population remain separately identifiable.

**BOUNDED_OPEN.** Compare qualified originals or a specified display on the same population. Test a lost last pair, an empty intersection and a shifted alert.
