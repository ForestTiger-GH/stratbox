# Checking overdue shares and currency components

**Calculate the share and the currency discrepancy independently.** An overdue fraction of 0.02 can coexist with a discrepancy in the denominator's reported currency split.

**Target Stratbox procedure.** For selected [Bank of Russia lending and funding roles](../02-Collection-and-decoding/08-Selecting-lending-and-funding-tables.md). Either check can be requested on its own with the supporting observations it needs.

## Contents

1. Locate a matching overdue pair.
2. Determine whether the share exists.
3. Calculate a fraction and a percentage.
4. Check the three currency amounts.
5. Explain the discrepancies and repeat after correction.

## 1. Which principal contains the overdue amount?

**A1 · Match by economic position.** For [OC-01](../../../02-What/01-Stratbox/01-Statistical-objects/04-Overdue-shares-and-currency-checks.md#1-portfolio-and-overdue-part) use the overdue part and the outstanding debt already including it for each selected D6 or MR12 denomination. Exclude performing amounts of customers who also have arrears from the numerator. Do not add arrears again to the denominator. The inclusive portfolio with acquired claims and a district total belong to different roles.

Under [OC-02](../../../02-What/01-Stratbox/01-Statistical-objects/04-Overdue-shares-and-currency-checks.md#1-portfolio-and-overdue-part) require a unique principal matching publication, occurrence, revision, selection, measure basis, actual date, population, territory or hierarchy, activity, valuation, rights treatment, denomination, unit and compatible scale. Reconcile reordered sheets by these meanings. Preserve both locations and qualifications even for a share-only request. Distinguish an absent row from a row with an unreported amount. Ambiguity or a missing control holds the pair open. Restrict combinations such as an exact positive ratio and numerator that would reveal a protected principal.

## 2. Is the division meaningful?

**A2 · Decide before dividing.** Apply [OC-03](../../../02-What/01-Stratbox/01-Statistical-objects/04-Overdue-shares-and-currency-checks.md#2-numerical-share) in this order.

1. Account for missing, withheld or otherwise unusable evidence.
2. For two reported amounts in one unit, dispute either negative or an overdue amount above principal. This includes 1 over 0. Review other uses relying on the disputed premise.
3. For 0 over 0 keep both stocks and report an undefined share.
4. Otherwise divide overdue by positive principal. Zero over five gives zero. Five over five gives one.

## 3. What precision is due?

**A3 · Preserve the original ratio.** For [OC-04](../../../02-What/01-Stratbox/01-Statistical-objects/04-Overdue-shares-and-currency-checks.md#2-numerical-share) use exact finite decimal operands and retain their reporting precision. For example, 25.01 over 1,250.5 million gives 0.02. Report the fraction at eighteen decimal places, nearest with ties to even. For percent multiply the exact ratio by 100 and round once at the stated precision with the same tie rule.

One over six gives 0.166666666666666667 and 16.67 percent at two percentage places. To see the cost of using a rounded intermediate, take 500,000,000,000,001 over 10,000,000,000,000,000,000. The percentage is just above 0.005 and rounds to 0.01 at two places. The eighteen-place fraction loses the last increment. Converting that rounded fraction to percent gives a tie at 0.005 that would round to 0.00. Keep a rounded zero distinct from a zero overdue amount. Output precision cannot increase the reliability of the observations.

## 4. Do the published components add up?

**A4 · Establish the expected triples.** Under [OC-05](../../../02-What/01-Stratbox/01-Statistical-objects/04-Overdue-shares-and-currency-checks.md#3-three-currency-amounts) use the total, ruble group and foreign group for an eligible monetary split. C07 and C08 include precious metals in the last group. Hold all measurement coordinates except denomination fixed, including occurrence, edition, selection and valuation currency. Convert scale exactly. This test neither exchanges currencies nor calculates an absent component. It does not apply to a loan count, weighted rate or single ruble balance.

For [OC-06](../../../02-What/01-Stratbox/01-Statistical-objects/04-Overdue-shares-and-currency-checks.md#3-three-currency-amounts) list the positions expected independently of observed rows. At each eligible position compute the exact reported total less the ruble component less the foreign component. A positive residual means the total is larger. Keep all original readings and locations, including the reported total. Record an entirely missing required triple separately from an inapplicable position. A missing or unsuitable operand leaves the check unevaluated.

## 5. Which results call for review?

**A5 · Apply the actual rule.** Under [OC-07](../../../02-What/01-Stratbox/01-Statistical-objects/04-Overdue-shares-and-currency-checks.md#4-threshold-and-evidence) distinguish exact agreement, a difference of one million rubles in magnitude on a whole-million basis for all three amounts, other nonzero differences and unevaluated checks. For C07 and C08 in millions of rubles warn exactly when the absolute residual exceeds one. Keep the sign even without a warning. Apply no such threshold by implication to other series.

| Total | Ruble | Foreign group | Residual and class | C08 warning |
| --- | --- | --- | --- | --- |
| 100 | 60 | 40 | 0 exact | No |
| 100 | 60 | 41 | −1 whole-million | No |
| 100.5 | 60 | 39.5 | +1 other | No |
| 100 | 60 | 42 | −2 other | Yes |
| 100 | Missing | 42 | Unevaluated | No numerical test |

For [OC-08](../../../02-What/01-Stratbox/01-Statistical-objects/04-Overdue-shares-and-currency-checks.md#4-threshold-and-evidence) report population, exclusions, positions, checked count, counts by outcome and warning count. Mark any evidence sample. Zero warnings can accompany no applicable or evaluated comparisons. Agreement cannot establish the perimeter. Changing 100, 60, 41 to 100, 59, 42 leaves −1. Reassess both components and dependent shares. Keep revisions separate. Preserve the published total and require separate authority for any new release.

**FIXED.** The share needs its own qualified pair. The currency test needs its own eligible triple and signed difference.

**BOUNDED_OPEN.** Check a stated subset or the complete expected population. Change a whole-million observation into a fractional one, hold the discrepancy fixed and then remove the entire triple.
