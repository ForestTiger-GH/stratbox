# Reading direct indicators and signed adjustments

**Use the published total for a direct indicator.** A separate adjustment is a different result with its own fields, time basis and sign rule.

**Target Stratbox procedure.** For 106 direct positions under RI-1 on forms 135, 805 and 802 and the defined adjustment pairs on 134 and 803. This procedure gives no compliance assessment.

## Contents

1. Identify a percentage position.
2. Follow the group balance hierarchy.
3. Locate a supported adjustment pair.
4. Calculate the signed adjustment.
5. Explain what remains open.

## 1. Which actual percentage?

**A1 · Match the full position.** For [RI-01](../../../02-What/01-Stratbox/01-Statistical-objects/07-Reported-form-indicators-and-adjustments.md#1-actual-percentages) require the [subject type and registration](../01-Discovery-and-preparation/23-Selecting-reporting-forms-banks-and-groups.md), form, occurrence, source revision, dataset, code and measure. Preserve the actual reporting day, basis, source evidence, original status and value. Distinguish a missing position, an empty field and a reported zero.

Use the [RI-02](../../../02-What/01-Stratbox/01-Statistical-objects/07-Reported-form-indicators-and-adjustments.md#1-actual-percentages) code sets. For 135 require one actual percentage at the bank's section 3 position. For 805 select the actual bank or group. Verify all thirteen or seven positions respectively for a complete set. Keep the actual field and any case, space and reviewed Cyrillic H normalization. Accept H20.2 and H20.4 as equivalents of H20_2 and H20_4 respectively under this reading. Resolve competing assignments. A code belonging to another form cannot fill a gap.

Read 11.45 as 11.45 percent on this basis. A later 11.95 percent gives +0.50 percentage points only after checking comparable definitions. A name match alone cannot establish that condition.

## 2. Which group balance?

**A2 · Read the statement line.** For [RI-03](../../../02-What/01-Stratbox/01-Statistical-objects/07-Reported-form-indicators-and-adjustments.md#2-group-balance-on-form-802) match REGN_GKO and STR on form 802. Use VSEGO at the reporting date in thousands of rubles. Keep KORR_P, KORR_M and KORR_GR separate. A reported 100 at STR 14 remains 100 even with a positive adjustment of 20. A missing optional adjustment leaves an independently supported total usable. A blank total remains open. A balance change cannot establish issuance.

Use the explicit [RI-04](../../../02-What/01-Stratbox/01-Statistical-objects/07-Reported-form-indicators-and-adjustments.md#2-group-balance-on-form-802) hierarchy to establish the 34 roots, 44 children and eight grandchildren. For each listed child check its named root. For a listed grandchild check the listed parent with the first two components, then the root. For example, 6.2.1 belongs to 6.2 under 6. Preserve exact parentage, meaning and order. The directory supplies no rule for inventing a missing descendant.

Check the five possible identical titles at 4.3, 5.4, 6.6, 15.7 and 16.7 against their distinct positions and valuation contexts. Keep all five. A disclosed part need not exhaust a parent. Read the total assets line independently of the visible descendants. A [workbook overview](../06-Edition-and-delivery/12-Producing-and-checking-a-bank-form-workbook.md) can intentionally omit them.

## 3. Which two fields form a pair?

**A3 · Use the form's own key.** Under [RI-05](../../../02-What/01-Stratbox/01-Statistical-objects/07-Reported-form-indicators-and-adjustments.md#3-limited-pairs) on form 134 choose the bank and reporting date, then a root from 104.2.2, 106.1.2, 111.1.2, 112.2.2, 203.2.2 or 207.1.2. Match C1 to U followed by the root and suffix .1 for positive and .2 for negative. For example, bind U104.2.2.1 and U104.2.2.2 to their respective C3 stock amounts. Require explicit measurement basis, unit and positive scale.

For [RI-06](../../../02-What/01-Stratbox/01-Statistical-objects/07-Reported-form-indicators-and-adjustments.md#3-limited-pairs) on 803 require the same group, RAZDEL section, STR row including leading zeros and inclusive interval. Check start no later than end and both before the reporting date. Require the actual unit and positive scale. Pair KORR_P with KORR_M. Preserve VSEGO independently. Never borrow the form 102 calendar for this interval.

## 4. What is the adjustment?

**A4 · Validate the signs first.** For [RI-07](../../../02-What/01-Stratbox/01-Statistical-objects/07-Reported-form-indicators-and-adjustments.md#4-signed-result) require one verified pair for the same occurrence, revision, subject, measurement, perimeter and scale. Require integer amounts of absolute value below ten to the sixteenth in the stated unit. The positive member must be nonnegative. Establish whether the negative member is supplied as a nonnegative magnitude or a nonpositive signed amount.

| Positive | Second | Convention | Outcome |
| --- | --- | --- | --- |
| 28 | 10 | Magnitude | 18 |
| 28 | −10 | Signed | 18 |
| 3 | 9 | Magnitude | −6 |
| 3 | 9 | Signed | Contradiction |
| 3 | 0 | Unknown | Unsupported |

Subtract the absolute magnitude of the verified second field from the positive field exactly in the stated unit and scale. Keep both inputs, period, convention and evidence.

## 5. Which result survives?

**A5 · Keep the scope of each finding.** An absent pair gives no selected calculation. A missing or blank sibling leaves that adjustment missing. A duplicate, wrong sign, mismatched axis or unresolved convention prevents calculation. Keep any independent direct reading, subject to disclosure limits on combined evidence. [Reassess affected positions](../07-Monitoring-and-recovery/11-Finding-the-uses-of-a-correction.md) after a changed rule, selection or source. No full model for 134 or 803 follows from these limited adjustments.

**FIXED.** The direct code and reported field or the exact adjustment pair determine the reading.

**BOUNDED_OPEN.** Use the supported signed or magnitude convention on the applicable issue. Exchange two equal titles, drop a sibling and change only the sign evidence.
