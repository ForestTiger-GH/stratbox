# Choosing a forecast before a deadline

Each of two methods averages 100 million over four cases. The editor takes the first forecast ready for each briefing. **Those four choices can average 105 or 95 even when each method wins the same number of times.**

**Target definition DN-1.** Proposed assessment of a time-sensitive selection. Readiness means that the forecast is eligible and usable for this decision. A started calculation, a finished result and a result available to the editor can have different times.

## Contents

1. Which figure arrived in time?
2. What does an average hide?
3. What would waiting cost?
4. Which choice can be reconstructed?

## 1. Which figure arrived in time?

**DN-01 · Decision terms.** Identify the intended decision maker, targets, common start or other timing basis, information limits, required checks, selection policy, deadline, equality rule and authorized fallback. Distinguish the time a method produced an answer from the time the editor could use it. If time precision leaves order uncertain, retain the alternatives or apply an explicit tie rule.

**DN-02 · Selection.** Preserve candidate values, eligibility and readiness together for each case. Suppose both methods are independently eligible when ready, times are exact minutes from the common start and each outcome is 100. The editor selects the first ready within four minutes.

| Case | A minutes | B minutes | A amount | B amount | First choice | Amount used |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 1 | 1 | 2 | 90 | 90 | A | 90 |
| 2 | 1 | 4 | 110 | 90 | A | 110 |
| 3 | 3 | 2 | 90 | 110 | B | 110 |
| 4 | 3 | 4 | 110 | 110 | A | 110 |

## 2. What does an average hide?

**DN-03 · Joint history.** Here the selected mean is 105. Reverse the order of the four time pairs while keeping the amounts in place. The first choices then yield 90, 90, 90 and 110, averaging 95. In both histories A wins three cases and each method still averages 100 at each of its own delays. The separate timing and amount summaries cannot determine the actual decision.

**DN-04 · Direction.** Preserve signed and absolute losses under their definitions. Each method and both first-ready histories have mean absolute error ten. The selected mean signed errors are +5 and −5. Losing the link between values and the readiness pair in each case can prevent a conclusion even when aggregate losses agree.

## 3. What would waiting cost?

**DN-05 · Alternatives.** In the original table taking A every time gives mean delay two minutes and mean absolute error ten. The first ready gives 1.75 minutes and ten. If an average is authorized, waiting for both gives 90, 100, 100 and 110, with mean delay 3.25 minutes and mean absolute error five. Assume negligible additional preparation time. Time to a usable result need not measure total work consumed.

**DN-06 · Decision criterion.** At a penalty of c million in loss per minute, waiting compared with the first ready is favorable when 1.5c is below five. The two tie at c = 10/3. With a hard deadline at the end of minute three, waiting fails in cases 2 and 4. Scoring only the remaining cases changes [coverage](22-Rankings-and-missing-forecasts.md). A fallback at minute three defines a different policy.

## 4. Which choice can be reconstructed?

**DN-07 · Actual use.** Preserve the rule in force, eligible alternatives, actual choice and time, any override, missing answer or late arrival, and its relationship to the issued [representation](../01-Documents-and-scenarios/13-The-version-a-reader-saw.md). A later completed result cannot by itself prove it was available to the original decision. A recommendation alone cannot establish that it was adopted.

**DN-08 · Limits.** State where timing evidence, eligibility checks or the historical policy are missing. Distinguish a bound on possible results, a replay of a known decision and a comparison of alternative policies. A new deadline or different audience can change feasibility and value even when forecasts are unchanged.
