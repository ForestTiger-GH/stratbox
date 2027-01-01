# Budget balances and release comparisons

Revenue of 10.1 and expenditure of 11.0 imply a deficit of 0.9. The source reports a balance of −1.0. The reader needs both the signed difference and a judgment about precision. Changing the published balance to −0.9 would destroy the evidence for that judgment.

**Target definition BC-1.** This proposed Stratbox definition covers execution controls and comparisons of [Minfin budget lines](../02-Publisher-coverage/16-Budget-execution-lines-and-history.md). Figures in the examples are invented and in billion RUB. An arithmetic result is conditional on the selected evidence.

## Contents

1. Check the reported balance and interpret a discrepancy.
2. Keep the original reading separate from its display.
3. Compare two frequencies over a defined population.
4. Decide what a discrepancy permits.

## 1. Three numbers for one interval

**BC-01 · Exact question.** A direct or application caller can request a signed control for one or more periods. For each require one reported revenue R on line 1, expenditure E on line 2 and signed balance B on line 3 from the same selected source edition, perimeter, frequency, definition and actual interval. Require comparable RUB scale and the original statuses. Treat a repeated unresolved coordinate as a conflict. Keep the reported balance, implied R − E and residual B − (R − E) distinct. A positive residual means the reported balance exceeds the implied one.

**BC-02 · Supported precision.** Preserve reported decimal values exactly through conversion and subtraction. For each operand identify exact precision, rounding to a known nearest step or unknown precision. A claimed positive step must fit the reported grid. For the residual, add the three absolute error limits, each zero for an exact operand and half its step for a rounded one. Use the resulting inclusive bound only where all three limits are supported. A different rounding rule requires its own established limits.

| Evidence | Answer |
| --- | --- |
| Missing, withheld or unreadable operand | Untestable. Identify the affected role within disclosure rights. |
| Incompatible interval, scale, definition or stated precision | Conflicting evidence. No qualified identity check. |
| Zero residual on comparable numbers | Exact agreement of the representatives. Retain any uncertainty in the inputs. |
| Nonzero residual and a missing limit | State the residual with unknown precision judgment. |
| Nonzero magnitude within the bound | Within the rounding envelope. Exact consistency remains unproved. |
| Magnitude above the bound | Inconsistent with the proposed identity and these limits. |

When more than one problem is visible, retain the conflicts and the untested scope. With all three nearest steps at 0.1, the bound is 0.15. The opening example has residual −0.1, inside it. A balance of −1.1 instead gives −0.2, outside it. With exact inputs even −0.1 is a discrepancy beyond the zero bound. A compatible envelope neither proves how ties were resolved nor identifies the cell to correct.

## 2. What the display can hide

**BC-03 · Separate controls.** Distinguish the originals available for reading, the issuer's displayed figures and a newly rounded preview. Identify the actual evidence for each, including whether the figures came from stored formula results. If only displayed figures survive, qualify only that reading. A missing formula result is unavailable. A local calculation cannot create a reported value. A fixed alert threshold may be shown separately. It supplies no evidence of the original rounding step.

**BC-04 · Reference preview.** When a common preview in tenths of a billion is requested, round each amount once to the nearest tenth with ties to an even final digit and then compare. Expose both the preview rule and the original result. A reader asking for issuer formatting needs the issuer's display evidence. An absent observation stays absent at every precision.

For R = 0.15, E = 0.17 and B = 0.14 the original residual is +0.16. The preview reads 0.2, 0.2 and 0.1 with residual +0.1. The two results would fall on opposite sides of a fixed 0.15 alert. Rounding just the residual would give +0.2 and answer a different question.

## 3. A comparison needs a denominator

**BC-05 · Comparable pairs.** The caller chooses both [releases](../02-Publisher-coverage/15-Ministry-of-Finance-publications.md), the measures, perimeters, actual intervals, revision convention, representation, dates and intended evidence boundary. Support these reported comparisons on matching definitions.

| Left | Right | Common interval |
| --- | --- | --- |
| Monthly close in March, June, September or December | Corresponding quarterly close | 1 January through the same quarter end |
| December cumulative | Annual issue | Full calendar year |
| Fourth-quarter cumulative | Annual issue | Full calendar year |

A later revision can be compared explicitly with an earlier one. Identify the difference as a release comparison. Equality does not turn a cumulative report into an independently published annual observation. Neither a July value resembling Q2 nor a single quarter [increment](14-Budget-increments-changes-and-ratios.md) fits the June cumulative comparison.

**BC-06 · Coverage.** Establish the expected set before matching. Account separately for exclusions, absence on the left, right or both, unresolved competition, unusable evidence, noncomparable pairs and the comparable population. Count every requested pair once in the coverage totals. Preserve all reasons on a multiply affected pair. Within comparable pairs state exact matches and differences, direction as left less right, precision and the rule used. Two rounded endpoints at step 0.1 give at most 0.1 combined rounding error under the stated model. Even an inside difference remains a difference in the reports.

At one year end, three perimeters and three headlines give nine pairs for December versus annual. Losing a balance on both sides leaves eight. All eight can agree. The missing pair still prevents a nine-pair conclusion. A second comparison against Q4 adds a separate set of pairs that can reuse some of the same annual observations. Report the two denominators.

## 4. Consequences for use

**BC-07 · Scope of a finding.** An authorized reader may inspect a discrepancy in the reported figures. Show its date, occurrence, affected measure set, exact signed evidence and limits. Withhold an unqualified claim of reconciliation and any result that depends on that claim. An independently justified comparison of one reported series can remain available with the relevant warning. A correct balance cannot establish the date, completeness of detail, correctness of each component or continuity of an earlier subtotal.

**BC-08 · Disclosure and correction.** Apply [AR-03 through AR-07](../03-Operation-contracts/01-Analytical-requests-and-result-scope.md) and [IS-06 through IS-08](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md) to the answer and every [released view](../05-Product-and-release-obligations/05-Fiscal-overviews-and-national-tables.md). Suppress forbidden disclosures, including residuals, totals or combinations that reveal a withheld operand. An untestable triple supplies no authority to solve for that operand. A changed input reopens its control, paired comparisons and dependent uses even when the new balance equals the old one. A finding grants no permission to overwrite the source or send a replacement.
