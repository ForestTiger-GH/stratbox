# Comparing rolling totals and means

**Mark which periods belong to both windows before explaining the change.** A departing month of 20 and an arriving month of 30 explain a rise of 10 only if the shared part contributes no net change.

**Target Stratbox procedure.** For a caller requesting trailing totals, moving means, comparisons or an explicitly defined smoother.

## Contents

1. Construct the windows.
2. Select an additive amount or a mean.
3. Reconcile displaced windows and revisions.
4. Decide what can survive missing history.

## 1. Which positions belong?

**A1 · Set calendar, frequency, positive length, anchor and work limits under [RW-01](../../../02-What/01-Stratbox/01-Statistical-objects/25-Rolling-totals-and-moving-averages.md#1-which-observations-belong-to-the-window).** For twelve months trailing through November enumerate December of the previous year through November inclusive. Build the expected positions from the calendar before reading the reports.

Check each position once under [RW-02](../../../02-What/01-Stratbox/01-Statistical-objects/25-Rolling-totals-and-moving-averages.md#1-which-observations-belong-to-the-window). Require compatible coverage, units, issue and [treatment](../05-Execution-and-evidence/22-Recovering-the-treatment-of-a-result.md). A known zero counts. Distinguish missing, withheld, contested, outside the definition and awaiting work. If March is missing, drawing in a thirteenth month can answer a last-twelve-reports question only under a separately requested rule.

## 2. What is being combined?

**A2 · For [RW-03](../../../02-What/01-Stratbox/01-Statistical-objects/25-Rolling-totals-and-moving-averages.md#2-what-can-be-aggregated) sum additive amounts over disjoint spans.** Convert qualifying [cumulative amounts](30-Measuring-activity-since-reset.md) to increments first or establish an independently permitted equivalent total. Preserve any requirement for each monthly term. Summing overlapping cumulatives or closing stocks fails the turnover question.

For [RW-04](../../../02-What/01-Stratbox/01-Statistical-objects/25-Rolling-totals-and-moving-averages.md#2-what-can-be-aggregated) divide the sum of equally weighted eligible observations by their count. For a specified weighted mean use the sum of amount times exposure divided by the positive total exposure. Verify the period of each weight and record exclusions. Closing levels 10 and 30 give a mean of closes of 20. They leave the intervening daily path unknown.

## 3. What enters both sides?

**A3 · Under [RW-05](../../../02-What/01-Stratbox/01-Statistical-objects/25-Rolling-totals-and-moving-averages.md#3-what-does-the-comparison-require) mark the union of the two expected sets.** For n consecutive periods displaced by h whole periods, h at least zero, the overlap is max(0, n − h). Require n + min(n, h) distinct members for both full windows. Adjacent annual totals of monthly amounts require thirteen months when the ends are a month apart. Ends a year apart need twenty-four. For h greater than n check intervening positions only where another obligation requires them.

For [RW-06](../../../02-What/01-Stratbox/01-Statistical-objects/25-Rolling-totals-and-moving-averages.md#3-what-does-the-comparison-require) take eleven common months at 10 apiece. Compare the earlier 20 + 110 = 130 with 110 + 30 = 140. Growth is 100/13 percent. Increase a retained month by 3 in the later issue only. The comparison across issues now gives 143 − 130 = 13. Rebuild both on the revised basis and obtain 133 and 143. The difference returns to 10 but growth becomes 1,000/133 percent. Keep the two issue choices visible.

## 4. Which narrower claim survives?

**A4 · For [RW-07](../../../02-What/01-Stratbox/01-Statistical-objects/25-Rolling-totals-and-moving-averages.md#4-which-results-are-still-possible) cancel common terms only for a permitted additive difference with independent evidence of their identity.** Unknown but unchanged terms can leave a provable +10 and unknown levels and growth. A shared label alone cannot establish identity. Keep a required complete-history check even when algebra cancels the amounts.

For [RW-08](../../../02-What/01-Stratbox/01-Statistical-objects/25-Rolling-totals-and-moving-averages.md#4-which-results-are-still-possible) name a minimum-coverage average separately. Give threshold, actual members and denominator. For a centred estimate specify the anchor even with an even length. Four months from January through April might be labelled at the earlier middle month, February, under an explicit rule. March and April still supply future information. Check [availability at the cutoff](../01-Discovery-and-preparation/15-Selecting-an-issue-at-a-cutoff.md). A one-sided estimate at the end needs its own revision treatment.

**FIXED.** The window identifies all expected positions. Overlap and issue changes have separate effects.

**BOUNDED_OPEN.** Use full totals, an eligible difference or named smoothing within the requested terms. Test missing history and a revision in the overlap.
