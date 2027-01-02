# Comparing credit estimates under one budget

**A value that beats every finished rival can still lose.** Before declaring a preference, account for the remaining alternatives and the best result they could still attain.

**Target Stratbox procedure.** For optional comparisons and joint selection in a [SORS inquiry](../05-Execution-and-evidence/21-Controlling-a-regional-credit-inquiry.md). Costs below are analytical discrepancies in millions of rubles. They do not measure execution expense.

## Contents

1. Decide which discrepancies count.
2. Solve the two objective questions.
3. Establish eligible candidate prints.
4. Test the gap and the allowance.
5. Check the proposed choices together.

## 1. Which observations enter the score?

**A1 · Freeze the domain.** For [CE-01](../../../02-What/01-Stratbox/01-Statistical-objects/11-Credit-estimates-and-competing-values.md#1-evidence-and-cost) bind the [admissible assignments](18-Reconstructing-regional-corporate-credit.md), assumptions, target, reporting step and actual set of distinct aggregate centres. A centre is the supported reported value. Require one agreed centre to score a quantity. Count the absolute distance of its implied amount from that centre once with equal weight. Include any constant cost. Identify exclusions and reasons.

For [repeated national totals](../03-Interpretation-and-alignment/10-Qualifying-the-SORS-credit-populations.md) preserve all hard conditions but count the agreed centre once. Hold contradictory inputs for resolution. Keep applicable hard intervals even when a centre cannot be scored. Without supported centres withhold ranking. A lower cost cannot excuse a violated constraint.

## 2. Which optimum matters?

**A2 · Preserve both objectives.** Under [CE-02](../../../02-What/01-Stratbox/01-Statistical-objects/11-Credit-estimates-and-competing-values.md#2-two-cost-questions) first minimize the largest discrepancy. Among assignments attaining that minimum, minimize the sum of absolute discrepancies. Report both objectives, attainment and remaining variation. To establish a point or print at tier 2 require agreement of all final optima at that precision. Carry forward any weaker basis. An unattained lower limit can give a bound but supplies no optimum.

For the total-cost comparison minimize the sum on the hard domain with any explicitly chosen maximum limit. The reference option adds no such limit. Preserve this free minimum independently of each print-specific minimum.

For [CE-03](../../../02-What/01-Stratbox/01-Statistical-objects/11-Credit-estimates-and-competing-values.md#2-two-cost-questions) take amounts 1 + t, 2 + 0.75t and 3.4 − t with 0 ≤ t ≤ 0.4. At unit step they print 1, 2 and 3. Compare the criteria directly.

| Criterion | Expression | Minimizing t |
| --- | --- | --- |
| Largest discrepancy | Larger of t and 0.4 − t | 0.2 |
| Sum counted once | 0.4 + 0.75t | 0 |
| Sum with the third counted twice | 0.8 − 0.25t | 0.4 |

The first criterion fixes t before the second can break any tie in this example. Altering the counted set reverses the unrestricted total-cost result without changing the prints.

## 3. Which prints compete?

**A3 · Use the ordered optima for eligibility.** Under [CE-04](../../../02-What/01-Stratbox/01-Statistical-objects/11-Credit-estimates-and-competing-values.md#3-testing-a-preference) require a qualified finite target range of positive width and a supported benchmark within it from a common ordered optimum. Establish actual possible prints using the reporting rule and endpoint attainment. Require two through five possible prints with no possible zero. Divide width by the greatest of the two absolute endpoints and the reporting step. Require at most 0.25. There is no further absolute width cap here.

If the full interval from 10 through 12 is attainable at step one, 2/12 passes and 10, 11 and 12 compete. An excluded endpoint of 12.5 contributes no print of 13. Check the other eligibility conditions independently. A shortlist or restricted range supports only its own scope.

## 4. Is a preference proved?

**A4 · Ask the separate total-cost question.** Under [CE-05](../../../02-What/01-Stratbox/01-Statistical-objects/11-Credit-estimates-and-competing-values.md#3-testing-a-preference) for every eligible print constrain the same total-cost domain to that print. Record feasibility, any lower bound, feasible cost, attained minimum if established and unfinished work. A sufficient certificate for the reference preference has three parts.

1. Exhibit a feasible candidate at cost U.
2. Establish for every rival a lower bound of at least U + 0.01 or prove infeasibility.
3. Establish a lower bound on the free minimum of at least U − 1 on the same basis.

At U = 97.4, rival lower bounds of 97.41 and a free lower bound of 96.4 suffice. A feasible rival at 97.41 and a feasible unrestricted example at 96.4 instead give upper bounds on minima. They cannot certify either condition.

Suppose the closed contest for 10, 11 and 12 has best costs of 97.4, 97.0 and 97.7 respectively, with free minimum 97.0. Then 11 wins by 0.4. Lose the reply for 11. The 0.3 advantage of 10 over 12 no longer settles the decision. Retain all unfinished, excluded and untried cases and bounds. Report a tier 3 preference only on decisive evidence for the stated alternatives. A tie or insufficient gap leaves no preference.

## 5. Can the choices coexist?

**A5 · Apply one allowance to the set.** For [CE-06](../../../02-What/01-Stratbox/01-Statistical-objects/11-Credit-estimates-and-competing-values.md#4-using-several-choices-together) require a common feasible assignment with every chosen print, all hard conditions, applicable maximum limit and one shared total allowance. Two separate choices each requiring 0.6 extra may jointly require 1.2 against an allowance of one. Recheck the union of separate batches or report their separate scopes. An unproved union cannot support the combined choice.

Under [CE-07](../../../02-What/01-Stratbox/01-Statistical-objects/11-Credit-estimates-and-competing-values.md#4-using-several-choices-together) if the caller permits a benchmark fallback, separately establish a jointly feasible set of eligible benchmark prints under the common budget. Label this tier 4 selection and retain reason, benchmark, witness and rejected or unresolved preferences. Otherwise leave the unresolved positions open with their bounds. Carry the criteria and alternatives to the [actual quotation](../08-Recipient-verification/11-Verifying-regional-credit-tables.md). Reconsider affected selections after changed centres, objectives, endpoints, replies or group membership.

**FIXED.** Eligibility, cost comparison and joint feasibility use their declared domains. A benchmark choice cannot establish a preference.

**BOUNDED_OPEN.** Use exact optima or sufficient certified bounds for the decision actually requested. Lose the cheapest reply and combine two independently successful requests.
